#!/usr/bin/env python3
"""Local-first montage compiler. All times in seconds until quantized to frames."""
import argparse
import json
import math
import random
import subprocess
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent


def probe(path):
    return json.loads(subprocess.check_output([
        'ffprobe', '-v', 'error', '-show_streams', '-show_format',
        '-of', 'json', str(path)], text=True))


def scan(directory, pattern):
    assets = []
    for path in sorted(directory.glob(pattern)):
        if not path.is_file():
            continue
        try:
            data = probe(path)
            v = next(s for s in data['streams'] if s['codec_type'] == 'video' and not s.get('disposition', {}).get('attached_pic'))
            tags = data['format'].get('tags', {}) | v.get('tags', {})
            rotation = next((s['rotation'] for s in v.get('side_data_list', []) if 'rotation' in s), tags.get('rotate', 0))
            w, h = v['width'], v['height']
            if round(float(rotation) / 90) % 2:
                w, h = h, w
            duration = float(v.get('duration') or data['format']['duration'])
            if not math.isfinite(duration) or duration <= 0:
                raise ValueError('invalid duration')
            assets.append(dict(file=str(path.resolve()), duration=duration,
                               width=w, height=h, rotation=rotation,
                               captured=tags.get('creation_time') or tags.get('com.apple.quicktime.creationdate'),
                               fps=v.get('avg_frame_rate'), orientation='portrait' if h>w else 'landscape' if w>h else 'square'))
        except (ValueError, KeyError, StopIteration, subprocess.CalledProcessError) as exc:
            print(f'Skipping {path}: {exc}', file=sys.stderr)
    return assets


def boundaries(duration, fps, interval, offset=0, cues=None, music_start=0):
    if duration <= 0 or fps <= 0 or interval <= 0:
        raise ValueError('duration, fps and interval must be positive')
    end = round(duration * fps)
    if end < 1:
        raise ValueError('duration shorter than one frame')
    times = cues if cues is not None else [offset+i*interval for i in range(max(1, math.ceil((duration-offset)/interval)+1))]
    if cues is not None:
        times = [t-music_start for t in times]
    return sorted({0, end, *(round(t*fps) for t in times if 0 < round(t*fps) < end)})


def plan(assets, cuts, fps, options):
    rng = random.Random(options.get('seed', 42))
    opts = options.get('clips', {})
    repeat = opts.get('allow_repeat', False)
    sequence = options.get('sequence', 'chronological')
    selection = opts.get('selection', 'random')
    trim = opts.get('trim', 'center')
    if sequence not in ('chronological', 'random') or selection not in ('random', 'first') or trim not in ('center', 'start', 'random'):
        raise ValueError('unsupported sequence, selection or trim')
    ordered = sorted(assets, key=lambda a: (a.get('captured') or '', a['file']))
    pool = ordered[:]
    lengths = [b-a for a,b in zip(cuts,cuts[1:])]
    # Choose longest slots first to avoid wasting long footage on short slots.
    chosen = {}
    for i in sorted(range(len(lengths)), key=lambda i: -lengths[i]):
        candidates = [a for a in pool if math.floor(a['duration']*fps) >= lengths[i]]
        if not candidates:
            raise ValueError(f'Insufficient eligible footage for {lengths[i]/fps:.2f}s slot {i+1}; reduce duration or allow repeats')
        a = rng.choice(candidates) if selection == 'random' else candidates[0]
        chosen[i] = a
        if not repeat:
            pool.remove(a)
    # Reassign selected clips to slots in chronological/random order, only if feasible.
    selected = [chosen[i] for i in range(len(lengths))]
    if sequence == 'chronological':
        selected.sort(key=lambda a: (a.get('captured') or '', a['file']))
    else:
        rng.shuffle(selected)
    if any(math.floor(a['duration']*fps)<n for a,n in zip(selected,lengths)):
        if sequence == 'chronological':
            raise ValueError('Chronological ordering incompatible with selected variable-length slots; use uniform cuts or another seed')
        selected = [chosen[i] for i in range(len(lengths))]
    shots = []
    for a, start, n in zip(selected, cuts, lengths):
        slack = math.floor(a['duration']*fps)-n
        source_in = slack//2 if trim=='center' else rng.randint(0,slack) if trim=='random' else 0
        shots.append(dict(file=a['file'], timeline_in=start, source_in=source_in, frames=n, source_frames=math.floor(a['duration']*fps)))
    return shots


