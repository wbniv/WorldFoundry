# Production mipmapping for World Foundry

**22 December 2026 · Implemented for eligible textures on modern GL, GLES and WebGL 2.** [Textile](../../wftools/textile-rs/src/mipmap.rs) filters each selected tile separately and packs wrapped borders. The [renderer](../../wfsource/source/gfx/glpipeline/backend_modern.cc) selects trilinear filtering when the setting is on, the material opts in and lower levels are resident. Metal still uses base-level sampling. See the [level authoring guide](../level-building.md#mipmaps-and-geometry-lod-are-separate).

| Cast1 evidence | What the comparison measures |
|---|---|
| [Gompa](../diagnostics/2026-12-06-gompa-production-mip/README.md) · **25.20 → 29.62 → 25.59 FPS** off → on → off | Same packed pages in a fixed view. The two original-atlas controls measured 20.01 and 19.98 FPS. Repacking alone improved throughput. The earlier 19.98 → 26.78 → 19.97 FPS sequence below tested a different layout. |
| [Færy Garden](../diagnostics/faery-garden-mips-2026-12-22/README.md) · **15.60 FPS on, 15.62 off** across 45 seconds each | Smoother distant detail with no measurable speed gain in this comparison. |

These are level-specific results. Recheck camera motion, visual seams, peak memory and device coverage when the assets change. A setting alone cannot supply missing texture levels.

## Indexed textures

An indexed fish stores a palette address in each texel. The fragment shader reads the exact base texel with `texelFetch`, decodes the address and looks up the active palette. It takes alpha from the source texel. Textile’s ordinary filter averages four colour samples. Averaging addresses 2 and 8 could select entry 5, an unrelated colour. The same issue affects interpolation between neighbouring addresses. Removing the sampler guard alone would still leave the explicit level-zero fetch.

**Possible refinement for Discus.** For a fixed palette, resolve the colours before packing the mip chain. For an editable palette, prototype a colour texture per active texture and palette combination. Rebuild it and its lower levels on palette edits, including after context restoration. Preserve the original index data for later edits. Compare distant patterns, repeated palette changes, update stalls and memory against the existing indexed path. Cutout coverage needs its own test. This is an investigation, with no new renderer change in this update.

## Aquarium, 3D Clocks and settings-object sweep

Will's scope: sweep **every current roster entry** in `aquarium-menu.manifest` and `clocks-menu.manifest`, plus other levels that have settings objects. Make sure simulation time pauses throughout the settings session and resumes without charging the settings interval to gameplay or jumping the scene. Enable mipmapping for the Aquarium and 3D Clocks levels where their material and texture content can use it, and measure every roster entry whether it has eligible textures or not. Audit one-room allocation in the same pass.

## Bundle rebuild and deployment

Will, 2026-12-07: update and deploy each complete bundle **after testing all levels in that bundle**. Work through each roster entry in isolation first, retaining source changes, frozen test variants and evidence without publishing a partly updated bundle. Once every entry in a bundle has completed its applicable title-screen, settings, visual, allocation and performance checks, rebuild that whole bundle from the verified levels and their normal defaults, verify its roster and settings, build and freeze the release APK, and deploy it to the authorized devices through the shared coordinator. Verify installation and representative level selection and behavior; record the bundle and APK hashes, device results and any unavailable device. Repeat for each bundle. Temporary isolated test builds may be installed within coordinator-owned test sessions, with the full app restored afterward. Do not describe a bundle as deployed until its deployment and verification have actually completed.

## Level-by-level verification matrix

**December audit snapshot.** On 22 December the manifests list 14 Aquarium and 25 Clocks levels. Pending cells describe checks outstanding at the time of the audit. Compare the [Aquarium](../../wflevels/aquarium-menu.manifest) and [Clocks](../../wflevels/clocks-menu.manifest) manifests before scheduling repeats. Later changes include [Gompa’s expanded material list](../../wflevels/monastery_village/textile.flags), [Færy Garden’s shared sky page](../../wflevels/faery_garden/textile.flags) and [Advent’s selected surfaces](../../wflevels/advent_24_buildings/textile.flags).

One row is required for **each manifest entry**. This table is the work list and acceptance record, not evidence that a source scan was a runtime test. The roster and source hints below come from the local audit; regenerate the inventory when either manifest changes. Levels outside these two rosters that have settings objects must also be added after the settings-owner inventory. Keep one row per level as work proceeds; replace “pending” with the actual value and a link to its evidence rather than adding a second row.

For every row: audit the level title screen in its actual launch flow: verify the title and artwork or presentation, readability and clipping, and the transition into the correct level; capture evidence, or record why a title screen is intentionally absent. Preserve the normal scene defaults; keep each independently tested feature on a live level setting; record the initial setting values, device, renderer, resolution, camera and measurement windows. FPS means presented frames per second over time, with mean and weakest five-second window for each off/on/off run. Record memory in its own column, distinguishing whole-app GL mtrack and PSS/RSS snapshots from calculated texture bytes and measured peaks. Test visual quality and loading separately from timing. A missing metric gets `null` and a reason. “Inspect” identifies a candidate, not proof that it is safe or beneficial to mipmap. A source scan with no image reference does not prove that a level has no eligible textures.

Will, 2026-12-07: avoid repeating shared engine and device infrastructure checks for every level. For each row, audit its title screen, verify the level's own settings and animation pause, inspect its cooked allocation and texture eligibility, check its appearance and loading, and measure FPS. Record calculated allocations separately from available whole-app memory snapshots; an unavailable peak or driver allocation is `null` with a reason. Test shared controller delivery and context recovery once per relevant build, repeating when the corresponding code or behavior changes or a level exposes a specific problem. A flat-colour level with no eligible texture needs no mipmapping on/off benchmark. Time-of-day checks apply to levels that use time of day, not aquarium animations. Bundle deployment still follows completion of its levels.

Speed change is `(on FPS / mean of the two off FPS values − 1) × 100`; report the FPS difference as well and retain negative results. Use only matched, same-scene measurements and label incomplete or inapplicable comparisons.

Order each level's work to cover several checks in one owned device session: prepare the level settings, cooked allocation and texture audit first; build and freeze the test APK; then capture and audit the title screen, exercise settings and pause, inspect loading and appearance, and collect memory snapshots in that session. Before submission, verify the actual launcher asset (`menu-cd.iff` for the launcher) contains the intended cooked level, as well as checking the regular `cd.iff`; verify the visible scene in the resulting capture before accepting measurements. Allow the scene to settle after interactive checks before recording the FPS measurement windows, with each applicable live comparison under the same camera and settings. Preserve the coordinator's automatic restoration of the full app. Repeat a device run only when a distinct unresolved result or a subsequent change requires it; keep shared build-level checks separate from the per-level row.

| Level | Title-screen audit | FPS display and live comparison setting | Settings pause / resume | Texture upgrade and visual check | Cooked rooms and PERM allocation | FPS: off → on → off | Speed change | Memory and load | Evidence / status |
|---|---|---|---|---|---|---|---|---|---|
| `aquarium` (aquarium) | Cast1 chooser label and transition verified; loading screen says Clownfish with generic progress and no artwork | `LevelSettings` FPS-on authored; synthetic input verified off/on and retention | Desktop simulation and player held for 5 s; cast1 held for 6 s and resumed | Flat-colour default; 20 cooked meshes have no image references; device appearance checked, no eligible image mip chain | 1 room, 1 × 3,000,000-byte room-asset slot, 4×16 PERM, empty room page; device rendered | Diagnostic: 59.48 FPS; weakest fixed 5 s 59.4; mip comparison not applicable | Not applicable: no image texture | GL mtrack 29,672 KiB; PSS 88,921 KiB; RSS 135,060 KiB, whole-app snapshots; peak null; load-start to first frame ~15,500 normalized scanlines at 59.94 Hz / 1,125 scanlines per frame | [Aquarium audit](../diagnostics/2026-12-07-aquarium-level/README.md); shared bundle checks and deployment pending |
| `aquarium_blue_shrimp` (aquarium) | Pending | FPS-on authored and scratch-built; screensaver/device check pending | Pending | 64×32 swatch texture on translucent materials; exclude until transparency and filtering are verified | Scratch: 1 room, 64×32 PERM, empty room page; runtime check pending | Installed baseline: 36.14 FPS; weakest 5 s 35.4; comparison pending | Pending | GL mtrack 32,656 KiB; PSS 83,766 KiB; RSS 125,188 KiB; snapshots | [Blue Shrimp audit](../diagnostics/2026-12-06-blue-shrimp-level/README.md); further checks pending |
| `aquarium_betta` (aquarium) | Pending | FPS-on authored and scratch-built; screensaver/device check pending | Pending | Flat-colour fish; no image files in 21 active meshes; mipmapping not applicable to default pending runtime verification | Scratch: 1 room, 4×16 PERM, empty room page; runtime check pending | Installed baseline: 29.97 FPS; weakest 5 s 30.0; comparison pending | Pending | GL mtrack 18,532 KiB; PSS 67,858 KiB; RSS 115,464 KiB; snapshots | [Betta audit](../diagnostics/2026-12-06-betta-level/README.md); further checks pending |
| `aquarium_jellyfish` (aquarium) | Pending | FPS-on authored and scratch-built; screensaver/device check pending | Pending | Flat-colour and translucent materials; no image files in 15 active meshes; mipmapping not applicable to default pending runtime verification | Scratch: 1 room, 4×16 PERM, empty room page; runtime check pending | Installed baseline: 58.68 FPS; weakest 5 s 57.2; comparison pending | Pending | GL mtrack 18,604 KiB; PSS 71,180 KiB; RSS 113,936 KiB; snapshots | [Jellyfish audit](../diagnostics/2026-12-07-jellyfish-level/README.md); further checks pending |
| `aquarium_lionfish` (aquarium) | Pending | FPS-on authored; desktop form and off/on verified; device interaction pending | Installed device form failed to open; corrected scratch candidate paused/resumed on desktop; device and long-visit tests pending | Body/fin use palette-driven textures; fins translucent; goldfish uses colour swatches. No eligible mip comparison identified; runtime confirmation pending | Scratch: 1 room, 512×272 PERM, empty room page; device candidate renders; allocation/context verification pending | Installed baseline: 46.43 FPS, weakest 5 s 45.4; separate candidate: 45.64, weakest 44.6 (not matched) | Pending | Baseline GL mtrack 21,148 KiB; candidate 27,504 KiB; whole-app snapshots, not attributed | [Lionfish audit](../diagnostics/2026-12-07-lionfish-level/README.md); device verification outstanding |
| `aquarium_plants` (aquarium) | Pending | FPS-on authored; live mip setting implemented, validation pending | Installed device form failed to open; desktop clock froze for 8 s in form; resume and moving actor pending | Six 256×256 textures; transparency and shared atlases need care; mip probe only, visual and runtime verification pending | Scratch: 1 room, 1024×512 PERM, empty room page; runtime verification pending | Installed baseline: 14.14 FPS; weakest fixed 5 s 13.6; comparison pending | Pending | GL mtrack 35,532 KiB; PSS 110,176 KiB; RSS 158,440 KiB; snapshots | [Planted Tank audit](../diagnostics/2026-12-07-planted-level/README.md); further checks pending |
| `aquarium_arowana` (aquarium) | Pending | FPS-on authored; cast1 synthetic input verifies off/on and retention | Desktop simulation and body pause for 63 s; cast1 simulation holds for 6 s and resumes | Flat-colour; 21 cooked meshes have no image references and runtime reports no textured materials | 1 room; 4×16 PERM, empty room page; 1 authored room-asset slot, 12 MB less calculated arena than the default 3 slots | One-slot diagnostic: 59.07 FPS, weakest fixed 5 s 58.4; mip comparison not applicable | Not applicable: no eligible textures | GL mtrack 27,524 KiB; PSS 85,215 KiB; RSS 126,700 KiB, instrumented whole-app snapshot; peaks null | [Arowana audit](../diagnostics/2026-12-07-arowana-level/README.md); level checks done; shared remote verification and one-room branch integration before bundle deployment |
| `aquarium_tiger_barbs` (aquarium) | Pending | FPS-on authored; cast1 synthetic input verifies off/on and retention | Cast1 elapsed simulation holds for 6 s in settings and resumes | 256×128 binary-cutout fish texture; current opaque mip generator cannot preserve cutout, so no mip chain | 1 room; 256×128 PERM, empty room page; 1 room-asset slot, 6 MB less calculated arena than default 3 | Diagnostic: 31.54 FPS, weakest fixed 5 s 31.0; mip comparison unavailable for cutout | Unavailable: cutout mip support | GL mtrack 29,200 KiB; PSS 87,074 KiB; RSS 128,672 KiB, instrumented whole-app snapshot; peaks null | [Tiger Barbs audit](../diagnostics/2026-12-07-tiger-barbs-level/README.md); shared remote and bundle integration pending |
| `aquarium_thai_reef` (aquarium) | Pending | FPS-on authored; synthetic input verified off/on and retention; live mip switch exercised | Desktop simulation and player held for 8.96 s; device simulation held for 5 s and resumed | Full-resolution rock tile separated and mipmapped; remaining atlas unchanged; visual check passes | 1 room, 1 room-asset slot, 0×0 room page; 512×512 rock mip page | Rock-only 21.56 → 21.72 → 21.73 FPS, ~15 s each; weakest 5 s 21.0 → 21.4 → 21.4 | +0.08 FPS (+0.35%); no established speedup | GL mtrack 84,380 KiB; PSS 167,598 KiB; RSS 210,928 KiB, whole-app snapshots; peak null | [Thai Reef audit](../diagnostics/2026-12-07-thai-reef-level/README.md); shared bundle checks and branch integration pending |
| `aquarium_thai_reef_anime` (aquarium) | Pending | FPS-on authored; synthetic input verified off/on and retention; live mip switch exercised | Device simulation held for 3 s in settings and resumed | Full-resolution rock tile separated and mipmapped; dark outlines stay on original atlas; visual check passes | 1 room, 1 room-asset slot, 0×0 room page; 512×512 rock mip page | Rock-only 19.84 → 20.25 → 20.06 FPS, ~15 s each; weakest 5 s 19.8 → 20.2 → 19.8 | +0.30 FPS (+1.5%); short single-run result | GL mtrack 97,044 KiB; PSS 181,148 KiB; RSS 225,148 KiB, whole-app snapshots; peak null | [Thai Reef anime audit](../diagnostics/2026-12-07-thai-reef-anime-level/README.md); shared bundle checks and branch integration pending |
| `aquarium_sea_stars` (aquarium) | Pending | FPS-on authored; synthetic input verified off/on and retention; slider navigation fixed in engine | Device simulation held for 2.99 s in settings and resumed | Opaque atlas; full-resolution rock tile separated and mipmapped; star meshes unchanged; visual check passes | 1 room, 1 room-asset slot, 0×0 room page; 256×256 rock mip page | Rock-only 21.92 → 21.96 → 21.79 FPS, ~15 s each; weakest 5 s 21.8 → 21.6 → 21.6 | +0.10 FPS (+0.47%); no established speedup | GL mtrack 40,460 KiB; PSS 119,597 KiB; RSS 161,344 KiB, whole-app snapshots; peak null | [Sea Stars audit](../diagnostics/2026-12-07-sea-stars-level/README.md); shared bundle checks and branch integration pending |
| `aquarium_discus` (aquarium) | Pending | FPS-on authored; synthetic input verified off/on; palette edit retained on reopening | Device simulation and player held for 5.96 s in settings and resumed | 512×512 indexed fish texture preserves all palette indices; current colour-mip path is ineligible; appearance checked | 1 room, 1 × 20,000,000-byte room-asset slot, 512×512 permanent page, 0×0 room page | Diagnostic: 29.18 FPS, weakest fixed 5 s 29.0; mip comparison not applicable | Not applicable: indexed palette | GL mtrack 39,484 KiB; PSS 101,056 KiB; RSS 144,776 KiB, whole-app snapshots; peak and load duration null | [Discus audit](../diagnostics/2026-12-07-discus-level/README.md); shared bundle checks and deployment pending |
| `minute_machine` (clocks) | Pending | Verify FPS; add or verify live comparison setting | Pending | Inspect materials; no image reference found in source scan | Pending | Pending | Pending | Pending | Pending |
| `tide_harbour` (clocks) | Pending | Verify FPS; add or verify live comparison setting | Pending | Inspect materials; no image reference found in source scan | Pending | Pending | Pending | Pending | Pending |
| `train_loops` (clocks) | Pending | Verify FPS; add or verify live comparison setting | Pending | Inspect materials; no image reference found in source scan | Pending | Pending | Pending | Pending | Pending |
| `bamboo_tipper_pond` (clocks) | Pending | Verify FPS; add or verify live comparison setting | Pending | Inspect `bamboo-texture.tga`, `dialstone-texture.tga` (+5); classify and compare | Pending | Pending | Pending | Pending | Pending |
| `triple_axis_tourbillon` (clocks) | Pending | Verify FPS; add or verify live comparison setting | Pending | Inspect `brass-texture.tga`; classify and compare | Pending | Pending | Pending | Pending | Pending |
| `cuckoo_village` (clocks) | Pending | Verify FPS; add or verify live comparison setting | Pending | Inspect `alpineskyday.tga`, `alpineskynight.tga` (+3); classify and compare | Pending | Pending | Pending | Pending | Pending |
| `moon_lantern` (clocks) | Pending | Verify FPS; add or verify live comparison setting | Pending | Inspect `gold-texture.tga`, `moonlit-texture.tga` (+2); classify and compare | Pending | Pending | Pending | Pending | Pending |
| `metronome_forest` (clocks) | Pending | Verify FPS; add or verify live comparison setting | Pending | Inspect `brass-texture.tga`; classify and compare | Pending | Pending | Pending | Pending | Pending |
| `lighthouse` (clocks) | Pending | Verify FPS; add or verify live comparison setting | Pending | Inspect `rock-texture.tga`, `sea-texture.tga`; classify and compare | Pending | Pending | Pending | Pending | Pending |
| `anamorphic_shards` (clocks) | Pending | Verify FPS; add or verify live comparison setting | Pending | Inspect materials; no image reference found in source scan | Pending | Pending | Pending | Pending | Pending |
| `hour_tree` (clocks) | Pending | Verify FPS; add or verify live comparison setting | Pending | Inspect `bark-study.tga`, `landscape-study.tga` (+1); classify and compare | Pending | Pending | Pending | Pending | Pending |
| `corolla_gauge` (clocks) | Pending | Verify FPS; add or verify live comparison setting | Pending | Inspect `anther-texture.tga`, `bench-texture.tga` (+8); classify and compare | Pending | Pending | Pending | Pending | Pending |
| `dutch_cuckoo_village` (clocks) | Pending | Verify FPS; add or verify live comparison setting | Pending | Inspect `dutchskyday.tga`, `dutchskynight.tga` (+3); classify and compare | Pending | Pending | Pending | Pending | Pending |
| `mirror_haze` (clocks) | Pending | Verify FPS; add or verify live comparison setting | Pending | Inspect materials; no image reference found in source scan | Pending | Pending | Pending | Pending | Pending |
| `globe_sun_ring` (clocks) | Pending | Verify FPS; add or verify live comparison setting | Pending | Inspect `blue-marble.tga`; classify and compare | Pending | Pending | Pending | Pending | Pending |
| `lava_lamp` (clocks) | Pending | Verify FPS; add or verify live comparison setting | Pending | Inspect materials; no image reference found in source scan | Pending | Pending | Pending | Pending | Pending |
| `monastery_village` (clocks) | Pending | Mipmapping live; verify FPS display and defaults | VM tested; settings UI and event reconciliation pending | Stone/earth packed mipmaps built; inspect Journey and seams | Pending | 19.98 → 26.78 → 19.97 fixed-view FPS; Journey pending | +6.81 FPS (+34.1%); fixed-view trial | GL mtrack snapshots 116,624 → 121,076 → 123,416 KiB; peak pending | [Matched cast1 evidence](../diagnostics/2026-12-06-gompa-production-mip/matched-evidence/); moving view and repeat pending |
| `lantern_bridge` (clocks) | Pending | Verify FPS; add or verify live comparison setting | Pending | Inspect `lantern.tga`, `lanternskyday.tga` (+2); classify and compare | Pending | Pending | Pending | Pending | Pending |

```text
Aquarium + 3D Clocks manifests                Other levels with settings objects
              │                                              │
              ├── inventory settings, clocks and textures ◄──┘
              ├── verify settings pause + resume; keep clock hands truthful
              ├── inspect room count and PERM / room allocation
              ├── classify each texture and let Textile pack safe mip chains
              ├── freeze matched off / on / off release builds
              └── coordinated device runs → raw evidence + one results JSON
```

### Time and settings audit

- Inventory settings owners and time sources for each level, including scripts using `TIME` / `DELTA_TIME`, real `WALL_*` time, animation, cameras, particles, physics, and host rotation. Do not infer correct behavior solely from a settings object existing.
- During an open settings picker, form and final input-release state, simulation time and gameplay must not advance; measure level time and representative object poses before, during and after a long visit. Check opening/closing and switching settings, touch and remote controls, debug pause, suspend/resume, and levels without a settings object. Do not count the settings-closing frame as gameplay time.
- Separate real clock display from paused scene animation where necessary. Real clock hands remain accurate. For an interrupted clock show, specify and test the reconciliation of the paused animation with real hour/quarter events; avoid both a visible camera/actor jump and silently claiming an event occurs on time if its animation has been delayed. Include calendar rollover and clock adjustments.
- Gompa had derived its camera and choreography from `WALL_*`: pausing the level update froze the picture but the next wall-time sample jumped the scene. Village animation now uses paused simulation time, the hands show wall time, and a separate performance scheduler resumes an interrupted show or plays the most recent missed show before returning to the quarter-hour schedule. A 5,831-frame VM comparison covers the camera, dancers, pause, missed events, midnight and clock correction; the actual desktop settings UI also pauses and resumes level time. Cast1 has run the release build, but settings interaction on Android and touch devices still needs verification. The engine's rotation timer is also paused while settings are open. The sweep is not complete until every applicable level has been checked, not merely rebuilt.

### Texture eligibility and one-room permanent VRAM

Low source resolution can mean mipmapping offers little benefit, but resolution alone neither proves it unnecessary nor makes a texture ineligible. Minification and the screen footprint matter: even a small texture can cover many repeated distant surfaces. Conversely, a large texture seen close-up might show no FPS gain. Record source dimensions, sampled projected size/repetition where practical, and measured FPS and memory for each level.

Classify every used material: opaque or transparent/cutout; indexed or palette-driven; static or dynamically updated; repeat or clamp; atlas neighbours and gutters; and backend support. Preserve alpha and indexed colours, filtering boundaries and runtime updates. Textile must pack any mip chains it generates and validate the deepest safe level; unsupported material types remain base-sampled until implemented correctly. A level with no eligible textures is still measured and recorded as such, not reported as a successful mipmapped comparison.

For each level inspect the **cooked** room count, actual asset placement, page dimensions, declared slots and runtime allocations. A genuine one-room level should put its textures in permanent storage and avoid allocating a room VRAM texture; size its PERM page(s) from the actual assets and device limits. Check the redirected room's UV lookup, context restoration and room transitions. Do not force multi-room levels into this configuration or assume one 4096-square page is always the best size. Preserve full-resolution art and record texture format, page and mip dimensions, bytes, source/packing dependencies, load-time peak, engine arena and device memory. Check unchanged rebuilds perform no unnecessary work.

**6 December source audit.** The manifests then listed 12 Aquarium and 18 Clocks levels. Each inspected `.iff.txt` listed one room. A scan of locally referenced meshes found no image filenames in four Aquarium and six Clocks entries; this may indicate coloured or procedural materials, but requires runtime/material verification. Other entries have image references of varying sizes, recorded individually in the [source audit JSON](../diagnostics/2026-12-06-level-mip-audit/source-audit.json), along with the checkout revision, settings names, time-source words and existing page dimensions. Those files can be stale and do not prove what a newly cooked bundle allocates. Reproduce the inventory with `task mipmapping:compare -- --audit`. The Textile one-room growth limit has been raised from 2048 to 4096 in the working implementation; a Gompa cook starting from 512 × 512 grew to a 4096 × 3584 PERM page and emitted an empty 0 × 0 Room0 page. The complete roster still needs fresh builds and runtime allocation checks.

### Repeatable per-level performance task

The **`task mipmapping:compare`** command derives the full current rosters from the manifests, can select a device and a subset for debugging, and resumes an interrupted campaign. It must prepare/freeze matched release variants and use the shared Chromecast coordinator for complete owned sessions and restoration. The comparison must use a real per-level mipmapping setting or a verified test override; prove the off and on variants differ only as intended and that the selected level actually loaded. Keep a visible, live level setting for features being tested. For each level run **off → on → off**, with the same scene, camera path, resolution, settings, warmup and measurement duration; add repeats where drift or variance warrants them. Capture screenshots separately from FPS timing. Restore the original APK and device settings, and record failures or unavailable devices rather than silently omitting levels.

**In progress:** `task mipmapping:compare -- --matrix FILE.json` now validates a matrix of prepared single-level off/on/restore APKs, freezes them by hash, submits coordinated off/on/off sessions, and writes results incrementally. `--level ID --preflight` checks a subset without using a device. Its fixtures and the existing Gompa APK pair have been checked locally. Automatic generation of the matrix and APK pairs, verified selection and mip residency, complete memory instrumentation and the full device campaign remain to be implemented; the command must not be represented as a completed full-roster run yet.

The current matrix format is `{"clocks":{"monastery_village":{"off":"/absolute/off.apk","on":"/absolute/on.apk","restore":"/absolute/original.apk","eligible":true}}}`; the `aquarium` map has the same shape. An ineligible level needs `"eligible":false` and an `"eligibility_reason"`. Without `--level`, the preflight requires an entry for every current roster level. The resulting comparison is provisional until runtime mip residency and the identity of the changed setting byte have also been verified.

Write a machine-readable JSON result containing roster and source/build hashes; device, renderer, refresh rate and APK hashes; level and camera; room count and PERM/room texture allocations; texture dimensions, formats and mip levels; actual mip eligibility/residency and setting; each run's presented FPS, weakest five-second FPS, refresh-interval distribution and sampling gaps; Android GL mtrack, total PSS/RSS, available system memory and engine-arena high-water mark when obtainable; warmup/load and context/rotation notes; and paths to receipts, screenshots and raw evidence. Use `null` plus a reason for unavailable metrics. Label calculated texture bytes, measured whole-app GL memory and system memory separately. Capture peak as well as steady state where the measurement mechanism permits it; never present a snapshot as a peak or as total physical VRAM.

Test the task's manifest coverage, variant identity, result parsing and incomplete/error handling with fixture evidence before starting the device campaign. Validate representative low-resolution and heavily minified scenes, visual quality, alpha/palette handling and no regressions, then run the entire roster. Summarize per-level FPS and memory deltas, no-effect cases and regressions in the report and update the HOWTO, authoring templates and dependency guidance.

## Implementation status and next steps

The production implementation landed in `5d2c651b9`. The following notes trace the original packing experiments. The first fixed-view run, standalone texture pages and packed tiles used different builds. Compare like layouts when estimating filtering cost.

**Remaining checks** include the moving Journey, texture seams, lifecycle and memory measurements, and Metal support. For new levels, inspect the actual cooked pages and test the live switch in a fixed view before choosing defaults.

The initial packer and renderer/context-loss tests passed in the production worktree, and the default-on Gompa setting is wired into its current schema. The padded-atlas cook failed: the source images occupy 16,056,448 of the page's 16,777,216 pixels, and both first-fit and a shelf experiment left three 512 × 512 textures without a usable rectangle. A separate randomized maximal-rectangles search of 20,000 orders also found no fit; this does not prove a fit impossible. The standalone-page cook succeeds, and a desktop test bundle with its indexed palette loaded the stone and earth materials and rendered for 20 seconds without a reported mip upload error. This is an initial smoke test, not a visual or performance acceptance test.

**Cast1 texture budget and packing direction:** the trial's main page is actually **4096 × 3584**, or **56 MiB** at RGBA8. The two 1024-square pages and their complete chains add nominally **10.67 MiB**, for **66.67 MiB of texture texels** before driver overhead. It exceeds the 64 MiB working texture budget. **That budget is a project constraint, not cast1's measured hardware maximum:** a prior probe uploaded and sampled a single **256 MiB** texture successfully. Cast1's Mali GPU uses shared system memory, and an exact sustainable maximum under real workloads has not been established. The separately configured **64,000,000-byte engine arena** and Android GL mtrack are different quantities. See [the investigation of cast1 graphics memory and the origin of the budget](../investigations/2026-12-06-cast1-graphics-memory.md). Textile must perform the final packing of mipmapped textures and their levels. The packed candidate and its cast1 measurements are below. The lower mip payloads are read one at a time during initial permanent-asset loading; the base atlas and other permanent assets still use a temporary buffer. Peak system-memory and moving-camera checks remain outstanding.

For a common RGBA8 budget, the arithmetic is tight even before gutters: the source rectangles contain **16,056,448 texels**, and both complete 1024-square mip chains add **699,050** lower-level texels. That leaves **21,718 texels** in a 16,777,216-texel (64 MiB) budget, roughly **0.13%**, for packing waste and any gutters. This is a lower bound, not a proof that a layout is impossible. Check whether packing, a different allocation or a suitable supported texture format meets the budget while preserving the necessary colour and transparency; measure rather than assume driver allocation.

**16-bit GPU-format lead:** the cooked permanent atlas is RGB555-based, but the current renderer expands it to RGBA8 on upload. In the trial atlas, a pixel scan found **333 half-opacity texels**, located in the chimney-smoke region; zero-valued transparent texels also occur. An RGB5_A1-style GPU page could halve the nominal page storage while retaining five-bit colour and binary transparency, but cannot represent those half-opacity texels. Investigate separating or otherwise preserving that content, and verify indexed yak/flag palette reconstruction and colour differences from normalized five-bit sampling. This is an option to test, not an established equivalent or a decision to drop transparency.

The first desktop capture used an old generated settings schema and rejected the mipmapping override. A second test bundle was rebuilt with the current schema; captures with overrides set to zero and one both completed without that rejection. These still images are preliminary: animated content differs between captures, and neither proves the on/off FPS benefit or absence of seams in motion.

**Cast1 preliminary results, 2026-12-06:** in the fixed view, one original-atlas run measured **19.98 FPS** for 15 seconds and reported **113,304 KiB GL mtrack**. A separate mipmapped run measured **29.03 FPS** for 15 seconds and reported **116,616 KiB GL mtrack**, an increase of **3,312 KiB (3.23 MiB; 2.9%)**. These are separate snapshots and layouts, not a matched off/on/off comparison or a measurement of peak allocation. The mipmapped build took about 46 seconds from level construction to its first view; the initial 20-second warmup was insufficient. A follow-up tests reduced IFF seeking. Evidence and restoration receipts are in [the diagnostic capture](../diagnostics/2026-12-06-gompa-production-mip/). The coordinator verified restoration of the exact original APK after each job.

**Matched cast1 follow-up:** with the same engine and bundles differing by one setting byte, the fixed-view 30-second **off → on → off** runs measured **19.98 → 26.78 → 19.97 FPS**; the weakest sliding five-second windows were **19.8 → 25.6 → 19.6 FPS**. No presentation-sampling holes were recorded. These are single runs in one fixed view, not a Journey acceptance result. The corrected reader reached the first logged view about **20 seconds** after level construction in each run, compared with roughly **45 seconds** for the earlier mip candidate. The three GL mtrack snapshots were **116,624 → 121,076 → 123,416 KiB**; both off and on retain the allocated mip chains, and the increasing snapshots make them unsuitable for attributing a memory delta to the sampler. Compare cold starts and repeat allocations separately. Evidence and the verified original-APK restoration are in [matched-evidence](../diagnostics/2026-12-06-gompa-production-mip/matched-evidence/).

## What the cast1 result justifies

| Observation | Consequence for production |
|---|---|
| In the same fixed view, presented FPS went **19.98 off → 29.74 on → 19.97 off**. The spike enabled filtering across the 4096 × 4096 atlas. | The later packed stone and earth trial measured **25.20 → 29.62 → 25.59 FPS** with layout held fixed. |
| Selected five-second windows during the moving Journey measured roughly **22.8–30.0 FPS**. Screenshot capture interrupted the run and only the enabled case was measured. | Run matched uninterrupted camera loops and collect visual evidence in a separate pass. |
| GPU-accounted memory rose from **116,632 KiB to 134,996 KiB** in separate snapshots, an increase of **17.9 MiB (15.7%)** relative to the off snapshot. | Measure cold-start peak, steady state and repeated level changes. Track the **64 MB engine arena** separately from GPU and system memory. The snapshots include the app’s GL memory and do not isolate the mip allocation. |

The original captures, APK identities, cadence counts and memory snapshots are in the [Gompa FPS investigation](../investigations/2026-12-05-gompa-path-to-30-fps.md). The terrace UV layout and repeat experiments are summarized in the [Gompa 30 FPS summary](../investigations/2026-12-12-gompa-30-fps-and-snow-summary.md#atlas-texture-repeat).

## Build the mip chain at asset build time

### Textile-packed stone and earth trial

Textile now places the full-resolution stone and earth images together on one
2048 × 4096 page, with wrapped gutters and three precomputed lower levels. The
main 4096 × 3584 atlas and that packed page use 16-bit RGB with binary alpha;
the 85 × 128 smoke image occupies its own full-alpha page. Textile's cook
rejects partial alpha in either compact page. A graphics test checks all 32
five-bit palette index values, binary transparency, promotion to full alpha
when an updated texture needs it, and context restoration.

```iff
L4
└── PERM
    ├── ASS  palette
    ├── ASS  compact-format marker
    ├── ASS  main atlas                    4096 × 3584
    ├── ASS  Textile-packed stone + earth  2048 × 4096
    ├── ASS  packed mip 1                  1024 × 2048
    ├── ASS  packed mip 2                   512 × 1024
    ├── ASS  packed mip 3                   256 × 512
    ├── ASS  smoke, full alpha                85 × 128
    └── ASS  RMUV and remaining assets
```

The calculated allocation for those texture pages is approximately **49.3
MiB**, excluding palette, other textures and driver overhead. This is not a
measurement of actual device allocation or a claim about cast1's total GPU
budget. The fixed-view cast1 measurements below validate this candidate; a
moving-camera visual and performance check remains outstanding.

#### Texture-page allocation and measured GPU memory

These are **different quantities**. The first diagram counts the intended
uncompressed texel storage from the cooked dimensions and requested formats;
the second shows Android's measured GL mtrack for the whole app. Neither is a
measurement of total physical VRAM capacity. MiB means 1,048,576 bytes.

```text
Texture pages, calculated
  64 MiB budget                  ████████████████████████████████

Standalone-page trial
  main atlas          56.00 MiB  ████████████████████████████
  two complete chains 10.67 MiB  █████▎
  total               66.67 MiB  █████████████████████████████████▎

Textile-packed candidate
  main atlas          28.00 MiB  ██████████████
  packed page         16.00 MiB  ████████
  packed mip levels    5.25 MiB  ██▋
  smoke                0.04 MiB  ▏
  total               49.29 MiB  ████████████████████████▋

  Each full █ represents approximately 2 MiB; total bars are not stacked.
```

The candidate total comes from `4096 × 3584 × 2` bytes for the main
page, `2048 × 4096 × 2` for the packed base, and `1024 × 2048`,
`512 × 1024`, and `256 × 512`, each at two bytes per pixel, for its
three mip levels. The smoke page is `85 × 128 × 4` bytes. Palette and
other textures are additional; actual driver allocation may differ.

```text
Cast1 Android GL mtrack snapshots, whole app        MiB
  Standalone-page trial, matched off → on → off
  off 1   ████████████████████████████▍             113.89
  on      █████████████████████████████▌             118.24
  off 2   ██████████████████████████████▏            120.52

  Original atlas, separate earlier run
  baseline ███████████████████████████▋             110.65

  Each full █ represents approximately 4 MiB. These snapshots are not
  interchangeable with the texture-page budget above.
```

Both settings in the matched standalone-page test allocated the mip chain,
and the snapshots increased throughout the run. They therefore do **not**
measure the mip chain's incremental cost. The original-atlas baseline was a
separate run and is not a controlled comparison with those snapshots.

The following **same-engine** cast1 run uses a fixed camera, 70 seconds of
warmup and 30 seconds of presented-frame measurements for each variant. Its
packed-off and packed-on bundles differ by one setting byte. Every variant
allocated the textures it would use; switching mipmapping off changes the
sampler, not the allocated chain. Screenshots show the expected scene in both
the original and packed views. The original Clocks APK was restored and
verified. [Raw evidence and restoration receipt](../diagnostics/2026-12-06-gompa-production-mip/packed-evidence/).

```text
Cast1 whole-app GL mtrack, matched run                  MiB
  original 1   ████████████████████████████▊            115.35
  packed off 1 █████████████████████████▌               102.14
  packed on    █████████████████████████▏               100.75
  packed off 2 █████████████████████████▎               101.15
  original 2   █████████████████████████████▍           117.70

  Each full █ represents approximately 4 MiB.
```

| Variant, in run order | Mean FPS | Weakest 5 seconds, FPS | GL mtrack, KiB | Total PSS, KiB |
|---|---:|---:|---:|---:|
| Original atlas 1 | 20.01 | 20.0 | 118,120 | 209,050 |
| Packed, mipmapping off 1 | 25.20 | 24.0 | 104,596 | 195,300 |
| Packed, mipmapping on | 29.62 | 29.4 | 103,164 | 188,527 |
| Packed, mipmapping off 2 | 25.59 | 24.6 | 103,580 | 190,946 |
| Original atlas 2 | 19.98 | 20.0 | 120,520 | 214,301 |

The average of the two original GL snapshots was **116.52 MiB**; the average
of the three packed snapshots was **101.35 MiB**, about **15.18 MiB (13.0%)**
lower. These are whole-app snapshots, not a direct measurement of texture
allocation, peak use or the hardware's VRAM limit. The fixed-view result does
not establish 30 FPS throughout the moving Journey. No presentation sampling
holes were reported in this run.

### Historical standalone-page trial IFF layout

**Textile builds all of these texture assets.** It packs the other materials into the main atlas and, for each selected mipmapped material, writes a separate base page and its precomputed mip levels. Stone and earth are not also packed into the main atlas. Each standalone page lets opposite edges repeat without sampling an unrelated atlas tile. The pages and their levels are separate assets in the existing permanent section:

```iff
L4  standalone level
└── LVAS  level assets
    ├── TOC  offsets and sizes of level sections
    ├── LVL  level data and objects
    ├── PERM  permanent assets
    │   ├── ASS  palette
    │   ├── ASS  main texture atlas
    │   ├── ASS  stone page, level 0       1024 × 1024
    │   ├── ASS  stone page, level 1        512 × 512
    │   ├── ...
    │   ├── ASS  stone page, level 10         1 × 1
    │   ├── ASS  earth page, level 0       1024 × 1024
    │   ├── ASS  earth page, level 1        512 × 512
    │   ├── ...
    │   ├── ASS  earth page, level 10         1 × 1
    │   ├── ASS  RMUV  texture-to-page and UV mappings
    │   └── ASS  other permanent assets
    └── RM0  room assets and room RMUV mappings
```

In the trial, each image is a precomputed 16-bit TGA payload. The RMUV entry marks a mipmapped material and identifies its page. Reserved TGA asset IDs encode the page and level; the manifest builder checks for collisions, and the permanent-asset reader checks RMUV metadata before interpreting an ID as a mip level. A merged one-room level's room RMUV can refer to a page in `PERM`. The engine reads the lower levels individually and uploads them to the GPU; it does not generate mipmaps on the device. The main atlas and other permanent assets are still staged together in a temporary buffer during initial loading.

**Historical format question for the standalone trial.** assess whether the reserved-ID convention is sufficiently clear and maintainable, or whether a dedicated mip-chain descriptor should explicitly record each page, level, dimensions and payload. Validate whichever format is chosen across supported backends, context restoration and build dependencies before calling it production-ready.

1. Mark stone and earth as static opaque textures and declare how their edges sample (repeat or clamp). Keep the existing stone scale, triangle positions and UV repeat count fixed for the comparison. Inventory every draw using those materials, including draws that batch several atlas regions.
2. Have the packer filter each source image independently in linear light. At each retained level, fill a gutter with pixels from the opposite edge for repeat, or the nearest edge for clamp. Place each reduced tile at the scaled coordinates of its level-zero rectangle so the same UV addresses the same image at every level.
3. Pick the deepest level the page can safely sample. Require aligned tile origins and extents, room for the filter footprint at **both** levels used by trilinear filtering, and no overlaps with other eligible tiles. Have the packer emit that validated maximum level and reject unsafe layouts. Measure the safe depth and packing slack on the existing page before choosing a deeper chain. If the useful depth cannot fit, compare dedicated stone and earth textures with native repeat against the capped page, measuring extra bindings, memory and FPS before choosing.
4. Pack the lower levels as independently readable payloads alongside the base page. Record dimensions, format, level offsets and byte lengths, plus which materials can sample them. Report package size, upload bytes and peak staging memory. Stream one level at a time. Keep the source artwork at its existing resolution and precision.
5. Declare source images, packing rules, tool version and material metadata as build inputs. A stone edit must rebuild its chain and affected page and bundle. A changed placement must also invalidate dependent UV mappings. A second identical build should do no work.

## Engine implementation

The table records the original design. See the current support summary at the top for implemented paths and exclusions.

| Area | Original design |
|---|---|
| Asset reader and texture owner | Validate level bounds, sizes and page layout before upload. Extend the texture interface to upload a specified mip level and expose the resident maximum. Allocate lower levels only for eligible pages on supported backends. On partial upload or allocation failure, release incomplete resources and use the base page. Start in the [renderer interface](../../wfsource/source/gfx/renderer_backend.hp) and [PixelMap](../../wfsource/source/gfx/pixelmap.cc). |
| Material and batching | Select a base-only or mip sampler from the material policy and resident levels. Include sampling policy in the batch key so mixed indexed, opaque and UI draws receive the right sampler. Cache sampler state and keep the existing magnification filter. Inspect the [material path](../../wfsource/source/gfx/material.cc). |
| Live level setting | Expose **Mipmapping** in Gompa Level Settings. Off selects the base sampler. On requests the validated chain for eligible materials. Apply changes at a frame boundary and reset the request on level exit. Replace the spike’s global mailbox 235 and texture-size heuristic with this explicit contract. Compare cold starts separately because a live toggle may retain allocated levels. |
| Updates and restoration | Track which region each dynamic upload touches. Dynamic materials, fonts, UI, alpha cutouts and per-actor palette lookups use their existing base sampling. An update overlapping a mip-enabled region must switch that material to base sampling before its next draw. Restore eligible static levels from the bundle after context loss, replay dynamic updates through their existing path and discard texture state on unload. |
| Backend rollout | Implement uploads, a maximum mip level and trilinear minification in [modern GL](../../wfsource/source/gfx/glpipeline/backend_modern.cc). Verify Android GLES on cast1, cast2, Pixel and tablet, then desktop GL. Implement the same contract with Metal texture levels and sampler LOD limits and verify on Apple hardware before enabling it there. Backends without verified support load level zero. Inspect the [Metal backend](../../wfsource/source/gfx/metal/backend_metal.mm). |

## Verification and release decision

1. **Check the packed data.** Use contrasting neighbouring tiles and a repeating asymmetric edge pattern. Inspect every retained level and film a slow oblique camera sweep through the transitions. Look for foreign colours, seams, shimmer and loss of close-up detail. Include flags, dancer palettes, clock text and a dynamic upload in the same scene to catch sampling state leaking across draws.
2. **Measure on cast1.** Freeze a release APK and run it through the coordinator. Use the same settings, resolution and camera start for off/on/off. Warm up for 20 seconds and measure the Still view for 30 seconds, then replay at least one complete Journey loop per condition. Repeat the sequence to establish run-to-run variation. Collect presentation timestamps without screenshots during timing. Report mean presented FPS, worst five-second window, refresh-interval histogram and capture gaps. Identify the view for each repeatable dip. Report stage timings in scanlines where available.
3. **Exercise the lifetime of the resources.** Record engine-arena high-water mark, GPU-accounted memory and system headroom at load, after warmup and across screensaver rotation, suspend/resume and context recreation. Require successful restoration of textures and palettes, stable memory across rotations and successful loading within cast1’s 64 MB arena. Save raw captures and APK hashes beside the investigation.
4. **Use mipmapping by default.** Default the Gompa setting to on for eligible textures on supported backends, with an off option for comparisons. Verify visual quality, memory and the FPS benefit in a release build. Judge the **30 FPS Journey** separately. On cast1’s 59.94 Hz display the target is one presented frame every two refreshes (29.97 FPS). Publish the weakest five-second window and missed refreshes alongside the mean. If sections still fall short, keep their camera locations in the FPS investigation for the next profiling pass.
5. **Expand by evidence.** Advent now selects ten textures in [textile.flags](../../wflevels/advent_24_buildings/textile.flags). Compare textured walls with mipmaps off/on and the existing untextured baseline. Decide Advent’s default from its own results. Document the authoring fields, build dependencies and platform results in the level HOWTO. If a rollout regresses, select base sampling for that level or backend and omit its optional mip payload on the next build.
