# Moments Between

A local-first creative instrument for assembling short observational films. Automate the assembly; retain the authorship.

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

The exporter writes native OTIO JSON using the Python standard library; the OpenTimelineIO package is not required. This avoids the native binding serialization failures observed on Python 3.14. Resolve import still needs local verification.

## Configuration

All media paths are relative to repository root. Times are seconds; the edit plan uses integer timeline frames. Default: 60 seconds, twenty three-second hard cuts, random selection without replacement, chronological arrangement, center trim, 30 fps, original playback speed. Change seed to explore a different selection. `selection: first` selects from sorted assets; `sequence: random` shuffles the result; `trim: start|center|random`; `allow_repeat: true` permits reuse. `orientation: any` disables portrait filtering. Adjust the case-sensitive glob if needed. Creation metadata is preferred over export filesystem timestamps; filename is fallback. Mixed timestamp formats/timezones may need normalization for exact chronology.

The cut `offset` shifts the periodic grid. For precise musical phrasing, create `music/cues.json` containing an array of absolute soundtrack timestamps in seconds, e.g. `[0, 3.1, 6.2, 9.25]` (illustrative, not measured), and uncomment `cuts.cues`. Set `music.start` to select the excerpt. Cues outside that excerpt are ignored; the beginning and end are always boundaries. With cue sheets, include all intended cut points across the excerpt. Variable-length slots can be incompatible with chronological arrangement; the compiler reports this rather than silently changing that constraint.

## Development

```sh
python -m unittest discover -s tests -v
```

See [DESIGN.md](DESIGN.md) for architecture and roadmap, [AGENTS.md](AGENTS.md) for repository conventions. Generated manifests contain local absolute paths; do not publish them. The soundtrack and footage remain outside version control. Use music licensed for the intended publication, or add the track through Instagram's licensed library where available.
