# Advent calendar: a forest, candles with flickering flames, and the village's settings

**Status (2026‑12‑17):** built 2026‑12‑04 and Candles Off / On / Night added 2026‑12‑16, checked on the desktop and cast1 per TODO.md. Planned 2026‑12‑04. Will: "i want candles and flickering flames and settings like in german cuckoo village". Answers the same day: candles **on all the trees**; settings **Candles + Flicker** and **Time of day**; flicker by **swapping two shapes** (the village's shipped option A). **Added the same day (Will): "keep top shelf same depth but plant a *LOT* of trees (with optional candles)"; then "update plan, commit, implement, deploy everywhere, commit, push".** The back shelf therefore keeps its full depth (58 m behind its buildings; the earlier shortening is reverted, the four snow mounds stay gone) and carries a forest. Building now: the forest, the candles, the flicker and the **Forest, Candles and Flicker** settings; **Time of day** stays at its Phase 0 spike (it may need an engine write for the haze, which needs Will's explicit permission). **Built 2026‑12‑04 (all phases):** `candles.py` (the trees, the forest of 280 firs by seeded dart throwing, 178 candles, the stick and flame geometry), the generator, `timeline.py` `flame_x` / `flame_cells` / `candle_cells` / `tod_amounts`, `forth.py` `av-candles` and `av-tod`, the settings **Forest, Candles, Forest candles, Flicker and Time of day** (fields 145 to 149), and the tests. The Time of day spike (Phase 0) showed that **no engine change is needed**: the day and night sky layers fade by the engine's per-actor opacity, and a day and a night veil (cubes that follow the camera) lighten or darken the baked buildings; the windows and candles stay readable, and the haze colour stays the blue-hour one without looking wrong ([spike sheet](../diagnostics/advent-candles-2026-12-04/time-of-day-spike-sheet.png)). The level is **34 846 triangles** (22 200 before), under the 38 000 cap. **cast1, everything on, Dusk (release APK `d3a8bea3dd…`, J‑9a73da7712dd): 29.97 fps, a locked 30** ([summary](../diagnostics/advent-candles-2026-12-04/cast1-final-summary.json)); the spike with both veils always drawn also held 29.97 (J‑daccaeb5da24), and a layer is drawn only while its amount is above zero, so Dusk pays nothing for them. Not built: sound and the other village settings (Houses, Trees, Seasonal events, Candles all year). The touch session's camera work (`worldfoundry-wbniv-92`) had landed before the build, so there was no collision. Rank **T4** (a new mailbox family across generator, reference model, director and settings, and a frame budget with no spare room).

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
| **Candles** | checkbox, on | the sticks and flames are drawn (December, from dusk) on the 16 small firs and the finale tree. Off hides them and gives the frames back |
| **Forest candles** | checkbox, on | the 72 candles on the 24 forest trees chosen to carry them (Will, 2026‑12‑04: "add another setting for candles in back row forest"); needs Forest and Candles |
| **Flicker** | checkbox, on | the flames flicker; off holds shape 1 |
| **Time of day** | radio: Dusk, Follow the clock, Day, Night; default Dusk | built as the spike: below |
| Window lights, Snowfall, Camera motion | as today | unchanged |

Not taken from the village: **Houses** and **Trees** (Advent has 24 doors and a fixed set), **Seasonal events** and **Candles all year** (Advent is December), **Sound** (no sound yet). They are options for later.

[![Level Settings with the three new rows, and the times of day](2026-12-04-advent-candles-and-time-of-day/level-settings.png)](2026-12-04-advent-candles-and-time-of-day/level-settings.html)

## Time of day

### Planned candle choices (Will, 2026‑12‑13)

Change **Candles** from a checkbox to **Off / On / Night**, with **On** as the default to preserve the existing default. Candles remain December-only in all modes: Off never lights them; On lights them throughout the day in December; Night lights them in December while the scene is dark, as the **Time of day** setting has it: at Dusk and at Night, never by Day, and from 18:00 inclusive to 06:00 exclusive with Follow the clock. They no longer depend on **Window lights**. Forest candles, Candles on every forest tree and Flicker retain their separate controls and dependencies on Candles and Forest; the finale tree still depends on its calendar day. (Until 2026‑12‑16 Night went by the real clock alone, so a scene set to Night stayed without candles until 18:00. Will agreed to follow the setting. Dusk counts as dark because the windows and lamps are lit, and because the candles were planned "from dusk to dawn of the Time of day setting".)

