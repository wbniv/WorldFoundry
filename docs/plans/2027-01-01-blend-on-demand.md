# `task blend`: a level's Blender file when you want it

**Status:** Built 2027‑01‑01. Waiting for Will to try it (step 6). · **Asked:** "i'd prefer to have the .blend files but you say it's not worth it to generate until needed. if we go down that route, i need an easy "task" command. what would you build then?"

## What you get

```
task blend -- hour_tree
```

This makes the level's Blender scene if it is missing or out of date, then opens it in Blender. Ordinary builds stop saving `.blend` files. To have them all on disk, run `task blend -- --all`.

It reaches more levels than today. Only some level scripts save a `.blend` now; most tanks and clocks never do. The new command covers every level made by a Blender script.

[![The command's output in six situations](2027-01-01-blend-on-demand/terminal.png)](2027-01-01-blend-on-demand/terminal.html)

## Context

Most levels are made by a Python script that builds the scene in Blender and exports it for the game. Thirteen of those scripts also save the scene as a `.blend` on every build. Three things are wrong with those files:

- **They always look changed.** Blender writes leftover memory into each file, so two builds of the same level never match ([evidence](2026-12-18-stop-tracking-built-levels.md#the-blend-files-never-the-same-twice)). That set off false "out of date" reports.
- **They open in flat grey**, in Blender's default view and not the game's.
- **Their World Foundry fields can't load on this PC.** Every object points to its field definitions under `/src/…`, a path that exists only inside the build container. The add-on then has nothing to show for a selected object.

The last two were found on 2027‑01‑01 by reading the saved files. They need fixing whenever the file is saved.

## Approach

**One place saves the scene.** Every level script ends by calling the exporter, `export_scene_to_lev` in [`export_level.py`](../../wftools/wf_blender/export_level.py). When `task blend` runs a script, the exporter saves the scene and stops there. No level script needs code of its own, and a new level gets the command for free.

```mermaid
flowchart TD
    A["task blend -- NAME"] --> B{Made by hand?}
    B -- yes --> O[Open in Blender]
    B -- no --> C{Up to date?}
    C -- yes --> O
    C -- no --> D[Copy the level's folder to scratch]
    D --> E[Run its usual build in the Blender container]
    E --> F["Exporter: pack pictures, fix paths,<br/>set the view, save, stop"]
    F --> G{You edited the old file?}
    G -- yes --> H[Keep your copy under a dated name]
    G -- no --> I[Put the new file in place]
    H --> I
    I --> O
```

When the exporter saves for `task blend`, it also:

1. packs every picture into the file, so it can be moved or sent to someone;
2. points the field definitions at this checkout, relative to the file, which the add-on already understands;
3. sets the 3D view to Material Preview, looking from the level's own camera, or through the script's preview camera if it has one;
4. outlines rooms and trigger areas instead of filling them, with the existing `style_level_volumes`.

Opening it also loads this checkout's World Foundry add-on, for that window only: the add-on was not switched on in Blender on this PC, so the fields had nowhere to show.

**Your level files stay as they are.** The script runs on a scratch copy of the level's folder, laid over the real one inside the container. The rest of `wflevels/` and `docs/` are read-only meanwhile, and `build/` and the field definitions are scratch copies.

**Your edits are never overwritten.** A record beside each file holds its checksum. If you saved changes in Blender, the next rebuild first keeps your copy under a dated name. The script is still the source: an edit in Blender doesn't change the level, and the README says so.

```mermaid
stateDiagram-v2
    [*] --> NotMade
    NotMade --> Ready: task blend
    Ready --> OutOfDate: the level's script changes
    OutOfDate --> Ready: task blend
    Ready --> Edited: you save in Blender
    Edited --> Edited: task blend opens your version
    Edited --> Ready: script changed, your copy kept, new one made
```

**Up to date** means the files the last run read are unchanged. Blender's Python reports each file it opens, and the command adds the data files the scripts name and every script in the level's folder. This replaced the first idea, `node_inputs` in `levels-build.py`, which counts all of `scripts/` and would have called every scene out of date after most commits. `--fresh` always rebuilds.

**What is reused:** [`level_producers.py`](../../scripts/level_producers.py) already knows how to build each level.

**Options:** `--no-open` makes the file without opening it, `--fresh` rebuilds regardless, `--all` makes every one and opens none.

### Ordinary builds stop saving

- Remove the save line from the 13 scripts whose `.blend` is not in Git: Advent 24 Buildings (both versions come from one script), Bamboo Tipper Pond, Corolla Gauge, Hour Tree, Japanese Maple, Lava Lamp, Lighthouse, Metronome Forest, Mirror Haze, Moon Lantern, Signal Cathedral, Triple-axis Tourbillon and Wind Orchard.
- Three helpers open such a file: the lava lamp poster's picture, `find_inspect_shots.py` and the Advent inspect-houses mockup. Each makes it first with `task blend -- NAME --no-open`, then reads it from the new place.
- The old `.blend` and `.blend1` files in those level folders are then unused. I would list them for your approval before deleting any.

**Left alone:** `.blend` files that are sources, such as `baseline.blend`, the Crabs and Faery Garden placements, and the Walden ducks. Four more are written by scripts but kept in Git: Q\*bert, the condo, the balcony window and the pilot demo. Tests and checks read some of them, so they keep their save line.

## What was tried

On 2027‑01‑01 a scratch copy of the exporter saved the scene and stopped, on four different kinds of level. The PC was busy (load about 30).

| Level | Time | File | Objects | Pictures packed |
|---|---|---|---|---|
| Arowana tank (never saved a `.blend` before) | 13 s | 0.4 MB | 33 | 33 of 33 |
| Signal Cathedral | 16 s | 0.7 MB | 151 | none used |
| Hour Tree | 36 s | 9.7 MB | 57 | 6 of 6 |
| Advent 24 Buildings | 40 s | 10.8 MB | 601 | 61 of 61 |

No level file in the checkout changed, only Python caches. The files are larger than today's because they carry their pictures. Not tried: the path fix, the opening view, and opening one in Blender on the desktop.

![Blender opened by the command: Hour Tree in colour from the game's camera, with its World Foundry fields](2027-01-01-blend-on-demand/hour-tree-in-blender.png)

![The old file for the same level: grey, from Blender's default viewpoint](2027-01-01-blend-on-demand/hour-tree-before.png)

Hour Tree opened by the new command (first), and the `.blend` its build used to save (second).

## Found while building

- **Two scripts change their scene for the export** (Bamboo Tipper Pond and Japanese Maple) after the point where they used to save. They now call `save_if_asked()` at that point.
- **Seahorse Grid and the four style levels have no Blender scene.** A script writes them as text. The Flag and Tide spikes build several test levels each. The command says so for each.
- **The balcony window's build rewrote a field definition file** outside its folder in the first full run. I restored it from Git; field definitions are now a scratch copy.
- **The condo needed Shapely 2.1** (`python3-shapely`), added to both Blender Dockerfiles. **Moon Site** needs `libEGL.so.1` only for a preview picture, so its scene is saved before that.
- **The committed Advent camera places are older than the houses.** `find_inspect_shots.py` gives different numbers from `inspect_shots.py` for days 1, 5, 9, 14, 23 and 24, with the old `.blend` and the new one alike. Left as it is: a new search would move the cameras.

## Order of work

1. **The command:** the save in the exporter, `scripts/blend.py`, the `blend` task and tests.
2. **Every level:** run `--all` once and fix or name each one that fails.
3. **Stop the old saves:** the 13 scripts, the three helpers, `.gitignore` and the docs.

Step 3 waits for step 2, so no level loses its `.blend` before the command can make it.

## Design review

Made with the [Alan Cooper design filter](../../../docs/howtos/alan-cooper-design-filter.md).

- **Scope and baseline:** one terminal command. Today there is none: you run a full level build, know which folder to look in, and some levels save nothing.
- **Primary profile and goal:** Will, at the desktop, wants to look around a level in Blender. Evidence: the request above. Assumption: looking is more common than editing.
- **Scenarios:** open a level for the first time; open it again; half-remember the name; come back after editing in Blender; the script fails.
- **Findings:**
  - *Blocks the goal:* World Foundry fields can't load because of container paths → paths relative to the file.
  - *Substantial:* a rebuild would silently replace your edits → keep a dated copy and say where.
  - *Substantial:* you must know whether the file exists or is stale → the command decides.
  - *Polish:* grey default view → Material Preview from the game's camera.
- **Framework:** the mockup and the two diagrams above. One action, with a list when no name is given. A failure leaves the old file in place.
- **Acceptance:** verification steps 1 to 6, ending with Will opening a level. Opening an up-to-date scene "at once" is a hypothesis: under 2 s before Blender starts.
- **Disposition:** conditional, until step 6 shows the view and the fields working in Blender on the desktop.

## Out of scope

- **Text-only levels** (such as Cyber and Cube) have no Blender script. The command says so.
- **Turning Blender edits back into the level's script.**
- **Making two `.blend` files of one level identical.** Once no build writes them, nothing compares them.

## Verification

1. `task blend -- hour_tree --no-open` twice: the first run makes the file, the second says "Up to date" in under 2 s. `git status` is the same before and after.

   ```
   $ git status --porcelain --ignored | sha256sum
   fc6521c27726a50d244b3a455654e14cda305bdf49a66800e0e8817dc26f2ab7  -
   $ task blend -- hour_tree --no-open
   Making the Blender scene for Hour Tree…
   ✓ build-docker/blend/hour_tree.blend  9.8 MB, 8 s
   $ time task blend -- hour_tree --no-open
   ✓ hour_tree is up to date (made 2027-01-01 10:42)
   real	0m0.633s
   $ git status --porcelain --ignored | sha256sum
   fc6521c27726a50d244b3a455654e14cda305bdf49a66800e0e8817dc26f2ab7  -
   ```

   **PASS.** The second run took 0.6 s, and the file list is the same.
2. Open the made file in the container and check that every picture is packed, every field definition loads from a path inside this checkout, and the view is Material Preview at the camera's position.

   ```
   $ python3 -m pytest -q tests/test_blend.py -k real
   .                                                                        [100%]
   1 passed, 16 deselected in 9.70s
   $ blender -b build-docker/blend/hour_tree.blend (view and paths)
   VIEW MATERIAL eye [0.0, -10.0, 5.5] cs_wide [0.0, -10.0, 5.5] schemas ['//../../wfsource/source/oas/camera.oad', '//../../wfsource/source/oas/camshot.oad']
   ```

   **PASS.** The test loads every field definition, and fails on an unpacked picture, a `/src/` path or a grey view.
3. Change the made file, touch the level's script, run again: the edited copy is kept under a dated name with the same checksum, and a new file is made.

   ```
   $ sha256sum hour_tree.blend (after an edit)
   9954cc89624ee0b87d308b1f00def90ab7e47a4a94c005c00c887820564ad586  build-docker/blend/hour_tree.blend
   $ task blend -- hour_tree --no-open   (a script in the level folder changed)
   Making the Blender scene for Hour Tree…
   ! You had edited the old scene. Your copy is kept as
     build-docker/blend/hour_tree-edited-2027-01-01-104228.blend
   ✓ build-docker/blend/hour_tree.blend  9.8 MB, 8 s
   $ sha256sum hour_tree-edited-*.blend
   9954cc89624ee0b87d308b1f00def90ab7e47a4a94c005c00c887820564ad586  build-docker/blend/hour_tree-edited-2027-01-01-104228.blend
   ```

   **PASS.** The kept copy has the checksum of the edited file. A new script in the folder stood in for a changed one.
4. `task blend -- --all`: every level made by a script gets a file, or is listed with its reason.

   ```
   $ task blend -- --all
   70 of 70 scenes are ready in build-docker/blend/
   real	9m30.280s
   $ task blend -- seahorse_grid
   ✗ seahorse_grid has no Blender script: it exists only as
     a text level, wflevels/seahorse_grid/seahorse_grid.lev.
   $ task blend -- flag_spike
   ✗ flag_spike has no Blender scene to open: it is an experiment that builds several levels at once.
   ```

   **PASS.** The first run made 67 of 77; the causes are under "Found while building". Levels without a scene say why.
5. Build Hour Tree before and after removing its save line: `.lev`, `.lvl` and `.iff` are identical, and no `.blend` is written. Then run `task clocks-check`.

   ```
   $ sha256sum of .lev, .lvl, .iff and -standalone.iff for Hour Tree, Bamboo Tipper Pond and Lava Lamp, before and after; diff
   12 files identical
   $ ls -l wflevels/{hour_tree,lava_lamp,bamboo_tipper_pond}/*.blend   (built 2027-01-01 10:10)
   2026-12-31 19:40 wflevels/bamboo_tipper_pond/bamboo_tipper_pond.blend
   2026-12-31 19:42 wflevels/hour_tree/hour_tree.blend
   2026-12-31 19:43 wflevels/lava_lamp/lava_lamp.blend
   ```

   ```
   $ task clocks-check
   2027-01-01T03:52:08Z clocks-levels: bundle: wflevels/clocks-cd.iff
   level outputs fresh: all 2731 tracked files rebuild identically from 1c8493f845b4
   ```

   **PASS.** Three levels were compared one by one (two ordinary, one that changes its scene for the export); `task clocks-check` covers the whole Clocks set.
6. Will runs `task blend -- hour_tree`: Blender opens on the game's view in colour, and a selected object shows its World Foundry fields.

   **Waiting for Will.** I opened it in Blender on this PC and took the picture above: the view, the colours and the field panel are there.

### Checklist

- [x] **Steps recorded.** Steps 1 to 5 above; step 6 is Will's.
- [x] **Tests.** `tests/test_blend.py`, 17 passed. Advent, Clocks, producer and packed-picture tests: 77 passed, 1 older failure.
- [x] **Regression guard.** `test_a_real_scene_stands_on_its_own` and `test_no_level_script_saves_a_blend_git_does_not_track`.
- [x] **Baseline failures.** `test_script_help_and_syntax` in `tests/test_advent_dependencies.py` already failed: it expects `update|pack-release`, which the script's help no longer says.
- [x] **Generated files fresh.** `task clocks-check` on `1c8493f84`: all 2,731 tracked files rebuild identically.
- [x] **Real target.** Opened in Blender 5.0.1 on this PC, not only in the container.
- [x] **Before and after evidence.** The two pictures of Hour Tree above.
- [x] **Shared state restored.** Same file list before and after each run. `balconysettings.oad`, changed by the first full run, was restored from Git.
- [x] **Docs.** `docs/level-building.md`, `docs/howto/rebuild-aquarium-and-clocks.md`, the Advent and Japanese Maple READMEs, the lava lamp poster's notes and `.gitignore`. The village HOWTO does not mention saved scenes.
- [ ] **TODO.** Marked `[verify T3]` until step 6.
- [x] **Commits.** Only this work's files.
- [x] **Cleanup.** 23 old `.blend` and `.blend1` files (25 MB, untracked) deleted 2027‑01‑01 on Will's word, "if none, then delete". None held a hand edit: each was compared with the scene its script makes, or made when the file was saved, for shapes, materials, colours, fields, lights, animation and pictures. Only the face order of the lava lamp's blobs differed, and its script changes that on every run. `hour_tree_art.blend` is kept.

**Not verified:** every scene was made, but only Hour Tree's was opened and looked at. The Advent app build was not run: its tracker no longer asks for a `.blend`, which its tests cover.
