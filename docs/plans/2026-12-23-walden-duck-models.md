# Walden duck models and textures

**Status: built, POSE-rigged and proved in the desktop engine, 2026‑12‑23.** [Review sheet](../../wflevels/walden_duck_assets/review/sheet.png) · [asset README](../../wflevels/walden_duck_assets/README.md). Not yet on a device.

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
- [x] **Real target.** The desktop engine, Debug build, in the container: `task walden-ducks-engine`, recorded under Engine check below. No device yet; that comes with the [Walden Ducks level](2026-12-23-walden-ducks-level.md).
- [x] **Before and after evidence.** n/a — new assets. The review sheet is the evidence.
- [x] **Shared state restored.** n/a — nothing shared was changed.
- [x] **Docs.** Asset README, this plan, the plan index and the Taskfile description.
- [x] **TODO.** A Done line for the models and an open T3 item for the engine check, both linking this plan.
- [x] **Commits.** The asset directory, `art.py`, the Taskfile entry and this plan, plus hand-staged lines in `TODO.md` and the plan index. The rig came in a second commit.
- [x] **Cleanup.** No worktree. Blender's `.blend1` backup is deleted and ignored. The separate renders are ignored; the sheet holds them.

**Not verified:** the engine. Nothing here proves the UV direction, the texture cook, the triangle cost on Cast1, how the ducks read at pond distance, or that the engine turns each joint the way Blender does. The rigging guide's last step, the same pulse at four actor headings after export, is not done. The plumage colours come from written descriptions, not photographs. The UV assert was never shown to fail.

## Engine check