Implemented in the level setting and generated schema, director and reference model, and rebuilt in the normal level assets. Real-VM tests exercise all three modes, December boundaries, 05:59/06:00 and 17:59/18:00, Window lights on and off, forest controls and flicker, and clock jumps in one running director. **Checked 2026‑12‑16 on the desktop engine instead of cast1** (Will: "you can check on desktop instead of cast1 [...] that's probably better"): the choices changed through the form's Lights page with the remote's keys, Night against each Time of day, and, with Follow the clock, across 18:00 and 06:00 on the desktop level's own clock (`WF_WALL_CLOCK`; no device's clock is touched).

```text
$ scripts/in-linux-container.sh xvfb-run -a python3 scripts/check-advent-24-buildings.py --out /build/advent-stars --size 960x540 --candles-live
  ok   candles, the defaults at 12:00: (candles, forest, forest candles, every forest tree): (1, 1, 1, 1) (want (1, 1, 1, 1))
  ok   candles, Candles Off at 12:00: (0, 1, 0, 0) (want (0, 1, 0, 0))
  ok   candles, Candles Night at 12:00: (1, 1, 1, 1) (want (1, 1, 1, 1))
  ok   candles, Window lights off at 12:00: (1, 1, 1, 1) (want (1, 1, 1, 1))
  ok   candles, Forest candles off at 12:00: (1, 1, 0, 1) (want (1, 1, 0, 1))
  ok   candles, Every forest tree off at 12:00: (1, 1, 1, 0) (want (1, 1, 1, 0))
  ok   candles, Flicker off at 12:00: (1, 1, 1, 1) (want (1, 1, 1, 1))
  ok   candles, Night with Time of day Dusk at 12:00: 1 (want 1)
  ok   candles, Night with Time of day Follow the clock at 12:00: 0 (want 0)
  ok   candles, Night with Time of day Day at 12:00: 0 (want 0)
  ok   candles, Night with Time of day Night at 12:00: 1 (want 1)
  ok   candles, Night at 17:59:30: (lit, still before 18:00): (0, True) (want (0, True))
  ok   candles, Night changes at 18:00 and not before (seen 0.02 s after): True (want True)
  ok   candles, Night at 05:59:30: (lit, still before 06:00): (1, True) (want (1, True))
  ok   candles, Night changes at 06:00 and not before (seen 0.02 s after): True (want True)
PASS
```

**PASS** (each change was also undone and read back; those lines are left out here). [The choices side by side](../diagnostics/2026-12-16-advent-candles/candles.png).

On cast1 (2026‑12‑16, J‑e7e27feba303, installed hash read back), Candles Night at 11:16 showed lit trees with Time of day Night and none with Day.

**Not measured: the frame rate of each choice on cast1.** The default lights every candle except the finale tree's (from 24 December) and held 30.0 fps there on 2026‑12‑16 (the star settings' run, in the [night sky plan](2026-12-13-advent-night-sky.md)); every other choice draws less. `advent-sky-fps.py --set candles` prints the recipe if it is ever wanted.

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
| ~~0~~ | ~~The forest and candle cost measured on cast1; the Time of day spike~~ | T3 | ~~done: 30.16 fps with the forest and candles, 29.97 with the spike~~ |
| ~~1~~ | ~~`candles.py`, the actors, `flame_x` in `timeline.py`, `av-candles` in `forth.py`, VM match~~ | T3 | ~~done: the VM test matches the model; [capture](../diagnostics/advent-candles-2026-12-04/dec24-wide.png)~~ |
| ~~2~~ | ~~Settings: Forest, Candles, Forest candles, Flicker and Time of day in `adventsettings.oas/.ht/.oad`, the director, the tests~~ | T3 | ~~done: each setting changes the cells and writes the model predicts~~ |
| ~~3~~ | ~~Time of day built: sky layers by opacity and two camera veils~~ | T4 | ~~done: the amounts are a pure function of the clock, checked at 13 times of day in each of the 4 modes, so a jump has no catch-up; [12:00](../diagnostics/advent-candles-2026-12-04/time-of-day-12-00.png), [23:00](../diagnostics/advent-candles-2026-12-04/time-of-day-23-00.png)~~ |
| 4 | New APK, cast1 profile, install | T3 | cast1 done (29.97, a locked 30); the Pixel and the tablet installs stopped with `install-over-foreground` while Advent was open, and the Project Room is not reachable |

## Questions

| # | Question | Recommended |
|---|---|---|
| Q1 | Candles about twice life-size so the wide shot shows them? | **Yes**: at true size they are 1 to 2 px |
| Q2 | 6 candles a tree rather than the village's 10? | **Yes**, for the budget; raise it if Phase 0 shows room |
| ~~Q3~~ | ~~If the haze cannot follow the clock without an engine hook, allow the one-line fog write?~~ | ~~**Not needed**: the veils cover the haze and the result reads well; no engine change was made~~ |

