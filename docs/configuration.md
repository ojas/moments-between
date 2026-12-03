# Configuration and reports

See [example.yaml](../compositions/example.yaml) for the supported configuration. Paths are relative to the repository root; time values are seconds unless otherwise noted.

| Key | Values / behavior |
| --- | --- |
| title, edition | Human-readable title and edition label |
| source.directory | Source directory |
| source.pattern | Case-sensitive glob, e.g. **/*.MOV |
| source.orientation | portrait, landscape, square, any; rotation metadata is considered |
| music.file | Local soundtrack |
| music.start | Start of soundtrack excerpt, seconds |
| composition.duration | Number of seconds, music, or media |
| composition.sequence | chronological (capture timestamp, filename tie-break/fallback), random |
| composition.seed | Repeatable random decisions |
| composition.cuts.interval | Positive seconds between cuts |
| composition.cuts.offset | Shift the periodic grid relative to the timeline |
| composition.cuts.cues | Optional JSON array of absolute soundtrack seconds; replaces periodic grid (including offset). Generate via analyze.py; see [musical timing](timing.md) |
| composition.clips.selection | random or first; selects sources independently of sequence |
| composition.clips.trim | center, start, random |
| composition.clips.allow_repeat | false by default; media mode always prohibits repeats |
| output.width, height, fps | Intended canvas and integer timeline frame rate; configure Resolve separately |

Capture timestamp strings may need normalization for mixed sources/timezones. Selection is constrained by slot length, uniqueness and ordering; variable-length slots may require a feasible ordered subsequence. Random selection with chronological sequencing gives a different selection for each seed while preserving chronological presentation.

## Duration

- Numeric: exact requested duration to nearest frame; fails if soundtrack or feasible footage is insufficient.
- music: use all available soundtrack after music.start, rounded down to whole frames. A final slot can be short. Fails rather than silently shorten.
- media: longest feasible prefix of the soundtrack cut grid, using each asset at most once. Stops at a cut boundary or soundtrack end; does not guarantee all sources are used.

Example Reel: duration: 60, interval: 3. Example full single-panel film: duration: music, interval: 3. Use different YAML files for different editorial intentions.

## Outputs

- output/media.json: scanned assets and metadata.
- output/<config-stem>.json: configuration, integer-frame cuts and shots.
- output/<config-stem>.otio: editable timeline.
- output/<config-stem>.report.json: planning status, media and music utilization, dropped sources and probe failures.

--scan-only writes catalog; --report-only writes catalog and report without replacing the OTIO or edit plan. A failed plan reports zero planned coverage; a previous successful timeline may still exist, so check status before importing.

Raw seconds count source durations; selected raw seconds count full durations of unique selected sources; picture seconds count actual timeline duration. Soundtrack coverage is used seconds divided by available seconds after music.start. Audio and picture durations match in the current single-track composer.

~~~sh
jq '.media.dropped | group_by(.reason) |
  map({reason: .[0].reason, count: length})' output/november.local.report.json

jq -r '.media.dropped[].file' output/november.local.report.json

jq '[.[] | select(.orientation == "portrait" and .duration >= 3)] | length' output/media.json
~~~

Reasons: orientation, too_short (shorter than the shortest planned slot), not_selected (could fit at least the shortest slot, not necessarily a normal slot), unplanned (failed plan). Probe failures are listed separately. A tiny final slot can make too_short less informative; use the catalog query above for regular-slot eligibility.

## Observed example

November 2026: 265 scanned, 261 portrait, 246 portrait clips at least 3 seconds, 2730.95 seconds raw. With a 582.47-second soundtrack, 3-second cuts, chronological sequence, random selection and seed 42: 195 selected, 70 unused (4 orientation, 66 not_selected), 100% soundtrack coverage. A 60-second version selected 20. These are observed local results, not bundled media or a universal guarantee.
