# Walden duck models and textures

**Status: built and POSE-rigged 2026‑12‑23, reviewed in Blender only.** [Review sheet](../../wflevels/walden_duck_assets/review/sheet.png) · [asset README](../../wflevels/walden_duck_assets/README.md). Not yet exported, cooked or run in the engine.

## Context

Will, 2026‑12‑23, after the [duck study](2026-12-23-walden-ducks-study.md): "make models and textures for: American black duck 56 cm, Wood duck, drake 51 cm, Wood duck, hen 48 cm, Common merganser 66 cm".

The [Walden Pond clock](2026-12-22-walden-pond.md) budgets 300 to 900 triangles for each bird and one shared quadrant of a texture page for all its actors. Its level directory does not exist yet, so the ducks are a standalone asset like [`discus_asset`](../../wflevels/discus_asset/README.md) and [`cuckoo_village_assets`](../../wflevels/cuckoo_village_assets/README.md).

## Approach

**The poster's drawing is the pattern for everything.** [`art.py`](../reference/duck-poster/art.py) already draws each duck from the side as outlines for the body, tail, neck, head, bill and crest. The texture is that drawing without its outlines. The mesh is those same outlines given thickness. The texture is then mapped straight through from the side, so it registers exactly.

- [`wflevels/walden_duck_assets/ducks.py`](../../wflevels/walden_duck_assets/ducks.py): the four sizes, the outlines and the texture frame.
- [`textures.py`](../../wflevels/walden_duck_assets/textures.py): renders each side view in Chrome, fills everything outside the bird with the nearest plumage colour, packs a 1024 × 512 atlas of four 512 × 256 cells.
- [`generate.py`](../../wflevels/walden_duck_assets/generate.py): in the Blender container, lofts an elliptical ring at each station along each outline, runs a round tube up the neck, scales the bird to its real length, writes the `.blend`, the counts and four Cycles renders.
- The same script binds a nine-joint skeleton as [Rigging a character with POSE](../howto/pose-rigging.md) describes: `body`, `tail`, `neck`, `neck2`, `head`, and a `leg` and `foot` on each side. Hard parts have one owner and only the neck blends. Will, 2026‑12‑23, on the first version, which had vertex groups and no skeleton: "you know we have rigs now, right?"
- [`sheet.py`](../../wflevels/walden_duck_assets/sheet.py): the labelled review sheet.
- `task walden-ducks` runs all three.

Rejected: an image generator for the textures. The pattern has to line up with a mesh built from the same outlines, and a painted picture would not.

## Diagrams

```mermaid
flowchart TD
    R["duck-research.md<br/>lengths, colours"] --> A["art.py<br/>side-view outlines"]
    A --> D["ducks.py<br/>sizes, outlines, frame"]
    D --> T["textures.py<br/>host, Chrome"]
    T --> P["walden-ducks-atlas.png<br/>atlas.json"]
    D --> G["generate.py<br/>Blender container"]
    P --> G
    G --> B["walden-ducks.blend<br/>models.json"]
    G --> V["review/side, quarter,<br/>top, front"]
    V --> S["sheet.py"]
    P --> S
    B --> S
    S --> O["review/sheet.png"]
```

## Mockups

[![Review sheet of the four built models](../../wflevels/walden_duck_assets/review/sheet.png)](../../wflevels/walden_duck_assets/review/sheet.png)

These are renders of the built meshes, not sketches. The decision asked for: are the shapes and plumage good enough to carry into the engine, or should the back get its own top-view texture first?

## Out of scope

- Exporting the ducks through the level compiler and the texture cook, and capturing them in the desktop engine. The V direction of the UVs is authored for the engine but unproven until then.
- A top-view texture cell for each duck's back.
- Opening wings, and toes that fold on the return stroke.
- Ducklings, and a hull of its own for the merganser.
- Checking the plumage colours against photographs.

## Verification

1. `task walden-ducks` builds the atlas, the meshes and the sheet, and its own checks pass.

```
$ task walden-ducks
task: [walden-ducks] wflevels/walden_duck_assets/build.sh
{"black": 189420, "wood_m": 194987, "wood_f": 191540, "merg": 188462}
{'kind': 'black', 'vertices': 314, 'triangles': 572, 'length_m': 0.56, 'width_m': 0.144, 'height_m': 0.383, 'draught_m': 0.048, 'mailboxes': 27}
{'kind': 'wood_m', 'vertices': 328, 'triangles': 596, 'length_m': 0.51, 'width_m': 0.13, 'height_m': 0.367, 'draught_m': 0.046, 'mailboxes': 27}
{'kind': 'wood_f', 'vertices': 328, 'triangles': 596, 'length_m': 0.48, 'width_m': 0.122, 'height_m': 0.346, 'draught_m': 0.043, 'mailboxes': 27}
{'kind': 'merg', 'vertices': 328, 'triangles': 596, 'length_m': 0.66, 'width_m': 0.143, 'height_m': 0.447, 'draught_m': 0.056, 'mailboxes': 27}
(1872, 2962)
```