def write_otio(path, title, shots, music, music_start, music_duration, fps, width, height):
    """Write the documented OTIO JSON schema without native Python bindings."""
    def rational(value):
        return {"OTIO_SCHEMA": "RationalTime.1", "value": float(value), "rate": float(fps)}

    def time_range(start, duration):
        return {"OTIO_SCHEMA": "TimeRange.1", "start_time": rational(start),
                "duration": rational(duration)}

    def item(schema, name, source_range=None):
        return {"OTIO_SCHEMA": schema, "name": name, "metadata": {},
                "source_range": source_range, "effects": [], "markers": [],
                "enabled": True}

    def clip(file, start, length, available):
        ref = {"OTIO_SCHEMA": "ExternalReference.1", "name": "",
               "metadata": {}, "available_range": time_range(0, available),
               "available_image_bounds": None, "target_url": Path(file).resolve().as_uri()}
        return dict(item("Clip.2", Path(file).name, time_range(start, length)),
                    media_references={"DEFAULT_MEDIA": ref},
                    active_media_reference_key="DEFAULT_MEDIA")

    video = dict(item("Track.1", "Picture"), kind="Video", children=[
        clip(s["file"], s["source_in"], s["frames"], s["source_frames"]) for s in shots])
    audio = dict(item("Track.1", "Soundtrack"), kind="Audio", children=[
        clip(music, music_start, sum(s["frames"] for s in shots), music_duration)])
    timeline = {"OTIO_SCHEMA": "Timeline.1", "name": title,
                "metadata": {"moments_between": dict(width=width, height=height, fps=fps)},
                "global_start_time": None,
                "tracks": dict(item("Stack.1", "tracks"), children=[video, audio])}
    Path(path).write_text(json.dumps(timeline, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('config',type=Path)
    p.add_argument('--scan-only',action='store_true')
    args=p.parse_args()
    cfg=yaml.safe_load(args.config.read_text())
    src=cfg['source']; out=ROOT/'output'; out.mkdir(exist_ok=True)
    assets=scan(ROOT/src['directory'],src.get('pattern','**/*.MOV'))
    (out/'media.json').write_text(json.dumps(assets,indent=2)+'\n')
    print(f'Cataloged {len(assets)} assets in output/media.json')
    if args.scan_only: return
    assets=[a for a in assets if src.get('orientation','any') in ('any',a['orientation'])]
    c=cfg['composition']; o=cfg['output']; m=cfg['music']; fps=int(o['fps'])
    cut=c['cuts']; cues=json.loads((ROOT/cut['cues']).read_text()) if cut.get('cues') else None
    start=round(float(m.get('start',0))*fps)
    if start<0: raise ValueError('music start must be nonnegative')
    cuts=boundaries(c['duration'],fps,cut.get('interval',3),cut.get('offset',0),cues,start/fps)
    shots=plan(assets,cuts,fps,c)
    music=ROOT/m['file']; data=probe(music)
    if not any(s['codec_type']=='audio' for s in data['streams']): raise ValueError('soundtrack has no audio stream')
    available=math.floor(float(data['format']['duration'])*fps)
    if start+cuts[-1]>available: raise ValueError('soundtrack is too short')
    stem=args.config.stem
    (out/f'{stem}.json').write_text(json.dumps(dict(config=cfg,shots=shots,cuts=cuts),indent=2)+'\n')
    write_otio(out/f'{stem}.otio',cfg['title'],shots,music,start,available,fps,o['width'],o['height'])
    print(f'{len(shots)} shots, {cuts[-1]/fps:.2f}s: output/{stem}.otio')


if __name__=='__main__':
    try: main()
    except (ValueError, KeyError, OSError, subprocess.CalledProcessError) as exc:
        sys.exit(f'Error: {exc}')
