# Candle flicker spike: study captures (2026‑11‑22)

Captures from the Cuckoo Village candle-flicker spike, rescued on 2026‑12‑12 from the removed `candle-spike`
worktree archive (`candle-spike-local.tar`) before it was deleted. The decision and the design are in the
[candle flicker plan](../../plans/2026-11-22-cuckoo-village-candle-flicker.md). Option A (the flames swap between two
built shapes) shipped in the level; Option B (ten deformed `DFRM` curves driven by the same two-sine rule) stayed on
the branch `candle-flicker-spike` (tip `c44f37d6a`, on origin). The planned real visual comparison was never completed,
and Advent candles have since shipped separately, so treat these as historical evidence, not current renders.

| Folder | What it shows |
|---|---|
| `shots/swap-study/` | Option A: 12 frames from the near study camera beside one candle (flicker on the level clock) |
| `shots/deform-study/` | Option B: the same 12 frames with the deformed flame, plus `crop.png` |
| `shots/static-study/` | The static flame, the baseline for both (12 frames) |
| `shots/static-normal/`, `swap-aim/`, `swap-probe/`, `swap-warm/` | Single frames from aiming the study camera ("the candle is not centred" was still open at the branch tip) |
| `shots/flames-comparison.png` | The three flame styles side by side |
| `comparison/` | `flame-comparison.html` and `.mp4`, and the `f1`/`f2`/`check` stills |

Each `engine.log` is the engine's output for that capture run. The frames are 1.25 MB PNGs; neighbouring frames differ
only by flame shape. The built levels (`*.iff`) and build logs from the archive were regenerable and are not kept.
