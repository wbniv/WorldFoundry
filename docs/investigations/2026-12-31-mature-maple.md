# Should the mature Japanese maple stop deforming its trunk?

**Keep the wood joined for now.** On cast1 the normal maple held about **30 FPS** for most of the pond drift and rose to roughly **40 FPS** as the camera approached the tipper. Turning off all sway raised the matched mean from **32.13 to 32.29 FPS**. It left the slow stretches essentially unchanged. With foliage hidden, stationary wood was slightly slower in both runs.

![FPS by camera position for all six live settings. The lowest paired five seconds were 29.9 FPS with sway and 29.8 without. Wood alone reached a low of 40.1 in both cases.](2026-12-31-mature-maple/summary.png)

The [original plan](../plans/2026-12-31-maple-performance-and-variation.html) proposed separating the roots and lower trunk so their pose could be reused. These tests measure the existing combined wood actor and the entire tree. **The trunk alone has no separate switch.** No split-mesh speedup was measured.

## Where the difference showed up

Each cell is FPS across the same five seconds of camera movement, averaged across both passes. The two bank views come from the [earlier mipmapping comparison](../diagnostics/2026-12-31-maple/index.html). The last column is the lowest paired window for the normal maple in this test.

| Configuration | 10–15 s | 20–25 s | 37–42 s | 47–52 s |
|---|---:|---:|---:|---:|
| Normal maple | 30.0 | 39.9 | 30.0 | 29.9 |
| Sway off | 30.0 | 40.9 | 29.8 | 30.0 |
| Extra sprays off | 30.0 | 40.6 | 30.0 | 29.9 |
| Moving wood only | 40.7 | 42.9 | 40.4 | 40.3 |
| Still wood only | 40.4 | 41.6 | 40.3 | 40.3 |
| Tree hidden | 55.6 | 57.1 | 54.4 | 54.4 |

**The slowest views.** The normal tree's lowest individual five seconds were 29.8 FPS in each run. Disabling sway produced the same individual lows. With just wood visible, turning off sway changed the mean by −0.43 and −0.63 FPS. The paired wood-only low was 40.1 FPS either way. Two passes in fixed order give limited evidence about small differences. They give no reason to expect a useful FPS gain from freezing the base.

**Frame spikes.** The normal tree had 11 long frames out of 3,599 matched intervals, four in the first run and seven in the second. All occurred around **21–31 seconds**, during the faster tipper pass. Two clusters recurred near 24 and 28–31 seconds. Sway off and extra sprays off each had zero matched long frames. Moving wood alone had one, near 4 seconds in the second pass. Either switch changed enough work to remove the observed spikes. These counts cannot identify which operation caused them.

**The next experiment.** Keep mipmapping and the breeze on. Use the same moving camera to compare three layers separately with live controls. Test the 560-vertex early leaves, the 1,760-vertex primary tip cards and the 1,760-vertex extra sprays. Today **Leaves** hides all three and **Leaf sprays** hides only the last. Removing all foliage raised the matched mean from 32.13 to 41.08 FPS. Removing only the extra sprays reached 32.37. Test card coverage and card count independently before sacrificing density. The larger gap could reflect animation, draw work, pixel shading or a change in presentation cadence.

If the goal is fewer spikes, repeat the normal and no-spray laps in reverse order and examine the tipper pass first. The camera model puts every resting wood vertex outside the view from approximately 21.0 to 28.6 seconds. The script continues sending morph commands for enabled layers during this stretch. Check the complete wind-expanded crown bounds before trying to skip work out of view. A few leaves can remain visible after the wood leaves the frame.

## What the engine does at maturity

At age 120 the [director](../../wflevels/japanese_maple/director.py) has reached the final shape. Its five growth weights are all zero. The mature shape is the base mesh. A sixth weight still oscillates every four seconds with the wind. Each visible maple actor receives those six values plus three tint channels and one light multiplier.

The [morph deformer](../../wfsource/source/renderassets/mesh_deformer.cc) compares all ten values with the previous pose. If they match, it returns early. Turning Sway off at maturity under steady lighting exercises that shortcut. Visibility, drawing, script calls and other scene work still have a cost.

With Sway on, a change in wind makes the [evaluator](../../wfsource/source/renderassets/morph_deform.cc) visit every vertex in the actor. It sums all six position and shade targets, even the five whose weights have reached zero. All six shade tables on these meshes contain zero deltas. The deformer writes the resulting positions and colours, recomputes face normals and refreshes primitives. It does this at the actor level. Even a root with an exactly zero wind displacement belongs to the changing wood actor.

The [generator](../../wflevels/japanese_maple/tree.py) combines roots, the entire curved leader, boughs and fine twigs into one actor. The wood-only comparison exercises 2,919 vertices and 2,664 triangles. Freezing the bottom metre would touch only a fraction of those.

![The actual wood mesh at maturity with stem, roots, low boughs and other wood distinguished. Peak travel is measured from the resting pose.](2026-12-31-mature-maple/motion.png)

