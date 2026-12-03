# Design

## Intent

Moments Between is a recurring visual practice: short vertical observations, collected over a month and arranged into a musical montage. November 2026 is the first edition. Preserve the ordinary moments rather than imposing elaborate transitions or effects.

## Pipeline

Apple Photos exports + local soundtrack → ffprobe catalog → YAML editorial intent → deterministic selection and timing → JSON edit plan + OpenTimelineIO → Resolve refinement and rendering.

The composer is a compiler: assets are inputs, configuration is creative intent, the edit plan is intermediate representation, and editing/rendering applications are targets. Keep editorial rules independent of any one editor. OTIO is the initial exchange format, emitted directly using the documented JSON schema (Timeline.1, Stack.1, Track.1, Clip.2 and ExternalReference.1), without compiled OTIO bindings; no external Resolve scripting or Studio license is needed to generate it. Resolve import compatibility depends on the installed release.

## v0.1

- Inventory duration, dimensions, rotation, capture metadata, orientation and frame-rate metadata; exclude nonportrait sources by default.
- Select sufficient footage for each slot, seeded and without replacement by default; center trim at native playback speed.
- Quantize cuts to the target timeline frame grid, use hard cuts and an independent soundtrack track.
- Export an editable timeline, not a flattened movie. Review and render manually in Resolve.
- Explicit numeric, music-length and media-capacity duration modes; local composition reports expose unused assets and soundtrack coverage for iterative tuning.
- Explicit errors for insufficient media and soundtrack length. Media files remain untouched.

## Musical timing

The initial three-second cadence is a hypothesis, not a measured property of the recording. Use local audio analysis (e.g. librosa beat tracking) to propose beats, group them into phrases, then audition and refine cue points. Beat detection is not phrase or chord-change detection. Store reusable song-specific cue sheets locally; vary cuts by phrase and hold especially compelling shots across multiple phrases. The actual soundtrack was not available during initialization.

## Next

Optional beat detection is implemented in analyze.py; verify the soundtrack by ear. Automatic downbeat and variable-tempo analysis are NYI. See [musical timing](docs/timing.md). The [rolling triptych](docs/triptych.md) is NYI; preserve native playback speed and allow separate Reel and landscape durations and cue grouping.

## Later, only when useful

1. Normalize capture timestamps and support richer manifests: tags, ratings, preferred in/out, location when explicitly desired; contact sheets and optional local visual analysis.
2. Refine beat-analysis diagnostics, downbeat detection and variable-tempo support (NYI); manually curated cues remain authoritative.
3. Optional Resolve Python adapter for timeline creation, markers and render jobs; external scripting may require Studio. Consult installed API docs and test the installed version.
4. Optional FFmpeg headless preview/render backend, including source orientation, aspect, audio and color handling.
5. Spatial composition for landscape virtual video collages: multiple simultaneous clips, layout and temporal constraints; YouTube output is a separate target.

Do not prematurely introduce a GUI, database, cloud infrastructure, AI classification, or heavyweight framework. Preserve creative control and reproducibility.
