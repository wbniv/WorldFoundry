# `task blend`: a level's Blender file when you want it

**Status:** Plan, waiting for Will's go-ahead. Nothing is built yet; the main idea was tried on four levels. · **Asked:** "i'd prefer to have the .blend files but you say it's not worth it to generate until needed. if we go down that route, i need an easy "task" command. what would you build then?"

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
3. sets the 3D view to Material Preview, looking from the level's own camera;
4. outlines rooms and trigger areas instead of filling them, with the existing `style_level_volumes`.

**Your level files stay as they are.** The script runs on a scratch copy of the level's folder, laid over the real one inside the container. Scripts that write to `build/` get a scratch copy of that too.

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

**What is reused:** [`level_producers.py`](../../scripts/level_producers.py) already knows how to build each level, and `node_inputs` in [`levels-build.py`](../../scripts/levels-build.py) already lists the files each level depends on, which decides "up to date". That list can miss a file a script finds by a path worked out at run time, so `--fresh` always rebuilds.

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
2. Open the made file in the container and check that every picture is packed, every field definition loads from a path inside this checkout, and the view is Material Preview at the camera's position.
3. Change the made file, touch the level's script, run again: the edited copy is kept under a dated name with the same checksum, and a new file is made.
4. `task blend -- --all`: every level made by a script gets a file, or is listed with its reason.
5. Build Hour Tree before and after removing its save line: `.lev`, `.lvl` and `.iff` are identical, and no `.blend` is written. Then run `task clocks-check`.
6. Will runs `task blend -- hour_tree`: Blender opens on the game's view in colour, and a selected object shows its World Foundry fields.

### Checklist

- [ ] **Steps recorded.** Every numbered step above has its raw output and a PASS/FAIL.
- [ ] **Tests.** Name matching, up-to-date, edited-copy and failed-script cases in `tests/test_blend.py`; the exporter's save in the Blender container.
- [ ] **Regression guard.** A test fails if a saved scene holds a `/src/` path or an unpacked picture.
- [ ] **Baseline failures.** Name any failure that already existed before the change.
- [ ] **Generated files fresh.** `task clocks-check` and the Advent build after the save lines go.
- [ ] **Real target.** Opened in Blender on the desktop (step 6).
- [ ] **Before and after evidence.** A picture of Blender's window for the old and the new Hour Tree file.
- [ ] **Shared state restored.** No level file in the checkout changed.
- [ ] **Docs.** `docs/level-building.md`, the village HOWTO, `.gitignore`'s note and the levels' READMEs that list a `.blend`.
- [ ] **TODO.** The item is moved to Done and links this plan.
- [ ] **Commits.** Only my own files are staged. List the commits and push.
- [ ] **Cleanup.** Worktree and scratch removed; old `.blend` files listed for approval.

**Not verified:** nothing is built yet.
