# Rolling triptych (NYI)

The Reel is a sequence of moments. The triptych is a confluence of moments: simultaneous observations coexist, one disappears and another arrives. A landscape video installation rather than merely a wide Reel.

## Geometry

4K UHD is 3840 × 2160. Full-height 9:16 footage is 1215 × 2160.

| Panels | Individual panel | Canvas occupied (no gutters) |
| --- | --- | --- |
| 2 | 1215 × 2160 | 63.28% |
| 3 | 1215 × 2160 | 94.92% |
| 4 | 960 × 1706.67 | 79.01% |

Three is the preferred layout: with 48px gutters and 49.5px outside margins, three exact-aspect full-height panels fit. For integer, even dimensions with exact 9:16, use 1206 × 2144, gutters 48, outer margins 63, top/bottom 8. Four requires smaller centered panels, approximately 227px above and below before gutters, or intentional cropping.

```text
+-------------------------------------------+
| +-----------+ +-----------+ +-----------+ |
| |           | |           | |           | |
| |     A     | |     B     | |     C     | |
| |           | |           | |           | |
| +-----------+ +-----------+ +-----------+ |
+-------------------------------------------+
```

## Choreography

Round robin: start with A B C, replace one panel every musical cut; other panels continue playing.

| Time | Left | Center | Right |
| --- | --- | --- | --- |
| 0 | A | B | C |
| 3s | D | B | C |
| 6s | D | E | C |
| 9s | D | E | F |
| 12s | G | E | F |

For N panels and replacement interval T, established clips dwell N × T seconds (3 panels × 3s = 9s; 4 × 3s = 12s). Initial clips have staggered shorter dwell, final clips truncate at film end. Each panel is its own video track; one soundtrack plays continuously.

Candidate strategies: round_robin (preferred), random, simultaneous, ping_pong, oldest. Random and ping_pong can produce uneven dwell times. Preserve native playback speed initially; skip short clips rather than freezing or slowing them. Earlier replacement, freeze and speed changes are future alternatives, not defaults.

## Feasibility

For a 582.47-second soundtrack, total on-screen footage is approximately 9:42 single panel, 19:25 dual, 29:07 triptych, 38:50 four-panel. Aggregate source duration alone is insufficient: each individual recording must fit its assigned dwell, and chronology and uniqueness constrain selection. The observed November library has 261 portrait clips, with 246 at least three seconds; the count at nine seconds has not been established here.

Separate Reel and triptych YAMLs can use different lengths, cut spacing and music excerpts. Do not force the triptych to fill the full soundtrack if the material cannot sustain it. Beat-derived cuts may vary the dwell times.

## Proposed YAML (NYI)

~~~yaml
composition:
  duration: music
  sequence: chronological
  seed: 42
  cuts:
    interval: 3.0
    offset: 0
  clips:
    selection: random
    trim: center
    allow_repeat: false
  layout:
    mode: triptych
    panels: 3
    replacement: round_robin
    gutter: 48
    background: "#000000"
    short_clip: skip
output:
  width: 3840
  height: 2160
  fps: 30
~~~

Do not run this expecting a triptych: layout is not implemented or validated by the current compiler. It would still generate a single video track. Reuse catalog, selection, music cues and reporting; extend scheduling to independent tracks with geometry and temporal occupancy. Verify Resolve positioning/scale import, or use a Resolve adapter or FFmpeg backend if OTIO does not convey spatial transforms reliably. Report per-panel utilization, total clip-seconds versus timeline seconds, unused media and feasibility. No rendered collage exists yet.
