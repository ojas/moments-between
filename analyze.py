#!/usr/bin/env python3
"""Analyze a local soundtrack and group detected beats into editorial cut cues."""
import argparse
import json
import math
import statistics
import subprocess
import sys
from pathlib import Path


def validate_beats(beats, duration):
    if not math.isfinite(duration) or duration <= 0:
        raise ValueError("invalid audio duration")
    if len(beats) < 2:
        raise ValueError("fewer than two beats detected; try another tempo hint or manual cues")
    if any(not math.isfinite(t) or t < 0 or t >= duration for t in beats):
        raise ValueError("beat timestamps must be finite and inside the soundtrack")
    if any(b <= a for a, b in zip(beats, beats[1:])):
        raise ValueError("beat timestamps must be strictly increasing")


def group_beats(beats, duration, beats_per_cut=4, phase=0, offset=0):
    """Group by detected beat index; never invent beats beyond the analysis."""
    validate_beats(beats, duration)
    if beats_per_cut < 1 or not 0 <= phase < beats_per_cut:
        raise ValueError("beats-per-cut must be positive; phase must be in [0, beats-per-cut)")
    if not math.isfinite(offset):
        raise ValueError("offset must be finite")
    cues = [round(t + offset, 6) for t in beats[phase::beats_per_cut]
            if 0 <= t + offset < duration]
    cues = sorted(set(t for t in cues if t < duration))
    if not cues:
        raise ValueError("no cut cues remain; change phase, grouping or offset")
    return cues


def describe(beats, duration, tempo):
    intervals = [b-a for a,b in zip(beats, beats[1:])]
    median = statistics.median(intervals)
    warnings = []
    if beats[0] > 2*median or duration-beats[-1] > 2*median:
        warnings.append("Untracked intro/outro: inspect first and last beats.")
    if any(abs(d-median) > .2*median for d in intervals):
        warnings.append("Some beat intervals differ from median by >20%; inspect tempo changes or missed beats.")
    if abs(60/median-tempo) > .1*tempo:
        warnings.append("Tracked interval tempo differs from tracker tempo; inspect beat grid.")
    return dict(tracker_bpm=tempo, median_interval_bpm=60/median,
                beat_count=len(beats), first_beat_seconds=beats[0],
                last_beat_seconds=beats[-1], median_interval_seconds=median,
                min_interval_seconds=min(intervals), max_interval_seconds=max(intervals),
                interval_stdev_seconds=statistics.pstdev(intervals), warnings=warnings)


