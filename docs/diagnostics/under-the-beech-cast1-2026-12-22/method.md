# Reproducing the Under the Beech Cast1 profile

Use the [shared coordinator](../../device-coordinator.md) for every device operation. Run from the repository root. The measured level was introduced in `0c491a040`. The reference APK was frozen after `e40fd8e89` with the corrected Færy Garden timer. Its SHA-256 is recorded in [base.json](base.json).

## What the test changes

The [scratch builder](prepare.py) creates two copies of the same level in one temporary WF Clocks APK. It touches only generated assets under the scratch directory. The app ID remains `org.worldfoundry.game.clocks`, so installing it temporarily replaces the regular app on Cast1. The two diagnostic IDs have no previously saved level settings. Neither writes to the user's normal clock settings.

Both entries run the existing `bb-wide` view from the accelerated tour, looking from (−26, −41, 32) toward (0, 0, 1). The script holds winter and solar noon while the wall clock, snow and character animation continue. It feeds the four test values to the same `bb-houses` getter used for the Houses slider in the regular level. The test changes the effective count live. It does not automate the settings UI. At zero, the ordinary gates hide the cutaway too. All sites stay loaded.

| Device second within minute | Effective Houses |
| --- | ---: |
| 00 to <15 | 0 |
| 15 to <30 | 25 |
| 30 to <45 | 50 |
| 45 to <60 | 100 |

The Full and Auto entries differ only in the existing Scene resolution field. Each launch starts a new sweep at the current wall second. The rest of the level uses authored defaults, including light snow, moderate accumulation, icicles, bloom with three levels, compact composite, distant-light culling and the FPS display. The diagnostic enables the existing `--frame-profile` option. No engine patch is required.

## Build

Start with the verified regular APK at the path below. Retain that exact file for restoration. Use a fresh scratch directory with a built `.lev` and its meshes. The release and diagnostic variants both use the same Gradle output path. Freeze each before building the next.

```bash
set -eu
d="$PWD/build-docker/beech-repeat"
report=docs/diagnostics/under-the-beech-cast1-2026-12-22
mkdir -p "$d"
cp -r wflevels/gnome_cuckoo_village "$d/"
python3 - "$d" <<'PY'
import json, sys
from pathlib import Path
d = Path(sys.argv[1])
recipe = dict(app="clocks", workflow="profile", apk=str(d / "release.apk"),
              intent={"extras":{"org.worldfoundry.screensaver.LEVEL":"gnome_cuckoo_village"}},
              warmup=15, duration=30, runs=1)
(d / "base.json").write_text(json.dumps(recipe))
PY
cp android/screensaver/build/outputs/apk/clocks/release/screensaver-clocks-release.apk "$d/release.apk"
python3 scripts/check-screensaver-apk-assets.py clocks "$d/release.apk"
python3 "$report/prepare.py" "$d"
(cd android && ./gradlew :screensaver:assembleClocksRelease --offline --max-workers=4 \
  -PwfClocksManifest="$d/clocks-menu.manifest" -PwfClocksAssets="$d/assets")
cp android/screensaver/build/outputs/apk/clocks/release/screensaver-clocks-release.apk "$d/profile.apk"
(cd android && ./gradlew :screensaver:assembleClocksRelease --offline --max-workers=4)
sha256sum "$d/"*.apk
```

## Measure and restore

Check `task chromecast:queue`. For each of `base`, `full` and `auto`, submit one recipe in that order. Use the returned job ID for the watch and evidence commands. Finish the two diagnostic launches before restoring the regular APK. If testing stops early, still restore it.

```bash
name=base
task chromecast:profile DEVICE=chromecast-test-01 APP=clocks RECIPE="$d/$name.json" \
  LARGE_APK="$(stat -c %s "$d/release.apk")" ASYNC=true
task chromecast:watch JOB="$job"
task chromecast:evidence JOB="$job" OUT="$d/$name"
```

```bash
task chromecast:submit DEVICE=chromecast-test-01 APP=clocks WORKFLOW=install \
  APK="$d/release.apk" LARGE_APK="$(stat -c %s "$d/release.apk")" ASYNC=true
task chromecast:watch JOB="$restore_job"
task chromecast:evidence JOB="$restore_job" OUT="$d/restore"
```

Verify the installed hash in the receipt. Copy [measure.py](measure.py) to the scratch directory and run `python3 "$d/measure.py" "$d/base" "$d/full" "$d/auto"` to regenerate the evidence there.

## Timing

The coordinator samples actual SurfaceView presentations. Ignore startup and settling. The analyzer requires overlapping samples with no reported holes. It aligns the once-per-second director markers in the device log with the monotonic frame profiler window ends, then counts presentations over seconds 2 through 13 of each complete 15-second phase. The two seconds on either side exclude transitions and uncertainty in marker timing. It uses only whole profiler windows at least one second inside the phase for counters. Frame profiler CPU sections are nested and exclude GPU execution and time blocked waiting for presentation.

Run [table.py](table.py) next to the three JSON files to regenerate both CSV summaries and the FPS chart. The CPU columns express equivalent scanlines per frame at 60 Hz and 1,125 scanlines per refresh. These normalized values use thread CPU time, not physical display scanout. For each count the CSV gives the arithmetic mean of the clean profiler window means. The director is included in update.

