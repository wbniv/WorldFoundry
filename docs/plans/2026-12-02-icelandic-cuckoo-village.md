# Yule Lads' Cove: an Icelandic cuckoo clock village

**Status: design plan, 2026‑12‑02, revised 2026‑12‑09 (layout, Houses setting and mockups added); **design approved by Will 2026‑12‑09 ("taking your recommendations"); the grey-box and clock-first work is next. Nothing is built.** **Update 2026‑12‑09: build gates 2 and 3 are done** (grey-box level, `timeline.py`, zForth director and real-VM test, real-engine captures): [wflevels/iceland_cuckoo_village/](../../wflevels/iceland_cuckoo_village/README.md) and the Grey-box verification section at the end. **Phase 4 (dressing) done 2026‑12‑09** on the desktop: the cast at 1.5×, a procedural skydome, the dressed village, and the Dressing verification section at the end. **Phase 5 (settings) done 2026‑12‑10**: the `IcelandVillageSettings` holder; see the Settings verification section at the end. No sound yet. Phase 6 (packaging, devices) is not started. Working name. Idea 13 in the [village ideas](../investigations/2026-12-01-cuckoo-village-ideas.md), following the [village HOWTO](../howto/cuckoo-clock-village.md). This is a year-round clockwork story, not a reconstruction of a particular place or season. Concept art and the layout drawings, Houses drawing and settings form are below; the layout numbers are in [layout_data.py](2026-12-02-icelandic-cuckoo-village/layout_data.py) and pass the HOWTO's [layout checks](../howto/cuckoo-clock-village/village_layout_checks.py).

## The idea

A row of grass-roofed turf houses nestles into a black basalt headland above a sheltered Atlantic cove. A large clock sits in the timber gable of the central farmhouse. Thirteen little bays follow the curve of the hillside, each with a Yule Lad and his unmistakable prop. At the hour they emerge in a procession along the front of the houses, each acting out his own bit of mischief. A puffin pops from a grassy burrow beside the dial and bobs the hour. Warm windows, grass, sea and a distant volcanic ridge make the little stage inviting even at night.