[Rotate the mesh and vary wind strength](2026-12-31-mature-maple/index.html#projection). Select **Stem and roots only** to see the bend of the leader. The optional 5× view exaggerates the displacement for inspection.

### What would a stationary base save?

The [mesh inspection](2026-12-31-mature-maple/wood.py) reads the exported positions, triangles and morph targets. It identifies the 33 rings of nine vertices in the main stem and the eight separate roots by their connected faces. The generator creates 7,001 vertices. After identical vertices are merged on export the four packed actors contain **6,999 vertices and 4,872 triangles**.

| Part | Packed vertices | Peak displacement from rest | Estimated peak on a 1080p view |
|---|---:|---:|---:|
| Eight roots | 160 | 0.38 mm | 0.06 px |
| Stem up to 1 m above the local origin | 110 | 3.69 mm | 0.62 px |
| Entire stem, including the lower metre | 297 | 51.63 mm | 9.61 px |
| Boughs and twigs | 2,462 | 84.17 mm | 17.93 px |

Each row gives a separate maximum. The [projection estimate](2026-12-31-mature-maple/projection.py) samples the [authored camera](../../wflevels/bamboo_tipper_pond/model.py) every tenth of a second. It compares each resting vertex to both wind extremes, using a 1920 × 1080 view, a 60° vertical field of view and the seed 42 orientation. Both endpoints must be in frame. It ignores occlusion and samples the extremes independently of the breeze phase. It estimates a motion envelope. The actual movement between consecutive frames is much smaller.

A cut near the first fork at 0.99 m would leave roughly **270 vertices** below it including the roots, about **3.9% of the tree**. That estimate uses height, so a cut along a complete ring will give a slightly different count. Each split also needs an additional actor and a shared boundary. A percentage of vertices cannot be converted directly into a percentage of frame time. Pinning the entire stem would suppress visible motion near the crown and could separate boughs from their attachment points.

## Test design

The [diagnostic director](2026-12-31-mature-maple/replay.py) uses the same release build for all conditions. The visible clock repeats 10:08 with its normal seconds hand, water, ripples, lantern and koi. Slow drift repeats the same camera spline. The maple starts at age 120, seed 42, 1× speed, with autumn leaves. Wind phase follows the same four-second cycle at each camera position. Show framerate and mipmapping stay on. All seven opaque pond textures have mip levels.

The director uses the actual wall minute modulo six to choose a row. It writes the existing live properties on change and checks the values every frame. The [desktop test](2026-12-31-mature-maple/check.py) verified all six combinations, the growth weights, the wind channel, layer visibility and successful deformation at the same camera position. The measurements come from cast1's presentation timestamps. The desktop captures serve as checks only.

| Slot | Tree | Sway | Leaves | Extra sprays |
|---:|---|---|---|---|
| 0 | Normal maple | On | On | On |
| 1 | Sway off | Off | On | On |
| 2 | Tree hidden | On | Hidden | Hidden |
| 3 | Extra sprays off | On | On | Off |
| 4 | Wood only | Off | Off | Hidden |
| 5 | Wood only | On | Off | Hidden |

The two wood-only laps remove all foliage. The extra-sprays test keeps the primary textured tips and early leaf pairs. It changes geometry, animation and covered pixels together. The hidden control still advances the maple clock. The clock uses the same visibility and settings checks in every state.

### Full runs and timing

Coordinator job **J‑f8b769e2325f** completed on chromecast-test-01 with a verified native release install, a three-second warmup per run and no recording. Both runs used the same APK. Its SHA-256 was `52f1ff77b922e75b3d650c41e25389a08b7ca698c096ce22cbd1240f35fbcf23`.

| Full run including switches | Frames | Mean FPS | Low 5 s FPS | Long frames | Worst frame in scanlines |
|---|---:|---:|---:|---:|---:|
| 1 · 368.15 s observed | 14,197 | 38.56 | 29.8 | 6 | 3,375 |
| 2 · 368.00 s observed | 14,459 | 39.29 | 29.8 | 9 | 3,375 |

Each full mean mixes all six states. The [analysis](2026-12-31-mature-maple/measure.py) uses SurfaceFlinger presentation timestamps. No sampling gaps or empty samples were reported. Frame costs are normalized equivalents at 59.94 Hz with 1,125 scanlines per refresh. Physical scanout was not measured. A long frame spans three or more refreshes after rounding. The 99th percentile was 2,250 scanlines in both full runs. The three long frames outside the matched windows occurred within the first second after a switch.

For matched results, align 360 whole seconds of each 368-second capture to the coordinator's wall-clock anchor. Group frames by minute slot and camera second. Drop two seconds at each end of each minute to separate switch and settling effects. That leaves 56 seconds per pass and 112 seconds per setting. Average the two counts at each camera second before finding the lowest rolling five seconds. Shifting the estimated alignment one second either way changed no matched mean by more than 0.01 FPS. Spike locations are approximate.

### Reproduce

The [benchmark scripts](2026-12-31-mature-maple/replay.py) create an isolated package with the suffix `.pondwood`. The ordinary pond assets, settings defaults and engine source are unchanged. The diagnostic build uses the existing [filter experiment's Gradle template](../diagnostics/2026-12-31-maple/filter.gradle). Run these commands at the repository root with the native desktop engine built in `build-docker/maple-engine`.

```sh
study=docs/investigations/2026-12-31-mature-maple
bash wflevels/bamboo_tipper_pond/build.sh
python3 "$study/replay.py"
scripts/in-linux-container.sh xvfb-run -a python3 "$study/check.py"
bash "$study/pack.sh"
python3 "$study/wood.py"
python3 "$study/projection.py"
```

Register the frozen APK as `pond-wood` through the [device coordinator](../device-coordinator.md). Use `task chromecast:profile DEVICE=chromecast-test-01 APP=pond-wood APK="$apk" WARMUP=3 DURATION=368 RUNS=2 ASYNC=true` with the printed APK path. Follow the job and download its evidence before analysing a new run.

Run `python3 "$study/measure.py"` to regenerate the interactive traces from the included [compressed frame intervals](2026-12-31-mature-maple/samples.json.gz). The archive retains both runs and their start offsets in the six-minute cycle. To import a fresh capture, pass `--evidence` with the folder containing `run-1` and `run-2`. That replaces the local interval archive and interactive traces. Run `python3 "$study/figures.py"` with Playwright and Chrome to check the controls and refresh the two figures. The projection script requires NumPy.
