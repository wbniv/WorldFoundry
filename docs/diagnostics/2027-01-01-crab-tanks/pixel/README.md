# Pixel 8 Pro · Crab Tanks · 1 January 2027

**119.95 rendered FPS across eight passes.** The lowest five-second reading was 118.3 FPS around seconds 35–40 of the second moving full-detail pass. The same section ran at 120.0 FPS in the other three moving passes. Both detail settings handled the busy eight-band sequence without a repeatable slowdown.

| Camera | Meshes | Rendered FPS in successive trials | Lowest five-second FPS in each trial |
|---|---|---:|---:|
| Moving | Full | 119.98, 119.82 | 119.9, 118.3 |
| Moving | Light | 119.99, 119.97 | 119.9, 119.9 |
| Fixed | Full | 119.94, 119.97 | 119.5, 119.6 |
| Fixed | Light | 119.98, 119.98 | 119.9, 119.9 |

[![All eight tanks during the Pixel replay](replay.png)](replay.png)

## What the counters measure

Job J‑a608d82bf8d3 ran the [shared replay](../reproduce.md) on a 2131 × 954 surface at 120 Hz. The moving and fixed sequences each ran full, light, light, full after 50 seconds of warm-up. Inputs were deterministic. The median triangle count was 23,188 for full detail and 11,326 for light.

The [engine log](wf.log.txt) covers every pass continuously. We divided total frames by elapsed time across 12 consecutive profiling windows per pass. The windows are approximately five seconds long. Their boundaries drifted by less than half a second from the scripted transitions, so a boundary window can include a few frames from the next pass.

The [coordinator summary](summary.json) flagged 351 gaps in display sampling across 535 seconds. Its raw 114.41 FPS figure counts missed observations against elapsed time. The standard replay analyzer correctly rejects this trace. We used the independent engine counters above and checked [presentation timestamps](presents-ns.json.gz) separately, excluding every interval bridging a sampling gap.

Observed display intervals covered 453.95 of the 480 replay seconds and averaged **119.95 FPS**. The longest observed interval was 3,373 scanlines at full detail and 1,230 at light detail, normalized to 1,125 scanlines per refresh at 120 Hz. These are equivalents calculated from timestamps. Physical scanout and spikes inside sampling gaps remain unknown.

Run `python3 docs/diagnostics/2027-01-01-crab-tanks/pixel/analyze.py` to reproduce all five-second bins, coverage and observed peak gaps. Job J‑f86557a95af0 restored the [normal build](../README.md#evidence) and verified its installed SHA-256.
