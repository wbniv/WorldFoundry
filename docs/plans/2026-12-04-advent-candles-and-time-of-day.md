# Advent calendar: a forest, candles with flickering flames, and the village's settings

**Status:** plan, 2026‑12‑04. Will: "i want candles and flickering flames and settings like in german cuckoo village". Answers the same day: candles **on all the trees**; settings **Candles + Flicker** and **Time of day**; flicker by **swapping two shapes** (the village's shipped option A). **Added the same day (Will): "keep top shelf same depth but plant a *LOT* of trees (with optional candles)"; then "update plan, commit, implement, deploy everywhere, commit, push".** The back shelf therefore keeps its full depth (58 m behind its buildings; the earlier shortening is reverted, the four snow mounds stay gone) and carries a forest. Building now: the forest, the candles, the flicker and the **Forest, Candles and Flicker** settings; **Time of day** stays at its Phase 0 spike (it may need an engine write for the haze, which needs Will's explicit permission). **Built 2026‑12‑04 (Phases 1 and 2):** `candles.py` (the trees, the forest of 280 firs by seeded dart throwing, 178 candles, the stick and flame geometry), the generator, `timeline.py` `flame_x` / `flame_cells` / `candle_cells`, `forth.py` `av-candles`, the three settings (Forest, Candles, Flicker; fields 145 to 147), and `tests/test_advent_candles.py`. The zForth VM matches the model over 33 874 app frames and 1 044 Dream frames (0 mismatches, with Candles off, Flicker off, 12 and 24 December and July as extra segments). The level is **28 934 triangles** (22 200 before), under the 38 000 cap; [capture](../diagnostics/advent-candles-2026-12-04/dec24-wide.png). **cast1, all three on (release APK `f63771e193…`, J‑893f28c751a9, two 30 s runs): 30.09 and 30.24 fps, median 30.2** ([summary](../diagnostics/advent-candles-2026-12-04/cast1-summary.json)), against 31.3 before: a steady 30 with p99 at 33.4 ms and no drop to 20, but **no headroom**, so the checkboxes default on and the levers (Forest off, Candles off) are the first thing to reach for on the TV. The Time of day spike (Phases 0 and 3) is still to do. The touch session's camera work (`worldfoundry-wbniv-92`) had landed before the build, so there was no collision. Rank **T4** (a new mailbox family across generator, reference model, director and settings, and a frame budget with no spare room).

## Context

The German cuckoo village ([flicker plan](2026-11-22-cuckoo-village-candle-flicker.md), [day and night](2026-11-24-german-cuckoo-village-day-night.md)) lights ten candles on every tree from 1 December to 6 January, flickers each flame by swapping a tall and a short built shape about seven times a second, and offers **Candles all year**, **Window lights**, **Seasonal events**, **Sound**, **Camera motion**, **Houses** and **Trees** in its Level Settings. Its sky and its lights follow the device's local clock. Advent has **Window lights**, **Snowfall**, the texture and detail checkboxes and the camera settings, a fixed blue-hour dusk, and 17 trees: six firs at the terrace ends, ten on the near bank and the finale tree. Advent runs at **31.3 fps on cast1 against a floor of 30**, so every triangle added has to be paid for.

## Candles

- **Where.** The 17 hero trees (the 16 small firs, 3 cone tiers each, and the finale tree) carry **6 candles** each, and the 24 forest trees nearest the village carry **3** each; the rest of the forest is unlit (a candle on a tree 80 m away is a sub-pixel). The village's 10 a tree is too many for 3 m firs and this frame budget.
- **Size.** The village's candles (stick 0.12 m, flame 0.075 m) would be 2 px and 1 px at the wide shot (a pixel is about 6 cm at 60 m). Advent's are **drawn about twice as large** (stick 0.24 m, flame 0.15 m), with an emissive flame, so they read as warm sparks from the wide shot and as candles in the close-ups. Q1 below.
- **Shapes.** A candle stick is a 4-sided prism (10 triangles); all sticks of the level are **one static mesh**. A flame is a 6-triangle tetrahedron in two poses (tall, leaning one way; short, leaning the other), as the village's option A. Estimated **3 800 triangles** in all ((17 × 6 + 24 × 3) candles × (10 + 2 × 6)); the level is at about 22 200 now, the cap 38 000, and the memory ceiling near 42 000.
- **Lit.** From dusk to dawn of the Time of day setting, and only with **Window lights** and **Candles** on. A tree lights with the building nearest it, as the village's trees light with their house, so the finale tree lights on 24 December with the other windows.

