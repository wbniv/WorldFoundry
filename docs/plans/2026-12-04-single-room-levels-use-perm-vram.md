# Engine: a level with one room keeps its textures in the permanent page

**Status (2026‑12‑17): merged into `2026-new-level` 2026‑12‑05 (`55c6b179e`; engine `b7ebf8f5d`), and the clocks were rebuilt for permanent pages (`20365e1f0`).** Earlier: phases 2–3 built on `perm-vram`, stopped at the size check. The core engine + cook diff is about 275 changed code lines (engine +103/−40, textile-rs +74/−15, the `VRPG` writer +43), over the ~150 this plan set as the sign of drift, so it waits for review before anything is pushed (see [Size check](#size-check-2026-12-04)). Phase 6 is partly done on the same branch (default On, holders and capabilities regenerated, HOWTOs, `--no-fps` removed pending Will's call); the per-level inventory is done (every level of both packs already carries the sheet; Minute Machine and Cuckoo Village gained capabilities files; see [Inventory](#inventory-2026-12-04)); phase 4 has cast1 measured (2026‑12‑04: `GL_MAX_TEXTURE_SIZE` 16383, four 2048 × 2048 pages with no GL error; the budget depends on a reading Will must choose, see [Measured on cast1](#measured-on-cast1-2026-12-04)); the tablet and the Pixel were offline. Will, on the preallocation design: "sounds perfect!"

Will, 2026‑12‑04, on the Gompa texture plan's ask for a 2048 × 2048 room page: "so we need an engine change :-O. For levels with only 1 room, we can allocate only the PERM VRAM and none of the rooms' VRAM."

This plan gates [the Gompa texture pages](2026-12-04-gompa-rocks-cliffs-wheel.md#texture-pages). It has no visible surface of its own, so it has no mockups: what it changes is where textures live in memory. The pictures it enables are that plan's.

## What happens today

A level's textures are cooked by `textile-rs` into one **room page** per room (`Room0.tga`, `RoomN.tga`) and one **permanent page** (`Perm.tga`) for what every room shares (Gompa's three skies). At run time `VideoMemory` (`wfsource/source/gfx/vmem.cc`) creates its slots when the engine starts, before it knows anything about the level:

- **9 transient slots** (`MAX_TRANSIENT_SLOTS = 9`, raised from 3 for the moon's chunk-streaming grid), each `--vram-slot-width × --vram-slot-height`;
- **1 permanent slot**, `--vram-perm-width × --vram-perm-height`;
- a palette slot for each of them.

Each slot is a `PixelMap` (`pixelmap.cc`) whose constructor allocates a CPU buffer of `width × height × 4` bytes. Its GL texture is created on the first load, at the slot's full size, not the loaded texture's size. A texture larger than its slot is a `FatalError` (`texture.cc`, "does not fit its … VRAM slot").

The sizes are command-line options, one set per app:

| Host | Transient slot | Perm slot | VRAM box |
|---|---|---|---|
| Desktop `capture.py` | 1024 × 1024 | 1024 × 1024 | 4096 × 2048 |
| Dream host default (`dream_host.cc`) | 1024 × 1024 | 1024 × 1024 | 2048 × 2048 |
| Clocks app (`src/clocks/assets/wf_args.txt`) | **2048 × 1024** (Cuckoo Village's page) | 1024 × 1024 | 2048 × 2048 |

So on the TV every clock has nine 2048 × 1024 room slots: about 72 MiB of CPU buffers, in address space at least. A one-room clock fills one of them. For Gompa to get a 2048 × 2048 room page, the Clocks app's slot height would have to double for every clock, and each loaded room texture would double on the GPU with it.

```mermaid
flowchart LR
  subgraph today["Today: sizes fixed at start-up, per app"]
    S["engine start<br/>--vram-slot 2048×1024<br/>--vram-perm 1024×1024"] --> V["VideoMemory<br/>9 room slots + 1 perm slot<br/>allocated now"]
    V --> L["level load"]
    L --> R0["Room0.tga → slot 0<br/>(must fit 2048×1024)"]
    L --> P["Perm.tga → perm slot<br/>(must fit 1024×1024)"]
  end
```

## Proposal

**A level with one room has no use for room slots.** Its one room is always resident and so is the perm page, and nothing ever streams. So:

1. **Cook (textile-rs).** When the level has exactly one room, put that room's textures into the **perm page** with the shared ones, and write no room page. The perm page grows to fit, in power-of-two steps up to 2048 × 2048 (4096 × 4096 where the device allows it; see step 4). Multi-room levels cook exactly as today.
2. **Load (engine).** Size the slots from the level, not from start-up:
   - The **perm slot** takes the size of the level's cooked perm page, read from its chunk header when the level loads.
   - **Room slots are preallocated when the level loads, before its first frame**, never during play (Will: "is there a way to preallocate the room textures before level start? i'm worried about time to allocate the VRAM during the game already running (plus other reasons relating to fragmentation and tracking)"). The level already declares how many room slots it needs (the `SLOT` count in its RAM chunk, `AssetManager::_numActiveRoomSlots`). The cook adds the largest room page's size beside it. `VideoMemory` allocates exactly that many slots at that size, CPU buffers and GL textures both, at level load, and frees them only at level shutdown. A one-room level whose textures are in the perm page declares none and allocates none.
   - **Changing room never allocates.** Leaving a room releases only its *contents*: today `FreeRoomSlot` frees the room's asset data and unbinds its objects, which stays as it is. The slot and its GL texture remain. The next room's page is uploaded into the existing texture (`glTexSubImage2D`), so play involves no texture creation, no fragmentation, and a fixed set of textures to track. Today `PixelMap::Load` destroys and recreates the slot's GL texture on every load (`DestroyLiveTexture` then `CreateTexture`). That is an allocation during play, and this change removes it.
   - `--vram-slot-*` and `--vram-perm-*` stay as **upper limits** and as the defaults for levels cooked before this change. A page larger than the limit, or than the GPU's `GL_MAX_TEXTURE_SIZE`, is still a loud `FatalError`, now naming the level and the page.
3. **The UV box.** Today texture coordinates are normalised by the VRAM box (`Display::VRAMWidth/Height` in `material.cc`'s `CalcVRAMuv`). Each slot is its own GL texture in the GL build, so the coordinates must be normalised by the **slot's** size instead. I will confirm this, and fix it if needed, as the first step, before anything else changes: a perm page bigger than the box would otherwise sample the wrong pixels.
4. **Device limits.** Measure the maximum texture size and the texture memory each device allows, record them in this plan, and cap the cooked page at the smallest ([Maximum VRAM per device](#maximum-vram-we-can-request-per-device)).

```mermaid
flowchart LR
  subgraph after["After: sizes come from the level"]
    C["textile-rs<br/>1 room? → its textures go into Perm.tga"] --> LV["level .iff<br/>Perm 2048×2048, no room page"]
    LV --> LD["level load"]
    LD --> PS["perm slot created at 2048×2048<br/>(the page's own size)"]
    LD --> RS["room slots: the level's declared count,<br/>at its largest room page's size,<br/>allocated now, kept until level shutdown"]
    RS -.->|"each room change"| UP["upload into the existing texture<br/>(no allocation)"]
  end
```

```mermaid
sequenceDiagram
  participant E as engine start
  participant V as VideoMemory
  participant L as level loader
  participant G as GPU
  E->>V: limits only (--vram-slot-*, --vram-perm-*)
  L->>V: perm page header 2048×2048
  V->>G: create the perm texture, 2048×2048
  L->>V: declared room slots 0 (one-room level, textures in perm)
  Note over V,G: no room slot, no room texture
  Note over L,G: a multi-room level gets N slots at its largest room page size, created here before the first frame, and room changes upload into them
```

**What it buys Gompa.** All of its textures (the existing atlas, the yak sheet, the flags, the skies and the three new pages) fit one 2048 × 2048 perm page. The cost is one 2048² texture, 16 MiB on the GPU and the same in CPU buffer. Today Gompa holds a 2048 × 1024 room slot (8 MiB) plus a 1024² perm slot (4 MiB) plus the other eight unused room slots. Every other clock with one room gains the same way: no empty room slots, and a perm slot no bigger than its textures.

## Also in this pass: Show framerate defaults to On

Will, 2026‑12‑04: "while you're doing a pass on all the levels, also default 'Show FPS' to on (and update HOWTO)".

**Today.** The global sheet (`wfsource/source/oas/global_settings.inc`) gives every settings holder `Show framerate`, a live checkbox with default **0**. At level load the engine applies a stored "1" and leaves a "0" alone (`global_settings.cc`, `showFramerate`). The Dream host starts the engine with `--no-fps`, so on the TV the counter is off unless a level stores "1".

**Change.**

- The default in `global_settings.inc` becomes **1**.
- Every holder's `.oad` and `.ht` are regenerated: `oas2oad` for each holder that includes the sheet, plus `regen-headers.sh`.
- Every level's phone capabilities are regenerated (`scripts/gen-settings-capabilities.py`).
- Every level is rebuilt in the same pass as the VRAM recook, so its exported settings carry the new default.
- On the TV, a level's stored "1" turns the counter on despite `--no-fps`. A device where someone saved "0" for a level keeps it off, since a saved choice wins.

**Every level already carries the sheet** (Will: "does this address the settings changes required for aquarium and 3d clocks?"). An earlier grep of each level's `.lev` for the field's name reported Minute Machine, Cuckoo Village and all 12 tanks as missing it. That list was stale: a `.lev` stores a holder's field only when it differs from the default, so the name never appears there. Will: "seems stale".

### Inventory, 2026‑12‑04

Resolved level by level on branch `perm-vram`: the holder is the object the level's `.lev` places whose `Class Name` is a settings holder (an `.oas` that includes `settings.inc`); "sheet" means that `.oas` includes `global_settings.inc`; "built" means `wflevels/<id>-standalone.iff` lists `Show framerate`; capabilities is the file whose owner is that object's actor index and whose type is the holder's (generator `--out` in `build.sh`, `wflevels/<id>/settings-capabilities.json`, or an Android asset). `scripts/audit-level-settings.py --roster levels` agrees: every reachable level lists the field, with snowgoons and marble-madness-3d-astra exempt as before. `tests/test_global_level_settings.py` asserts every row.

| Pack | Level | Holder object (class) | Sheet | Built | Capabilities |
|---|---|---|---|---|---|
| 3D Clocks | Minute Machine | `MinuteMachineSettings` (levelsettings) | yes | yes | `wflevels/minute_machine/settings-capabilities.json` (new, this pass) |
| 3D Clocks | Tide Harbour | `TideHarbourSettings` (tideharboursettings) | yes | yes | `android/screensaver/src/clocks/assets/tide-harbour-settings.json` |
| 3D Clocks | Train Loops | `TrainLoopsSettings` (trainloopssettings) | yes | yes | `wflevels/train_loops/settings-capabilities.json` |
| 3D Clocks | Bamboo Tipper and Pond | `BambooPondSettings` (bamboopondsettings) | yes | yes | `wflevels/bamboo_tipper_pond/settings-capabilities.json` |
| 3D Clocks | Triple-axis Tourbillon | `TourbillonSettings` (tourbillonsettings) | yes | yes | `wflevels/triple_axis_tourbillon/settings-capabilities.json` |
| 3D Clocks | Cuckoo Village | `CuckooVillageSettings` (cuckoovillagesettings) | yes | yes | `wflevels/cuckoo_village/settings-capabilities.json` (new, this pass) |
| 3D Clocks | Moon Lantern | `MoonLanternSettings` (moonlanternsettings) | yes | yes | `wflevels/moon_lantern/settings-capabilities.json` |
| 3D Clocks | Metronome Forest | `MetronomeForestSettings` (metronomeforestsettings) | yes | yes | `wflevels/metronome_forest/settings-capabilities.json` |
| 3D Clocks | Lighthouse | `LighthouseSettings` (lighthousesettings) | yes | yes | `wflevels/lighthouse/settings-capabilities.json` |
| 3D Clocks | Anamorphic Shards | `AnamorphicShardsSettings` (anamorphicshardssettings) | yes | yes | `android/screensaver/src/clocks/assets/anamorphic-shards-settings.json` |
| 3D Clocks | Hour Tree | `HourTreeSettings` (hourtreesettings) | yes | yes | `wflevels/hour_tree/settings-capabilities.json` |
| 3D Clocks | The Corolla Gauge | `CorollaGaugeSettings` (corollagaugesettings) | yes | yes | `wflevels/corolla_gauge/settings-capabilities.json` |
| 3D Clocks | Dutch Cuckoo Village | `DutchCuckooVillageSettings` (dutchcuckoovillagesettings) | yes | yes | `wflevels/dutch_cuckoo_village/settings-capabilities.json` |
| 3D Clocks | Mirror and Haze | `MirrorHazeSettings` (mirrorhazesettings) | yes | yes | `wflevels/mirror_haze/settings-capabilities.json` |
| 3D Clocks | Globe in a 24‑hour Sun Ring | `GlobeSunRingSettings` (globesunringsettings) | yes | yes | `wflevels/globe_sun_ring/settings-capabilities.json` |
| 3D Clocks | Lava lamp | `LavaLampSettings` (lavalampsettings) | yes | yes | `wflevels/lava_lamp/settings-capabilities.json` |
| 3D Clocks | Cloudgate Gompa | `MonasterySettings` (monasterysettings) | yes | yes | `wflevels/monastery_village/settings-capabilities.json` |
| 3D Clocks | Lantern Bridge | `LanternBridgeSettings` (lanternbridgesettings) | yes | yes | `wflevels/lantern_bridge/settings-capabilities.json` |
| Aquarium | Clownfish & Sea Anemone | `LevelSettings` (levelsettings) | yes | yes | none (no `actor-map.json` either) |
| Aquarium | Blue Shrimp | `LevelSettings` (levelsettings) | yes | yes | none |
| Aquarium | Calm Betta | `LevelSettings` (levelsettings) | yes | yes | none |
| Aquarium | Jellyfish | `JellyfishSettings` (jellyfishsettings) | yes | yes | none |
| Aquarium | Lionfish | `LevelSettings` (levelsettings) | yes | yes | none |
| Aquarium | Planted Tank | `PlantedTankSettings` (plantedtanksettings) | yes | yes | none (the separate Planted app's `planted-settings.json` describes its own level's object, not this tank's) |
| Aquarium | Asian Arowana | `LevelSettings` (levelsettings) | yes | yes | none |
| Aquarium | Tiger Barbs | `LevelSettings` (levelsettings) | yes | yes | none |
| Aquarium | Gulf of Thailand Reef | `ReefSettings` (reefsettings) | yes | yes | none |
| Aquarium | Gulf of Thailand Reef ‑ Anime | `ReefSettings` (reefsettings) | yes | yes | none |
| Aquarium | Sea Stars | `SeaStarsSettings` (seastarssettings) | yes | yes | `android/screensaver/src/aquarium/assets/sea-stars-settings.json` |
| Aquarium | Discus | `DiscusSettings` (discussettings) | yes | yes | none |

What this means:

- **No level needed the sheet added.** All 30 holders include `global_settings.inc` and every built level lists `Show framerate`, so no `.oas` changed and no level was rebuilt for the sheet.
- **Tide Harbour and Anamorphic Shards had capabilities all along.** Their `build.sh` writes them to the Clocks flavor's assets rather than to `wflevels/<id>/settings-capabilities.json`. Both carry `Show framerate` On.
- **Minute Machine and Cuckoo Village gain capabilities** in this pass: a generator command in each `build.sh` (the same form as every other clock), run through `scripts/clock_capabilities.py`.
- **"Phone capabilities" is a file, not a working phone form.** Of all these files, only Sea Stars' is served to the phone: `TankSettingsProvider` reads `sea-stars-settings.json`, and `ClocksSettingsProvider` serves only the rotation choice. No code reads `wflevels/*/settings-capabilities.json` at runtime. **Open, for Will:** whether the 11 other tanks get capabilities files, and how the Aquarium and Clocks phone forms reach a level's settings, is a design decision this plan does not make; the test lists those 11 tanks as an expected gap (strict xfail).
- **Built levels may still carry the old default.** Every built level predates the change to 1, and levcomp fills an unset field from the `.oad` at compile time, so a built holder probably stores "0" (not decoded here). That is harmless: the engine leaves a stored "0" alone and, with `--no-fps` gone, the counter is on. Each level picks up "1" when it is next rebuilt (the VRAM recook pass).

So this pass also:
1. ~~**Inventory.**~~ Done 2026‑12‑04, the table above.
2. ~~**Every level gets the sheet.**~~ Nothing to add: every level already has it (table above). The two clocks without a capabilities file got one.
3. **`--no-fps` in the Dream host.** **Decided by Will, 2026‑12‑04:** "yes: confirming the frame-rate counter should be on by default on the TV (dropping --no-fps). yes, defaulted on in the level settings. all levels should have this setting". Done on branch `perm-vram` (`f7da54e7a`: `dream_host.cc` passes no `--no-fps`, `tests/test_dream_host_vram.py` asserts it). It goes, so On is the default on the TV and a level's saved "0" is the only way to turn the counter off. If Will wants it kept, a stored "1" still overrides it. A test asserts whichever is chosen.

**HOWTO.** See [HOWTO updates](#howto-updates).

**Test.** `tests/test_global_level_settings.py` gains a check that the sheet's `Show framerate` default is 1 and that every compiled holder `.oad` carries it. For every level of both packs it also asserts that the level places one holder whose `.oas` includes the sheet, that the built level lists `Show framerate`, and that a capabilities file describes that holder with `Show framerate` On (the 11 tanks without one are a strict xfail until the phone-form decision above).

## HOWTO updates

Will: "and update the HOWTO, too!" In the same change as the code:

- **`docs/howto/combine-levels-chooser-and-screensaver-launch.md`:**
  - **"The settings every level offers"**: `Show framerate` defaults to **On**. Every level in a pack must carry the global sheet: its own holder includes it, or a minimal `LevelSettings` object stands in. Say what `--no-fps` does after the decision above.
  - **The VRAM paragraph** (the per-flavor `wf_args.txt`): the sizes are now per-device upper limits, not slot sizes. A level's slots come from its own cooked pages, allocated at level load and freed at level shutdown. A one-room level's textures live in the perm page. Give the per-device maximums once measured.
- **`docs/howto/cuckoo-clock-village.md`**: the settings table's `Show framerate` default becomes On.
- **`docs/level-building.md`**: the "choose texture page dimensions and runtime VRAM slots together" paragraph is rewritten. Page sizes now come from the cook (one-room levels: one perm page up to the device cap), and no `--vram-slot-*` switch is needed per level. It links this plan.

## Maximum VRAM we can request, per device

Will: "also include in plan: maximum VRAM we can request per device".

Two limits bound what a level can ask for, and the smaller one wins:

1. **The largest single texture**, `GL_MAX_TEXTURE_SIZE`. Every slot is one GL texture, so this caps the edge of any one page (a 2048 × 2048 perm page needs 2048).
2. **The memory the app may use for textures.** Each page costs `w × h × 4` bytes on the GPU (RGBA8) and the same again in the `PixelMap` CPU buffer, which is kept after upload. A TV with little RAM kills a Dream that grows too far.

| Device | GPU (from our engine logs) | RAM (spec) | `GL_MAX_TEXTURE_SIZE` | Texture budget |
|---|---|---|---|---|
| cast1, Chromecast HD (Google TV) | Mali‑G31, OpenGL ES 3.2 v1.r47p0 | 1.5 GB (MemTotal 1,439,364 kB) | **16383** measured; largest power-of-two texture that uploaded: 8192 × 8192 | 4 pages of 2048 × 2048 kept with no GL error, stopped by the PSS cap; ceiling **128 MiB** or **32 MiB** depending on what PSS counts (see [Measured on cast1](#measured-on-cast1-2026-12-04)); Will to choose |
| Lenovo Tab P11 Pro (TB‑J706F) | Adreno (Snapdragon 730G) | 4–6 GB | not measured: offline 2026‑12‑04 | not measured: offline |
| Pixel 8 Pro | Mali‑G715 | 12 GB | not measured: offline 2026‑12‑04 | not measured: offline |

No numbers go in the table from memory. They are measured in phase 4:

- **Texture size.** The engine logs `GL_MAX_TEXTURE_SIZE` (and `GL_MAX_RENDERBUFFER_SIZE`) once at start-up, beside the `GL_RENDERER` line it already prints. A coordinator `check` job on each device reads the log.
- **Memory.** The Dream host logs Android's view of the app at start-up: `ActivityManager.getMemoryClass()`, `getLargeMemoryClass()`, `isLowRamDevice()`, and `MemTotal`/`MemAvailable` from `/proc/meminfo`.
- **A probe level.** A test-only level allocates and uploads 2048 × 2048 pages one at a time, logging PSS and `glGetError` after each. It stops at the first `GL_OUT_OF_MEMORY`, at a PSS ceiling of 60 % of the memory class, or at 16 pages. It runs once per device on the coordinator, under `record` so the logcat survives an app death. The last good count × 32 MiB (GPU + CPU) is that device's measured texture ceiling.

### Measured on cast1, 2026‑12‑04

**How.** The probe became a test in the WF Native Tests app (`gl-vram-probe`, [`android/native-tests/gl_vram_probe.cc`](../../android/native-tests/gl_vram_probe.cc)), not a level. That app has its own package (`org.worldfoundry.nativetests`), so cast1's Clocks app and its Gompa setting were never touched. It runs as an ordinary coordinator `check`, whose evidence is the app's own `wf.log`, flushed line by line, so a death would still leave the last page that worked. Coordinator job `J‑5b7a652fb450`, APK sha256 `05c5d917…`, armeabi‑v7a (the ABI the engine runs on cast1). Raw output and summary: [`docs/diagnostics/perm-vram-cast1-2026-12-04/`](../diagnostics/perm-vram-cast1-2026-12-04/). The engine logs `GL_MAX_TEXTURE_SIZE` from `VideoMemory` (it prints no `GL_RENDERER` line on this branch, so the probe prints the renderer itself), and the Dream host now logs the memory class and `ro.config.low_ram` at each run.

| Measure | cast1 |
|---|---|
| `GL_MAX_TEXTURE_SIZE` / `GL_MAX_RENDERBUFFER_SIZE` | 16383 / 16383 (not a power of two: the driver's own value) |
| Largest single texture that uploaded, was sampled and finished | 8192 × 8192 (256 MiB), `GL_NO_ERROR`; 16384 is over the limit and was not tried |
| `getMemoryClass` / `getLargeMemoryClass` | 128 MB / 256 MB (`dalvik.vm.heapgrowthlimit=128m`, `heapsize=256m`) |
| `isLowRamDevice` | false (`ro.config.low_ram` unset) |
| MemAvailable at the start | 518,820 kB |
| 2048 × 2048 pages kept (each + 16 MiB CPU copy) | 4, every one `GL_NO_ERROR`; stopped by the PSS cap (78,643 kB = 60 % of 128 MB), never by `GL_OUT_OF_MEMORY` |
| Cost per page | smaps PSS +16.4 MiB per page (the CPU copy only); MemAvailable −32 MiB per page (CPU copy + texture) |
| Low-memory kills during the run | none in the job's logcat |

Per page, from the log: PSS 44,269 / 60,673 / 77,073 / 93,461 kB (baseline 27,217); MemAvailable 465,668 / 432,404 / 399,392 / 369,888 kB.

**The texture memory does not show in the PSS the probe read.** `/proc/self/smaps_rollup` grew 16.4 MiB a page, exactly the CPU copy, while MemAvailable fell 32 MiB a page. Mali's texture memory is reported to Android through memtrack (the `GL mtrack` row of `dumpsys meminfo`), which the app cannot read for itself. So the plan's rule gives two answers from the same run:

| What "PSS" counts | Pages under the cap | Ceiling (× 32 MiB) | Per-level budget (half) |
|---|---|---|---|
| smaps PSS, as the probe measured (CPU copies only) | 4 (the 4th crossed it) | 128 MiB | 64 MiB |
| smaps PSS + the texture memory, as `dumpsys meminfo` TOTAL counts it | 1 (the 2nd crosses it: 60,673 + 32,768 kB) | 32 MiB | 16 MiB |

**And the cap is a policy, not a limit the device showed.** The memory class is the Java heap's limit; native and GL memory are not bound by it, and the probe saw no GL error, no kill, and 370 MB still available after four pages. The Clocks app itself already runs above 60 % of 128 MB on cast1: Gompa at 109–127 MB PSS ([gompa layout plan](2026-12-03-gompa-layout-and-paths.md)), the lava lamp at 73–75 MB. Applied to the real app rather than to the probe's 27 MB baseline, the rule would leave no budget at all.

**Decided, 2026‑12‑04:** Will accepted the texture-counted reading (32 MiB ceiling, 16 MiB per level), which holds once a page keeps no CPU copy ([free the texture CPU copy](2026-12-04-free-texture-cpu-copy.md)), and asked for cast1's limits to be every app's default. **Defaults change** (commit `143869fb1` on branch `perm-vram-defaults`, so it reverts alone; **merged locally into `perm-vram` 2026‑12‑05 as `917f3d1e6`**, after that plan's verification steps 1 and 2 passed; not pushed):

| Limit | Before | Default now | Why |
|---|---|---|---|
| `--vram-width/height` (page-edge ceiling) | engine 1024 × 512, Dream host and Aquarium 2048 × 2048 | 8192 × 8192 everywhere | cast1's largest power-of-two texture (`GL_MAX_TEXTURE_SIZE` 16383). In the GL build the box allocates nothing; it bounds the range checks |
| `--vram-perm-width/height` | engine 2048², Dream host and Aquarium 1024², Clocks 2048² | 2048 × 2048 everywhere | 16 MiB, the per-level budget. The perm slot is made at its page's size, so old cooks pay nothing more |
| `--vram-slot-width/height` | engine 256², Dream host and Aquarium 1024², Clocks 2048 × 1024 | **unchanged** | A level cooked without `VRPG` makes every declared room slot at this size (the moon's nine) |

The Clocks `wf_args.txt` keeps only its slot (2048 × 1024, Cuckoo Village's page), and the Aquarium's only its slot (1024²). Every device other than cast1 is unmeasured: the tablet (Adreno) and the Pixel (Mali‑G715) were offline, so these defaults are cast1's, not a proven minimum across the pack's devices.

After the merge (2026‑12‑05, worktree container): `pytest tests/test_dream_host_vram.py tests/test_aquarium_thai_reef.py::test_reef_room_pages_fit_aquarium_texture_slots tests/test_seahorse_asset.py` → `27 passed, 1 skipped`; the Debug + ASan engine rebuilt from the merge passes `pixelmap_context_loss_gl` (`ok`) and `level_texture_slots` (`PASS`), and its `-h` prints the new defaults:

```
	--vram-width N		Total VRAM box width  (default 8192)
	--vram-height N		Total VRAM box height (default 8192)
	--vram-slot-width N	Transient texture slot width  (default 256)
	--vram-slot-height N	Transient texture slot height (default 256)
	--vram-perm-width N	Permanent texture slot width  (default 2048)
	--vram-perm-height N	Permanent texture slot height (default 2048)
```

`dream_host.cc` is Android-only and was not compiled here; its argv is checked by `tests/test_dream_host_vram.py`. No Clocks or Aquarium APK was built or installed with the new defaults.

**Open for Will:** which ceiling defines the budget. Under the first reading Gompa's one 2048 × 2048 perm page (32 MiB with its copy) fits; under the second it does not, and the texture plan's half-size fallback applies. A ceiling based on what the device tolerates (MemAvailable, or a probe run past the cap until `GL_OUT_OF_MEMORY` or a kill) would be a new rule, not this plan's. (Chosen 2026‑12‑04: see above.)

**The rule that comes out of it:**

- **Per-page cap.** The page edge a cook may produce is the smallest `GL_MAX_TEXTURE_SIZE` among the devices a pack targets. The Clocks pack targets cast1, the tablet and the Pixel.
- **Per-level budget.** A level's total texture memory (perm page plus any room pages, × 2 for the CPU copy) stays under **half** of the smallest measured ceiling, which leaves room for the rest of the app.
- **Checks.** textile-rs warns when a cook breaks either limit. A test fails when a level in a pack's roster does.
- **At run time.** The engine reads the device's own `GL_MAX_TEXTURE_SIZE` at start. A page larger than it is a `FatalError` that names the level, the page and the limit, never a silent downscale (house rule: fail loud).

**What is expected for Gompa:** one 2048 × 2048 perm page, 32 MiB with its CPU copy. If cast1's ceiling turns out lower than about 64 MiB, the texture plan's fallback applies: the textures go in at half size. Measured: 128 MiB or 32 MiB, by the reading above; the per-page cap from cast1 alone is 8192 (16383 is not a power of two), and the pack-wide cap waits for the tablet and the Pixel.

## Compatibility and risk

- **Multi-room levels** (the moon, SMB, the older games) keep their room pages. Their slots are now created at level load: the declared count, at the largest room page's size. The moon's 3 × 3 streaming ring declares nine and gets nine, all before its first frame.
- **Old cooked levels** have room pages and a small perm page. They load as before. A level cooked before the change, with a perm page larger than the limit, cannot exist: today's cook would already have failed.
- **Level switching** in one process (the Clocks chooser, the Aquarium menu): slots are freed only at level shutdown and created again at the next level's load, at that level's sizes, not reused at the first level's size. That is the case to test, Gompa ↔ a clock with a small page, both ways, several times.
- **Memory.** CPU buffers fall a lot on the TV (no unused room slots). GPU textures: one per loaded page, sized to the page.
- **Asset IDs.** Textures in the perm page already use the perm slot's index (`VideoMemory::PERMANENT_SLOT`) in their packed IDs, so moving the room's textures there is the same path the skies take today.

## Phases

```mermaid
flowchart LR
  P0["0. Review"] --> P1["1. UV normalisation<br/>by slot size (check, fix)"]
  P1 --> P2["2. Level-sized slots, preallocated<br/>at level load (engine)"]
  P2 --> P3["3. textile-rs: one room →<br/>perm page"]
  P3 --> P4["4. Device limits;<br/>cast1, tablet, Pixel"]
  P4 --> P6["6. Show framerate on by default<br/>(every holder, every level, HOWTO)"]
  P6 --> P5["5. Gompa's texture pages go in<br/>(the other plan)"]
```

1. ~~**UV normalisation.** Read `CalcVRAMuv` and its callers.~~ **Done 2026‑12‑04: nothing to change.** In the GL build `CalcVRAMuv` (`material.cc`, the non-`VIDEO_MEMORY_IN_ONE_PIXELMAP` branch) writes texel coordinates and validates them against the **bound** `PixelMap` (`GetBaseXSize`/`GetBaseYSize`). Every renderer then divides by that same bound map's size (`rendgtp.cc:59`, `rendgtl.cc:45`, `rendftp.cc:45`, `rendftl.cc:45`, `rendmatt.cc:92`, `gl/display.cc:1447`). The VRAM box (`Display::VRAMWidth/Height`) is used only by the legacy packed-VRAM branch, so a perm page larger than the box samples correctly. The desktop test with named colours stays in phase 3, where a one-room level first cooks into a large perm page.
2. **Engine.** `VideoMemory` keeps limits. At level load it creates the perm slot and the declared room slots at the level's page sizes, and it frees them at level shutdown. Room changes upload into the existing textures (`glTexSubImage2D`) and never create one. The cook writes the largest room page's size beside the `SLOT` count. Unit tests in the engine's test suite: one-room level, multi-room level, level switch.
3. **textile-rs.** Single-room levels pack everything into the perm page (`textile.flags` can force either way). `cargo test`, plus a cooked Gompa that shows no `Room0.tga` and a 2048 × 2048 `Perm.tga`.
4. **Devices.** Log `GL_MAX_TEXTURE_SIZE` and Android's memory class at start-up; run the probe level on cast1, the tablet and the Pixel; fill in the table and the rule. Then the full Clocks pack on cast1: every clock loads, including from the chooser, switching back and forth. Record PSS and fps against today's (gompa17 record: 15.2 ms at the defaults).
5. **Gompa.** Hand back to the texture plan: three extra pages, all in the perm page.
6. **Show framerate On by default.** Change the sheet's default, regenerate every holder and every level's capabilities, rebuild every level in the same pass as the VRAM recook, and update the two HOWTOs ([section above](#also-in-this-pass-show-framerate-defaults-to-on)).

## Verification

1. Engine unit tests, in the Linux container: the one-room, multi-room and level-switch cases pass, and a page larger than the limit fails loudly.
2. `cargo test --manifest-path wftools/textile-rs/Cargo.toml`, and a one-room cook writes only `Perm.tga`.
3. Desktop: the moon (multi-room, streaming) and every clock render as before (captures compared with today's). Gompa with its old textures in the perm page is identical to gompa17.
4. cast1: the whole Clocks pack loads and switches clocks from the chooser 10 times without a `FatalError`. PSS and fps are recorded and are no worse than today.
5. The per-device table is filled from measurements, the probe's logs are kept, and textile-rs warns on a page over the cap.

## The change must stay small, and its diff goes in this plan

Will: "after implementation, include/attach/embed simulated PR on/in the plan, too; the implementation should be VERY SMALL and i want to confirm that's what you've implemented".

**Size target.** The engine change is the core and is meant to be tens of lines, not hundreds:

- `vmem.cc`: create the level's slots at level load at its page sizes, instead of fixed-size slots at construction; `pixelmap.cc`: re-upload into the existing texture instead of recreating it.
- `assslot.cc`: pass the page size.
- `material.cc`: normalise UVs by the slot.
- textile-rs: route a one-room level's textures to the perm page.

The device probe level and the start-up logging are separate, test-only additions, and they are kept out of the core diff.

**After implementation**, this plan gets a section **"Simulated PR"**, written as the pull request would be:

- a title and a summary of what changed and why;
- the effect on each target (desktop, cast1, tablet, Pixel; "none" where none);
- the files touched, with lines added and removed (`git diff --stat`);
- **the complete diff of the engine and cook change, embedded inline** as a ```diff block, so it can be read and confirmed in the plan without opening the repository. The probe level and the tests are listed by name with their size and linked, not inlined, so the core change stays readable;
- the tests run and their output, and the device measurements.

If the core diff grows past about 150 lines, that is a sign the design has drifted. The plan then stops and says why before going further.

## Size check, 2026‑12‑04

Built and verified (Debug + ASan, Linux container): `level_texture_slots_test` 13/13 PASS (multi-room: 3 room + 1 perm slot created at load, five room changes create no texture; one-room: only the perm slot; level switch both ways; three over-limit FatalErrors); SMB four-world in-process transitions PASS; lava lamp (old cook) PASS; Gompa recooked: `Perm.tga` 2048 × 768, `Room0.tga` 0 × 0, `VRPG` 0 × 0, same frame as the legacy cook except the moving yaks, snow and the fps digits.

Why it is bigger than planned:
- **The room page size had to travel.** Nothing in a level said its largest room page before its rooms load, so the cook writes `'VRPG' w h` into RAM (`scripts/attach_room_page_size.py`, called by `build_level_binary.sh`) and `level.cc` reads it (+43 and +8).
- **A room cooked into perm has to sample the perm slot.** `AssetSlot` now keeps its own `PixelMap*`: the perm slot is created at the perm page's TGA header size, and a room whose page is 0 × 0 binds to the perm slot (+21).
- **`VideoMemory`** loses its construction-time texture slots and gains create-at-load / free-at-shutdown with the limit and `GL_MAX_TEXTURE_SIZE` checks (+67/−34, a third of it comments).
- **`PixelMap::Upload`** re-uploads into the live texture (`UpdateTextureRGBA8`) instead of recreating it (+30/−22, mostly moved lines).
- **textile-rs** needs a trial packer to grow the perm page by powers of two (+74/−15).

Options for review: accept it as is; or drop `VRPG`, which removes about 50 lines but creates every declared room slot at the `--vram-slot-*` limit, so a one-room level would again hold one unused room slot (8 MiB on the TV at 2048 × 1024).

## Simulated PR

**Status:** the diff below is the real one, `82310ac89..b7ebf8f5d` on branch `perm-vram` (`.worktrees/perm-vram`), generated from git, restricted to the engine and cook files. It is **367 changed lines including comments, about 275 of them code**, which is past the plan's ~150-line stop. Will, 2026‑12‑04: "keep for now and i'll review". Nothing is pushed.

**Title:** Level-lifetime VRAM slots; a one-room level cooks into the perm page.

**What and why.** Texture slots were created once at engine start at one app-wide size, and `PixelMap::Load` destroyed and recreated a slot's GL texture on every room load. Now the level declares its room-slot count (`SLOT`) and the size of its largest room page (new `'VRPG' w h` in the RAM chunk, written by `scripts/attach_room_page_size.py`); `VideoMemory` allocates exactly that many slots at level load, before the first frame, plus the perm slot at the perm page's size, and frees them at level shutdown. A room change uploads into the existing texture with `glTexSubImage2D` and allocates nothing. textile-rs routes a one-room level's textures into `Perm.tga` (power-of-two growth up to 2048 × 2048) and writes `Room0.tga` as 0 × 0, so such a level creates no room slot. `--vram-*` become upper limits, and a page over a limit or over `GL_MAX_TEXTURE_SIZE` is a FatalError that names the page.

**Effect per target.**

| Target | Effect |
|---|---|
| Desktop (Linux, Debug + ASan) | Verified in containers: slot test 13/13, SMB level switches, lava lamp. |
| cast1 (Mali-G31) | Not run. A one-room level holds no unused 8 MiB room slot; multi-room levels create exactly their declared slots. Device runs are phase 4. |
| Tablet (Adreno), Pixel (Mali-G715) | Not run; both offline. Same engine path as cast1. |
| Levels cooked before this change | No `VRPG`: fall back to the `--vram-slot` size, as today. |

**Files touched** (`git diff --stat`):

```
 scripts/attach_room_page_size.py         |  50 +++++++++++++++
 wfsource/source/asset/assets.cc          |   5 +-
 wfsource/source/asset/assets.hp          |   2 +-
 wfsource/source/asset/assslot.cc         |  21 ++++++-
 wfsource/source/asset/assslot.hp         |   1 +
 wfsource/source/asset/assslot.hpi        |   2 +-
 wfsource/source/game/level.cc            |  10 ++-
 wfsource/source/gfx/pixelmap.cc          |  47 ++++++++------
 wfsource/source/gfx/pixelmap.hp          |   3 +
 wfsource/source/gfx/vmem.cc              | 102 ++++++++++++++++++++-----------
 wfsource/source/gfx/vmem.hp              |  15 ++++-
 wfsource/source/gfx/vmem.hpi             |   3 +-
 wftools/textile-rs/src/bitmap.rs         |   6 +-
 wftools/textile-rs/src/config.rs         |   5 ++
 wftools/textile-rs/src/main.rs           |  45 ++++++++++++--
 wftools/textile-rs/src/texture.rs        |  46 +++++++++++---
 wftools/wf_blender/build_level_binary.sh |   4 ++
 17 files changed, 289 insertions(+), 78 deletions(-)
```

The tests (`tests/level_texture_slots_test.cc`, `tests/test_attach_room_page_size.py`, and the settings tests) are listed, not inlined. The device probe and the Android memory-class logging are phase 4 and not written. The Show framerate default, the `--no-fps` removal, the regenerated holders and capabilities, and the HOWTOs are separate commits (`f7da54e7a`, `6bb915195`, `49748c2f0`), not part of this diff.

**The complete engine and cook diff:**

```diff
diff --git a/scripts/attach_room_page_size.py b/scripts/attach_room_page_size.py
new file mode 100644
index 000000000..7a80c8e6a
--- /dev/null
+++ b/scripts/attach_room_page_size.py
@@ -0,0 +1,50 @@
+#!/usr/bin/env python3
+"""Write a standalone level's largest room page size beside SLOT in its RAM chunk.
+
+The engine creates the level's room texture slots at this size when the level
+loads ('VRPG' width height, appended to RAM like the IPLT/DLOG locators); 0x0
+means the rooms are cooked into the perm page, so it creates none. See
+docs/plans/2026-12-04-single-room-levels-use-perm-vram.md.
+
+  attach_room_page_size.py LEVEL-standalone.iff RoomN.tga...
+"""
+import argparse
+from pathlib import Path
+import struct
+
+SECTOR = 2048
+TAG = b'VRPG'
+
+
+def page_size(tga):
+    width, height = struct.unpack_from('<HH', tga, 12)
+    return width, height
+
+
+def attach(level, width, height):
+    data = bytearray(level)
+    if len(data) < 2 * SECTOR or data[SECTOR:SECTOR + 4] != b'RAM\0':
+        raise ValueError('expected a standalone level with RAM at sector one')
+    size = struct.unpack_from('<I', data, SECTOR + 4)[0]
+    end = SECTOR + 8 + size
+    if end + 8 > 2 * SECTOR or data[end:end + 4] != b'ALGN':
+        raise ValueError('RAM padding absent')
+    pad = struct.unpack_from('<I', data, end + 4)[0]
+    if end + 8 + pad != 2 * SECTOR or pad < 12:
+        raise ValueError('invalid or insufficient RAM padding')
+    if any(data[i:i + 4] == TAG for i in range(SECTOR + 44, end - 11, 4)):
+        raise ValueError('room page size already present; rebuild from the unmodified level')
+    struct.pack_into('<I', data, SECTOR + 4, size + 12)
+    data[end:end + 20] = TAG + struct.pack('<II', width, height) + b'ALGN' + struct.pack('<I', pad - 12)
+    return bytes(data)
+
+
+if __name__ == '__main__':
+    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
+    parser.add_argument('level', type=Path)
+    parser.add_argument('pages', type=Path, nargs='+')
+    args = parser.parse_args()
+    sizes = [page_size(p.read_bytes()) for p in args.pages]
+    width, height = max(w for w, _ in sizes), max(h for _, h in sizes)
+    args.level.write_bytes(attach(args.level.read_bytes(), width, height))
+    print(f'room page {width}x{height} -> {args.level}')
diff --git a/wfsource/source/asset/assets.cc b/wfsource/source/asset/assets.cc
index 73015b072..5827aafa6 100755
--- a/wfsource/source/asset/assets.cc
+++ b/wfsource/source/asset/assets.cc
@@ -31,5 +31,5 @@
 //=============================================================================
 
-AssetManager::AssetManager( size_t cbPermMemory, size_t cbRoomMemory, int numActiveRoomSlots, VideoMemory& videoMemory, _DiskFile& diskFile, Memory& memory, AssetCallback& callback ) :
+AssetManager::AssetManager( size_t cbPermMemory, size_t cbRoomMemory, int numActiveRoomSlots, int roomPageWidth, int roomPageHeight, VideoMemory& videoMemory, _DiskFile& diskFile, Memory& memory, AssetCallback& callback ) :
     _videoMemory(videoMemory),
    _diskFile(diskFile),
@@ -54,4 +54,6 @@ AssetManager::AssetManager( size_t cbPermMemory, size_t cbRoomMemory, int numAct
 	_assetStringMapEntries = 0;
 
+	// The level's room texture slots, before its first frame; freed in ~AssetManager.
+	_videoMemory.AllocateRoomSlots(_numActiveRoomSlots, roomPageWidth, roomPageHeight);
 }
 
@@ -66,4 +68,5 @@ AssetManager::~AssetManager()
 			MEMORY_DELETE(_memory,_assets[index],AssetSlot);
 	}
+	_videoMemory.FreeLevelSlots();		// level shutdown: the only place texture slots go
 	// _levelTOC._toc (HAL) and _assetMemory (HAL) are both members of this
 	// class; LIFO requires the most-recent first. _levelTOC._toc is loaded
diff --git a/wfsource/source/asset/assets.hp b/wfsource/source/asset/assets.hp
index 1bdb34473..a2fff9906 100644
--- a/wfsource/source/asset/assets.hp
+++ b/wfsource/source/asset/assets.hp
@@ -77,5 +77,5 @@ class AssetManager
 {
 public:
-	AssetManager( size_t cbPermMemory, size_t cbRoomMemory, int numActiveRoomSlots, VideoMemory& videoMemory, _DiskFile& diskFile, Memory& memory, AssetCallback& callback);
+	AssetManager( size_t cbPermMemory, size_t cbRoomMemory, int numActiveRoomSlots, int roomPageWidth, int roomPageHeight, VideoMemory& videoMemory, _DiskFile& diskFile, Memory& memory, AssetCallback& callback);
 	~AssetManager();
 
diff --git a/wfsource/source/asset/assslot.cc b/wfsource/source/asset/assslot.cc
index 33dd1e4d9..d7cf8b752 100644
--- a/wfsource/source/asset/assslot.cc
+++ b/wfsource/source/asset/assslot.cc
@@ -29,4 +29,5 @@
 #include <iff/iffread.hp>
 #include <gfx/texture.hp>
+#include <gfx/tga.hp>
 
 //=============================================================================
@@ -34,4 +35,5 @@
 AssetSlot::AssetSlot(int slotIndex, int roomIndex, binistream& roomStream, int maxAsset, void* memory, int memorySize, VideoMemory& videoMemory) :
 	_slotIndex(slotIndex),
+	_texturePixelMap(NULL),
 	_assetsMemory(memory, memorySize MEMORY_NAMED( COMMA "Assets Memory " ) ),
     _videoMemory(videoMemory)
@@ -87,5 +89,18 @@ AssetSlot::AssetSlot(int slotIndex, int roomIndex, binistream& roomStream, int m
 				case 0xFFF:			// texture tga is always at index 0xfff
 				{
-					LoadTexture(chunkIter,_videoMemory.GetSlotTexturePixelMap(slotIndex));
+					// The page's own size picks its slot: the perm slot is created at
+					// it, and a room's empty page means the cook put the room's
+					// textures in the perm page, so the room samples the perm slot.
+					const int size = chunkIter.BytesLeft();
+					const char* tga = chunkIter.GetMemoryPtr(size);
+					TGA_Header header;
+					memcpy(&header, tga, sizeof(header));
+					binistream textureStream((void*)tga, size);
+					if(slotIndex == VideoMemory::PERMANENT_SLOT)
+						LoadTexture(textureStream, *(_texturePixelMap = &_videoMemory.AllocatePermSlot(header.Width, header.Height)));
+					else if(header.Width == 0 || header.Height == 0)
+						_texturePixelMap = &_videoMemory.GetSlotTexturePixelMap(VideoMemory::PERMANENT_SLOT);
+					else
+						LoadTexture(textureStream, *(_texturePixelMap = &_videoMemory.GetSlotTexturePixelMap(slotIndex)));
 					break;
 				}
@@ -113,5 +128,7 @@ AssetSlot::AssetSlot(int slotIndex, int roomIndex, binistream& roomStream, int m
 	DBSTREAM1( casset << *_assetMap << std::endl; )
 
-   PixelMap& pm = _videoMemory.GetSlotTexturePixelMap(_slotIndex);
+   if(!_texturePixelMap)	// a room with no texture page asset samples its own slot, as before
+      _texturePixelMap = &_videoMemory.GetSlotTexturePixelMap(_slotIndex);
+   PixelMap& pm = *_texturePixelMap;
 
 // room ruv is always at index 4095
diff --git a/wfsource/source/asset/assslot.hp b/wfsource/source/asset/assslot.hp
index 3c435c410..d95c4df28 100644
--- a/wfsource/source/asset/assslot.hp
+++ b/wfsource/source/asset/assslot.hp
@@ -92,4 +92,5 @@ private:
 
 	int			 _slotIndex;				    // slot index
+	PixelMap*    _texturePixelMap;			// its slot's, or the perm slot's when its room was cooked into perm
 	RMUV         _rmuv;					// stored seperately since it needs to get constructed
 	CCYC         _ccyc;
diff --git a/wfsource/source/asset/assslot.hpi b/wfsource/source/asset/assslot.hpi
index b888400dd..133deb629 100644
--- a/wfsource/source/asset/assslot.hpi
+++ b/wfsource/source/asset/assslot.hpi
@@ -216,5 +216,5 @@ inline const PixelMap&
 AssetSlot::GetTexturePixelMap() const
 {
-    return _videoMemory.GetSlotTexturePixelMap(_slotIndex);
+    return *_texturePixelMap;
 }
 
diff --git a/wfsource/source/game/level.cc b/wfsource/source/game/level.cc
index 8e8a12880..e3f57a98f 100755
--- a/wfsource/source/game/level.cc
+++ b/wfsource/source/game/level.cc
@@ -662,4 +662,12 @@ Level::Level
 	if (numActiveRoomSlots < 1)                  numActiveRoomSlots = 1;
 	if (numActiveRoomSlots > MAX_ACTIVE_ROOMS)   numActiveRoomSlots = MAX_ACTIVE_ROOMS;
+	// The largest room page, beside SLOT: the cook appends 'VRPG' width height to
+	// RAM. 0x0 = the rooms are cooked into the perm page. Absent (older levels) =
+	// the --vram-slot size.
+	int roomPageWidth = VideoMemory::VRAMTransientWidth, roomPageHeight = VideoMemory::VRAMTransientHeight;
+	for (unsigned off = 44; off + 12 <= ramSize + 8 && off + 12 <= 2048; off += 4) {
+		uint32 field[3]; std::memcpy(field, memoryConfigurationBytes + off, 12);
+		if (field[0] == IFFTAG('V','R','P','G')) { roomPageWidth = int(field[1]); roomPageHeight = int(field[2]); break; }
+	}
 
 //	_memory = new (HALLmalloc) DMalloc(HALLmalloc,340000,MEMORY_NAMED("Level DMalloc"));
@@ -745,5 +753,5 @@ Level::Level
    assert(ValidPtr(_assetCallbackRoom));
 
-	_theAssetManager = new (HALLmalloc) AssetManager( plmc->cbPerm, plmc->cbRoom, numActiveRoomSlots, videoMemory, *_levelFile, *_memory, *_assetCallbackRoom );
+	_theAssetManager = new (HALLmalloc) AssetManager( plmc->cbPerm, plmc->cbRoom, numActiveRoomSlots, roomPageWidth, roomPageHeight, videoMemory, *_levelFile, *_memory, *_assetCallbackRoom );
 	ValidatePtr(_theAssetManager);
 	LoadLevelData( );
diff --git a/wfsource/source/gfx/pixelmap.cc b/wfsource/source/gfx/pixelmap.cc
index 2fa42370b..16a98e681 100755
--- a/wfsource/source/gfx/pixelmap.cc
+++ b/wfsource/source/gfx/pixelmap.cc
@@ -29,4 +29,5 @@
 #include <gfx/pixelmap.hp>
 #include <gfx/renderer.hp>
+#include <hal/hal.h>		// FatalError
 #include <cstring>
 #include <cstddef>
@@ -267,26 +268,34 @@ PixelMap::Load(const void* memory, int xOffset, int yOffset, int xSize, int ySiz
 
     if(_flags == MEMORY_VIDEO)
+        Upload();
+}
+
+//==============================================================================
+
+void
+PixelMap::Upload()
+{
+    // D4/O3: the upload, the internal format and the sampler policy live behind
+    // the RendererBackend seam. A slot's texture is created once, when
+    // VideoMemory makes the slot at level load; a later Load (a room change)
+    // re-uploads into it, so play never creates a texture. A context loss
+    // (generation changed) or no texture yet means create.
+    assert(_flags == MEMORY_VIDEO && !_parent);
+    RendererBackend& backend = RendererBackendGet();
+    if (_textureHandle && _textureGeneration == backend.TextureGeneration())
     {
-        // D4/O3: the upload, the internal format and the sampler policy all
-        // moved behind the RendererBackend seam. This used to be ~40 lines of
-        // glBindTexture / glTexParameteri / glTexImage2D inline here, which is
-        // why a pixel container had a GFX_ZBUFFER #ifdef in it and why macOS
-        // uploaded into the no-op GL stubs.
-        //
-        // Recreate rather than re-upload: Load() can be called repeatedly, the
-        // size can change with it, and CreateTexture needs the pixels anyway.
-        // DestroyTexture(NULL) is a no-op, so the first call is fine.
-        RendererBackend& backend = RendererBackendGet();
-        DestroyLiveTexture();
+        if (!backend.UpdateTextureRGBA8(_textureHandle, _ySize, 0, 0, _xSize, _ySize, _pixelBuffer))
+            FatalError("PixelMap::Upload: re-upload into the slot's texture failed\n");
+        return;
+    }
+    DestroyLiveTexture();
 #ifdef WF_LIFETIME_DIAGNOSTICS
-        wflifetime::Scope textureOwner(_lifetimeOwner);
+    wflifetime::Scope textureOwner(_lifetimeOwner);
 #endif
-        _textureHandle = backend.CreateTexture(_xSize, _ySize, PixelMapTextureFormat(), pPB);
-        _textureGeneration = backend.TextureGeneration();
-        // NULL is tolerated, not asserted: a backend with no GPU (the headless
-        // stub) legitimately returns it, and the draw path already handles an
-        // absent texture.
-    }
-
+    _textureHandle = backend.CreateTexture(_xSize, _ySize, PixelMapTextureFormat(), _pixelBuffer);
+    _textureGeneration = backend.TextureGeneration();
+    // NULL is tolerated, not asserted: a backend with no GPU (the headless
+    // stub) legitimately returns it, and the draw path already handles an
+    // absent texture.
 }
 
diff --git a/wfsource/source/gfx/pixelmap.hp b/wfsource/source/gfx/pixelmap.hp
index acc8d4c9e..003320890 100755
--- a/wfsource/source/gfx/pixelmap.hp
+++ b/wfsource/source/gfx/pixelmap.hp
@@ -58,4 +58,7 @@ public:
 	void Load(const void* memory, int xSize, int ySize);		
 	void Load(const void* memory, int xOffset, int yOffset, int xSize, int ySize);		
+	// Create the GPU texture from the CPU buffer, or re-upload into the live one
+	// (a VideoMemory slot keeps its texture for the whole level).
+	void Upload();
 	// Update RGBA8 pixels in-place. The GPU texture handle remains stable
 	// (until a context loss, when the texture is re-created from the buffer).
diff --git a/wfsource/source/gfx/vmem.cc b/wfsource/source/gfx/vmem.cc
index 30ef8800d..cabb8b83b 100644
--- a/wfsource/source/gfx/vmem.cc
+++ b/wfsource/source/gfx/vmem.cc
@@ -36,9 +36,10 @@
 int VideoMemory::VRAMPaletteWidth    = 256;
 int VideoMemory::VRAMPaletteHeight   = 8;
-int VideoMemory::VRAMPermanentWidth  = 256;
-int VideoMemory::VRAMPermanentHeight = 256;
+int VideoMemory::VRAMPermanentWidth  = 2048;	// a limit: the perm slot takes its page's size
+int VideoMemory::VRAMPermanentHeight = 2048;
 int VideoMemory::VRAMTransientWidth  = 256;
 int VideoMemory::VRAMTransientHeight = 256;
 #endif
+int VideoMemory::MaxTextureSize = 0;
 
 //=============================================================================
@@ -52,4 +53,12 @@ VideoMemory::VideoMemory(Display& display)
 	}
 	AllocateTextureSlots(display);
+#if !defined(WF_TARGET_IOS) && !defined(WF_TARGET_MACOS)
+	// The device's page-edge limit, checked when a level's slots are created.
+	GLint maxTexture = 0, maxRenderbuffer = 0;
+	glGetIntegerv(GL_MAX_TEXTURE_SIZE, &maxTexture);
+	glGetIntegerv(GL_MAX_RENDERBUFFER_SIZE, &maxRenderbuffer);
+	MaxTextureSize = maxTexture;
+	std::printf("VideoMemory: GL_MAX_TEXTURE_SIZE %d GL_MAX_RENDERBUFFER_SIZE %d\n", int(maxTexture), int(maxRenderbuffer));
+#endif
 	Validate();
 }
@@ -60,13 +69,62 @@ VideoMemory::~VideoMemory()
 {
 	Validate();
+	FreeLevelSlots();
 	for(int index=MAX_TRANSIENT_SLOTS-1;index >= 0;--index)
-	{
-		MEMORY_DELETE(HALLmalloc,_textures[index],PixelMap);
 		MEMORY_DELETE(HALLmalloc,_palettes[index],PixelMap);
-	}
-	MEMORY_DELETE(HALLmalloc,_textures[PERMANENT_SLOT],PixelMap);
 	MEMORY_DELETE(HALLmalloc,_palettes[PERMANENT_SLOT],PixelMap);
 }
 
+
+static PixelMap*
+LevelSlot(const char* page, int width, int height, int limitWidth, int limitHeight)
+{
+	const int deviceLimit = VideoMemory::MaxTextureSize;
+	if(width > limitWidth || height > limitHeight || (deviceLimit && (width > deviceLimit || height > deviceLimit)))
+	{
+		char error[256];
+		snprintf(error, sizeof(error), "VideoMemory: the level's %s page is %dx%d, over its %dx%d limit "
+			"(--vram-%s-width/height) or GL_MAX_TEXTURE_SIZE %d\n", page, width, height,
+			limitWidth, limitHeight, page[0] == 'p' ? "perm" : "slot", deviceLimit);
+		FatalError(error);
+	}
+	// Heap, not HALLmalloc: the slot outlives the LIFO allocations made while
+	// the level loads. Its texture is created now, never during play.
+	PixelMap* slot = new PixelMap(PixelMap::MEMORY_VIDEO, width > 0 ? width : 1, height > 0 ? height : 1);
+	slot->Upload();
+	return slot;
+}
+
+
+void
+VideoMemory::AllocateRoomSlots(int count, int width, int height)
+{
+	assert(count >= 0 && count <= MAX_TRANSIENT_SLOTS);
+	for(int index=0;index < count && width > 0 && height > 0;++index)
+	{
+		assert(_textures[index] == NULL);
+		_textures[index] = LevelSlot("room", width, height, VRAMTransientWidth, VRAMTransientHeight);
+	}
+}
+
+
+PixelMap&
+VideoMemory::AllocatePermSlot(int width, int height)
+{
+	assert(_textures[PERMANENT_SLOT] == NULL);
+	_textures[PERMANENT_SLOT] = LevelSlot("perm", width, height, VRAMPermanentWidth, VRAMPermanentHeight);
+	return *_textures[PERMANENT_SLOT];
+}
+
+
+void
+VideoMemory::FreeLevelSlots()
+{
+	for(int index=0;index < MAX_SLOTS;++index)
+	{
+		delete _textures[index];
+		_textures[index] = NULL;
+	}
+}
+
 //=============================================================================
 
@@ -115,6 +173,6 @@ VideoMemory::ClearSlot(int slotIndex) const		// set slot back to background colo
 	assert(slotIndex >= 0);
 	assert(slotIndex < MAX_SLOTS);
-	assert(ValidPtr(_textures[slotIndex]));
-	_textures[slotIndex]->Clear(slotColors[slotIndex]);
+	if(_textures[slotIndex])	// texture slots exist only while a level is loaded
+		_textures[slotIndex]->Clear(slotColors[slotIndex]);
 	AssertMsg(ValidPtr(_palettes[slotIndex]),"slotIndex = " << slotIndex);
 	_palettes[slotIndex]->Clear(slotColors[slotIndex]);
@@ -137,15 +195,5 @@ VideoMemory::AllocateTextureSlots(Display& display)
 	 );
 	assert( ValidPtr( _palettes[PERMANENT_SLOT] ) );
-
-	// allocate the permanent texture slot
-	_textures[PERMANENT_SLOT] = AllocateTextureSlot
-	(
-		display,
-		VRAMPermanentBaseX,
-		VRAMPermanentBaseY,
-		VRAMPermanentWidth,
-		VRAMPermanentHeight
-	 );
-	assert( ValidPtr( _textures[PERMANENT_SLOT] ) );
+	// The texture slots are the level's (AllocateRoomSlots, AllocatePermSlot).
 
 	// Legacy VIDEO_MEMORY_IN_ONE_PIXELMAP packs all slots into one VRAM rect, so
@@ -158,5 +206,5 @@ VideoMemory::AllocateTextureSlots(Display& display)
 #endif
 
-	// allocate the transient texture slots
+	// allocate the transient palette slots
 	for( int transientIndex = 0; transientIndex < MAX_TRANSIENT_SLOTS; ++transientIndex)
 	{
@@ -174,18 +222,4 @@ VideoMemory::AllocateTextureSlots(Display& display)
 		 );
 		assert( ValidPtr( _palettes[transientIndex] ) );
-
-		_textures[transientIndex] = AllocateTextureSlot
-		(
-		    display,
-#if defined(VIDEO_MEMORY_IN_ONE_PIXELMAP)
-			uint16( VRAMTransientBaseX + ( (int16)transientIndex * VRAMTransientWidth ) ),
-			VRAMTransientBaseY,
-#else
-            0,0,
-#endif
-			VRAMTransientWidth,
-			VRAMTransientHeight
-		 );
-		assert( ValidPtr( _textures[transientIndex] ) );
 	}
 
diff --git a/wfsource/source/gfx/vmem.hp b/wfsource/source/gfx/vmem.hp
index 72567636f..752bb3c02 100755
--- a/wfsource/source/gfx/vmem.hp
+++ b/wfsource/source/gfx/vmem.hp
@@ -30,4 +30,5 @@
 #include <pigsys/pigsys.hp>
 #include <gfx/pixelmap.hp>
+#include <hal/hal.h>		// FatalError
 
 //=============================================================================
@@ -57,4 +58,14 @@ public:
 	PixelMap& GetSlotPalettePixelMap(int slot);
 
+	// Texture slots live for one level: created at level load at the level's page
+	// sizes (the room slots before its first frame), freed at level shutdown, so a
+	// room change only uploads into an existing texture. A 0x0 room page means the
+	// level's rooms are cooked into the perm page: no room slot is created.
+	// See docs/plans/2026-12-04-single-room-levels-use-perm-vram.md.
+	void AllocateRoomSlots(int count, int width, int height);
+	PixelMap& AllocatePermSlot(int width, int height);
+	void FreeLevelSlots();
+	static int MaxTextureSize;	// GL_MAX_TEXTURE_SIZE, read at start-up; 0 = unknown
+
 #if defined(DESIGNER_CHEATS)
 	void ClearSlot(int slot) const;		// set slot back to background color, for debugging
@@ -95,5 +106,7 @@ public:
 	//
 	// Public so main.cc's CLI parser can write them before VideoMemory is
-	// constructed.
+	// constructed. They are upper limits: slots take the level's page sizes
+	// (the transient size is also the room slot size of a level that declares
+	// none).
 	static int VRAMPaletteWidth;     // default 256
 	static int VRAMPaletteHeight;    // default 8
diff --git a/wfsource/source/gfx/vmem.hpi b/wfsource/source/gfx/vmem.hpi
index 885cf9474..3fc6f760b 100755
--- a/wfsource/source/gfx/vmem.hpi
+++ b/wfsource/source/gfx/vmem.hpi
@@ -53,5 +53,6 @@ VideoMemory::GetSlotTexturePixelMap(int slot)
 	assert(slot >= 0);
 	assert(slot < MAX_SLOTS);
-	AssertMsg(ValidPtr(_textures[slot]),"slot = " << slot);
+	if(!_textures[slot])	// e.g. a room page in a level that declared none ('VRPG' 0x0)
+		FatalError("VideoMemory: no texture slot for this page; rebuild the level\n");
 	_textures[slot]->Validate();
 	return *_textures[slot];
diff --git a/wftools/textile-rs/src/bitmap.rs b/wftools/textile-rs/src/bitmap.rs
index f016d2ce6..468fbc6aa 100644
--- a/wftools/textile-rs/src/bitmap.rs
+++ b/wftools/textile-rs/src/bitmap.rs
@@ -501,6 +501,8 @@ impl Bitmap {
                     "<p>TEXTILE error: couldn't fit {} &quot;{}&quot; in room &quot;{}&quot;</p>\n",
                     tex_type, bm.name, room_name);
-                eprintln!("TEXTILE error: couldn't fit {} \"{}\" in room \"{}\"",
-                    tex_type, bm.name, room_name);
+                if !cfg.quiet_fit {
+                    eprintln!("TEXTILE error: couldn't fit {} \"{}\" in room \"{}\"",
+                        tex_type, bm.name, room_name);
+                }
                 *global_error = true;
                 false
diff --git a/wftools/textile-rs/src/config.rs b/wftools/textile-rs/src/config.rs
index 5a069e685..1a148515a 100644
--- a/wftools/textile-rs/src/config.rs
+++ b/wftools/textile-rs/src/config.rs
@@ -23,4 +23,5 @@ impl TargetSystem {
 }
 
+#[derive(Clone)]
 pub struct Config {
     pub x_align:              i32,
@@ -57,4 +58,6 @@ pub struct Config {
     pub force_translucent:    bool,
     pub flip_y_out:           bool,
+    pub quiet_fit:            bool,    // trial packing: no "couldn't fit" messages
+    pub keep_room_page:       bool,    // a one-room level keeps its room page (no perm routing)
 }
 
@@ -95,4 +98,6 @@ impl Default for Config {
             force_translucent:    false,
             flip_y_out:           false,
+            quiet_fit:            false,
+            keep_room_page:       false,
         }
     }
diff --git a/wftools/textile-rs/src/main.rs b/wftools/textile-rs/src/main.rs
index 37fad46d2..76f9f985e 100644
--- a/wftools/textile-rs/src/main.rs
+++ b/wftools/textile-rs/src/main.rs
@@ -21,5 +21,5 @@ use config::{Config, TargetSystem};
 use bitmap::br_colour_rgb_555;
 use profile::{get_int, get_string};
-use texture::process_room;
+use texture::{fits, process_objects, process_room, room_objects};
 
 const VERSION: &str = "1.0.0-rs";
@@ -57,4 +57,5 @@ fn usage() -> ! {
     eprintln!("  -translucent         Force all textures translucent");
     eprintln!("  -sourcecontrol       Verify input files are in source control");
+    eprintln!("  -keeproompage        A one-room level keeps its room page (default: perm page)");
     eprintln!("  -debug               Debug output");
     process::exit(-1);
@@ -104,4 +105,6 @@ fn main() {
         } else if arg == "-sourcecontrol" {
             cfg.source_control = true;
+        } else if arg == "-keeproompage" {
+            cfg.keep_room_page = true;
         } else if arg == "-aligntosizemultiple" {
             cfg.align_to_size_multiple = true;
@@ -231,11 +234,41 @@ fn main() {
     let mut global_error = false;
 
-    for room in 0..n_rooms {
-        let room_name = format!("Room{}", room);
-        process_room(&room_name, cfg.x_page, cfg.y_page, &cfg, &mut log, &mut global_error);
+    if n_rooms == 1 && !cfg.keep_room_page {
+        // One room is always resident with the perm page and nothing streams, so its
+        // textures join the perm page. Room0 keeps an empty (0x0) page, which makes the
+        // engine sample the perm slot for it and create no room slot, and a copy of
+        // the perm .ruv/.cyc for its lookups. The page doubles from -permpage*
+        // (width first) up to 2048x2048 until everything fits.
+        let mut objects = room_objects("Room0", &cfg);
+        objects.extend(room_objects("Perm", &cfg));
+        let (mut w, mut h) = (cfg.perm_x_page, cfg.perm_y_page);
+        while !fits(&objects, w, h, &cfg) && (w < 2048 || h < 2048) {
+            if w <= h && w < 2048 { w *= 2 } else { h *= 2 }
+        }
+        process_objects("Room0", &[], cfg.x_page, cfg.y_page, &cfg, &mut log, &mut global_error);
+        process_objects("Perm", &objects, w, h, &cfg, &mut log, &mut global_error);
+        // An empty atlas still crops to one alignment cell, so mark Room0's page empty explicitly: 0x0.
+        let mut empty = [0u8; 18];
+        empty[2] = 2;   // uncompressed true-colour
+        empty[16] = 16; // bits per pixel
+        if let Err(e) = std::fs::write(format!("{}/Room0.tga", cfg.out_dir), empty) {
+            eprintln!("textile: writing an empty Room0.tga: {}", e);
+            global_error = true;
+        }
+        for ext in ["ruv", "cyc"] {
+            let (from, to) = (format!("{}/Perm.{}", cfg.out_dir, ext), format!("{}/Room0.{}", cfg.out_dir, ext));
+            if let Err(e) = std::fs::copy(&from, &to) {
+                eprintln!("textile: copying {} to {}: {}", from, to, e);
+                global_error = true;
+            }
+        }
+    } else {
+        for room in 0..n_rooms {
+            let room_name = format!("Room{}", room);
+            process_room(&room_name, cfg.x_page, cfg.y_page, &cfg, &mut log, &mut global_error);
+        }
+        process_room("Perm", cfg.perm_x_page, cfg.perm_y_page, &cfg, &mut log, &mut global_error);
     }
 
-    process_room("Perm", cfg.perm_x_page, cfg.perm_y_page, &cfg, &mut log, &mut global_error);
-
     // ── Close HTML log ───────────────────────────────────────────────────────
     write_html_footer(&mut log);
diff --git a/wftools/textile-rs/src/texture.rs b/wftools/textile-rs/src/texture.rs
index dbe85f42e..d27ece261 100644
--- a/wftools/textile-rs/src/texture.rs
+++ b/wftools/textile-rs/src/texture.rs
@@ -382,4 +382,28 @@ pub fn write_texture_log(textures: &[Bitmap], log: &mut dyn Write) {
 /// Process one room: load textures, pack them, write output files.
 /// Returns true if any error occurred.
+/// The room's comma-separated object list from the INI.
+pub fn room_objects(room_name: &str, cfg: &Config) -> Vec<String> {
+    profile::get_string("Rooms", room_name, "", &cfg.ini_file)
+        .split(',')
+        .map(|s| s.trim().to_string())
+        .filter(|s| !s.is_empty())
+        .collect()
+}
+
+/// Whether the objects' textures pack into an x_page × y_page page (no output, no log).
+pub fn fits(object_names: &[String], x_page: i32, y_page: i32, cfg: &Config) -> bool {
+    let trial = Config { quiet_fit: true, ..cfg.clone() };
+    let (mut names, mut dirs, mut error) = (Vec::new(), Vec::new(), false);
+    lookup_textures(object_names, &mut names, &mut dirs, &trial, &mut std::io::sink());
+    let mut textures = load_textures("trial", &names, &dirs, x_page, y_page, &trial, &mut error);
+    let ar = AllocationRestrictions {
+        width: x_page / trial.x_align * (16 / 4), height: y_page / trial.y_align,
+        x_align: trial.x_align, y_align: trial.y_align,
+        align_to_size_multiple: trial.align_to_size_multiple, k: 16 / 4,
+    };
+    texture_fit_all(&mut textures, x_page, y_page, &ar, "trial", &trial, &mut std::io::sink(), &mut error);
+    !error
+}
+
 pub fn process_room(
     room_name: &str,
@@ -390,13 +414,17 @@ pub fn process_room(
     global_error: &mut bool,
 ) {
-    let tga_file = format!("{}.tga", room_name);
+    process_objects(room_name, &room_objects(room_name, cfg), x_page, y_page, cfg, log, global_error);
+}
 
-    // Read comma-separated object list from INI
-    let objects_str = profile::get_string("Rooms", room_name, "", &cfg.ini_file);
-    let object_names: Vec<String> = objects_str
-        .split(',')
-        .map(|s| s.trim().to_string())
-        .filter(|s| !s.is_empty())
-        .collect();
+pub fn process_objects(
+    room_name: &str,
+    object_names: &[String],
+    x_page: i32,
+    y_page: i32,
+    cfg: &Config,
+    log: &mut dyn Write,
+    global_error: &mut bool,
+) {
+    let tga_file = format!("{}.tga", room_name);
 
     let _ = write!(log,
@@ -411,5 +439,5 @@ pub fn process_room(
     let mut texture_dirs:  Vec<String> = Vec::new();
 
-    lookup_textures(&object_names, &mut texture_names, &mut texture_dirs, cfg, log);
+    lookup_textures(object_names, &mut texture_names, &mut texture_dirs, cfg, log);
 
     let _ = writeln!(log, "]</p>");
diff --git a/wftools/wf_blender/build_level_binary.sh b/wftools/wf_blender/build_level_binary.sh
index 5abcfd298..4912c6280 100755
--- a/wftools/wf_blender/build_level_binary.sh
+++ b/wftools/wf_blender/build_level_binary.sh
@@ -102,4 +102,5 @@ PAGEY=256
 PERMPAGEX=256
 PERMPAGEY=256
+KEEPROOMPAGE=0   # 1: a one-room level keeps its room page instead of joining the perm page
 if [[ -f "$LEVEL_DIR/textile.flags" ]]; then
   # shellcheck disable=SC1091
@@ -115,4 +116,5 @@ TEXTILE_OUT_DIR="${WF_TEXTILE_OUT_DIR:-.}"
   -alignx=w -aligny=h \
   -flipyout -powerof2size \
+  $([[ "$KEEPROOMPAGE" == 1 ]] && echo -keeproompage) \
   >/dev/null 2>&1
 
@@ -139,4 +141,6 @@ if [[ -f "$STANDALONE_TXT" ]]; then
   echo "[5/5] iffcomp-rs  $STANDALONE_TXT  →  ../$LEVEL-standalone.iff"
   "$IFFCOMP" -binary -o="$OUT_DIR/$LEVEL-standalone.iff" "$STANDALONE_TXT" >/dev/null
+  # The largest room page beside SLOT, so the engine creates the room slots at level load.
+  python3 "$REPO/scripts/attach_room_page_size.py" "$OUT_DIR/$LEVEL-standalone.iff" "$TEXTILE_OUT_DIR"/Room*.tga
   SIZE_S=$(stat -c %s "$OUT_DIR/$LEVEL-standalone.iff")
   echo "✓ built $OUT_DIR/$LEVEL-standalone.iff ($SIZE_S bytes)"
```

**Tests run** (containers; engine is the Debug + ASan dev build): `level_texture_slots_test` 13/13 PASS (on the old code its "five room changes create none" case fails); `texture_atlas_address_test` PASS (80 cases); `debug_listener_smb_transitions.py --laps 1` PASS (4 continuous transitions in one engine process); lava lamp (old cook) PASS and logs `GL_MAX_TEXTURE_SIZE 16384`; textile-rs `cargo test` 2 passed; `test_attach_room_page_size.py` 4 passed. Gompa recooked in a scratch copy: `Perm.tga` 2048 × 768, `Room0.tga` 0 × 0; against the legacy cook only the moving yaks, snow and fps digits differ. A Release build is not built or tested. **Device measurements: none yet** (phase 4).

**Residual risks.** `UpdateTextureRGBA8` returns false on any pending GL error and that is now a FatalError, so a stray unrelated GL error during a room change on Mali would end the level; confirm on cast1. The `CreateTexture` side effect that enables depth and blend no longer runs on room changes. Page-sized non-power-of-two textures are untested on devices. `VRPG` reaches only levels built through `build_level_binary.sh` with a standalone wrapper.

## Files

- `wfsource/source/gfx/vmem.{hp,cc}`, `pixelmap.cc`, `material.cc`, `texture.cc`, `wfsource/source/asset/assslot.cc`: the engine.
- `wftools/textile-rs/src/main.rs` and `config.rs`: the cook.
- `android/screensaver/src/clocks/assets/wf_args.txt` and `wflevels/aquarium-wf_args.txt`: no longer sizes forced on every level, but **per-device upper limits**, set from the measured maximums ([Maximum VRAM per device](#maximum-vram-we-can-request-per-device)).
- `docs/howto/combine-levels-chooser-and-screensaver-launch.md`, `docs/howto/cuckoo-clock-village.md`, `docs/level-building.md`: the HOWTO updates listed under [HOWTO updates](#howto-updates).
- The engine's tests, `tests/test_dream_host_vram.py`, and a new one-room cook test.

## Review correction: permanent-page ceiling (2026-12-05)

Will approved an 8192 × 8192 permanent-page default limit, matching the general
page ceiling. Engine and Dream host now use that limit. Allocation still uses
the actual cooked page dimensions and checks the device limit. The earlier
2048 × 2048 value mixed Gompa's art memory budget with the engine's permitted
page dimensions. This correction does not resize or recook Gompa's textures.
