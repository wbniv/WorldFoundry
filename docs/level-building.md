# WF Level Building & Engine Knowledge

This doc is organised level-designer-first: start here, set up tooling,
follow authoring conventions, wire the engine systems your level needs,
crib from a worked example, and (for engine maintainers only) read the
internals at the bottom. For per-symptom debugging recipes, see
[docs/level-design-troubleshooting.md](level-design-troubleshooting.md).

## Contents

1. [Start here — references for level designers](#start-here--references-for-level-designers)
2. [Tooling](#tooling)
   - [Blender MCP Connector](#blender-mcp-connector)
   - [Headless Blender export fallback](#headless-blender-export-fallback)
   - [Build & Run](#build--run)
   - [Load time on Android: bundle compression and level position](#load-time-on-android-bundle-compression-and-level-position)
3. [Authoring conventions](#authoring-conventions)
   - [Materials and Cast1 performance](#materials-and-cast1-performance)
   - [Keep every actor inside its room, even when hidden](#keep-every-actor-inside-its-room-even-when-hidden)
   - [Standard level settings](#standard-level-settings): what every level's settings form must offer
   - [Adding a settings object to a level](#adding-a-settings-object-to-a-level)
   - [Blender Viewport Display by Object Type](#blender-viewport-display-by-object-type)
4. [Engine systems you wire from a level](#engine-systems-you-wire-from-a-level)
   - [Backgrounds — the matte](#backgrounds--the-matte): background colour, sky domes drawn round the camera, how small a sky texture can be
   - [Composing actors — sensors + visuals](#composing-actors--sensors--visuals-reach-for-this-before-a-new-class) — prefer composition over new classes; `ActBox` trigger volumes; catalog of live primitives
   - [Scripting System](#scripting-system) — per-frame player script, camera-relative input (SW iso), Director / ActBoxOR pattern, level selection without scripts
   - [Camera System](#camera-system) — state machine, EMAILBOX_CAMSHOT bootstrap
5. [Worked example — Marble Madness arcade-ROM pipeline](#worked-example--marble-madness-arcade-rom-pipeline)
   - [Tools](#tools)
   - [Step 1 — Extract ROM data](#step-1--extract-rom-data)
   - [Step 2 — Build path mesh in Blender (via MCP)](#step-2--build-path-mesh-in-blender-via-mcp)
   - [Step 3 — Build pipeline (unchanged)](#step-3--build-pipeline-unchanged)
   - [ROM Segment Format](#rom-segment-format)
   - [Coordinate Mapping](#coordinate-mapping)
   - [Calibration Constants (`rom_to_blender.py`)](#calibration-constants-rom_to_blenderpy)
   - [Actor Spawn Placement](#actor-spawn-placement)
   - [Camera Setup for Marble Madness (SW Isometric)](#camera-setup-for-marble-madness-sw-isometric)
   - [Marble Physics: Friction and Deceleration](#marble-physics-friction-and-deceleration)
   - [Goal Platform: Back Wall](#goal-platform-back-wall)
   - [Marble Actor: Use `sphere.iff`, Not `player.iff`](#marble-actor-use-sphereiff-not-playeriff)
6. [Creating a new OAD (actor) class](#creating-a-new-oad-actor-class) — masters (`objects.mac` + `.oas`) vs generated files, the regen pipeline (partly un-revived), the `Gold` "terminate" pitfall
7. [Engine internals](#engine-internals)
   - [Level File Format](#level-file-format) — cd.iff TOC, DO_CD_IFF, level object count
   - [LP64 Port Issues](#lp64-port-issues)
   - [Level Constructor Ordering Bug (fixed)](#level-constructor-ordering-bug-fixed)

---

## Start here — references for level designers

For a new level, start with the [editable baseline](../wflevels/baseline/README.md):
open `wflevels/baseline/baseline.blend`, save a working copy, and run
`python3 wflevels/baseline/build.py --blend /path/to/your-copy.blend`.
`task baseline:build` builds the reviewed default; `task baseline:check` checks
native movement, collision, reset and camera switching. Use its
[scene contract](../wflevels/baseline/docs/scene-contract.md) and
[coordinate guide](../wflevels/baseline/docs/coordinates-and-scale.md) for
explicit actor settings. Desktop evidence is
[recorded here](diagnostics/baseline/default/README.md); Chromecast acceptance
and integration into the main CD remain pending.

For groups of plants, animals or scenery, see [area placement](howto/area-placement.md).
The Crabs example has an editable Blender layout, a scripted source and
three playback modes. The walkthrough follows an ActBox edit through
export and seeded runtime placement.

When starting a level, document its build dependency tree alongside the level:
identify authored assets, imported generator and shared modules, scripts,
schemas, tools and options; show the generated intermediates, level and bundle
that each produces. Use that map to wire the incremental build before adding
the level to an APK. Keep it current whenever a dependency or output changes.
Check that an unchanged build does no rebuilding, that changing an input
rebuilds its dependants, and that unrelated assets do not. Distinguish files a
generator writes and then reads from authored inputs. For the existing
screensaver graph and clock generated-asset declarations, see the
[build HOWTO](howto/rebuild-aquarium-and-clocks.md#incremental-builds).

For a multi-level screensaver pack, use the shared random rotation policy and
the pack's manifest as the roster. The shared Forth timer is active only when
the Dream host supplies a positive interval. Include the timer injection and
its generated outputs in the dependency tree, and test a complete shuffled
cycle plus one transition, including an interruption and resume. See the
[rotation plan](plans/2026-12-03-random-screensaver-rotation.md).


Three documents to keep open while building any level. They cover
"what actors are available," "what a finished port looks like," and
"how to verify behaviour at runtime without rebuilding."

- **[docs/2026-05-03-oas-actor-types.md](2026-05-03-oas-actor-types.md)** — Index of every shipped
  OAS actor type, its OAD fields, and what game patterns it enables.
  Read this *first* before planning any level — the engine's
  ecosystem is wider than the headline classes (`player`, `room`,
  `camera`, etc.) suggest. Notable types people miss on a first pass:
  - `Generator` + `Template` — spawn-by-mailbox primitive.
  - `Warp` / `Destroyer` — paired spawn/despawn for projectiles + pickups.
  - `Meter` — **not usable yet**: it has an `.oas` but is commented out of
    `objects.mac`, so there is no on-screen HUD gauge to place (see
    [Dead stubs](#composing-actors--sensors--visuals-reach-for-this-before-a-new-class)).
  - `Activation Box` / `Activation Box Object Reference` — collision
    triggers that write to mailboxes; the `Object Reference` variant
    is how the camera switches between `CamShot`s in `mm_practice`.
  - `Enemy` — generic NPC base with path-follow support.
- **Worked-example port plans** — read these to see how shipped
  primitives actually wire together end-to-end:
  - **[docs/plans/2026-05-03-qbert-mvp.md](qbert/plans/2026-05-03-qbert-mvp.md)** — content-only port (no
    engine changes): 28-cube pyramid + hop state machine + colour-flip
    win condition + fall-and-respawn, built entirely from shipped OAS
    types + Forth scripts in actor Script fields + mailboxes. The
    verification block in that doc shows the canonical bridge-dump
    format for proving a level's scripts behave as intended.
  - **`wflevels/mm_practice/`** — the original generic test level (a
    marble on a ramp); see `~/.claude/projects/-home-will-wf-games/memory/project_mm_practice_status.md`
    for status and gotchas.
  - **§5 of this doc** — Marble Madness arcade-ROM pipeline (full ROM
    → JSON → Blender mesh → WF level reproduction).
- **`~/.claude/projects/-home-will-wf-games/memory/reference_wf_debug_bridge.md`**
  — TCP/JSON debug bridge on port 7777. Watch any mailbox at runtime,
  pause / step the simulation, edit OAD properties live. Launch with
  `task run-debug -- wflevels/<level>.iff` (binds 127.0.0.1) or
  `task run-debug-remote ...` (binds 0.0.0.0). Mailbox write, input
  injection, shader swap and script reload are implemented
  (`set_mailbox`, `inject_input`, `set_shader`, `reload_script`); the
  plan they came from, including DAP breakpoints, is
  [docs/plans/2026-05-03-debug-bridge-gap-features.md](plans/2026-05-03-debug-bridge-gap-features.md).

For a **cuckoo clock village** or other clock-driven model (a troupe that parades on the interval), start with the [village HOWTO](howto/cuckoo-clock-village.md); its "Read these first" list says which of these documents to read before which step.

For gotchas hit during real level work — coordinate systems, BungeeCam
target placement, Mesh face-normal rules, `Mobility`+`MovementClass`
requirements, zForth bitwise-op pitfalls, the `Model Type=Box` random-
debug-cube behaviour, the wf_blender exporter's dual-`Mesh Name`
field, etc. — see [docs/level-design-troubleshooting.md](level-design-troubleshooting.md).

---

## Tooling

### Textured Blender assets: atlas and runtime checks

For textures painted in code, with open slots and gaps cut out of them, see [painted textures made in code](howto/painted-textures.md).

The [Cuckoo Village asset test](../wflevels/cuckoo_village_assets/README.md) is a
small worked example of image-textured, UV-mapped objects, a reusable house mesh,
and separately pivoted tower parts. It generates an editable Blender scene,
exports a level, cooks its texture page and captures the desktop engine. It is a
prototype, not a finished art-quality benchmark.

For generated atlases, check the coordinate convention at **both** ends. The
reef and village pipelines specify UV `v` from the atlas's top edge for World
Foundry. Blender's image preview uses the opposite vertical direction: the
village material applies a preview-only vertical flip to its image node while
leaving exported UVs in the engine convention. An image can look right in
Blender and use entirely different atlas rows in the engine if this is reversed.
Verify named test colors in an actual cooked engine capture before investing in
more texture work; see the [texture FAQ](level-design-troubleshooting.md#textured-asset-looks-correct-in-blender-but-colors-change-in-world-foundry).

#### Keeping the textures inside the `.blend`

Pack the textures (Blender: File → External Data → Pack Resources, or
`image.pack()` in a generator) and the level needs no loose texture files: the
exporter writes each packed picture its meshes use beside the meshes, where
textile looks for it, byte for byte as packed. A picture painted in Blender and
packed is written as `<image name>.png`. Loose files work as before.

- It never overwrites a file it did not write itself. If `grid.tga` beside the
  level differs from the packed copy, the export is refused: pack the file again
  to use it, or delete it to use the packed copy. `packed-textures.json` beside
  the meshes lists what the exporter wrote.
- It refuses pictures textile cannot read (only TGA, BMP and PNG), pictures
  painted on since they were packed, and two different ones with one file name.
- What stays outside the `.blend`: the object schemas (`.oad`, part of the tools)
  and the level's small text files, such as `textile.flags`.

The worked example is [Baseline](../wflevels/baseline/README.md), whose `.blend`
builds the same level, byte for byte, from a folder without its `.tga` files. The
rules are in [`packed_textures.py`](../wftools/wf_blender/packed_textures.py)
([plan](plans/2026-12-17-packed-textures-in-the-blend.md)).

Texture pages come from the cook, and the engine sizes its VRAM slots from them
([one-room levels use the perm page](plans/2026-12-04-single-room-levels-use-perm-vram.md)).
A level with one room has all its textures in `Perm.tga`: textile-rs starts at
`PERMPAGEX`×`PERMPAGEY` from `textile.flags` and doubles the page, width first,
up to 4096 × 4096 (textile-rs's own growth limit, `wftools/textile-rs/src/main.rs`; a level may request larger dimensions, subject to the device limit), until everything fits; `Room0.tga` is an empty 0×0 page
(`KEEPROOMPAGE=1` in `textile.flags` keeps the old room page). A multi-room level
keeps one page per room, and `build_level_binary.sh` writes the largest beside
`SLOT` in the RAM chunk (`'VRPG' w h`). At level load the engine creates the perm
slot at the perm page's size and the declared room slots at that size, frees them
at level shutdown, and uploads into the existing textures on a room change. The
`--vram-slot-*` and `--vram-perm-*` switches are upper limits (and the room slot
size of a level cooked before this, which has no `VRPG`); a page over a limit or
over the device's `GL_MAX_TEXTURE_SIZE` stops the engine with a FatalError naming
the page. The defaults are cast1's measured limits: pages up to 8192 and, since the
2026‑12‑05 correction, a perm page up to 8192 × 8192. 2048 × 2048 (16 MiB, now that a
page keeps no CPU copy) was the per-level art budget until 2026‑12‑12, a measured policy and not an engine
limit; a page above the budget needs its memory measured on the device. Measured on cast1
2026‑12‑12 ([largest perm page](plans/2026-12-12-cast1-largest-perm-page.md)): Cloudgate
Gompa held an 8192 × 8192 `GL_RGB5_A1` perm page (128 MiB, the engine's limit) for 600 s
at its usual 29 fps with no kill, `GL mtrack` 215 MB against 100 MB for its committed
4096 × 3584 page, but its load grew from 8.5 s to 23.5 s (12.1 s at 8192 × 4096, 64 MiB)
and the page is stored raw in the APK. The per-level art budget is now 64 MiB of perm page
(8192 × 4096 with `COMPACT_BINARY_ALPHA=1`, or 4096 × 4096 RGBA8), half that ceiling;
Will accepted it 2026‑12‑12 (it replaces the 2048 × 2048 budget). The room-slot default is not raised, so old cooks keep their size. Check
the limits in every target host: an Android Dream does not see a desktop launch
option.

### Blender MCP Connector

The official Blender MCP server (released 2026-04-28, Blender + Anthropic) lets Claude
directly manipulate a live Blender session — execute Python, introspect the scene, and
capture viewport screenshots — instead of round-tripping through `blender --background`
scripts.

#### One-time setup

**1. Install `uv` (once per machine)**

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

**2. Install the Blender addon (scripted, no GUI needed)**

```bash
bash wftools/wf_blender/install_blender_mcp.sh
```

This downloads the addon from [ahujasid/blender-mcp](https://github.com/ahujasid/blender-mcp)
(Blender 3.0+, works with 4.0.2), installs it headlessly, and verifies it's enabled.
The official Blender Lab addon requires Blender 5.1+ and isn't usable yet.

**3. Connect Blender each session**

Open Blender, press **N** in the 3D Viewport → **BlenderMCP** tab → **Connect to Claude**.  
Keep this panel open while working; the socket server runs only while connected.

**4. Project MCP config** (already committed at `.mcp.json` in repo root)

```json
{
  "mcpServers": {
    "blender": {
      "command": "uvx",
      "args": ["blender-mcp"]
    }
  }
}
```

Claude Code picks this up automatically on session start. Restart the session after
the first-time setup.

#### What this replaces

| Before | After |
|--------|-------|
| Edit `blender_update_player_sphere.py`, run `blender --background --python …` | Ask Claude to modify the scene directly in the open Blender window |
| Blind iteration — no visual feedback until game runs | Viewport screenshot available immediately after each change |
| Script must handle import, export, and reload | Claude issues targeted Python API calls; you trigger export when ready |

#### Notes

- Only one MCP client may connect at a time (don't run Claude Desktop and Claude Code
  simultaneously against the same Blender session).
- The server process (`uvx blender-mcp`) is managed by Claude Code; don't launch it
  manually in a terminal.
- The Blender addon listens on `localhost:9876` by default.

### Installing the add‑on and the level tools

The packaged route is [apt.worldfoundry.org](https://apt.worldfoundry.org/) (`stable/main`):
`worldfoundry-blender-editor-exporter` (the `wf_blender` add‑on + `wf_core`), the CLI tools
`iffcomp`/`levcomp`/`textile`/`cdpack`, and the `worldfoundry-cli` / `worldfoundry-development`
umbrellas. (It is *not* on `apt.foundrylinux.org`, which hosts `task` and `blender-asset-finder`.)
From a checkout, `task blender-install` symlinks this tree's add‑on into
`~/.config/blender/<latest>/scripts/addons/wf_blender/` and `task tools-build` produces the release
binaries `build_level_binary.sh` expects under `wftools/*/target/release/`. Check the package
version against the repo when a level relies on a recent exporter feature — the apt build lags.

### Headless Blender export fallback

`bpy.ops.wf.export_level` is registered by the `wf_blender` add-on itself, MCP or not,
so a headless `blender --background --python` driver script (`blender_create_*.py`) calls
it directly once the add-on is enabled:

```python
assert bpy.ops.wf.export_level(filepath=OUT_LEV) == {'FINISHED'}, "export refused (see the report above)"
```

If the operator is missing, the add-on is not enabled or its compiled `wf_core`
extension did not import (`register()` in `wftools/wf_blender/__init__.py` then
registers nothing).

### Build & Run

```bash
task build          # scripts/build-wf-game.sh: CMake Debug, cmake/wf-game-dev.cmake → engine/wf_game

# Run:
cd wfsource/source/game
LD_LIBRARY_PATH=../../../engine/libs DISPLAY=:0 ../../../engine/wf_game
```

The source list is `CMakeLists.txt`'s, the same one every other target builds from; the
old `engine/build_game.sh` directory sweep was retired on 2026‑11‑14
([plan](plans/2026-11-14-single-desktop-build.md)).

### Incremental level and bundle builds

Register each standalone producer in [build-levels.json](../wflevels/build-levels.json).
The build checks this list against the producer map, top-level tracked standalone files
and every bundle manifest. A new level needs a unique producer. Declare prerequisite
levels in `requires` and any additional repository-relative file dependencies in
`inputs`. Shared build inputs apply to all ordinary producers. The Aquarium and Clocks
drivers track their own dependencies for each member of their menu manifests.

```bash
task levels-build -- --list --only style_flat_anime
task levels-build -- --only walden_pond
task levels-build -- --bundle main-cd --output build-docker/preview/cd.iff
```

Use `--only` to select one level or a comma-separated list. For example, the anime
flat study needs its geometry study and the anime reef. It skips the realistic variants.
The full build uses the roster drivers together so each roster can share setup work.
The `optional` section names app, study and benchmark recipes selected on demand.

Use `--bundle` with the manifest stem and an output path to update the required
levels and pack the complete game in manifest order. Direct launch and world
selection for SMB share `smb-menu.manifest`. Use `smb` for direct launch.
The packer checks the shell, font, levels and manifest. The build cache checks
the output too, so deleting or damaging the bundle triggers a repair.
For a bundle made from existing standalone files, `task bundles-build` skips
the source builds.

[Supplied binaries](../wflevels/tracked-levels.txt) have no reproducible source
build in a clean checkout. They are explicit bundle inputs. Selecting one with
`--only` reports the reason and exits with an error. The raw
`wftools/wf_blender/build_level_binary.sh` command compiles an existing export
directly and bypasses the incremental build graph.

### Level builds run in the Blender container

The aquarium tanks (`bash wflevels/aquarium_<tank>/build.sh`, or `task aquarium-<tank>-level`)
do not use the host's `blender`. Each `build.sh` starts with `source scripts/level-build.sh;
wf_level_build "$0" "$@"`, which re-runs the script in `wf-blender:local`
([`docker/Dockerfile.blender`](../docker/Dockerfile.blender): Ubuntu 26.04 with Foundry Linux's
`blender` package, so the host's Blender, Python, numpy and Pillow, pinned to one Ubuntu archive snapshot),
through `scripts/in-linux-container.sh` with
`WF_CONTAINER_IMAGE=blender`. Outside the maintainers' lab, build the image with
`task blender-image-public` ([`docker/Dockerfile.blender.public`](../docker/Dockerfile.blender.public),
the same image from bare `ubuntu:26.04`) or set `WF_BLENDER_DOCKERFILE=Dockerfile.blender.public`.
Inside the container:

- the `wf_blender` add-on comes from the mounted checkout (`/src/wftools/wf_blender`, on
  `BLENDER_SYSTEM_SCRIPTS`), so an add-on edit needs no image rebuild;
- `iffcomp-rs`, `levcomp-rs`, `textile-rs` and `wf_py` are built with `cargo --locked` for the
  container's toolchain, and `wf_py`'s `libwf_core.so` is copied to `wftools/wf_blender/wf_core.so`.
  Crates are cached in `build-docker/cargo-home`;
- exported `TANK_*`, `AQUARIUM_*`, `LIONFISH_*`, `BETTA_*`, `PLANTED_*`, `SHRIMP_*`, `ADVENT_*`,
  `LANTERN_*`, `DUTCH_*`, `GOMPA_*` and `WF_ROTATION_TIMER` settings are forwarded, so `TANK_PROFILE=touch bash wflevels/aquarium_betta/build.sh` still works.

The first build creates the image (`task blender-image`, a ~375 MB download). `WF_LEVEL_BUILD_HOST=1`
runs the old host route. `task level-build-compare` builds each tank both ways and compares
every output by sha256. See [the plan](plans/2026-10-16-blender-in-container.md). New level
build scripts should use the same two-line preamble.

### Opening a level's scene in Blender

`task blend -- hour_tree` makes the level's Blender scene if it is missing or out of date, then opens it.
Part of a name is enough, and `task blend` alone lists every level. `--no-open` only makes it, `--fresh`
makes it again, and `--all` makes every one. Scenes are kept in `build-docker/blend/`.

- Level scripts do not save a `.blend`. Every script ends in `export_scene_to_lev`; for `task blend` that
  function saves the scene and stops ([`scene_file.py`](../wftools/wf_blender/scene_file.py)). A new level
  needs no code for it.
- A script that changes its scene for the export, such as removing a preview tint, calls
  `save_if_asked()` from that module just before the change. It does nothing in an ordinary build.
- The saved scene has its pictures packed and opens in colour from the level's own camera. It finds its field
  definitions relative to `build-docker/blend/`, so keep it there.
- Editing the scene does not change the level: the script is its source. A scene you saved over is kept under
  a dated name when a new one is made.

[Plan and checks](plans/2027-01-01-blend-on-demand.md).

### Rotation in WF Clocks builds

For a new clock in `wflevels/clocks-menu.manifest`, make the direct build include
the Dream rotation timer by default. Follow Færy Garden and Under the Beech.
In the level's `build.sh`, after the container handoff, pass the default at the
binary compilation step. Substitute the new level ID for `faery_garden`.

```sh
WF_ROTATION_TIMER="${WF_ROTATION_TIMER:-1}" bash wftools/wf_blender/build_level_binary.sh faery_garden
```

The shared compiler also builds ordinary levels and defaults to rotation off.
With the flag enabled it injects the timer into a temporary copy of the level
source. Keep that injection out of the authored `.lev`. An explicit
`WF_ROTATION_TIMER=0` is useful for isolated tests, but the usual output paths
are shared. Restore the rotating build before committing or packing.

Run the direct build with the variable unset, then run
`task clocks-rotation-check`
**before** a bundle update can mask a missing default. Follow the
[APK verification steps](howto/rebuild-aquarium-and-clocks.md#verify-clock-rotation)
to check the shipped result.

### Adding a level to the main cd.iff

The main bundle, `wfsource/source/game/cd.iff`, is packed from one list:
[`wflevels/main-cd.manifest`](../wflevels/main-cd.manifest). A level's position in that file is its
TOC index, and `task build-cd-iff` (`scripts/build-main-cd.py`), `wflevels/baseline/verify.py` and
`tests/level_menu_harness.py` all read it, so there is no second list to keep in step.

1. Build the level's standalone bundle, `wflevels/<name>-standalone.iff`. It must be the L4-rooted
   file, not the bare `<name>.iff`: `game.cc` seeks one sector before reading each level's RAM chunk.
2. **Append** `level <name>-standalone.iff | <Name>` to the manifest. Never reorder or insert:
   `shell.fth` boots level 0, the SMB flag and axe chain levels by index (0 to 3), and scripts and
   device checks name an index (the baseline is 7).
3. `task build-cd-iff`, then commit the manifest and standalone `.iff`. The generated `cd.iff` is local and ignored.
4. `python3 -m pytest tests/test_main_cd_manifest.py tests/test_level_menu.py -q` and, for the
   baseline, `python3 wflevels/baseline/verify.py --bundle wfsource/source/game/cd.iff`.

`tests/test_main_cd_manifest.py` fails if the generated `cd.iff` is stale against any level in the
manifest (`<level> is stale ...: run task build-cd-iff`), if the build script no longer reproduces
those bytes, or if a hand-written copy of the list reappears in the Taskfile or `verify.py`.
The per-app bundles (`build-cd-iff-aquarium`, `-condo`, the menu bundles) are separate and keep
their own recipes.

### Load time on Android: bundle compression and level position

**Rule: every `.iff` bundle in an APK is stored, never deflated.** Both Android projects set
`androidResources { noCompress += ".iff" }` (android-level, so it covers every flavor: clocks,
aquarium, advent, seahorse, planted, tidespike, lavaspike, and the game apps). Check an APK with
`python3 scripts/check-screensaver-apk-assets.py FLAVOR APK`, which fails on a deflated or
misaligned `assets/*.iff`. Audit every APK on the machine with
`python3 scripts/check-screensaver-apk-assets.py --audit`. `scripts/swap-apk-assets.py` writes
bundles stored whatever the base APK had. Will approved this on 2026‑12‑11. FAQ entry:
[a level takes seconds to load on Android](level-design-troubleshooting.md#android-slow-load-deflated-bundle);
the village-specific notes are in the [village HOWTO](howto/cuckoo-clock-village.md#load-time-and-the-pack).

**Why.** The engine reads a bundle through `AAsset` and seeks around in it: to the level, to each
chunk, and back to the start of a 2&nbsp;KB sector for each small read (`ReadAlignedFileRange`). For a
deflated asset larger than 64&nbsp;KB, Android uses a streaming inflater. A forward seek inflates and
discards the gap. A **backward seek restarts the inflater and inflates from byte 0**. So a
deflated bundle makes each backward seek cost the level's *offset in the bundle*, not the bytes it
reads. From 5d2c651b9 to A2 (2026‑12‑12), `AssetManager::LoadPermanents` → `ReadCompactMipAssets` made
about 12 backward seeks for a 7-asset PERM chunk (about 2 per small asset, plus 2). Since A2,
`ReadPermanentAssets` (`asset/permread.hp`) reads the chunk with one forward read and uploads
everything from memory, standalone mip levels included; `tests/perm_read_test.cc` fails if it ever seeks
back. **Engine rule:** read a chunk whole and parse it in memory; never read a bundle piecewise
through `ReadAlignedFileRange` in a loop. `DiskFileHD` reads continue from the current position (no
seek needed between reads since 2026‑12‑12), a seek to the current position costs nothing, and a
read that is not whole sectors or comes back short stops the game in every build. On cast1, which inflates about 77.5&nbsp;MB/s,
the last level of the 79&nbsp;MB Clocks pack spent 11.5&nbsp;s of a 14&nbsp;s launch there. The same level
from a one-level bundle took 0.165&nbsp;s. The UI font read (a fresh handle that reads the last
chunk) cost another 1.0&nbsp;s for every level. The full evidence is in the Yule Lads' Cove plan's
[Load time (2026‑12‑11)](plans/2026-12-02-icelandic-cuckoo-village.md#load-time-20261211).

**How to measure.**
- **Device:** the coordinator's `check` logcat. `wf_dream: loading: start` → `loading: progress
  assets=0/N` is the uncounted phase; `assets=N/N` → `loading: presented` is the tail. With stored
  bundles, the first gap should be a fraction of a second.
- **Offline:** the shared loading module's
  [`load_seek_replay.py`](howto/cuckoo-clock-village/loading-and-load-time/load_seek_replay.py)
  replays the engine's seeks against an APK's or bundle's bytes and prices them:
  `load_seek_replay.py PACK.apk [LEVEL ...]` per stage, or `--sweep [LABEL=]PATH[,MANIFEST] ...` for
  a table over every level. It defaults to the current reader (`--engine a2`); `--engine 5d2c651b9`
  replays the older per-asset reader. It matched cast1 within about 0.3&nbsp;s on two levels of
  different layout. `load_timeline.py` beside it turns `check` logcats into the stage table. How to
  run both, and the cast1 method, are in the sub-HOWTO
  [Loading screen and load time](howto/cuckoo-clock-village/loading-and-load-time.md#measuring-load-phases-on-cast1).

**If an APK must ship a compressed bundle** (some store or size limit), since A2 a level's inflate
cost no longer depends on how many PERM assets it has: there are no backward seeks in PERM. Before
its count it pays the UI font read (the whole bundle), the seek to the level (its offset), one more
inflate from byte 0 to the locator if its header has an IPLT or DLOG locator (at least its offset
again), and its own PERM bytes once. So every MB in front of a level costs about 1&nbsp;MB of
inflate (2&nbsp;MB with a locator), not the 13&nbsp;MB of the 5d2c651b9 reader, and every MB of the
bundle costs 1&nbsp;MB more for every level. Put levels with a locator or a big PERM chunk **early**
in the roster. Re-measured with the module on the committed Clocks levels on 2026‑12‑18 (raw output
in the sub-HOWTO's
[re-measure](howto/cuckoo-clock-village/loading-and-load-time.md#re-measured-on-the-committed-clocks-levels)):
0 backward seeks in PERM for all 19 levels, against 8 to 17 with the old reader.

**Sweep, 2026‑12‑11** (replay of the shipped or committed bundles, deflated as they all were; the
full per-level table is in the plan section). Levels over 2&nbsp;s before the fix:

| Bundle | Level (index) | Offset in bundle | Before (deflated) | After (stored, estimate) |
|---|---|---:|---:|---:|
| Clocks `cd.iff` (79&nbsp;MB) | Yule Lads' Cove (18) | 72.8&nbsp;MB | 11.6&nbsp;s (measured 11.4–11.6) | under 0.1&nbsp;s |
| | Lantern Bridge (17) | 69.7&nbsp;MB | 11.1&nbsp;s | under 0.1&nbsp;s |
| | Cloudgate Gompa (16) | 32.4&nbsp;MB | 9.8&nbsp;s (measured 9.7 before its count) | 0.3&nbsp;s |
| | Dutch Cuckoo Village (12), Lava lamp (15), Mirror and Haze (13), Globe (14), Corolla Gauge (11) | 17–32&nbsp;MB | 2.2–4.0&nbsp;s | under 0.1&nbsp;s |
| Aquarium `cd.iff` and `menu-cd.iff` (26.5&nbsp;MB each) | Discus (11), Sea Stars (10) | 20–23&nbsp;MB | 3.0 and 2.7&nbsp;s | under 0.1&nbsp;s |

Every other level of every flavor (Advent, Seahorse, Planted, the spikes, the game apps, the first
ten Aquarium tanks and the first eleven clocks) is under 2&nbsp;s already, because its bundle is small
or the level sits near the front. The "after" column assumes PERM is read once at 100&nbsp;MB/s.
Measured on cast1 with a stored Clocks pack: Yule Lads' Cove 0.016–0.049&nbsp;s and Cloudgate Gompa
0.52&nbsp;s from `loading: start` to `assets=0/N`, and 0.5–0.8&nbsp;s and 2.3&nbsp;s from launch to first frame.
The 12 backward seeks came in with 5d2c651b9 (Textile-packed mipmaps, 2026‑12‑06); before it,
`LoadPermanents` read PERM in one forward read, so older APKs paid only the font and seek terms. The aquarium bundles were being rebuilt on 2026‑12‑11, so its rows are
from the committed bundles.

### Committed baseline outputs stay fresh, and its tests declare what they need

The baseline's built files are committed too (the level outputs, `actor-map.json`, and the compiled
settings catalogs and bindings); the main `cd.iff` is generated locally. `task baseline:fresh`
(`scripts/baseline-fresh.py`) rebuilds them from their inputs and compares the SHA-256 of every
one before and after: it exits 0 when all rebuild identically, and 1 with the list of stale files
(left rebuilt, so commit them with the input change). Unlike `aquarium-check` it rebuilds in place,
because the baseline's build is host-only and needs tools built in the tree; it only judges the
files it owns, so other people's uncommitted edits do not matter.

The baseline and settings suites compile against, or run, build outputs that no checkout contains:
the Rust tools (`wf_attr_edit` library and `catalog`, `oas2oad`, `cdpack`) and the cooked Planted
Tank catalog. `task test-baseline` declares the tools as a dependency (`build-test-tools`) and
then runs the suites; build the catalog once with `task build-planted-level`. Run `pytest` directly in a fresh checkout and a
suite that needs a missing output is skipped with the command that produces it, so a missing build
shows as a named skip, not a linker error. `tests/conftest.py` finds the outputs a suite needs by
scanning it for the paths in `BUILD_OUTPUTS`; add a path there when a new suite depends on a new
build output.

### Committed Aquarium outputs stay fresh

Run `task levels-build` after checkout and before testing levels. It uses the Blender
image to regenerate missing levels, compiled `.lvl` files and meshes. Use
`task levels-build -- --only aquarium` for just the tanks. The exceptions listed in
`wflevels/tracked-levels.txt` still need their checked-in files. Keep the standalone
packages in Git until Codemagic can fetch them from the private level cache.

Aquarium keeps its `.lev`, `actor-map.json` and `-standalone.iff` files in Git.
The generated meshes, compiled `.lvl` files, intermediate `wflevels/NAME.iff` files
and bundles are local build products. Changes to the exporter, an `.oas` schema,
a generator or a Forth script can make the tracked files stale.
`task aquarium-regenerate` rebuilds every tank of
`wflevels/aquarium-menu.manifest` and both bundles in the Blender container; commit what it
changes together with the input change. `task aquarium-check` proves the commit is fresh: it
`git archive`s HEAD's inputs into `build-docker/level-check/`, runs the same regenerate there,
and compares every tracked file (`scripts/level-outputs-compare.py`). The build is
byte-reproducible, so any difference means a stale file. On failure it lists them:

```text
level outputs STALE: 2 of 1943 tracked files do not rebuild identically from 0123456789ab:
  changed  wflevels/aquarium_betta/actor-map.json
  changed  wflevels/aquarium_betta-standalone.iff
Regenerate them with `task aquarium-regenerate`, then commit the changed files.
```

The local CI runs the check on every new commit on `origin/2026-new-level` that touches a
level input: the `aquarium-check` step of [`scripts/local-ci.sh`](../scripts/local-ci.sh), in
the Blender image. Run it alone with `scripts/local-ci.sh --only aquarium-check <commit>`. It
replaced the GitHub workflow `level-outputs.yml` when GitHub Actions was retired on
2026‑11‑27.

For runtime use Taskfile entries: `task run-level -- wflevels/<level>.iff` (no bridge),
`task run-debug -- wflevels/<level>.iff` (debug bridge on `:7777`).

---

## Authoring conventions

### Repeated meshes

For repeated geometry with the same material bindings, use linked duplicates in Blender or reuse the same mesh datablock in the generator. In a text level, give each actor the same **Mesh Name**, for example `tree.iff`. Keep position, orientation, scale and behaviour on the actor. Verify that the exported references actually agree.

The [compiler](../wftools/levcomp-rs/src/asset_registry.rs) registers a filename once per asset slot, ignoring ASCII case. Different slots have separate lifetimes. This saves packed assets. Each mesh actor still gets its own runtime render object. For scenery that never moves or switches independently, consider merging compatible geometry in small spatial groups offline. Check culling, material runs, collision and references before accepting the change.

**Blender export.** Leave **Mesh Name** blank on real geometry for automatic naming and reuse of identical exports. Use an explicit filename when the name matters. The exporter checks for conflicting data under the same name. See the [mesh reuse plan](plans/2026-12-20-offline-mesh-reuse.md) for the matching rules and imported helper exclusions.

**Existing levels with different filenames.** Check scripts, tests and tools for lookups by filename or numeric asset ID. If the names can safely change, set `SHARE_MODELS=1` in the level’s `mesh.flags`. The build passes `--share-models` to levcomp. It keeps the first filename for each byte-identical model within a room or the permanent slot. Source files remain independent. Identify each actor by its own name or index when several actors use one model.

**Color variants.** When only solid RGB values differ, the [clock generator helper](../wflevels/clock_common/model_colors.py) can move up to three varying materials into slots 0–2 and initialize their colors once per actor. Reserve mailbox 1812 for the helper. Preserve distinct UVs, texture bindings, opacity and shaders. Check the resulting material on each face and compare captures with the same camera, clock and random seed. The [level sweep](investigations/2026-12-21-level-mesh-sweep.md) shows per-level results and explains how sector alignment affects savings.

### Labels for runtime-editable objects

Runtime object editing is in development. An object is listed for editing when
its OAS type declares at least one live field. levcomp normally labels it with
the type's display name, adding an ordinal when the level has more than one
editable object of that type, for example `Seahorse 1` and `Seahorse 2`.

To choose a different label, add the string custom property `wf_Editor Label`
to the object in Blender. The importer preserves it and the exporter writes it
to the `.lev`. For a level authored directly as text IFF, put this field inside
the object's `OBJ` block:

```text
{ 'STR' { 'NAME' "Editor Label" } { 'STR' "Goldie" } }
```

The property is optional; an absent or empty value uses the automatic label.
Every editable object's final label must be unique within the level. levcomp
rejects duplicate labels, including a custom label that matches an automatic
one. The label is export metadata rather than an OAS field.

### Settings actors

For settings labels and About text, see the [UI font HOWTO](howto/ui-font.md) for character coverage and examples of TV and touch layouts.

Place a settings actor in the level to expose its fields to runtime editing.
`PlantedTankSettings` controls plant growth and contains **Hold seconds** in its
Screensaver section (0–86,400 seconds, default 120). `JellyfishSettings` and
`ReefSettings` control their respective aquarium behaviors. `LevelRenderSettings`
provides the render scope, aspect and stained-glass settings. These are ordinary
actor OAD fields and can be authored in Blender or directly in a text IFF level.
Live fields can be changed during play; other fields are read-only in the editor.
The baseline level also places `RuntimeDiagnostics`, which exposes runtime options
and read-only memory and behavior diagnostics in a separate form.

**Every level offers the settings in `wfsource/source/oas/global_settings.inc`**
(**Show framerate** and **Mipmapping**, both on by default, and a hidden Maximum surface
height). You do nothing to get them:

- A holder you write ends its `.oas` with `@include global_settings.inc` just before
  `TYPEFOOTER`, so the **Display** sheet is its last sheet and none of its own field
  ids move. `tests/test_global_level_settings.py` fails if one forgets.
- A level that places **no** holder gets one from the level compiler: `levcomp`
  appends a `LevelSettings` object (the minimal holder: only the global sheet) when
  no object's class declares the global keys, last in the level so no object index
  moves. `levcomp ... --no-default-settings` turns that off (a fixture that must
  compile unchanged). It acts only when the OAD directory holding `global_settings.inc`
  is given, which the level build scripts do.
- To add another global setting, add one line to `global_settings.inc` and one row to
  the table in `wfsource/source/game/global_settings.cc`; regenerate every holder's
  `.oad` and `.ht`, then rebuild the levels. `python3 scripts/audit-level-settings.py
  --roster levels --strict` lists the levels a player can reach and fails while one
  lacks the settings.


#### Standard level settings

Plan these first, then add the level's own fields.

**Every level, in every pack:**

| Setting | Values, default first | What it does | How a level gets it |
|---|---|---|---|
| **Show framerate** | On / Off | The frames-per-second counter, bottom right | `@include global_settings.inc`; the engine does the rest |
| **Mipmapping** | On / Off | Smoother distant textures, where the level has [mip levels](#mipmaps-and-geometry-lod-are-separate) | the same include; the engine does the rest |
| **About** | read-only: name, version, picture | Says what the level is; selecting the picture opens the full artwork | `@include about_settings.inc`, and a card added at the end of the build ([below](#the-about-card)) |

**Clocks only**, as well as the three above. An aquarium or a game level does not need them:

| Setting | Values, default first | What it does | How a level gets it |
|---|---|---|---|
| **Camera drift**, or **Camera motion** for a guided tour | Slow / Off, or Journey / Still | Keeps pixels moving against burn-in; the second choice holds the view still | Camera drift: `@include clocksettings.inc`. Camera motion: a field of your own. The director reads either one |
| **Time of day** | Local / Dawn / Day / Dusk / Night | Previews the sky and lighting; hands, calendar, chimes and shows stay on real time | `@include clocktime.inc`; the director reads it |

Villages add Window lights, Houses, Seasonal events and, once they have audio, Sound: see [the village settings table](howto/cuckoo-clock-village.md#settings-and-sound).

Then give **every visible feature of the level its own live control**: On / Off for a feature, a slider for a count (0 means none). Tide Harbour's are River panel, Temples, Skyline, Krathong count and so on.

A clock's settings type puts the includes in this order:

```
TYPEHEADER(My Clock Settings,MyClockSettings)
	@include settings.inc
	@include clocksettings.inc
	@include clocktime.inc
	PROPERTY_SHEET_HEADER(My Clock,0)
	...the level's own fields...
	PROPERTY_SHEET_FOOTER
	@include global_settings.inc
	@include about_settings.inc
TYPEFOOTER
```

- **The first choice is the default, and its value is 0.** The checkboxes and sliders state their own default.
- **Time of day must change something you can see**, and only the look. Use it instead of a one-off preview setting. Take its words from [`clock_common/time_of_day.py`](../wflevels/clock_common/time_of_day.py): light colours, lamps, tints for unlit parts, or another moment for a sky that follows the hour. [The plan](plans/2026-12-15-clocks-time-of-day-all-levels.md) says which level uses which.
- **Local must look exactly as the level does without the setting.** Capture it before and after with [`scripts/capture-clock-looks.py`](../scripts/capture-clock-looks.py), which also changes the value live and checks that Local comes back.
- **The clock must be readable in every choice, Night above all.** Capture at 1920x1080 (`--size`) and measure with [`scripts/check-clock-readings.py`](../scripts/check-clock-readings.py): hands and digits need a contrast of 3:1, hour marks around a bright hand 2:1. Use `time_of_day.bright_night()` when the reading has no light of its own. Then look at the pictures.
- **Base directional lighting reaches only materials without `wf_prelit`, and only faces whose normal points towards the viewer,** even when the material is double-sided.
- **Light an unlit level from the side in Day,** or curved shapes such as a trunk turn flat.
- **In a level drawn unlit, light everything but what shines,** with a white ambient light in Local.
- **If the holder's C++ reads a field** (`_oadData`, as `CorollaGaugeSettings` reads Palette), put new includes after that field. An include before it moves the field, and an engine built earlier then reads the wrong one.
- **Adding an include above existing fields moves their ids.** Regenerate the `.oad`, the director and the phone asset, and rebuild the level.

##### Pages

Each `PROPERTY_SHEET_HEADER` is a page of the form: its title is listed on the left, its fields show on the right. The open page is marked in the list. Put a level's own settings into pages as soon as one page gets longer than the screen. Will, 2026‑12‑16, about the 33 settings Advent had on one page: "way too many settings on a single tab". [`adventsettings.oas`](../wfsource/source/oas/adventsettings.oas) is the model ([its pages](diagnostics/2026-12-16-advent-settings-pages/pages.png)).

- **At most six pages, with Display and About.** The list on the left shows six and then scrolls, without saying that there are more.
- **A title has room for 17 letters.**
- **About five rows fit on the screen at once** (a slider or a row of choices is taller than a checkbox). Put the settings people change most at the top.
- **Split a longer page with headings:** `GROUP_START(The stars)` before the fields and `GROUP_STOP()` after them.
- **A heading or a page must not have the name of a setting.** The exporter and `--property` look settings up by name.
- **Moving a field changes its number.** Do steps 2 and 3 below again, then rebuild the level. Numbers written out in a generator, a test or a remote recipe need the new ones, so read them from the `.oad` or the `.oas`.

##### The About card

The include only adds the sheet. The name, version and picture are a chunk inside the built level, which the last step of `build.sh` adds: for a clock, a row in `scripts/clock_about.py`; for any other level, `scripts/about_art.py`. Raise the version whenever the level changes.

**If About is missing on the PC, suspect the engine first.** An engine older than the card's format drops the card and prints `ABOUT_CARD invalid locator` or `ABOUT_CARD invalid payload`. Rebuild the engine, then look again.

##### Checking a level

`python3 scripts/audit-level-settings.py` checks that each pack level has a settings object, live fields, a phone form, a test and an About card, and that each clock also has the camera choice and Time of day, read by its director. With `--roster levels` it checks Show framerate and Mipmapping instead. `--strict` fails on anything missing.

The script can't see what a setting does, so open the form and look: hold OK for one second on a TV, or the space bar on a PC.

##### Where the packs stand, 2026‑12‑15

| Pack | Show framerate | Mipmapping | About | Camera choice | Time of day |
|---|---|---|---|---|---|
| Clocks, 19 levels | 19 | 19 | 19 | 19 | 19 |
| Aquarium, 12 levels | 12 | 12 | 12 | not required | not required |

[The Clocks audit](investigations/2026-12-14-clocks-common-settings.md) has the details.

#### Adding a settings object to a level

A settings object is an empty actor of its own `<Name>Settings` type whose fields are `SHOW_AS_LIVE`, so the level's script, the hold-OK form on the TV and the phone form can all read and change them. The pack HOWTO's [six pieces](howto/combine-levels-chooser-and-screensaver-launch.md#5-give-every-level-settings-and-a-way-to-open-them) are the checklist `scripts/audit-level-settings.py` enforces; these are the steps, in the order that avoids the traps. The models are `cuckoovillagesettings.*` and `seastarssettings.*` (commit `53d7c718b`, which touches exactly the 15 files below).

1. **Write the type.** `wfsource/source/oas/<name>settings.oas`: `@include settings.inc`, a `PROPERTY_SHEET_HEADER` for each [page](#pages), a `TYPEENTRY…` per field, `PROPERTY_SHEET_FOOTER`, then `@include global_settings.inc` just before `TYPEFOOTER` (so the Display sheet is last and none of your field ids move). Use `SHOW_AS_CHECKBOX`, `SHOW_AS_RADIOBUTTONS` (names in the fourth string, `Journey|Still`) or `SHOW_AS_SLIDER` (a count: `TYPEENTRYINT32(Houses,,0,24,13,"",SHOW_AS_SLIDER|SHOW_AS_LIVE,"help")`), always with `SHOW_AS_LIVE`. **No commas in help strings, and no apostrophes anywhere in the file's names or strings**: `prep` splits macro arguments on commas even inside quotes, and an apostrophe opens a character literal that swallows the next comma (Yule Lads' Cove, 2026‑12‑10: `PROPERTY_SHEET_HEADER(Yule Lads' Cove,1)` made the sheet's name `Yule Lads' Cove,1`). Colons and semicolons are fine.
2. **Generate the `.oad`.** Build the Rust tool **fresh** (`cargo build --manifest-path wftools/oas2oad-rs/Cargo.toml`, a no-op when it is current): an older binary left in `target/release` makes an `.oad` that loads but does not match what the codegen oracle produces. Run it from `wfsource/source/oas` with the oracle's arguments: `../../../wftools/oas2oad-rs/target/debug/oas2oad --prep=../../../wftools/prep/prep --types=types3ds.s --objects-lc=objects.lc -o <name>settings.oad <name>settings.oas`. Regenerate whenever the `.oas` or an included `.inc` changes; `task test-codegen` (step 3) checks it.
3. **Register the type, at the end.** Follow [the cardinal rule](#creating-a-new-oad-actor-class): edit the master `objects.mac` (one `OBJECTENTRY(<Name>Settings,0)` line; a matching `.oas` must exist), then `task gen-oas-headers` (`wfsource/source/oas/regen-headers.sh`) regenerates `<name>settings.ht` and **all seven** registry files from `objects.mac`: `objects.{c,e,h}` and also `objects.col`, `objects.inc`, `objects.lc` (the lower-case `<name>settings`) and `objects.names` (`"<Name>Settings",`). Do not edit those by hand; the script overwrites them. After this, `git diff` over the eight `objects.*` files must show only your type's lines, and `task test-codegen` must still pass. Both tasks run on the host; to keep builds in a container, run their commands in the Blender image, which has cargo: `WF_CONTAINER_IMAGE=blender scripts/in-linux-container.sh bash wfsource/source/oas/regen-headers.sh` and `… cargo test --manifest-path wftools/oas2oad-rs/Cargo.toml`. A local `.git/info/exclude` may ignore new files under `wfsource/`: check `git status --untracked-files=all` and add the `.oas`, `.oad`, `.ht`, `.cc` and `.hp` with `git add -f`. **Append only**: a type's position is the id compiled into every level that holds one, so inserting or reordering silently makes a built level read another type's fields. When two branches each added a type, the second merger keeps both in append order and **rebuilds every level that carries a settings object**.
4. **Add the holder actor.** `wfsource/source/game/<name>settings.{cc,hp}`: a trivial `Actor` subclass that never renders or updates (`CanRender()` and `CanUpdate()` false, `kind()` returns `<Name>Settings_KIND`, and an `Oad<Name>Settings` factory); copy `cuckoovillagesettings.*` and rename. It is a pre-approved routine engine change (Will, 2026‑11‑23); any other engine change still needs explicit permission.
5. **Rebuild the engine** you will run the level on. A built engine only knows the types it was compiled with. In the container: `scripts/in-linux-container.sh scripts/build-wf-game-container.sh`; for the device, the APK build compiles the engine from the working tree (build from a clean worktree of `HEAD` if another session has uncommitted engine edits). See [the FAQ entry](level-design-troubleshooting.md#missing-editable-descriptors) for the abort you get otherwise.
6. **Place one in the level.** In the generator, add an empty object with `wf_schema_path` = the `.oad`, `wf_Model Type` = `None`, `wf_Mass` = 0 and a tiny `wf_original_bbox` (`wflevels/cuckoo_village/blender_create_cuckoo_village.py`, "The user-controlled settings object"). Keep it inside the room like every actor.

    The Aquarium tanks do steps 6 and 7 through one helper, `wflevels/aquarium_tanks/tank_settings.py` (`place`, then `apply` on the assembled scripts); its Speed field is the pattern for a tank-wide speed: one time word times a factor, and every velocity the script writes to the engine times the same factor ([plan](plans/2026-12-11-aquarium-tank-settings.md)).

7. **Read the fields from the script.** Get the field indices from the catalog tool (`wftools/wf_attr_edit/target/release/catalog <oad>`, build it with `task build-test-tools`) in the generator and write them into the director at export time, never by hand. The pattern, with a default for an absent overlay or field: `: word OWNER FIELD property@ if else drop DEFAULT then ;` (`property@` is `( actor field -- value valid )`; `OWNER` is the settings actor's index from the export). Test that every field changes the running scene. A real-VM director test needs the word too: append `: property@ 178 sys ;` to the bootstrap and answer syscall 178 from a table (`tests/verify_lantern_bridge_forth.py` and `tests/verify_iceland_cuckoo_village_forth.py`, which also checks the defaults with no holder at all).
    **Keep reset and first launch in sync.** For a permanent level default, set the value in the settings schema. The compiled OAD supplies Blender's inherited values and the generated Android menu. Selecting the menu default removes the saved override. If the generator alone sets another value, the exported actor silently restores it on launch.

    For example, Under the Beech defines these numeric defaults before the lighting include in its settings source. Resolution choice ID 1 means Full.

    ```text
    @define DEFAULT_SCENE_RESOLUTION 1
    @define DEFAULT_BLOOM_INTENSITY 45
    @define DEFAULT_BLOOM_RADIUS 34
        @include scenelighting.inc
    ```

    The example explicitly selects Full. Omit `DEFAULT_SCENE_RESOLUTION` to inherit Auto. The [shared Chromecast default](plans/2026-12-22-chromecast-auto-resolution.md) renders at 800 × 450 on both HD and 4K models while preserving the output viewport. The [lighting guide](howto/lighting.md#choose-the-scene-resolution) explains overrides and measurements.

    Keep the shared fallback values guarded with `@ifndef`. Let the Blender object inherit these fields. Reserve forced overrides for temporary diagnostic exports. Recompile the schema and re-export the level before regenerating the menu.

8. **Make the phone asset** with `scripts/gen-settings-capabilities.py` from the `.oad` into `android/screensaver/src/<flavor>/assets/`, and add the test (`tests/test_<name>_settings.py`: ranges, defaults, registry position; model `tests/test_sea_stars_settings.py`).
9. **Audit and check on a device:** `python3 scripts/audit-level-settings.py --roster clocks --strict`; then install, start the level, hold OK for one second and expect the form to list your fields. The audit walks a roster manifest, so a level not yet in the pack is not listed; check it with the script's own `audit("<id>")` (import `scripts/audit-level-settings.py`) until it joins the roster. `--strict` exits 1 when any roster level lacks a piece, not only yours.

Plan: [global level settings](plans/2026-11-22-global-level-settings.md).

#### A form that stands in the scene

By default the form is a solid sheet in front, and the level pauses behind it. A level can instead let the form stand among its objects, see-through, while it goes on running. It needs four rows on a sheet named **Form** ([the clock's schema](../wfsource/source/oas/tourbillonsettings.oas)):

| Row | Kind | What it does |
|---|---|---|
| Form depth | slider, 0 to 100 | 0 is in front of everything. Above that the form stands inside the actor named below, from its nearest point to its farthest; whatever is nearer covers it |
| Form opacity | slider, 0 to 100 | How solid the backgrounds are. Words, sliders and the row in use stay solid |
| Form keeps running | hidden, 0 or 1 | 1: the level is not paused, and each change shows at once. Cancel takes the changes back |
| Form depth actor | hidden, an actor number | Whose nearest and farthest points those are. The generator fills it in from the export |

- **The level's script sees no buttons while the form is open.** They belong to the form.
- **The row in use and its help line are always in front.**
- **A level without the sheet keeps today's form, pixel for pixel.** So does Apple Metal for now, and any frame whose scene is drawn to a separate target (bloom or reduced resolution). The log says so once.
- **To look at it without pressing anything,** run the engine with `--open-form=Lighting` (any sheet's name, or none for the first). `scripts/tourbillon-lighting-probe.sh` puts it in a test pack.

### Materials and Cast1 performance

#### Enable per-draw light selection

Try this on levels where several point lights are active together but most static meshes overlap only a few of them. For a single lantern, start with **Skip unreachable lights**. A draw that needs that lantern has no other fixtures to remove.

In the level's settings OAS, use the [shared Rendering group](../wfsource/source/oas/light_visibility.inc) once. The following example starts with whole-draw skipping enabled and list filtering disabled.

```text
@define DEFAULT_SKIP_UNREACHABLE 1
@define DEFAULT_FILTER_FIXTURES 0
    @include light_visibility.inc
```

If the level already includes this group, add only the filter definition before the include. Omitting `DEFAULT_FILTER_FIXTURES` hides the checkbox and leaves filtering off. Keep the shared field keys intact. [Global settings](../wfsource/source/game/global_settings.cc) reads them directly. No director code or per-mesh fixture assignments are required. [Færy Garden](../wfsource/source/oas/faerysettings.oas) also exposes an independent shader specialization switch.

Rebuild the schema and level, regenerate the Android settings asset and verify the live checkbox under **Rendering**. Leave light skipping, batching, resolution and light powers fixed while comparing the filter. Check the [batch example](howto/lighting.md#choose-which-lights-a-draw-needs) before splitting meshes. Compare [moving laps](diagnostics/faery-garden-lap-2026-12-22/README.md#per-draw-light-lists) on the target device. Shorter lists can cost extra uniform uploads.

#### Subdivide large surfaces around local lights

A lantern can put an entire ground mesh on the full lighting program even when it lights only a few metres of snow. **Split the surface into independently drawable meshes** so the GL renderer can reject distant lights for each piece. Adding triangles inside the same draw leaves its bounds unchanged.

Start with the [Under the Beech tile maps](investigations/2026-12-22-beech-light-coverage.html#ground). On Cast1 with 100 houses in a fixed wide winter view at 1920 × 1080, the original averaged **12.39 FPS**. A uniform 4 × 4 grid reached **13.15 FPS**, a uniform 8 × 8 grid reached **13.06 FPS**, and an adaptive 4 × 4 grid reached **14.45 FPS**. Both 4 × 4 layouts submitted 498 scene draws. Moving the cuts toward the lantern helped more than quadrupling the tile count.

1. **Map the light paths.** Mark each lamp’s radius and travel on the overhead plan. Include the camera route and seasonal changes. Try small cells where lights spend time and broad cells elsewhere. In Beech, four 10 × 10 m cells surround the lantern path within a 600 × 400 m footprint. The grid stays fixed while the renderer checks light reach each frame.
2. **Keep bounds local.** Separate distant decorations from the terrain. Keep the tiles independently drawable through export and check the actual batches. A batch can retain full lighting for every member when just one member needs it. Preserve the full path for reflective water where a lamp can appear beyond its radius.
3. **Keep borders identical.** Use the same origin and transform for adjoining pieces of one continuous surface. Compute matching edge vertices from the same cut coordinates. Preserve face winding, texture scale, UV continuity and cutaways. Omit internal walls. In Beech, separately centring each tile exposed a sky pixel at (1544, 466). Sharing the original transform closed the gap. See the [Blender tile builder](../wflevels/gnome_cuckoo_village/winter_ground.py).
4. **Measure the tradeoff.** Give the layout its own live setting. Hold light rejection on and compare the original, uniform and adaptive layouts in one build. Record presented FPS over time, scene draws, thread CPU and memory on Cast1. Use desktop sample counts to locate coverage and image differences. Measure FPS gains on the target device. Inspect seams in motion as the camera and lights cross tile boundaries.

The [shared-origin measurements](investigations/2026-12-22-under-the-beech-rendering.md#subdividing-the-winter-ground) cover the wide view. Repeat the comparison on the most demanding part of your own route before choosing a layout.

#### Measure rendering cost

Start with presented FPS over time and `--frame-profile` for CPU totals and counters. For the GL renderer, `--render-profile` includes the frame profile and splits render work into exclusive CPU sections. On Android put the flag on its own line in a temporary diagnostic APK's `wf_args.txt`. Keep shipping assets free of profiling flags.

Compare the sampled and control means before interpreting individual sections. Detailed CPU sampling takes one frame in five. A different frame probes asynchronous GPU timings when the GL scene lighting path and timer queries are available. The remaining three use just the original frame timer. Unsupported, disjoint or pending GPU queries cannot establish a GPU cost. Report GPU measurements separately because CPU submission and GPU execution overlap.

On Android, scene, bloom and composite probes use the elapsed-query target on one frame in five. The whole-frame GPU timer can use the other four. With `--frame-profile` alone the whole-frame timer can sample every frame. Check that both timers return results in a detailed capture. A GPU clock reset invalidates pending samples in both timers. The driver can defer scene work until bloom, so adding pass medians can overstate the total. See the [cast1 timer check](diagnostics/faery-garden-lap-2026-12-22/README.md#android-gpu-timer-verification).

Use the [Beech profiling procedure](diagnostics/under-the-beech-cast1-2026-12-22/method.md#render-timers) for log fields and verification. Match the camera route, resolution, time of day, visible content and instrumentation across runs.

Turning Bloom off still leaves the emission output and final composite in an active lighting pipeline. To measure them separately on modern GL, use the [fullscreen pass comparison](diagnostics/under-the-beech-cast1-2026-12-22/method.md#fullscreen-passes) with Full scene resolution and `--frame-profile`. Its scratch settings schema adds live Lighting views 4 (color only) and 5 (direct to screen). Keep both out of regular clock settings. Direct output skips the final color correction.

For presentation stalls, use `--pacing-profile` on a diagnostic build. It includes `--frame-profile` and records steady wall and thread CPU timestamps around frame setup, updates, rendering, overlays, PageFlip and the Android EGL swap. For the real cost of a frame on Android, use `--profile-uncapped`: finished frames replace each other instead of waiting for the screen, so the frame count is no longer a whole number of refreshes. A pass still has to be shown without it. Choose this separately from `--render-profile`. The Android launcher selects pacing if both are present. Keep EGL within the PageFlip budget and distinguish time off CPU from GPU execution. See [the two-device Beech protocol](diagnostics/under-the-beech-cast1-2026-12-22/method.md#frame-pacing).
For curved objects, test [Phong on rigid meshes](howto/shaders.md) first. If the outer rim looks polygonal, change the geometry. Compare Flat and Phong on the same mesh before reducing triangle count.

[Cast1’s static teapots](plans/2026-12-22-phong.html#cast1) ran at 52.91 → 53.70 → 54.17 FPS for Flat → Phong → Flat. At spawn the change was within normal variation. Streaming used 5.43% more main-thread CPU time. Check the actual draw path with the [Cast1 profiler](../wflevels/baseline/README.md#cpu-and-gpu-profiling-on-cast1) and repeat at the closest intended camera distance.

#### Mipmaps and geometry LOD are separate

The global **Mipmapping** setting is on by default, but it can only use mip levels that the level's assets and backend provide. A new level does not automatically acquire mipmapped textures. List suitable minified textures in its `textile.flags` as `MIPMAP_TEXTURES=texture-a.tga,texture-b.tga`; the level build passes that list to Textile and attaches the generated mip assets. For a working example see [Gompa's flags](../wflevels/monastery_village/textile.flags). Verify the built output and the actual target backend, then compare the live setting off/on/off in one running build with the camera and other settings fixed. Show presented FPS over recorded windows, inspect near and far views and measure GPU memory separately from the level's arena.

On modern GL, GLES and WebGL 2, the renderer uses the uploaded mip levels only for eligible materials. Metal samples the base level. Keep indexed textures out of `MIPMAP_TEXTURES`. A palette index identifies an entry, so averaging indices can introduce unrelated colours. The shader fetches the exact base index and then reads the active palette. See [indexed textures](plans/2026-12-06-production-mipmapping.md#indexed-textures) for possible alternatives. Other opaque textures in the same level can still use mipmaps.

Packed atlas edges and alpha-cutout materials need special checks. In particular, the mip-safe page path turns black key texels opaque and the modern renderer does not sample mips for alpha-cutout materials; do not put those cutouts on a mip-safe page. See [cloth and flags](howto/cuckoo-clock-village/cloth-and-flags.md) and [production mipmapping](plans/2026-12-06-production-mipmapping.md).

Mipmaps reduce texture sampling cost and aliasing; they do not simplify geometry. Do not assume a level automatically has distance-based mesh LOD. Identify whether a level actually authors and switches variants, and measure its cost and visible transitions from both close and distant views before introducing them. Keep each independently tested feature on a live level setting, preserve scene defaults, and use the same camera and measurement windows for comparisons. Runtime engine changes need separate permission.


The modern renderer supports painted textures, palette recoloring, lighting,
fog, prelit materials, texture × vertex-color modulation, alpha cutouts and
translucency. The opaque-texture shader specialization was measured on
Chromecast HD (Cast1) with a Parmenides v0.9.3 scene: its mode-1-heavy Being
window rose from 35.76 FPS to 59.74/59.94 FPS in two matched runs. The engine
now selects it for eligible batches and keeps the existing programs, so special material
effects remain available; the measured speedup applies only to fully opaque,
non-modulated textured draws. See the [experiment and scope](https://github.com/wbniv/finding-your-way/blob/main/docs/diagnostics/parmenides/v093-gpu-atlas-2026-10-14/README.md).

| Material choice | Renderer behavior and authoring consequence |
| --- | --- |
| Opaque painted texture with white vertex color; `wf_texture_palette`; normal lighting, fog or `wf_prelit` | Uses the specialized fast path. Palette recoloring is supported there; a draw batch without any palette faces uses its no-palette variant ([below](#no-palette-opaque-shader-and-level-prewarm)). |
| Texture multiplied by non-white vertex colors for tint or baked shadow (`TEXTURE_MODULATE`) | Uses texture mode 3 and the existing opaque program, so those pixels miss this particular gain. Without modulation, the legacy mode-1 rule uses the texture only on white vertices; non-white vertices produce flat color instead of textured shading. |
| `wf_alpha_cutout` for texture holes; `wf_opacity < 1` for whole-material blending | Uses the existing general program. Texture alpha by itself does not cut holes in an opaque mode-1 surface; opacity below 1 does not give each texel a different blend amount. Large or overlapping cutout/translucent sheets can also increase pixel work. |

The current `wf_blender` exporter writes white vertex colors and does not emit
`TEXTURE_MODULATE`; Blender-authored texture × vertex-color shading therefore
needs exporter support before use. It already exports `wf_texture_palette`,
`wf_prelit`, `wf_alpha_cutout` and `wf_opacity`. Use the effect a scene needs,
then profile a representative camera view on the target device. The whole-scene
FPS gain above does not establish a cost per special material: screen coverage,
overlap and shader switches determine how much of it a sparse effect gives up.
In three Cast1 process launches, creating the specialized GL program on first
use took **1.019–1.117 ms** of CPU wall time, mostly in linking. This happens
once per GL context, not once per material or frame. The tested scene used only
the specialized opaque mode, so it did not measure the extra program that a
mixed-mode scene may create or the cost of switching between programs.

### Indexed palettes (`TEXTURE_INDEXED`)

One image, several colourways, chosen at run time (Discus tank, `ce269fe7a`; Cloudgate Gompa's yak coats, [plan](plans/2026-12-03-gompa-yak-coats.md)). The image stores **indices**, not colours: index *i* as red `(i >> 3) << 3`, green `(i & 7) << 3`, blue 8, written as a PNG so textile-rs keeps all eight bits. The colours are DPLT tables (`engine/indexed_palette.h`) that `scripts/attach_indexed_palette.py` attaches to the standalone level. A material opts in with `wf_indexed_palette`, and a settings actor's `update()` calls `wfpalette::active().select()`. Rules:

- **One table is active per level**, for every indexed material in it. Two indexed users split the 256 indices into banks, and the table count is the product of their choices (Gompa: yak coats 0–127, prayer flags 128–255, table = coat × flag sets + flag set).
- **Sampling is nearest.** Indices can't be filtered, so a texel can show as a square up close.
- **Alpha comes from the index texel.** An alpha‑0 texel (the zero texel after the cook) is a hole under `ALPHA_CUTOUT`; every real index has blue 8 and stays opaque. Metal follows the same rule since 2026‑12‑17.
- **Indexed meshes bake as static meshes** like any other: the flag is part of each run's material state, and the table is read at draw time. They used to be streamed, which cost cast1 about 5 ms a frame on the Gompa's yaks.

### No-palette opaque shader and level prewarm

Eligible opaque textured draws (opaque, textured, no `TEXTURE_MODULATE`, no
`wf_alpha_cutout`, `wf_opacity` 1) have two programs. The renderer picks one
per draw batch from the faces actually queued in it:

| Faces in the batch | Program | Consequence |
| --- | --- | --- |
| All without `wf_texture_palette` | No-palette variant | The measured gain applies. |
| All with `wf_texture_palette` | Palette-capable fast program | Unchanged; no extra program is created. |
| Both kinds (same texture and state) | Palette-capable fast program | Still **one** draw; the ordinary faces in that batch forgo the gain. |

Palette recoloring, cutouts, blending and modulation work as before; only the
program choice for ordinary opaque batches changed, and their pixels are
identical. Faces culled before drawing do not count. In the diagnostic Cast1
campaign the nine-room tour without palette art rose **55.71→56.62 FPS**, and a
lionfish tank whose body texture mixes palette and ordinary faces kept
**18 draws/frame** (47.49→47.46 FPS, run variation). [Selector follow-up](https://github.com/wbniv/finding-your-way/blob/main/docs/investigations/2026-10-16-no-palette-selector-follow-up.md).
These numbers come from the diagnostic engine; the production device runs are
still to be repeated.

**When the program is created.** The no-palette program is linked once per GL
context, the first time a wholly ordinary opaque batch is drawn. A level whose
eligible draws all use palette recoloring never creates it. A cold driver
compile of it took about **90 ms** on Cast1. When that first ordinary batch
appears in the middle of play, for example on a scripted reveal, the visible
scene pauses: the late-reveal fixture's worst presented interval was
**116.8 ms**, against **50.1 ms** for its normal cadence.

**Level opt-in: Prewarm No Palette Program.** Select the level's `levelobj`
object in Blender. The World Foundry attributes panel has a **Rendering**
sheet (collapsed by default) with the checkbox **Prewarm No Palette Program**.
It is off by default and exports as
`{ 'I32' { 'NAME' "Prewarm No Palette Program" } { 'DATA' 0l } { 'STR' "False" } }`.
When it is on, the engine links the program while that level loads, before
its first gameplay frame. The setting is part of the level file, so it follows
the level through standalone and menu packaging, including a reordered menu.
Levels compiled before the field existed read it as off; rebuilding such a
level without editing it keeps it off. The control appears when the Level
Object schema comes from `wfsource/source/oas` (the directory levcomp reads);
the older copy under `wftools/wf_oad/tests/fixtures` does not have it.

| | Off (default) | On |
| --- | --- | --- |
| Level entry | Unchanged | Longer: the median presented interval across level loading rose **183.5→283.6 ms** in three Cast1 pairs; one opted-in run reached **417.1 ms** |
| First ordinary opaque draw during play | May pause the visible scene once (about **90 ms** cold compile) | No pause; the program already exists |
| Level that never draws an ordinary opaque batch | No extra program | Links an unused program: **89–99 ms** of load time and memory (a many-copy probe measured about **34 KiB** per linked-and-bound copy; not a direct one-program figure) |

Turn it on only for a level that shows a known ordinary opaque textured
surface **after** entry (a scripted reveal, a late spawn, a room that comes
into view) where a longer level transition is preferable to a pause at that
moment. Leave it off otherwise. In particular, ordinary materials on hidden or
never-shown actors do not justify it: they never draw, so without the opt-in
they never cost anything. A level whose ordinary surfaces are visible on its
first frame gains little: the first-use link then happens while that first
frame is prepared, inside the transition already (not measured separately). The opt-in does not change steady FPS.
[Prewarm opt-in report](https://github.com/wbniv/finding-your-way/blob/main/docs/investigations/2026-10-16-no-palette-level-optin.md) ·
[visible palette-only control](https://github.com/wbniv/finding-your-way/blob/main/docs/investigations/2026-10-16-visible-palette-only-control.md).

**Checking a level.** Run it with `--frame-profile`. Level load prints
`level-object: payload-bytes=572 prewarm-no-palette-program=1` (568 bytes for a
level compiled before the field), the program's creation prints
`no-palette-program: created reason=prewarm` or `reason=lazy` with its wall
time and monotonic `start-ns`/`end-ns`, `level-load: … start-ns=… end-ns=…`
brackets the level load on the same clock, and the five-second windows add the counters `no-palette-programs`,
`no-palette-draws` and `mixed-palette-draws` beside `draws`. See also
[the troubleshooting entry](level-design-troubleshooting.md#level-entry-got-longer-or-play-pauses-when-an-ordinary-surface-first-appears).

### Changing the look at run time without light control: translucent veils

A script **can** change a light: its colour through mailboxes 3048, 3049 and 3050 and its direction through its
rotation ([`time_of_day.py`](../wflevels/clock_common/time_of_day.py) does both), so try that first. It can't change the
clear colour, and prelit materials ignore the base lights. Use **Receive local light** to control point lighting separately. Veils are the older way, from before lights could change.
Measured on the desktop engine on 2026‑11‑21 by the Tide Harbour
Phase 0 spike (`wflevels/tide_spike/`, evidence in
[`docs/diagnostics/tide-harbour-spike-2026-11-21/`](diagnostics/tide-harbour-spike-2026-11-21/README.md)):

- A **veil** is a large box with a translucent material (`wf_opacity` below 1, tinted) in front of
  the camera. Several of fixed opacity, from faint to dark, and a director that shows exactly one at a
  time (each veil's `wf_Visibility Mailbox` is a global user mailbox the director writes 1 or 0),
  give a stepwise but near-smooth change of look. It dims everything behind it, the sky and
  the matte included.
- What must stay bright (lit windows, lantern glows, a clock dial, the moon) is **drawn in front of
  the veil**: an actor closer to the camera than the veil, scaled down along the same ray so it lands
  where the real one is. It is then not dimmed.
- A veil or an overlay can be a **single quad**, provided it is wound counter-clockwise as seen from the camera (the engine culls faces by default). Zero-thickness quads rendered exactly like boxes in the spike (2026‑11‑21), so the older advice that a thin mesh can be invisible is not a reason to thicken them.
- A veil is lit like any face, so its colour is multiplied by that face's lit factor. A face lit to
  about 1.0 shows its authored tint; one at ambient 0.5 shows half of it.
- The near plane: `display.cc` passes 1.0 to `SetProjection`, while the baseline authors a CamShot
  `Hither` of 0.1. Which one rules was not settled. Veils at 3 m and overlays at 2 m are safe either way.
- **Not measured:** the cost on Chromecast HD. The table above says large overlapping translucent
  sheets can cost more, and that is exactly what a full-screen veil is. Profile it on the device
  (`--frame-profile`) before relying on it.

### Blender Viewport Display by Object Type

**The rule: anything that does not render in the game engine should display as
Wire in Blender.** This keeps editor visibility unobstructed — infrastructure
boxes (cameras, CamShots, ActBoxORs, room bbox visualisations, etc.) otherwise
occlude the actual level geometry and make it impossible to see what the player
will see at runtime.

The two `wf_Model Type` values that *do* render in-engine are:

- **`Mesh`** — the actor renders the geometry from its `Mesh Name` (.iff) reference.
- **`Matte`** — the actor renders its `Matte Type` background: a mesh round the camera, or a tiled image (see [Backgrounds](#backgrounds--the-matte)).

`None`, `Scarecrow`, `Emitter`, and unset are internal scaffolding the engine
uses for physics / triggers / messaging but draws nothing.

> ⚠️ **`Model Type='Box'` is NOT non-rendering.** The engine's
> `RenderActor3DBox` (instantiated by `actor.cc:422` for any Box-model actor)
> renders as a small flat-coloured cube (`MakeBoxMaterialList`, a fixed colour
> sequence). If a Box actor falls inside the camera frustum, it will obscure real
> geometry with a magenta / lime / olive cube. Always set infrastructure actors to `Model Type='None'`. See
> `level-design-troubleshooting.md` § "Infrastructure actors render as
> random-coloured debug cubes" for the full diagnosis.

> ⚠️ **Actors authored outside every room's bbox silently don't render.**
> The room bbox isn't just a runtime culling volume — it controls
> render-set membership at level-export time. levcomp-rs
> ([`wftools/levcomp-rs/src/rooms.rs:169-180`](../wftools/levcomp-rs/src/rooms.rs))
> assigns each non-room actor to the first room whose bbox contains the
> actor's world-space *center*. Actors whose center falls outside every
> room's bbox get no `room.entries` push, so the `.lev` lists them in the
> level's object table but not in any room. At engine load,
> `Room::AddObject` / `ROOM_OBJECT_LIST_RENDER` walks only the room's
> listed entries, so `BindAssets` (which calls `new
> RenderActor3DAnimates(...)`) is never called for orphaned actors. They
> stay invisible no matter what their `wf_Model Type`, `Visibility
> Mailbox`, `Mass`, `Mobility`, or schema says.
>
> Diagnose with `grep -c RenderActor3DAnimates wf_game.log` against your
> expected animated-mesh count. One short → an actor's authored center is
> outside every room's bbox. Compare against `object count = N` in the
> same log — that's the total actor count, so the diff "object count
> non-NULL minus rendered" tells you how many actors fell off the map.
>
> **Fix:** either move the actor's authored center inside an existing
> room's bbox, *or* expand the room. For single-room levels (like the
> qbert_practice pyramid) the cleanest fix is a global-ish room bbox
> (e.g. `±200` in every axis around the room centre) so that any
> authored position — including off-camera "parking" locations the
> scripts want to teleport actors to — lands inside the room.
> Worked example: see
> [docs/plans/2026-05-11-qbert-player-death-and-curse-bubble.md](qbert/plans/2026-05-11-qbert-player-death-and-curse-bubble.md)
> § "2026-05-12 implementation notes" — the curse bubble at authored
> `Z=-100` was outside the room and didn't render until the room bbox
> was expanded.

#### Blender volume colours

See the [illustrated wireframe HOWTO](howto/blender-volume-colours.md)
for the palette rationale, overlapping boundaries and Færy Garden examples.

Keep non-rendering helpers editable without obscuring the scene. Use wire display
and disable **Show in Renders**. Object colours let several volumes share a mesh
without adding transparent materials or changing the exported artwork.

| Wire colour | Meaning |
|---|---|
| Amber | ActBox trigger |
| Sky blue | ActBoxOR, commonly a camera zone |
| Violet | Room bounds |
| Pink | Explicit collision-only helper |
| Mint | Include area for placement |
| Vermilion | Exclude area for placement |

The add-on styles volumes on schema attachment and level import. In **Wireframe**
shading, choose **Color → Object** to see the colours. Deselect the volume if
Blender’s selection highlight masks its colour. Solid shading can use theme colours.

After changing [placement tags](howto/area-placement.md), refresh the colours in
Blender’s Python console. Generators should run the same code before saving.

```python
import bpy
from wf_blender.export_level import style_level_volumes, style_volume
style_level_volumes(bpy.context.scene.objects)
```

For a dedicated collision proxy, call `style_volume(proxy, collision_only=True)`.
A visible wall can also have collision, so only opt in for invisible helpers.
For other invisible infrastructure meshes use `display_type = 'WIRE'` and
`hide_render = True`. Check the OAD model and visibility separately. Blender
display settings leave runtime visibility, activation bounds and mailboxes unchanged.

**The `room` bbox mesh is hidden by default.** It is a bounding-box visualisation the
size of the whole level, so even as a wireframe it clutters every view and, in solid
display, occludes everything. `task blend` hides it in the scene it saves, and authoring scripts can too
(`room.display_type = 'WIRE'; room.hide_render = True; room.hide_set(True)`); the
exporter walks `scene.objects` regardless of visibility, so the hidden room still
exports. Un-hide it in the outliner (eye icon) only when you need to see or resize the
bounds. Pattern: [`wflevels/condo_639_640/blender_create_condo.py`](../wflevels/condo_639_640/blender_create_condo.py) § 9.

#### Standard infrastructure object table

| Class | Typical `wf_Model Type` | Renders in-engine? | Wireframe in Blender? |
|-------|-------------------------|--------------------|-----------------------|
| `statplat`, `player`, `enemy`, `missile` (with mesh) | `Mesh` | yes | ✗ |
| `matte`, Color | `None` (`Matte Type='Color'` + `Background Color`) | yes (the frame's clear colour) | ✗ |
| `matte`, Mesh | `Matte` (`Matte Type='Mesh'` + `Mesh Name` + `Distance`) | yes (the sky, round the camera) | ✗ |
| `room` | *(no OAD on the bbox visualisation mesh)* | no | ✓ **and hidden** (`hide_set(True)`, `hide_render=True`) |
| `actboxor`, `actbox` | `None` | no | ✓ |
| `camshot` | `None` (override default `Box`) | no | ✓ |
| `camera` | `None` (override default `Box`) | no | ✓ |
| `levelobj` | `None` (override default `Box`) | no | ✓ |
| `target` | `None` (override default `Box`) | no | ✓ |
| `director` | `None` | no | ✓ (often EMPTY anyway) |
| `light` | `None` | no | ✓ (often EMPTY anyway) |
| `generator`, `destroyer`, `warp`, `init`, `dir`, `file` | `None` | no | ✓ |

For each `wf_Model Type='None'` row above where the OAS schema's default
`Model Type` is `Box`, the `blender_create_*.py` script *must* set
`obj['wf_Model Type'] = 'None'` explicitly — otherwise the actor renders as
a random debug cube and obscures real geometry. A Color matte takes `'None'` too: its
colour clears the frame whatever its Model Type is. Only a Mesh or Image matte, which
draws something itself, takes `'Matte'`.

Authoring scripts (`blender_create_*.py`) should apply the snippet above as a
last step before the export, so the `wf_Model Type` settings stay in
sync with viewport display.

### Keep every actor inside its room, even when hidden

The room's bounds contain **every** actor, including one a script parks out of sight. A director that hides an actor by sending it far away makes the engine abort with no message, and only at the clock times when it does so. Clamp parked positions inside the room and hide the actor another way (visibility mailbox, scale, a spot behind scenery). For any level whose actors a script moves, make the reference model's self-test sample random times across the whole cycle and assert every position, parked ones included, lies inside the room. Full entry, symptoms and fix: [the troubleshooting FAQ](level-design-troubleshooting.md#parked-actor-outside-room).

### Mesh origin — base (lowest vertex) at local z=0

**WF standard:** any mesh actor that rests on a surface is authored with its
**base — the lowest vertex — at mesh-local z=0**, not centered on the origin.
The actor's position is then its *base/feet* point, and the body grows upward
from there. This applies to **every** surface-resting mesh actor — `Anchored`,
`Physics`, and runtime-spawned templates alike. The only exceptions are spheres
and vertically-symmetric props (a marble, a floating orb) where there is no
"down" to anchor.

Two independent failure modes both demand it — get either wrong and the actor
sinks into the floor:

1. **Placement.** `actor.pos = base position`. An actor dropped on a floor at
   z=0 (or a `Physics` actor that Jolt settles at `actor.pos.z = ground_top_z`)
   buries any mesh-local geometry below z=0. See
   [Physics-mobility rule #1](#physics-mobility-actor-authoring-rules).
2. **Scaling.** The runtime `X/Y/Z_SCALE` mailboxes 3040-3042 — and the
   load-time OAD scale — **column-multiply the world matrix about the local
   origin** ([`rendacto.cc:489-491`](../wfsource/source/renderassets/rendacto.cc)):
   `matrix[0]*=scaleX; matrix[1]*=scaleY; matrix[2]*=scaleZ`. A vertex at local
   z=0 is unaffected; a vertex at local z=−h moves to −h·scaleZ. So a
   **center-pivot** box grows *symmetrically — downward through the floor* — as
   it scales (qbert stretch-and-squash, the FSN `filesys` towers). A base-pivot
   box grows purely upward. This second reason is invisible until you scale, so
   it bites template/stretch actors that *placed* fine at scale=1.

**How to enforce it** in a Blender authoring script:

```python
# After joining multi-primitive bodies, re-base so the lowest vertex is at z=0:
def _origin_to_feet(body):
    min_z = min(v.co.z for v in body.data.vertices)
    for v in body.data.vertices:
        v.co.z -= min_z
    return min_z
# …or, for a hand-built box, just author the verts with Z spanning [0, H]
# (e.g. filesys DirTemplate uses local Z [0, 2], not [-1, +1]).
```

**Precedent:** the same sinking bug has been fixed three times — SMB Mario
(2026-05-17, `Physics`), the qbert Slick/Sam flipper enemies
([2026-05-22 plan](plans/2026-05-22-qbert-slick-sam-feet-origin.md), `Anchored`),
and the FSN `filesys` towers (2026-06-12, runtime template + scale). It is one
rule, not a physics quirk. See also the scale-mailbox note in
[level-design-troubleshooting.md](level-design-troubleshooting.md#b-runtime-xyz_scale-mailboxes-30403042--visual-only).

### Triangle size and scene scale

The engine's fixed-point normal calculation requires triangles to have enough area.
If smooth or detailed meshes produce triangles below the safe area, consider scaling
the entire scene up while preserving its geometry; scale the camera, room bounds and
scripted distances and speeds with it. Rebuild, measure exported triangle areas and
run the scene to verify framing and motion. Zero-area or otherwise invalid faces still
need repair. See [the small-triangle FAQ](level-design-troubleshooting.md#probably-have-a-polygon-which-is-too-small--sub-threshold-triangles-abort-the-level)
for the threshold and diagnostic details.

### Mesh face winding — Blender order in the engine (2026-10-16)

**The renderer has a software backface cull, ON by default** (`WF_CULL=0` opts out; the flip
landed 2026‑09‑21). A face is kept only if its normal points toward
where it is seen from — **outward/up** for exterior geometry (props, floors, treemap cells,
terrain), **inward** for interior geometry the player stands inside (rooms, a dome/skybox). A
wrong-way face **vanishes** under culling, and with culling off it is **lit from the wrong side**
(one-sided lighting), which reads as a flat, unshaded mass.

**The rule is Blender's rule.** The engine computes `(v1−v0)×(v2−v0)` from the
stored `FACE` order. The exporter and importer preserve Blender's loop order.
If `recalc_face_normals` / "Recalculate Outside" looks right in the Blender
viewport, it is right in the engine; the standard hand-written box list
`[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]` is an **exterior** box; a dome the
player stands inside gets `bmesh.ops.reverse_faces`. **Never compensate for
an engine/exporter hand difference in a level script**; there is no difference
now. Recalc **per
closed shell before merging** shells that share vertices, or the recalc flips faces at random.
A lone open quad has no "outside" for the recalc to find: wind it counter-clockwise as seen from
its visible side. Verify by A/B-ing `WF_CULL=0` against the default, not by whether a box survives
(a box keeps its inner faces either way). **Double-sided is the exception, not the default.** A solid model is single-sided with correct winding, which is what the culling expects and the cheapest way to draw it. Only a genuinely two-sided, thin, one-layer sheet seen from both sides (cloth and flags, crossed smoke cards, leaves, a matte or billboard) sets the material `DOUBLE_SIDED` flag, which exempts that material's faces from the backface cull. Author it in Blender as the material custom property `wf_double_sided` (the exporter, `wftools/wf_blender/export_level.py`, turns it into flag 8). If you reach for it on a solid, wind the model correctly instead. Current checked-in models were individually
reviewed and migrated for this convention; an external `.iff` created for the
old reversed engine hand needs offline conversion before use. Full rules and
the `WF_CULL` toggle: [level-design-troubleshooting.md → Mesh face normals & backface culling](level-design-troubleshooting.md#mesh-face-normals--backface-culling).
Hand-written `.iff` generators use the same Blender winding. Migration:
[2026-10-16 Blender normal convention](plans/2026-10-16-blender-normal-convention-engine-wide.md).

---

## Engine systems you wire from a level

### Opting into Watercolor

Set Watercolor on the Camera, mark broad material slots `WCOL` and restrained accents `WLIN`, and keep precise markings on `STND`. A single `@include watercolor.inc` in your registered settings actor adds live controls. The engine discovers the complete Watercolor sheet by key. Leave its four names and ranges intact. See the [shader checklist](howto/shaders.md#camera-styles-and-watercolor) and [Mirror Cove generator](../wflevels/walden_pond/generate.py). For diffuse Phong use lit Standard slots, smooth `wf_normal` corner vectors and `INDEXOF_PHONG` per actor. The switch has no effect on WCOL slots, even at zero Wash. See Mirror Cove for mutually exclusive material variants.


These are the runtime systems your level interacts with through OAD
fields, mailboxes, and Forth scripts. The patterns below are what the
existing levels (`mm_practice`, `qbert_practice`, `snowgoons`, the MM
reproduction) actually use.

### Lighting — every level needs Directional **and** Ambient

For lamps, glowing windows, fire and baked light, follow [Lighting a World Foundry scene](howto/lighting.md). Keep the base lights below for surfaces beyond the reach of any local source.

**Blender Point export.** Attach the Light OAD to a native Point. Native colour, energy divided by 4π and custom cutoff distance become the engine colour, intensity and range. Without custom distance the range is 7 world units. Check older generators that used a Point for ambient fill before rebuilding. Author Ambient explicitly. Use an exported object parent or the carrier’s **Linked light** reference for a moving source. A plain actor with a Light OAD can also declare Point and its values explicitly.

**Capacity.** The local pass has one primary slot and eight additional slots, separate from the base lights. The primary can use one actor’s bounding box for shadows. Select active fixtures in the level script when the scene contains more. See [lighting controls](reference/scripted-light-controls.md) for the mailbox targets.

**Lamps and shadows on any material.** A Light of type **Lamp** has a place, a beam and an optional strip shape, and lights ordinary, impasto and metal surfaces. Lights of type **Blocker** give it shadows from rings, discs, spheres and capsules. Neither works in the local pass above, where a Lamp is drawn as a sun. See [Lamps in a place](howto/lighting.md#lamps-in-a-place), and measure on the target device before turning one on by default.

WF's vertex shader (`wfsource/source/gfx/glpipeline/backend_modern.cc:124`) builds the per-vertex `v_lit` term as `u_ambient + Σ(N·L × light_color)`. **There is no implicit ambient term** — `u_ambient` comes from `Camera::SetAmbientColor`, which `wfsource/source/game/level.cc:1760` defaults to `Color::black`. The only way to raise it is to author an `Ambient`-type Light actor (`wfsource/source/game/light.hpi:67` is where that flows back to the camera).

If you author only Directional lights, any face whose normal isn't facing one of them gets `N·L ≈ 0` → `v_lit ≈ 0` → the face renders pure black, regardless of the actor's material color or texture. Flat-shaded cubes (qbert, SMB blocks) get away with this because their lit faces *are* fully lit and their shadowed faces are intentionally pure black. Curved-geometry actors (spheres, terrain meshes, anything smooth-shaded) and any sub-grazing single-directional setup (the moon's near-horizon sun) fall apart.

**Pattern: author both, in the Blender script:**

```python
# Directional — your "sun" / key light. Affects which surfaces get lit.
#
# Aim: `Light::Set` (wfsource/source/game/light.hpi) takes the direction as the
# actor's local +X axis, dir = Rz(C)·Ry(B)·Rx(A)·(1,0,0). Rotating +X *about* X
# does nothing, so altitude goes in B (the Y euler), NOT A:
#
#     Rz(C)·Ry(B)·(1,0,0) = (cos B·cos C, cos B·sin C, -sin B)
#
# CORRECTED 2026‑11‑21 (measured; docs/diagnostics/tide-harbour-spike-2026-11-21/):
# for the outward-wound geometry every level now has (the Blender normal convention,
# 2026‑10‑16), that vector is the direction the light TRAVELS, and a face is lit when
# its normal OPPOSES it. So
#
#     B = +radians(alt)   tilts the light DOWN: the sun is `alt` degrees above the horizon
#     C =  radians(az)    is the bearing the light travels toward
#
# A face with normal -y (toward a camera at -y) is lit when the light travels toward +y,
# so C = 90° (or anywhere around it) lights the faces a side-view camera sees.
# The earlier text of this section said `B = -alt`. That was measured on 2026‑09‑20,
# before the engine's face-normal hand was reversed on 2026‑10‑16, and it now leaves
# every face at the ambient term alone: with five settings of B and C, and four faces of
# known normal, tops, camera-facing fronts and left sides were lit exactly when they
# opposed (cos B·cos C, cos B·sin C, -sin B), and never otherwise. The cause is inferred
# from the dates, not shown. Levels relit before 2026‑10‑16, and `wf_light_aim()`, may
# still carry the old sign. Always verify with a capture: aim the wrong way and every
# visible face drops to exactly the ambient term (lit factor 0.50 for ambient 0.5).
#
# The older `(pi/2 - alt, 0, az)` recipe put altitude in A and produced an
# exactly horizontal beam; it only looked lit from above because of a
# since-fixed engine bug that leaked the light's *position* into its direction.
# See docs/plans/2026-09-20-engine-multi-directional-light-fix.md.
light = find_by_class('light')           # or create from scratch
light.name = 'Sun'
light.rotation_euler = (0.0,
                        math.radians(SUN_ALT_DEG),     # + tilts the light down (corrected 2026‑11‑21)
                        math.radians(SUN_AZ_DEG))
light['wf_lightType']  = 'Directional'
light['wf_lightRed']   = 1.0
light['wf_lightGreen'] = 1.0
light['wf_lightBlue']  = 1.0

# Ambient — the "fill" that prevents pure-black shadow sides. RGB ~0.4 grey
# is the studio-with-fill-light point: shadows still visible, but directional
# contrast preserved (lit side clearly brighter than shadow side).
ambient = light.copy()
ambient.data = light.data.copy() if light.data else None
scene.collection.objects.link(ambient)
ambient.name = 'AmbientLight'
ambient.location = (0.0, 0.0, 50.0)      # any spot inside the room
ambient['wf_lightType']  = 'Ambient'
ambient['wf_lightRed']   = 0.40
ambient['wf_lightGreen'] = 0.42
ambient['wf_lightBlue']  = 0.50
```

A room may hold up to **three** Directional Lights and Lamps together, plus **one** Ambient
(`RenderCamera::MAX_LIGHTS`, `wfsource/source/gfx/camera.hp:107`; the room loop in
`wfsource/source/game/level.cc`). A second Directional is the usual "fill from the
opposite quarter" trick — see `FillLight` in
`wflevels/condo_639_640/blender_create_condo.py` and its `wf_light_aim()` helper. Before
2026-09-20 an `AMBIENT_LIGHT`/`DIRECTIONAL_LIGHT` mix-up in `levelcon.h` made the 2nd
Directional actor die on `assert(ambientLightIndex < 1)`; if you hit that assert on an
old build, that is why.

`levcomp-rs` warns at build time if your level has no `Ambient`-type Light, plus warns on the STR/DATA mismatch shape (`STR "Ambient" + DATA 0`) that's an easy authoring slip. Don't ignore those warnings.

Picking the value: ~0.4 grey is a "clear-day outdoor / studio-with-fill" floor (shadow:lit ≈ 1:2.5). Slightly higher (0.5) reads as overcast; much higher (≥0.8) starts to make the directional light invisible; lower (0.15) is dim-crevice territory. Atmospheric moon levels can explicitly set 0 RGB for true black if dramatic shadow is the look you want — author it explicitly so a future reader knows the dark is intentional. That also suppresses the levcomp warning (the level *does* have an Ambient Light, just at zero) and documents the choice.

See `docs/level-design-troubleshooting.md` "Actor renders pure black despite light" for the troubleshooting flow.

### Backgrounds — the matte

A `matte` actor is the level's background. Its **Matte Type** says which kind:

| Matte Type | What it does | Fields |
|---|---|---|
| **Color** | Every frame clears to this colour. One per level: the exporter refuses a second. Without one, the frame clears to black | `Background Color`, `Model Type='None'` |
| **Mesh** | Draws its mesh round the camera, behind the world. Any number per level | `Distance`, `Visibility Mailbox`. The exporter fills in `Mesh Name` and `Model Type='Matte'` |
| **Image** | The older scrolling tile map | the tile and map fields |

A **Mesh matte** is how a level gets a sky dome:

- **The matte is the object.** Give the Blender object its mesh and set `wf_Matte Type` to `Mesh`; the exporter writes the mesh file and its `Mesh Name`, as for any actor. It is a file name and not an object reference because there is no second actor: the matte's own opacity and visibility apply to its own mesh. Mattes that share one Blender mesh share one file.
- **It is centred on the camera's eye.** It turns and tilts with the view but never gets nearer, so the camera cannot leave it. Build the mesh round its own origin, with the horizon at z = 0.
- **The world always draws over it.** It is drawn after the solid world and only where that left the screen empty, whatever its distance, so the GPU skips the covered sky. So its size matters only for the far clip and the fog: keep the radius under `Yon` and under the fog's start distance.
- **Distance sets the order between mattes**, farthest first; equal Distances keep level order. It does not move or scale the mesh.
- **It can fade.** Give the material `wf_opacity` just under 1 and write mailbox 3051 (`MATERIAL_OPACITY`); the mesh stays in the GPU cache while it fades.
- **What it costs.** On a Chromecast HD, Cloudgate Gompa runs at 27 fps at dusk (three layers, two of them fading) and 29 by day (one layer). Hide each layer that is not needed with its `Visibility Mailbox`. An ordinary translucent mesh in the same place took dusk to 11 fps ([measurements](plans/2026-12-16-mesh-mattes.md#verification)).
- **Make it `wf_prelit`** so the scene's lights leave its colours alone, and turn its faces inwards.

The worked example is the Baseline level's sky: three domes (Night, Day, Warm) driven by the clock or by a Time of day setting, with textures of 18 pixels each. See [its README](../wflevels/baseline/README.md#the-sky), and `add_sky` in [`generate.py`](../wflevels/baseline/generate.py). For a painted panorama use [`sky_dome.py`](../wflevels/clock_common/sky_dome.py) and the [day, night and sky HOWTO](howto/cuckoo-clock-village/day-night-and-sky.md).

**Very small textures: keep u and v inside the texture.** The engine turns a coordinate into the whole part of `u × (width − 1)` and the filter blends the pixels that meet at that corner. Corner 0 blends in whatever lies beside the texture in the atlas, and a triangle with u (or v) = 1 at all three corners is wrapped to 0. On a large texture neither shows; on a tiny one the whole surface changes colour. Use corners 1 to width − 2: at least 3 pixels across, and n + 2 down for n colours.

### Composing actors — sensors + visuals (reach for this *before* a new class)

WF game objects are usually **compositions of small, single-purpose primitive actors**, not
bespoke classes. A whole category of actors are **sensors / references designed to pair with
another object**: they detect something and write a mailbox, or they act on a *referenced*
object. **Before** you write a new `EActorKind` (see [Creating a new OAD class](#creating-a-new-oad-actor-class))
— or overload an existing class to get "scriptable + collidable" — check whether a composition
of existing primitives already does the job. It almost always does, and it keeps each actor
single-purpose.

**The workhorse trigger volume — `ActBox`.** An invisible activation volume (`Model Type =
None`). When an actor passes its `Activated By Actor` filter and overlaps its bounding volume,
it writes a configurable value to a configurable mailbox (its `MailBox` / `MailBoxValue`
fields), with a separate exit value (`ClearOnExit` / `Mailbox Exit Value`) and an optional
directional `FieldFX` (wind/conveyor). It is the canonical *"when the player reaches **here**,
fire **this** mailbox"* primitive — you place it **at** the thing it guards, so the placement
*is* the trigger region. (`ActBoxOR` is the sibling that activates a referenced **Object**,
e.g. a CamShot — used for camera-zone switches.)

**Using a volume as placement data.** In [Crabs](../wflevels/crabs/README.md#placement),
the level generator reads tagged ActBox and ActBoxOR meshes from a separate
[Blender scene](../wflevels/crabs/placement.blend). It compiles their world
bounds into placement constraints and a guide mesh. The source volumes stay
in the authoring file. This is a level-specific export step. For a gameplay
trigger, export the actor with its activation fields as described above.

> **ActBox fires under Jolt.** Its overlap test is `Activation::Activated()`
> ([`activate.cc`](../wfsource/source/physics/activate.cc)) → `PhysicalAttributes::CheckCollision`
> — a pure AABB test on position + bbox, **independent** of the legacy collision-event pipeline
> that is dead under Jolt. The player is in `ROOM_OBJECT_LIST_COLLIDE` (`Actor::CanCollide` =
> `collisionTable[kind] && Mass>0`) and its `PhysicalAttributes` are synced from Jolt each frame
> *before* `ActBox::update()` runs, so the trigger works. (Contrast the per-actor `COLLIDER_IDX`
> mailboxes, which *did* need explicit Jolt-contact-listener wiring — see the
> [troubleshooting guide](level-design-troubleshooting.md).)

**Worked example — flagpole ends the level.** A flagpole is *not* a class; compose it:

- the pole + flag are a plain **`statplat`** (just the art);
- drop an **`ActBox`** volume on the flagpole with `Activated By Actor = Player`,
  `MailBox = 1905` (`INDEXOF_END_OF_LEVEL`, [`mailbox.inc:151`](../wfsource/source/mailbox/mailbox.inc)),
  `MailBoxValue = 1`.

Mario walks into the volume → the ActBox writes `1` to `END_OF_LEVEL` → the level unloads
([`level.cc`](../wfsource/source/game/level.cc) `EMAILBOX_END_OF_LEVEL` → `_done`). No script,
no coordinate, no class.

**Anti-patterns this replaces**

- ❌ **Position threshold baked into a script** — e.g. the player's script doing
  `INDEXOF_X_POS read-mailbox 63 > if … END_OF_LEVEL …`. The author has to read the goal's
  coordinate off the level and transcribe it into *another* actor's script; it silently breaks
  the moment the goal moves, and it couples the player to the goal's placement. There's no clean
  way for the author to "know" that number. Use a trigger volume **co-located** with the goal.
- ❌ **Overloading a class to get capabilities** — e.g. making the flagpole a `generator` just
  because `generator` is the only anchored + collidable + **scriptable** class (`statplat`
  forbids scripts — `actor.cc:764`). That's the actor-kind-vs-capability smell. Compose a sensor
  (`ActBox`) next to the dumb visual instead.

**Catalog of composable primitives (all LIVE today)** — sensors/references you wire to other
objects:

| Primitive | Pairs with | Does |
|-----------|-----------|------|
| `ActBox` | a mailbox | overlap → write `MailBox = MailBoxValue` (+ exit value, + `FieldFX` push) |
| `ActBoxOR` | an Object (CamShot) | overlap → activate the referenced object (camera zones) |
| `Warp` | a `Target` | overlap → teleport the entering actor to the Target's position (← SMB pipes) |
| `Generator` | an actor object with `Template Object = 1` | on activation, spawn its `Object To Throw` using that actor's actual type (← `?`-block coins) |
| `Destroyer` | activation | remove objects on trigger |
| `Spike` | contact | apply a `Health Modifier` to whoever touches it (← hazards) |
| `Shield` | the Player | follows + absorbs hits (← power-ups) |
| `Shadow` | a template Object | casts that object's drop-shadow onto the floor |
| `Platform` | a path | moving / path-following surface |
| `Target` / `CamShot` / `Director` | referenced by others | position markers, camera shots, mailbox orchestration |

The shared `activate.inc` block — `Activated By Actor` = *any* / *specific-actor* / *class* /
*list* — is the filter that makes every trigger-style primitive selective.

**Dead stubs — do not author against these** (they have an `.oas` but no backing C++ class and
aren't registered as a kind): `Pole`, `Meter`, `Movie`. Each would need engine work first.

#### Full actor-class inventory (reference)

The authoritative list of what actually instantiates at runtime is the factory in
[`objects.c`](../wfsource/source/oas/objects.c) (dispatch on `EActorKind`) + the registration in
[`objects.lc`](../wfsource/source/oas/objects.lc). As of the 2026-05-25 survey:

**Live actor classes** (you can place/compose these):

| Class | Role |
|-------|------|
| `Player` | the playable character (Ground/Air handlers, jump) |
| `Enemy` | damage-dealing NPC |
| `StatPlat` | static platform / scenery — **scripts forbidden** (`actor.cc:764` asserts) |
| `Platform` | movable / path-following surface (C++ minimal; motion via OAS movement block) |
| `Generator` | spawns its `Object To Throw` actor on activation; the actor can be any type marked `Template Object = 1` |
| `Gold` | collectible coin *(template-only — spawned, not placed directly)* |
| `Dir` | FSN directory tower *(template-only — height ∝ √file-count in subdir)* |
| `File` | FSN file box *(template-only — height ∝ √file-size / 50)* |
| `Shield` | player invulnerability/power-up, follows the player *(template-only)* |
| `Missile` | projectile *(template-only)* |
| `Explode` | explosion effect *(template-only)* |
| `Spike` | applies a `Health Modifier` to whoever contacts it |
| `Warp` | teleports the entering actor to a referenced `Target` |
| `Destroyer` | removes objects on activation |
| `ActBox` | activation-volume trigger — writes `MailBox=MailBoxValue` on filtered overlap |
| `ActBoxOR` | activation volume that activates a referenced Object (camera zones) |
| `Target` | position marker (referenced by `Warp`/`CamShot`/`Director`) |
| `CamShot` | camera shot / keyframe (Track/Target toggles) |
| `Camera` | camera control actor |
| `Director` | orchestration; runs *after* the main loop each tick |
| `Light` | light source (directional, ambient, point or lamp), or a shadow blocker |
| `Matte` | the background: a fill colour (e.g. SMB sky colour) or a [sky mesh](#backgrounds--the-matte) |
| `LevelObj` | level-wide object (mailbox count, etc.) |
| `Shadow` | drop-shadow caster for a referenced template |
| `Tool` | held item / weapon |

**Component / data-only** (the `.oas` exists only to generate a `.ht` struct; *not* an
instantiable actor): `actor`(`.inc`), `common`, `movebloc`, `mesh`, `activate`, `toolset`,
`shadowp`, `handle`, plus the legacy/marker types `alias`, `dir`, `file`, `font`, `init`,
`template`, `disabled`, `test`.

**Dead stubs** (no C++ class, not registered): `Pole`, `Meter`, `Movie`.

### Scripting System

#### Per-frame player script (basic pattern)

Forwards raw joystick to the input mailbox:

```forth
\\ wf
INDEXOF_HARDWARE_JOYSTICK1_RAW read-mailbox INDEXOF_INPUT write-mailbox
```

For an isometric camera where screen-up ≠ world-N, use a bit-rotation word instead (see
"Camera-relative input" below). For complex per-tick behaviour (state machines,
hop arcs, AI), see `qbert_practice/blender_create_qbert.py` for the canonical multi-tick
state-machine pattern in Forth.

#### Available Forth words (zForth vocabulary)

The actor `{Script}` field runs in zForth with a vocabulary already loaded — **you don't need to define
these, and new scripts should use them directly** rather than inlining the old workarounds:

- **Stack:** `dup drop swap over rot -rot nip tuck ?dup 2dup 2drop 2swap pick`
- **Arithmetic:** `+ - * / 1+ 1- negate abs min max mod` (`%` is the native alias for `mod`)
- **Compare** *(true = `-1`, like standard Forth):* `= <> < > <= >= 0= 0< 0> 0<> not`
- **Bitwise:** `&` (= `and`), `|` (= `or`) — **not** `and`/`or`, which abort at runtime (`ZF_ABORT_NOT_A_WORD`)
- **Memory:** `@ ! +! , here`
- **Control flow:** `if … else … then` (`fi` = `then`), `begin … until`, `begin … again`, `limit start do … loop` (or `loop+`), loop indices `i` `j`
- **WF bridge:** `read-mailbox ( idx -- val )`, `write-mailbox ( val idx -- )`, `write-actor-mailbox ( val idx actor -- )`
- **Actor indices from names:** never type an actor number into a script. Write `{{actor:NAME}}` (in a generator, `actor_ref('NAME')` from `wftools/wf_blender/actor_refs.py`) and `wf.export_level` replaces it with NAME's index in the order it writes the `.lev`, refusing the export if no object has that name. Hardcoded numbers went stale in Q\*bert the moment an object was created earlier ([plan](plans/2026-11-14-qbert-blender-pipeline-repair.md)).
- **Constants:** every `INDEXOF_*` mailbox name is pre-defined.

> **New as of 2026-06-02:** `0= 0< 0> negate abs min max ?dup nip tuck -rot 2dup 2drop 2swap +! mod`
> were added to `kCoreBootstrap` (`engine/stubs/scripting_zforth.cc`). Older scripts that inline
> equivalents — `over over` (→ `2dup`), `swap drop` (→ `nip`), `0 =` (→ `0=`) — still work, but reach for
> the words. (The cam-remap example below predates this and still uses `swap drop`; `nip` is equivalent.)

> **Cells are float**, so `/` is floating-point division. For an integer remainder use `mod` (or `%`),
> which truncate via zForth's native `%` primitive (and abort on divide-by-zero). Do **not** write
> `over over / * -` for mod — it cannot truncate under float division and silently returns garbage.

**Branching on a mailbox value** — three patterns; pick by whether you need the value after the test:
```forth
( 1. value not needed — direct: if consumes it )
INDEXOF_TRIGGER read-mailbox if  ...  then

( 2. value needed on true branch only — ?dup: copies non-zero, leaves 0 unchanged )
INDEXOF_CAM read-mailbox ?dup if INDEXOF_CAMSHOT write-mailbox then

( 3. value needed on both branches — dup 0= to test without consuming )
INDEXOF_DIST read-mailbox dup 0= if drop 0 else  ... use value ...  then
```
`0 <>` before `if` is unnecessary for branching — `if` treats any non-zero value as true. Only use
`0 <>` (or `0=`) when you need the normalized `-1`/`0` boolean itself on the stack.

Full catalogue + rename gotchas (`&`/`|`/`<0`/`%`) and compile-mode rules for `if/then` live in
[`docs/scripting-languages.md`](scripting-languages.md#L37).

#### PILOT in-level scripts

PILOT is a scripting language option alongside Forth/Lua/Wren/JS/Wasm (engine `kDispatch`
slot 6). Full grammar: [`docs/pilot-language.md`](pilot-language.md). To author a PILOT
`{Script}` on an actor, set its `wf_Script` custom property to a program whose **first
non-blank line is the `R:pilot` sigil**:

```pilot
R:pilot
C:mb(GOLD) = 1234
*top
C:mb(GOLD) = mb(GOLD) + 1
PA:0.1
J:*top
```

How routing works (no OAD field needed): the engine still dispatches per-actor scripts with
the hardcoded Forth language id (`actor.cc`), but `ScriptRouter::RunScript`
**content-sniffs** the source — a leading `R:pilot` re-routes to the PILOT engine
(Forth's own `\ wf` sigil never matches). Unlike Forth (which re-runs the whole script
every frame), **PILOT is a frame-resumable state machine**: the per-actor program counter
persists across frames, and blocking verbs (`A:`, `PA:`, `WM:`) suspend until satisfied —
loop explicitly with `J:*top`. `mb(IDX)` reads/writes the actor's mailbox; mailbox names are
available prefix-free (`GOLD`, `X_POS`, …). Angles are revolutions; `PA:`/`WT:` are seconds
(LevelClock). Worked end-to-end example: [`wflevels/pilot_demo/blender_create_pilot_demo.py`](../wflevels/pilot_demo/blender_create_pilot_demo.py),
verified by [`tests/pilot/in_level_demo.pilot`](../tests/pilot/in_level_demo.pilot).

#### Camera-relative input (SW iso pattern)

The WF `MarbleHandler` applies button bits as world-axis impulses:
`EJ_BUTTONF_UP` → world +Y (North), `EJ_BUTTONF_RIGHT` → world +X (East),
etc. Arrow keys map to these bits via `INDEXOF_HARDWARE_JOYSTICK1_RAW`.

For an SW isometric camera (offset −6,−8,+10 looking NE), screen-up =
world NE and screen-right = world SE. The player expects pressing Up to move
the ball "up the screen" (NE), not world-North. The fix is to rotate the
four direction bits 45° CW in a Forth word before writing to `INDEXOF_INPUT`:

```forth
\ zForth — use & and | for bitwise ops, NOT "and"/"or"
: cam-remap  0
  over 0x0800 & if 0x2800 | then    \ UP    → UP|RIGHT  (0x0800|0x2000) = NE
  over 0x1000 & if 0x5000 | then    \ DOWN  → DOWN|LEFT (0x1000|0x4000) = SW
  over 0x2000 & if 0x3000 | then    \ RIGHT → DOWN|RIGHT(0x1000|0x2000) = SE
  over 0x4000 & if 0x4800 | then    \ LEFT  → UP|LEFT  (0x0800|0x4000) = NW
  swap drop ;

INDEXOF_HARDWARE_JOYSTICK1_RAW read-mailbox cam-remap INDEXOF_INPUT write-mailbox
```

Diagonal combos cancel correctly: pressing Up+Right produces
NE+SE = (UP|RIGHT)|(DOWN|RIGHT) — the NE and SE verticals cancel leaving pure
East. No special diagonal handling is needed.

**Bit values** (from `wfsource/source/hal/sjoystic.h`):

| Bit symbol | Value |
|---|---|
| `EJ_BUTTONF_UP` | `0x0800` |
| `EJ_BUTTONF_DOWN` | `0x1000` |
| `EJ_BUTTONF_RIGHT` | `0x2000` |
| `EJ_BUTTONF_LEFT` | `0x4000` |

**zForth operator note:** zForth does NOT have `and` or `or` as named words.
Use the primitive symbols `&` (bitwise AND) and `|` (bitwise OR).
Using `and`/`or` compiles silently into a ZF_ABORT_NOT_A_WORD error (code 7)
that prints `zforth compile error 7 (defs): : cam-remap ...` at runtime —
the word is simply not executed every tick, leaving `INDEXOF_INPUT` at 0.

#### Definitions compile once; only the text after the last `;` runs every tick

The zForth host splits a script at its **last** `;` token (comments and strings skipped;
[`engine/stubs/forth_source.hp`](../engine/stubs/forth_source.hp)): everything up to it is evaluated
**once**, at load, and only the text after it is wrapped into the per-tick word. So a call placed
*between* two definitions runs once at load and never again. When a script is assembled from
parts (a library, a generated constants header, a level's own words), put every definition first
and every per-tick call last. `clownfish.py`'s `player_script` / `director_script` take the
level's words as `defs=` for exactly this reason (aquarium, 2026‑09‑30).

#### Clamps against a written limit need a tolerance (16.16 fixed point)

Position mailboxes are 16.16 fixed point, so `X_POS` written as a float limit reads back up to
one LSB beyond it. A clamp of the form "if `Z_POS` < `ZMIN` then `ZSPEED` := 0, `Z_POS` := `ZMIN`"
then fires on **every** tick at its own limit and zeroes the speed the script wrote a moment
earlier, so the actor can never leave the limit (the aquarium fish was stuck on its floor clamp
this way). Compare against the limit ± 1 mm and write the exact limit.

#### Mailbox scope rules

For level and actor mailboxes, ask two questions. **Whose value is it?** Global values are shared across the level. Local values belong to one actor. **Who defines its meaning?** The engine implements system mailboxes. Scripts assign meaning to user storage. An actor mailbox can therefore be a system mailbox. For example, each Point has its own `POINT_POWER` at 3052.

| Range | Name | Scope | Notes |
|---|---|---|---|
| 0–1 | `EMAILBOX_FALSE` / `EMAILBOX_TRUE` | Global, read-only | Set by engine at level load; write attempts are silently dropped (assert in debug builds). Use mb[1] as a "always-true" visibility mailbox. |
| 2–1900 | Global user | **Shared across all actors** | Director, player, cube actors, etc. all read/write the same cells. `GLOBAL_USER_MAX` is 1900, inclusive (raised from 999 on 2026‑05‑09; [`mailbox.inc`](../wfsource/source/mailbox/mailbox.inc)). Q✱bert's cube-state mailboxes (200–227) and round counter (425) live here, as do the Minute Machine's scratch cells (600–699). A script may also use any of them as another actor's `wf_Visibility Mailbox`: write 1 or 0 and the actor is drawn or not (the tide spike used 700–716). |
| 1901–1939 | Global system | Global, side-effects | `GLOBAL_SYSTEM_START` is 1901 and `GLOBAL_SYSTEM_MAX` 1940, exclusive ([`mailbox.inc`](../wfsource/source/mailbox/mailbox.inc)); this table said 1000–1999 until 2026‑11‑21. `INDEXOF_CAMSHOT` = **1921** writes the active camera. **It is NOT 1021**: an ActBoxOR/script that writes the wrong slot silently fails to switch the camera. 1922 to 1926 are read-only: `WALL_HOUR`, `WALL_MINUTE`, `WALL_SECOND`, `WALL_DAY` (whole days since 2000‑01‑01) and `WALL_UTC_OFFSET` (minutes), see [command-line-switches.md](command-line-switches.md). 1927 to 1934 are read-only too, the screen's shape (added 2026‑11‑22, [plan](plans/2026-11-22-display-mailboxes.md)): `DISPLAY_ASPECT` (the projection's width over height, 1.778 on a 16:9 television), `DISPLAY_VFOV` (degrees), `DISPLAY_WIDTH` and `DISPLAY_HEIGHT` (the surface, pixels) and `DISPLAY_VIEW_X`, `_Y`, `_WIDTH`, `_HEIGHT` (the rectangle actually drawn, which a maximum aspect pillarboxes). They are the view the projection uses ([`authored_view.hp`](../wfsource/source/gfx/authored_view.hp)), written at the start of a level and when the surface changes size or the view settings change, **not** every frame, so a script may read them each frame for free and a rotated phone or resized window moves whatever it lays out within one frame. Lay out against the screen with `d tan(DISPLAY_VFOV / 2) × DISPLAY_ASPECT`, the half-width of the view at distance `d` (Tide Harbour's river panel does). 1935 and 1936 are read-only screensaver rotation values (`ROTATION_SECONDS`, `ROTATION_ELAPSED`); 1937 and 1938 are the camera's fog distances, read/write (`FOG_NEAR`, `FOG_FAR`). 1939 scales scene emission (`SCENE_EMISSION`). |
| 2000–2099 | Local user | Per-actor | Allocate the required cells with **Number Of Local Mailboxes** on the actor. Local system controls need no user cells. |
| 3000–3056 | Local system | Per-actor, side-effects | **`INDEXOF_X_POS` = 3009, `INDEXOF_Y_POS` = 3010, `INDEXOF_Z_POS` = 3011.** Position writes move the selected actor. With ordinary `write-mailbox` this is the caller. The top of the range holds scale (3040–3042), collision (3044–3047), light colour (3048–3050) and material opacity (3051). [Local lighting controls](reference/scripted-light-controls.md) occupy 3052–3056. |
| 4000–4099 | Scratch | Per-script-call | Temporary storage within a single script execution. |

**Choosing the target in zForth**

| Word | Stack effect | Context |
|---|---|---|
| `read-mailbox` | `( id -- value )` | Current actor for local IDs, shared level for global IDs |
| `write-mailbox` | `( value id -- )` | Same lookup as the ordinary read |
| `read-actor-mailbox` | `( id actor_index -- value )` | Start lookup on the specified actor |
| `write-actor-mailbox` | `( value id actor_index -- )` | Start lookup on the specified actor |

The [zForth implementation](../engine/stubs/scripting_zforth.cc) selects the actor context. The [actor mailbox handler](../wfsource/source/game/actor.cc) handles local system IDs. Global system IDs reach the [level handler](../wfsource/source/game/mailbox.cc). Passing an actor index does not create a private copy of a global value.

**Direct movement from the director.** Here `player` is a word that pushes the target actor’s index. A generator can also emit that numeric index directly.

```forth
0 INDEXOF_X_POS player write-actor-mailbox
6 INDEXOF_Y_POS player write-actor-mailbox
15 INDEXOF_Z_POS player write-actor-mailbox
```

In the same director script, `0 INDEXOF_X_POS write-mailbox` changes the director’s own X position. To read the player’s X position, use `INDEXOF_X_POS player read-actor-mailbox`. The [light controls reference](reference/scripted-light-controls.md) shows the same pattern with two lights sharing a mailbox ID.

**Optional signal for a player-controlled respawn.** Use a shared request when the player script should decide when to reposition itself or reset other state. Reserve a free global user cell for the request. This example uses 426.

```forth
\ Director script: set a signal in the shared global range
1 426 write-mailbox   ( 426 = RESPAWN_REQUESTED )

\ Player script: handle the signal in player context
426 read-mailbox 1 = if
  0 INDEXOF_X_POS write-mailbox   ( these now move the player )
  6 INDEXOF_Y_POS write-mailbox
  15 INDEXOF_Z_POS write-mailbox
  0 426 write-mailbox             ( clear signal )
then
```

**Visibility mailbox (`wf_Visibility Mailbox`):**

Most gameplay actors (platform, statplat) default to `VisibilityMailbox = 1` (reads mb[1] = always 1 = always visible). Infrastructure actors (target, camshot, light, actboxor) default to `VisibilityMailbox = 0` (reads mb[0] = always 0 = always invisible). Cube variant actors use custom mailbox slots (300–383 in `qbert_practice`) so the director can switch which variant renders. To hide an actor from a script, assign a writable visibility cell when authoring it and write zero to that cell. Mailbox 1 is always true.

#### Director / ActBoxOR pattern

- **Director script** (per frame): reads mailboxes 98/99/100 and writes to `$INDEXOF_CAMSHOT`.
  These mailboxes are set by ActBoxOR trigger zones.
- **ActBoxOR objects**: write a named object's index to a mailbox when the Player enters
  their trigger volume. In snowgoons, one ActBoxOR writes `CamShot01`'s index to mailbox 1921 (`INDEXOF_CAMSHOT`)
  (`EMAILBOX_CAMSHOT`) when the Player enters.
- **Script dispatch**: `engine/stubs/scripting_stub.cc` (`ScriptRouter`) routes each
  script to the compiled-in engine by sigil or language id; despite the file name it is
  not a no-op stub. Tcl is gone.

#### Per-tick execution order (and why signal chains pick up a 1-tick lag)

There is **no priority/phase/dependency mechanism for actor scripts.** Execution order per tick is:

1. **Main update loop** ([`level.cc:1537`](../wfsource/source/game/level.cc) — `UpdatePhysics(...)`) — iterates every active actor in **actor-index order** (= the order the `.lev` file lists them = the order the Blender exporter wrote them = the creation order in the `blender_create_*.py` script). For each actor: physics step, then `Actor::update()` runs the actor's MovementHandler, then `EvalScript()` runs its Forth script.
2. **`updateRoomContents()`** (room-membership housekeeping).
3. **Director runs last, alone** ([`level.cc:1545`](../wfsource/source/game/level.cc)) — hardcoded special case prefixed by the comment *"FIX - manually update director until we get priorities working in updates"*. The Director update is not part of the main loop; it gets its own slot after everything else.

**What this means for cross-actor signal mailbox chains** — the pattern of `actor A writes global → actor B reads, computes, writes another global → actor C reads, applies on self`:

- A producer that runs in the main loop will see its writes consumed by the Director on the **same** tick (Director runs after the main loop completes).
- A consumer that runs in the main loop will see the Director's writes only on the **next** tick (the Director hasn't run yet when the consumer fires in the main loop).
- **Net result:** any signal chain that crosses through the Director and back into a main-loop actor accumulates exactly **one tick of lag** at the final consumer. At 60 Hz that's 16 ms — invisible for camera positioning, score updates, colour pulses; potentially relevant for input-driven physics if you're stacking multiple chains.

**Direct writes and timing.** `write-actor-mailbox` calls the target’s mailbox handler immediately. A later read can observe the updated value in the same tick. A script that already ran must wait until its next update to react. A renderer reading point power after the director runs can use the new value without waiting for a light script.

**Controlling actor-index order within the main loop** — actors run in the order the Blender script creates them. To get producer-before-consumer ordering inside one tick, create the producer actor first in the `blender_create_*.py` script. If you're not sure, dump actor indices with `--debug-print-actors` (see [§ `--debug-print-actors`](#--debug-print-actors-debug-builds-only) below) and read off the load-order column. Note that this only gates intra-main-loop chains; it can't shorten chains that cross through the Director.

**There is no way to declare a dependency like "run my script after actor X's script."** The closest workaround is to add the dependent logic to the Director's script (so it runs after every main-loop actor). Past that, you accept the 1-tick lag or restructure the chain. A real priority/phase mechanism is the right long-term fix; tracked in `TODO.md` § `Scripting` as "Finish 'priorities working in updates'".

#### Level Selection Without Scripts

`_desiredLevelNum` in `WFGame` must not be negative when `assert(_desiredLevelNum >= 0)`
runs. It starts at 0 (the first level in the TOC). The shell script normally writes
`EMAILBOX_LEVEL_TO_RUN` to choose a level, a `-l` level override replaces that choice, and a
negative value (written by the menu shell) opens the level menu ([`game.cc`](../wfsource/source/game/game.cc)).

### Camera System

#### Screen drift for fixed views

Use [screen drift](plans/2026-12-23-screensaver-drift.html) when the camera must stay on one sightline but bright details should move across the display. A reflected dial is one example. The renderer shifts and magnifies the projection after the camera shot is selected. The eye, depth, wall clock and director stay unchanged. The FPS counter moves inside its own margin. Menus and other screen-space overlays keep their positions.

1. Append `@include screensaver_drift.inc` after the existing sheets and before `TYPEFOOTER` in the [level settings holder](../wfsource/source/oas/waldensettings.oas). Regenerate its header and OAD, recook the level and refresh the packaged settings. The renderer reads the three live fields directly. Levels without the include start with drift disabled.
2. Test **Screen drift** with **Off**, **Pan**, **Zoom** and **Pan + zoom**. **Drift amount** sets travel and crop together. Zero restores the authored framing. **Drift speed** changes only the drift rate. Any movement in the authored shot still applies.
3. At full strength, keep essential content at least 11% inside each edge of the original frame. Check the extremes on each supported aspect ratio. Compare with **Off** for pixel-aligned captures.

For Blender, use vertical sensor fit and square pixels. Call [`key_lens(lens, focal_length, aspect, frame, seconds, **options)`](../wflevels/screensaver_drift.py) on the preview camera data. Pass the original focal length on every call and use width divided by height for the aspect ratio. [Mirror Cove](../wflevels/walden_pond/README.md#review-mirror-cove-in-blender) compresses ten minutes into ten seconds for review.

#### Camera State Machine

- **DelayCameraHandler**: waits up to 5 frames for `EMAILBOX_CAMSHOT > 0` then transitions.
  Assertion at `movecam.cc:895` fires if nobody writes a valid CamShot index within 5 frames.
- **BungeeCameraHandler** (levels with the wrapper's bungeecam flag): reads `EMAILBOX_CAMSHOT`
  every frame and never clears it — the last index written stays active; springs the physics
  camera toward the shot pose and climbs on bbox contact (see below).
- **NormalCameraHandler** (flag off): validates the shot index, hands shot changes to
  `PanCameraHandler`, and **clears the mailbox after every tick** — an ActBoxOR must re-write it
  each frame or the handler asserts "found no ActBoxOR".

#### CamShot — what `Rotation`, `Position X/Y/Z`, `Follow` and `Target` actually do (verified 2026-09-19)

`SetCameraParametersFromShot` ([`movecam.cc:276-429`](../wfsource/source/game/movecam.cc)) computes
the desired camera pose from the active CamShot every tick. In world space:

```
position (per axis)  = PositionX/Y/Z == Relative ? (camshot − Follow) + TrackObject : camshot
direction            = Target − camshot                      (never involves Follow or TrackObject)
up                   = +Z                                    (Roll is dead code)
Rotation == Track    → position offset, direction and up are all rotated by TrackObject's
                       heading (C only) before TrackObject is added
```

**Correction (2026‑09‑30, aquarium Phase 0): in bungee-cam levels the aim is different.**
`BungeeCameraHandler::update` ([`movecam.cc`](../wfsource/source/game/movecam.cc) ≈ line 1048) re-aims after
the spring step as `direction = (Target − Follow + TrackObject) − camera`, so `Track Object` *does* steer a bungee
camera. Every shipped level with `'FLAG' 1l 1l` in its standalone wrapper (snowgoons, the moon, the condo, …) is in
bungee mode. The formula block above is the normal-mode (`NormalCameraHandler`) behaviour. A camera meant to be
parked on a fixed point in a bungee level needs `Follow = Target = Track Object` = the look point; with
`Track Object = Player` it aims at the player (the aquarium test card, whose player sat behind the camera, rendered
pure black until this was fixed — [plan](plans/2026-09-30-aquarium-level.md#phase-0-verdict)).

So **`Fixed` does not park the camera** — it only means "don't turn with the tracked object's
heading". The two rigs in use:

| Rig | Toggles | Objects | Effect |
|---|---|---|---|
| Doll-house follow (condo `cs_dollhouse`) | `Relative` ×3, `Fixed` | `Follow = CamTarget` at the origin, `Target = LookAt` at (0, 0, 0.9), `Track Object = Player` | camera = player + camshot offset; aim = `LookAt − camshot` — a fixed world-axis offset that follows the player without spinning with the doom-stick heading |
| Vista / parked (moon `cs_chase`, `cs_earth`) | `Absolute` ×3, `Fixed` | `Follow = Target = CamTarget` at the look point | camera at the camshot's own point, aimed at the look point in normal mode; in bungee mode (the moon's wrapper) it aims at `Track Object` (`cs_chase` tracks `Player`) — see the correction above |
| Third person that turns with the player | `Relative` ×3, `Track` | as doll-house | the offset swings behind the player as they turn |

Rules that fall out of the formulas:

- Author `camshot` and `Target` **relative to `Follow`** when `Relative` — with `Follow` at the
  origin the camshot's position *is* the offset and `Target` is the aim offset. If you lift a
  level (the condo moves everything up 15.75 m) lift camshot, `Follow` and `Target` together;
  their differences are what matter.
- `Target` and `Follow` are `ObjRef`s the exporter resolves **by object name** — rename the
  object *and* the property, and check the exported `.lev` (`{ 'STR' { 'NAME' "Target" } … }`):
  an unresolvable name makes levcomp write 0 and the engine stops, naming the shot and field
  (`RequireShotReference`, [`movecam.cc:246-262`](../wfsource/source/game/movecam.cc)).
- `FOV`, `Hither`, `Yon` are stored and even interpolated during pans but **never reach the
  renderer** — `CameraHandler::SetCamera` still carries the 2003 `#pragma message "write field
  of view, hither and yon code"` and `display.cc` projects with 1.0 m / 1000 m planes and a 60°
  vertical field of view (widened only to keep a level's authored aspect on a narrower screen,
  [`authored_view.hp`](../wfsource/source/gfx/authored_view.hp)).
  Don't tune them expecting a change.

**The camera is a physics body, and it climbs.** In bungee mode (below) the `Camera` actor is
sprung toward the desired position (`Elasticity`), and every tick its bbox overlaps any actor
with `Mass > 0` (`Actor::CanCollide`, [`actor.cc:1104`](../wfsource/source/game/actor.cc)) it
stops seeking Z and adds `Climb Rate` upward until |Δz| exceeds the camera-to-target range
([`movecam.cc:1012-1037`](../wfsource/source/game/movecam.cc)). The test is a **bbox** overlap,
not a mesh contact, so: a first-person camera placed inside a room sails up 10–30 m (the unit
shell's bbox is the whole room); a world-sized actor such as a sky dome must have `Mass 0` or
every camera "collides" with it forever; put POV cameras in free air *outside* every bbox
(the condo's balcony/window shots sit 1.5–1.8 m past the glass). If a shot is higher and steeper
than authored, this is why. The `Camera`'s own bbox is what overlaps, so a close shot can sit
nearer a Mass > 0 actor's reach if the `Camera` gets a small authored box: the aquarium gives it
±0.2 m so camshot B sits 0.55 m outside the glass, clear of the Mass‑1 fish at its front limit.
In bungee mode the 10-unit-per-frame slew clamp (below) never applies (`gBungeeCam`
short-circuits it). The spring sets the camera's velocity to remaining distance / (Δt ×
`Elasticity`) ([`movecam.cc:1023`](../wfsource/source/game/movecam.cc)), averaged with last tick's,
so it closes roughly 1/`Elasticity` of the gap per tick (10 % at the default 10). A shot switch
is a short flight, not a cut.

**Bungee vs normal mode** is a per-level flag: the standalone wrapper's `'FLAG' <doomstick>
<bungeecam>` ([`level.cc:715`](../wfsource/source/game/level.cc) → `gBungeeCam`). Normal mode
pans between shots (`PanCameraHandler`, `Pan Time In Seconds`) and **clears `INDEXOF_CAMSHOT`
after every tick**, so something must re-write it every tick — an `ActBoxOR` under the player —
or `NormalCameraHandler` asserts "found no ActBoxOR". Bungee mode **never clears it**: the
handler re-reads the mailbox each tick, the last index written wins, and a change cuts
immediately (the spring supplies the motion; no pan).

**Switching shots** = writing a CamShot's object index to `INDEXOF_CAMSHOT` (1921):

- At load the engine writes the **first CamShot in the level** ([`level.cc:327`](../wfsource/source/game/level.cc)),
  so no ActBoxOR is needed for a single-shot level in bungee mode.
- `ActBoxOR` (`wf_MovementClass` **17** — `actboxor.cc:67` asserts it and a `target` prototype
  carries 3; `Activated By = Actor`, `Activated By Actor = Player`, `MailBox`, `Object = <camshot
  name>`, an authored bbox) writes `Object`'s index to its mailbox **every tick the player
  overlaps it and never clears it**. Route through a Director script that forwards and zeroes:
  ```forth
  \ wf
  98 read-mailbox dup 0 <> if INDEXOF_CAMSHOT write-mailbox 0 98 write-mailbox else drop then
  99 read-mailbox dup 0 <> if INDEXOF_CAMSHOT write-mailbox 0 99 write-mailbox else drop then
  ```
  Zones may overlap; the mailbox forwarded **last** wins the tick. Zeroing after forwarding is
  what makes "leave the zone → previous shot" work in bungee mode.
- A Director or any actor script can write `INDEXOF_CAMSHOT` directly for cutscenes.

Pre-position the `Camera` actor at the opening shot's pose, or the spring flies it there from
wherever the scaffold left it (the condo starts it at `spawn + CAM_OFFSET`). These toggles are
`TYPEENTRYBOOLEANTOGGLE` enums; a `.lev` where their `DATA` and `STR` disagree is corrupt and
hard-fails on Blender import. Worked examples: `wflevels/condo_639_640/blender_create_condo.py`
§ 7–7b (doll-house + two zone-switched POV shots with scripted look targets) and
`wflevels/moon_site01/blender_create_moon.py` § 7 (vista + cutscene shots). Deeper dive:
[camera-system investigation](investigations/2026-04-29-camera-system.md).

#### Fog OAS fields — match your environment, don't inherit snowgoons'

The `camera` actor carries three fog fields ([`camera.oas`](../wfsource/source/oas/camera.oas)):
`FoggingColor`, `FoggingStartDistance`, `FoggingCompleteDistance`. The engine
reads them per-level at [`game/camera.cc:68-69`](../wfsource/source/game/camera.cc)
and calls the renderer's `SetFog`. The default values in the snowgoons scaffold
are `#888888` ramp 20 → 30 m — tuned for an Earth-atmosphere chase-cam view of
a small playable area; any pixel past 30 m fades to flat `#888888`.

When you `bpy.ops.wf.import_level(SNOWGOONS)` to inherit infrastructure, find
the `camera` actor and set the fog to match your *actual* setting:

| Setting              | `FoggingColor` | `FoggingStartDistance` | `FoggingCompleteDistance` |
|----------------------|---------------:|-----------------------:|--------------------------:|
| Vacuum (Moon/Mars)   |     `0x000000` |                  999.0 |                    1000.0 |
| Earth, hazy outdoor  |     `0x888888` |    half visible-extent |           visible-extent  |
| Indoor / arcade      |     `0x000000` |                  999.0 |                    1000.0 |
| Dust / haze planet   |   tint match   |                  ~50.0 |                    ~200.0 |

Far-clip is 1000 m ([`gfx/gl/display.cc:675`](../wfsource/source/gfx/gl/display.cc)),
so pushing `FoggingCompleteDistance` past 1000 m effectively disables fog. See
[`wflevels/moon_site01/blender_create_moon.py`](../wflevels/moon_site01/blender_create_moon.py)
for a vacuum template and [`level-design-troubleshooting.md`](level-design-troubleshooting.md#vista-camera-renders-flat-mid-grey-chase-camera-looks-fine--snowgoons-fog-inheritance)
for the failure mode this prevents.

#### EMAILBOX_CAMSHOT Bootstrap

> **Correction (2026-05-25, verified):** an earlier version of this section claimed
> "with scripting disabled, ActBoxOR trigger zones never fire." **That is wrong.**
> `ActBoxOR::update` ([actboxor.cc](../wfsource/source/game/actboxor.cc)) activates via a
> pure **C++ overlap test** (`Activation::Activated()`), *independent* of the script
> engine — exactly like `ActBox`. A fresh ActBoxOR fired and switched the camera with
> Tcl scripting disabled (the SMB pipe-warp `abor_coin`). What actually broke that switch
> the first time was writing the **wrong mailbox** (1021 vs the real `INDEXOF_CAMSHOT` =
> 1921), not a dead ActBoxOR. Verify capability claims against the code, not this doc.

There is still a one-time **bootstrap**: in `level.cc::constructObject`, when a
`CamShot_KIND` object is constructed and `EMAILBOX_CAMSHOT` is still 0, the engine writes
that CamShot's actor index. This seeds the *initial* shot (the first CamShot constructed)
so a level with a single camshot needs no ActBoxOR at all.

`BungeeCameraHandler::predictPosition()` originally cleared the mailbox after use (commented out around line 998);
that clear is suppressed here, so the mailbox **persists** at the last written value. A
single-camshot level therefore stays on the bootstrapped shot forever; a multi-camshot level
must have an in-room ActBoxOR (or the Director) overwrite `INDEXOF_CAMSHOT` to switch shots.

#### Per-frame camera slew clamp (10 units/frame, hardcoded)

`NormalCameraHandler::_update()` ([`movecam.cc:563-590`](../wfsource/source/game/movecam.cc)) applies a slew clamp to the final camera position vector every tick the active CamShot index is unchanged from last frame:

```cpp
#define XSLEW SCALAR_CONSTANT(10)
#define YSLEW SCALAR_CONSTANT(10)
#define ZSLEW SCALAR_CONSTANT(10)
…
destCam.position = LimitRelativeMovementMagnitude(
    destCam.position, cd.oldCameraPosition, Vector3(XSLEW, YSLEW, ZSLEW));
```

`LimitRelativeMovementMagnitude` is per-axis: each axis can move at most 10 units between consecutive frames. The clamp is applied **after** the per-axis Absolute/Relative mux (lines 294-308 in `SetCameraParametersFromShot`), so it constrains all three axes regardless of which mode each is in — an Absolute axis is just as clamped as a Relative one.

The original author left a comment beside the constants: *"I don't understand why they are necessary, since we specify the pan time in seconds in the OAD. So, I'm defining them as constants here just to get this code working. — Phil"*. Take this as licence to tune the numbers when a level design needs to.

**When it doesn't bite:**

- **Player-driven follow cameras.** The limit is per frame, not per second: Mario's `Max Ground Speed` of 32 (`wflevels/smb_w1_1/blender_create_smb.py:534`) is about 0.5 units per 60 Hz frame. SMB-style scroll, MM iso, and standard 3rd-person follow all stay well under budget.
- **First-frame handler activation.** Line 582 guards the clamp with `if(cd.idxOldCamShotActor)`, so the very first frame after `DelayCameraHandler` hands off (or after a CamShot switch) is exempt. A script can seed a fresh camera position with any delta on its first tick.
- **`gBungeeCam` global true.** Line 571 short-circuits the entire else-branch when set, skipping the slew. This is the existing knob for "I want the camera to teleport".

**When it does bite:**

- **Per-frame mailbox-driven camera moves** (e.g. a Director Forth script writing to a CamShot's `INDEXOF_X_POS` via `write-actor-mailbox` to drive scroll behaviour from script). The CamShot's authored position changes per tick, and the slew clamps the resulting camera delta. Fine if per-frame delta < 10; otherwise the camera lags visibly behind the script's intended position.
- **Cutscene-style jumps mid-level.** A Director that wants to snap the camera 50 units to set up a cutscene will see ~5 frames of slew-limited drift unless it flips `gBungeeCam` true or relies on a CamShot switch (which also resets the slew via the `idxOldCamShotActor != idxShot` else-branch that transitions to `PanCameraHandler`).

**Raising or removing the limit if a game design requires it:**

The slew limit is a 1996-vintage workaround, not a load-bearing invariant. Three routes to change it:

| Route | Mechanism | Trade-off |
|-------|-----------|-----------|
| **Edit C++ constants** | Bump `XSLEW`/`YSLEW`/`ZSLEW` at [`movecam.cc:567-569`](../wfsource/source/game/movecam.cc) | One-line engine edit. Affects every level. Easy, blunt instrument. |
| **Per-CamShot OAS field** | Add `Slew X/Y/Z` (or a single `Slew Max`) to [`camshot.oas`](../wfsource/source/oas/camshot.oas) and read them in `_update()` | Per-CamShot tunability. Currently gated by the "no new OAS fields pre-merge" rule until the first level ships ([`feedback_no_new_oas_fields_premerge`](../../.claude/projects/-home-will-WorldFoundry/memory/feedback_no_new_oas_fields_premerge.md)). |
| **Toggle `gBungeeCam`** | Set the existing `extern bool gBungeeCam` true (line 52); the slew else-branch is skipped entirely | No engine code change. Crude — bypasses slew globally, not per-axis. Use as runtime escape hatch. |

If a level design hits this clamp, prefer the C++-constant bump for one-off relief and reserve the OAS field for when per-CamShot tuning becomes a recurring need across multiple games.

For deeper camera investigation (per-axis Absolute/Relative, runtime switching via
`INDEXOF_CAMSHOT`, target tracking) see [docs/investigations/2026-04-29-camera-system.md](investigations/2026-04-29-camera-system.md).

### Physics-mobility actor authoring rules

Actors with `wf_Mobility = 'Physics'` are driven by [Jolt's `CharacterVirtual`](https://jrouwe.github.io/JoltPhysics/class_character_virtual.html) (set up in [`jolt_backend.cc:JoltCharacterCreate`](../wfsource/source/physics/jolt/jolt_backend.cc)). The first level to exercise this code path was SMB W1-1 (Mario, 2026-05-17); the diagnosis that produced these rules is in [`docs/investigations/2026-05-17-colspace-authoring.md`](investigations/2026-05-17-colspace-authoring.md).

**Three rules, all level-side:**

1. **Mesh-local feet at z=0** — the physics instance of the general [Mesh origin convention](#mesh-origin--base-lowest-vertex-at-local-z0). WF's convention is `actor.pos = feet/base position`; the Jolt character additionally settles with `actor.pos.z = ground_top_z`, so anything with mesh-local z < 0 ends up *inside* the ground. In a Blender script, after joining multi-primitive bodies, call `bpy.ops.object.transform_apply(location=True, ...)` so the joined mesh origin sits at the lowest vertex (the feet), then assign `player.data = body.data`. Otherwise the body inherits the active object's pre-join location and the mesh-local feet drift below z=0.

2. **Collision shape = visual-mesh AABB (auto-derived).** The Blender exporter writes a `Global Bounding Box` (BOX3) per actor from the visual mesh AABB, and the engine turns it into a Z-up [`CapsuleShape`](../wfsource/source/physics/jolt/jolt_backend.cc) (radius = `min(halfX, halfY)`, halfHeight = `halfZ − radius`). For Mario-shaped actors (taller than wide) you get a capsule that fills the silhouette; for short, wide actors (halfZ ≤ radiusXY) the engine falls back to a single-radius sphere. There is no separate `wf_ColSpace` override field yet — see [`docs/investigations/2026-05-17-colspace-authoring.md`](investigations/2026-05-17-colspace-authoring.md) for when one might be worth adding.

3. **Physics is opt-in per actor.** The SMB levels, the Aquarium swimmers, the baseline and the moon author `Physics` actors; `qbert_practice`, `mm_practice` and `snowgoons-blender` use `Anchored` (the script handles all movement).

**What to verify after authoring a Physics actor:**

| Test | What to watch on the bridge |
|---|---|
| Resting on flat ground | `idx=N` Z should equal ground top z, not negative |
| Walking off a ledge | Z drops, then settles on the next platform |
| Walking *up* onto a 1-tile box (e.g. SMB `qblock`) | Step-up should work or feel like jumping into a wall — both are valid game-design choices, just be intentional |
| Jumping | Z arcs up then back down to the resting Z |
| Head-bonking a low ceiling | Capsule top hits, Z dips, no fall-through |
| Wall blocking (pipes / actboxor) | X stops at the wall, Z stays constant |

**Mobility values and their physics semantics:**

| Value | What drives position | Use for |
|---|---|---|
| `Anchored` | Forth script writes `INDEXOF_X/Y/Z_POS` mailboxes | Most arcade ports (no real physics — Q*bert, MM, snowgoons) |
| `Physics` | Jolt `CharacterVirtual` with gravity from `wf_Falling Acceleration` | Mario-style platformers, anything needing real ground collision + jump arcs |
| `Path` | An OAD path animates the actor | Moving platforms, scripted enemy paths |
| `Camera` | Camera handler in `movecam.cc` | Camera actors only |
| `Follow` | Follows another actor | Trailing camera, second-player |
| `Rigid box` | Jolt: gravity, collisions and spin. The shape is the actor's box | Crates, blocks, debris |
| `Rigid ball` | The same, with a ball as wide as the longest side of the box | Thrown or rolling balls |
| `Ragdoll` | Jolt: a jointed figure of rigid bodies. The mesh carries the rig | Limp or falling people, animals and machines |

#### Rigid bodies (2027-01-02)

To build a scene step by step, start with [Add physics to a level](howto/physics-actors.md). This section and the next are the reference.

Set `Mobility` to `Rigid box` or `Rigid ball` and give the actor a `Mass` above zero. Jolt then owns its position and rotation, and the level needs no other setup. [Block stack](../wflevels/feature_studies/study_striker.py) is a complete example and the [rigid-body test level](../tests/fixtures/rigid_bodies/rigid_bodies.py) shows one actor per rule.

- **Friction and elasticity.** Two touching bodies use the geometric mean of their `Surface Friction` values. `Vertical Elasticity` is read from the rigid body only: 0 lands dead and 1 returns to its drop height.
- **Move, turn or throw it from a script.** Write the position, rotation or speed mailboxes, in any language. A position write teleports the body and keeps its speed. A rotation write also stops its spin.
- **The ground.** A rigid body rests on `statplat` meshes and on `platform` actors that are `Anchored` or on a `Path`. A platform that moves, on a path or by its position and rotation mailboxes, carries or pushes what it touches. Its collider is its box, so give a visible floor with raised decoration an explicit box whose top is the real surface.
- **Templates.** Mark the actor `Template Object` and spawn it with `spawn-template`. Writing 0 to `INDEXOF_ALIVE` removes the actor and its body.
- **The player walks through them.** `Physics` characters collide only with static ground for now.
- **Inactive rooms.** Jolt keeps simulating a body in an inactive room, but its actor is not updated until the room is active again.

#### Ragdolls (2027-01-02)

One actor is one whole figure. Set `Mobility` to `Ragdoll` and give the mesh a `wf_pose` armature and a `wf_ragdoll` rig. The rig lists each bone's mass, its boxes and capsules, and the limits and motor of its joint. The format is at the top of [`ragdoll_chunk.py`](../wftools/wf_blender/ragdoll_chunk.py), and [`figure.py`](../wflevels/feature_studies/figure.py) draws a figure's mesh and armature from its rig. The [ragdoll test level](../tests/fixtures/ragdoll/ragdoll.py) uses Jolt's 23-part human and a four-part doll. The [asset converter](../wftools/jolt_assets/README.md) makes a rig from a Jolt sample file.

- **The actor is the pelvis.** Its position, rotation and speed are those of the root bone. Put the mesh origin there. Writing these mailboxes moves, turns or throws the whole figure at once.
- **Poses.** A rig can hold numbered poses. Write a number to `INDEXOF_KEYFRAME` and the figure takes that pose at once and its joint motors hold it, like a stiff toy. Write -1 and it goes limp, which is how every figure starts. A pose turns the limbs only. Turn the actor to lay it down.
- **Mass, friction and elasticity.** Masses come from the rig, so `Mass` on the actor is ignored. `Surface Friction` and `Vertical Elasticity` apply to every part, as for a rigid box.
- **Sharing.** Figures with the same mesh share one rig. Each one still has its own bodies, 23 for the human.
- **Templates and the ground** work as for rigid bodies.
- **The mesh bends by its joints only.** Shape keys and the wave stage cannot be combined with a ragdoll, and a script must not also call `deform-block` on it.

**How many fit.** The engine counts the rigid bodies and ragdolls that a level can hold at once and sizes the physics world before the first actor loads. A spawned actor counts as the largest rigid template, so **Number Of Temporary Objects** on the level object decides the size of a level that spawns figures. Each ragdoll reserves 30 bodies. Levels without rigid bodies keep the standard world of 1,024 bodies. From 100 moving bodies, physics runs on three threads on desktop and Android; the browser has one. The result is the same either way. If the world runs out of room for contacts, the engine prints `jolt: the physics world … is out of room for contacts` once per level and bodies sink into each other.

**When physics is too slow.** If one step takes longer than the 1/60 s it simulates, the engine drops the backlog and the scene moves in slow motion. A run with `-rateN` never does this, so it stays repeatable. `--frame-profile` lists the time per frame as `physics`. Measure on cast1 first ([timings](plans/2027-01-02-jolt-interface.md#what-cast1-can-carry)).

**Ground.** A ragdoll or rigid body collides with the mesh of a `statplat` and with the bounding box of a `platform`.

#### A gravity-free swimmer or flyer on `CharacterVirtual` (aquarium, 2026‑09‑30)

`Falling Acceleration` 0 holds altitude exactly (0 drift in 10 s), but the Jolt character is still
a **walker**, and that leaks into anything that swims or flies
([`jolt_backend.cc`](../wfsource/source/physics/jolt/jolt_backend.cc) `JoltCharacterCreate` /
`JoltCharacterUpdate`):

- **Any contact under the capsule within ≈ 0.12 m is "ground".** Jolt counts contacts within its
  character padding (0.02 m) plus predictive contact distance (0.1 m), and slopes up to
  `mMaxSlopeAngle` = 80° are floor. A floater parked 0.06 m over the sand was `OnGround`: it
  ran through `MarbleHandler` (friction ×0.925 per tick instead of the air drag's ×0.9), with
  walk-stairs (step up 0.4 m) and stick-to-floor (0.5 m) active. Keep a floater's capsule
  ≥ 0.15 m off any floor with a script clamp. These are absolute metres and do not scale with a
  level's world scale.
- **Velocity is inferred from the position change** on every tick, so a contact that *moves* the
  character becomes velocity that the air drag then carries. Pushed into a sloped rock, the fish
  stair-stepped 0.36 m in one tick and flew off at 7 m/s (the same mechanism as the swim spike's
  "wall push-off"). The level-side fix: the script is the only motor. Each tick, before input,
  any axis now faster than the script left it last tick is put back to that speed. That keeps
  the drag glide intact and removes every physics-injected kick. The residual is the displacement
  itself: one 0.4 m walk-stairs step when a floater is pushed into a ledge.
- **A visible multi-part body on an invisible hull** keeps cosmetic motion (bob, sway, fins) out
  of physics entirely: the `Physics` actor is an invisible collision hull, and the Director poses
  Mass-0 anchored `platform` parts from its position every tick (never statplats: every statplat
  gets a Jolt body). See
  [`wflevels/aquarium/clownfish.py`](../wflevels/aquarium/clownfish.py) and
  [the idle plan](plans/2026-09-30-clownfish-idle-animation.md).

---

### Debug bridge

Run with `--debug-port 7777` (or use `task run-debug -- wflevels/<level>.iff`) to
expose a TCP/JSON port. The bridge broadcasts per-frame state and accepts
commands (`ping`, `pause`, `step`, `undo_step`, `resume`, `revert_all`, `scene:pick`,
`scene:set_prop`, `scene:set_transform`, `screenshot`, `set_mailbox`, `inject_input`,
`reload_script`, `set_shader`, `watch`, `unwatch`).

#### Identifier spaces — three different "id" fields

When debugging a physics issue you will see **three distinct identifier spaces**
in the logs, with similar-looking small integers. They are not interchangeable
and confusing them sends you down the wrong rabbit hole.

| Identifier | Where it appears | What it indexes | Example |
|---|---|---|---|
| **WF actor `idx`** | Bridge `{"op":"state","idx":N,"pos":[…]}` and `{"op":"perf","actors":N}` | The current level's actor table (load order) | `idx=9` = "the 9th actor in this level" |
| **Jolt body `id`** | `jolt_backend.cc` stderr: `jolt: body STATIC pos=… id=N`, `jolt: body MESH_STATIC … id=N` | `JPH::BodyID` — Jolt's internal rigid-body handle (large numbers with high bits set) | `id=8388608` = "Jolt body #0 in the STATIC pool" |
| **Jolt character `handle`** | `jolt: character N created at (…) ctr=(…)` | Index into `gCharacters` in [`jolt_backend.cc:482`](../wfsource/source/physics/jolt/jolt_backend.cc) — separate namespace from body ids | `handle=0` = "the first `Mobility=Physics` actor" |

**A bridge `idx` is not a Jolt id.** Static colliders have ids; characters have
handles; bridge events use WF actor indices. There's no direct cross-reference
printed — correlate by position.

**Practical example.** Investigating the SMB W1-1 invisible-player on
2026-05-17, the bridge reported `idx=9 pos=(4.5, 0, -0.67)` (player below
ground). The Jolt log showed `character 0 created at (4.50, 0.00, 1.50)`
(handle=0) and `body STATIC … id=8388608` (ground). Three different
identifiers for two real things (player + ground). Diagnosis only worked
because we kept the spaces separated.

#### `--debug-print-actors` (debug builds only)

Add `--debug-print-actors` to the engine command line (already wired into
`task run-debug`) and the engine prints one stderr line per actor at
construction time. The flag and its supporting code are guarded by
`#if DO_TEST_CODE` and so don't exist in `safe-fast`, `release`, `final`,
or `profile` builds — zero cost in production. See
[`docs/compile-time-switches.md`](compile-time-switches.md) for the build-mode
table.

```
actor idx=9  mesh=player.iff  mobility=Physics  pos=(4.50,0.00,1.50)
actor idx=19 mesh=(none)      mobility=Anchored pos=(4.50,0.00,1.50)   ← Target02 (camera lookat)
actor idx=15 mesh=ground.iff  mobility=Anchored pos=(33.75,0.00,-0.75)
…
```

This is the canonical way to map bridge `{"op":"state","idx":N}` events
back to specific WF actors. Off by default — opt-in to keep production
logs clean.

---

## Worked example — Marble Madness arcade-ROM pipeline

**Corrected 2026-09-22:** The old `decode_levels.py` → `levels.json` →
`rom_to_blender.py` pipeline misidentified object-spawn records as terrain.
Its height fields, heading formula, constant-width track and goal heuristic
must not be used for new arcade conversions. The historical workflow remains
in the [superseded plan](plans/2026-05-02-level-recreation-workflow.md).

### Current delivered course and sources

Astra Practice is bundled at index 6. From the repository root:

```sh
task run-marble-3d-astra
# Equivalent numeric selection:
task run -- 6
```

The [bundle guide](../wflevels/marble-madness-3d-astra.md) covers controls and
repacking. Authoring sources remain on branch `marble-madness-3d-astra` under
`wflevels/marble-madness-3d/`; they are not part of this checkout's bundle-only
integration. The [implementation README](https://github.com/wbniv/WorldFoundry/blob/13c96e2ea5a5ec9f823fa8eda94237f9bdbf9c45/wflevels/marble-madness-3d/README.md)
provides build and verification commands for that authoring checkout.

### Terrain extraction and mesh construction

Astra's decoder adapts Marble Love's existing reverse engineering, with runtime
checks against MAME. It did not independently discover the ROM format. The
[reference-access review](investigations/2026-09-22-marble-madness-terrain-decoding-correction.md#reference-access-and-attribution)
found no recorded use of that source in the earlier attempt, but did not
establish its public availability at that time.

The actual level header table is `0x2BE00`, with Practice at `0x2BEE2`.
`extract.py` follows the arcade sampler at `0x1CABA`, combining ROM tables with
captured playfield and runtime indirect-table state. `generate.py` preserves
sampled heights, the split-triangle interpolation, voids and discontinuities;
renderer and Jolt consume the same mesh. The old table at `0x1DEC0` drives
object spawning, and does not describe the terrain surface.

The result has 1,823 nonempty cells and 3,502 top triangles. Native XY axes are
swapped into WF XY; the native start `(136,136)` maps to WF `(0,0)`. One native
eight-unit cell maps to one WF unit. Height conversion is
`(native_height - 16384) * sqrt(2/3) / 8`. The marble starts at WF `(0,0,0.48)`.
These transforms belong to this recovered terrain model, not the old segment
converter.

The camera follows with offset `(20,20,16.32993)`, using perspective at a
30-degree elevation. Authored CamShot FOV is currently ignored by the engine;
this is an approximation to the arcade presentation. Only Practice is delivered.
See the [correction, evidence and fidelity limits](investigations/2026-09-22-marble-madness-terrain-decoding-correction.md).

### Verification for further courses

Establish field meanings from the routines that consume them. Check sampled
heights and voids against MAME or an independent implementation before tuning
appearance. Verify mesh winding and nondegeneracy separately, then complete an
input-driven traversal. A valid mesh and a crash-free run do not establish
arcade terrain fidelity.

### Marble Physics: Friction and Deceleration

The following values are legacy prototype tuning, not measured arcade constants
or the Astra course specification.

The player OAD fields that most affect rolling feel:

| Field | Value | Rationale |
|-------|-------|-----------|
| `Running Deceleration` | `0.0` | Let physics (friction) handle braking; non-zero values easily exceed gravity on shallow slopes and freeze the ball |
| `Surface Friction` (player) | `0.3` | Low enough to roll down grades up to ~2° |
| `Surface Friction` (mesh) | `0.2` | Combined friction = player × mesh; keep low for smooth rolling |

`Running Deceleration` is applied as an artificial brake every frame when no joystick input
is present. On a 2.2° slope gravity = 0.38 m/s²; any `Running Deceleration` above ~0.35
will freeze the ball. Setting it to `0.0` leaves all braking to surface friction.

### Goal placement

The old converter's `h_center <= 5` platform rule and added containment wall
were workarounds for misdecoded data. Astra places finish markers using recovered
object-script positions and implements a separate finish trigger; terrain still
comes from the sampler. Do not infer a flat goal surface from an object record.

### Marble Actor: Use `sphere.iff`, Not `player.iff`

`player.iff` in the `marble-madness/` directory is a cube (8 verts, 584 bytes; a link to `mm_practice`'s). The
marble must use `sphere.iff` (pre-built UV sphere, 21 KB):

```python
obj['wf_Mesh Name'] = 'sphere.iff'
```

`sphere.iff` is committed in `wflevels/marble-madness/` alongside `mm_fromscratch.ini`.

---

## Creating a new OAD (actor) class

Adding a brand-new actor class (a new `EActorKind`, e.g. the SMB `Gold`
collectible) is **not** a level-authoring task you do per-level — it touches the
engine's OAS codegen. But level designers hit it the moment a level needs a
behaviour no shipped class provides, so the full procedure lives here.

> **Try composition first.** Most "the level needs a behaviour no class provides" cases are
> actually solved by *combining existing primitives* — a trigger volume + a visual, a `Warp` +
> `Target`, a `Generator` + a template — not by a new class. See
> [Composing actors](#composing-actors--sensors--visuals-reach-for-this-before-a-new-class).
> Only reach for a new `EActorKind` when no composition of live primitives can express the
> behaviour. `Gold` qualified (a genuinely new collectible-pickup behaviour); a flagpole does
> **not** (it's `statplat` + `ActBox`).

> **The cardinal rule: edit the *masters*, then *regenerate* the derived files.
> Never hand-edit a generated `objects.*` / `*.ht` file.** Every `objects.*`
> output and every `<name>.ht` carries a `created from … DO NOT MODIFY` banner
> for a reason — they are produced from [`objects.mac`](../wfsource/source/oas/objects.mac)
> + the per-class `.oas` files by `prep`/`coltab.pl`. Hand-patching them is what
> broke `Gold` (see the case study below).

### The two masters you edit by hand

1. **[`wfsource/source/oas/objects.mac`](../wfsource/source/oas/objects.mac)** —
   the single master list of every creatable object. Two sections:
   - **OBJECTS** (`OBJECTSHEADER … OBJECTSFOOTER`): one line per class. Pick the
     right macro — name **must be ≤ 8 chars**, and a matching `.oas` file must exist:
     | Macro | Use for |
     |-------|---------|
     | `OBJECTENTRY(Name,collidable)` | standard load-time-creatable object |
     | `OBJECTNOACTORENTRY(Name,collidable)` | never has an Actor (e.g. collision boxes) |
     | `OBJECTONLYTEMPLATEENTRY(Name,collidable)` | only spawnable from a template (e.g. `Missile`, `Explode`, `Gold`) — not constructed at load time |
     | `OBJECTSUBENTRY(Child,Parent,collidable)` | derived from another object |
     `collidable` = 1 if the object does *anything* on intersection (it then
     receives general collision messages); 0 otherwise.
   - **COLTABLE** (`COLTABLEHEADER … COLTABLEFOOTER`): one
     `COLTABLEENTRY(A, B, CI_AtoB, CI_BtoA)` per interacting pair, where each
     `CI_*` is `CI_NOTHING` / `CI_PHYSICS` / `CI_SPECIAL`. **Any pair you don't
     list defaults to `CI_NOTHING` both ways** — i.e. the objects pass through
     each other. A collectible like `Gold` needs at least
     `COLTABLEENTRY(Gold, Player, CI_SPECIAL, CI_NOTHING)` (pickup) and probably
     `COLTABLEENTRY(Gold, StatPlat, CI_PHYSICS, CI_PHYSICS)` (lands on floor).
2. **`wfsource/source/oas/<name>.oas`** — the per-class OAD schema.
   Minimal example (`gold.oas`): `TYPEHEADER(Gold,Gold)` + `@include actor.inc`
   + `@define DEFAULT_*`. Field blocks (`actor.inc` → `movebloc.inc`, `meshbloc.inc`,
   …) supply the standard Position / Mobility / Mesh / Script fields.

You also write the C++ class by hand: **`wfsource/source/game/<name>.{hp,cc}`** —
an `Actor` subclass with `kind()`, any overridden `Collision()`, and an
`Oad<Name>(startupData)` factory. Add `<name>.cc` to the engine build
(CMake / Taskfile).

### What gets generated (and by what) — never edit these

Everything below is derived from `objects.mac` (+ the per-class `.oas` for `.ht`).
The `objects.<x>s` files are `prep` templates that `@include objects.mac`; the
`objects.<x>` outputs are what the engine actually compiles.

| Generated output | From (master/template) | Generator | Consumed by |
|------------------|------------------------|-----------|-------------|
| `objects.h` (`EActorKind` enum, `<Name>_KIND`) | `objects.hs` | `prep` | actor.cc, level.cc, collision.cc, … |
| `objects.e` (enum for inclusion) | `objects.es` | `prep` | `coltab.pl` input |
| `objects.c` (the `Oad<Name>` dispatch/factory cases) | `objects.s` | `prep` | level/object construction |
| `objects.inc` (list of `#include "<name>.hp"`) | `objects.ins` | `prep` | engine |
| `objects.ctb` (collision *exception* table) | `objects.cts` | `prep` | `coltab.pl` input |
| `objects.car` (the real `collisionInteractionTable[MAX_OBJECT_TYPES]²`) | `objects.e` + `objects.ctb` | **`coltab.pl`** | room.cc / level.cc / collision.cc |
| `objects.col` | `objects.cos` | `prep` | engine |
| `objects.lc` (ascii class list, name→kind) | `objects.lcs` | `prep` | **levcomp-rs** (maps `.lev` `Class Name` → kind) |
| `objects.p` / `objects.iff` / `objects.mak` / `objects.xml` | `objects.{ps,ifs,mas,xms}` | `prep` | tooling/build |
| `<name>.ht` (the read-struct for the OAD binary) | `oadtypes.s` + `<name>.oas` | `prep` → `cstruct`/awk | `#include <oas/<name>.ht>` in `<name>.cc` |

### Regenerating — and the part that still needs reviving

[`wfsource/source/oas/regen-headers.sh`](../wfsource/source/oas/regen-headers.sh)
(`task gen-oas-headers`) regenerates all `*.ht`, `objects.{c,col,e,h,inc,lc,names}`
and `engine/mutation/kpropmap_generated.inc`. The collision side —
`objects.ctb` and `objects.car` (via `coltab.pl`) — and `objects.{p,iff,mak,xml}` are
**not yet wired into any task**; those steps were part of the lost GNUmakefile build.
Until they are revived, those files are the stale checked-in copies, so a new class
with COLTABLE rows does not reach the collision table by itself.

### Checklist

1. Add the OBJECTS line to `objects.mac` (≤ 8-char name; matching `.oas` exists).
2. Add the COLTABLE rows to `objects.mac` for every pair the class interacts with.
3. Write `wfsource/source/oas/<name>.oas`.
4. Write `wfsource/source/game/<name>.{hp,cc}` (+ add `.cc` to the build).
5. **Regenerate** all derived files from the masters (revive the generators if
   missing) — do *not* hand-edit them. Verify the regen reproduces every other
   class byte-for-byte first.
6. Rebuild the engine; verify in-game (the new kind constructs without the
   `kind()` assert firing, and collides as the COLTABLE says).

### Pitfall case study — `Gold` (2026-05-20): the "terminate" crash

`Gold` was added by editing the OBJECTS list correctly but then **hand-patching the
generated files** (`objects.{h,e,c,inc}` +rows; `gold.ht` hand-authored as a
renamed `target.ht` stopgap because the `.ht` codegen is broken) and **omitting the
COLTABLE rows entirely**. Consequences:

- The constructed coin's `MovementClass` (read through the wrong stopgap layout /
  ungenerated default) is **not** `Gold_KIND`. Every actor's `kind()` asserts
  `GetMovementBlockPtr()->MovementClass == <Name>_KIND` (the codegen default,
  [`movebloc.inc:26`](../wfsource/source/oas/movebloc.inc) `@e0(OASNAME@+_KIND)@-`,
  is each class's own kind, which doubles as its `collisionInteractionTable` row).
  So `Gold::kind()` aborts inside `Level::ConstructTemplateObject` → `Actor::BindAssets`
  the instant a `?`-block tries to throw a coin.
- The failed `assert` calls `exit()`; during `atexit`, the still-joinable
  debug-bridge `gListenerThread` destructs while joinable → `std::terminate`. So the
  symptom is the **misleading** `terminate called without an active exception`,
  not an assertion message. (Confirmed by `gdb` backtrace; reproduce with
  [`tests/repro_gold_spawn_crash.py`](../tests/repro_gold_spawn_crash.py).)
- Even once that's fixed, with no `COLTABLEENTRY(Gold,…)` the coin's collision row
  is all `CI_NOTHING` — it would fall through the player and floor (never
  collectible). The collision behaviour *is* the COLTABLE entry.

**Lesson:** the crash isn't in `gold.cc`; it's that the class was half-generated.
The fix is to revive the masters→derived regeneration (above), not to patch the
assert. See [docs/level-design-troubleshooting.md](level-design-troubleshooting.md)
for the symptom-first version of this entry.

---

## Engine internals

These sections are for engine maintainers, not level designers. They cover the binary
file format, the LP64 port, and a load-bearing constructor-ordering bug fix. Skip
unless you're modifying the engine itself.

### Level File Format

#### LVAS — Level Assets (per-level container)

**LVAS = "Level Assets".** The IFF container chunk that bundles one level
together with the binary assets it needs — effectively a list of the IFF
(binary) files that make up a playable level: the level data (`LVL`) plus its
asset blobs (`PERM`, `RM0`, `RM1`, … the permanent + per-room texture/mesh
bundles), indexed by a table of contents (`TOC`) and an asset map (`ASMP`).

Layout (per [`levcomp-rs/decompile.rs`](../wftools/levcomp-rs/src/decompile.rs)):

```iff
L4  standalone level
├── ALGN  sector alignment
├── RAM  level memory configuration
├── ALGN  sector alignment
└── LVAS  level assets
    ├── TOC  section offsets and sizes
    ├── ALGN  sector alignment
    ├── ASMP  asset map
    ├── ALGN  sector alignment
    ├── LVL  level data
    ├── PERM  permanent assets
    ├── RM0  room assets
    ├── RM1  room assets
    └── ...
```

The authored `.lev` text source roots at **`LVL`** (the level data alone);
**`LVAS`** is the downstream binary wrapper produced when the level and its
assets are packaged for the engine. `cd.iff` (below) is in turn an archive of
many such per-level files.

#### cd.iff — Multi-Level Archive

`cd.iff` is an IFF-format table-of-contents archive containing all game levels.

**Structure:**
- LVLHDR `{lvasTag, fileSize}` at byte offset 0
- TOC IFF chunk: array of `TOCENTRYONDISK {tag, offset, size}` entries

**Level index in the original snowgoons-project `cd.iff`** (historical; today's main bundle is listed in [`main-cd.manifest`](../wflevels/main-cd.manifest), see [Adding a level to the main cd.iff](#adding-a-level-to-the-main-cdiff)):
| Index | Tag  | Name       |
|-------|------|------------|
| 0     | SHEL | cubemenu shell |
| 1     | L0   | cubemenu   |
| 2     | L1   | primitives |
| 3     | L2   | cyberthug  |
| 4     | L3   | geosphere  |
| 5     | L4   | snowgoons  |
| 6     | L5   | whitestar  |
| 7     | L6   | whitestar2 |

`GAMEFILE_LEVELSTART` offset is added to the level index when seeking via DiskTOC.

#### DO_CD_IFF

Defined at `game/game.cc:33`. When defined, loads levels from `cd.iff` via DiskTOC.
When undefined, loads `level%d.iff` from disk directly.

#### Level Object Count

Each `.iff` level embeds `_levelData->objectCount` (37 in snowgoons). Temporary objects
(tools, shadows, projectiles) occupy `objectCount .. objectCount + NumberOfTemporaryObjects - 1`.
`NumberOfTemporaryObjects` comes from the levelobj OAD; default is 200.

### LP64 Port Issues

The engine was written for 32-bit PSX/Win32 where `long` = 4 bytes. On Linux 64-bit, `long` = 8 bytes.

#### Known LP64 fixes

- **`gfx/rmuv.cc`**: `long* pRMUV` → `int32* pRMUV`; IFFTAG comparison cast to `(int32)`.
- **`gfx/ccyc.cc`**: same fix — `long* pCCYC` → `int32* pCCYC`.

#### How to spot LP64 issues

Assertions of the form `assert(*ptr == IFFTAG('x','y','z','w'))` that fail at startup
usually mean a `long*` is being used to read a 4-byte IFF tag/size pair — it reads 8 bytes
instead of 4, so the tag value is wrong. Fix: use `int32*` and cast IFFTAG to `(int32)`.

### Level Constructor Ordering Bug (fixed)

**Symptom:** Tools and shadows are constructed in `Actor::reset()`, added as temp objects,
but then `Level::reset()` immediately deletes all temp objects. The Actor still holds dangling
`_tool[]` pointers → vtable corruption → SIGSEGV in `Tool::trigger()`.

**Root cause:** In the Level constructor, the per-actor `reset()` loop ran BEFORE `Level::reset()`.

**Fix (`level.cc`):** Move the per-actor `reset()` loop to AFTER `Level::reset()`, so that tools
and shadows are created AFTER the temp-object slots are cleared and the active rooms are set up.

```cpp
// BEFORE (broken):
for each actor: actor->reset();   // creates temp objects (tools, shadows)
Level::reset();                    // deletes all temp objects → dangling pointers

// AFTER (fixed):
Level::reset();                    // clears temp slots, initializes active rooms
for each actor: actor->reset();   // creates temp objects AFTER rooms are ready
```

The `Actor::reset()` / `_InitTools()` pattern:
- `Actor::reset()` calls `_InitTools()` and `_InitShadow()`
- `_InitTools()` calls `ConstructTemplateObject()` for each tool slot, then `AddObject()`
- Tools are added as temp objects (index >= `_levelData->objectCount`)

## Combining shapes, joints and waves

For articulated characters start with [Rigging a character with POSE](howto/pose-rigging.md). Prove the hinge direction with a signed pulse in the exported bind frame at four actor headings before authoring a cycle.

Set `wf_pose` on a mesh object to export an Armature modifier, point-domain `wf_wave_offset` vectors, or both. Add `morph_*` shape keys for an optional first stage. Submit the complete pose through `deform-block` kind 8. The engine starts at rest, applies shape changes, blends joint rotations and finally adds a travelling wave. Author bounds for the complete motion.

See [the channel table and working ray](plans/2026-12-21-unified-animation.md) for bone order, neutral values, the wave delay attribute and test commands. A shape-only mesh still uses kind 7.

## Morph targets and the surface cap (the lava lamp)

The lava lamp ([plan](plans/2026-11-26-lava-lamp.md)) replaced Codex's lava-lamp digits level and brought two tools any level can use:

- **Morph targets.** Shape keys named `morph_<name>` (at most six, relative to the basis) export as an `MRPH` mesh chunk; an optional corner colour layer of the same name gives the target a shade. A mesh with `wf_morph` set and no such keys gets an empty chunk: a pure tint actor. A script poses it with `deform-block` kind 7 and ten cells: six weights, tint R G B, glow. The material must be prelit with a baked vertex colour layer (`wf_prelit`, `wf_baked_vertex_color`), because only prelit materials are Gouraud-shaded. Write vertex colours with `color_srgb`, not `color`, or Blender stores your shade as linear and the engine shows it brighter.
- **Maximum surface height.** A hidden global setting (`global_settings.inc`): set `wf_Maximum surface height` on the level's settings object and an Android TV draws at most that many rows and scales up. The lava lamp sets 1080, so a 4K TV holds 60 FPS. Signal Cathedral went from 26 to 54 FPS on Chromecast 4K with the same cap. Consider it for any level that skips the scene lighting pass, because the automatic 800 × 450 scene size applies only with that pass.

## Level catalogue

Run these commands from the repository root. The collector reads local assets without rebuilding levels. The viewer reads only the resulting JSON.

```sh
python3 scripts/level_catalogue.py build-docker/catalogue/levels.json
python3 scripts/view_level_catalogue.py build-docker/catalogue/levels.json build-docker/catalogue/levels.html
python3 scripts/view_level_catalogue.py build-docker/catalogue/levels.json build-docker/catalogue/levels.md
```

Open the HTML file locally. Search for a model, setting or shader, filter by manifest and select a level for its packed model table. Print the current selection to PDF from the browser. Use Markdown for a static comparison.

- The collector combines manifest IDs, standalone files and recipes, level scripts and level source files. Multiple menus can refer to one ID. Diagnostic builds, development levels and screensaver variants have their own rows. Manifest membership alone does not establish a public release.
- To include locally built variants from another checkout, add `--supplement /path/to/other/wflevels` to the first command. Local files win. Each packed record includes its origin and SHA-256. Supplementary builds may be from another revision.
- Schema 1 contains a `levels` array. Each record has an ID, title, manifest list, optional source metadata, optional packed metrics and optional Phong review. Missing data is null. Source actor counts, atlas settings and controls may differ from an older build. Empty feature lists mean no recognised optional model chunks were found.
- The packed model list includes vertices, triangle counts, lit and prelit faces, material slots, shader tags, rig and opacity chunks. The bend estimate joins equal positions in one material slot and counts edges with two lit faces meeting at 3° to 75°. Exclude invisible proxies, deliberate bevels and seams during review.
- Edit [Phong review targets](plans/2026-12-22-phong/targets.json) independently of the measurements. Screensaver variants inherit base recommendations unless explicitly listed. Track decisions in the [Phase 2 checklist](plans/2026-12-22-phong-todo.md).