```mermaid
flowchart TD
    G["blender_create_advent_24_buildings.py<br/>candles.py: sticks (1 mesh) + flames (2 poses x 2 groups per tree)"] --> A["actors: Candles, CandleFlames_a1..b2_NN<br/>visibility cells 455 and 460..527"]
    T["timeline.py<br/>flame_shape(t, tree, group)"] --> F["forth.py<br/>av-flames: one rule per group"]
    S["adventsettings: Candles, Flicker, Time of day"] --> F
    F --> A
    F -. "checked frame by frame" .-> V["tests/verify_advent_24_buildings_forth.py<br/>real zForth VM"]
```

## Forest

The back shelf (y from 29.5 to 80, x ±58 m: 6 000 m² of bare snow once the mounds went) is planted with **about 260 firs**: positions by a seeded Poisson-disc fill (minimum spacing 3 m, a 2.5 m margin round the back row's buildings and the shelf's edge, no tree inside the 6 m behind a building front so the plaques' sightlines stay clear), sizes from 0.8 to 1.8 times a base fir that grow with distance so the far ones still read. The 30 nearest are two-tier cones (6 sides, 12 triangles); the rest are one 6-sided cone (6 triangles): about **1 700 triangles** for the lot. They are one static mesh behind a **Forest** checkbox (the plain-twin visibility technique of the other looks), on by default if cast1 holds 30 fps with it, otherwise off. Shading is the level's: the cones take the snow-lit top and the cool side from the baked key light.

```mermaid
flowchart LR
    P["Poisson-disc fill of the shelf<br/>seed 31, spacing 3 m"] --> K["clear zones: building footprints,<br/>6 m of sightline, the edge"]
    K --> L["tier by distance:<br/>30 two-tier, the rest one cone"]
    L --> M["Forest mesh (1 actor, cell 456)"]
    L --> C["24 nearest take 3 candles each"]
```

## Flicker

The village's rule, unchanged in kind: for tree `i` and group `g` (three candles each), with phase `p = frac((2i + g) x 0.618034)` and `t` the director's second of the minute, **shape 1 when sin(2π(2.3 t + p)) + sin(2π(3.7 t + 2p)) > 0, otherwise shape 2.** The two rates are whole cycles in a minute, so the flicker is continuous at the wrap; it changes shape about 7 times a second per group, about 4 frames at 30 fps. With **Flicker** off the director shows shape 1 only. The rule goes into `timeline.py` first as `flame_shape`, then into `forth.py`, and the VM test compares them, as for every other cell.

```mermaid
stateDiagram-v2
    [*] --> Unlit
    Unlit --> Shape1: lit, Flicker on, x above 0
    Unlit --> Shape2: lit, Flicker on, x at or below 0
    Unlit --> Still: lit, Flicker off
    Shape1 --> Shape2: x crosses zero down
    Shape2 --> Shape1: x crosses zero up
    Shape1 --> Unlit: dawn, Candles off, or Window lights off
    Shape2 --> Unlit: dawn, Candles off, or Window lights off
    Still --> Unlit: dawn, Candles off, or Window lights off
```

## Settings (the village's, as Advent needs them)

| Setting | Kind, default | What it does |
|---|---|---|
| **Forest** | checkbox, on if the cast1 measurement allows | the 260 firs on the back shelf are drawn |
| **Candles** | checkbox, on | the sticks and flames are drawn (December, from dusk) on the hero trees and the nearest forest trees. Off hides them and gives the frames back |
| **Flicker** | checkbox, on | the flames flicker; off holds shape 1 |
| **Time of day** | radio: Dusk, Follow the clock, Day, Night; default Dusk | below |
| Window lights, Snowfall, Camera motion | as today | unchanged |

Not taken from the village: **Houses** and **Trees** (Advent has 24 doors and a fixed set), **Seasonal events** and **Candles all year** (Advent is December), **Sound** (no sound yet). They are options for later.

[![Level Settings with the three new rows, and the times of day](2026-12-04-advent-candles-and-time-of-day/level-settings.png)](2026-12-04-advent-candles-and-time-of-day/level-settings.html)

## Time of day

**What the village did.** A day, a warm and a night sky layer blended by the engine's per-material opacity, and scripted light colour from the local clock, both merged on this branch; windows and flames are self-lit, so they stay readable. The transitions are 05:30 to 06:30 and 17:30 to 18:30.

**Why Advent is harder.** Advent's buildings are **prelit**: the key light and the cool fill are baked into the vertex colours and the painted fronts, and the engine only Gouraud-shades prelit materials. A light-colour mailbox therefore changes nothing on them. The fog colour (the haze) is fixed at build time (`FoggingColor 0x8e88bc`, read once in `camera.cc`), so a day sky would meet a dusk-coloured haze. What can change at runtime, without engine code, is **which sky is visible, how bright and opaque a veil or a layer is, and which actors are shown**.

**Phase 0 is a spike, not a build:** try, in the desktop engine, (a) the sky crossfade alone (dusk, day, night layers by opacity), (b) a translucent dark-blue **night veil** and a pale **day veil** over the village, kept off the windows and flames by drawing them first, and (c) swapping the lit facade layer's strength. Measure each on cast1 (veils are overdraw). The haze colour is the open problem: either it stays dusk-coloured (acceptable at night, wrong by day), or the camera's fog needs a runtime write, which is an **engine change and needs Will's explicit permission** (the village's plan sets the same rule). The spike decides; Q3 below.

