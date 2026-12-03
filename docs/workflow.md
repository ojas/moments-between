# Workflow

## Capture and prepare

Export Unmodified Original from Apple Photos (Option-Command-E). This avoids rendering Photos adjustments and retains the original encoded footage and HDR metadata. If a Photos trim or crop is intentional and should appear in the film, export the edited video instead. Adjustment sidecars are not applied by the composer.

Place source videos under media/ and a locally obtained soundtrack under music/. Use simple filenames for Resolve interoperability. Resolve has successfully imported the generated OTIO with PCM WAV audio; percent-encoded filenames and WebM audio may fail. Convert a soundtrack locally if needed:

~~~sh
ffmpeg -i "music/source.webm" -vn -ar 48000 -c:a pcm_s24le music/soundtrack.wav
~~~

Follow the [quick start](../README.md) to install FFmpeg, Python and PyYAML. Python 3.14 has been used successfully; no OpenTimelineIO Python package is required.

## Compose and iterate

~~~sh
cp compositions/example.yaml compositions/november.local.yaml
# Edit source and soundtrack paths and editorial parameters.
python compose.py compositions/november.local.yaml --scan-only
python compose.py compositions/november.local.yaml --report-only
python compose.py compositions/november.local.yaml
~~~

Keep separate configurations such as november-reel.local.yaml and november-youtube.local.yaml. There is no requirement for editions to have the same length or cut cadence. The current compiler supports a single picture track; multi-panel output is NYI.

The report-only pass plans without exporting OTIO. Each run currently rescans source media. See [configuration and reports](configuration.md).

## Resolve

Create a project, set timeline resolution (1080 × 1920 for the Reel), timeline and playback rate (30 fps for the example) before importing media. Import through File > Import > Timeline and select the generated .otio. Disable automatic project settings if they would override the chosen settings; enable automatic source import into the media pool. The OTIO custom output metadata does not reliably set these settings in Resolve.

The timeline references originals, with hard cuts on V1 and continuous music on A1; original video audio is omitted. Review source trims, orientation, framing, color, music alignment and the final shot.

To iterate, regenerate OTIO and import as a new named timeline in the same project. Resolve does not live-reload an OTIO file. Keep earlier timelines for comparison, sharing the media pool. Manual timeline edits do not transfer automatically. Suggested names: v01 — 60s / 3s / seed 42; v02 — full music / 3s / seed 42.

Set color management and render using [delivery presets](delivery.md). Review the actual exported video before publication.
