# World Foundry baseline

Reusable empty-scene level with a 200 × 200 floor, 1/10-unit grid, RGB unit axes,
coordinate labels, visible player, unit cube and 10-unit ruler. Source geometry
and actor defaults are generated here; no Snowgoons or adventure level is imported.

The reviewed editable scene is [baseline.blend](baseline.blend). Configuration
is in [baseline.json](baseline.json). Open the Blender file directly to edit
meshes, actor properties or collections. The `AUTHORING_ONLY` camera has no OAD
and is excluded from runtime export.

Prerequisites: Blender with this checkout's `wf_core.so`, Python/Pillow, and
built `iffcomp-rs`, `levcomp-rs`, `textile-rs`, `cdpack-rs`, `oas2oad-rs`,
`wf_attr_edit` catalog and `wftools/prep/prep`. Use the existing repository tool
build instructions. No native engine rebuild is needed for level-only work.

From the repository root:

```sh
task baseline:build
task baseline:verify
task baseline:check
```

Build exports the reviewed Blender file, compiles the level and its OAS sources,
attaches the Field types and Runtime settings owners' property catalogs and creates an isolated
`build/cd.iff`. Logs, receipts and native screenshots are under `build/`.
`baseline:check` starts and closes its own desktop runtime, uses port 7785,
and verifies native movement, release, grounding, collision, camera switching,
quadrant support and reset. It needs a working display and local socket access.
Debug-assisted position/heading setup is explicitly distinguished from the
input-driven movement it tests.

`task baseline:fresh` proves the committed outputs rebuild identically from their inputs;
`task test-baseline` runs the baseline and settings suites with their build outputs declared as
dependencies (see [docs/level-building.md](../../docs/level-building.md)).

```sh
task baseline:generate
task baseline:export
task baseline:diagnostics
```

Generate creates `build/baseline-generated.blend` and refuses to overwrite it.
It never regenerates `baseline.blend`. To replace a generated file deliberately,
use `generate.py --output <file> --overwrite`; export accepts `--export <file>`
independently. `build.py --blend <file>` builds manual edits without regeneration.