Run `python3 docs/diagnostics/under-the-beech-cast1-2026-12-22/geometry.py` from the repository root for [mesh counts](geometry.py). It reads exported triangle records grouped by visibility mailbox. These are pre-culling geometry counts. Some groups are mutually exclusive.

The unmodified scratch build of the original level, including About art and the rotation timer, matched the release standalone SHA-256 `c8b2b72625e12e653e832a1e5fa4ff0fe52031a53be9a7097a954b2144b59dca`. The two APKs had byte-identical `classes.dex` and `libwf_dream.so` for both ARM ABIs.

## Native pre-culling repeat

Use the release assets from `5f4114c99` for the [native baseline](native/README.md). Follow the build above with `python3 "$report/prepare.py" "$d" --native`. Keep the release recipe as `base.json` for the builder. Check that the diagnostic APK contains byte-identical classes.dex and native libraries. Submit **base**, **full**, **stress** in order. Download base into `"$d/release"`, full into `"$d/full"` and stress into `"$d/stress"`. Restore the release and verify the installed hash as above.

Stress holds all 100 sites at second 128 on the second district route for 60 seconds. This changes the view and locks the count while retaining the Full sweep's winter and noon settings. Check the BH markers and the surface, viewport and scene dimensions. The release uses the saved settings path. Do not infer its exact house count from the schema.

Run this from the repository root. The output goes to a separate native directory so the original resolution experiment remains available.

```sh
python3 "$report/native.py" "$d/release" "$d/full" "$d/stress"
```

For each run the analyzer prints mean FPS, five-second windows and thermal snapshots. Wide rows show house count, individual 11-second means, combined mean and counters. Counter columns are total CPU, update and render in normalized scanlines at 60 Hz with 1,125 scanlines per refresh, then draws and submitted faces. These are frame-window means, independent of physical scanout.

## Isolate one setting per launch

Use the same scratch build with `python3 "$report/prepare.py" "$d" --switches`. This option holds the wide view, winter at noon and 100 active house sites. The seven entries share one release APK and retain the ordinary live settings fields. Each variant changes one initial value on the exported settings object. Compare each standalone IFF with the reference before packing or submitting. For this build each variant differs by exactly one byte. Confirm that classes.dex and all native libraries match the standard APK.

The coordinator can select a clock for a foreground profile. The Clocks launcher does not replay live menu edits from the profile recipe, so each state uses a separate launch. This leaves restart variation in the comparison. Each recipe includes 15 seconds of warmup and 60 seconds of measurements. Follow the same coordinator procedure above in this order.

| Recipe | Changed field | Difference from reference |
|---|---|---|
| reference | None | Normal lighting and weather |
| nobloom | Bloom | Disable filtering, retain composition |
| oneblur | Bloom quality | One level instead of three |
| nosnow | Snowfall | Disable falling flakes, retain settled snow |
| noice | Icicles | Hide house icicles |
| nomip | Mipmapping | Disable sampling on a level with no generated mip chains |
| norange | Cull distant lights | Disable the shader's light range shortcut |
| reference | None | Repeat to check drift, save as repeat |

Name each evidence directory after its recipe, using `repeat` for the last one. Append one space-separated pair of directory name and coordinator job ID per line to `"$d/jobs"`. Restore the verified release. Run `python3 "$report/switches.py" "$d"` to produce the [observations](native/switches.json). The analyzer checks the launch intent, APK identity, continuous samples, dimensions, lighting allocation and 100-house markers. CPU and draw means use whole profiler windows inside the presentation interval. A level count of three in the no-bloom log refers to allocated targets. The shader's filter loop tests intensity independently.

## Mipmapped texture trial

Use a fresh scratch directory. Follow the build procedure above through preparation of the release APK and base recipe. Put the unmodified copy of the level in `plain` and generate a separate textured export. Avoid reusing the directory of another experiment.

```bash
level=gnome_cuckoo_village
cp -r "wflevels/$level" "$d/plain"
mkdir -p "$d/$level"
WF_LEVEL_DIR="$d/$level" WF_BEECH_TEXTURES=1 \
    blender --background --python-exit-code 1 --python "wflevels/$level/generate.py"
cmp "wflevels/$level/$level.lev" "$d/$level/$level.lev"
python3 "$report/prepare.py" "$d" --mips
python3 "$report/verify_mips.py" "$d"
```

Build the diagnostic APK with the custom manifest and asset directory as above. The plain entry must match the untextured reference standalone. The other two entries share all six maps and the same mip chain. Only the Mipmapping byte differs. The global setting selects base-only or mip-filtered sampling without changing the resident pages. The [verifier](verify_mips.py) checks all six texture records, the page data in the IFF and the control byte.

Use the shared coordinator to profile the following sequence in the foreground on Cast1. Keep each launch separate and record the corresponding job IDs as above.

