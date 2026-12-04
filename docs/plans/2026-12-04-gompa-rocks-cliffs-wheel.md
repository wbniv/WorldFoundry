# Cloudgate Gompa: a real water wheel, modelled rocks and shrubs, textured cliffs

**Status: for review, 2026‑12‑04.** Nothing below is built yet. Three decisions for Will are listed under [Decisions](#decisions).

Will, 2026‑12‑04, looking at gompa16 on cast1:

1. "fix waterwheel"
2. "model rocks and bushes (including textures!!!)"
3. "review the concept artwork and make textures (have codex do it, actually) for the cliff walls. also, you can have more polys so they're not quite so box-like ;-)"

Fog is a separate plan, still to write. Will asked to review a fog plan before any fog work.

## Decisions

| Decision | Options | Recommendation |
|---|---|---|
| D1. What the water wheel should be | **A.** an overshot wheel fed by a wooden flume from the fall · **B.** an undershot wheel at the foot of the fall · **C.** today's place, just made solid | **A**: it reads as a mill at Still-view distance, and the flume explains why the wheel turns |
| D2. Who paints the textures | Codex image generation (Will's ask), Claude models and maps | as asked: Codex paints, Claude models, maps the textures and checks them on cast1 ([Advent precedent](2026-12-01-advent-24-buildings.md)) |
| D3. Texture budget on cast1 | one shared 512 px page for granite + rock + foliage, or a page each | one 512 px page (three 256 px tiles plus a 512 px granite strip), so the level loads one extra texture, not three |

## 1. The water wheel

[![Water wheel: today in the engine, the proposed overshot wheel with a flume, and the three choices](2026-12-04-gompa-rocks-cliffs-wheel/wheel.png)](2026-12-04-gompa-rocks-cliffs-wheel/wheel.html)

**Today** (gompa16, `9a374f55c`): the wheel stands west of the fall, and the water pours through its east paddles. The turn carries that side down, which I checked on two Still-view frames a second apart. But the wheel is a 12-sided rim only 0.2 m deep, with four flat spokes, and it hangs on an axle in the crag with no frame. From the cameras it reads as a wire outline.

**Proposed (D1 = A):**

- **Wheel.** A solid wheel of radius 1.6 m: a 0.35 m rim with an inner ring, 16 buckets angled into the turn, 8 box spokes, a gold hub, and the prayer drum kept on the axle in front.
- **Flume.** A timber flume leaves the fall about 2 m below the brink, carrying a strip of the water. It ends over the wheel's top on the side nearest the fall. A short pour from its lip lands on the buckets, a static translucent strip that uses the streaks' material.
- **Trestle.** A trestle stands on the crag foot, with the bearing at the hub. The axle into the crag stays.
- **Size.** About 300 triangles, against 78 today. Wood tiles come from the existing atlas.
- **Turn.** It stays at 0.06 rev/s, and an overshot wheel's falling side is the one under the flume. The director keeps writing `WaterWheel.b`, and the prayer drum turns with it.

```mermaid
flowchart LR
  F["the fall<br/>(FALL, z0 17)"] --> FL["flume<br/>2 m below the brink"]
  FL --> P["pour onto the buckets<br/>(falling side)"]
  P --> W["wheel turns +b<br/>0.06 rev/s"]
  W --> D["prayer drum on the axle<br/>turns with it"]
  F --> R["rest of the fall<br/>past the wheel into the mist"]
```

## 2. Boulders and shrubs

[![Boulders and shrubs: the concept's lower left, today's boxes in the Still view, the proposed shapes and palettes](2026-12-04-gompa-rocks-cliffs-wheel/rocks.png)](2026-12-04-gompa-rocks-cliffs-wheel/rocks.html)

**Today:** `layout.DECOR` places 41 props, seeded and all standing on the ground since 2026‑12‑04. There are 18 boulders, drawn in `town.py` as grey boxes, and 23 shrubs, drawn as green hexagonal prisms. They use flat atlas colours. The grey and green boxes Will asked about are these.

**Proposed:**

- **Boulders.** Three shared boulder meshes, each 30 to 60 triangles. Each is an irregular rounded polyhedron, seeded, flattened at the base, with one or two crack chamfers. The existing `DECOR` entries keep their positions; their size and heading pick a mesh and its scale, and every boulder is placed as an actor.
- **Shrubs.** Two shared shrub meshes of about 80 triangles each: four or five lumpy domes. One is rhododendron, red to orange; one is juniper, green. Each site picks one from its seed.
- **Grass.** Tufts at the terrace edges, about 12 triangles each, by the low walls. Optional.
- **Textures, from Codex (D2).** A 256 px tiling granite-boulder texture, warm grey with lichen. A 256 px foliage texture with leaves and small flowers, to be tinted red or green. The palettes come from the concept painting (swatches in the mockup).
- **Mapping.** UVs in metres on each mesh, so the textures never stretch, and per-vertex shading for the round look.
- **Cost.** 41 props at about 60 triangles is roughly 2 500 triangles, against about 500 for the boxes today. Draw calls stay flat because the meshes are shared, as the houses are.

## 3. The cliff walls

[![Cliff walls: the concept's pillar, today's boxes, the proposed faceted faces with a granite texture](2026-12-04-gompa-rocks-cliffs-wheel/cliffs.png)](2026-12-04-gompa-rocks-cliffs-wheel/cliffs.html)

**The concept painting** (`2026-12-02-himalayan-monastery-cuckoo-village/village-day.png`): the pillar is tall vertical granite slabs with sharp fracture edges, warm grey to ochre in the sun and cool grey in shadow. There is snow on the ledges and grass on the tops.

**Today:**

- **Shapes.** The rock is axis-aligned boxes (`PILLAR`, `VILLAGE_ROCK`, `FAR` in `layout.py`) and extruded terrace prisms (`BAND_POLY`).
- **Texture.** Every face gets one 64 px rock tile from the procedural atlas, stretched across the face's bounding box.
- **Result.** Big faces blur and small ones streak, and the pillar reads as stacked blocks.

**Geometry: more polygons, in the same footprints.**

- **Facets.** Each vertical rock face is split into 1 to 2 m facets.
- **Jitter.** The inner vertices are pushed in or out by up to 0.35 m, seeded per block. Each facet gets a slight lean, as the slabs in the painting have.
- **Edges and tops.** Top edges are chamfered by 0.3 m, ledge tops break into two or three planes, and a few snow caps sit on the highest ledges.
- **Fixed outlines.** The outline every check uses stays the same. `top_z`, the walkers' supports, the clearance gates and the sightline check all keep reading the boxes in `layout.py`; only the drawn mesh is faceted.
- **Jitter rules.** The jitter never moves a vertex outward past 0.35 m (the clearance margin is 0.6 m). Where a path, house or wheel stands within 1 m, the jitter is zero.
- **Budget.** The rock goes from about 2 000 to 12 000 to 15 000 triangles; cast1's budget is checked in Phase 4.

**Texture: Codex paints, Claude maps.**

- **Tiles.** One tiling 512 px granite texture with vertical fracture lines, from the concept's palette and a crop of the pillar as the reference image. A second, darker 256 px variant for shadowed and lower faces.
- **UVs.** Planar mapping in metres: 1 texture repeat per 4 m, the vertical axis following the slab direction. Each block gets a random offset so the repeat doesn't line up from block to block.
- **Lighting.** It stays prelit-free, as the rest of the level is, so the sun shading still reads on the facets.

```mermaid
flowchart TD
  C["concept crop<br/>(pillar, boulders, shrubs)"] --> X["Codex image generation<br/>prompts in this folder"]
  X --> T["textures: granite 512, granite-dark 256,<br/>boulder 256, foliage 256"]
  T --> K["tileability check<br/>(seams, scale, palette vs the concept)"]
  K --> A["one 512 px texture page<br/>(D3), its own material"]
  G["town.py: faceted rock, boulder and shrub meshes,<br/>UVs in metres"] --> B["build.sh: level, director, .iff"]
  A --> B
  B --> E["engine frames on PC<br/>(Still, Journey, close)"]
  E --> D["cast1: fps and draws<br/>(cost gate)"]
```

## Cost on cast1

Gompa runs at 15.2 ms p50 at the defaults and 21.9 ms at the limits on cast1 (gompa12 record). Expected additions:

| Change | Triangles | Draws | Texture |
|---|---|---|---|
| Wheel, flume, trestle | +250 | +1 | none (atlas wood) |
| Boulders and shrubs | +2 000 | +2 to 5 (shared meshes) | one 512 px page (shared with the cliffs) |
| Faceted rock | +10 000 to 13 000 | same blocks | granite on the same page |

The cliff facets are the risk. If cast1 drops below its 30 fps floor, the facets go only on the faces the Still view and the Journey see closest: the pillar front and the terrace fronts. The far pinnacle and the back faces keep plain boxes.

## Phases

```mermaid
flowchart LR
  P0["0. Review<br/>(D1-D3)"] --> P1["1. Wheel + flume"]
  P0 --> P2["2. Codex textures<br/>(prompts, review)"]
  P2 --> P3["3. Rocks, shrubs,<br/>faceted cliffs"]
  P1 --> P4["4. Build, test,<br/>cast1 cost"]
  P3 --> P4
  P4 --> P5["5. Bundle, APK,<br/>install, Will on the TV"]
```

1. **Wheel** (D1). `town.py` `waterfall()` builds the wheel, flume and trestle, and `layout.py` gains `FLUME`. Test: the flume's lip is over the wheel's falling side, and the wheel is solid (rim depth at least 0.3 m, 16 buckets).
2. **Codex textures.** Write the prompts and the reference crops, run Codex, and review the tiles side by side with the concept before mapping.
3. **Rocks, shrubs and cliffs.**
   - `town.py`: boulder and shrub meshes from `DECOR`, the faceting of the rock blocks and terrace fronts, and UVs in metres.
   - `generate.py` and `materials.py`: the new texture page and material.
   - Tests: no facet vertex is more than 0.35 m outside its block; no facet comes within 1 m of a path, house or wheel slot; every boulder and shrub stands on the ground (the existing props test).
4. **Build and checks.**
   - `build.sh`, with clearance (head 1.52 m, Journey 1.34 m) as the gate.
   - The suite, the VM verifier and the mockup checks (sightlines 16/16).
   - cast1 profile at the defaults and at the limits.
5. **Ship.** Repack the bundle, build the APK, install on cast1, and show Will.

## Verification

1. `python3 docs/plans/2026-12-04-gompa-rocks-cliffs-wheel/build_mockups.py` writes the three mockups and their PNGs, each under 512 KB.
2. After phase 4: `scripts/in-linux-container.sh python3 -m pytest -q tests/test_monastery_village.py tests/test_monastery_props_on_ground.py tests/test_monastery_layout.py tests/test_monastery_tower_crown.py`, all passing, and `tests/verify_monastery_village_forth.py` with 0 mismatches.
3. After phase 4: `bash wflevels/monastery_village/build.sh` passes the clearance gates. Engine frames of the Still view, the Journey past the waterfall (10:04:45) and the village (10:01:54) sit beside the mockups.
4. After phase 4: cast1 profile at the defaults and at Houses 24 / Prayer wheels 500. Record the fps; 30 is the floor.

## Files

[`2026-12-04-gompa-rocks-cliffs-wheel/`](2026-12-04-gompa-rocks-cliffs-wheel/):

- `wheel.html`, `rocks.html`, `cliffs.html` and their PNGs: the mockups.
- `build_mockups.py`: builds them.
- `src-today-*.png`: the engine crops they embed, from gompa16 frames.
