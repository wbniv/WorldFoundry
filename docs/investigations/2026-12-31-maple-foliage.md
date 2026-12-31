# What do the Japanese maple leaves cost on cast1?

**The full autumn crown held about 30 FPS along the banks, climbed to 40 FPS near the bamboo tipper and returned to 30 FPS.** Trimming the leaf cards raised the matched mean from **32.08 to 32.23 FPS**. The slowest five seconds stayed at **29.9 FPS**. Removing either half of the cards also left the slow stretches unchanged. Only removing both sets lifted the low to 39.9 FPS, at the cost of almost the entire crown.

![Moving camera traces for all six foliage options, both runs, matched FPS, low five seconds and long frames.](../diagnostics/2026-12-31-maple-foliage/fps.png)

**Keep the default Square cards, all three foliage layers, sway and mipmapping.** Trimmed keeps a similar silhouette and produced fewer long frames, but the difference varied between runs. The new live switches let you try it in either level. To pursue a sustained gain, test how few shoots can preserve the silhouette between zero and 440 cards. Use several densities with the same projected crown size and compare them against Square on the bank views.

## Where performance changes

Each entry is FPS at the same point in the moving camera path, averaged across both passes. The 6–11 second window is a lowest five-second stretch for the default. The views at 10–15, 37–42 and 47–52 seconds match the earlier pond tests. The tipper pass is faster even though the longest frames cluster there.

| Visible foliage | 6–11 s | 10–15 s | 21–31 s | 37–42 s | 47–52 s |
|---|---:|---:|---:|---:|---:|
| Square | 29.90 | 29.90 | 40.25 | 30.00 | 29.90 |
| Trimmed | 29.90 | 29.90 | 40.65 | 30.00 | 30.00 |
| Early leaves off | 30.00 | 30.00 | 40.45 | 30.00 | 29.90 |
| Tip leaves off | 30.00 | 30.00 | 40.35 | 29.90 | 30.00 |
| Leaf sprays off | 30.00 | 29.90 | 40.35 | 30.00 | 30.00 |
| Both card sets off | 40.30 | 40.10 | 40.95 | 40.50 | 40.10 |

**Long frames.** Square had 14 in 3,593 matched presentations, eight on the first pass and six on the second. Trimmed had eight in 3,610, split seven and one. Both options reached 3,375 scanlines. Removing just tips or just sprays reduced the count to one per pass. Each also opened visible gaps in the crown. There are too few repetitions to rank small differences confidently.

**The tipper pass.** All 14 Square spikes occurred between 20.35 and 31.69 seconds. Five landed inside the estimated interval when the whole tree was outside the camera view. The director still sends pose updates then. A useful follow-up is to measure a conservative visibility check with those updates suppressed while the tree is fully outside the view. That experiment could explain some spikes. It would have little opportunity to improve the slower bank views where the tree is visible.

### Both complete runs

| Run | Mean FPS | Slowest 5 s | Elapsed window | Long frames | Worst in scanlines |
|---|---:|---:|---|---:|---:|
| 1 | 33.37 | 29.4 | 363–368 s | 21 | 3,375 |
| 2 | 33.39 | 29.8 | 0–5 s | 11 | 3,375 |

These means mix all six states. The first run ended at 367.90 seconds of observed presentations, so its last bin was slightly short. The second covered 368.12 seconds. Both full runs reached 2,250 scanlines at the 99th percentile. All scanline values are normalized equivalents at 59.94 Hz and 1,125 scanlines per refresh. Physical scanout was not measured. A long frame spans at least three refreshes after rounding.

The coordinator reported no sampling holes or empty samples. Two long frames fell outside the matched windows, both in the first second of a minute. Shifting the camera alignment by one second in either direction changed each matched mean by less than 0.01 FPS. The spike locations are approximate.

## Which foliage changes?

[Compare all six moving traces and both complete runs](../diagnostics/2026-12-31-maple-foliage/index.html). Drag the five-second window along the camera path or choose one pass at a time. The [earlier trunk study](2026-12-31-mature-maple.html) found little benefit from disabling sway. Here the trunk stays joined and the breeze stays on.

![The same desktop pond view at 10:08:11 with all six foliage configurations. Removing either card set opens gaps in the crown.](../diagnostics/2026-12-31-maple-foliage/crowns.png)

In **Bamboo Tipper and Pond** and the **Garden** detail of **Japanese Maple**, open **Tree**. Leave **Leaves** on and select **Autumn**. The three visibility switches act independently. **Leaf cards** changes the geometry of the last two layers together. Winter and the master Leaves switch can still hide all foliage. Full detail in the standalone level uses its own mesh.

| Slot | Early leaves | Tip leaves | Leaf sprays | Leaf cards | Visible cards | Foliage vertices |
|---:|---|---|---|---|---:|---:|
| 0 | On | On | On | Square | 880 | 4,080 |
| 1 | On | On | On | Trimmed | 880 | 4,080 |
| 2 | Off | On | On | Square | 880 | 3,520 |
| 3 | On | Off | On | Square | 440 | 2,320 |
| 4 | On | On | Off | Square | 440 | 2,320 |
| 5 | On | Off | Off | Square | 0 | 560 |

The early pairs have individual blades. Each tip or spray uses a four-vertex card with a cutout texture. Slot 5 still draws the early leaves. The [director](../../wflevels/japanese_maple/director.py) advances the same growth clock in every slot and sends pose updates only to visible layers. Removing cards changes vertex work, drawing and coverage together.

### Measuring the trim

