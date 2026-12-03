# Musical timing

## Fixed intervals and cue sheets

The compiler supports cuts.interval (seconds), cuts.offset, and cuts.cues (a local JSON list of absolute soundtrack timestamps). The cue list replaces the periodic grid; music.start is subtracted to locate cues within the excerpt. The beginning and end are always boundaries, quantized to the target frame rate. The YAML offset only affects fixed intervals; shift beat-derived cues in the analyzer instead.

## Analyze a soundtrack

Beat analysis is optional and local. The composer still only requires PyYAML. Install the optional analysis stack in the existing virtual environment if supported, or in a separate environment (Python 3.12 is a fallback if binary dependencies fail on Python 3.14).

~~~sh
pip install -r requirements-analysis.txt
python analyze.py music/my-sweet-lord.wav --start-bpm 80 --beats-per-cut 4
~~~

The analyzer decodes audio with FFmpeg, uses librosa's onset-based beat tracker, and writes:

- music/my-sweet-lord.beats.json: raw beat timestamps, detector/version, parameters, duration and timing diagnostics.
- music/my-sweet-lord.cues.json: plain array of absolute soundtrack seconds ready for compose.py.

The console reports estimated or forced BPM, median interval tempo, min/median/max beat spacing, first and last cues, grouping and median cut interval, with warnings for irregular spacing or untracked ends. These are diagnostics, not calibrated confidence scores. Tempo is globally estimated by default; variable-tempo tracking and automatic downbeat/phrase detection are NYI. Always audition alignment.

The observed cadence in My Sweet Lord (Ultra Extended Mix) is approximately three seconds; four beats per cut implies 80 BPM, or eight beats at 160 BPM. Neither has been measured against the actual file yet. Use --start-bpm as a hint, --bpm to force a tempo if the tracker locks onto the wrong metrical level. Compare output by ear. The detector does not identify bar starts.

## Refine without reanalysis

~~~sh
python analyze.py --from-beats music/my-sweet-lord.beats.json \
  --beats-per-cut 4 --phase 1 --offset -0.05 \
  --output-prefix music/my-sweet-lord-phase1
~~~

Phase is a zero-based beat index within the group (0–3 for four beats). Positive offset moves cues later, negative earlier. The analyzer does not invent beats before or after tracked events. Cues outside the soundtrack are discarded. The composer independently adds start/end boundaries; if the intro/outro is untracked it may create long slots. Add manual cues or choose a shorter excerpt where needed.

Regrouping writes only the cue file, leaving raw beats intact. Existing JSON is protected unless --force is supplied. For curated cues prefer a distinct filename, e.g. music/my-sweet-lord-curated.cues.json.

## Compose

~~~yaml
composition:
  duration: music
  cuts:
    interval: 3.0
    offset: 0
    cues: music/my-sweet-lord.cues.json
~~~

~~~sh
python compose.py compositions/november.local.yaml --report-only
python compose.py compositions/november.local.yaml
~~~

Compare cue-based and fixed-interval timelines in Resolve. Use separate Reel and triptych configurations; each may have distinct grouping, duration and music excerpt. In the rolling triptych (NYI), one panel is replaced per musical cue, with dwell spanning N cue intervals.

No audio is uploaded or committed. Actual song analysis and Resolve alignment require local audition.