## Verification

1. `python3 -m pytest tests/test_advent_*.py` and `timeline.py --selftest` pass, with the new tests for the flames, the cells and Time of day.
```
.................................................                        [100%]
121 passed in 27.54s
timeline selftest: PASS (0 failures)
```
**PASS** (the five test files for candles, settings, camera, fronts and dependencies; the first run of the dependency tests needed the untracked texture art).

2. `tests/verify_advent_24_buildings_forth.py` compares the director with the model over the new segments: 0 mismatches.
```
dream: 1044 frames, worst position 1.15e-03 m, worst heading 1.83e-05 rev, 0 mismatches
app: 34830 frames, worst position 5.23e-04 m, worst heading 2.36e-05 rev, 0 mismatches
PASS
```
**PASS** (segments: Candles off, Flicker off and Forest candles off on 12 and 24 December and in July; each Time of day mode at 13 times across both transitions).

3. Desktop capture at dusk and at night (`ADVENT_CLOCK`): the trees show lit candles. [24 December, default](../diagnostics/advent-candles-2026-12-04/dec24-wide.png): the finale and bank firs carry candles, the forest stands on the back shelf. [Follow the clock at 12:00](../diagnostics/advent-candles-2026-12-04/time-of-day-12-00.png) and [at 23:00](../diagnostics/advent-candles-2026-12-04/time-of-day-23-00.png).
```
12:00:00 exit 0
23:00:00 exit 0
```
**PASS** for the lit candles and for the two times of day. The Candles off capture was not taken: the VM segments above cover the cells and flame writes for it.

4. cast1 profile, default settings, two 30 s runs: at or above 30 fps.
```
J-9a73da7712dd  run 1: 29.97 fps, run 2: 29.97 fps, median 29.97, p99 33.367 ms, worst 33.368 ms
```
**PASS** (29.97 is 30 on this display's 59.94 Hz: every frame took 33.37 ms, no frame dropped to 20). The comparison with candles off was not run; the earlier forest-and-candles build (J‑893f28c751a9) read 30.16.

### More forest candles, and the framerate on by default (2026‑12‑04)

**Will, 2026‑12‑04:** "does that put candles on all forest trees?" (no: 3 on each of 24 of 280) and, of the options, "two settings, a few candles and many candles". **More forest candles** (off by default, costs frames) puts one candle on each of 90 further trees, in four flame classes of its own, so neither forest checkbox lights the other's flames (`candles.many_candle_trees`, `layout.MANY_CLASS0`, cells 459 and the flame cells now from 500). The level is 37 495 triangles against the 38 000 cap. The checkbox texts that said "nearest forest trees" are corrected. The same day, **Show framerate** starts ticked in the app ("default FPS on"; the Dream stays clean).

**Measured on cast1 (2026‑12‑04, 30 s × 2, the framerate counter on):** the release build with More forest candles off: 29.97 fps in both runs (worst frame 33.37 ms); a review build with it ticked (`many_candles_build.sh`, the same level with that default): 30.07 and 29.97 fps (worst 33.37 ms), the level at 37 495 triangles. The 90 candles are small from the wide shot (a stick is 0.14 m across, about 3 px at that range); they show best in the tour pass and with the camera steered in.

**Will, 2026‑12‑04: "even more forest candles isn't nearly enough".** The 90-stick option is replaced: **Candles on every forest tree** (on by default) puts two small flickering flames, no sticks, on each of the 280 firs (`candles.glow_faces`: a vertical diamond facing the front, 2 triangles a pose, on the front half of the tree). A stick is a pixel from 30 to 80 m and a real candle costs 22 triangles, so one per tree would have been about 6 000 over the cap; the flames cost 560 × 4 = 2 240 and the level is **37 755 triangles** against 38 000 (the generator asserts it). "Forest candles" (3 real candles on each of 24 trees) is unchanged. The review build script `many_candles_build.sh` is removed: `ADVENT_MANY_CANDLES=0` now builds the level with the setting unticked, for a cast1 comparison.

**Measured on cast1 (2026‑12‑04, 30 s × 2, framerate counter on, Candles on every forest tree on by default, APK `879c6e8e…`):** 29.97 fps in both runs, worst frame 33.37 ms; the wide shot shows a small yellow flame on the front of most forest firs.

**Will, 2026‑12‑04, of the forest flames: "a bit too bright".** The every-tree flames are now a deeper amber (`#c98a34`, `FOREST_FLAME` in the generator) instead of the real candles' `#ffd36b`; APK `21a49227…`.