Added 2026‑12‑23, after the steps above. It covers what they list as not verified: the export,
the UV direction, the texture cook, and the rigging guide's pulse at four actor headings. How to
run it, the captures and what they show are in the
[asset README](../../wflevels/walden_duck_assets/README.md#engine-check).

**Method.** The committed `.blend` goes through the standard exporter, level compiler and texture
cook into a review level. The [test](../../tests/test_walden_ducks.py) drives that level in the
desktop dev engine and compares each capture with a drawing of the exported mesh made
[without the engine](../../wflevels/walden_duck_assets/engine/model.py). A "wrong" pixel differs by
more than 64 of 255 in some channel. Rejected: judging the captures by eye, which cannot tell a heading
applied once from one applied twice.

6. The four models export, cook and load, and the engine accepts every pose.

```
$ task walden-ducks-engine
Exported 17 objects to /src/build/walden-ducks/walden_ducks/walden_ducks.lev; 6 mesh references, 6 files written
✓ built /src/build/walden-ducks/walden_ducks.iff (1142784 bytes)
✓ built /src/build/walden-ducks/walden_ducks-standalone.iff (1146880 bytes)
…
row-side-low.png  1434 x 322 px, nearest point 2.04 m from the camera
row-quarter-low.png  1151 x 393 px, nearest point 1.57 m from the camera
row-quarter-bank.png  1295 x 484 px, nearest point 1.66 m from the camera
blackduck-quarter-low.png  452 x 334 px, nearest point 1.06 m from the camera
woodduckdrake-quarter-low.png  416 x 326 px, nearest point 1.09 m from the camera
woodduckhen-quarter-low.png  398 x 313 px, nearest point 1.10 m from the camera
merganserdrake-quarter-low.png  518 x 374 px, nearest point 1.02 m from the camera
deform-block status: [0.0, 0.0, 0.0, 0.0]
engine log trouble: []
```

**PASS** — exit 0. A status of 0 is an accepted pose. The Debug engine logged no assertion.

7. Each duck wears its own cell the right way up, and named colours land on the named parts.

```
duck            side   IoU     wrong px   flipped v   next cell   colour error /255
BlackDuck       right 1.0000       181        9195       21231          7.6
BlackDuck       left  1.0000       181        9195       21231          7.6
WoodDuckDrake   right 1.0000      1503       22599       19725         11.1
WoodDuckDrake   left  1.0000      1503       22599       19724         11.1
WoodDuckHen     right 1.0000       441        7006       21223          9.1
WoodDuckHen     left  1.0000       441        7006       21223          9.1
MerganserDrake  right 1.0000      1232       32453       38367          8.6
MerganserDrake  left  1.0000      1232       32453       38367          8.6

duck            part        painted              engine median
BlackDuck       legs   #c8502a [200.  80.  42.] [199.  80.  40.] from 863 px
BlackDuck       bill   #b3a437 [179. 164.  55.] [175. 159.  48.] from 182 px
WoodDuckDrake   legs   #c9a23a [201. 162.  58.] [199. 159.  56.] from 806 px
WoodDuckDrake   eye    #c8201a [200.  32.  26.] [172.   27.   20.5] from 22 px within 7 px of the pupil
WoodDuckHen     legs   #9a8a4a [154. 138.  74.] [151. 135.  72.] from 709 px
MerganserDrake  legs   #d2402a [210.  64.  42.] [207.  64.  40.] from 1196 px
MerganserDrake  bill   #d2402a [210.  64.  42.] [207.  63.  40.] from 144 px
```

**PASS** — the engine's outline matches the exported mesh, and the mismatch grows 15 to 51 times if `v`
is flipped. The part colours are read from the engine's pixels. Only leg and foot vertices sample the corner
square, checked in the exported files. The cooked texture holds 5 bits a channel, hence the small offsets.
The mismatched pixels on the wood drake fall from 1503 to 555 when the prediction is shifted by one texel
across and half a texel down, about 1 mm on the bird. The cause of that shift was not traced.

8. The guide's step 5: a pulse of 0.05 turns on the black duck, at four actor headings.

```
joint  heading   expected mm (x, y, z)      measured mm, - along the view   best field turn   wrong px at heading / 0 / twice
tail   +0.00   (   4.1,  -25.8,    0.0)   (   4.9,  -25.0,      -)   +0.000            96 / 96 / 96
tail   +0.25   (  25.8,    4.1,    0.0)   (  25.0,    4.9,      -)   +0.250            96 / 865 / 513
tail   +0.50   (  -4.1,   25.8,    0.0)   (  -4.9,   25.0,      -)   +0.500            96 / 920 / 920
tail   -0.25   ( -25.8,   -4.1,    0.0)   ( -25.0,   -4.9,      -)   -0.250            96 / 513 / 865
leg_l  +0.00   ( -27.1,    0.0,   30.7)   ( -28.3,    0.9,      -)   +0.000            61 / 61 / 61
leg_l  +0.25   (  -0.0,  -27.1,   30.7)   (  -0.9,  -28.3,      -)   +0.250            61 / 1513 / 1309
leg_l  +0.50   (  27.1,   -0.0,   30.7)   (  28.3,   -0.9,      -)   +0.500            61 / 1060 / 1060
leg_l  -0.25   (  -0.0,   27.1,   30.7)   (   0.9,   28.3,      -)   -0.250            61 / 1309 / 1513
head   +0.00   (  -1.7,    0.0,  -41.5)   (  -1.5,      -,  -40.8)   +0.000            179 / 179 / 179
head   +0.25   (  -0.0,   -1.7,  -41.5)   (     -,   -1.5,  -40.8)   +0.250            179 / 1005 / 1367
head   +0.50   (   1.7,   -0.0,  -41.5)   (   1.5,      -,  -40.8)   +0.500            179 / 1857 / 1857
head   -0.25   (  -0.0,    1.7,  -41.5)   (     -,    1.5,  -40.8)   -0.250            179 / 1367 / 1005
```

**PASS** — measured points are within 1.3 mm of expected, about one pixel. The third column of numbers is the
turn, out of 24 tried, that best reproduces the capture: it is the heading every time. The last column
compares turning the displacement once, never and twice. A camera cannot see along its own axis, so that
part is marked `-`.

9. All 27 channels, one at a time, at the same four headings, and a neutral block afterwards.

```
heading  joint    wrong pixels against the right pose / the rest pose / the opposite turn, for X, Y, Z
+0.00    body    39/1861/2693   26/3437/4931   20/2737/4024
+0.00    leg_l   29/159/186   32/209/233   31/106/130
+0.00    foot_l  30/63/65   30/138/152   31/61/82
+0.00    leg_r   29/153/179   30/205/251   31/121/161
+0.00    foot_r  31/65/59   29/138/178   31/69/94
+0.00    neck    34/568/814   30/627/961   29/384/528
+0.00    neck2   33/335/582   35/423/560   26/293/415
+0.00    head    31/158/268   31/285/374   26/259/356
+0.00    tail    31/58/88   31/183/239   31/173/224
+0.00    rest    31 against the model; 0 pixels differ after 27 pulses
+0.25    body    17/1751/2533   20/2880/4236   28/2689/4048
+0.25    leg_l   25/181/211   24/223/263   23/104/211
+0.25    foot_l  23/75/98   21/154/187   23/65/94
+0.25    leg_r   24/149/227   23/223/235   21/119/189
+0.25    foot_r  23/63/102   24/166/181   23/73/84
+0.25    neck    19/513/728   18/474/734   27/366/469
+0.25    neck2   19/353/534   27/338/442   21/272/318
+0.25    head    17/154/244   24/227/295   29/235/289
+0.25    tail    23/61/85   23/164/232   23/170/243
+0.25    rest    23 against the model; 0 pixels differ after 27 pulses
+0.50    body    28/2498/3573   41/3780/5210   42/3120/4562
+0.50    leg_l   46/344/335   44/325/293   44/205/314
+0.50    foot_l  44/144/211   44/154/228   45/106/160
+0.50    leg_r   45/265/274   44/266/282   43/221/318
+0.50    foot_r  45/121/188   45/144/230   45/110/158
+0.50    neck    39/927/1358   42/953/1425   32/637/819
+0.50    neck2   38/550/867   37/647/830   41/464/645
+0.50    head    35/256/384   38/472/595   45/398/559
+0.50    tail    45/49/56   45/83/91   45/61/90
+0.50    rest    45 against the model; 0 pixels differ after 27 pulses
-0.25    body    39/2594/3607   34/3307/4570   40/3051/4651
-0.25    leg_l   32/293/295   32/259/325   33/186/321
-0.25    foot_l  33/121/199   34/122/195   33/92/162
-0.25    leg_r   32/289/343   32/285/331   33/210/331
-0.25    foot_r  33/122/216   32/126/196   33/95/157
-0.25    neck    40/920/1468   29/833/1232   34/660/885
-0.25    neck2   38/530/924   34/551/739   40/511/650
-0.25    head    37/206/382   38/420/535   33/420/555
-0.25    tail    33/37/41   33/42/44   33/57/61
-0.25    rest    33 against the model; 0 pixels differ after 27 pulses

6 passed in 1045.85s (0:17:25)
```

**PASS** — the first number of each three is the error against the right pose, and it stays at the level of
the rest picture. A tail pulse at −0.25 turns is nearly edge-on to this camera and proves little there; step 8
covers it. The neutral block gives back the identical picture.

**A fault met on the way.** The first run stopped the engine with an assertion in `LookUp()`
(`movecam.cc:145`). The camera's six mailboxes had arrived on different ticks and left it straight above
its target for a moment. The review level now takes the camera up in one step. A Walden camera must
never look straight down.

**Still not verified:** any device, WebGL or Metal; triangle cost and frame rate; mipmaps, for which the atlas
cells have no gutters; the pulse table on the other three ducks, which share the rig and were checked at rest;
and the plumage against photographs.
