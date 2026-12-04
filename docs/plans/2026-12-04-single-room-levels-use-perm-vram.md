# Engine: a level with one room keeps its textures in the permanent page

**Status: phases 2–3 built and tested on branch `perm-vram` (not pushed), 2026‑12‑04; stopped at the size check.** The core engine + cook diff is about 275 changed code lines (engine +103/−40, textile-rs +74/−15, the `VRPG` writer +43), over the ~150 this plan set as the sign of drift, so it waits for review before anything is pushed (see [Size check](#size-check-2026-12-04)). Phase 6 is partly done on the same branch (default On, holders and capabilities regenerated, HOWTOs, `--no-fps` removed pending Will's call); the per-level inventory is done (every level of both packs already carries the sheet; Minute Machine and Cuckoo Village gained capabilities files; see [Inventory](#inventory-2026-12-04)); phase 4 is not started. Will, on the preallocation design: "sounds perfect!"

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
| cast1, Chromecast HD (Google TV) | Mali‑G31, OpenGL ES 3.2 | 1.5 GB | to measure | to measure |
| Lenovo Tab P11 Pro (TB‑J706F) | Adreno (Snapdragon 730G) | 4–6 GB | to measure | to measure |
| Pixel 8 Pro | Mali‑G715 | 12 GB | to measure | to measure |

No numbers go in the table from memory. They are measured in phase 4:

- **Texture size.** The engine logs `GL_MAX_TEXTURE_SIZE` (and `GL_MAX_RENDERBUFFER_SIZE`) once at start-up, beside the `GL_RENDERER` line it already prints. A coordinator `check` job on each device reads the log.
- **Memory.** The Dream host logs Android's view of the app at start-up: `ActivityManager.getMemoryClass()`, `getLargeMemoryClass()`, `isLowRamDevice()`, and `MemTotal`/`MemAvailable` from `/proc/meminfo`.
- **A probe level.** A test-only level allocates and uploads 2048 × 2048 pages one at a time, logging PSS and `glGetError` after each. It stops at the first `GL_OUT_OF_MEMORY`, at a PSS ceiling of 60 % of the memory class, or at 16 pages. It runs once per device on the coordinator, under `record` so the logcat survives an app death. The last good count × 32 MiB (GPU + CPU) is that device's measured texture ceiling.

**The rule that comes out of it:**

- **Per-page cap.** The page edge a cook may produce is the smallest `GL_MAX_TEXTURE_SIZE` among the devices a pack targets. The Clocks pack targets cast1, the tablet and the Pixel.
- **Per-level budget.** A level's total texture memory (perm page plus any room pages, × 2 for the CPU copy) stays under **half** of the smallest measured ceiling, which leaves room for the rest of the app.
- **Checks.** textile-rs warns when a cook breaks either limit. A test fails when a level in a pack's roster does.
- **At run time.** The engine reads the device's own `GL_MAX_TEXTURE_SIZE` at start. A page larger than it is a `FatalError` that names the level, the page and the limit, never a silent downscale (house rule: fail loud).

**What is expected for Gompa:** one 2048 × 2048 perm page, 32 MiB with its CPU copy. If cast1's ceiling turns out lower than about 64 MiB, the texture plan's fallback applies: the textures go in at half size.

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

## Files

- `wfsource/source/gfx/vmem.{hp,cc}`, `pixelmap.cc`, `material.cc`, `texture.cc`, `wfsource/source/asset/assslot.cc`: the engine.
- `wftools/textile-rs/src/main.rs` and `config.rs`: the cook.
- `android/screensaver/src/clocks/assets/wf_args.txt` and `wflevels/aquarium-wf_args.txt`: no longer sizes forced on every level, but **per-device upper limits**, set from the measured maximums ([Maximum VRAM per device](#maximum-vram-we-can-request-per-device)).
- `docs/howto/combine-levels-chooser-and-screensaver-launch.md`, `docs/howto/cuckoo-clock-village.md`, `docs/level-building.md`: the HOWTO updates listed under [HOWTO updates](#howto-updates).
- The engine's tests, `tests/test_dream_host_vram.py`, and a new one-room cook test.