| Evidence directory | Recipe | Materials | Mipmapping |
|---|---|---|---|
| plain | plain | Original | On, no eligible textures |
| linear | linear | Textured | Off |
| mips | mips | Textured | On |
| mips2 | mips | Textured | On |
| linear2 | linear | Textured | Off |

Restore the regular release and verify its installed hash. Run `python3 "$report/switches.py" "$d" --mips` to regenerate the [texture measurements](native/mips.json). Pair the first two textured launches, then the reversed pair. Treat any comparison against plain as a comparison of the entire material change. Filtering alone is isolated by comparing the two textured states.

## Render timers

Build the diagnostic manifest with the same reference and nobloom entries from the switch test plus full from the house sweep. Package the three unchanged standalone files. In the diagnostic asset directory replace the line `--frame-profile` with `--render-profile`. The latter implies the former. Use identical native libraries and Android bytecode for the two builds. Verify that only the diagnostic APK requests profiling. Use the shared coordinator as above and restore the original release after collecting evidence.

Run reference, nobloom and full in the foreground. Use 15 seconds of warmup, 60 seconds of measurement for each fixed 100-house launch and 135 seconds for the rotating house counts. Check the actual scene size, surface size, lighting levels, device markers and presentation samples.

```sh
python3 "$report/render_costs.py" "$d/reference" "$d/nobloom" "$d/full"
```

The [analyzer](render_costs.py) verifies that the CPU sections add up to the sampled render total. It also checks that sampled, control and GPU probe frames together match the existing render CPU timer for each five-second profiler window. The fixed views use complete windows inside the measured interval. The sweep uses the guarded house-count windows from the original procedure.

- `render-samples` reports three frame counts and the sums of their outer render thread CPU times. Divide each by its own count. The GPU probe frame CPU total includes query management. The control frames lack detailed timing probes.
- `render-cpu` reports exclusive sums for CPU sample frames. The clock is read at section boundaries. Nested sections pause their parent. Sampling adds overhead, especially to short operations repeated hundreds of times per frame.
- `render-gpu` reports completed scene, blur and composite queries in the scene lighting path. The timestamp belongs to the sampled frame and allows delayed results to be assigned to its window. The blur interval is zero when the filter loop is skipped. On Android the path requires the disjoint timer query extension and rejects disjoint observations. The profiler never blocks for pending results. Missing samples remain unavailable.
- Report normalized scanlines at 60 Hz and 1,125 scanlines per refresh. The values are time equivalents independent of physical scanout. Do not add GPU results to thread CPU totals.

| CPU section | Work charged here |
|---|---|
| traversal | Room, light and actor list traversal, matte dispatch and remaining viewport work |
| lighting | Per-frame scene lighting setup and framebuffer preparation |
| actor | Visible actor dispatch, labels and camera work outside mesh rendering |
| transform | Mesh matrix conversion and setting the model view |
| static_mesh | Static eligibility, bake, material run setup and other cached mesh work |
| faces | Static face tests, survivor selection and counters |
| indices | Preparing surviving static indices for submission |
| stream | Streaming geometry, including its per-face tests and vertex preparation |
| state | Nonempty batch flush setup, uniforms, bindings and teardown |
| index_upload / vertex_upload | Buffer data calls for static indices and streamed vertices |
| draw | Scene draw calls inside the GL batch flush |
| bloom | Blur chain submission |
| composite | Resolve setup, final composite, optional scaling and state restoration |

## Fullscreen passes

Use the scratch build procedure above, substituting the following steps for the preparation command. The level compiler uses the isolated schema directory via `WF_OAD_DIR`. Normal builds retain the original Lighting view range.

```bash
cargo build --manifest-path wftools/oas2oad-rs/Cargo.toml
python3 "$report/prepare.py" "$d" --passes
```

Use `--frame-profile` alone to avoid the extra CPU section reads and GPU queries. Check that the release and diagnostic builds have identical native libraries and bytecode. Adjacent standalone IFFs should differ by one byte each. The extra diagnostic Lighting view values work on the modern GL renderer with Full resolution and profiling enabled. Values 0–3 retain their normal meaning.

| Launch | Bloom | Lighting view | Scene outputs | Final image |
|---|---|---:|---|---|
| filters | On | 0 | Color + emission | Three blur levels and composite |
| resolve | Off | 0 | Color + emission | Composite with no halo reads |
| color | Off | 4 | Color only | Same composite with no halo reads |
| direct | Off | 5 | Window | Raw linear scene with no composite |

The color test disables the second draw buffer and its clear. Its storage stays allocated for live switching. This isolates writes while the fragment shader can still use the emission calculation in the base color. Direct keeps the scene shader and lights, bypasses both offscreen targets and skips the final tone curve. The window may have a different format and depth buffer. This comparison includes all those differences. It cannot price the composite shader alone. Raw output is a diagnostic view and can appear darker.

Use the shared Cast1 profile workflow once per recipe in table order. Each visible run holds the wide winter view at noon with the FPS overlay. Start with 15 seconds of warmup, then collect 75 seconds. Houses alternate between zero and 100 every 15 seconds of wall time. The analyzer uses the middle 11 seconds of each complete visit, with at least two visits per count. It retains one-second observations per visit and five-second presentation rates across each launch. CPU windows use the earlier one-second margin. Compare like house counts across launches.