The textures are packed inside `baseline.blend`, and the exporter writes out any
that are missing ([how](../../docs/level-building.md#keeping-the-textures-inside-the-blend)).
`prepare_assets.py` still makes the `.tga` files. After it changes one, store the new
one with `blender --background --python wflevels/baseline/generate.py -- --pack-textures
wflevels/baseline/baseline.blend`; until then the export is refused, because the two differ.

Load-time configuration lives in [memory-settings.json](memory-settings.json).
The build validates it, generates read-only **Level Memory** and **Level
Behavior** settings, and writes the same values into the legacy RAM chunk.
Edit the source and rebuild to change the next level load; the running form
cannot resize allocators. The RAM chunk remains authoritative: a launch override
can change a read-only catalog value shown in the form without changing RAM.
Other levels can reuse [level_memory_settings.py](../../scripts/level_memory_settings.py)
and opt in through their own build pipeline.

Diagnostic presets use separate generated Blender files. Disabled diagnostic
actors have an explicit `wf_baseline_excluded` flag: viewport hiding alone is
not an export policy. Export temporarily detaches those schemas and restores
them afterward. The sparse default retains no diagnostic actors or textures.
Optional motion/room-transition fixtures remain pending; wedges exercise static triangle-mesh collision; slope traversal acceptance
remains pending.

## Flat, Phong and Cel teapots

The three ground-level rows at `y = 10, 17, 24` share eight Utah teapot meshes, with 52 to 16,256 triangles
per pot and 33,500 per row. The triangle counts stand in front of the Flat row. Each pot is
a visual-only platform. [teapot.py](teapot.py) evaluates the [32 Bézier patches](data/README.md)
and their analytic corner normals. The generator stores unit directions on the
`wf_normal` corner attribute. The exporter writes a signed 10-bit component for
each axis of each split vertex in the optional NORM stream. Actor mailbox
`INDEXOF_PHONG` selects Flat (0), diffuse Phong (1) or Cel (2) on lit Standard materials. A mesh without
normals retains face lighting. Use rigid meshes until deformed normals are available.

In the Teapots settings, enable all three rows for comparison. Enable just one to
see it at the front position for a matched view. Turning all three off hides the
pots. The reviewed file already contains the new actors. When upgrading a
reviewed single-row file with the Sky settings owner, run `prepare_assets.py`
and then `blender --background --python wflevels/baseline/generate.py -- --add-phong wflevels/baseline/baseline.blend`.
Keep `room_asset_bytes` at 24,000,000 for all three rows.

Run `python3 wflevels/baseline/profile_phong.py /tmp/rows.csv` from the repo root
on a desktop GL display. The script uses the debug bridge to switch just the
front pots, keeping the labels fixed, and samples FRAMERATE for three Flat → Phong
→ Flat cycles at 1280 × 720 in Day. Each window follows ten seconds of warmup and
lasts thirty seconds. Use `--stream` for the streaming path or `--both` to measure
both rows together. See the [study](../../docs/plans/2026-12-22-phong.html#phase1).

### CPU and GPU profiling on Linux

Run `python3 wflevels/baseline/profile_phong.py --cost --repeat 1 /tmp/static.csv`
and then repeat with `--stream` and a different output file. Use a desktop debug
build with the bridge enabled and a driver exposing per-client
`drm-engine-render` in nanoseconds (tested with i915). Run the two tests sequentially.
The ordinary FPS measurement works without those counters.

After warmup each setting gets six full engine profile intervals. The CSV records
frame counts, elapsed seconds, FPS, per-frame thread CPU for update plus rendering,
its render subset and per-frame GPU render engine occupancy. GPU readings cover
the whole process. The collector counts each DRM client once even when the
process has multiple descriptors for it. The lag column records the delay between
the reported interval boundary and the counter read. Compare draw counts and
triangles before comparing costs.

For each setting divide total frames by total seconds. Weight per-frame costs
by the number of frames in each interval. Compare Phong with the average of the
two Flat controls and report their spread. The summary normalizes costs to a
60 Hz display with 1,125 scanlines. CPU and GPU can overlap. Their times cannot
be added to predict FPS. The [first desktop measurements and raw intervals](../../docs/plans/2026-12-22-phong.html#cost)
use one cycle per path. Repeat at least three cycles for an adoption decision.
Compare each run with both Flat controls before interpreting small differences.

### CPU and GPU profiling on Cast1

For all three shaders use the [grounded Cast1 procedure and results](../../docs/diagnostics/2026-12-22-cast1-shaders/README.md#measurement-and-reproduction). It switches the same eight front actors through Flat → Phong → Flat → Cel → Flat. The static path held 29.96–29.97 FPS at spawn. Streaming ranged from 28.54 to 28.87 FPS across the five pooled windows. The profiling builds predate the shared-model merge.

A cached static model retains the packed normals. Shading remains an actor choice. Run `ctest --test-dir build-wf-game -R static_model_sharing --output-on-failure` after building `static_model_sharing_test` to verify that selecting Phong for the second actor leaves the first actor Flat.

#### Flat and Phong only

Build the normal Baseline first. The diagnostic uses its exported `baseline.lev`,
meshes and settings, with a temporary Director script in `build/phong-profile/`.
It leaves the reviewed scene and normal package unchanged. Both temporary variants
use `org.worldfoundry.wf_game.baseline` and the normal Baseline signing key.
Their launcher labels identify the path. Save a normal APK for restoration.

```sh
(cd android && ./gradlew --offline :app:assembleCondoRelease)
runtime=android/app/build/outputs/apk/condo/release/worldfoundry-condo-release.apk
python3 wflevels/baseline/build.py --package-only --runtime "$runtime"
python3 wflevels/baseline/profile_android.py --runtime "$runtime"
```

Use the frozen paths printed by each command. A different runtime requires
review and `--refresh-runtime`. Check the coordinator queue, then run once
per diagnostic APK. Each launch holds the camera at spawn in Day, shows FPS
and switches the eight lower actors from Flat to Phong to Flat at 50-second
intervals. The renderer’s static mesh switch is launch-only. Both APKs use
identical game libraries and level bytes, with different `--static-mesh` flags.

```sh
task chromecast:queue
task chromecast:profile DEVICE=chromecast-test-01 APP=baseline APK="$apk" WARMUP=10 DURATION=148 RUNS=3 ASYNC=true
task chromecast:watch JOB="$job"
task chromecast:evidence JOB="$job" OUT="$out"
python3 wflevels/baseline/read_android_profile.py "$out/windows.csv" "$out"/run-*/wf.log
```

Use each run’s own log. The reader skips prior launches, the first load
interval, transitions and two full warmup intervals per mode. It requires
six contiguous intervals per mode, eight Phong draws or zero, and constant
geometry counts. Engine FPS divides total frames by elapsed time. The
coordinator’s presented-frame trace covers the whole session including
transitions. Keep the two measurements separate.

The Android GL timer runs only with frame profiling enabled and
`GL_EXT_disjoint_timer_query` elapsed queries available. It brackets
`Display::RenderBegin` through the backend flush in `RenderEnd`. This includes
scene rendering and excludes swap and display scanout. It measures elapsed
GPU time for that span, which can include idle gaps between commands.
An eight-query ring skips frames if full. Disjoint and late results are
discarded. Divide summed nanoseconds by **valid samples** and report
coverage against rendered frames. Zero samples means unavailable. Main-thread
CPU time and GPU time overlap. Convert either per-frame figure to normalized
scanlines using the same 60 Hz, 1,125-scanline reference as desktop.

After downloading evidence, restore the regular signed Baseline with
`task chromecast:submit WORKFLOW=install DEVICE=chromecast-test-01 APP=baseline APK="$normal"`.
Verify completion. This keeps existing app data.

## The sky

The sky is the worked example of a Mesh matte, the engine's background mesh: three nested
domes, drawn round the camera behind the world, farthest **Distance** first. Night is opaque;
Day and Warm fade over it. [scripts/sky.fth](scripts/sky.fth) sets them from the device
clock, or from the **Time of day** setting (Local, Dawn, Day, Dusk, Night), with the cuckoo
villages' [day and night recipe](../../docs/howto/cuckoo-clock-village/day-night-and-sky.md).

![The sky from the first-person camera at Dawn, Day, Dusk and Night](docs/images/sky-first-person.png)

Each dome is coloured by a texture of 3 × 6 pixels, stretched from the horizon (bottom) to
the zenith (top) by the texture filter. Enlarged 40 times:

| | Night | Day | Warm |
|---|---|---|---|
| Texture | ![Night sky texture](docs/images/skynight.png) | ![Day sky texture](docs/images/skyday.png) | ![Warm sky texture](docs/images/skywarm.png) |
| File | [skynight.tga](skynight.tga) | [skyday.tga](skyday.tga) | [skywarm.tga](skywarm.tga) |
| Size | 3 × 6 pixels | 3 × 6 pixels | 3 × 6 pixels |
| `.tga` | 72 bytes (18 header, 54 colour) | 72 bytes | 72 bytes |
| In VRAM (16-bit) | 36 bytes | 36 bytes | 36 bytes |
| Dome mesh in the level | 3 224 bytes | 3 244 bytes | 3 244 bytes |
| Distance | 100 | 99 | 98 |

The three textures hold 108 bytes of texels. The texture packer spends more: it puts them in
a new 48-pixel column, so the atlas grows from 768 × 320 to 816 × 320 (30 720 bytes). With
the domes, their actors, the scripts and the settings owner, the level grows by 53 248 bytes,
from 1 331 200 to 1 384 448 (the same tools, with and without the sky).

**Why 3 × 6 and not smaller.** The engine keeps only the whole part of `u × (width − 1)` and
`v × (height − 1)`, and the filter then blends the pixels that meet at that corner. Corner 0
blends in whatever lies next to the texture in the atlas. The last corner needs a coordinate
of exactly 1, which wraps to 0 when all three corners of a triangle have it. So one clean
column takes 3 pixels across, and four colour stops take 6 down. Smaller ones were tried: at
1 × 4 and 2 × 8 the sky came out flat and dark, mixed with its neighbour.
[test_baseline_sky.py](../../tests/test_baseline_sky.py) guards the rule.

To add the sky to an already reviewed Blender file, run `blender --background --python
wflevels/baseline/generate.py -- --add-sky wflevels/baseline/baseline.blend`; it refuses if
the sky is already there.

## Controls

Native controls: Up/Down moves forward/backward; Left/Right turns; A jumps,
B resets, C changes camera. A Chromecast remote uses Up+OK to reset and
Down+OK to switch camera. Hold A/OK alone for one second to open the shared
settings object picker; choose **Field types**, **Runtime settings** or **Time of day** with Up/Down
and OK, or use Pick in 3D: the three owners stand on one spot, so pointing at it lists
them under "Objects here". Back
applies a valid form and closes it; Cancel discards the draft. The first-person shot is an inspection camera with
no separate player-controller implementation. Camera obstruction behavior is
the existing engine's behavior.

Package with already built native libraries:

```sh
python3 wflevels/baseline/build.py --package-only \
  --runtime android/app/build/outputs/apk/condo/release/worldfoundry-condo-release.apk
```

The first package freezes the input runtime under ignored `build/runtime.apk`.
Later packages refuse a different runtime unless that snapshot is explicitly
reviewed/replaced with `--refresh-runtime`; previous snapshots are retained. Receipts record desktop, tool, level, APK and native-library
hashes; packaged libraries are byte-verified. The output package is
`org.worldfoundry.wf_game.baseline`, with its own development signing key kept
under ignored `build/`. SDK discovery uses `ANDROID_HOME`, `ANDROID_SDK_ROOT`,
then `~/android-sdk-local`. No signing keys or machine paths are portable config.

Chromecast sessions use the shared coordinator with `APP=baseline` and the
reviewed `baseline-settings` validator. The three-owner level passed all 20 checks
on both cast1 and cast2, including TV/phone ownership, Apply/Cancel, reconnect,
Home/resume and held/released directional input. The two-owner level needs the
validator change in
[validator-patch.diff](../../docs/plans/2026-10-31-baseline-settings-cleanup/validator-patch.diff)
deployed first. Baseline is now appended to the
main `cd.iff` at index 7; existing indices and boot level 0 are preserved.
The level list is [wflevels/main-cd.manifest](../main-cd.manifest) (see
[Adding a level to the main cd.iff](../../docs/level-building.md)); `task build-cd-iff` rebuilds it. Verify bundle loading and gameplay with:

```sh
python3 wflevels/baseline/verify.py --desktop --bundle wfsource/source/game/cd.iff
```

The rebuilt bundle passed all 167 checks on 2026‑10‑31; the previous shell and seven level
entries and bodies also match byte-for-byte. See the
[final acceptance evidence](../../docs/diagnostics/baseline/generic-settings/README.md).

The level has three settings owners in `CONFIG` at (2, −4, 1), the first two `target` actors:

| Owner | Source | Carries |
|---|---|---|
| **Field types** (`FieldTypes`, schema `FieldTypes`) | [field_types.py](field_types.py) → `field-types.oas` | One field per case in the [touch settings examples](../../docs/plans/2026-10-29-touch-settings-examples.json): 27 rows in six sections (Numbers 9, Choices 9, Switches 2, Text 4, References 1, Actions 2). Labels and values come from that JSON. The action row has no consumer and does nothing |
| **Runtime settings** (`RuntimeSettings`, schema `Settings`) | [settings_fixture.py](settings_fixture.py) → `runtime-settings.oas` | Runtime Options (79 rows in 8 groups), Level Memory (4), Level Behavior (2): 85 rows |
| **Time of day** (`SkySettings`, schema `BaselineSettings`) | [baselinesettings.oas](../../wfsource/source/oas/baselinesettings.oas) | The clocks' shared **Time** page ([`clocktime.inc`](../../wfsource/source/oas/clocktime.inc)), which picks [the sky](#the-sky), and the global **Display** page |

**Every level offers Show framerate.** It is the one *global* setting
([`global_settings.inc`](../../wfsource/source/oas/global_settings.inc), a **Display** sheet that goes last in every
settings holder). The Field types owner carries it (its generator ends the schema with
`@include global_settings.inc`); the Runtime settings owner already has the same switch as its `Show FPS` row.
A level you build from this baseline needs nothing extra: if it places no settings holder of its own, the level
compiler adds a default `LevelSettings` one, so its settings form lists **Show framerate** (hold A on a TV, the
entry button on a phone). Give the level its own holder (see
[Settings actors](../../docs/level-building.md#settings-actors)) and that holder carries the sheet too.

`Show FPS` is authored editable on purpose: the engine lists an owner, and installs the
runtime-options consumer on it, only when it has an editable field at load. After that,
the backend decides which runtime rows are editable. See the
[cleanup plan](../../docs/plans/2026-10-31-baseline-settings-cleanup.md).

The 118-field descriptor gallery (`settings-gallery.oas`) is a build-time test fixture,
not an owner in any level. `verify.py` checks its compiled OAD, and the host tests cook it
into same-schema owners. [settings-coverage.json](settings-coverage.json) accounts for every declared
descriptor type and presentation code, preserves original metadata, and records
unsupported and excluded cases. Hidden cases are omission tests. Narrow fields
are supplemental catalog examples, not changes to native actor packing.
Source/compiled coverage is distinct from interactive acceptance.
[Saved verification receipts and captures](../../docs/diagnostics/baseline/README.md)
record the tested build hashes.

Both owners open through the generic host used by Planted Tank. Plant
simulation consumes committed values through schema callbacks, and its selector
preview uses that same host. See the [shared integration and acceptance status](docs/generic-settings-integration.md).
See the [baseline plan](../../docs/plans/2026-10-05-world-foundry-baseline.md)
for acceptance and documentation migration gates.
