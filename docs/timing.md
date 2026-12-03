# Musical timing

## Today: fixed intervals and manual cues

The compiler supports cuts.interval (seconds), cuts.offset, and cuts.cues (a local JSON list of absolute soundtrack timestamps). The cue list replaces the periodic grid; music.start is subtracted to locate cues within the excerpt. The beginning and end are always boundaries, quantized to the target frame rate.

~~~yaml
composition:
  duration: music
  cuts:
    interval: 3.0
    offset: 0
    cues: music/cues.json
~~~

~~~json
[0, 3.08, 6.17, 9.24]
~~~

Illustrative only; supply all intended cues across the excerpt. The observed transition cadence in My Sweet Lord (Ultra Extended Mix) is approximately three seconds; the working hypothesis is four beats per cut. At exactly four beats in three seconds, tempo would be 80 BPM (or 160 BPM with a half-time interpretation). Neither tempo nor beat phase has been measured on the actual local file.

## Next: beat detection (NYI)

Priority: derive musical timing before building the triptych scheduler. Analyze the actual soundtrack locally, not a web BPM estimate for a different recording or mix.

1. Decode audio (FFmpeg if needed) and estimate onset strength, tempo and beat timestamps; evaluate librosa as an optional analysis dependency, separate from the lean composer.
2. Inspect tempo stability, half/double-tempo ambiguity, intro sections and confidence; listen against proposed markers. Beat detection is not downbeat, meter, chord-change or phrase detection.
3. Group beats into cuts (initial hypothesis: every four beats), with selectable grouping phase and optional offset. Retain exact detected timestamps rather than accumulate a rounded fixed interval.
4. Emit local beat and cue JSON, plus a simple diagnostic summary (estimated BPM, beat intervals, first/last cue, count, warnings). Keep raw detected beats separate from curated cuts. Allow hand corrections and reuse the cue sheet.
5. Feed the existing cuts.cues interface; compare fixed and detected cuts in Resolve. Test short excerpts, intros, variable tempo, and frame rounding; confirm that cues align by ear.
6. For triptych, one panel replacement per selected musical cue, with dwell spanning N cue intervals. For Reels, every selected cue can replace the entire picture. Grouping and duration may differ per output.

Proposed analysis CLI and options are NYI. Do not add a required compiled dependency to compose.py or assume Python 3.14 support for an optional analysis stack without verification. Prefer a separate opt-in analysis environment if necessary. No recording or actual beat results are committed.
