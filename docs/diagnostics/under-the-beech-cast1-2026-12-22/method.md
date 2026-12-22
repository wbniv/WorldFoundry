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
