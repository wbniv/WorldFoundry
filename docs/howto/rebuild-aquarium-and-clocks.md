# Building the screensaver APKs

These commands build the development versions of Aquarium, WF Clocks, Seahorse
Grid, Planted Tank and the Advent Calendar. Building an APK does not establish visual, performance or
device acceptance.

The incremental dependency work is implemented and pushed. Its isolated test
outputs are not release APKs: build and freeze the intended revision, then
verify and deploy those artifacts on the target devices before release.

On Linux, install Docker, Task, Rust and Python 3. The Android SDK, NDK, Java and
Gradle are in the Android build image, not on your machine: the first APK build
makes the image (`task android-build-image` does it by hand). You need the shared
signing key at `~/.android/debug.keystore`; the build stops without it. Build
the project's Blender and Linux test container images using the instructions in
`docker/` and `docs/level-building.md`. Then:

```sh
task build-clocks-apk
task build-aquarium-screensaver-apk
task build-seahorse-screensaver-apk
task build-planted-apk
task build-advent-apk
```

The tasks update their level inputs and bundles before running Gradle. Aquarium
updates the canonical tanks, playable menu and Dream variants; Seahorse updates
its planted-tank source and Seahorse bundle; Planted builds its own level and
bundle; Clocks updates the clocks in `wflevels/clocks-menu.manifest`; Advent
updates its interactive and Dream levels and the `advent-assets` bundles. Each APK
task checks that its packaged bundle and applicable roster match the build
outputs. For multi-level Aquarium and Clocks packs, it also checks that every
packaged level contains the rotation timer. A missing-timer error means a
non-Dream level output was packed; rerun the corresponding update and build
after any concurrent level builds have finished. For Clocks, see [Verify clock rotation](#verify-clock-rotation).
The tasks unpack the bundled
Jolt archive when necessary.

Every task runs Gradle through `scripts/android-gradle.sh`, in the container. A
release APK that Gradle builds directly on a host fails the release gate
(check `container-build`), by design.

Gradle downloads itself and its dependencies on its first run, into the Docker
volume `wf-gradle-cache`. After that, set `WF_GRADLE_OFFLINE=--offline` for
the Aquarium, Clocks, Seahorse and Advent tasks to build without the network.
The Planted task always uses offline Gradle: on a new machine run
`task android-gradle-prime` first. Builds share that volume, so a second one
waits for the first. The release APKs are written to:

| App | APK |
| --- | --- |
| Aquarium | `android/screensaver/build/outputs/apk/aquarium/release/screensaver-aquarium-release.apk` |
| WF Clocks | `android/screensaver/build/outputs/apk/clocks/release/screensaver-clocks-release.apk` |
| Seahorse Grid | `android/screensaver/build/outputs/apk/seahorse/release/screensaver-seahorse-release.apk` |
| Planted Tank | `android/screensaver/build/outputs/apk/planted/release/screensaver-planted-release.apk` |
| Advent Calendar | `android/screensaver/build/outputs/apk/advent/release/screensaver-advent-release.apk` |

Signing uses the host's `~/.android/debug.keystore`, mounted read-only into the
container. A machine with another keystore makes APKs that do not install over
the existing apps, so copy the keystore rather than letting a tool create one. Freeze a copy and hash it before a device test; use the
[shared Chromecast coordinator](../device-coordinator.md) for installation
and testing.

## Incremental builds

`task clocks-update`, `task aquarium-update` and `task advent-update` update
changed levels and their bundles without packaging an APK. `task build-planted-level` updates the Planted
level and bundle. `task build-cd-iff-aquarium` also reuses the single Aquarium
bundle when its inputs have not changed. Each build node compares its source inputs, relevant options,
tools and outputs by content, with disposable state in
`build-docker/build-nodes/`. Missing state or outputs cause the affected node to
build. A changed level only repacks a bundle if the resulting bundle inputs
change. Gradle makes its own up-to-date decisions, and may still run inexpensive
configuration or native build checks on a no-change invocation.
If an explicit source input changes while its build command is running, or an
output changes while the result is being recorded, the node refuses to record
a fresh result; rerun the task after the edit finishes.

`task aquarium-level` and the individual `task aquarium-<tank>-level` tasks use the same incremental
tank nodes. They forward explicitly exported tank options, such as
`SHRIMP_COUNT`, and record those options as inputs. `WF_LEVEL_BUILD_HOST=1`
continues to run the individual level's host build directly; that manual path
does not use the incremental node.

`task minute-machine-level` and `task tide-harbour-level` update only their
respective clock using the same graph. `WF_LEVEL_BUILD_HOST=1` retains their
direct host build. The other clocks can be updated individually with, for
example, `bash scripts/clocks-levels.sh update lantern_bridge`; an individual
update does not repack the Clocks bundle. Use `task clocks-update` to update
the roster and its bundle.

Clock settings capability JSON has its own node: a missing or changed file,
or a change to its generator, can be repaired without rebuilding the Blender
scene. A missing or damaged actor map requires rebuilding its clock.
When a clock generator writes an asset before reading it back, list its path
relative to the clock directory in `generated-assets.txt` (one path per line).
The dependency scanner treats those paths as generated files, while tracking
the manifest and the authored inputs used to create them.

Aquarium, Clocks, Seahorse, Planted and Advent level nodes track the compiled schemas
for their exported object classes, together with the shared Actor, LevelObj and
LevelSettings schemas. If an export is missing or incomplete, the build falls
back to tracking all compiled schemas. The class list is refreshed after a
level build, and the generated Aquarium and Clock `.lev` files are checked as
outputs so missing or damaged exports are rebuilt. Advent also tracks its
authored level exports and scene files.
Aquarium, Clocks and Advent also check generated asset lists, referenced meshes
and textures, so the owning level can repair an intermediate before a Dream
variant uses it.

Clock source discovery follows local and audited shared Python imports,
including literal dynamic imports. It stops on an unrecognized import instead
of silently omitting it. Dutch Cuckoo Village uses the shared Cuckoo Village
Forth generator, and changes to it update both villages. The Corolla Gauge,
Cloudgate Gompa and Yule Lads' Cove nodes also track the Pillow version used to
generate textures, as does Dutch Cuckoo Village's house-atlas node. Every
Aquarium tank node tracks it too, because each tank's About card is cut with
Pillow (`scripts/aquarium_about.py`), so a Pillow update rebuilds all the tanks.
The Aquarium generator audits follow local Python imports and reject
unrecognized dynamic imports rather than silently omitting them. This covers
the shared tank generator and the Clownfish, Tiger Barbs and Discus family;
Thai Reef's package audit also fails on a missing imported module.

Advent has two level nodes (`advent-app`, `advent-dream`) and separate Dream
bundle, menu bundle and argument-file nodes under
`android/screensaver/build/advent-assets/`. A change to one level repacks only
the bundle that uses it.
Both levels come from one generator, so `scripts/advent_dependencies.py` lists
what a build reads: the generator and the local modules it imports (including
`wflevels/clock_common/sky_dome.py`), the texture files it names under
`wflevels/advent_24_buildings/textures/src`, and each level's own `build.sh`,
`textile.flags` and `-standalone.iff.txt`. `timeline.py` is the reference model
for the VM test and is not an input. The audit refuses an import it cannot place,
a texture that does not exist, and a texture name built at run time, so a new
dependency fails the build instead of going unnoticed; add a Blender or
container module to `EXTERNAL` in that script when it is deliberate. The
`ADVENT_*` knobs (FPS counter, texture and atlas probes) build separately named
review levels through `fps_build.sh`, `fps_app_build.sh` and the probe scripts;
`task advent-update` stops while one is set. Advent commits its `.lev`, `.blend`
and `actor-map.json` but not its engine files, so it has no `check` task.

`task clocks-regenerate` and `task aquarium-regenerate` explicitly rebuild the
full respective rosters. `task clocks-check` and `task aquarium-check` rebuild
committed inputs in a scratch tree and compare tracked outputs; these are
freshness checks, not incremental builds of the current working tree.

Aquarium, Clocks, Seahorse, Planted and Advent builds prepare a read-only schema view
before starting their level containers. Matching `.oas` sources are compiled
into `build-docker/schema-cache/`; the preprocessor records the includes each
schema actually reads, and unchanged schemas and views are reused. Checked-in
`.oad` files are not overwritten. A descriptor without a matching source is
copied from the checkout. The view is mounted over the schema directory inside
the build container; avoid configuring a second mount at that same path.
Planted, Advent, Clocks, Aquarium and Seahorse reuse the schemas proven by their
last successful level builds when their other inputs and outputs are unchanged.
The level nodes trace schema reads during a build and retry with newly needed
descriptors; the trace records direct reads for future builds. If the trace
cannot be trusted or the previous class list is unavailable, the task falls
back to the complete view. That fallback can still regenerate an unused
schema; bundles skip when their actual inputs are unchanged.
The preparation step also regenerates a native `.ht` header or object registry
when its recorded source dependencies change or its output is missing or stale.
It leaves matching generated files untouched, so a repeat build remains idle.
The generated native files in the checkout are build outputs; review and commit
any tracked changes along with the source change that caused them.

The dependency graph and its isolated build probes are recorded in the
[incremental build plan](../plans/2026-12-03-screensaver-incremental-builds.md).
Generated schemas can differ from the checked-in descriptors. In an isolated
Planted build, for example, regeneration changed the settings object's internal
MovementClass default from 0 to its class ID. Review the
[schema dependency diagnostic](../diagnostics/2026-12-03-schema-build-dependencies.md)
and verify the resulting build on the target device before release.

## A test pack with a chosen roster

To look at one or two levels on a device without the whole pack, build WF Clocks with a throwaway roster. Gradle takes the roster and the bundle from `-PwfClocksManifest` and `-PwfClocksAssets`; the shipped manifest and bundle are not touched.

| Task | What is in the pack |
|---|---|
| `task build-clocks-two-entry-apk` | Minute Machine twice, so the engine's chooser appears |
| `task build-clocks-tourbillon-test-apk` | This tree's Triple-axis Tourbillon beside the untextured one (`REF`, default `1802323e4`) and the code-painted one (`THIRD_REF`, default `ad17493c7`), to compare a change on a device |

Three things to know:

- **It is the shipped app's package,** so it replaces the full pack on the device. Install the full pack again afterwards, and check the installed hash.
- **`-PwfClocksAssets` replaces the whole assets folder.** Copy in the settings file of every level whose settings should work (`<stem>-settings.json`). Settings are looked up by level id, so only an entry under a level's real id has them.
- **A level under a new id has no loading picture and no settings.** Give the version you want to study the real id.

To write another, copy the tourbillon task: put each `<id>-standalone.iff` and a `clocks-menu.manifest` in a folder under `android/screensaver/build/`, pack it with `scripts/pack-clocks-bundle.py --manifest … --output … --no-link`, and pass both properties to `scripts/android-gradle.sh :screensaver:assembleClocksRelease` (paths in the repository are translated for the container).

## Building in a sparse worktree

A worktree that leaves out `docs/diagnostics/` and the plans' pictures needs three things before `assembleClocksRelease` works. It needs no SDK, `ANDROID_HOME` or `android/local.properties`: those are the container's.

1. `task vendor-unpack-archives` for the Jolt sources (the test-pack tasks depend on it).
2. `git sparse-checkout add /docs/diagnostics/reef-triangle-normal-2026-11-06/loader-probe.cpp`, which CMake compiles.
3. Every picture the build file names, or the loading-art step fails on the first one missing:

    ```sh
    grep -o '"docs/[^"]*"' android/screensaver/build.gradle.kts | tr -d '"' | sort -u | sed 's|^|/|' | xargs git sparse-checkout add
    ```

A folder pattern does not bring back pictures that an earlier `!…*.png` pattern removed: add the files, or `<folder>/*.png`. Stage new pictures there with `git add --sparse`.

## Verify clock rotation

Run `task clocks-rotation-check` before rebuilding to catch a bad direct
build while its output is still on disk. This read-only check follows
`wflevels/clocks-menu.manifest` and requires every listed standalone.
Use `task clocks-rotation-check -- --scripts-only` before generating missing
outputs, or `task clocks-rotation-check -- --staged` to check the Git index.

| Gate | What it checks |
| --- | --- |
| `task clocks-update` and `task clocks-regenerate` | Before building, each roster script passes the timer default and respects an explicit override. |
| `scripts/pack-clocks-bundle.py` | Before writing the bundle, each standalone has both timer markers. Custom manifests also get this check. |
| `task build-clocks-apk` | After packaging, the validator checks the roster, standalone bytes and timer markers per entry. |

For repairs use the level ID from the manifest. This example uses
Færy Garden. Finish any direct builds first so they cannot overwrite the
standalone during packaging.

```sh
bash scripts/clocks-levels.sh update faery_garden
task clocks-rotation-check
task build-clocks-apk
```

The targeted update enables rotation for the named clock. The next command checks
the whole roster. The APK task updates the bundle
and validates the packaged levels. To recheck the exact release file before
submission, run the following with the path to the APK being deployed.

```sh
WF_CONTAINER_IMAGE=android-build scripts/in-linux-container.sh python3 scripts/check-screensaver-apk-assets.py clocks android/screensaver/build/outputs/apk/clocks/release/screensaver-clocks-release.apk
```

The validator checks each entry separately for the timer and compares the
packed levels with the local standalones. A total marker count across the
bundle can hide a missing timer in one clock. If a plain rebuild breaks the
test again, see the [rotation FAQ](../level-design-troubleshooting.md#why-does-a-clock-play-alone-but-fail-the-rotation-check).
