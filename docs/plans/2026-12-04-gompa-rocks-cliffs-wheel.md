# Cloudgate Gompa: a real water wheel, modelled rocks and shrubs, and painted textures for the whole level

**Status: in progress, 2026‑12‑04.** Built and pushed (`db87ec88c`): the overshot wheel with its flume (phase 1), the chorten ring removed and the Prayer wheels maximum at 234 (section 6), and all 24 Codex source textures (phase 2's images; see [Progress](#progress)). Still to build: phase 2's packing and phase 3. Will chose the overshot wheel (D1 = A) and gave the level three extra texture pages (D3), spending some of them on more detailed textures for the clock face and the house walls and roofs ([section 4](#4-more-detailed-clock-face-house-walls-and-roofs)) and on the stairs ([section 5](#5-the-stairs)). Codex paints every texture. The chorten's ring of prayer wheels goes and the Prayer wheels maximum drops to 234 ([section 6](#6-no-ring-of-prayer-wheels-round-the-chorten)), and a sweep of the level found the other flat or under-textured surfaces ([section 7](#7-sweep-surfaces-still-flat-or-under-textured)).

Will, 2026‑12‑04, looking at gompa16 on cast1:

1. "fix waterwheel"
2. "model rocks and bushes (including textures!!!)"
3. "review the concept artwork and make textures (have codex do it, actually) for the cliff walls. also, you can have more polys so they're not quite so box-like ;-)"

Fog is a separate plan, still to write. Will asked to review a fog plan before any fog work.

## Decisions

| Decision | Options | Will's answer, 2026‑12‑04 |
|---|---|---|
| D1. What the water wheel should be | **A.** an overshot wheel fed by a wooden flume from the fall · **B.** an undershot wheel at the foot of the fall · **C.** today's place, just made solid | **"A"** |
| D2. Who paints the textures | Codex image generation, Claude models and maps | **"codex to paint all textures"**: every texture in this plan is Codex's. Claude models, maps the textures and checks them on cast1 ([Advent precedent](2026-12-01-advent-24-buildings.md)). No procedural tiles: the wood and gold the wheel uses and the stone the stairs use are painted too |
| D3. Texture budget on cast1 | one shared 512 px page, or more | **"give it 3 extra texture pages and while we're at it, spend some of it on more detailed textures of clock face and house walls and roofs"**: three extra 1024 × 1024 pages ([Texture pages](#texture-pages)) |

## 1. The water wheel

[![Water wheel: today in the engine, the proposed overshot wheel with a flume, and the three choices](2026-12-04-gompa-rocks-cliffs-wheel/wheel.png)](2026-12-04-gompa-rocks-cliffs-wheel/wheel.html)

**Today** (gompa16, `9a374f55c`): the wheel stands west of the fall, and the water pours through its east paddles. The turn carries that side down, which I checked on two Still-view frames a second apart. But the wheel is a 12-sided rim only 0.2 m deep, with four flat spokes, and it hangs on an axle in the crag with no frame. From the cameras it reads as a wire outline.

**Decided (D1 = A):**

- **Wheel.** A solid wheel of radius 1.6 m: a 0.35 m rim with an inner ring, 16 buckets angled into the turn, 8 box spokes, a gold hub, and the prayer drum kept on the axle in front.
- **Flume.** A timber flume leaves the fall about 2 m below the brink, carrying a strip of the water. It ends over the wheel's top on the side nearest the fall. A short pour from its lip lands on the buckets, a static translucent strip that uses the streaks' material.
- **Trestle.** A trestle stands on the crag foot, with the bearing at the hub. The axle into the crag stays.
- **Size.** About 300 triangles, against 78 today. Its timber is a Codex tile on the permanent page.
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
- **Textures, from Codex (D2).** A 256 px tiling granite-boulder texture, warm grey with lichen, and 256 px rhododendron and juniper foliage tiles, on the permanent page (see [Texture page](#texture-page)). The palettes come from the concept painting (swatches in the mockup).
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

- **Tiles.** On (see [Texture pages](#texture-pages)): a tiling 1024 × 512 granite texture with vertical fracture lines, from the concept's palette and a crop of the pillar as the reference image, and a darker 512 px variant for shadowed and lower faces.
- **UVs.** Planar mapping in metres: 1 texture repeat per 4 m, the vertical axis following the slab direction. Each block gets a random offset so the repeat doesn't line up from block to block.
- **Lighting.** It stays prelit-free, as the rest of the level is, so the sun shading still reads on the facets.

```mermaid
flowchart TD
  C["concept crops<br/>(pillar, boulders, shrubs,<br/>clock face, houses, stairs)"] --> X["Codex image generation<br/>prompts in this folder"]
  X --> T["every texture: granite, boulders, foliage,<br/>clock face, house walls, roofs, stairs, wheel timber"]
  T --> K["tileability check<br/>(seams, scale, palette vs the concept)"]
  K --> A["one permanent texture page<br/>within the 64 MB arena"]
  G["town.py: faceted rock, boulder and shrub meshes,<br/>UVs in metres"] --> B["build.sh: level, director, .iff"]
  A --> B
  B --> E["engine frames on PC<br/>(Still, Journey, close)"]
  E --> D["cast1: fps and draws<br/>(cost gate)"]
```

## 4. More detailed clock face, house walls and roofs

These share the permanent texture page with the rest of the village.

- **Clock face.** Today the dial is a cream disc with gold discs for numerals and plain hands (`town.py` `Dial`, `DialLit`). Codex paints a 1024 × 1024 dial: an ivory enamel face with painted Roman or Tibetan numerals, a gold chapter ring, a lotus or eight-auspicious-symbol centre and fine minute marks, from the concept's dial. It maps onto the dial disc as one textured face, replacing the numeral discs. The lit-at-night dial (`DialLit`) uses the same texture, brightened. Hour and minute hands become shaped gold hands painted on a small strip of the same page.
- **House walls.** Today the walls are one flat whitewash tile. Codex paints a 512 px whitewashed stone wall (rough lime render over coursed stone, a soft dirt line at the foot) and a 512 px window-frame strip with dark red frames, the black trapezoid surround of Tibetan houses and wooden lintels. The four house meshes take UVs in metres, so the courses keep one scale on every shape.
- **Roofs.** Today they are flat dark-red slabs. Codex paints a 512 px roof-edge strip (the red-brown parapet band with its timber ends, as in the concept) and a 256 px flat-roof top (packed earth, a few stones, prayer-flag stubs). The byre and the stable take the same tiles.
- **Unchanged.** The house shapes, sites, lights and the Houses setting stay as they are. The window glow at night keeps its own lit material.

## 5. The stairs

Will: "see what you can do about the stairs, too. spend some texture space on them and follow the concept art more closely given extra texture space".

**The concept painting:** the switchback stair to the courtyard is dressed grey stone. Its treads are worn, its risers show their courses, and low stone parapets run along the open side with a capstone. Prayer wheels and small lamps sit at the landings. The village's own flights are rough stone steps between drystone walls.

**Today:**

- **Switchback stair** (`town.py` `stair()`). Plain 'stone' boxes, one per step, with a white box as the parapet.
- **Village flights.** Plain stone prisms.
- **Texture.** All of it uses the same procedural stone tile as the courtyard.

**Proposed:**

- **Textures (permanent page, Codex).** A 512 px tread-and-riser tile (worn dressed stone, a darker riser with a shadowed lip) and a 256 px parapet stone (coursed, with a capstone strip). The village flights get a rougher 256 px rubble-step tile.
- **Shapes.** Each step gets a 3 cm overhanging nosing, which casts the riser shadow the painting shows. The white parapet becomes a stone parapet 0.75 m high with a 0.08 m capstone that overhangs both faces. Landings get a flagstone top. Small stone posts stand at the turns, where the 28 stair wheels already are.
- **Village flights.** Rubble steps with low drystone cheek walls on the downhill side.
- **Unchanged.** Every tread keeps its height and position (`FLIGHTS`, `LANDINGS`, `STEP_RISE`), so the walkers' paths and the director are untouched. The cheek walls stand outside the 0.5 m half-width the walkers use. The no-face-in-a-terrace-top test (the stair flicker fix) keeps guarding the foot.
- **Cost.** About +1 500 triangles (nosings, capstones, posts).

## 6. No ring of prayer wheels round the chorten

Will: "remove the prayer wheels in a circle".

**Today:**

- **The ring.** `WHEEL_RUNS` puts a ring of wheels round the chorten on the monastery top (`CHORTEN_RING`). After the slot filter, 35 of them are placed.
- **Default 108.** The default is whole runs: 45 on the courtyard front's outer row, 28 up the stair and the 35 of the ring.
- **Slots.** 528 slots exist in all, and the setting shows the first 500 (range 0–500).

**Change** (Will: "drop to 228ish"):

- **Ring.** Drop the ring from `WHEEL_RUNS`. The chorten stays, with its clear walk round it.
- **Maximum 234.** The Prayer wheels setting's maximum falls from 500 to **234**, the whole-run boundary nearest "228ish". With the ring gone, the runs in placement order add up to:

| Wheels | Run |
|---|---|
| 45 | the courtyard front, outer row |
| 73 | the stair, right-hand side going up |
| 88 | the kora: courtyard west edge |
| 97 | the kora: hall west wall |
| 127 | the kora: behind the hall |
| 137 | the kora: hall front, east of the door |
| 143 | the kora: hall front, west of the door |
| 188 | the courtyard front, inner row |
| **234** | the kora: its north wall, outer row |
| 258 | lane C (the first village lane: no longer placed) |

  At 234 every wheel stands on the monastery top or the stair. The village lanes and the gatehouse ledge lose their wheels (there were 266 of them). No new gallery is needed.

- **Default 108, kept.** 108 falls partway along "the kora: behind the hall" (97 + 11). Today's check 5 wants the default to end at a run boundary; I'd relax it for this one run, which is behind the hall and out of the main views. The alternatives are a default of 97 or 127, both whole runs. Will's call; the recommendation is to keep 108.
- **Settings object.** `monasterysettings.oas` changes the Prayer wheels range to 0–234 and its help text. The `.ht` and `.oad` regenerate, and so do the phone's capabilities (`settings-capabilities.json`). A device whose saved value is above 234 clamps to 234.
- **Consequences.**
  - Every wheel index after the stair run shifts, so `WHEELS`, the wheel passes, the cost-cut chunks and turners, the actor map and the director all regenerate. The director shrinks, because the village lanes' passes go.
  - The mockup's checks 5, 6, 7 and 16, the props test and `test_settings_switch_whole_sites_and_nothing_moves` (it sets 500) are updated and re-run.
  - Cast1 gets cheaper at the limit: 234 wheels against 500, which was the 21.9 ms case.
  - Villagers walking the lanes no longer turn wheels; those on the kora still do.

## 7. Sweep: surfaces still flat or under-textured

Will: "sweep level for all untextured surfaces; what are they?" Every face of every model, grouped by its atlas colour, with its drawn area (`town.build()`, 2026‑12‑04).

Strictly, almost everything is untextured. Only three things carry painted textures today: the sky dome (a painted panorama), the prayer flags (`flags.tga`) and the yaks (their own painted sheet with five coats). Every other surface gets one procedural 64 px atlas tile per colour, stretched across each face.

| Surface (colour key) | Area | Where | Plan |
|---|---|---|---|
| rock, rockdark | 21 000 m² | pillar, crags, far pinnacle, boulders | granite (section 3), boulders (section 2) |
| stone | 9 200 m² | terrace walls, low drystone walls, stair, chimneys | drystone for terrace walls and low walls; stair stone (section 5) |
| wallshade, earth | 7 300 m² | terrace sides and tops | sides: drystone, faceted with the cliffs; tops: earth-and-grass tile with tufts |
| white | 3 700 m² | monastery hall, gatehouse, chorten, house walls | whitewashed hall and chorten render; house walls (section 4) |
| darkred | 2 500 m² | hall band, house bands, gatehouse, bridge posts | painted frieze for the hall band (the concept's red band with gold motifs); house band |
| roofred | 2 100 m² | house, gatehouse and stable roofs, wheel roofs | roof edge and top (section 4) |
| gold | 1 100 m² | eaves, dome, horns, hub, trims | gold trim strip and gilded dome |
| court | 260 m² | courtyard floor | flagstones |
| wood, darkwood | 670 m² | bridge planks and rails, doors, stable, flag poles, wheel | timber, planks and door tiles |
| snow | 390 m² | snowcaps | snow-with-rock tile |
| cream, dark | 130 m² | dial, hands, windows | clock face (section 4); windows on |
| red, gold (drums) | small, × 500 | the prayer-wheel drums and their roofs (resting chunks and turners) |  a 256 px drum wrap, red with gold bands and a painted mantra (*om mani padme hum*) |
| robes, skin, cymbals, brass | small | dancers (masks, robes, hats), drummer, cymbalist, herder, villagers, vultures |  a 512 px cast strip of brocade robe, felt, skin, mask and brass tiles. These figures are small on screen, so this is the first thing to drop if the page overflows |
| cloud, water, foam, glow | — | clouds and mist, the waterfall, lit windows and lamps | unchanged: translucent or prelit materials, not surfaces |
| sky, flags, yaks | — | the sky dome, the prayer flags, the yaks | already painted textures; unchanged |

The larger surfaces also use drystone, earth, snow, hall whitewash, frieze, flagstones, gilding, timber and the prayer-wheel drum texture. All of these share one permanent page.

## Texture page

The current candidate packs the 24 Codex images and the existing level textures into a single 4096 × 4096 permanent page. Twelve prominent surface tiles are up to 1024 pixels; the other source tiles are up to 512 pixels. The 16-bit page is stored inside the level, and the engine arena remains fixed at 64 MB. Device testing determines whether this balance leaves enough room and performs adequately.

## Cost on cast1

Gompa runs at 15.2 ms p50 at the defaults and 21.9 ms at the limits on cast1 (gompa12 record). Expected additions:

| Change | Triangles | Draws | Texture |
|---|---|---|---|
| Wheel, flume, trestle | +250 | +1 | single permanent page (wheel timber) |
| Boulders and shrubs | +2 000 | +2 to 5 (shared meshes) | single permanent page (shared with the cliffs) |
| Faceted rock | +10 000 to 13 000 | same blocks | granite on the permanent page |
| Clock face, house walls, roofs | +100 (dial disc, hands) | +2 to 3 (two new materials) | single permanent page |
| Stairs (nosings, capstones, posts, cheek walls) | +1 500 | same | single permanent page |

The cliff facets are the risk. If cast1 drops below its 30 fps floor, the facets go only on the faces the Still view and the Journey see closest: the pillar front and the terrace fronts. The far pinnacle and the back faces keep plain boxes.

## Phases

```mermaid
flowchart LR
  P0["0. Review<br/>(decided)"] --> P1["1. Wheel + flume"]
  P0 --> P2["2. Codex textures<br/>(prompts, review)"]
  P2 --> P3["3. Rocks, shrubs, faceted cliffs,<br/>clock face, houses, stairs,<br/>the sweep's surfaces; no chorten ring"]
  P1 --> P4["4. Build, test,<br/>cast1 cost"]
  P3 --> P4
  P4 --> P5["5. Bundle, APK,<br/>install, Will on the TV"]
```

1. **Wheel** (D1). `town.py` `waterfall()` builds the wheel, flume and trestle, and `layout.py` gains `FLUME`. Test: the flume's lip is over the wheel's falling side, and the wheel is solid (rim depth at least 0.3 m, 16 buckets).
2. **Codex textures.** Use the 24 Codex-generated source images and fit them together on one permanent texture page within cast1’s unchanged 64 MB engine arena. Review the tiles and the rendered level against the concept.
3. **Rocks, shrubs and cliffs.**
   - `town.py`: boulder and shrub meshes from `DECOR`, the faceting of the rock blocks and terrace fronts, the textured dial and hands, the house walls, windows and roofs, the stairs' nosings, parapets and posts, and UVs in metres.
   - `generate.py` and `materials.py`: the single permanent texture page and its materials.
   - Tests: no facet vertex is more than 0.35 m outside its block; no facet comes within 1 m of a path, house or wheel slot; every boulder and shrub stands on the ground (the existing props test).
4. **Build and checks.**
   - `build.sh`, with clearance (head 1.52 m, Journey 1.34 m) as the gate.
   - The suite, the VM verifier and the mockup checks (sightlines 16/16).
   - cast1 profile at the defaults and at the limits.
5. **Ship.** Repack the bundle, build the APK, install on cast1, and show Will.

## Progress

**2026-12-05 texture integration in progress.** The individual Codex images now cook together on the single-room permanent page, using the existing `perm-vram` branch. Cast1 must retain its 64 MB engine arena; Will declined increasing it. The first full-resolution cook was 98 MB and could not load within that arena. A budgeted cook uses a 2048 × 1920, 16-bit permanent image and a 36 MB room allocation; clock face, cliff, stair and house wall use 512-pixel source tiles, with the remaining tiles at 256 pixels. This retains the original PNGs for later rebalancing. Desktop rendering succeeded under the unchanged 64 MB limit. A 90-second cast1 single-level probe (J‑18201288f4da) rendered the textures, but measured five-second engine windows of 12.9–29.9 FPS including startup, and 23.2–29.9 FPS thereafter. The previous APK was restored by J‑bf63789f73ae. Larger repeat distances on broad surfaces are being tested to reduce subdivision; the textured level is not yet accepted or deployed.

The subsequent larger-repeat probe (J‑995939142cd0) measured 15.8–30.1 FPS including startup and 26.0–30.1 FPS in later windows; the prior APK is restored by J‑a69c39b9002d. The two probes followed different portions of the clock's live camera path, so these ranges are not a controlled comparison. The 30 FPS floor remains unmet. The new engine branch has not been integrated into the main checkout; ordinary mainline builds are not yet a substitute for the branch-based probe.


A later candidate used a 4096 × 2640 page and ran on cast1 in the same fixed arena (J‑5d576acf74e5): 9.3–30.0 FPS including startup, and 23.2–30.0 FPS in subsequent five-second windows. The prior APK was restored by J‑b7b8df617780. Will asked to use the full 4096 × 4096 page, so the current candidate expands twelve prominent texture tiles to 1024 pixels and uses the full page. It renders on desktop and on cast1 under the same arena (J‑5d3d5ec1be40). The cast1 five-second windows measured 3.8 FPS during loading and 23.6–29.7 FPS afterward; the rendering cost remains above the 30 FPS target. The regular APK was restored and its installed hash verified by J‑84c303fee52c. This candidate is a device probe, not a deployed bundle.

| Step | State |
|---|---|
| ~~1. Overshot wheel, flume, trestle~~ | done (`db87ec88c`): rim 0.3 m deep, 16 raked buckets, 8 spokes, on a trestle on the crag east of the fall; flume from the fall's east edge to a lip just past the top; test `test_the_overshot_wheel_is_fed_by_its_flume_and_the_fall_is_tall` |
| ~~6. No chorten ring, Prayer wheels 0–234~~ | done (`db87ec88c`): 258 actors, 73 220 town triangles (were 268, 95 236); director 72 267 bytes (was 80 268); the director clamps a saved value above 234; VM verifier 5823 frames, 0 mismatches |
| ~~2a. Codex source textures~~ | done (`db87ec88c`): 24 images in `wflevels/monastery_village/textures/src/`, `run_codex.py`, `prompts.json`, `PROVENANCE.md` |
| 2b. Texture pages and the device VRAM | to do (see the findings below) |
| 3. Rocks, shrubs, faceted cliffs, clock face, houses, stairs, the sweep's surfaces | to do |
| 4–5. Build, cast1 cost, ship | each step ships to cast1 as it lands |

**Findings while building:**

- **No wrap inside an atlas.** The engine packs every texture of a room into one page (textile), so a texture cannot repeat by UVs past 0–1, and "UVs in metres" cannot wrap. The plan's world-scaled tiling therefore splits each large face into cells the size of one texture repeat (about 4 m), each cell mapped 0–1 onto its tile. This costs triangles in proportion to area: about 2 600 for the 21 000 m² of rock, and it merges with the faceting, whose facets are already 1–2 m. `generate.py` needs an explicit-UV path for these meshes (today only the yaks carry explicit UVs).
- **One permanent page, fixed arena.** The engine branch supports a larger permanent texture page. Pack the village textures together on that page, balance image resolution and room allocation within cast1’s existing 64 MB arena, and verify the result on the device. The texture-page dimensions are distinct from the engine arena limit.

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