```mermaid
stateDiagram-v2
    [*] --> Dusk
    Dusk --> Night: Follow the clock after 18:30 (fade 17:30 to 18:30)
    Night --> Dawn: 05:30 to 06:30
    Dawn --> Day
    Day --> Dusk: 17:30 to 18:30
    Dusk --> Day: Day chosen
    Dusk --> Night: Night chosen
    note right of Dusk: Dusk chosen holds this look all day
```

## Budget and risks

- **Frames.** cast1 is at 31.3 fps against 30. The first +10 000 triangles cost 4.4 fps in the earlier probe, quantised by the 60/30 cadence, so 2 250 may cost nothing or may drop a step. **Phase 0 measures it** with a probe build before the candles are built for real; the candle count (6 a tree) and the stick (10 triangles) are the levers, then Candles default off.
- **Memory.** About 24 500 triangles in all, far under the 38 000 cap.
- **Cells.** 455 and 460 to 527 are free (the facades use 400 to 453, the touch steering 880 to 890, scratch 600 and up and 700 and up); `layout.py` carries them.
- **Collision.** `forth.py`, `layout.py`, `timeline.py` and `adventsettings.*` are being edited by the touch session; the build starts after its camera commit lands.

## Phases

| # | Phase | Tier | Done when |
|---|---|---|---|
| 0 | The forest and candle cost measured on cast1 (the build itself is the probe: the checkboxes switch it); the Time of day spike | T3 | forest and candle cost are measured and recorded here; the Time of day spike waits |
| 1 | `candles.py`, the actors, `flame_shape` in `timeline.py`, `av-flames` in `forth.py`, VM match | T3 | the VM test matches the model, a capture shows lit trees |
| 2 | Settings: Candles, Flicker (and Time of day when Phase 0 allows) in `adventsettings.oas/.ht/.oad`, the director, the tests | T3 | each checkbox changes the capture; defaults in the generator |
| 3 | Time of day built, to the option Phase 0 picks | T4 | the three looks and the clock follow, no flash across a jump |
| 4 | New APK, cast1 profile (candles on and off), install | T3 | the fps is recorded and at or above 30 with the defaults |

## Questions

| # | Question | Recommended |
|---|---|---|
| Q1 | Candles about twice life-size so the wide shot shows them? | **Yes**: at true size they are 1 to 2 px |
| Q2 | 6 candles a tree rather than the village's 10? | **Yes**, for the budget; raise it if Phase 0 shows room |
| Q3 | If the haze cannot follow the clock without an engine hook, allow the one-line fog write? | **Ask after the spike**, with the measured look |

## Verification

1. `python3 -m pytest tests/test_advent_*.py` and `timeline.py --selftest` pass, with the new tests for `flame_shape` and the cells.
2. `tests/verify_advent_24_buildings_forth.py` compares the director with the model over the new segments: 0 mismatches.
3. Desktop capture at dusk and at night (`ADVENT_CLOCK`), Candles on and off: the trees show lit candles, the off capture none.
4. cast1 profile, default settings, two 30 s runs: at or above 30 fps; candles off for the comparison.
