# Moments Between

A local-first creative instrument for assembling short observational films. Automate the assembly; retain the authorship.

## User documentation

See [docs/README.md](docs/README.md) for workflow, configuration and reports, color and delivery, musical timing, and the rolling triptych (NYI).

## Quick start (macOS)

```sh
git clone https://github.com/ojas/moments-between.git
cd moments-between
brew install ffmpeg
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Copy exported portrait MOV files into `media/` (subdirectories are fine), and a locally obtained soundtrack into `music/`. Copy `compositions/example.yaml` to `compositions/november.local.yaml`; edit the music filename and other settings as needed. The example names My Sweet Lord by George Harrison; no recording is distributed here.

```sh
python compose.py compositions/november.local.yaml --scan-only
python compose.py compositions/november.local.yaml
```

The first command inventories footage; the second generates `output/november.local.otio` and a frame-accurate JSON edit plan. Open DaVinci Resolve, create a project, set timeline resolution to 1080 × 1920 and frame rate to 30 fps **before importing**, then use File > Import > Timeline to import the OTIO file (requires a Resolve version supporting OTIO import). Relink to the original local media if needed. Check vertical framing, source trims, audio sync and color management; render H.264 MP4 from the Deliver page. The OTIO metadata describes output dimensions but is not guaranteed to configure Resolve automatically. Source video audio is omitted; soundtrack is on its own track. No source files are modified.

The exporter writes native OTIO JSON using the Python standard library; the OpenTimelineIO package is not required. This avoids the native binding serialization failures observed on Python 3.14. Resolve import has been verified by the owner with a PCM WAV soundtrack and simple filenames.

## Configuration

All media paths are relative to repository root. Times are seconds; the edit plan uses integer timeline frames. Default: 60 seconds, twenty three-second hard cuts, random selection without replacement, chronological arrangement, center trim, 30 fps, original playback speed. Change seed to explore a different selection. `selection: first` selects from sorted assets; `sequence: random` shuffles the result; `trim: start|center|random`; `allow_repeat: true` permits reuse. `orientation: any` disables portrait filtering. Adjust the case-sensitive glob if needed. Creation metadata is preferred over export filesystem timestamps; filename is fallback. Mixed timestamp formats/timezones may need normalization for exact chronology.

The cut `offset` shifts the periodic grid. For precise musical phrasing, create `music/cues.json` containing an array of absolute soundtrack timestamps in seconds, e.g. `[0, 3.1, 6.2, 9.25]` (illustrative, not measured), and uncomment `cuts.cues`. Set `music.start` to select the excerpt. Cues outside that excerpt are ignored; the beginning and end are always boundaries. With cue sheets, include all intended cut points across the excerpt. Variable-length slots can be incompatible with chronological arrangement; the compiler searches for a feasible ordered subsequence before reporting failure.

### Fit the soundtrack or footage

Set `composition.duration` to a number of seconds (strict), `music` (fill soundtrack after `music.start`, including a short last shot if needed), or `media` (longest feasible prefix of the soundtrack cut grid with no repeated sources, capped by music length). Music mode errors if there is insufficient footage rather than silently shortening the edit. Media mode never repeats footage, even if `allow_repeat` is true. A clip shorter than the shortest slot cannot be selected; other eligible clips may remain unused due to slot count, length or ordering. Variable-length slots preserve chronology where feasible.

Every composition attempt after soundtrack probing writes `output/<config-stem>.report.json` and prints a compact summary. It includes raw cataloged/eligible/selected footage seconds, timeline picture seconds, soundtrack total/start/used/remaining seconds, percentage of available soundtrack covered, unused filenames with reasons, and probe failures. Orientation eligibility is distinct from slot-length eligibility. An infeasible plan reports zero planned coverage, not a partial edit. Previous successful timeline files are not overwritten by failed attempts.

Use `--report-only` to iterate on YAML without exporting a new timeline:

```sh
python compose.py compositions/november.local.yaml --report-only
```

## Beat-driven cuts

Optional local analysis: `pip install -r requirements-analysis.txt`, then `python analyze.py music/my-sweet-lord.wav --start-bpm 80 --beats-per-cut 4`. Point `cuts.cues` at the generated cue file. See [musical timing](docs/timing.md) for phase, offset, tempo overrides and reuse.

## Development

```sh
python -m unittest discover -s tests -v
```

See [DESIGN.md](DESIGN.md) for architecture and roadmap, [AGENTS.md](AGENTS.md) for repository conventions. Generated manifests contain local absolute paths; do not publish them. The soundtrack and footage remain outside version control. Use music licensed for the intended publication, or add the track through Instagram's licensed library where available.
