# Walden duck assets

[![Review sheet: four textured, rigged duck models from the side, three-quarter, above, posed and head-on, with the plumage atlas and mesh counts](review/sheet.png)](review/sheet.png)

Four textured, POSE-rigged models for the [Walden Pond clock](../../docs/plans/2026-12-22-walden-pond.md),
built from the [duck study](../../docs/reference/duck-research.md):

| Object | Duck | Length | Triangles | Joints |
|---|---|---|---|---|
| `BlackDuck` | American black duck, *Anas rubripes* | 56 cm | 572 | 9 |
| `WoodDuckDrake` | Wood duck drake, *Aix sponsa* | 51 cm | 596 | 9 |
| `WoodDuckHen` | Wood duck hen, *Aix sponsa* | 48 cm | 596 | 9 |
| `MerganserDrake` | Common merganser drake, *Mergus merganser* | 66 cm | 596 | 9 |

**Status: built, rigged and proved in the desktop engine** (Debug build, in the container). Not yet on a device. See [Engine check](#engine-check) below and the [plan](../../docs/plans/2026-12-23-walden-duck-models.md).

## Build

Run `task walden-ducks` from the repository root. It takes under two minutes.

1. [textures.py](textures.py) runs on the host with Chrome. It draws each duck's
   side view without outlines, bleeds the plumage outward to the edge of its
   cell, paints a leg-colour square in the corner and packs
   [walden-ducks-atlas.png](walden-ducks-atlas.png). The single ducks at twice
   the size are in [textures/](textures/). [atlas.json](atlas.json) records the cells.
2. [generate.py](generate.py) runs in the Blender container. It lofts each part
   from its outline, maps the texture straight through from the side, binds the
   skeleton, pulses every joint, writes [walden-ducks.blend](walden-ducks.blend)
   and [models.json](models.json), and renders the review views with CPU Cycles.
3. [sheet.py](sheet.py) lays the views out as [review/sheet.png](review/sheet.png).

The outlines and colours come from the poster's drawing code,
[art.py](../../docs/reference/duck-poster/art.py), so the poster, the texture
and the mesh show the same bird. [ducks.py](ducks.py) holds the sizes and the
outlines copied from it, and the build fails if a copy drifts.

## Conventions

- Each duck faces +X with Z up. Its left is +Y and its right is −Y. The origin
  is on the waterline under the middle of the body, so an actor placed at the
  pond's height floats at the right depth. The hull draws 4 to 6 cm. The feet
  hang lower.
- Lengths are real, tail tip to bill tip, in metres.
- UV `v` counts from the **top** of the atlas, the World Foundry convention.
  The Blender material flips it for the preview only.

## The rig

One skeleton for all four, following [Rigging a character with POSE](../../docs/howto/pose-rigging.md)
and the bind in [Crabs](../crabs/generate.py). Every bone's axes are the
object's, and every bone head is at its hinge. Angles are local X, Y, Z in turns.

| Channel | Joint | Parent | Hinge | A positive turn on Y |
|---|---|---|---|---|
| 0 | `body` | none | Waterline, mid body | Bill goes down: tipping up, or the start of a dive |
| 1 | `leg_l` | `body` | Left hip, inside the hull | Foot swings back: the push |
| 2 | `foot_l` | `leg_l` | Left ankle | Toes swing back and up |
| 3 | `leg_r` | `body` | Right hip | As the left |
| 4 | `foot_r` | `leg_r` | Right ankle | As the left |
| 5 | `neck` | `body` | Base of the neck | Neck leans forward |
| 6 | `neck2` | `neck` | Mid neck | Upper neck bends forward |
| 7 | `head` | `neck2` | Base of the skull | Bill nods down |
| 8 | `tail` | `body` | Root of the tail | Tail drops |

A positive turn on Z swings the tail to the duck's right and turns the head to
its left. The channel order is the exporter's: parents first, siblings by name.
A skin-only block is 27 mailboxes, three for each joint.

Hard parts have one owner: hull, tail, head with bill and crest, each shank,
each foot. Only the neck blends, ring by ring, from `body` through `neck` and
`neck2` to `head`.

**Checked at every build.** The exporter's `collect()` accepts each rig. Each
joint is turned alone by 0.05 turns, both ways, on all three axes: the vertices
it carries must land where a rigid turn about its hinge puts them, to
0.01 mm, every other vertex must stay still, and the mesh must return to
rest. [models.json](models.json) records the pivots, the counts and what a
positive turn does to the bill, the tail tip and the left toe.

## Known limits

- **Not on a device yet.** The desktop engine passes the heading test for the black duck; the other three share its skeleton but were not pulsed there.
- **One side view per duck.** The back and belly take whatever colour the
  silhouette edge holds, so the pattern seen from above is a smear of the
  flank. A top-view cell would fix it and needs a seam along the wing.
- **The web does not fold.** POSE turns joints; closing the toes on the return
  stroke needs toe bones or a morph key.
- **No wings to open.**
- **The merganser shares the dabblers' hull.** A real merganser rides lower
  and longer.
- **The colours are the poster's**, drawn from written descriptions. Check
  them against photographs before the models go into a level.
- **No ducklings yet.** Will asked for these four.

## Engine check

[![Engine capture: the four ducks side by side on the water](review/engine/row-side-low.png)](review/engine/row-side-low.png)

Run `task walden-ducks-engine`. It exports [walden-ducks.blend](walden-ducks.blend)
unchanged through the standard exporter, level compiler and texture cook into
`build/walden-ducks/`, builds the desktop engine in its container, runs
[test_walden_ducks.py](../../tests/test_walden_ducks.py) and writes the captures below.

- [engine/generate.py](engine/generate.py) and [engine/build.sh](engine/build.sh) make the review level.
- [engine/director.py](engine/director.py) writes its zForth director and documents the mailboxes.
- [engine/drive.py](engine/drive.py) runs the engine and takes the captures.
- [engine/model.py](engine/model.py) draws the exported mesh without the engine, for the tests to compare with.

**What it proved on 2026‑12‑23, on the desktop engine only.** The raw output is in the
[plan](../../docs/plans/2026-12-23-walden-duck-models.md#engine-check).

- All four export with no change to the models. UV `v` does count from the top, and each duck wears its own cell.
- A pulse on any of the nine joints turns once with the actor's heading, at 0, +0.25, 0.5 and −0.25 turns.
- A neutral block returns the picture to rest exactly, pixel for pixel.

| Capture | Camera |
|---|---|
| [row-side-low](review/engine/row-side-low.png) | Side on, 0.30 m above the water |
| [row-quarter-low](review/engine/row-quarter-low.png) | Three-quarter, 0.60 m, the Walden plan's eye height |
| [row-quarter-bank](review/engine/row-quarter-bank.png) | Three-quarter, 1.35 m, the plan's first bank height |
| [black duck](review/engine/blackduck-quarter-low.png), [wood drake](review/engine/woodduckdrake-quarter-low.png), [wood hen](review/engine/woodduckhen-quarter-low.png), [merganser](review/engine/merganserdrake-quarter-low.png) | Each alone, three-quarter, 0.60 m, about as close as the engine allows |

**What the captures show**

- **The backs.** Side on they look right. From 0.60 m a pale wedge shows on the back
  behind the neck of all four. It is worst on the merganser, where it has a ragged edge
  and a white fleck sits on the rump. Painting the wing up to the back's outline in the
  existing side view might be enough; that has not been tried.
- **Facets.** POSE meshes are lit face by face, and the exporter refuses smooth normals on
  them, so the pale necks and the merganser's flank show their facets.
- **Nothing nearer than 1 m is drawn.** The engine's near plane is fixed at 1 m, whatever
  the CamShot says. At real size a duck cannot fill the frame, and a level camera less than
  0.58 m above the pond loses the water at the bottom of the picture.
- **Texture memory.** The atlas fills a 1024 × 512 Perm page, 16 bits a pixel in the cooked file.

The two lines above that say the ducks have not been in the engine predate this check.