Save the verified evidence under the launch names. Run `python3 "$report/passes.py" "$d"` to validate the device, APK, launch, viewport, mode and windows and update [the measurements](native/passes.json) and [interactive comparison](native/frame.html#fullscreen). Check the queue before restoring the normal Clocks APK so a concurrent deployment is preserved.

## Frame pacing

This trial uses the merged lighting settings, authored lamp power and point power scale. Cast1 is the reference. Keep the HDMI modes in place. The hidden Maximum surface height field is 1080 for both devices and Scene resolution is Full. Check the actual surface, viewport and lighting target dimensions before comparing. A 4K output mode on Cast2 can still display a 1920 × 1080 application buffer.

Prepare a fresh diagnostic directory with `base.json` as in the first build. Build the schema tool as in the fullscreen test. Run `python3 "$report/prepare.py" "$d" --pacing` with Blender available. This regenerates the level in the scratch tree with the following controls.

- **Cottage groups** is a live three-way setting in the diagnostic Beech schema only. Individual keeps the usual site actors. Grouped switches to batches of five at 100 houses. Cycle runs the sequence below. Each batch has separate actors for houses, snow caps and icicles. Window emission uses the same control as the individual windows. Both sets stay loaded, so this measures a change in submission work and includes actor dispatch, culling and geometry setup. It cannot estimate production memory use or the cost of a single GL call.
- **Lighting view** selects normal lighting for `pace` and direct output for `raw`. The latter also turns off Bloom. Use direct output only as a diagnostic. It changes the color response.
- **Show framerate** stays on. The `--pacing-profile` flag includes frame counts and excludes the intrusive detailed render probes. Verify that the regular release carries no profile flags.

| Device second | Visible cottages | Scene draws | Faces submitted |
|---|---|---:|---:|
| 0 to <15 | Zero | 67 | 77,276 |
| 15 to <30 | 100 individual | 483 | 128,548 |
| 30 to <45 | 100 in groups of five | 181 | 128,548 |
| 45 to <60 | 100 individual | 483 | 128,548 |

Build once and freeze the APK. On each device run the two recipes in order with the foreground profile workflow above. Use 15 seconds of warmup and 135 seconds of measurement per launch. Keep evidence in `$d/cast1/pace`, `$d/cast1/raw`, `$d/cast2/pace` and `$d/cast2/raw`. Restore the normal APK through the coordinator. Run `python3 "$report/pacing.py" "$d"` to regenerate [the comparison](native/pacing.html) and [data](native/pacing.json).

### Clock boundaries

Each `frame-pacing` record contains two ordered arrays, steady wall time and thread CPU time in nanoseconds. In order, the timestamps mark the start of the active step, update start, update end, scene start, scene end, PageFlip start, EGL swap start, EGL swap end and PageFlip end. The Android swap is nested inside PageFlip. Difference adjacent marks to count it once. The interval to the next frame start includes the record write, remaining housekeeping and host scheduling. Setup before update includes input. Render setup covers RenderBegin. The interval after scene includes overlays, RenderEnd and HUD preparation. Missing EGL markers on non-Android backends are zero. Failed Android swaps and steps without presentation are excluded.

The analyzer selects whole frame intervals within each middle 11-second visit and independently counts SurfaceFlinger presentations. Frame and presentation samples share a time window. They have no shared buffer identifier. A difference between mean wall and thread CPU time includes descheduling and blocking. Only the part inside eglSwapBuffers is charged to that call. Neither the difference nor the swap duration measures pure GPU execution. Refresh-gap counts use the device's reported period. Timings use normalized scanlines at 60 Hz and 1,125 scanlines per refresh, independent of physical scanout.

## Window clear

Use a fresh copy of the normal built clock and `base.json` as above. Run `python3 "$report/prepare.py" "$d" --clear` with the schema tool built. Freeze the resulting single-entry APK with `--pacing-profile`. Submit `$d/clear.json` for each device using the foreground workflow. Save the evidence under `$d/cast1/clear` and `$d/cast2/clear`. Restore each original release and check the installed digest against the one recorded before profiling. Run `python3 "$report/pacing.py" "$d"` to regenerate [the comparison](native/pacing.html#clear) and [results](native/clear.json).

The scratch **Window clear** setting has three live values. **Early** clears color and depth in RenderBegin. **Deferred** waits until the composite binds the window, then clears color and depth before drawing the composite. **Cycle** alternates them every 15 seconds, starting with Early at device second zero. Only the scratch descriptor exposes this control. The normal clock stays on Early. Use the wide winter camera at noon, 100 individual houses, FPS visible, full 1920 × 1080 scene and normal three-level bloom. Keep the offscreen clear in both modes. The renderer falls back to an early clear for pillarboxing and when the full offscreen path is unavailable.

Allow 15 seconds of warmup and record 135 seconds. Retain the middle 11 seconds of every complete visit. Match each `window-profile` record to the frame start timestamp and verify the actual clear mode on every selected frame. Check the surface, viewport, lighting allocation, 483 scene draws and 128,548 submitted faces. Count independent SurfaceFlinger presentations to obtain FPS. The three nested intervals measure wall and thread CPU around the window glClear, the return bind and the final glDrawArrays. Subtract the clear from render setup in Early and from scene in Deferred before comparing the remaining work. Bind and draw are always part of scene. These probes issue no GPU fences. Their elapsed times can include unrelated scheduling delays.

## Scene workload

Start with the same scratch directories as the mipmap experiment. Copy the stock export to `$d/plain`, generate the textured export under `$d/gnome_cuckoo_village` and provide the standard `base.json`. The two exports use the same level description. Run `python3 "$report/prepare.py" "$d" --gpu`. The builder verifies all six mapped materials and all four mip page sizes in the sampling entry. Build and freeze a single release APK with the scratch assets and manifest. Confirm both entries and `--pacing-profile` in its assets.

Submit `workload.json` and `sampling.json` to the foreground profile workflow on each Chromecast. Follow the coordinator jobs and download their evidence to `$d/cast1/workload`, `$d/cast1/sampling`, `$d/cast2/workload` and `$d/cast2/sampling`. Restore the prior regular release through the coordinator unless a subsequent owner has taken over deployment. Run `python3 "$report/workload.py" "$d"` to update [the interactive comparison](native/workload.html) and [the measurements](native/workload.json).

### Controls

Both entries lock the wide winter camera at noon, with FPS visible, 100 individual houses, a 1080p surface cap, Full scene resolution, early clear, three bloom levels and the final composite. Animations continue. The scratch **GPU workload** field is live. Its normal value leaves the scene program and raster state unchanged. Only a profiling launch carrying that descriptor can select other values. The stock clock has no such field.

| Value | Mode | Change inside scene drawing |
|---:|---|---|
| 0 | Normal | Ordinary scene program |
| 1 | No local | Compile out fragment work for local and fixture lights, including visibility and reflection |
| 2 | No vertex | Send the existing vertex lighting switch as off |
| 3 | Unlit | Apply both lighting changes while retaining fog, material handling and emission |
| 4 | No texture | Disable material sampling with the texture-use uniform. Retain the texture binding and draw order |
| 5 | No blend | Disable blending on translucent batches. Preserve the depth write policy |
| 6 | Minimal | Output interpolated colour and opacity, with zero emission |
| 7 | Depth only | Mask both colour attachments during minimal scene drawing |
| 8 | Discard | Enable rasterizer discard during minimal scene drawing |
| 9 | Overdraw | Draw additively with depth rejection disabled, counting projected layers |
| 10 | Cycle | Alternate the stock scene modes every ten seconds |
| 11 | Texture cycle | Alternate Normal and No texture in the six-map scene every fifteen seconds |

The stock cycle is Normal → No local → No vertex → Unlit → Depth only → Normal → No blend → Minimal → Discard → Overdraw. Start phase follows device time. The 225-second recording follows 15 seconds of warmup. The sampling comparison uses 75 seconds after the same warmup. The same material splits remain in both sampling modes. Comparing these modes within that entry isolates material sampling much better than comparing the mapped level with the original.

### Interpretation and checks

Join `gpu-workload` records to frame intervals by start timestamp. Group consecutive frames by the actual mode. Score seconds 2 through 8 of stock visits and 2 through 13 of mapped visits, excluding the end boundary. Count presentations from SurfaceFlinger independently. Require at least two visits per mode and check the final surface, viewport, scene allocation, bloom, APK identity, house count and draw counts. Each frame records the batches that would ordinarily use a texture, alpha blending or alpha cutouts, even when a diagnostic disables that work. The scene counter excludes the separate matte draw.

The GL compiler may eliminate unused varyings and vertex work in the minimal, depth and discard programs. Drivers can optimize masked writes or discarded work. Bloom still runs on different image content. Results measure the response of the complete pipeline. The interventions overlap, so their FPS differences cannot be added or converted into an exclusive breakdown of GPU time.

### Reading the coverage view

For the desktop comparison, rebuild the stock scratch entry twice with GPU workload fixed to 0 and 9. Capture frame 12 from each using the desktop GL renderer at 1920 × 1080. The normal and coverage captures use the same camera and separate animation runs. The coverage view clears its first attachment and adds 1/16 per projected layer, with no depth rejection. Bright areas include surfaces normally hidden. Below the shoulder of the composite curve, a layer count of n appears with intensity sqrt(n / 16). For the histogram, exclude the FPS corner (x ≥ 1780 and y ≥ 1010). Compare the remaining pixels to thresholds halfway between successive integer layer counts before the square root. Only low counts through eight are needed. The final composite compresses high intensities.

### Authored local light ranges

Run `python3 docs/diagnostics/under-the-beech-cast1-2026-12-22/light_bounds.py` from the repository root with the stock level built. This reads the three visibility mailbox ranges for cottages, snow caps and icicles, checks for identity transforms apart from translation and converts the exported local boxes to world coordinates. It tests the nearest point on each box against each authored light sphere, independent of the light's power. The first pass tests just the two lanterns and the second includes every point light. The result describes the export pose. A runtime test would need current positions and conservative bounds for animation.


## Minimal gnome level

Use the [benchmark build and verification instructions](../../../wflevels/beech_bench/README.md). The [illustrated study](../../investigations/2026-12-22-gnome-benchmark.html) contains the object and script snapshot. Each timed run keeps the camera fixed and the plane, worker and sky settings enabled. The wall clock gates the visible features. Validate the 0, 1, 3 and 7 masks against the actual draw and triangle counts. Discard the first and last two seconds of each visit, then average full visits. The empty stage retains the lighting composite and FPS display.

The initial timed build had 15 objects. The crowd variant preserves all four rendered workloads with 4,014 objects. Keep those populations separate when reporting results. The first baseline preceded geometry sharing, so a comparison across these two builds also includes the cache code. Only one gnome is visible in either timed build. Use the separate desktop sweep for geometry sharing under load, where each visible actor adds a draw and 1,420 submitted triangles.

## Floor isolation

[Compare the four runs](native/floor.html) or [read the measurements](native/floor.json). Use the benchmark toolchain above. Save the regular Clocks APK and its hash first. Build four launch presets from **one** 15-object export. The generated settings descriptor, zForth director, level binaries and recipes live under the scratch directory. The stock clocks and the ordinary benchmark retain their defaults.

```bash
report=docs/diagnostics/under-the-beech-cast1-2026-12-22
d="$PWD/build-docker/beech-floor"
python3 "$report/floor_build.py"
(cd android && ./gradlew :screensaver:assembleClocksRelease --offline --max-workers=4 \
    -PwfClocksManifest="$d/clocks-menu.manifest" -PwfClocksAssets="$d/assets")
cp android/screensaver/build/outputs/apk/clocks/release/screensaver-clocks-release.apk "$d/profile.apk"
unzip -p "$d/profile.apk" assets/cd.iff | cmp - "$d/assets/cd.iff"
sha256sum "$d/profile.apk"
```

Rebuild the regular release without the asset overrides after freezing the profile APK. Follow the coordinator workflow above. Use `DEVICE=chromecast-test-01` and `APP=clocks`, submit each recipe from `$d` with `task chromecast:profile` and download the evidence into `$d/cast1/<recipe name without extension>`. Restore the previous Clocks APK through the coordinator and verify its installed hash. Run `python3 "$report/floor.py" "$d"` after collecting all four sets.

| Recipe | Live controls | Recorded seconds after 15 s warmup | Scored per visit |
|---|---|---:|---:|
| floor.json | Floor test = Shader cycle, GPU workload = Cycle. Hide the plane in the first Normal interval of the 100-second cycle. | 225 | 6 of 10 s |
| surface.json | Floor test = Surface cycle. Full → Short → Lamps off → Receive off. | 135 | 11 of 15 s |
| resolve.json | Floor test = Empty and floor, Bloom off. Keep the final composite. | 75 | 11 of 15 s |
| raw.json | Same toggles with Lighting view = Direct. Write linear colour straight to the window. | 75 | 11 of 15 s |

Hold the eye at (−6, −7, 1.55) and look toward (−6, −2, 1.26). Keep the FPS overlay on, Gnomes at zero, Sky off and Floor enabled. The 400 × 400 m plane sits at Z = 0.125. Short translates it by −202.5 m along Y. Lamps off sets both point power scales to zero. Receive off sets only the ground's local light receiver to zero. The director restores the other values each frame. Both standard runs keep three levels of bloom active.

The analysis checks the APK hash, surface, viewport, scene target when present, shader mode, draw and triangle counts and the absence of sampling holes. Each scored floor frame has one opaque draw, two faces and no material sampling. Empty frames have no scene draws. Use the per-frame shader marker for the 10-second cycle and BF wall-second markers for the 15-second cycles. Count SurfaceFlinger presentations in the middle of each visit. Average visits equally. Use complete engine frames for the timing breakdown. Totals describe elapsed time and thread CPU, without a hardware GPU timer.

For the desktop image check use the fixed wall clock and GL capture flags below. Compare the RGB images outside the FPS corner (x ≥ 1730 and y ≥ 1000). The full and short images use surface at 00:05 and 00:20 within the hour. Lamps off and Receive off use 00:35 and 00:50. For the shader cycle start at 00:05 and advance in 10-second steps through 01:35. For the two output modes use 00:05 and 00:20. Compare each picture with the full view and measure the first visible floor row against the empty centre column.

```bash
WF_WALL_CLOCK=12:00:05@0 SDL_VIDEODRIVER=offscreen engine/wf_game \
    -L"$d/beech_surface-standalone.iff" -width=1920 -height=1080 \
    --capture-frame=6="$d/surface-0005.png" --frame-step-smoke=12 --cycles=1 \
    --pacing-profile --vram-slot-width=2048 --vram-slot-height=1024 \
    --vram-perm-width=2048 --vram-perm-height=2048
```

## Light visibility

The ordinary Beech level now defaults **Rendering → Skip unreachable lights** and **Adaptive winter ground** to on. For this earlier comparison, leave **Adaptive winter ground** off throughout. Leave the pre-existing **Lighting → Cull distant lights** on. These controls have different scopes. **Skip unreachable lights** selects a GL program for a whole draw. **Cull distant lights** tests distance at each pixel of the full lighting program. Other levels can include `light_visibility.inc` in their settings holder. Without it the option stays off.

Build the desktop player and regular Beech export. From the repository root, prepare the private bundle as follows.

```bash
report=docs/diagnostics/under-the-beech-cast1-2026-12-22
d="$PWD/build-docker/beech-lights"
mkdir -p "$d"
cp -a wflevels/gnome_cuckoo_village "$d/"
python3 - "$d" <<'PY'
import json, pathlib, sys
d = pathlib.Path(sys.argv[1])
recipe = dict(app="clocks", workflow="profile", warmup=15, runs=1,
              intent={"extras": {"org.worldfoundry.screensaver.LEVEL": "gnome_cuckoo_village"}})
(d/"base.json").write_text(json.dumps(recipe))
PY
python3 "$report/prepare.py" "$d" --lights
bash "$report/check-visibility.sh"
```

Use the APK build and freeze commands from [floor isolation](#floor-isolation) with this directory and manifest. Rebuild the regular 25-clock release afterward. Submit all four profile recipes in the foreground on Cast1. Save the verified evidence under `$d/cast1/town`, `plane`, `townbase` and `planebase`, respectively. Restore the original package through the coordinator after the last run. Use `python3 "$report/visibility.py" "$d"` to update [the interactive comparison](native/floor.html#selection) and [the data](native/visibility.json).

| Profile | Camera and settings | Time after 15 s warmup |
|---|---|---:|
| town | Wide view at noon, winter, 100 houses, normal animations and lighting | 135 s |
| plane | Fixed benchmark view, plane enabled, Gnomes 0 and Sky off | 135 s |
| townbase | Same village with the option off throughout, separate memory snapshot | 35 s |
| planebase | Same plane with the option off throughout, separate memory snapshot | 35 s |

Use Full at 1920 × 1080, three bloom levels, normal compositing, early clear and FPS visible throughout. Keep static batching, whole-mesh frustum culling and all workload overrides off. The private **Light comparison** setting alternates off and on at 15-second boundaries, leaving the production menu unchanged. The timer records the mode actually applied and the draw and triangle counts using each program. Each complete visit drops two seconds on either end. Score SurfaceFlinger presentations in the remaining 11 seconds. Use complete frame pairs in those windows for mean elapsed and thread CPU scanlines. Thread CPU includes driver work on that thread. Its change measures the net effect, including any savings during submission.

The GL program binary lengths come from the driver when a variant first links. Variant 0 is the original program and 1 removes local illumination. A batched draw can use variant 5, which also retains the per-mesh transforms. The renderer stores the light boxes and cached locations once per backend. The field count includes that storage, one additional program handle and two flags, excluding alignment and the profiler. The CPU and GL mesh counters track separate storage. Use Android’s end-of-run PSS, RSS and GL mtrack for process context only. Both programs remain cached after the first change. A fresh control launch therefore measures a different resident set from an off interval within the alternating launch.

The pixel comparison script uses a fixed simulation rate, wall clock and frame number. It places the same lamp first beyond the right edge of the camera and then above the visible plane. The two positions must produce different images. For each position, toggling the option must leave the image identical. The script also compares four Beech views and Færy Garden with batching on and off. It uses a private garden descriptor and leaves the garden's normal settings alone.

## Lamp coverage

[Open the Cast1 study](../../investigations/2026-12-22-beech-light-coverage.html) · [Scored data](spill/results.json)

Start from the [light visibility](#light-visibility) setup through `prepare.py --lights`. The last prepared village is the fixed 100-house Townbase export. Run the following from the repository root with a fresh scratch directory, a desktop GL player, Python with NumPy and Pillow, and GL development headers.

```bash
report=docs/diagnostics/under-the-beech-cast1-2026-12-22/spill
d="$PWD/build-docker/beech-spill"
bash "$report/experiment.sh"
```

The [probe](spill/probe.c) records the active program, submitted indices and GL_SAMPLES_PASSED. It serializes GPU queries and is only for desktop coverage. Director markers count from 1 and capture frames count from 0. The ordinary frame at marker 94 corresponds to capture frame 93. Nine subsequent marker frames encode the actor ID by switching local reception off where each bit is set. Decode only draws that used the full program on marker 94. Check the 482 draw positions and all eight program masks against independent replays. This probe assumes this particular export, including its actor order, one primary light and one additional fixture. Recheck the generator layer names and indices before reusing it for a different build.

The [projection calculation](spill/rect.py) reads view, model-view, combined projection and light uniforms. It inverts the fragment shader’s position reconstruction. A second desktop replay clips every scene draw to the same GL scissor rectangle so that opaque occluders inside the region still participate. Count both full and clipped samples after depth testing. Independently compare entire RGB frames 10 and 93 with the FPS overlay hidden. The script checks each changed pixel against the rectangle. Three different quantities are reported separately — desktop sample counts, final image differences and device frame rate.

The private [benchmark builder](spill/build.py) reuses the existing receiver mailbox. Each switch writes only the 42 selected actor flags. The regular level and shader are unchanged. Freeze the APK with the [floor isolation](#floor-isolation) build commands using the directory above and rebuild the regular release locally. Use the foreground coordinator workflow with `DEVICE=chromecast-test-01`, `APP=clocks`, `RECIPE="$d/spill.json"` and the frozen APK size. Download its evidence into `$d/cast1/spill`. Restore the ordinary release through the coordinator, respecting any queued owner’s installation.

Run `python3 "$report/score.py"` to update the HTML data, PNG references and JSON. The scorer reads each SP mode marker against the next frame timing row. It counts Android presentations in eleven one-second bins starting two seconds after the first frame of each visit. It retains only complete timing intervals inside these bins, measures elapsed and thread CPU in scanlines normalized to 60 Hz with 1,125 scanlines per refresh, and checks for missing samples and changes in scene configuration. These timings are independent of physical scanout. The HTML analysis describes this specific capture. Review the text if regenerating with new evidence.

## Winter ground subdivision

[Compare ground layouts](../../investigations/2026-12-22-beech-light-coverage.html#ground) · [Measured data](ground/results.json)

Use the Beech export with the existing **Skip unreachable lights** support and pacing instrumentation. Build the private descriptors and levels from the repository root. The [trial generator](ground/generate.py) adds its actors after the ordinary director assigns actor IDs. It reserves visibility mailboxes 790 through 794 in this private build. The live **Ground layout** selector supports Original, Grid 4, Grid 8, Adaptive and Cycle. It leaves the production level unchanged.

```bash
report=docs/diagnostics/under-the-beech-cast1-2026-12-22/ground
d="$PWD/build-docker/beech-ground"
bash "$report/build.sh"
bash "$report/capture.sh"
bash "$report/views.sh"
WF_GROUND_SHARED_PIVOT=1 bash "$report/build.sh"
WF_GROUND_SHARED_PIVOT=1 bash "$report/capture.sh"
```

The four original ground boxes cover 600 × 400 m except for a separate 25 × 13 m cutaway. Intersect the boxes with each cell, preserve the existing outside walls and omit new internal walls. Original combines the ground and snow decorations. Each tiled variant uses one independent mesh per cell and one shared decoration mesh. All variants stay loaded together. The two 4 × 4 layouts both add 16 draws and 124 submitted faces. The 8 × 8 layout adds 64 draws and 412 submitted faces.

The uniform grids divide the full footprint evenly. Adaptive uses X cuts at −4, 6 and 16 m, and Y cuts at −13, −3 and 7 m. The resulting central four cells surround the primary lantern path in this view. The renderer chooses the lighting program for each cell as the lights and camera move. The grid does not move.

Follow the [floor isolation](#floor-isolation) build and freeze instructions with the **beech-ground** directory above. Repeat the same build, freeze and foreground profiling steps with **beech-ground-common** as the scratch directory for the shared-origin layout. Score this second run with `python3 "$report/score.py" --shared` to regenerate [the shared-origin evidence](ground/shared.json). Verify the private APK against the packed assets, rebuild the regular Clocks APK, then submit `$d/ground.json` through the foreground Cast1 coordinator workflow. Put verified evidence under `$d/cast1/ground` and coordinate restoration of the normal bundle. Run `python3 "$report/score.py"` to regenerate the data.

The 195-second capture follows 15 seconds of warmup. Each 15-second visit starts on a wall-clock quarter minute. The GT marker immediately preceding each frame timing record identifies the active layout and house count. Count SurfaceFlinger presentations from second 2 through second 13, excluding the endpoint. Score only complete windows. Each window must contain a counter record with the expected draws and submitted faces, with frustum culling and static batching disabled. Elapsed and thread CPU totals use complete frame pairs and normalized scanlines at 60 Hz with 1,125 scanlines per refresh, independent of physical scanout.

The desktop GL queries ran only for coverage. At frame 93 the original winter draw occupies index 473. In the tiled versions the decorations occupy index 480, followed by the tiles in X-major order and the final sky draw. Each result tuple contains index count, full program flag and depth-passing samples for the full program. The comparison includes decorations in both totals. The original run matched the prior lamp study’s reference image.

For image checks, use frame 10 and frame 93 at a fixed wall clock and simulation rate. Compare RGB values with the overlay hidden. Classify a difference larger than one channel step as an edge difference if an adjacent baseline pixel also differs from its centre by more than one step. In the wide view a pixel at (1544, 466) changed from snow to sky along the Y = −13 m boundary. A separate desktop replay with all tiles sharing the original mesh origin restored the snow pixel. The initial clock, burrow and lantern comparisons used the individually centred meshes. Each comparison used the same player for both images.


After building the production level, run `bash "$report/verify-level.sh"` to compare the original and shared-origin adaptive meshes in ten fixed-time views. The GL probe only counts draws in this pass. The output records the change in scene draws, changed pixels, then pixels changing by more than one channel step. The underground view has fewer submitted tiles because only a few have front-facing surfaces. The production selector uses mailbox 790 for the original and 791 for both the tiles and their decorations. Earlier Beech profiling recipes explicitly disable both new defaults to preserve their baselines.
