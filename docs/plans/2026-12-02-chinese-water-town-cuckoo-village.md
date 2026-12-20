# Lantern Bridge: a Chinese water-town cuckoo clock

**20 December 2026 · Bridge and willow rebuilt and checked on desktop.** [Compare the engine captures](../diagnostics/lantern-bridge-2026-12-20/README.md#bridge-and-willow) · [Build and capture instructions](../../wflevels/lantern_bridge/README.md)

Lantern Bridge is entry 18 (index 17) in 3D Clocks. The [original acceptance](#acceptance) and [Cast1 presentation checks](../diagnostics/lantern-bridge-2026-12-20/README.md#presentation-fix-on-cast1) cover earlier builds. The new bridge and willow are in the rebuilt level files. Android deployment of this revision is pending.

Idea 21 on the [village ideas list](../investigations/2026-12-01-cuckoo-village-ideas.md) ("Chinese water town · Dragon dance and lion dancers · Golden carp leaps"), following the [cuckoo village HOWTO](../howto/cuckoo-clock-village.md). A Codex session began this plan; Claude took it over at Will's request ("you do it") and added the layout drawings, the live 3D mockups, the concept art, the decisions and the diagrams. "Lantern Bridge" is the working name of a fictional town, inspired by Jiangnan rather than copied from a real place.

## The idea

A white-walled town of dark tiled roofs stands around a canal and a stone arch bridge. A clock gable rises over the waterside square. At the hour a pearl bearer leads a long, rippling dragon across the square on its poles, two lions dance on either side, and a drummer beats time. At the front of the square a golden carp leaps from a small water hatch, once for each hour. Between shows, boats glide under the bridge, the willow sways and lanterns glow in the water.

## Visual target

Concept art by Codex (`gpt-6.1-terra`, high effort, its built-in image generator), painted from the [layout](#layout-and-camera) and [these prompts](2026-12-02-chinese-water-town-cuckoo-village/concept-prompts.txt). These are visual targets, not engine captures: the drawings, mockups and numbers below govern the design.

| | |
|---|---|
| [![Day: the town from the front across the canal](2026-12-02-chinese-water-town-cuckoo-village/village-day.png)](2026-12-02-chinese-water-town-cuckoo-village/village-day.png) **Day.** The five units stand in their bays under the dial; the carp pool at the front right, the bridge at the left, the willow and landing at the right. | [![Night: lanterns reflected in the canal](2026-12-02-chinese-water-town-cuckoo-village/village-night.png)](2026-12-02-chinese-water-town-cuckoo-village/village-night.png) **Night.** Lantern and window light in the canal; the dial, bays and pool still read. |
| [![The 12:00 show](2026-12-02-chinese-water-town-cuckoo-village/hourly-parade.png)](2026-12-02-chinese-water-town-cuckoo-village/hourly-parade.png) **12:00.** The pearl leads the dragon on four poles, the lions dance on their marks, the drummer plays, the carp leaps from its pool. | |

## Decisions for Will

Each decision has a recommendation, marked ✓. Will accepted them all on 2026‑12‑02 ("implement clock").

| # | Question | Recommendation | Alternative |
|--:|---|---|---|
| D1 | Setting and look | ✓ **A fictional Jiangnan water town as a handcrafted diorama:** white walls, dark tiles with gently upturned eaves, stone quays, lacquer and brass, lanterns. | Realistic materials. |
| D2 | The troupe | ✓ **Four units in five bays:** pearl bearer, dragon team (head and four pole carriers), two lions (each a two-person costume), drummer. Each has its own silhouette and movement, as standard C1 asks. | Fewer carriers on a shorter dragon. |
| D3 | Who performs on the hour | ✓ **All of them, every hour.** It is the clock's one big moment, and the quarters already give each unit a solo. | Alternate the dragon and the lions on odd and even hours. |
| D4 | Hour animal | ✓ **A golden carp in a stone-rimmed pool with lids**, at the front right of the square, separate from the canal. It makes one leap per hour count, 1.4 s apart, as the cuckoo calls do. | The carp leaps from the canal itself (harder to see, and boats pass there). |
| D5 | How the dragon moves | ✓ **Jointed:** a head and four body segments, each its own actor on a pole, posed by the director on a travelling wave. No mesh deformation. | One morph-target dragon (the engine's Morph deformer exists since the lava lamp) — smoother, costlier. |
| D6 | Reflections | ✓ **Painted:** lantern glows mirrored on the water as light sprites, and a slow ripple. No real-time reflection. | — |
| D7 | Front view | ✓ **Composed for the engine's fixed 60° view.** Eye (0, −17, 8.5) on the near bank; the dial is 10.5 % of picture height. The bridge sits at the square's left corner and the willow and landing at its right, so all three are in the front view. The first draft had the bridge further left, outside that view. | Bridge out of the front view, seen only on the Journey. |
| D8 | Texture budget | ✓ **Within the 3D Clocks package's video memory** (its `wf_args.txt`): one 2048 × 1024 room page and the 1024 × 1024 permanent page, with `'SLOT' 1` (one room). On cast1 a 2048² page holds 60 fps; anything larger waits for mipmaps, which are parked. | A larger page, which changes the package's `wf_args.txt` and needs every clock rechecked. |
| D9 | Sound | ✓ **None at first**; the Sound setting is hidden until there is sound. Then short original or licensed cues: a drum pattern on the quarters, a water plink on each carp leap. | — |
| D10 | Cultural care | ✓ **As in "Place and care" below**, with a review by someone who knows the dance traditions before release. | — |
| D11 | Name | ✓ **Lantern Bridge.** | Another name. |
| D12 | Engine changes | ✓ **None**, apart from the pre-approved settings holder. | — |

## Place and care

Jiangnan waterfront towns use canals as routes, with bridges joining streets and houses along the banks. White walls, black tiles, stone, wood and waterfront steps are documented in [UNESCO's description](https://whc.unesco.org/en/tentativelists/5328/). Dragon and lion dances are living performance traditions, including at the Lantern Festival ([Shanghai cultural guide](https://english.shanghai.gov.cn/en-LearnChinese/20250213/15ce980152ba496d91fb74c5b610c6c9.html)). Lion-dance styles differ from region to region ([China's sports administration](https://www.sport.gov.cn/n20001280/n20745751/n20767239/c21905855/content.html)); this fictional troupe is an original festive interpretation, not a named regional troupe or a historical reconstruction. The carp's leap may suggest the story of the carp and the Dragon Gate ([Shanghai guide](https://english.shanghai.gov.cn/en-LearnChinese/20240320/74e458cd7f254d469b75aaa03504b7f1.html)), without claiming that the clock reenacts the legend.

Use original architecture, costumes and music, or documented licences. Keep each lion as a two-person costume with a coordinated head and body, and show the dragon held on poles by a team. Avoid pseudo-Chinese writing, copied temple iconography and caricature; the dial has plain dot markers, and if a sign is ever needed a fluent reviewer checks it. Before release, ask someone familiar with the dance traditions to review the costumes and motion. The hourly festival is an artistic clock convention, not a claim that such dances happen every hour in a real town.

## Layout and camera

The footprint is **48 × 34 m**, larger than the German village's 38 × 24 (HOWTO "Size"). Every number lives in [`layout_data.py`](2026-12-02-chinese-water-town-cuckoo-village/layout_data.py), which feeds the drawings, the mockups and the concept prompts; the grey-box tunes them.

| | |
|---|---|
| [![Overhead plan](2026-12-02-chinese-water-town-cuckoo-village/layout.png)](2026-12-02-chinese-water-town-cuckoo-village/layout.html) **Overhead plan.** The canal across the foreground and broadening to the right; the square on the far bank; the clock gable and the five bays along its back; the carp pool; the bridge, willow and landing; the Journey keyframes and the front view's 91.5° cone. | [![Front elevation](2026-12-02-chinese-water-town-cuckoo-village/elevation.png)](2026-12-02-chinese-water-town-cuckoo-village/elevation.html) **Front elevation.** The bays under and beside the dial, the dragon's poles topping out at 2.4 m, below the dial and the lintels; the carp's arc. |

```mermaid
flowchart TB
    A[Rear lanes, courtyards and dark tile roofs] --> B[Clock gable, dial at 8.2 m]
    B --> C["Five bays: lion · drummer · dragon · pearl · lion"]
    C --> D["Clear waterfront square · carp pool front right"]
    D --> E[Canal and boat route]
    E --> F["Bridge at the left corner · willow and landing at the right"]
```

**The front view** (Still, and held before every show): the engine draws every view at 60° vertical, 91.5° across at 16:9 (`gfx/authored_view.hp`; a camshot's FOV is not read). The 2.8 m dial fills at least 10 % of the picture height only within 24 m; from the near bank at (0, −17, 8.5), looking at (0, 1, 2.6), it fills 10.5 %. Anything 8 m in front of the camera is in frame only within about 8 m of centre, which is why the bridge, willow and landing sit where they do.

**Journey** (the default) is a closed, level route of about four minutes through six keyframes: the front; above the bridge; down a lane between houses; high behind the roofs, where the clock goes out of sight; the willow landing; low along the canal; and back. It glides to the front before every quarter and hour, holds until the show ends, and rejoins its route. The build checks the camera and near plane against all geometry along the route and its transitions, including the arch bridge, and the boat's clearance under it.

## Cast and show

The four units wait in their bays between shows (standard C3); the dragon folds along its long low bay without crossing the dial. The carp hides in its pool.

| Local time | Action |
|---|---|
| `:15` | The pearl bearer steps out, lifts and circles the pearl, and returns within 8 s. |
| `:30` | One lion steps forward, nods and shakes its head, and returns within 8 s (left and right lions take turns, hour by hour). |
| `:45` | The drummer raises the sticks, strikes a short visible pattern and returns within 8 s. |
| `:00` | The pearl bearer leads the dragon, both lions dance, the drummer plays, and the carp counts the hour. |

At `:00` the pool's lids open; the bays are open arches, so the troupe stays in view between shows (C3). From `:00` to `:04` the lions walk to their marks left and right and the drummer to its mark, and the pearl bearer steps from the next bay onto the dragon's loop just ahead of its head. From `:01` to `:21` the dragon goes once round a closed 31.4 m loop: out of the right end of its bay, down the right side, a shallow S of three half circles westward across the square, up the left side and home along its bay, the pearl 1.6 m ahead all the way. The five pole points ripple head to tail; the lions nod, crouch, rise and shake their heads; the drummer strikes in broad alternating strokes. From `:16` to `:22` the lions and the drummer turn and walk home, and all settle by `:24`. The grey box moved the drummer's bay to the left and the pearl's to the right of the dragon, so the bearer starts and finishes beside the dragon's head; `timeline.py` checks that no two performers ever come within 5 cm (the closest is 0.71 m), and the dragon stays below the dial.

The carp rises at `:00` and makes one compact leap per count from `:01`, **1.4 s** apart: twelve at noon and midnight, one at 13:00. Each leap is 0.8 s (rise, arc, return), leaving 0.6 s; the last of twelve starts at `:16.4` and ends at `:17.2`. The lids close by `:24`. The leap counts visibly with the sound muted. No missed leap is replayed on resume or a clock correction.

```mermaid
stateDiagram-v2
    [*] --> Journey
    Journey --> Hold: glide to the front before a quarter or the hour
    Hold --> Solo: 15, 30, 45 past
    Hold --> Hour: on the hour
    Solo --> Journey: 8 s
    Hour --> Journey: 24 s
```

```mermaid
gantt
    title The hour show (seconds after the hour)
    dateFormat X
    axisFormat %S
    section Troupe
    Lids open, units to their marks :a1, 0, 4s
    Pearl leads the dragon's S, lions dance, drum :a2, 4, 12s
    Return to the bays :a3, 16, 6s
    Settled :a4, 22, 2s
    section Carp
    Rises :c0, 0, 1s
    Leaps, 1.4 s apart (12 at noon) :c1, 1, 16.2s
    Lids close :c2, 18, 6s
```

Every actor, camera, water and light pose is a pure function of the device's local wall clock (HOWTO T1–T3): entry mid-show and clock jumps either way select the right pose at once. `timeline.py` comes first, and the zForth director is compared with it in the real VM. Sound needs separate crossing detection that never bursts old cues on start, resume or a time jump.

```mermaid
flowchart LR
    W["WALL_HOUR, WALL_MINUTE, WALL_SECOND<br/>(the device's local clock)"] --> M[timeline.py reference]
    W --> F[zForth director]
    M -.->|the VM test compares| F
    F --> D[Dial hands]
    F --> T[Troupe, dragon poles, carp, lids]
    F --> C[Camera: Journey, hold]
    F --> L["Sky and lights (3048–3051)"]
```

## Mockups

Each mockup is a **live 3D page**: a small inline renderer ([`town3d.js`](2026-12-02-chinese-water-town-cuckoo-village/town3d.js)) draws the town from `layout_data.py` through the engine's 60° view, with placeholder colours. Click a thumbnail to open it; the hour show and Journey run live.

| | |
|---|---|
| [![Day, front view](2026-12-02-chinese-water-town-cuckoo-village/front-day.png)](2026-12-02-chinese-water-town-cuckoo-village/front-day.html) **Day, 10:08.** The front view: canal, bridge, square, five bays, carp pool, willow; dial 10.5 %. | [![Night](2026-12-02-chinese-water-town-cuckoo-village/front-night.png)](2026-12-02-chinese-water-town-cuckoo-village/front-night.html) **Night, 21:40.** Windows and lanterns lit, the troupe readable in its bays. |
| [![The hour show](2026-12-02-chinese-water-town-cuckoo-village/hour-show.png)](2026-12-02-chinese-water-town-cuckoo-village/hour-show.html) **12:00, live.** The 24 s show on a 30 s loop: the dragon's poles ripple along the S, the lions bob, the carp counts twelve. | [![Show storyboard](2026-12-02-chinese-water-town-cuckoo-village/show-storyboard.png)](2026-12-02-chinese-water-town-cuckoo-village/show-storyboard.html) **Storyboard.** Six moments of the hour show, each the live square at that second. |
| [![Journey](2026-12-02-chinese-water-town-cuckoo-village/journey.png)](2026-12-02-chinese-water-town-cuckoo-village/journey.html) **Journey, live at 6× speed.** Here coming off the bridge towards the bays. | [![Level Settings](2026-12-02-chinese-water-town-cuckoo-village/settings.png)](2026-12-02-chinese-water-town-cuckoo-village/settings.html) **Level Settings.** The standard form. |

Rebuild everything with `python3 layout_data.py && python3 build_layout.py && python3 build_mockups.py && ./render_pngs.sh` in the bundle directory.

## Built

### Current desktop build · 20 December 2026

The live **Trees** slider ranges from 1 to 6 and starts at 1. The landing willow’s hanging sprays are 30 cm longer. The additional five trees vary in scale, orientation and sway phase. Each visibility cell (230–235) controls a trunk and three leaf groups. All six trees share the same cutout texture. With all sites included the export has 98 actors and 17,988 town triangles before the sky.

### Bridge and single willow reference

[Revision 60a6a05d7](https://github.com/wbniv/WorldFoundry/commit/60a6a05d7) has 78 actors and 14,308 town triangles before the sky. The bridge uses 1,300 triangles, up from 1,040. Its continuous deck follows the arch, with open stone rails and a projecting ring of arch stones. Nine willow forks carry 54 curved sprays in the three existing sway groups.

The 512 × 256 foliage texture fits on the existing 1024 × 1024 permanent page beside the 512 × 512 town atlas and three sky layers. The packed-level test checks double-sided alpha cutouts and verifies transparent and visible pixels in each of the four sprays.

### Original build · 2 December 2026

The 3D Clocks package built from `e12e3b44f` reproduced the tracked `cd.iff` byte for byte. Cast1 and the tablet installed it in J‑6280cf1f3c38 and J‑8ef8650a4a51. Cast1 showed Lantern Bridge in J‑bd733da822c6. The first Pixel install lost wireless debugging in J‑d350c9100fa4. The later Gompa build `gompa3-3afde1452` included Lantern Bridge and installed on the Pixel in J‑be79c8ed5ee1. Cast2 was unreachable during that deployment.

The level is [`wflevels/lantern_bridge/`](../../wflevels/lantern_bridge/README.md), built as the Dutch village is (a Python model exported by Blender, then levcomp and iffcomp): 78 actors, 14 024 town triangles plus the skydome, one room, `'SLOT' 1`, a 512² material atlas and the three 1024 × 256 sky layers, within D8's pages. The settings holder `LanternBridgeSettings` (Camera motion, Window and lantern lights, and the global Show framerate) is registered after `BalconySettings`, as the HOWTO's six pieces require.

| | |
|---|---|
| [![10:08, Still](2026-12-02-chinese-water-town-cuckoo-village/pc/pc-front-1008.png)](2026-12-02-chinese-water-town-cuckoo-village/pc/pc-front-1008.png) **10:08, the front view** (desktop engine). The dial reads 10:08; the troupe stands in its five bays; the bridge at the left, the willow at the right, the carp pool closed. | [![12:00:08](2026-12-02-chinese-water-town-cuckoo-village/pc/pc-noon-show.png)](2026-12-02-chinese-water-town-cuckoo-village/pc/pc-noon-show.png) **12:00:08, the hour show.** The pearl leads the dragon on its poles, the lions dance on their marks, the drummer plays, and the carp is in its fifth leap above the open lids. |
| [![Dusk and night](2026-12-02-chinese-water-town-cuckoo-village/pc/pc-dusk-night.png)](2026-12-02-chinese-water-town-cuckoo-village/pc/pc-dusk-night.png) **18:00 and 21:40.** The twilight dome and warm light at dusk, the windows lighting in their stagger, the lanterns lit at night; the dial and bays still read. | [![Journey](2026-12-02-chinese-water-town-cuckoo-village/pc/pc-journey.png)](2026-12-02-chinese-water-town-cuckoo-village/pc/pc-journey.png) **Journey, 10:00:44 to 10:03:44 every 20 s.** The front, the left lane, out over the lake behind, over the roofs (the dial out of sight), round the eastern houses, the willow and landing, low along the canal, and back to the front. |

What the build checks, and what it found:

- **Clock (HOWTO T4).** `tests/verify_lantern_bridge_forth.py` runs the generated director in the engine's zForth VM against `timeline.py`: the hour show frame by frame at 00:00, 01:00, 10:00 and 12:00, all three solos with both lions, the entries at 09:59:59, 10:00:10, 10:30:04 and 23:59:59, jumps both ways, a whole Journey quarter, Still, dawn and dusk, the lights off and no settings object: 3 283 frames, worst 0.03 mm and 1.5 × 10⁻⁵ revolutions, stacks balanced. The solos take their time from the second of the minute: from the second of the hour, float32 cost the drummer's fast strokes 2 × 10⁻⁴ revolutions.
- **Journey (D5).** `clearance.py` samples every leg against the scenery at build time: the eye keeps at least 0.91 m from every surface and 17 388 near-plane rays are clear. The first route failed in four places (a 3 m lane too narrow for the near plane, a roof on the climb out, two eaves); the lane is now 4 m, and the route leaves the lane's far end over a lake before climbing. The town now stands in that lake, which runs out to the panorama's own still water, so the camera never looks at the edge of the land.
- **Boat.** It clears the arch by 0.88 m.
- **Device (plan step 3).** A probe build without the settings holder (the test app's engine predates the type), two 30 s runs each, 2026‑12‑02:
    - **Lenovo tablet:** 60.8 fps median, no missed refreshes (`J‑0736f7334206`). It rendered the night lighting at 10:33 Bangkok time; the dial and the lights both come from `WALL_HOUR`, so the tablet's own clock read 22:33, which suggests its time zone is set to UTC−5, not Bangkok.
    - **cast1 (Chromecast HD, 1080p):** 39.7 and 47.8 fps, median 43.7, with 25 to 51 % of refreshes missed (`J‑f89fdeb1e96a`), outside any show, on the Journey's left lane. This misses the 60 fps the Advent grey box held. Step 3's budget work is next: likely costs are the three stacked sky domes (two blended over the opaque night layer, all full screen at 1080p), the double-sided material (no back-face culling on 14 000 triangles), and the 78 actors.
    - **Budget pass (cast1, front view held, two runs each, `J‑c560f4f93187`):** double-sided with three sky layers 47.2 fps; single-sided 52.8; single-sided with only the opaque night dome 58.6 (its other run stuck at exactly 30 Hz); no dome at all 59.3. The level is now single-sided (its faces were already wound outward), and the director draws only the dome layers each moment needs: the day dome by day, the night dome by night, all three only while dawn or dusk crossfades them. With both, `J‑f17857a5bfb8`: **56.6 fps** holding the front view and **57.1 fps** on the Journey (60 s runs), up from 43.7. The rest is geometry and actors, for the next pass.
- **Fixes from Will's first look at the device (2026‑12‑02):**
    - "All of the doors are flickering at the bottom": each house door lay in the same plane as its plinth; doors now stand 5 cm proud.
    - "Water has gaps": the lake lay 1 cm under the canal, and the glints 1 cm over it, closer than the device's depth buffer separates at that range. The lake is now cells outside the footprint, level with the canal and never under it; the glints, reflections, paving and the dial's layers all stand clear of what they lie on.
    - "Dragon parade entered thru a wall, missed the door by a little": its turns crossed the wall face at x = ±3.9, outside the 6 m opening. The loop now leaves and enters the bay on straights at x = ±2.3, with an S-bend out to the wide S below the wall. Turning inside a bay also swept the lions and the drum through its sides, so they now turn on the square and back in facing the camera, and the pearl bearer steps out of its own bay before joining the loop. `timeline.py` now checks that nothing reaching past the wall's face leaves an opening or touches a bay's back.

## Water, sky and life

- The canal has slow clock-driven ripples and the painted lantern reflections (D6). A small boat passes under the bridge and returns on a deterministic loop, with a modelled clearance under the arch.
- The willow moves in a few grouped pieces; lanterns swing gently; a tea-shop window and a washing line add life. No physics, nothing accumulated.
- **Skydome** (HOWTO standard): low misty Jiangnan hills, still water and sky, with no buildings, built with the shared [sky_dome.py](../../wflevels/clock_common/sky_dome.py) from one Codex panorama (2172 × 724) with day, twilight and night tints. It encloses the whole camera route inside the far clip; its pages count in D8's budget.
- Day, dusk, night and dawn follow the HOWTO's recipe (daylight and warmth from the local second of the day; mailboxes 3048–3051). Lanterns and windows light in a fixed stagger with `wf_prelit` materials; the dial, carp and performers stay readable at night.

## Settings

A `LanternBridgeSettings` holder ending in `@include global_settings.inc`, with its capabilities asset (HOWTO "Adding a village", step 2), opened by holding OK for one second:

| Setting | Values | Default |
|---|---|---|
| Sound | On / Off | On, shown only once there is sound |
| Window and lantern lights | On / Off | On |
| Trees | 1–6, live | 1 |
| Camera motion | Journey / Still | Journey |
| Show framerate | On / Off | Off (the global sheet) |

The dial and show stay readable with the lights off. No date-dependent festival switch.

## Build, with gates

1. **Grey-box:** block the bridge, square, clock, bays, pool and the whole Journey; animate the full 24 s show. Gate on: dial ≥ 10 %, carp and every performer unobstructed, readable motion, paths that never collide, camera clearance along the route. Adjust the layout before any detail.
2. **Clock:** `timeline.py`, then the zForth director and the VM comparison; time jumps, transitions and the sound-crossing rules.
3. **Early budget:** the open sky, sample water, one dragon segment and both lions. Measure frame time and memory on cast1, and record actors, triangles, draw calls and texture pages. If the jointed dragon is too costly, cut segments and scenery while keeping the wave, both lions and the carp readable.
4. **Dress the world:** original tiled houses, bridge, canal, boats, lights and life; the settings holder; original or licensed sound. Build under `wflevels/lantern_bridge/` with `build.sh`, `timeline.py`, `forth.py`, the Blender generator and a README. One room, `'SLOT' 1`, inside D8's budget.
5. **Verify and package:** desktop captures and a full Journey, then the available Chromecasts in coordinator-owned sessions; then the [3D Clocks packaging steps](../howto/cuckoo-clock-village.md#adding-a-village-to-the-3d-clocks-package) (roster at the end of `clocks-menu.manifest`, bundle, APK, byte check). Deploy only when Will says.

Engine changes beyond the pre-approved settings holder need Will's explicit permission; if something cannot be done with existing level mechanisms, write a concrete proposal and carry on with independent art.

## Acceptance

Checked 2026‑12‑02 on the shipped build (`e12e3b44f` level data). Desktop frames from the engine with Camera motion Still, 1280 × 720 (`wflevels/lantern_bridge/capture.py`); device runs on cast1 with the probe build of the same level (the test app's engine predates the settings holder).

[![Acceptance frames](2026-12-02-chinese-water-town-cuckoo-village/pc/pc-acceptance-sheet.png)](2026-12-02-chinese-water-town-cuckoo-village/pc/pc-acceptance-sheet.png)

**Acceptance frames, left to right, top to bottom:**
- 10:08;
- the solos at 10:15:04 (pearl), 10:30:04 (left lion, even hour), 10:45:04 (drummer) and 11:30:04 (right lion, odd hour);
- 12:00:16.8, the twelfth leap;
- 12:00:24.5, everyone home;
- 13:00:01.4, the single leap;
- 18:00;
- 21:40 with the lights off;
- 21:40.

- [x] ~~Day, dusk and night captures show 10:08 and the whole held composition, the dial at least 10 % of picture height, nothing covering it, the troupe or the pool.~~ The 10:08 frame reads 10:08. The dial's ring spans 93 of 720 rows (12.9 %; the timeline selftest's projection gives 10.6 %). The 18:00 and 21:40 frames hold the same composition, and the dial, the troupe and the pool are uncovered in all three.
- [x] ~~All three solos, a one-leap hour and a twelve-leap hour captured; the last leap starts at `:16.4`, everyone is home by `:24`, and the muted carp still leaps.~~ Captured as listed above, with both lions. `timeline.py`'s selftest asserts the noon leaps (twelve, the last airborne at :16.8 and down by :18.0) and the single leap at 13:00:01.4. No sound ships, so "muted" is the only state, and the carp leaps in it.
- [x] ~~The real VM agrees with `timeline.py` at the action boundaries and between them, including entry at `09:59:59`, `10:00:10`, `10:30:04` and `23:59:59`, noon, midnight and clock jumps both ways; no replay burst.~~ `tests/test_lantern_bridge.py` gives `8 passed in 46.77s`; its VM comparison covers 3 283 frames, worst 0.03 mm (see [Built](#built)). The selftest prints `timeline selftest: OK (loop 30.91 m at up to 1.72 m/s; closest performers 0.31 m apart; tightest door 0.03 m; dial 10.6 % of picture height)`.
- [x] ~~A complete Journey and every transition clear the geometry, keep the horizon level and show no sky seam; Still holds the front; the boat passes under the bridge without clipping.~~ `clearance.py` checks the Journey at build time: at least 0.91 m to any surface and 17 388 near-plane rays clear. The [Journey frames](#built) show a level horizon and no seam. Every Still frame above holds the identical front. The boat clears the arch by 0.88 m.
- [x] ~~Every setting visibly changes the running level; volume, mute and audio focus checked if sound ships; lights off leaves the clock readable.~~ Camera motion: the Still frames against the Journey frames. Window and lantern lights: 21:40 with them off against on, with the dial still readable. Show framerate is the global overlay. No sound ships, so there's no audio to check.
- [x] ~~Quarter and hour recorded on the available Chromecasts, with sustained frame time, memory, actor, triangle and texture counts against a measured baseline; unavailable devices recorded.~~ cast1, Journey camera, five 120 s runs each:
    - **Quarter** (`J‑8715c74b093b`, 19:41 to 19:53): median **56.1 fps**. Across the 19:45 drummer solo it ran 54.2 fps with 10.2 % of refreshes missed, against 55.0 fps and 9.0 % in the 30 s before.
    - **Hour** (`J‑ba1efe623e3a`, 19:57 to 20:08): median **56.4 fps**. The 20:00 show (eight leaps, dragon, lions, drummer) ran 55.1 fps with 8.8 % missed, against 57.3 fps and 4.5 % in the 70 s after it.
    - **Slow run.** The first hour run, 19:57 to 19:59, dropped to 49 to 52 fps. It wasn't heat (thermal status 0, chip at 45 °C) and it wasn't the scene: the same Journey stretch 15 min earlier, the quarter job's first run, held 56.6. The cause is unknown.
    - **Memory:** 90 MB proportional share, 25 MB of it graphics.
    - **Original build counts.** 78 actors; 14 024 town triangles plus the skydome; a 512² material atlas and three 1024 × 256 sky layers.
    - **Baseline:** 43.7 fps before the budget pass, and 59.7 fps for the Advent grey box on the same device.
    - **Unavailable:** cast2, Wireless debugging not advertising.

## Questions for review

1. ~~Do the decisions above stand?~~ Yes, all of them (2026‑12‑02, "implement clock").
2. ~~Should the `:30` solo alternate between the lions?~~ Built as written: the left lion on even hours, the right on odd.
