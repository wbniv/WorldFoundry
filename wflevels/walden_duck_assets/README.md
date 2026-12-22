# Walden duck assets

[![Review sheet: four textured duck models from the side, three-quarter, above and head-on, with the plumage atlas and mesh counts](review/sheet.png)](review/sheet.png)

Four textured models for the [Walden Pond clock](../../docs/plans/2026-12-22-walden-pond.md),
built from the [duck study](../../docs/reference/duck-research.md):

| Object | Duck | Length | Triangles |
|---|---|---|---|
| `BlackDuck` | American black duck, *Anas rubripes* | 56 cm | 532 |
| `WoodDuckDrake` | Wood duck drake, *Aix sponsa* | 51 cm | 556 |
| `WoodDuckHen` | Wood duck hen, *Aix sponsa* | 48 cm | 556 |
| `MerganserDrake` | Common merganser drake, *Mergus merganser* | 66 cm | 556 |

**Status: first models, reviewed in Blender only.** They have not been exported,
cooked or run in the engine. See the [plan](../../docs/plans/2026-12-23-walden-duck-models.md).

## Build

Run `task walden-ducks` from the repository root. It takes under two minutes.

1. [textures.py](textures.py) runs on the host with Chrome. It draws each duck's
   side view without outlines, bleeds the plumage outward to the edge of its
   cell and packs [walden-ducks-atlas.png](walden-ducks-atlas.png). The single
   ducks at twice the size are in [textures/](textures/). [atlas.json](atlas.json)
   records the cells.
2. [generate.py](generate.py) runs in the Blender container. It lofts each part
   from its outline, maps the texture straight through from the side, writes
   [walden-ducks.blend](walden-ducks.blend) and [models.json](models.json), and
   renders four review views with CPU Cycles.
3. [sheet.py](sheet.py) lays the views out as [review/sheet.png](review/sheet.png).

The outlines and colours come from the poster's drawing code,
[art.py](../../docs/reference/duck-poster/art.py), so the poster, the texture
and the mesh show the same bird. [ducks.py](ducks.py) holds the sizes and the
outlines copied from it, and the build fails if a copy drifts.

## Conventions

- Each duck faces +X with Z up. Its origin is on the waterline under the
  middle of the body, so an actor placed at the pond's height floats at the
  right depth. The draught is 4 to 6 cm.
- Lengths are real, tail tip to bill tip, in metres.
- UV `v` counts from the **top** of the atlas, the World Foundry convention.
  The Blender material flips it for the preview only.
- Vertex groups `body`, `tail`, `neck` and `head` mark the parts for a later
  rig. The bill and crest belong to `head`. [models.json](models.json) gives a
  neck pivot and a head pivot for each duck.

## Known limits

- **One side view per duck.** The back and belly take whatever colour the
  silhouette edge holds, so the pattern seen from above is a smear of the
  flank. A top-view cell would fix it and needs a seam along the wing.
- **No feet, no wings to open, no rig.** The feet are under water in every
  planned shot except clear shallows.
- **The merganser shares the dabblers' hull.** A real merganser rides lower
  and longer.
- **The colours are the poster's**, drawn from written descriptions. Check
  them against photographs before the models go into a level.
- **No ducklings yet.** Will asked for these four.
