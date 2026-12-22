# Walden duck models and textures

**Status: first models built 2026‑12‑23, reviewed in Blender only.** [Review sheet](../../wflevels/walden_duck_assets/review/sheet.png) · [asset README](../../wflevels/walden_duck_assets/README.md). Not yet exported, cooked or run in the engine.

## Context

Will, 2026‑12‑23, after the [duck study](2026-12-23-walden-ducks-study.md): "make models and textures for: American black duck 56 cm, Wood duck, drake 51 cm, Wood duck, hen 48 cm, Common merganser 66 cm".

The [Walden Pond clock](2026-12-22-walden-pond.md) budgets 300 to 900 triangles for each bird and one shared quadrant of a texture page for all its actors. Its level directory does not exist yet, so the ducks are a standalone asset like [`discus_asset`](../../wflevels/discus_asset/README.md) and [`cuckoo_village_assets`](../../wflevels/cuckoo_village_assets/README.md).

## Approach

**The poster's drawing is the pattern for everything.** [`art.py`](../reference/duck-poster/art.py) already draws each duck from the side as outlines for the body, tail, neck, head, bill and crest. The texture is that drawing without its outlines. The mesh is those same outlines given thickness. The texture is then mapped straight through from the side, so it registers exactly.

- [`wflevels/walden_duck_assets/ducks.py`](../../wflevels/walden_duck_assets/ducks.py): the four sizes, the outlines and the texture frame.
- [`textures.py`](../../wflevels/walden_duck_assets/textures.py): renders each side view in Chrome, fills everything outside the bird with the nearest plumage colour, packs a 1024 × 512 atlas of four 512 × 256 cells.
- [`generate.py`](../../wflevels/walden_duck_assets/generate.py): in the Blender container, lofts an elliptical ring at each station along each outline, runs a round tube up the neck, scales the bird to its real length, writes the `.blend`, the counts and four Cycles renders.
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
- Feet, opening wings and a POSE rig for neck and head.
- Ducklings, and a hull of its own for the merganser.
- Checking the plumage colours against photographs.

## Verification

1. `task walden-ducks` builds the atlas, the meshes and the sheet, and its own checks pass.

```
$ task walden-ducks
{"black": 199219, "wood_m": 204844, "wood_f": 201379, "merg": 198195}
00:05.352  render           | Saved: '/src/wflevels/walden_duck_assets/review/side.png'
00:32.769  render           | Saved: '/src/wflevels/walden_duck_assets/review/quarter.png'
00:49.276  render           | Saved: '/src/wflevels/walden_duck_assets/review/top.png'
00:52.736  render           | Saved: '/src/wflevels/walden_duck_assets/review/front.png'
(1872, 2498)
```

**PASS** — exit 0. The first line is the bird's pixel count in each 1024 × 512 texture. The outline-drift check, the UV check and the size checks all sit in this run.

2. Each model is its real length and inside the bird budget of 300 to 900 triangles.

```
{'kind': 'black', 'vertices': 282, 'triangles': 532, 'length_m': 0.56, 'width_m': 0.144, 'height_m': 0.294, 'draught_m': 0.048, ...}
{'kind': 'wood_m', 'vertices': 296, 'triangles': 556, 'length_m': 0.51, 'width_m': 0.13, 'height_m': 0.282, 'draught_m': 0.046, ...}
{'kind': 'wood_f', 'vertices': 296, 'triangles': 556, 'length_m': 0.48, 'width_m': 0.122, 'height_m': 0.265, 'draught_m': 0.043, ...}
{'kind': 'merg', 'vertices': 296, 'triangles': 556, 'length_m': 0.66, 'width_m': 0.143, 'height_m': 0.343, 'draught_m': 0.056, ...}
```

**PASS** — 56, 51, 48 and 66 cm, as asked. 532 or 556 triangles each. `generate.py` asserts both, so a wrong size stops the build. The first build was 8 % too long, because the scale used the poster's nominal span and not the outline's real one; the assert was added with the fix.

3. Every UV lies inside its own atlas cell.

`generate.py` asserts it for every vertex before it writes the mesh. The run in step 1 passed.

**PASS** — by the assert. It was not shown to fail on a deliberately wrong frame.

4. Look at the review sheet: four recognisable ducks, texture registered to the mesh from the side.

Read at 1400 px wide. From the side and three-quarter the four are distinct and the plumage sits where the drawing puts it: eye on the head, wing patch on the flank, the drake's white bars at the breast. Two faults were fixed on the way: a slab-like neck became a round tube, and dark outline colour along the back went when the textures lost their outlines. One fault remains and is listed: from above, the back is a smear of the flank.

**PASS** — from the side. **Limited** from above.

### Checklist

- [x] **Steps recorded.** Four steps above.
- [x] **Tests.** The build's own asserts: copied outlines still in `art.py`, UVs in their cells, 300 to 900 triangles, real length to 1 mm. No pytest file.
- [x] **Regression guard.** The length assert guards the 8 % scale mistake found in the first build.
- [x] **Baseline failures.** None seen. `task poster-ducks` still passes after `art.py` gained its `outline` option, and `poster.html` and `poster.png` are unchanged.
- [x] **Generated files fresh.** `task walden-ducks` rebuilt the atlas, textures, `.blend`, `models.json` and the sheet after the last edit.
- [ ] **Real target.** Not done. The models have only been rendered in Blender. They have not been exported, cooked or run in the engine, on desktop or on a device.
- [x] **Before and after evidence.** n/a — new assets. The review sheet is the evidence.
- [x] **Shared state restored.** n/a — nothing shared was changed.
- [x] **Docs.** Asset README, this plan, the plan index and the Taskfile description.
- [x] **TODO.** A Done line for the models and an open T3 item for the engine check, both linking this plan.
- [x] **Commits.** One commit of the new asset directory, `art.py`, the Taskfile entry and this plan, plus hand-staged lines in `TODO.md` and the plan index.
- [x] **Cleanup.** No worktree. Blender's `.blend1` backup is deleted and ignored. The four separate renders are ignored; the sheet holds them.

**Not verified:** the engine. Nothing here proves the UV direction, the texture cook, the triangle cost on Cast1 or how the ducks read at pond distance. The plumage colours come from written descriptions, not photographs. The UV assert was never shown to fail.