The Yule Lads traditionally arrive one at a time from 12 to 24 December and leave in turn through 6 January; their names and habits come from Icelandic folklore ([Visit Iceland](https://www.visiticeland.com/article/meet-the-icelandic-yule-troll-family/)). Puffins normally nest ashore in summer and spend winter at sea ([Visit Iceland](https://www.visiticeland.com/article/meet-the-peculiar-puffins-in-iceland/)). Here **all thirteen and the clockwork puffin appear every day**, deliberately bringing the two seasons together. Do not present the scene as a natural winter colony. No date-dependent arrivals are required.

## Visual target

![Daytime concept: turf houses, clock, puffin and Yule Lads above the cove](2026-12-02-icelandic-cuckoo-village/village-day.png)

![Night concept: glowing windows, turf roofs and the northern lights](2026-12-02-icelandic-cuckoo-village/village-night.png)

![Hourly procession concept: the Yule Lads perform in front of the clock](2026-12-02-icelandic-cuckoo-village/hourly-parade.png)

These are generated concept art, not engine captures or construction drawings. They explore the materials and atmosphere; the exact count, individual props, bay layout, puffin position and sightlines follow the design below. The night picture's stacked bays are an alternative composition, not the specified single curved row.

## Shape and camera

Proposed footprint **48 × 36 units**, larger than the German village's 38 × 24, with a ridge and cliff 9 units high from y = 17 at the back. Thirteen bays, cut into a turf bank, form a shallow arc (a bowl whose ends come toward the camera) behind a broad procession lane with thirteen fixed marks, one in front of each bay. The central gable rises over them; the puffin burrow sits just below and to the right of its dial. A black basalt beach, jetty and boat fill the foreground, with a stream and waterfall at the right end and the grassy puffin headland at the left.

[![Overhead plan: 13 bays, clock gable, 24 house sites, route](2026-12-02-icelandic-cuckoo-village/layout.png)](2026-12-02-icelandic-cuckoo-village/layout.html)

[![Front elevation: bays, gable, dial, burrow](2026-12-02-icelandic-cuckoo-village/elevation.png)](2026-12-02-icelandic-cuckoo-village/elevation.html)

From the front eye the dial is 11.3 % of picture height (the check wants at least 10 %). These are plan drawings from the layout numbers, not engine captures; the grey-box tunes every figure.

```mermaid
flowchart TB
    N[Volcanic ridge and open sky] --> B[13 visible bays along turf hillside]
    B --> C[Clock gable and puffin burrow]
    C --> P[Clear procession lane]
    P --> H[Harbour and black beach]
    H --> S[Sea and skydome]
```

The front performance view must show the full lane, all thirteen bays, puffin and unobstructed dial together; the dial occupies at least 10% of the 16:9 picture height. Enlarge the gable or shorten the arc if the grey-box fails. Figures need distinct silhouettes in the wide shot; close views on the tour reveal their faces and props. No figure crosses the dial or puffin hatch.

**Journey**, default, makes a closed, approximately four-minute level-horizon lap: (1) front and harbour, (2) along turf gables and windows, (3) behind the grass roofs looking toward the ridge, (4) past the waterfall, (5) low along the cove and jetty, (6) around the puffin headland and back. It glides to the front before each quarter, holds for the action, then rejoins smoothly. **Still** holds that front view. Camera position and transitions derive from local wall time, including entry mid-event; the build samples near-plane clearance along the entire route and transitions. The rear view must not reveal missing roofs or a dome seam.

## Thirteen performers

Each has a visible numbered bay in the *design drawing*, not a numbered label in the finished scene. Their costumes are varied wool, patched cloth and natural colours; each has a distinct silhouette. Names and order follow the folklore source above; the actions below are small original clockwork interpretations, not claims that every detail is traditional.

| # | Yule Lad | Readable prop and action |
|--:|---|---|
| 1 | Stekkjastaur — Sheep-Cote Clod | Crook and stiff legs; takes high, awkward steps. |
| 2 | Giljagaur — Gully Gawk | Milk pail; peeks from behind it and tips it. |
| 3 | Stúfur — Stubby | Short figure with a broad pan; lifts it overhead. |
| 4 | Þvörusleikir — Spoon Licker | Oversized wooden spoon; turns it and licks it. |
| 5 | Pottasleikir — Pot Licker | Pot as wide as his middle; peers in and scrapes. |
| 6 | Askasleikir — Bowl Licker | Covered wooden bowl; raises its lid and looks inside. |
| 7 | Hurðaskellir — Door Slammer | Portable little door; swings it shut and bows. |
| 8 | Skyrgámur — Skyr Gobbler | Big skyr tub and spoon; scoops enthusiastically. |
| 9 | Bjúgnakrækir — Sausage Swiper | Curved sausage on a pole; reels it in. |
| 10 | Gluggagægir — Window Peeper | Small window frame; peeks through from side to side. |
| 11 | Gáttaþefur — Door Sniffer | Long nose and loaf; sniffs and follows the scent. |
| 12 | Ketrókur — Meat Hook | Long hook with a small parcel; raises it carefully. |
| 13 | Kertasníkir — Candle Beggar | Tall candle lantern; shields and lifts its light. |

Keep their faces friendly and mischievous, not identical Santa costumes. Use original designs, not copied illustrations. A shoe on a windowsill can nod to the present-day gift tradition; no threatening children, punishment scene, or character caricature.

## The show

| Local time | Action |
|---|---|
| `:15` | Sheep-Cote Clod steps forward with his crook, performs and returns in 8 s. |
| `:30` | Door Slammer swings his little door, bows and returns in 8 s. |
| `:45` | Candle Beggar lifts his lantern and returns in 8 s. |
| `:00` | All thirteen perform the procession below; the puffin calls the hour. |

At `:00` the bay gates open. By `:03` all thirteen step onto **thirteen fixed, non-overlapping marks** along the curved lane, keeping their order; the outside figures take shorter paths so all arrive together. From `:03` to `:16` the line advances a small shared distance while each repeats its own gesture on a stagger. At `:16` they turn, return to their own bays by `:22`, and gates settle by `:24`. This is a procession across the stage, not thirteen figures chasing one another around a loop; test that movement reads in the wide view. The puffin hatch opens at `:00`; the bird emerges and visibly bobs at `:01` and every 1.4 seconds thereafter, one to twelve times (12 at noon and midnight). It returns after the last call; its hatch closes by `:24`. Props and lanterns never cover the clock, hatch or each other in the held view.

All poses, transitions, lights and camera are pure functions of local wall clock. Entry mid-show displays the correct pose immediately; a forward or backward correction never replays missed calls. Audio, if implemented, is a short original or licensed puffin-like clock cue, not a claim to imitate a real puffin call. Muting never suppresses the visible count; respect system volume and audio focus. No looped music or speech.

## World and life

A seamless open skydome shows sea, distant low volcanic slopes and clouds, with no extra buildings. Grass grows right to the dome boundary. Day, dusk, night and dawn use the HOWTO's local-time schedule (05:30–06:30 and 17:30–18:30 transitions), a deliberate art-directed clock rather than a simulation of Iceland's seasonal daylight. Warm windows come on in a fixed stagger; the dial, figures and puffin remain readable. No glass dome. Account for sky texture pages and memory.

Between shows, deterministic clock-driven waves move against the shore, a waterfall falls into the cove, chimney smoke drifts, grass sways in groups and a small boat rocks at its mooring. A few mechanical puffins on a distant ledge may turn their heads; the hour puffin is always the clearly distinguished one. These are proposed effects, subject to the early device budget. Avoid snow by default so the turf and the puffin remain visually coherent with the year-round story.

## Settings

One `IcelandVillageSettings` holder using the established level-settings mechanism, opened by holding OK for one second:

| Setting | Values | Default |
|---|---|---|
| Sound | On / Off | On, once audio exists (not in the holder until then) |
| Window lights | On / Off | On |
| Camera motion | Journey / Still | Journey |
| Houses | slider 0 to 24, live | 13 |
| Seasonal events | On / Off | On; no event is built yet, so it has no effect (its help text says so) |
| Show framerate | On / Off | On, the global sheet's default (and Mipmapping, also global) |

[![Level Settings form replica with the Houses slider focused](2026-12-02-icelandic-cuckoo-village/settings.png)](2026-12-02-icelandic-cuckoo-village/settings.html)

**Houses** follows the HOWTO standard: 24 sites in a fixed placement order, so a change adds or removes the next whole house and never moves the rest. The default 13 echoes the thirteen lads and is a proposal; the first sites are the ones the front view sees. Houses are turf farms, huts, fish-drying sheds and one timber church, scattered on terraces and turned to their own lanes, none in front of the dial. The thirteen bays, the clock gable and the puffin never depend on the count, and neither does the show. Window lights and chimney smoke follow the count.

[![The Houses slider at 6, 13 and 24: same order, nothing reshuffles](2026-12-02-icelandic-cuckoo-village/houses.png)](2026-12-02-icelandic-cuckoo-village/houses.html)

Every exposed setting must work. There is no seasonal mode for the Yule Lads or the puffin: they appear all year. The Seasonal events field was added 2026‑12‑10 for date-based events still to be designed; until one exists it has no effect. The form is a replica of the level's own Level Settings form, so the TV and the phone open the same form. Adding the Houses field is a settings-holder change, which is pre-approved.

## How it fits together

```mermaid
flowchart LR
    L["layout_data.py<br/>numbers and checks"] --> D[Drawings and mockups]
    L --> G[Grey-box level]
    T["timeline.py<br/>pure function of the clock"] --> F["director in zForth"]
    G --> F
    F --> V[real VM test against timeline.py]
    V --> B["build.sh<br/>iceland-standalone.iff"]
    B --> M[clocks-menu.manifest]
    M --> K["task clocks-bundle, APK, coordinator"]
```

```mermaid
sequenceDiagram
    participant C as Local wall clock
    participant D as Director
    participant L as Lads and puffin
    participant Cam as Camera
    C->>D: second of the hour
    D->>Cam: glide to the front view before :00, :15, :30, :45
    D->>L: gates open, 13 walk to their marks (:00 to :03)
    D->>L: gestures on a stagger (:03 to :16), puffin bobs from :01
    D->>L: turn and return (:16 to :22), gates settle (:24)
    D->>Cam: rejoin the Journey
```

```mermaid
stateDiagram-v2
    [*] --> Between
    Between --> Solo: :15 :30 :45
    Solo --> Between: 8 s
    Between --> Hour: :00
    Hour --> Between: :24
    Between --> Between: Journey or Still camera, any settings change
```

## Build and gates

1. ~~**Visual review drawings:** front elevation, overhead plan with route, Houses drawing and settings form~~ (done 2026‑12‑09, above; `python3 layout_data.py` prints "layout holds together"). Still to review: the concept art, individual silhouettes and the artistic mixing of seasons.
2. ~~**Grey-box first:** block the gable, puffin hatch, 13 differently shaped figures, marks, lane and camera. Capture all three solos and the whole 24 s show. Gate on a readable dial, visible hatch, recognizable figures, unobstructed routes and camera clearance; revise before detailed art.~~ (done 2026‑12‑09: `wflevels/iceland_cuckoo_village/build.sh`; 58 real-engine captures, each checked against `timeline.py` before it was taken; the build's clearance gate passes. The grey-box revised five layout numbers, listed in the [README](../../wflevels/iceland_cuckoo_village/README.md#grey-box-changes-to-the-plans-layout-numbers): the front eye moved back to (0, −26, 9) and the dial grew to r 1.95 because the plan's eye cut bays 1 and 13 off.)
3. ~~**Clock first:** write `timeline.py`, then the director; compare them in the real zForth VM. Include all 13 paths, gestures, puffin and camera. Sample boundaries and jumps, including midnight and noon.~~ (done 2026‑12‑09: 4984 frames, 0 mismatches, worst 0.07 mm; commit 786ff12ec.)
4. **World and assets:** build original turf houses, headland, sea, sky and cast in `wflevels/iceland_cuckoo_village/`, with `build.sh`, director, generator and README. Share meshes and textures where sensible. Count actors, triangles, draw calls, texture pages and memory; measure an early grey-box on a Chromecast before committing to all effects. Reduce distant life and batch static scenery if the budget is poor, without removing any of the thirteen. (Dressed 2026‑12‑09: original models, the skydome and every life effect are built, and the counts are in the [README](../../wflevels/iceland_cuckoo_village/README.md#budget-desktop-counts-not-measured-on-a-device). **Not done:** the Chromecast measurement, because device work is out of scope until phase 6.)
5. ~~**Settings and sound:** register the pre-approved settings holder and generated schema, implement each exposed control, and record sound provenance. If audio is not ready, omit the Sound control until it works.~~ (Settings done 2026‑12‑10: `IcelandVillageSettings` with Window lights, Camera motion, Houses and Seasonal events, read by the director with `property@`, plus the phone asset and the audit. **Sound is not done**: there is no audio, so there is no Sound control and no provenance to record.)
6. **Review and packaging:** verify on desktop and available Chromecasts; use the [3D Clocks packaging workflow](../howto/cuckoo-clock-village.md#adding-a-village-to-the-3d-clocks-package), including standalone rebuild, capabilities audit, bundle and byte checks. Batch/deploy when requested under that workflow. Coordinator owns complete Chromecast sessions.

Engine code changes beyond the standing settings authorization require a concrete proposal and Will's explicit permission. If an effect cannot be built with existing level mechanisms, simplify it or document the blocker before editing engine code.

## Acceptance

- [ ] Day, dusk and night captures show 10:08 and an unobstructed dial at least 10% of screen height in the performance view; all thirteen and the puffin hatch are visible. — grey-box evidence 2026‑12‑09: 10:08, 18:00 and 21:40 Still captured, dial 10.7 %, all 13 and the hatch visible (verification step 1); open until the final art and skydome. **Dressed 2026‑12‑09:** 10:08, 06:00, 12:00, 18:00, 21:40 and 23:00 captured with the skydome, dial 10.7 %, all 13 and the hatch visible (Dressing step 1). It stays open for the dial-label proposal (D6) and the device.
- [ ] Capture each 8 s solo and complete one-call and twelve-call hours; verify all thirteen gestures, paths and bay returns, including the last puffin bob at `:16.4` for twelve calls. — grey-box evidence 2026‑12‑09: all three solos, the whole 12:00 show and 01:00's call captured (step 2); open until the final cast. **Dressed 2026‑12‑09:** the same again with the 1.5× cast (Dressing step 2). It stays open until the device runs.
- [x] ~~Reference model and real VM agree at every action boundary and representative in-between samples, including entry at `09:59:59`, `10:00:10`, `10:30:04`, `23:59:59`, noon, midnight and clock jumps in both directions; no missed audio calls replay.~~ — 2026‑12‑09, step 3. No audio exists yet; the call schedule (`timeline.call_at`) is a pure function of the clock, so a jump cannot replay a call.
- [ ] Record a full Journey and transitions, and check near-plane clearance and unobstructed show; Still holds the same front view. No sky seam or uncovered geometry. — grey-box evidence 2026‑12‑09: clearance gate over the whole route with all 24 houses, 8 engine frames across a lap (step 4); open until the skydome exists. **Dressed 2026‑12‑09:** the lap was captured at 12:00 (12 frames) and at 06:00, 18:00 and 23:00 (6 each). There is no seam or gap by day or night, but at dawn and dusk faint triangle-edge lines show through the translucent dome layers (Dressing step 3), so it stays open.
- [ ] Every setting changes the running scene; verify mute and audio focus if sound ships. — 2026‑12‑10, Settings step 3: Window lights, Camera motion and Houses change the running scene through the real holder. Seasonal events deliberately has no effect until an event exists, so this item stays open. No sound has shipped.
- [ ] On available Chromecasts, capture quarter and hour, test launcher and Dream, and record sustained frame time, memory, device, build and scene counts. Compare against a measured baseline and simplify if necessary; report unavailable devices rather than claiming a pass.

## Dial: which half of the day (HOWTO D6, decided)

**Decided (2026‑12‑10, Will via the coordinator): keep the 24-hour Arabic labels as built**, with no Roman numerals and no change to the dial art (Decision 7). The proposal as written: Iceland keeps the 24-hour clock, so the dial uses Arabic 24-hour labels as the German village does: one upright seven-segment ring at a time, **00–11 before noon and 12–23 after**, switched by the director at 00:00 and 12:00. It is built and running: the rings are cells 281 and 282, a pure function of the hour, and the real-VM test covers them. Two rings at once would leave the inner digits at about 5 px.

Legibility at 720p in the front view: the dial is about 80 px across and the digits 7 to 8 px tall. They read, but only just; at a glance 0 and 8, or 1 and 7, can be confused (Dressing step 1, the 1:1 crops). If that is not good enough, the fallback is **Roman I–XII with an AM/PM cue** that stays legible at this size: a sun or moon disc in the dial's centre, or the face lit by night and plain by day.

[![Dial at 10:08 (00–11 ring) and 21:40 (12–23 ring), 1:1 and enlarged](2026-12-02-icelandic-cuckoo-village/dressed/zoom-procession-puffin-dial.png)](2026-12-02-icelandic-cuckoo-village/dressed/zoom-procession-puffin-dial.png)

## Decisions (Will, 2026‑12‑09: "taking your recommendations")

1. ~~Year-round Yule Lads and puffin together, no seasonal mode~~ — accepted; a seasonal mode would be a separate design.
2. ~~**Houses** default 13, range 0 to 24, bays independent~~ — accepted.
3. ~~The thirteen-strong line procession~~ — accepted as drawn; the grey-box checks that it reads in the wide view, and smaller groups are the fallback.
4. ~~Working name **Yule Lads' Cove**~~ — accepted. The level id is `iceland_cuckoo_village` and never changes once saved Dream choices use it.
5. ~~Grey-box moved the front eye to (0, −26, 9) over the cove and grew the dial to r 1.95~~ — accepted (Will, 2026‑12‑09: "1. ok"); the 13-bay layout is untouched and shortening the arc stays the fallback.
6. ~~Cast scale~~ — accepted at my recommendation (Will, 2026‑12‑09: "2. your recommendation"): the lads and the puffin are scaled up in the final art (about 1.5× in the wide view) so the thirteen silhouettes read at 720p; the grey-box's lad height of about 25 px is the failing baseline.

7. ~~Dial labels (HOWTO D6)~~ — decided 2026‑12‑10: the proposed 24-hour Arabic labels stay, one ring at a time (00–11 before noon, 12–23 after); no Roman numerals, and the dial art is unchanged.

## Grey-box verification (2026‑12‑09)

Run from the repository root in the project's containers (Blender export in `wf-blender`, everything else in `wf-linux-test`). The engine is the Release build from `scripts/build-wf-game-container.sh`. Every capture below comes from the real engine at a frozen wall clock, and `capture.py` refuses to take a frame until the camera, all 13 lads and props, the puffin and the 24 house cells match `timeline.py` within 20 mm. All 58 matched to under 0.1 mm.

1. **Front view at 10:08, dusk and night; dial, hatch, all thirteen.**

    ```
    $ bash wflevels/iceland_cuckoo_village/build.sh
    Journey clearance: 1.25 m minimum eye distance; 15939 near-plane samples clear; the front view sees all 37 targets (dial, hatch, puffin, 13 lads, 13 marks); 5338 static triangles
    Yule Lads' Cove grey-box: 126 actors, 8858 triangles
    ✓ built /src/wflevels/iceland_cuckoo_village.iff (1060864 bytes)
    ✓ built /src/wflevels/iceland_cuckoo_village-standalone.iff (1064960 bytes)
    $ scripts/in-linux-container.sh xvfb-run -a -s "-screen 0 1280x720x24" python3 wflevels/iceland_cuckoo_village/capture.py --engine /build/wf-game/src/engine/wf_game /build/iceland-caps/final --still 10:08:00 18:00:00 21:40:00
    /build/iceland-caps/final/10-08-00-still.png  engine vs timeline.py: 0.0 mm worst over camera, 13 lads, 13 props, puffin, houses
    /build/iceland-caps/final/18-00-00-still.png  engine vs timeline.py: 0.0 mm worst over camera, 13 lads, 13 props, puffin, houses
    /build/iceland-caps/final/21-40-00-still.png  engine vs timeline.py: 0.0 mm worst over camera, 13 lads, 13 props, puffin, houses
    ```

    <img src="2026-12-02-icelandic-cuckoo-village/greybox/front-10-08-still.png" width="700">

    <img src="2026-12-02-icelandic-cuckoo-village/greybox/night-21-40-still.png" width="700">

    PASS (grey-box): the dial reads 10:08 and 21:40 and fills 10.7 % of the picture height. The hatch is clear of everything, and all 13 lads stand visible in their bays behind low gates, distinct by colour, height, hat and prop. They are small in the wide view, about 25 px tall at 720p. The first capture **failed**: the plan's eye cut bays 1 and 13 off and the closed full-height gates hid every lad. The fixes are listed in the README.

2. **The three solos and the whole show (12 calls at noon, 1 at 01:00).**

    ```
    $ scripts/in-linux-container.sh xvfb-run -a -s "-screen 0 1280x720x24" bash /build/iceland-caps/caps.sh
    (58 frames: 12:00 at 19 moments from :00 to :23.6, 01:00 at :00.5 :01.4 :03, each solo at 7 moments, 8 Journey moments, 06:00/18:00/21:40 Still, lights off, Houses 0/6/24)
    $ grep -c "engine vs timeline.py: 0.0 mm" /tmp/claude-1000/s/516187819751/scratchpad/caps-final.log
    58
    ```

    <img src="2026-12-02-icelandic-cuckoo-village/greybox/sheet-hour-12-00.png" width="700">

    <img src="2026-12-02-icelandic-cuckoo-village/greybox/sheet-solos.png" width="700">

    <img src="2026-12-02-icelandic-cuckoo-village/greybox/zoom-solos-procession-dial-puffin.png" width="700">

    PASS (grey-box): gates open, and by :03 the thirteen stand on their marks as one line. The line advances 1.6 m to the left by :16 and is home by :21.5, with gates shut at :23.6. Each soloist leaves through his own gate while the rest stay home. The puffin is out and mid-bob at 12:00:16.8, the twelfth call. The advance reads in the wide view, but only just: it is half a bay pitch. The puffin is small (0.64 m) in the wide view.

3. **Reference model and the real zForth VM.**

    ```
    $ scripts/in-linux-container.sh bash -c 'cd wflevels/iceland_cuckoo_village && python3 timeline.py'
    timeline selftest: OK (closest neighbours 2.24 m apart, tightest gate 0.26 m, Journey up to 1.22 m/s, lap 223 s, widest u=0.95; figures top out at v=-0.17 below the dial 0.02 and hatch -0.02; dial 10.7 % of picture height)
    $ scripts/in-linux-container.sh python3 tests/verify_iceland_cuckoo_village_forth.py
    4984 frames; worst position 0.068 mm, rotation 2.28e-06 rev; 0 mismatches; zForth dictionary 19327 bytes after loading the director
    $ scripts/in-linux-container.sh python3 -m pytest -q tests/test_iceland_cuckoo_village.py
    ......                                                                   [100%]
    6 passed in 67.71s (0:01:07)
    ```

    PASS: the cases cover every action boundary at ±3 ms, every puffin call edge, the show frame by frame at 00, 01, 10 and 12, entry at 09:59:59, 10:00:10, 10:30:04, 23:59:59, noon and midnight, jumps both ways, a whole Journey quarter, dawn and dusk, Still, lights off and Houses 0, 6 and 24. As a mutation check, changing one constant in lad 1's turn gave 4746 mismatches.

4. **Journey clearance and the held view.**

    The clearance output is the build's line in step 1: 1.25 m minimum eye distance with all 24 houses standing, 15939 near-plane rays clear, and the front view sees all 37 targets.

    <img src="2026-12-02-icelandic-cuckoo-village/greybox/sheet-journey.png" width="700">

    PASS (grey-box): no clipping in the eight lap frames, and the camera is held at the front through each show. A plain sky box stands in for the skydome, and its edges show, so "no sky seam" waits for phase 4.

5. **Settings stand-ins change the running scene.**

    <img src="2026-12-02-icelandic-cuckoo-village/greybox/sheet-light-houses.png" width="700">

    PASS (grey-box): Houses 0, 6 and 24 add whole houses in the fixed order, Window lights off darkens the windows at 21:40, and Still holds the front view. These run through override cells 297 to 299 (README), not the settings form, which is phase 5.

## Dressing verification (2026‑12‑09)

Phase 4 (plan build step 4), desktop only, in the project's containers. As before, `capture.py` refuses to take a frame until the camera, all 13 lads and props, the puffin and the 24 house cells match `timeline.py` within 20 mm; all 64 frames matched to under 0.1 mm.

1. **Cast scale, dial and skydome in the front view (06:00, 10:08, 12:00, 18:00, 21:40, 23:00).**

    ```
    $ bash wflevels/iceland_cuckoo_village/build.sh
    Journey clearance: 0.88 m minimum eye distance; 15939 near-plane samples clear; the front view sees all 37 targets (dial, hatch, puffin, 13 lads, 13 marks); 14472 static triangles; the route stays within 73 % of the skydome's radius
    Yule Lads' Cove: 167 actors, 23122 triangles (without the dome)
    ✓ built /src/wflevels/iceland_cuckoo_village.iff (3520512 bytes)
    ✓ built /src/wflevels/iceland_cuckoo_village-standalone.iff (3524608 bytes)
    $ scripts/in-linux-container.sh xvfb-run -a -s "-screen 0 1280x720x24" bash /build/iceland-caps/final.sh
    $ grep -c "engine vs timeline.py: 0.0 mm" /tmp/claude-1000/s/516187819751/scratchpad/p4-caps.log
    61
    ```

    On-screen heights in the 720p front view (projected from the meshes, at home and on the marks at :10):

    ```
    (1, 'Sheep-Cote Clod', 2.79, 63, 75)
    (2, 'Gully Gawk', 2.27, 49, 57)
    (3, 'Stubby', 1.84, 38, 45)
    (4, 'Spoon Licker', 3.22, 66, 77)
    (5, 'Pot Licker', 2.32, 46, 54)
    (6, 'Bowl Licker', 2.71, 54, 62)
    (7, 'Door Slammer', 2.49, 49, 57)
    (8, 'Skyr Gobbler', 2.44, 48, 56)
    (9, 'Sausage Swiper', 2.92, 59, 67)
    (10, 'Window Peeper', 2.47, 50, 58)
    (11, 'Door Sniffer', 3.09, 65, 74)
    (12, 'Meat Hook', 2.49, 54, 62)
    (13, 'Candle Beggar', 2.59, 58, 67)
    puffin 0.96 m 19 px
    ```

    <img src="2026-12-02-icelandic-cuckoo-village/dressed/front-10-08-still.png" width="700">

    <img src="2026-12-02-icelandic-cuckoo-village/dressed/sheet-day.png" width="700">

    PASS (desktop): every lad is now 38 to 77 px tall, against the grey-box's 25 px failing baseline, and the thirteen differ in build, hat, robe and prop. The dial reads at 10.7 %, and the hatch and puffin are visible. The day, twilight and night domes crossfade on the HOWTO schedule, the windows and lamps light after dusk, and the dial stays readable at night.

2. **The whole 12:00 show, 01:00's single call and the three solos with the 1.5× cast.**

    <img src="2026-12-02-icelandic-cuckoo-village/dressed/sheet-hour-12-00.png" width="700">

    <img src="2026-12-02-icelandic-cuckoo-village/dressed/hour-01-00-one-call.png" width="700">

    <img src="2026-12-02-icelandic-cuckoo-village/dressed/sheet-solos.png" width="700">

    PASS (desktop): the line forms by :03, advances and is home by :21.9. Each soloist uses only his own gate. The puffin is out on the twelfth call at 12:00:16.8 and on the single call at 01:00:01.4.

3. **The Journey at 12:00 (12 frames round a lap) and at 06:00, 18:00 and 23:00 (6 each).**

    <img src="2026-12-02-icelandic-cuckoo-village/dressed/sheet-journey-noon.png" width="700">

    <img src="2026-12-02-icelandic-cuckoo-village/dressed/sheet-journey-twilight-night.png" width="700">

    PASS by day and night, FAIL at twilight (minor). The route is clear, the grass runs to the dome, and there is no panorama seam or black gap. During the dawn and dusk crossfades, faint light lines trace the dome's triangle edges, with one darker arc, visible at 1:1. Lantern Bridge, which uses the same shared `clock_common/sky_dome.py`, shows the same artifact more faintly when captured at 18:00 and 06:02. It is not fixed here: the builder is shared and engine changes are out of scope. An earlier dome (r 34) also showed a missing-layer patch in the corner at 06:00; enlarging it to r 37 removed that.

4. **Reference model, real VM and the gates after the scale and life changes.**

    ```
    $ scripts/in-linux-container.sh bash -c 'cd wflevels/iceland_cuckoo_village && python3 timeline.py'
    timeline selftest: OK (closest neighbours 1.79 m apart, tightest gate 0.18 m, Journey up to 1.22 m/s, lap 223 s, widest u=0.97; figures top out at v=-0.10 below the dial 0.02 and hatch -0.02; dial 10.7 % of picture height)
    plan layout_data: layout holds together
    level houses: layout holds together
    $ scripts/in-linux-container.sh python3 tests/verify_iceland_cuckoo_village_forth.py
    4984 frames; worst position 0.099 mm, rotation 5.31e-05 rev; 0 mismatches; zForth dictionary 21404 bytes after loading the director
    $ scripts/in-linux-container.sh python3 -m pytest -q tests/test_iceland_cuckoo_village.py
    ......                                                                   [100%]
    6 passed in 110.45s (0:01:50)
    ```

    PASS. The waterfall's streaks are a seamless sawtooth (period 1 s, step 0.75 m), compared modulo the step in both the self-test and the VM test. Every new life period divides 3600 s.

5. **Settings stand-ins and the budget.**

    <img src="2026-12-02-icelandic-cuckoo-village/dressed/sheet-variants.png" width="700">

    ```
    day 10:08: 112 mesh actors drawn (1 dome layers), 20510 triangles
    night 21:40: 126 mesh actors drawn (1 dome layers), 20630 triangles
    dusk 18:00: 123 mesh actors drawn (3 dome layers), 26374 triangles
    day, Houses 24: 129 mesh actors, 24218 triangles
    ```

    PASS (desktop): Houses 6 and 24 and Window lights off change the running scene; the smoke follows the Houses count. The budget is about 1.5× Lantern Bridge's draw calls and triangles; the README lists reductions that keep all thirteen. **Not measured on a device** (phase 6).

## Settings verification (2026‑12‑10)

Phase 5 (plan build step 5) followed the recipe [Adding a settings object to a level](../level-building.md#adding-a-settings-object-to-a-level), corrected in the same commit where it was wrong (the list is in the level README). Desktop only, in the project's containers.

1. **The type: `.oas`, `.oad`, registration and the codegen oracle.**

    ```
    $ … catalog wfsource/source/oas/icelandvillagesettings.oad   (live fields)
    Window lights 129 0 1 1 True
    Camera motion 130 0 1 0 True
    Houses 131 0 24 13 True
    Seasonal events 132 0 1 1 True
    Show framerate 134 0 1 1 True
    $ git diff --stat wfsource/source/oas
     wfsource/source/oas/objects.c     | 7 +++++++
     wfsource/source/oas/objects.col   | 1 +
     wfsource/source/oas/objects.e     | 1 +
     wfsource/source/oas/objects.h     | 1 +
     wfsource/source/oas/objects.inc   | 2 ++
     wfsource/source/oas/objects.lc    | 1 +
     wfsource/source/oas/objects.mac   | 1 +
     wfsource/source/oas/objects.names | 1 +
     8 files changed, 15 insertions(+)
    $ WF_CONTAINER_IMAGE=blender scripts/in-linux-container.sh cargo test -q --manifest-path wftools/oas2oad-rs/Cargo.toml
    1/71 .oas did not reproduce their golden .oad:
      gold: produced 192419 bytes, golden is 192419 bytes
    test result: FAILED. 1 passed; 1 failed; 0 ignored; 0 measured; 0 filtered out; finished in 4.44s
    ```

    PASS for this type: `icelandvillagesettings.oad` reproduces byte for byte, and the type is appended after `AdventSettings`. The one failure is `gold`, which is untouched here. It fails against `HEAD`'s own `objects.lc` too, so it predates this work.

2. **The level holds it and the director reads it; the real VM agrees, with and without a holder.**

    ```
    $ bash wflevels/iceland_cuckoo_village/build.sh
      editable objects: 1 (Yule Lads' Cove)
    Yule Lads' Cove: 168 actors, 23122 triangles (without the dome)
    ✓ built /src/wflevels/iceland_cuckoo_village-standalone.iff (3532800 bytes)
    : ic-still 10 130 property@ if else drop 0 then ;
    : ic-houses 10 131 property@ if else drop 13 then ;
    : ic-lights 10 129 property@ if else drop 1 then ;
    $ scripts/in-linux-container.sh python3 tests/verify_iceland_cuckoo_village_forth.py
    4987 frames; worst position 0.099 mm, rotation 5.31e-05 rev; 0 mismatches; zForth dictionary 21450 bytes after loading the director
    (mutation: Houses read from the wrong field: 9045 mismatches)
    $ scripts/in-linux-container.sh python3 -m pytest -q tests/test_iceland_cuckoo_village.py tests/test_iceland_cuckoo_village_settings.py
    ...............                                                          [100%]
    15 passed in 137.21s (0:02:17)
    ```

    PASS. The timeline self-test now also asserts every position at Houses 0 and 24.

3. **The rebuilt engine runs each setting through the real holder.** Houses 0, 13 and 24; Window lights on and off; Journey and Still.

    ```
    $ scripts/in-linux-container.sh scripts/build-wf-game-container.sh
    [89/89] Linking CXX executable /build/wf-game/src/engine/wf_game
    $ scripts/in-linux-container.sh xvfb-run -a -s "-screen 0 1280x720x24" bash /build/iceland-caps/p5.sh
    /build/iceland-caps/p5/10-08-00-still-houses0.png  engine vs timeline.py: 0.0 mm worst over camera, 13 lads, 13 props, puffin, houses
    /build/iceland-caps/p5/10-08-00-still-houses13.png  engine vs timeline.py: 0.0 mm worst over camera, 13 lads, 13 props, puffin, houses
    /build/iceland-caps/p5/10-08-00-still-houses24.png  engine vs timeline.py: 0.0 mm worst over camera, 13 lads, 13 props, puffin, houses
    /build/iceland-caps/p5/21-40-00-still-lights-on.png  engine vs timeline.py: 0.0 mm worst over camera, 13 lads, 13 props, puffin, houses
    /build/iceland-caps/p5/21-40-00-still-lights-off.png  engine vs timeline.py: 0.0 mm worst over camera, 13 lads, 13 props, puffin, houses
    /build/iceland-caps/p5/10-02-00-journey.png  engine vs timeline.py: 0.0 mm worst over camera, 13 lads, 13 props, puffin, houses
    /build/iceland-caps/p5/12-00-10.0-journey.png  engine vs timeline.py: 0.0 mm worst over camera, 13 lads, 13 props, puffin, houses
    /build/iceland-caps/p5/10-02-00-still-still.png  engine vs timeline.py: 0.0 mm worst over camera, 13 lads, 13 props, puffin, houses
    lights on vs off: pixels differing by >40: 930 bbox (44, 329, 1238, 696)
    ```

    <img src="2026-12-02-icelandic-cuckoo-village/dressed/sheet-settings-holder.png" width="700">

    PASS (desktop). Each frame matched `timeline.py` under its own setting: the camera for Journey and Still, and all 24 house cells for Houses. Window lights off darkens the windows and lamps.

4. **Phone asset and audit.**

    ```
    $ python3 scripts/gen-settings-capabilities.py … --out android/screensaver/src/clocks/assets/iceland-cuckoo-village-settings.json
    Settings capabilities: 1 owner(s) in android/screensaver/src/clocks/assets/iceland-cuckoo-village-settings.json
    $ python3 -c "… audit('iceland_cuckoo_village')"
    iceland_cuckoo_village IcelandVillageSettings {'type': 'yes', 'fields': 'yes', 'level': 'yes', 'director': 'yes', 'phone': 'yes', 'test': 'yes'}
    $ python3 scripts/audit-level-settings.py --roster clocks --strict
    18 levels audited, 16 without a complete settings object
    ```

    PASS for this level: all six pieces are present. It is not on the Clocks roster until phase 6, so the roster audit does not list it. The roster's exit code 1 comes from 16 other levels, mostly missing their phone assets, which predates this work. **Not done:** the recipe's device check (hold OK and see the form), which is phase 6.