**PASS** — exit 0. The first line is the bird's pixel count in each 1024 × 512 texture. An earlier version of this record showed four other counts there. I had typed them from memory and they were wrong; these are the run's.

2. Each model is its real length and inside the bird budget of 300 to 900 triangles.

**PASS** — 56, 51, 48 and 66 cm in the output above, and 572 or 596 triangles with the legs and feet. `generate.py` asserts both. The first build was 8 % too long, because the scale used the poster's nominal span and not the outline's real one; the assert was added with the fix.

3. Every UV lies inside its own atlas cell.

`generate.py` asserts it for every vertex before it writes the mesh. The run in step 1 passed.

**PASS** — by the assert. It was not shown to fail on a deliberately wrong frame.

4. Look at the review sheet: four recognisable ducks, texture registered to the mesh from the side.

From the side and three-quarter the four are distinct and the plumage sits where the drawing puts it: eye on the head, wing patch on the flank, the drake's white bars at the breast. Two faults were fixed on the way: a slab-like neck became a round tube, and dark outline colour along the back went when the textures lost their outlines. One fault remains and is listed: from above, the back is a smear of the flank.

**PASS** — from the side. **Limited** from above.

5. The rig: the exporter accepts it, and each joint pulsed alone moves only what it carries.

```
$ python3 -c "import json; b = json.load(open('wflevels/walden_duck_assets/models.json'))['ducks'][0]; print(b['joints']); print(b['pulse']); print(b['positive_turns'])"
['body', 'leg_l', 'foot_l', 'leg_r', 'foot_r', 'neck', 'neck2', 'head', 'tail']
{'body': {'carries': 314, 'still': 0}, 'tail': {'carries': 20, 'still': 294}, 'neck': {'carries': 100, 'still': 206}, 'neck2': {'carries': 92, 'still': 214}, 'head': {'carries': 84, 'still': 222}, 'leg_l': {'carries': 16, 'still': 298}, 'foot_l': {'carries': 8, 'still': 306}, 'leg_r': {'carries': 16, 'still': 298}, 'foot_r': {'carries': 8, 'still': 306}}
{'head +0.05 turns on Y': {'probe': 'bill', 'moved_mm': [-1.7, 0.0, -41.5]}, 'tail +0.05 turns on Z': {'probe': 'tail tip', 'moved_mm': [4.1, -25.8, 0.0]}, 'leg_l +0.05 turns on Y': {'probe': 'left toe', 'moved_mm': [-31.0, 0.0, 25.8]}, 'body +0.05 turns on Y': {'probe': 'bill', 'moved_mm': [46.3, 0.0, -98.5]}}
```

**PASS** — for the black duck, and the build asserts the same for all four. `pose_chunk.collect()` accepted each rig. Each of nine joints was turned 0.05 turns both ways on X, Y and Z: carried vertices landed on the rigid turn about the hinge, the rest stayed still, and the mesh returned to rest. A nod moves the bill 41.5 mm down with no sideways part. The left toe, on +Y, goes 31 mm back. The rig row of the sheet shows four poses with the hinges marked.

### Checklist

- [x] **Steps recorded.** Five steps above.
- [x] **Tests.** The build's own asserts: copied outlines still in `art.py`, UVs in their cells, 300 to 900 triangles, real length to 1 mm, the exporter's `collect()`, and 54 joint pulses on each duck. No pytest file.
- [x] **Regression guard.** The length assert guards the 8 % scale mistake found in the first build.
- [x] **Baseline failures.** None seen. `task poster-ducks` still passes after `art.py` gained its `outline` option, and `poster.html` and `poster.png` are unchanged.
- [x] **Generated files fresh.** `task walden-ducks` rebuilt the atlas, textures, `.blend`, `models.json` and the sheet after the last edit.
- [ ] **Real target.** Not done. The models have only been rendered in Blender. They have not been exported, cooked or run in the engine, on desktop or on a device.
- [x] **Before and after evidence.** n/a — new assets. The review sheet is the evidence.
- [x] **Shared state restored.** n/a — nothing shared was changed.
- [x] **Docs.** Asset README, this plan, the plan index and the Taskfile description.
- [x] **TODO.** A Done line for the models and an open T3 item for the engine check, both linking this plan.
- [x] **Commits.** The asset directory, `art.py`, the Taskfile entry and this plan, plus hand-staged lines in `TODO.md` and the plan index. The rig came in a second commit.
- [x] **Cleanup.** No worktree. Blender's `.blend1` backup is deleted and ignored. The separate renders are ignored; the sheet holds them.

**Not verified:** the engine. Nothing here proves the UV direction, the texture cook, the triangle cost on Cast1, how the ducks read at pond distance, or that the engine turns each joint the way Blender does. The rigging guide's last step, the same pulse at four actor headings after export, is not done. The plumage colours come from written descriptions, not photographs. The UV assert was never shown to fail.