def analyze(path, start_bpm=120, bpm=None):
    # Heavy dependencies are optional and imported only when detecting beats.
    try:
        import numpy as np
        import librosa
    except ImportError as exc:
        raise ValueError("install optional analysis dependencies: pip install -r requirements-analysis.txt") from exc
    sr, hop = 22050, 256
    # Decode to mono float32 with FFmpeg; no original file is modified.
    pcm = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", str(path),
                          "-map", "0:a:0", "-vn", "-ac", "1", "-ar", str(sr),
                          "-f", "f32le", "-"], check=True, stdout=subprocess.PIPE).stdout
    y = np.frombuffer(pcm, dtype="<f4")
    duration = len(y)/sr
    if not len(y):
        raise ValueError("soundtrack has no decoded audio")
    tempo, times = librosa.beat.beat_track(y=y, sr=sr, hop_length=hop,
                         start_bpm=start_bpm, bpm=bpm, units="time", trim=True)
    tempo = float(np.asarray(tempo).reshape(-1)[0])
    beats = [float(t) for t in times if 0 <= t < duration]
    validate_beats(beats, duration)
    if not math.isfinite(tempo) or tempo <= 0:
        raise ValueError("no reliable positive tempo detected")
    return dict(schema_version=1, audio_file=path.name, duration_seconds=duration,
                detector="librosa.beat.beat_track", detector_version=librosa.__version__,
                sample_rate=sr, hop_length=hop, start_bpm=start_bpm, forced_bpm=bpm,
                beats=beats, diagnostics=describe(beats,duration,tempo))


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("audio", type=Path, nargs="?", help="local soundtrack")
    p.add_argument("--from-beats", type=Path, help="regroup an existing .beats.json without audio analysis")
    p.add_argument("--beats-per-cut", type=int, default=4)
    p.add_argument("--phase", type=int, default=0, help="zero-based beat index within a group")
    p.add_argument("--offset", type=float, default=0, help="shift cues in seconds; positive is later")
    p.add_argument("--start-bpm", type=float, default=120, help="tempo estimation hint")
    p.add_argument("--bpm", type=float, help="force tracker tempo instead of estimating it")
    p.add_argument("--output-prefix", type=Path, help="path prefix without .beats.json/.cues.json")
    p.add_argument("--force", action="store_true", help="allow replacing existing generated JSON")
    args = p.parse_args(argv)
    if bool(args.audio) == bool(args.from_beats):
        p.error("provide either audio or --from-beats")
    if args.beats_per_cut < 1 or not 0 <= args.phase < args.beats_per_cut:
        p.error("beats-per-cut must be positive and phase must be within the group")
    if not math.isfinite(args.offset):
        p.error("offset must be finite")
    for value in (args.start_bpm,args.bpm):
        if value is not None and (not math.isfinite(value) or value <= 0):
            p.error("tempo must be positive and finite")
    if args.from_beats:
        default = args.from_beats.with_name(args.from_beats.name.removesuffix(".beats.json"))
    else:
        default = args.audio.with_suffix("")
    prefix = args.output_prefix or default
    beats_path = Path(str(prefix)+".beats.json")
    cues_path = Path(str(prefix)+".cues.json")
    # Regrouping never modifies the input beat file; only writes a cue sheet.
    outputs = [cues_path] if args.from_beats else [beats_path,cues_path]
    source = args.from_beats or args.audio
    if any(path.resolve() == source.resolve() for path in outputs):
        p.error("output would overwrite the input")
    for path in outputs:
        if path.exists() and not args.force:
            p.error(f"{path} exists; use --output-prefix or --force to replace it")
        if not path.parent.is_dir():
            p.error(f"output directory does not exist: {path.parent}")
    result = json.loads(args.from_beats.read_text()) if args.from_beats else analyze(args.audio,args.start_bpm,args.bpm)
    beats = result["beats"]
    duration = result["duration_seconds"]
    cues = group_beats(beats,duration,args.beats_per_cut,args.phase,args.offset)
    diag = result["diagnostics"]
    if not args.from_beats:
        beats_path.write_text(json.dumps(result,indent=2,allow_nan=False)+"\n",encoding="utf-8")
        print(f"Beats: {beats_path}")
    cues_path.write_text(json.dumps(cues,indent=2,allow_nan=False)+"\n",encoding="utf-8")
    print(f"Audio: {duration:.2f}s; {len(beats)} beats; tracker {diag['tracker_bpm']:.2f} BPM; "
          f"median interval tempo {diag['median_interval_bpm']:.2f} BPM")
    print(f"Beat intervals: min {diag['min_interval_seconds']:.3f}s, median {diag['median_interval_seconds']:.3f}s, "
          f"max {diag['max_interval_seconds']:.3f}s")
    print(f"Cuts: {len(cues)} cues; {args.beats_per_cut} beats/cut; phase {args.phase}; offset {args.offset:+.3f}s")
    print(f"First/last cue: {cues[0]:.3f}s / {cues[-1]:.3f}s")
    if len(cues)>1:
        print(f"Median cut interval: {statistics.median(b-a for a,b in zip(cues,cues[1:])):.3f}s")
    for warning in diag["warnings"]:
        print(f"Warning: {warning}")
    print("Check phase and alignment by ear; beat tracking does not identify downbeats.")
    print(f"Cues: {cues_path}")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (ValueError, OSError, KeyError, TypeError, subprocess.CalledProcessError) as exc:
        sys.exit(f"Error: {exc}")