The [generator](../../wflevels/japanese_maple/tree.py) keeps the same shoot texture, scale and attachment. Its 256 × 256 square becomes a trapezoid. The wide edge starts 20 texels below the top. The base loses 30 texels on each side. Its area is (256 + 196) × 236 / 2 = 53,336 square texels, **18.62% less** than the original 65,536. That is a geometric area change before wind and perspective. It cannot predict the number of pixels shaded on screen.

The [Blender check](../../wflevels/japanese_maple/check_garden.py) verifies two texels of clearance around every cut, tests all nontransparent texels and checks the geometry across the growth poses. Both options keep 7,001 active Garden vertices and 4,872 triangles with all layers enabled. Storing both sets for live comparison adds 512 KiB to the packed pond and 516 KiB to Japanese Maple. The [level guide](../../wflevels/japanese_maple/README.md#isolate-the-foliage) explains how to preview them in Blender.

### When the camera looks away

The [visibility check](../diagnostics/2026-12-31-maple-foliage/visibility.py) uses the packed vertices, both wind extremes and the authored slow camera path at 60 samples per second. It models a 16:9 view with a 60° vertical field of view and seed 42. At each sample it tests whether one side of the camera frustum excludes every vertex at both extremes. This also excludes intermediate linear wind poses and the triangles between the vertices.

| Mesh | First excluded sample | Last excluded sample |
|---|---:|---:|
| Early leaves | 18.95 s | 30.95 s |
| Joined wood | 21.02 s | 28.52 s |
| Square tips | 21.88 s | 27.85 s |
| Square sprays | 21.82 s | 28.03 s |
| Trimmed tips | 21.83 s | 27.87 s |
| Trimmed sprays | 21.73 s | 28.10 s |
| Entire tree including both alternatives | 21.88 s | 27.85 s |

The trunk alone gives an unsafe visibility test. The tips can extend into view later and return earlier. These estimates ignore occlusion, transparency and camera smoothing. They do not measure renderer culling. A different seed, camera, aspect ratio or growth pose can change the interval.

## Measurement and reproduction

The diagnostic repeats 10:08 with normal tipper motion, lighting, water, koi and ripples. Each minute repeats the same slow camera spline and four-second wind phase at age 120, growth speed 1×, seed 42. Autumn, wood, sway, the FPS counter and mipmapping stay on. All seven opaque pond textures have mip levels. Leaf cutouts use their original texture. A test-only script selects the live settings by wall minute modulo six and reads them back. The desktop checks verified all six states at the same camera position. Neither ordinary release cycles through settings.

The [analysis](../diagnostics/2026-12-31-maple-foliage/analyse.py) groups SurfaceFlinger presentation intervals by their end times. Each pass starts after a three-second warmup. Use the wall-clock anchor to align 360 whole seconds inside each 368-second run, then exclude the first and last two seconds of every minute. That leaves 56 seconds per pass and 112 seconds per setting. Average counts at the same camera second before finding the lowest rolling five seconds. The full traces include switches and settling. The two runs use a fixed cyclic order, so small differences can reflect run order or clock alignment.

### Reproduce locally

Run from the repository root. The desktop checks use the native engine in `build-docker/maple-engine`. The visibility model needs NumPy. The report figures use Playwright and Chrome.

```sh
d=docs/diagnostics/2026-12-31-maple-foliage
python3 "$d/analyse.py"
python3 "$d/figures.py"
```

The [compressed intervals](../diagnostics/2026-12-31-maple-foliage/samples.json.gz) contain the two presentation traces and their offsets in the six-minute cycle. To rebuild the levels, cameras and frozen APKs, run the following commands.

```sh
bash wflevels/bamboo_tipper_pond/build.sh
bash wflevels/japanese_maple/build.sh
python3 "$d/foliage.py"
scripts/in-linux-container.sh xvfb-run -a python3 "$d/foliage.py" --check
python3 "$d/figures.py" --crowns
OPENBLAS_NUM_THREADS=1 python3 "$d/visibility.py"
bash "$d/pack.sh"
```

For another cast1 run, use the [coordinator](../device-coordinator.md) with the frozen diagnostic APK. Assign the returned job ID to `job`, follow it and download its evidence. Importing new evidence replaces the local interval archive and chart data.

```sh
apk=$(cat build-docker/maple-foliage/pondfoliage.path)
task chromecast:profile DEVICE=chromecast-test-01 APP=pond-foliage APK="$apk" WARMUP=3 DURATION=368 RUNS=2 ASYNC=true
read -r -p "Coordinator job ID? " job
task chromecast:watch JOB="$job"
task chromecast:evidence JOB="$job" OUT=build-docker/maple-foliage-profile
python3 "$d/analyse.py" --evidence build-docker/maple-foliage-profile
python3 "$d/figures.py"
```

### Verified cast1 builds

The coordinator verified the installed SHA-256 of each APK against the frozen input on chromecast-test-01. The two ordinary release checks each launched the level for 12 seconds. Both used a 1920 × 1080 viewport. The coordinator ended the test sessions after capture.

| App | Coordinator job | Frozen APK SHA-256 |
|---|---|---|
| Foliage benchmark | J‑485b46274f53 | `4fd373ea2c8fcf96f72fa4c162c061cbd63fdca09f0c284663e8bd716efb9b8f` |
| Japanese Maple | J‑1ea9813bb000 | `69c006d3fb7ac7ba027da3343cd7d51abe1ac1e3b6d548db09bb92d701f794aa` |
| Bamboo Tipper and Pond | J‑d2cc2356c97b | `bf9aa5a174804a2c04087337dbc154a44ca951547b0dab39ef1bf1385fcd39b2` |
