# Yule Lads' Cove: an Icelandic cuckoo clock village

**Closed 2026‑12‑19 at Will's request, with the checks below not done.** It is built, in the WF Clocks bundle and deployed; Will accepted what he looked at (see below). **Not verified:** the sky crossfades on the other target GPUs (the Pixel showed Dusk and Night clean on 2026‑12‑17 and Dawn was not seen; the tablet was not run); Will's look at the river now led round the village (2026‑12‑17); and the unticked [Acceptance](#acceptance) boxes, which no one went through. Moving-camera frame rate was measured on cast1 on 2026‑12‑17: 39 to 40 fps, never below 30 over 15 s.

**Status (2026‑12‑17): built, in the WF Clocks bundle and deployed; acceptance not complete.** Will accepted the house placement and camera journey (2026‑12‑14) and the numerals (2026‑12‑15, and again 2026‑12‑17: "numerals look fine"). Still open: the moving-camera frame rate with the current build, the sky crossfades on all target GPUs, and the unticked [Acceptance](#acceptance) boxes. The current state is in the [level README](../../wflevels/iceland_cuckoo_village/README.md) and [checklist audit](../investigations/2026-12-12-yule-lads-cove-checklist-audit.md); the drawings and dated verification sections below are historical. The scene is a whimsical Icelandic setting, not a reconstruction of one specific farm. No sound is implemented.

**Day/night and Roman dial update:** Will accepts the sky and time-of-day appearance as the AM/PM cue; the proposed extra dial aperture is canceled. Nighttime window lights remain a desirable part of the village appearance. The Roman option now uses one I–XII ring; the 24-hour Roman descriptions below record the earlier level. The rebuilt standalone and Clocks bundle and [desktop captures](../diagnostics/yule-roman-i-xii-2026-12-14/README.md) reflect the new ring.


## The idea

Small clusters of grass-roofed turf farm buildings nestle into a black basalt headland above a sheltered Atlantic cove. A large clock sits in the timber gable of the central farmhouse. Thirteen little bays follow the curve of the hillside, each with a Yule Lad and his unmistakable prop. At the hour they emerge in a procession along the front of the houses, each acting out his own bit of mischief. A puffin pops from a grassy burrow beside the dial and bobs the hour. Warm windows, grass, sea and a distant volcanic ridge make the little stage inviting even at night.

The Yule Lads traditionally arrive one at a time from 12 to 24 December and leave in turn through 6 January; their names and habits come from Icelandic folklore ([Visit Iceland](https://www.visiticeland.com/article/meet-the-icelandic-yule-troll-family/)). Puffins normally nest ashore in summer and spend winter at sea ([Visit Iceland](https://www.visiticeland.com/article/meet-the-peculiar-puffins-in-iceland/)). Here **all thirteen and the clockwork puffin appear every day**, deliberately bringing the two seasons together. Do not present the scene as a natural winter colony. The lads appear year-round; the separate seasonal shoe appears on 11–24 December when Seasonal events is enabled.

## Visual target

![Daytime concept: turf houses, clock, puffin and Yule Lads above the cove](2026-12-02-icelandic-cuckoo-village/village-day.png)

![Night concept: glowing windows, turf roofs and the northern lights](2026-12-02-icelandic-cuckoo-village/village-night.png)

![Hourly procession concept: the Yule Lads perform in front of the clock](2026-12-02-icelandic-cuckoo-village/hourly-parade.png)

These are generated concept art, not engine captures or construction drawings. They explore the materials and atmosphere; the exact count, individual props, bay layout, puffin position and sightlines follow the design below. The night picture's stacked bays are an alternative composition, not the specified single curved row.

## Shape and camera

### The river runs round the houses, 2026‑12‑17

Will: "Yule Lads' Cove river runs thru houses". It ran through the middle of house 13 and cut a corner of house 8, both shown at the default of 13 houses. The stream's course was drawn before the houses were set back, and the placement check compared houses, doors, bank and clock, but never the water.

![Seen from the Journey camera. Top, 13 houses: before and after. Bottom, all 24: the first new course, which seemed to enter the church, and the final one](2026-12-02-icelandic-cuckoo-village/river-before-after.png)

- The houses stay where Will accepted them. There is no gap among them wide enough for the river, so it now runs from the plunge pool round the east side, past the church and house 8, and down to the same mouth.
- With all 24 houses the church stands on that side. The first new course passed 0.6 m from it, and from above the river seemed to run into the church (Will: "did you check setting of max number of houses?"). It now swings wider, 2.2 m from the church at the nearest point.
- It bends smoothly, and lies on the land as it is drawn, 13 cm above it at each step.
- The build stops if the stream or its pool touches a house site (all 24) or the lads' bank, with 0.3 m to spare. Two tests: the old course must be refused for houses 8 and 13, and the land must not show through the water.

```
$ scripts/in-linux-container.sh python3 -m pytest -q tests/test_iceland*.py
33 passed in 259.23s (0:04:19)
$ capture.py, new build: 12:01:20 12:01:40 12:01:55 12:02:10; 12:01:20 --still; 12:01:20 --still --houses 24
engine vs timeline.py: 0.0 mm worst over camera, 13 lads, 13 props, puffin, houses, dial rings (runes), seasonal shoe   (all six)
```

PASS on the desktop, with 13 and with 24 houses. The wider course passes the same tests and pictures (12:02:05 to 12:02:30 with 24 houses). The first course, `clocks-a0835a900.apk` (sha256 `e625589a354a45c6…`) was installed on the Pixel (J‑af7f8b55ea35) and cast1 (J‑b58e6b3568a3) on 2026‑12‑17, and replaced there the same night by the wider one, `clocks-3b5e799f2.apk` (sha256 `c91808912700169a…`; cast1 J‑1a00f768e5db, Pixel J‑cf7fbddae34c). Will on the first: "it goes around for default"; the look with all 24 houses is open.

### A window shoe you can see, 2026‑12‑17

Will had not seen the shoe on the TV: it was two white blocks in a small dark window. It is now a laced leather boot with a wool cuff and
an orange in it, in a taller window beside the dial, and during Yule (11 to 24 December) a candle lights the pane behind it. The candle
belongs to the shoe, so the Window lights setting does not switch it off. Accepted by Will on cast1, 2026‑12‑17.

<img src="2026-12-02-icelandic-cuckoo-village/window-shoe.png" width="700" alt="The boot by day and at night: the front view and a close-up">

Checked on the build with this and the next change:

```
$ python3 -m pytest -q tests/test_iceland_cuckoo_village.py tests/test_iceland_cuckoo_village_settings.py tests/test_iceland_cuckoo_village_faces.py tests/test_iceland_cove_about.py tests/test_clock_time_of_day.py
1 failed, 53 passed in 317.59s (0:05:17)
$ python3 tests/verify_iceland_cuckoo_village_forth.py
5766 frames; worst position 0.140 mm, rotation 5.31e-05 rev; 0 mismatches
$ bash wflevels/iceland_cuckoo_village/build.sh
Journey clearance: 1.25 m minimum eye distance; 15939 near-plane samples clear; the front view sees all 37 targets
```

The one failure was the new Dawn and Dusk test's own limit (0.5 for a daylight difference of 0.49; it was 0 before). With the limit at 0.4
it passes.

### Dawn and Dusk as two pictures, 2026‑12‑17

The Time of day setting's Dawn and Dusk both showed the middle of a fade, 06:00 and 18:00, which is the same sky and light. They now
use the clocks' shared hours ([time_of_day.py](../../wflevels/clock_common/time_of_day.py)): 06:15, pale with 2 of 13 houses lit, and
18:06, deeper with 8 of 13 lit. Local time is unchanged, and the sky paintings are the same.
`test_the_settings_dawn_and_dusk_are_different_pictures` holds it. Accepted by Will on cast1, 2026‑12‑17.

<img src="2026-12-02-icelandic-cuckoo-village/dawn-dusk.png" width="700" alt="Dawn and Dusk before and now">

### Grass roofs over the bays, 2026‑12‑17

**Accepted by Will on cast1, 2026‑12‑17**, with the smoke.

Will: "compare the concept art vs. the level. note how the lads' coves are missing their little grass roofs. after you add them, you'll
have to raise the buildings behind them agan". Twelve bays now have a small gable: turf roof, wooden edge boards and a window that lights
with the lamps. Bay 7 has none; in the art it is the doorway under the clock. Bays 6 and 8 are lower, so the puffin and the window shoe
stay in view (`layout.BAY_APEX`). The hillside, its houses, the cliff, the peaks and the high part of the Journey stand 1.5 m higher
(`layout.HILL`), and the grass now meets the roofs without a ditch. From the front every default house's doorstep shows over the roofs; the leftmost hut moved half a metre for that.

![Before above, after below](2026-12-02-icelandic-cuckoo-village/bay-roofs-before-after.png)

### Current farmsteads and camera checks — 2026‑12‑13

**Grounding correction:** the Cast1 review exposed four houses on tall dark foundations. Their extra lifts have been removed, their footings changed to turf, and the hillside raised smoothly behind the bank; chimney smoke moves with each house. The bank and roofs still hide some chimney bases from the front, so drifting smoke can appear disconnected from that angle. The [front view](2026-12-02-icelandic-cuckoo-village/grounded-front.png) and [Journey view](2026-12-02-icelandic-cuckoo-village/grounded-journey.png) show the earlier grounded layout; the six-frame sheet below shows the subsequent placement correction. Full Clocks bundle installed and visually sampled on Cast1 in coordinator job J‑74819c2f40d3; the short capture does not cover the complete Journey.

Each three-gabled farm now reads as a connected group of rooms, with unequal roof heights and staggered fronts; interiors and connecting passages are not modeled. A few nearby huts are offset and turned to break up the continuous row. This follows the idea of Icelandic turf farm complexes such as [Glaumbær](https://traveliceland.is/places/glaumbaer), where connected rooms form a farmstead, and clusters of outbuildings such as [Hjarðarhagi](https://visitegilsstadir.is/en/things-to-see/turf-house-in-hjardarhagi/). The scene remains a stylized village, not a surveyed reconstruction. The Houses slider still adds or removes the 24 sites in a stable order; the default is 13.

The houses were set back from their original positions, and the rear cliff now stands 3.5 m behind its original position; the shoreline fish racks keep their previous sightlines. The eleventh hut is in front of the cliff, and the waterfall and upper stream follow the cliff. After Will spotted a blocked door, several sites were repositioned. The build now checks all 24 sites for overlapping roof/wall footprints, 1.3 m door approaches, the clock, the bay bank and the cliff columns. These are geometric checks; the arrangement still needs visual review. The eastern camera stop was raised to clear the changed houses.

![Current overhead and front-camera wireframes, including farm sites, chimneys and camera route](2026-12-02-icelandic-cuckoo-village/current-farmsteads-wireframe.png)

The [wireframe generator](2026-12-02-icelandic-cuckoo-village/build_current_wireframes.py) reads the current level geometry and camera path. The overhead outlines are site footprints; solid outlines are the first 13 sites, dashed outlines are the additional sites. Magenta boxes show the checked 1.3 m approaches to the modeled front doors. The front wireframe shows hidden edges, so it does not prove visual visibility. The earlier overhead and elevation drawings below retain the original plan numbers and are historical.

![Six desktop camera views around one journey](2026-12-02-icelandic-cuckoo-village/current-camera-contact.png)

| Check | Current result | Limit |
|---|---|---|
| Journey clearance | **Pass:** 1.25 m minimum eye clearance and 15,939 near-plane samples clear, with all 24 house sites included. | This checks collision and clipping, not visual composition or animation smoothness. |
| Front sightlines | **Pass:** the dial, hatch, puffin, 13 lads and 13 procession marks are visible at the tested front position. | Individual smoke sources and all other decorative details are not covered by this gate. |
| Real-engine camera views | Six frozen-time desktop captures regenerated after the hillside correction matched the reference camera and actor positions to 0.0 mm; the [individual frames](2026-12-02-icelandic-cuckoo-village/farmstead-camera-checks/) are available. | Stills do not verify movement in time. Review the over-roof and waterfall views in motion. |

The six-view contact sheet is desktop evidence; the Cast1 sample above is a separate, shorter review. The following drawings describe the earlier proposal.

**Journey visual review, 2026‑12‑13:** Will reviewed the full Cast1 recording from J‑41bbd5cd14d5 and said the camera journey seems fine, then identified a blocked house door. That recording predates the subsequent placement and cliff changes. It captured roughly five frames per second and has two brief gaps between segments, so it does not establish motion smoothness. Smoke remains a separate visual review.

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
| Seasonal events | On / Off | On; shows a shoe on the farmhouse windowsill from 11–24 December, local date |
| Numerals | Runes / Roman / Arabic | Runes (added 2026‑12‑11; see [Numerals](#numerals)) |
| Surf foam, Waterfall streaks, Grass, Shore puffins | On / Off each | On |
| Sea motion, Boat motion | On / Off each | On |
| Clockwork show | On / Off | On; off pauses the lads, gates and puffin, not the clock hands |
| Sky | On / Off | On |
| Sky detail | Full / Reduced | Reduced |
| Time of day | Local / Dawn / Day / Dusk / Night | Local; previews the sky and lighting only |
| Chimney smoke, Changing wind | On / Off each | On |
| Wind cycle, Smoke cycle and the other Smoke sliders | radios and sliders | see [`icelandvillagesettings.oas`](../../wfsource/source/oas/icelandvillagesettings.oas) |
| Show framerate | On / Off | On, the global sheet's default (and Mipmapping, also global) |

[![Level Settings form replica with the Houses slider focused](2026-12-02-icelandic-cuckoo-village/settings.png)](2026-12-02-icelandic-cuckoo-village/settings.html)

**Houses** follows the HOWTO standard: 24 sites in a fixed placement order, so a change adds or removes the next whole house and never moves the rest. The default 13 echoes the thirteen lads and is a proposal; the first sites are the ones the front view sees. Houses are turf farms, huts, fish-drying sheds and one timber church, scattered on terraces and turned to their own lanes, none in front of the dial. The thirteen bays, the clock gable and the puffin never depend on the count, and neither does the show. Window lights and chimney smoke follow the count.

[![The Houses slider at 6, 13 and 24: same order, nothing reshuffles](2026-12-02-icelandic-cuckoo-village/houses.png)](2026-12-02-icelandic-cuckoo-village/houses.html)

Every exposed setting must work. The Yule Lads and puffin perform all year; the separate window shoe appears from 11 through 24 December when Seasonal events is on. This is the Icelandic children's practice of leaving a shoe in a window for the Yule Lads, described by [Visit Iceland](https://www.visiticeland.com/article/christmas-in-iceland/). The director computes the date from local `WALL_DAY` on every frame, including after a date jump; Off hides it. The real-script VM checked both values at the boundaries in 2000, 2026, 2099, 2100 and 2400. The level still needs device visual and performance acceptance for the new decoration. The form is a replica of the level's own Level Settings form, so the TV and the phone open the same form. Adding the Houses field is a settings-holder change, which is pre-approved.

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
- [ ] Every setting changes the running scene; verify mute and audio focus if sound ships. — 2026‑12‑10, Settings step 3: Window lights, Camera motion and Houses change the running scene through the real holder. The Yule window shoe now responds to Seasonal events in the real-script VM; device verification remains open. No sound has shipped.
- [ ] On available Chromecasts, capture quarter and hour, test launcher and Dream, and record sustained frame time, memory, device, build and scene counts. Compare against a measured baseline and simplify if necessary; report unavailable devices rather than claiming a pass. — cast1 measured 2026‑12‑11 (Cost on cast1 below): 40.6–47.0 fps median at every probe, CPU 9.9–11.6 ms a frame, memory 75–83 MB, the 10:00 procession included. It stays open: the launcher and Dream tests and the other devices were not part of this job.

## Dial: which half of the day (HOWTO D6, decided)

**Superseded 2026‑12‑11 by the [Numerals](#numerals) setting** (Will: "add level settings for icelandic runes vs. roman vs. arabic numbers (default runes)"): the one-ring-at-a-time structure below stays for all three styles, and the Arabic labels are one choice of three. The 2026‑12‑10 text follows as it was.

**Decided (2026‑12‑10, Will via the coordinator): keep the 24-hour Arabic labels as built**, with no Roman numerals and no change to the dial art (Decision 7). The proposal as written: Iceland keeps the 24-hour clock, so the dial uses Arabic 24-hour labels as the German village does: one upright seven-segment ring at a time, **00–11 before noon and 12–23 after**, switched by the director at 00:00 and 12:00. It is built and running: the rings are cells 281 and 282, a pure function of the hour, and the real-VM test covers them. Two rings at once would leave the inner digits at about 5 px.

Legibility at 720p in the front view: the dial is about 80 px across and the digits 7 to 8 px tall. They read, but only just; at a glance 0 and 8, or 1 and 7, can be confused (Dressing step 1, the 1:1 crops). The Roman option now uses **I–XII**; the accepted sky supplies the AM/PM cue and a lit face can help readability.

[![Dial at 10:08 (00–11 ring) and 21:40 (12–23 ring), 1:1 and enlarged](2026-12-02-icelandic-cuckoo-village/dressed/zoom-procession-puffin-dial.png)](2026-12-02-icelandic-cuckoo-village/dressed/zoom-procession-puffin-dial.png)

## Numerals

**Added 2026‑12‑11** (Will: "add level settings for icelandic runes vs. roman vs. arabic numbers (default runes)"). It supersedes Decision 7. **Numerals** is a live radio setting on `IcelandVillageSettings`, appended after Seasonal events as field 133, so fields 129–132 and their saved values stay where they were. Its values are **Runes** (0, the default), **Roman** (1) and **Arabic** (2). Before the Roman migration, all three used two rings of twelve labels, 00–11 before noon and 12–23 after, one ring of one style drawn at a time, switched by the director at 00:00 and 12:00. The current Roman option uses one I–XII ring in cell 289. The word `ic-numerals` reads the field with `property@` and falls back to 0 (Runes) when the holder or the field is absent. Five visibility cells drive the rings: Runes 287 and 288, Roman 289, and Arabic 281 and 282. The glyphs and the mapping are in [numerals.py](../../wflevels/iceland_cuckoo_village/numerals.py).

### Which runes

No historic rune system numbered the hours of a clock, so the dial's runes are a design choice. These were the candidates. Each claim cites its source; anything not checked against a source says so.

| Candidate | What it is | 24 distinct glyphs, in an order? | Reads as Icelandic? | Source |
|---|---|---|---|---|
| (a) **Elder Futhark** | The 24-rune row, 2nd to 8th centuries; the Kylver stone (Gotland, c. 400) carries the whole row in order: ᚠᚢᚦᚨᚱᚲᚷᚹᚺᚾᛁᛃᛇᛈᛉᛊᛏᛒᛖᛗᛚᛜᛞᛟ | **Yes**: exactly 24, in an attested order, all straight strokes and distinct in shape | Norse, though older than Iceland: the row predates the settlement (874) | [Elder Futhark](https://en.wikipedia.org/wiki/Elder_Futhark) (Kylver row as encoded in Unicode) |
| (b) **Younger Futhark plus the medieval additions** | The 16 Viking-age runes, plus the medieval dotted runes (ᛂ, ᚵ, ᛑ, ᛔ …); Icelandic manuscripts of the 16th to 19th centuries used medieval runes | No: the additions have no fixed place in the row, and a dotted rune differs from its base rune only by a dot, which vanishes at 11 px | **Yes**: the runes of Viking-age and medieval Iceland | [Younger Futhark](https://en.wikipedia.org/wiki/Younger_Futhark), [Medieval runes](https://en.wikipedia.org/wiki/Medieval_runes) ("Many manuscripts written in Iceland through the 16th to 19th centuries featured medieval runes") |
| (c) **Runic calendar numbers** | The only historic system that used runes as numbers: the 19 golden numbers on runic calendars were the 16 Younger Futhark runes in order for 1–16 plus ᛮ árlaug, ᛯ tvímaðr and ᛰ belgþórr for 17–19 (Ole Worm documented it in 1636). Later calendars used pentadic numerals: strokes and hooks on a stave, up to 19 or 20 | **No**: it stops at 19 (pentadic at 20), so 20–23 would have to be invented. Pentadic 1–4 are one to four bars on a stave, which cannot be told apart at the dial's size | Scandinavian (Ole Worm's book is Danish); the symbol names are Old Norse | [Runic calendar](https://en.wikipedia.org/wiki/Runic_calendar), [Pentadic numerals](https://en.wikipedia.org/wiki/Pentadic_numerals), [Runic (Unicode block)](https://en.wikipedia.org/wiki/Runic_(Unicode_block)) (U+16EE–16F0, "used exclusively for enumerating years in runic calendars") |
| (d) **Anything specifically Icelandic** | Iceland's own reckoning was *fingrarím*, the finger calendar, for a long time "the Icelanders' only almanac"; Icelandic runic inscriptions use (b) | No 24-glyph set found. I found no source saying that fingrarím writes numbers or hours in runes; **not verified** (the University of Iceland almanac's fingrarím page did not load) | — | [Fingrarím](https://is.wikipedia.org/wiki/Fingrar%C3%ADm), [Vísindavefurinn: Hvað er vitað um fingrarím?](https://www.visindavefur.is/svar.php?id=84) |

**Chosen: (a), counted the way (c) counts.** Rune *n* of the row is the number *n*, as on the runic calendars, so **hour *n* is the *n*-th rune for 01–23, and 00 is the 24th rune, ᛟ**, as Roman writes midnight XXIV. It is the only set with 24 distinct glyphs in an attested order, and its straight strokes stay legible at the dial's size. The honest caveat is that it is Norse but older than Iceland, and no Icelander told the hours this way. Its first three runes, ᚠ ᚢ ᚦ, also open the Younger Futhark, so hours 1–3 match the calendar's golden numbers 1–3. The progress-bar investigation (2026‑12‑11) uses the same 24-rune row. If Will prefers (b) or (c), only the glyph table in `numerals.py` changes, but either would need invented glyphs or positions for some hours.

**No font is embedded.** The runes and Roman letters are drawn as flat strokes (two triangles each) in `numerals.py`, the way runes were carved: straight lines. Noto Sans Runic (SIL OFL) would permit embedding, but a font would mean a texture page and a text path the dial does not otherwise need.

| Hour | Rune | Name | Roman | Hour | Rune | Name | Roman |
|---|---|---|---|---|---|---|---|
| 00 | ᛟ | othala | XXIV | 12 | ᛃ | jera | XII |
| 01 | ᚠ | fehu | I | 13 | ᛇ | eihwaz | XIII |
| 02 | ᚢ | uruz | II | 14 | ᛈ | perth | XIV |
| 03 | ᚦ | thurisaz | III | 15 | ᛉ | algiz | XV |
| 04 | ᚨ | ansuz | IV | 16 | ᛊ | sowilo | XVI |
| 05 | ᚱ | raido | V | 17 | ᛏ | tiwaz | XVII |
| 06 | ᚲ | kaunan | VI | 18 | ᛒ | berkanan | XVIII |
| 07 | ᚷ | gebo | VII | 19 | ᛖ | ehwaz | XIX |
| 08 | ᚹ | wunjo | VIII | 20 | ᛗ | mannaz | XX |
| 09 | ᚺ | hagalaz | IX | 21 | ᛚ | laguz | XXI |
| 10 | ᚾ | naudiz | X | 22 | ᛜ | ingwaz | XXII |
| 11 | ᛁ | isaz | XI | 23 | ᛞ | dagaz | XXIII |

### Roman

**Current (2026‑12‑14): one I–XII ring, the same all day**, with the sky and the lit windows as the AM/PM cue. The next paragraph, the Roman column of the rune table and the Roman rows and renders under [Size and legibility](#size-and-legibility) describe the earlier 24-hour labels.

The labels are 24-hour Roman numerals: **XXIV, I … XI before noon and XII … XXIII after**. XXIV stands for 00, as on Italian 24-hour dials, and IV, IX, XIV and XIX are subtractive. The labels change at noon like the Arabic ones, so the dial needs **no night cue**: D7's cue was only for a 12-hour I–XII dial, where 3 and 15 would look the same. V and X are a little condensed, as on clock faces, so that XVIII still fits beside XVII at the foot of the dial.

### Size and legibility

`numerals.fit` keeps every label 4 cm clear of its neighbours, the minute ticks and the boss. Inside that limit, the rune row could be 0.58 m tall and Roman 0.32 m (XVIII against XVII is the binding pair). The chosen sizes:

| Style | Label height | Stroke | Radius | Height at 720p / 1080p, front view |
|---|---|---|---|---|
| Runes | 0.54 m | 7 cm | 1.25 m | about 11 / 16 px |
| Roman | 0.31 m | 5 cm | 1.30 m | about 6 / 9 px |
| Arabic (as shipped) | 0.40 m | 5.6 cm | 1.42 m | about 8 / 12 px |

**Renders** (desktop engine, Still, each frame checked against `timeline.py` before it was taken, the dial rings included: 0.0 mm). The sheet shows, per style, 10:08 (the 00–11 ring) and 14:40 (12–23) at 1080p and 10:08 at 720p, enlarged with the 1:1 crop inset. Runes read cleanly at both sizes. Roman reads at 1080p, but at 720p its narrow labels close up (XXIV, IX and IV smudge), so Roman is a 1080p style; cast1 runs 1080p. Arabic is unchanged.

[![Dial in the three Numerals styles, 1080p and 720p](2026-12-02-icelandic-cuckoo-village/numerals/dial-numerals.png)](2026-12-02-icelandic-cuckoo-village/numerals/dial-numerals.png)

[![The front view at 10:08 with the default Runes, 1080p](2026-12-02-icelandic-cuckoo-village/numerals/front-10-08-runes-1080.png)](2026-12-02-icelandic-cuckoo-village/numerals/front-10-08-runes-1080.png)

The settings form with Numerals focused (mockup, 1440 × 900):

[![Level Settings form with the Numerals radio buttons](2026-12-02-icelandic-cuckoo-village/settings-numerals.png)](2026-12-02-icelandic-cuckoo-village/settings-numerals.html)

### Cost

Only one label ring is ever drawn, so the draw count is the same in every style; Runes and Roman draw fewer triangles than Arabic's seven-segment digits (per ring, from the meshes: Arabic 1 452 / 1 140, Runes 66 / 88, Roman 76 / 126). Engine counters (desktop `--frame-profile`, Still, the second 5 s window's mean), with the chimney and smoke changes of the next section included in "after":

| Frame | Draws | Triangles | Render actors |
|---|---|---|---|
| Before (HEAD: Arabic, opaque smoke), 10:08 | 113 | 12 356 | 114 |
| After, Runes (default), 10:08 | 101 | 11 696 | 114 |
| After, Roman, 10:08 | 101 | 11 706 | 114 |
| After, Arabic, 10:08 | 101 | 12 356 | 114 |
| Before, 21:40 | 127 | 12 416 | 128 |
| After, Runes, 21:40 | 115 | 11 934 | 128 |
| After, Roman, 21:40 | 115 | 11 972 | 128 |
| After, Arabic, 21:40 | 115 | 12 416 | 128 |

The default draws 660 fewer triangles than before by day, and 482 fewer by night. The 12 fewer draws come from the smoke (next section). The level has 4 more actors (172), hidden ring actors that draw nothing. The cast1 profile's 113–130 draws are the reference, and nothing here rises above them, so no new cast1 profile was needed.

## Chimneys and smoke (2026‑12‑11)

**Stuck puffs, fixed 2026‑12‑17, accepted by Will on cast1 the same day.** Will: "there's always a smoke puff stuck on many(all?) houses in lads cove". Every chimney had a
fixed wisp (`SmokeBase`) beside its moving one. Now each has two moving wisps half a cycle apart (`layout.WISPS`), the same number of
actors. Removing the fixed puff left the texture margin in place. The two moving cards start 0.37 m below the cap.

**Packed texture check, 20 December 2026.** The 3D Clocks APK with Pier Boogie contains the same Yule Lads’ Cove standalone as the repository. Its 128-row smoke tile has 21 transparent bottom rows (16.4%). With the full vertical UV range, the lowest nonzero row reaches within one texel of the chimney pivot. The [smoke HOWTO](../howto/cuckoo-clock-village/smoke-and-translucency.md#1-chimney-smoke) explains the measurement and regression test.

![One smoke cycle, before on the left and after on the right](2026-12-02-icelandic-cuckoo-village/smoke-stuck-before-after.png)

Will, 2026‑12‑11: "Fix flicker on chimney tops" and, of the chimney smoke, "Are those supposed to be smoke from fireplaces? Make them translucent."

**Flicker: the cause.** Each chimney was a basalt stack (0.36 m square) from the roof to `top`, under a wider dark cap (0.44 m) from `top − 0.08` to `top`. The stack's top face and the cap's top face lay in the same plane at `top`. They faced the same way and overlapped, so the depth test had no winner, and the pair flickered between basalt and dark as the camera moved; the TV's depth buffer makes it worse. All 19 chimneys (farms and huts) had it.

**The fix.** The stack now ends half-way up the cap (`top − 0.04`, `scene.CHIMNEY_CAP`), so no two upward faces share a plane. [tests/test_iceland_cuckoo_village_faces.py](../../tests/test_iceland_cuckoo_village_faces.py) finds every pair of differently coloured faces of a model that share a plane, face the same way and overlap. It skips faces pointing straight down, because those are the bottoms of parts resting on the ground or on another part. Same-coloured pairs are allowed, because they sample the same atlas tile. Results of the check:
- **Before the fix:** 19 overlaps, one per chimney.
- **After the fix:** none in any house or smoke model. A mutation test rebuilds the old chimney and the check finds it.
- **Found elsewhere and not fixed (not chimneys):**
  - every lad has 4 small overlaps between the sides of his sleeves and his hands (31.5 cm² each);
  - the jetty has 2 between its deck edge and two posts (30 cm² each).

  Both are small; look at them only if they are seen to flicker.

**Smoke.** The Smoke actors are three grey spheres over each smoking chimney, shown with their house. They now use their own material, `IcelandCove-smoke`, with `wf_opacity` `layout.SMOKE_OPACITY` = 0.45. It is not prelit, so the puffs take the day and night light. `materials.material_for` assigns it, and only to the Smoke models; the test checks that.

Renders at 1080p, before (HEAD) and after, from the same frozen clocks. The close-ups are a Journey moment 6.3 m from house 3's chimney, minute 8 + 36.5 s of a quarter, at 14:08, 18:08 and 21:53. The front views are Still at 10:08, 18:00 and 21:40.
- **Chimney:** before, the cap tops are torn between basalt and dark triangles; after, they are clean.
- **Smoke:** the chimneys, roofs and sky now show through the puffs.
- **Colour:** the first try kept the old smoke grey (176, 178, 180), and the puffs read green-grey over turf and almost vanished at night. The smoke tile is now lighter (226, 228, 230), at the same opacity.

[![Chimney close-ups before and after, day, dusk and night](2026-12-02-icelandic-cuckoo-village/numerals/chimney-before-after.png)](2026-12-02-icelandic-cuckoo-village/numerals/chimney-before-after.png)

[![Front-view smoke before and after, day, dusk and night](2026-12-02-icelandic-cuckoo-village/numerals/smoke-before-after.png)](2026-12-02-icelandic-cuckoo-village/numerals/smoke-before-after.png)

**Cost.** The draw count falls, from 113 to 101 by day and from 127 to 115 by night (the counters are in the Numerals cost table above). Before, each of the 13 visible smoke actors was its own opaque draw. Now the engine's translucent pass draws them as one batch: no-palette draws go from 112 to 99, and other draws from 1 to 2. That pass uses the general program, which the frame already used for one draw, so no new shader enters the frame. Triangles and render actors are unchanged. Neither the draw count nor the program count rises, so no cast1 profile is needed. Blending is cheap here: 39 small spheres at a small share of the screen.

## Decisions (Will, 2026‑12‑09: "taking your recommendations")

1. ~~Year-round Yule Lads and puffin together, no seasonal mode~~ — accepted; a seasonal mode would be a separate design.
2. ~~**Houses** default 13, range 0 to 24, bays independent~~ — accepted.
3. ~~The thirteen-strong line procession~~ — accepted as drawn; the grey-box checks that it reads in the wide view, and smaller groups are the fallback.
4. ~~Working name **Yule Lads' Cove**~~ — accepted. The level id is `iceland_cuckoo_village` and never changes once saved Dream choices use it.
5. ~~Grey-box moved the front eye to (0, −26, 9) over the cove and grew the dial to r 1.95~~ — accepted (Will, 2026‑12‑09: "1. ok"); the 13-bay layout is untouched and shortening the arc stays the fallback.
6. ~~Cast scale~~ — accepted at my recommendation (Will, 2026‑12‑09: "2. your recommendation"): the lads and the puffin are scaled up in the final art (about 1.5× in the wide view) so the thirteen silhouettes read at 720p; the grey-box's lad height of about 25 px is the failing baseline.

7. ~~Dial labels (HOWTO D6)~~ — decided 2026‑12‑10: the proposed 24-hour Arabic labels stay, one ring at a time (00–11 before noon, 12–23 after); no Roman numerals, and the dial art is unchanged. **Superseded 2026‑12‑11** (Will: "add level settings for icelandic runes vs. roman vs. arabic numbers (default runes)"): a live **Numerals** setting, Runes (default), Roman or Arabic, each with the same two rings of twelve; Roman needs no night cue, because its labels are 24-hour (XXIV, I … XXIII) and switch at noon like the Arabic ones. See [Numerals](#numerals). **Superseded in part 2026‑12‑14:** Roman is now one I–XII ring ([Numerals](#numerals)).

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

    **On the Pixel 8 Pro, 2026‑12‑17** (`clocks-bb42d412a.apk`, `installed_sha256` `1e2f269d52f72f16…`, J‑91d5cd8e0032): at Dusk, with Sky detail at its default (Reduced), the part of the sky in the one picture taken shows no lines and no gap, at 133.1 fps; Night shows none either, at 127 to 131 fps. Dawn was not reached: the phone went to its home screen and the session ended (the app had not crashed).

    <img src="2026-12-02-icelandic-cuckoo-village/pixel-dusk.png" width="700">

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

## Journey frame rate on cast1 (2026‑12‑17)

**39 to 40 fps with the camera moving; no 15 s stretch below 30.** Presented frames, three fresh launches of one whole Journey lap
(225 s after a 20 s warm-up), in daylight at default settings (13 houses, reduced sky), with the grass roofs and the new smoke. App
`clocks-3b01b519c.apk` (`76e483e8…`); cast1's saved settings were the same before and after.

| Run (job) | fps | slowest 15 s | frames at 60 / 30 fps | PSS |
|---|---:|---:|---:|---:|
| 1 (`J‑be2cd3dd188a`) | 39.8 | 32.1 | 49.5 % / 50.4 % | 93.5 MiB |
| 2 (`J‑e1022183748a`) | 39.4 | 30.0 | 47.9 % / 52.0 % | 93.1 MiB |
| 3 (`J‑4340268fd888`) | 38.9 | 30.2 | 45.8 % / 54.1 % | 97.3 MiB |

Not measured: night, 24 houses, and a lap across the hour's procession.

## Cost on cast1 (2026‑12‑11)

**These figures are for the 2026‑12‑11 build; do not quote them for the current level.** The [checklist audit](../investigations/2026-12-12-yule-lads-cove-checklist-audit.md) later measured 8.79–11.53 engine fps on the moving Journey (2026‑12‑12, full-detail sky) and traced the cost to the sky domes. Reduced sky detail became the default and measured 29.97 fps with the camera Still at Dusk. The moving Journey and daytime have no recorded figure with that default, and the [sky-dome draw change](2026-12-16-mesh-mattes.md) of 2026‑12‑16 was measured on Cloudgate Gompa only.

**Above the 30 fps floor at every probe, below the 60 fps aim.** On chromecast‑test‑01 (Chromecast HD, 1080p59.94 output) the level runs at a median of **40.6 to 47.0 fps** in steady 5 s windows, at **9.9 to 11.6 ms of CPU a frame**. That is a third of the 33 ms floor, and under 16.7 ms too, so **the CPU does not set the frame rate**. Three of the five runs open with three to six windows locked at exactly 150 frames (30 fps) in the 15 to 30 s after launch, then settle at 200 to 269 frames, at the same CPU cost. So the limit is on the GPU or presentation side. Memory is 75 to 83 MB, and no `wf.log` has a FatalError or assert. The 10:00 procession costs no more than the rest of the hour.

**Method.** The round‑2 method of the Gompa plan (one-level probe). `screensaver-clocks-release-levelsettings1-fb8ec85dc.apk` (iceland1 plus the coordinator's level-settings Java) had three assets swapped by `scripts/swap-apk-assets.py`: `assets/cd.iff` (this level alone, cdpack with `shell.fth`), `assets/wf_args.txt` (`--frame-profile` added) and `assets/levels.manifest` (the one-level roster). The result is probe `probe-iceland-levelsettings1b.apk`, sha256 `e228a321…`.
- **Settings:** each one was set through the coordinator (`screensaver-setting-set`, `iceland-cuckoo-village.houses` and `.camera-motion`), and each check started the level with the `org.worldfoundry.screensaver.LEVEL` extra, the launch path that applies saved settings. Every check was 100 s (`APP=clocks`).
- **Night defaults:** the 00:41 run is from an earlier probe of the iceland1 APK, at its defaults with no setting involved.
- **Times:** local Bangkok wall clock, which the director follows. The window times are the ends of the 5 s windows from the job's logcat.

| Probe (job) | Local time | CPU ms a frame: median of the windows' p50 (p95) | worst window p95 | frames a 5 s window (median fps) | triangles | draws | app PSS |
|---|---|---|---|---|---|---|---|
| **Defaults, night**: Houses 13, lights on, Journey (`J‑ed2a04dd6a69`) | 00:41–00:43 | **10.62 (12.21)** | 13.04 | 188–237 (44.8) | 12 361 | 127 | 75.4 MB |
| **Defaults, day** (`J‑f6acfc1da321`) | 09:34–09:36 | **9.90 (11.97)** | 16.86 | 131–269 (47.0) | 12 100 | 113 | 76.4 MB |
| **Still** (`J‑5bf0065cc998`) | 09:48–09:50 | **10.22 (12.25)** | 12.93 | 178–220 (42.5) | 12 349 | 113 | 77.7 MB |
| **Houses 24** (`J‑f23cda0f80f8`) | 09:51–09:53 | **11.57 (13.18)** | 15.91 | 130–229 (40.6) | 13 951 | 130 | 82.9 MB |
| **Procession**, defaults over 10:00:00 (`J‑c0aad194eed8`) | 09:59–10:01 | **10.53 (12.50)** | 14.68 | 133–208 (40.6) | 12 278 | 113 | 82.8 MB |

Where the time goes (median of the windows' p50, ms):

| Probe | update | of which actors | of which director | render |
|---|---|---|---|---|
| Defaults, night | 1.94 | 0.82 | 1.01 | 8.63 |
| Defaults, day | 1.93 | 0.82 | 1.00 | 7.84 |
| Still | 1.99 | 0.86 | 1.02 | 8.16 |
| Houses 24 | 2.02 | 0.87 | 1.03 | 9.52 |
| Procession | 2.08 | 0.87 | 1.10 | 8.35 |

**The procession**, 5 s windows ending at:

| Window end | frames | CPU p50 (p95) | director p50 | render p50 | triangles |
|---|---|---|---|---|---|
| 09:59:54 | 204 | 10.53 (12.33) | 1.11 | 8.39 | 12 352 |
| 09:59:59 | 203 | 10.33 (12.18) | 1.09 | 8.22 | 12 336 |
| 10:00:04 | 205 | 10.43 (12.34) | 1.23 | 8.15 | 12 348 |
| 10:00:09 | 206 | 10.54 (12.54) | 1.26 | 8.16 | 12 355 |
| 10:00:14 | 203 | 10.62 (12.56) | 1.29 | 8.35 | 12 357 |
| 10:00:19 | 205 | 10.50 (12.34) | 1.27 | 8.09 | 12 352 |
| 10:00:24 | 204 | 10.76 (12.60) | 1.27 | 8.33 | 12 346 |
| 10:00:29 | 204 | 10.45 (12.65) | 1.06 | 8.30 | 12 343 |

The thirteen walking and the puffin's ten calls add about 0.2 ms to the director and nothing to the frame rate. The run's first six windows (09:59:04 to 09:59:34) held 133 to 160 frames, a steady 30 fps at about 11.5 ms of CPU, before the rate rose to about 41 fps. That is the same start-up phase as the other runs, before the show.

**What the numbers say**
- **The settings took.**
  - Houses 24 adds 17 draws (130 against 113: 11 houses and their smoke) and about 1 850 triangles, and costs about 1.7 ms of CPU and 6 fps.
  - Still holds the triangle count steady (12 346 to 12 376); on the Journey it varies with the view.
  - At night the lit windows and lamps add 14 draws (127 against 113).
- **The CPU is not the limit.** Even the worst 5 s window p95 (16.86 ms) is inside a 60 fps frame.
- **The start-up phase:** in the defaults‑day, Houses 24 and procession runs, the first windows after launch sit at exactly 30 fps (150 frames) and the later ones at 40 to 54 fps (200 to 269 frames), with no change in CPU cost. That looks like presentation running at every second vblank until something (GPU clocks, the display's frame-rate policy) settles. The frame profile has no GPU timer, so this is an inference, not a measurement, and the medians above include those windows. The night defaults and Still runs never dropped to it.
- **Memory** stays under the German village's 156 MB ceiling at every setting.
- **Reference:** the Gompa layout‑2 defaults cost 30.4 ms of CPU (29.0 fps), and its round‑2 shipped layout 14.09 ms. Yule Lads' Cove is the cheapest of the three on the CPU.

**Verdict:** PASS against the 30 fps floor (no steady window below 30), FAIL against the 60 fps aim. No reductions are proposed, since nothing fell under 30. If the aim matters, the evidence points to the GPU side:
- full-screen fill at 1080p: the opaque dome layer, plus the sea and ground planes under it;
- the 113 to 130 separate draws;

not to the director or the scene's 12 000 to 14 000 triangles. A GPU-timed capture (`simpleperf` or a `profile` job with a GPU trace) would be needed to rank them.

**Runs that did not count.**
- `J‑2dd31cc7ff03` (09:39, meant as Houses 24) started the level from the engine's own menu, which does not apply saved settings. It ran at Houses 13: 113 draws, no beach sheds in its screenshot.
- `J‑e1324af8db02` (09:44) failed with `target-left-foreground`. The first probe still carried the 19-entry `levels.manifest`, so the LEVEL extra asked a one-level bundle for TOC index 18 and the engine left; adding the one-level manifest to the probe fixed it.
- `J‑1b8bc5eed357` was cancelled by me, before it ran, for the same reason.
- The homeboard-tv deploy shared the device during the runs. Its app was stopped in the background, and every counted screenshot shows this level in front.

[![cast1, defaults by day, Journey (09:36)](2026-12-02-icelandic-cuckoo-village/cast1/cast1-defaults-0936-journey.png)](2026-12-02-icelandic-cuckoo-village/cast1/cast1-defaults-0936-journey.png)
[![cast1, Still (09:49)](2026-12-02-icelandic-cuckoo-village/cast1/cast1-still-0949.png)](2026-12-02-icelandic-cuckoo-village/cast1/cast1-still-0949.png)
[![cast1, Houses 24 (09:53)](2026-12-02-icelandic-cuckoo-village/cast1/cast1-houses24-0953.png)](2026-12-02-icelandic-cuckoo-village/cast1/cast1-houses24-0953.png)
[![cast1, just after the 10:00 show](2026-12-02-icelandic-cuckoo-village/cast1/cast1-after-show-1000.png)](2026-12-02-icelandic-cuckoo-village/cast1/cast1-after-show-1000.png)
[![cast1, defaults at night (00:43)](2026-12-02-icelandic-cuckoo-village/cast1/cast1-defaults-0043-night.png)](2026-12-02-icelandic-cuckoo-village/cast1/cast1-defaults-0043-night.png)

**Restore record.** The full pack `screensaver-clocks-release-levelsettings1-fb8ec85dc.apk` (sha256 `2536fad5…`, 31 848 830 bytes; nothing newer in `~/tmp/wf-apk-frozen`) was reinstalled by `J‑f65a002588f5` (10:03:38–10:04:10). The read-back by `screensaver-list` `J‑99dae8c2811c` (10:04:31) shows:
- the Clocks Dream `org.worldfoundry.game.clocks/…ClocksDreamService` selected and enabled;
- `clock = iceland_cuckoo_village`, with a roster of 19 levels, the last "Yule Lads' Cove";
- `stay_on_while_plugged_in` 0 and `activate_on_sleep` 1;
- `iceland-cuckoo-village.houses` listed and every level field at its default: window-lights true, camera-motion 0, houses 13, seasonal-events true, show-framerate true, mipmapping true.


## Loading screen (2026‑12‑11)

Will asked on 2026‑12‑11 for title-screen or loading artwork for Yule Lads' Cove. It is one image, shown by the Android player from the moment the level is selected until the first complete level frame is presented (HOWTO [Loading screens](../howto/combine-levels-chooser-and-screensaver-launch.md#loading-screens), plan [2026‑12‑06 Gompa loading screen](2026-12-06-gompa-loading-screen.md)).

**The image.** It is the day concept art, [`village-day.png`](2026-12-02-icelandic-cuckoo-village/village-day.png). It shows the thirteen Lads in a row under turf roofs, the puffin above the clock, the waterfall, the volcano and the sea, which match the built scene. The night version has a different tiered layout and is not used. The source is 1672×941 and 3.72&nbsp;MB, so [`make_loading_screen.py`](2026-12-02-icelandic-cuckoo-village/make_loading_screen.py) resizes it with Lanczos to [`loading-1280x720.png`](2026-12-02-icelandic-cuckoo-village/loading-1280x720.png), 2&nbsp;042&nbsp;412 bytes (sha256 `94046969…6dd38`), and leaves the source unchanged. That is about the same size as Gompa's 1200×675, 1.66&nbsp;MB `bridge-view.png`. The view decodes it as RGB_565, which takes 1.8&nbsp;MB of memory instead of 3.1&nbsp;MB at the source size. It is fitted to 1920×1080 at a scale of 1.5.

**Packaging.** `clocksLoadingArt` in `android/screensaver/build.gradle.kts` now lists one (source, asset) pair per level. Gompa's pair is unchanged, and `loading-1280x720.png` is copied to `loading/iceland_cuckoo_village.png`. `GompaLoadingView` opens that asset for this level, titles it "Yule Lads' Cove" from `levels.manifest` and, since the change below, draws the lava crack instead of a bar; the waving flags are only for Gompa. The APK grows by 2&nbsp;039&nbsp;707 bytes (from 31&nbsp;848&nbsp;830 to 33&nbsp;888&nbsp;537). No other level's art or bundle changes.

**Layout.** [`build_loading_mock.py`](2026-12-02-icelandic-cuckoo-village/build_loading_mock.py) replays the view's `onDraw` for a level that is not Gompa over the RGB_565 art. The image is fitted, unit = max(1, width/800), and a 150-unit gradient runs from transparent to `0xe6101719` along the lower edge, with the title at 21 units, the label at 15 units and a 5-unit bar. DejaVu Sans stands in for Roboto. The panel falls on the dark gravel path, the rocks and the jetty, below the row of Lads and their plinth. The title sits over the dark path, with the lupins at its left end. No Lad, the clock or the puffin is under the panel, so the art is not crowded.

The first mocks, with the plain bar, were in commit `75b43a8b3` (`loading-mock-*-panel.png`); the bar has since been replaced by the lava crack below, and the mock script now draws that.

These are the lower-left crops at full resolution; `--full DIR` writes the whole frames, which are too big for the bundle at 3.2&nbsp;MB. At 1920×1080 the title is 50&nbsp;px bold, cream `#FAEFD8`. Over the panelled background inside its box, the contrast is 6.8:1 at the median pixel and 4.8:1 at the 95th percentile (4.5:1 at 1280×720). The only weaker pixels, about 2.5:1, are the bright lupin heads under the first letter. At 50&nbsp;px that is legible on cast1's 1080p output.

**Tests.** `tests/test_loading_art.py` requires every packaged `loading/<level-id>.png` to be listed in the APK check, to name a level in `wflevels/clocks-menu.manifest`, and to decode completely (chunk CRCs, inflate, scanline filters) at the size recorded in `EXPECTED_SIZE` (1280×720 here). It keeps Gompa's pair as it was, and it guards the view's missing-asset branch so that a level without art, such as `minute_machine`, still gets the neutral screen. `scripts/check-screensaver-apk-assets.py clocks` reads the same Gradle pairs and compares each packaged image byte for byte with its source.

**On cast1.** `screensaver-clocks-release-loadingart1-fb8ec85dc.apk` (sha256 `4e6323b7…f333b9`, 33&nbsp;888&nbsp;537 bytes) is the newest pack, `levelsettings1-fb8ec85dc` plus this one asset added by `scripts/swap-apk-assets.py` and signed with the same debug key. Its engine is `fb8ec85dc`; its bundle, roster and the Java level-settings registry are unchanged. From a clean sparse worktree, the committed Gradle rule's `copyClocksLoadingArt` output matches the APK's asset (sha256 `94046969…6dd38`), and `check-screensaver-apk-assets.py clocks` passes for it (4 entries) and fails for `levelsettings1` (`missing assets/loading/iceland_cuckoo_village.png`). Install `J‑f162c5b35e61` was followed by check `J‑95888f8f6e8f`, which started the level with `org.worldfoundry.screensaver.LEVEL=iceland_cuckoo_village`. Its logcat:

```text
10:25:46.777 I TankPlayer: surface actual=1920x1080
10:25:48.872 I wf_dream: loading: start level=18 generation=1
10:25:48.966 I WFLoading: artwork drawn uptime-ms=286534809
10:26:00.277 I wf_dream: loading: progress generation=1 assets=0/7
10:26:00.328 I wf_dream: loading: progress generation=1 assets=7/7
10:26:00.328 I wf_dream: loading: progress generation=1 assets=0/0
10:26:00.640 I wf_dream: loading: presented generation=1
10:26:00.644 I WFLoading: completed indicator drawn; draws=179 draw-fps=15.327967
```

Level 18 is `iceland_cuckoo_village`, the last of the 19 in `levels.manifest`. The overlay was up for 11.7&nbsp;s, from the artwork's first draw to the presented frame. The capture at 10:25:56 shows it on the TV, with the art, the title in Roboto and "Loading…". It was taken during the 11.3&nbsp;s before the first asset count, a phase with no known total, so no bar is drawn. The capture at 30&nbsp;s shows the loaded scene with no overlay.

[![cast1 loading screen, 10:25:56](2026-12-02-icelandic-cuckoo-village/cast1/cast1-loading-1025.png)](2026-12-02-icelandic-cuckoo-village/cast1/cast1-loading-1025.png)
[![cast1 loading panel at full resolution](2026-12-02-icelandic-cuckoo-village/cast1/cast1-loading-1025-panel.png)](2026-12-02-icelandic-cuckoo-village/cast1/cast1-loading-1025-panel.png)

The read-back `screensaver-list` `J‑0de40d51e79f` (10:28) shows the following, the same as `J‑baa0830a3c8b` before the test (10:22). `loadingart1` stays on cast1 as the pack.
- The Clocks Dream is selected and enabled.
- `clock = iceland_cuckoo_village`, with 19 levels in the roster.
- `stay_on_while_plugged_in` is 0 and `activate_on_sleep` is 1.
- The level settings are window-lights true, camera-motion 0, houses 13, seasonal-events true, show-framerate true and mipmapping true.

**Open.**
- On cast1, almost all of the 11.7&nbsp;s falls in the phase with no known total. The seven permanent assets are counted within 50&nbsp;ms, so the bar barely shows. A more useful measure would need engine progress for that phase, which is out of scope here.
- The Pixel and the tablet (touch, portrait) have not been checked.
- The macOS and iOS hosts have no `WF_LOADING_ASSETS_DIR` entry for this level yet. `loading-1280x720.png` is the file to add there as `iceland_cuckoo_village.png`.

## Loading indicator: Night halo (2026‑12‑11, approved and deployed)

Will chose variation 4.13, **Night halo**, from [the progress-bar investigation](../investigations/2026-12-11-yule-lads-cove-progress-bars/variations.html) (`build_variations.py`, family 4 `volcano`, `{pal: 'osc', ex: 'halo'}`). He asked for it without the separate bar: the crack is the progress. Will approved it as previewed on 2026‑12‑11 ("approved, deploy it everywhere"), and `lavahalo1` is now installed on every device that carries the Clocks app (below).

**What it draws.** The crack sits where the bar was, from the left end to the right end of the panel, and is lit from the left end to the progress point. The rest is a dark, dotted, cooled crust. Under the lit part is a dark under-stroke, and around it is a glow made of three translucent strokes, because a paint shadow layer is unreliable on hardware canvases. The lit colour runs along the crack through the variation's three stops: `hsl(4+o·20, 90%, 28%)` at 0, `hsl(14+o·20, 100%, 50%)` at 0.6 and `hsl(40+o·18, 100%, 62%)` at 1, with `o = sin(t·0.8)·0.5+0.5`. A round halo is centred on the head. It fades from the head colour to an orange tail to clear, and it grows and brightens with progress, from 50&nbsp;% of its radius and 0.6 opacity when nothing is loaded to full size and 0.85 at 100&nbsp;%. It also breathes slowly (±8&nbsp;% radius). Everything is animated off the view's existing 67&nbsp;ms tick and sized in `unit`. The title and the "Loading…" or "Loading assets N%" text are unchanged. In the unknown phase (`progressState.filled()` = 0), only the crust and a small ember at the left end show.

**Style table.** `LoadingIndicator.STYLES` maps a level id to a style: `iceland_cuckoo_village` → `LAVA_HALO` and `monastery_village` → `PRAYER_FLAGS`. Every other level gets `BAR`, which is unchanged. Giving another level a style is one line there.

**Tuning constants** (`LoadingIndicator.java`, in `unit`, which is 2.4&nbsp;px on a 1080p screen):

| Constant | Value | Controls |
|---|---|---|
| `HALO_RADIUS` | 60 | halo radius at 100&nbsp;% (144&nbsp;px on 1080p) |
| `HALO_RADIUS_EMPTY` | 0.5 | fraction of that radius at 0&nbsp;% |
| `HALO_ALPHA`, `HALO_ALPHA_EMPTY` | 0.85, 0.6 | centre opacity at 100&nbsp;% and at 0&nbsp;% |
| `HALO_CORE`, `HALO_TAIL` | 0.3, 0.6 | where the head colour turns into the orange tail, and the tail's relative opacity |
| `HALO_BREATH` | 0.08 | breathing, as a fraction of the radius |
| `GLOW_COLOR`, `HALO_EDGE` | `0xff7a1e`, `0x00ff6414` | glow and tail colour, and the clear edge colour |
| `LAVA_WIDTH`, `LAVA_UNDER` | 6.5, 3 | crack thickness and the dark under-stroke's extra width |
| `LAVA_GLOW_WIDTH`, `LAVA_GLOW_LAYERS`, `LAVA_GLOW_ALPHA` | 3.4, 3, 34 | glow width (× crack), number of strokes and alpha of each |
| `CYCLE_RATE` | 0.8 | colour oscillation, radians per second |
| `CRUST_COLOR` | `0xcc1e0e08` | the unreached dotted crust |
| `lavaStops()` | | the three hue, saturation and lightness stops |

**Preview.** `build_loading_mock.py` replays the new drawing over the RGB_565 art at 1920×1080 and reads these constants from the Java file, so a change to a constant shows in the next preview. Below are the lower strips at 0.6 scale for 12&nbsp;%, 50&nbsp;% and 90&nbsp;%. The full frames (12, 50, 90 and 100&nbsp;%, indeterminate, and a colour-cycle pair at 50&nbsp;% for `t` = 0 and 4&nbsp;s) come from `--full DIR`.

[![Night halo at 12%](2026-12-02-icelandic-cuckoo-village/loading-lava-p012-panel.png)](2026-12-02-icelandic-cuckoo-village/loading-lava-p012-panel.png)
[![Night halo at 50%](2026-12-02-icelandic-cuckoo-village/loading-lava-p050-panel.png)](2026-12-02-icelandic-cuckoo-village/loading-lava-p050-panel.png)
[![Night halo at 90%](2026-12-02-icelandic-cuckoo-village/loading-lava-p090-panel.png)](2026-12-02-icelandic-cuckoo-village/loading-lava-p090-panel.png)

**Tuning done on the preview.** The first pass followed the variation literally, with a halo radius scaled from the 360&nbsp;px mock (about 120 units), which would have covered the title. A head-coloured glow also looked olive over the teal panel. The glow is now orange, made of three soft strokes. The halo has a bright core and an orange tail, and it starts smaller and dimmer at low progress.

**Legibility.** This is the cream title against the background with the halo drawn, inside the title's ink box, taking the worst of `t` = 0, 0.785, 1.96 and 4&nbsp;s:
- At 12&nbsp;%: median 7.0:1, 5th percentile 4.8:1.
- At 50&nbsp;%: median 7.0:1, 5th percentile 4.8:1.

These are the same as without the halo, which stops below the title. The minimum of 2.5:1 is the lupin heads under the first letter, as before. The label "Loading…", which sits closer to the halo at the left end, measures a median of 10.5:1 and a 5th percentile of 7.3:1 in the unknown phase, and 10.8:1 and 7.4:1 at 12&nbsp;%.

**APK.** `screensaver-clocks-release-lavahalo1-fb8ec85dc.apk` is 33&nbsp;892&nbsp;633 bytes, sha256 `4e8bc7f6…316d9a`. It is `loadingart1-fb8ec85dc` with only `classes.dex` replaced; there was no `numerals1` pack when it was built. The dex comes from Gradle `:screensaver:mergeDexClocksRelease` and differs from the pack's only by the `LoadingIndicator` and `LoadingIndicator$Style` classes and the changed view. The APK was aligned and signed with the same debug key. `check-screensaver-apk-assets.py clocks` passes for it from a clean sparse worktree.

**Tests.**
- `task test-screensaver-loading-state` now also runs `LoadingIndicatorTest`: the style of each level, and the colour maths.
- `tests/test_loading_art.py` checks:
  - the style table;
  - that the generic bar is drawn only in the `BAR` branch;
  - that the lava branch returns before Gompa's flags;
  - that no paint shadow layer is used;
  - that the mock renders a lava-coloured crack and no tan bar.

**Deployed (2026‑12‑11).** `lavahalo1` (sha256 `4e8bc7f6…316d9a`) was staged once and installed with `screensaver-install`; each install job's verify-launch step confirmed that digest on the device. Commit `53803c92a` was already on origin (another agent pushed on top of it at 10:58).

| Device | Install | Launch check | Loading overlay | Settings |
|---|---|---|---|---|
| cast1 `chromecast-test-01` | `J‑431cf125939f` | check `J‑1f98fbb52f1b` with `LEVEL=iceland_cuckoo_village` | captured during load (crust, ember halo, title) | same as before (`J‑75075d2b0aa8` / `J‑5cc014450cbc`) |
| tablet `tablet-lenovo-tab-p11-pro-19a57145` | `J‑d59d44e31c2c` | `screensaver-show` `J‑7f1760b8a1c9` | captured during load | identical before and after (`J‑43c1b412e28b` / `J‑0f1501d62b7a`) |
| Pixel `phone-pixel-8-pro` | `J‑265687bd7382` | `screensaver-show` `J‑559ab69c1bda` | captured during load; the scene loaded at 112&nbsp;fps (`J‑953e58d47531`) | same choices (`J‑f5c659226517` / `J‑b762bf5f6308`) |

- **Pixel settings.** `clock = random` and `change_after_minutes = 1` are kept. Its roster grew from 18 to 19 levels because this APK is newer than the one it had. The new per-level fields are at their defaults.
- **Not reached.** `chromecast-test-02` is in a personal pause and was left alone. The kitchen Nest Hub is cast-only.

cast1 logcat (`J‑1f98fbb52f1b`):

```text
11:08:03.630 I wf_dream: loading: start level=18 generation=1
11:08:03.735 I WFLoading: artwork drawn uptime-ms=289069578
11:08:15.204 I wf_dream: loading: progress generation=1 assets=0/7
11:08:15.256 I wf_dream: loading: progress generation=1 assets=7/7
11:08:15.641 I wf_dream: loading: presented generation=1
11:08:15.647 I WFLoading: completed indicator drawn; draws=177 draw-fps=14.858966
```

The overlay drew at 14.9 view draws per second, against 15.3 with the plain bar (`J‑95888f8f6e8f`), so the halo costs almost nothing.

Every capture shows the unknown phase: the dotted crust with the small ember halo at the left end, as in the indeterminate mock. On cast1 the lit crack exists only for the 0.4&nbsp;s between the first asset count and the presented frame, too short for the capture tool, so the lit states are shown only by the mocks above.

[![cast1 during load](2026-12-02-icelandic-cuckoo-village/cast1/cast1-lavahalo-loading.png)](2026-12-02-icelandic-cuckoo-village/cast1/cast1-lavahalo-loading.png)
[![tablet during load](2026-12-02-icelandic-cuckoo-village/cast1/tablet-lavahalo-loading.png)](2026-12-02-icelandic-cuckoo-village/cast1/tablet-lavahalo-loading.png)
[![Pixel during load](2026-12-02-icelandic-cuckoo-village/cast1/pixel-lavahalo-loading.png)](2026-12-02-icelandic-cuckoo-village/cast1/pixel-lavahalo-loading.png)

## Load time (2026‑12‑11)

Will asked (TODO "where do the 11&nbsp;s of loading go"): the Night halo moves only in the last half second, and the level will keep gaining assets. This section is the investigation. No engine or level code changed. It has no visible surface of its own; the loading screen is unchanged.

**Finding.** The 11.4&nbsp;s is not the level's content. It is Android re-decompressing the 79&nbsp;MB bundle from byte 0, twelve times. `cd.iff` is a *deflated* entry in the APK (79&nbsp;058&nbsp;944 bytes stored as 25&nbsp;872&nbsp;311). For a deflated asset larger than 64&nbsp;KB, `AAsset_seek64` goes to `StreamingZipInflater::seekAbsolute`. A forward seek inflates and discards the gap. A backward seek, even by one byte, restarts the inflater and inflates from the start of the file to the target ([`StreamingZipInflater.cpp`](https://android.googlesource.com/platform/frameworks/base/+/refs/heads/main/libs/androidfw/StreamingZipInflater.cpp), "rewind and reprocess the data from the beginning"; [`Asset.cpp`](https://android.googlesource.com/platform/frameworks/base/+/refs/heads/main/libs/androidfw/Asset.cpp) `_CompressedAsset::seek`). Yule Lads' Cove is the last of the 19 levels, so its PERM chunk starts at 72.85&nbsp;MB. Before the first asset count, `AssetManager::LoadPermanents` runs `ReadCompactMipAssets` (`asset/mipstream.hp`). That function reads each 12-byte asset header, then the RMUV, then each asset, through `ReadAlignedFileRange` (`asset/diskrange.hp`). Each read seeks back to the start of a 2&nbsp;KB sector the previous read has already passed. That is 12 backward seeks, each re-inflating about 73 to 75&nbsp;MB: 896&nbsp;MB of inflate at about 77.5&nbsp;MB/s on cast1, which is 11.6&nbsp;s. The same mechanism accounts for the 1.0&nbsp;s UI-font gap (`ui_font_engine.cc` opens a fresh handle and reads the UIFT chunk, the last TOC entry at 76.29&nbsp;MB) and the 0.9&nbsp;s before `loading: start` (`game.cc` seeks forward to the level at 72.75&nbsp;MB).

```mermaid
flowchart LR
    A["host start"] -->|"0.1–0.2 s"| B["audio ready"]
    B -->|"1.0 s: UI font,<br/>inflate 0 → 79 MB"| C["UI_FONT"]
    C -->|"0.9 s: seek to level,<br/>inflate 0 → 72.8 MB"| D["loading: start"]
    D -->|"0.002 s: RAM, TOC,<br/>ASMP, LVL (forward)"| E["Level::Level: leveldata"]
    E -->|"11.4–11.6 s: ReadCompactMipAssets,<br/>12 rewinds × ~74 MB"| F["assets=0/7"]
    F -->|"0.05 s"| G["assets=7/7"]
    G -->|"0.3–0.4 s"| H["presented"]
```

```mermaid
sequenceDiagram
    participant L as LoadPermanents
    participant R as ReadAlignedFileRange
    participant A as AAsset (deflated cd.iff)
    L->>R: header of asset k at offset o (unaligned)
    R->>A: seek(sector start of o), behind the read position
    A->>A: restart inflater, inflate 0 → 74.9 MB (about 1 s)
    R->>A: read 2048
    Note over L,A: pass 1: 6 headers, pass 2: RMUV, pass 3: 4 asset copies, then RestorePosition: 12 rewinds
    L->>L: AssetSlot ctor: progress 0/7 … 7/7 from memory (0.05 s)
```

### Timeline on cast1

Stage timestamps come from the coordinator logcat. `loading: start`, `progress` and `presented` are written by the engine thread through `__android_log_print`. The other lines are stdio, which the host's pump thread forwards; their timestamps are an upper bound on when they were written. Times are seconds after `loading: start`.

| Stage (log line that ends it) | J‑95888f8f6e8f 10:25 | J‑1f98fbb52f1b 11:08 | J‑2e6d445b270c 11:34 | J‑37506cd8595d 11:35 | Replay prediction at 77.5&nbsp;MB/s | What runs |
|---|---:|---:|---:|---:|---:|---|
| audio ready → `UI_FONT` | 1.003 | 1.289 | 0.988 | 1.044 | 1.02 | UIFT read, inflate to the end of the bundle |
| `UI_FONT` → `loading: start` | 0.890 | 0.929 | 0.937 | 0.956 | 0.94 | shell script, `SeekRandom` forward to level 18 |
| → `Level::Level: leveldata` | 0.002 | 0.002 | 0.002 | 0.002 | 0.00 | RAM, level TOC, ASMP, LVL, all forward |
| → `assets=0/7` | 11.403 | 11.572 | 11.417 | 11.493 | 11.56 | `ReadCompactMipAssets`, 12 backward seeks |
| → `assets=7/7` | 0.051 | 0.052 | 0.052 | 0.051 | 0.03 | `AssetSlot` from the in-memory copy |
| → `presented` | 0.312 | 0.385 | 0.305 | 0.341 | | actors, first frame, swap |
| `loading: start` → `presented` | 11.768 | 12.011 | 11.776 | 11.887 | | |

J‑2e6d445b270c is the first launch after `lavahalo1` was reinstalled (J‑6f151d821696), with another session's job (J‑666d1cf4fc41) between the install and it. J‑37506cd8595d ran straight after it, with the APK and its pages already read. Warm and cold page cache make no measurable difference, because the cost is CPU (inflate), not flash reads.

### Bundle size versus level content

The same level, the same engine and the same 7 PERM assets, from the one-level probe bundle (`probe-iceland-levelsettings1b.apk`, `cd.iff` 6.3&nbsp;MB, level at offset 0), installed with `screensaver-install` (J‑1f0349378702) and launched with the same check request (J‑48127a9549cf, 11:30):

| Stage | 19-level pack (3 runs) | One-level probe | Replay prediction for the probe |
|---|---:|---:|---:|
| audio ready → `UI_FONT` | 0.99–1.29 | 0.068 | 0.08 |
| `UI_FONT` → `loading: start` | 0.89–0.94 | 0.025 | 0.00 |
| `loading: start` → `assets=0/7` | 11.40–11.57 | **0.165** | 0.29 |
| `assets=0/7` → `assets=7/7` | 0.05 | 0.059 | 0.03 |
| `loading: start` → `presented` | 11.77–12.01 | **0.585** | |
| host start → `presented` | 13.8–14.4 | **0.865** | |

Same content, 16 times faster. The time scales with where the level sits in the bundle, not with the level's 3.5&nbsp;MB or its 7 assets. The probe is also slightly faster than its own prediction (0.165 against 0.29&nbsp;s), which suggests that small inflates run faster than the 77.5&nbsp;MB/s fitted on the long ones.

### A third point: Cloudgate Gompa

To check that the replay predicts a level with a different layout, not only the one it was fitted on: Cloudgate Gompa (`monastery_village`, L16, offset 32.36&nbsp;MB, 33.75&nbsp;MB PERM, 7 assets, and an IPLT or DLOG locator whose resume seek rewinds once inside `Level::Level`), J‑80cb83f4a1ae 11:36, same pack:

| Stage | Measured | Replay prediction |
|---|---:|---:|
| audio ready → `UI_FONT` | 1.036 | 1.02 |
| `UI_FONT` → `loading: start` | 0.352 | 0.42 |
| `loading: start` → `leveldata` | **0.960** | **0.90** (one rewind to the locator; Yule Lads' Cove has none and takes 0.002) |
| → `assets=0/7` | 9.671 | 9.39 |
| `assets=0/7` → `assets=7/7` | 0.611 | (the 33&nbsp;MB atlas upload, not modelled) |
| → `presented` | 1.413 | 0.44 of it is the forward seek past PERM |

The fit holds within about 0.3&nbsp;s on every modelled stage, including the 0.96&nbsp;s header rewind, which nothing but the seek model predicts.

### What the evidence rules out

| Candidate | Verdict | Evidence |
|---|---|---|
| Opening or paging the 79&nbsp;MB bundle from flash | Ruled out as flash I/O. The bundle matters only because it is deflated. | The same pre-count with a warm and a just-installed APK; the cost follows inflated bytes, not bytes read |
| Level TOC, asset map, LVL parse | Ruled out | `leveldata` line 2&nbsp;ms after `loading: start` |
| Registry, Forth/zForth, director compile | Ruled out in the gap | zForth lines come before `loading: start`; the actors follow `assets=0/0` |
| Texture or mesh decode, GPU upload, 4-slot VRAM allocation | Ruled out in the gap | uploads run inside the counted loop (0.05&nbsp;s); `AllocateRoomSlots` runs before `leveldata` |
| Shader compilation, audio, font | Not in the 11&nbsp;s. The font costs 1&nbsp;s *before* it, for the same inflate reason | timeline |
| Java host, loading view, Surface | Ruled out | the gap is between two engine-thread log lines |
| `DiskFileHD::ReadBytes` needing a seek before each read (the T3 TODO) | Not the cause | a seek to the current position is a no-op in `seekAbsolute`; the cost comes from seeks *backwards*, to re-read a sector |

Not used: `simpleperf`, because every Clocks APK reports `profileable: false` (apk-stage metadata), so a profile needs a rebuilt APK; and a desktop `strace` run, because the desktop reads a plain file, where seeks are free, and the root disk was at 1.2 to 2.4&nbsp;GB free, below the build stop line. The replay script below reproduces the device's numbers without either.

### Growth model

With `cd.iff` deflated, a level's load before the first asset count is about

`T ≈ (S + O + R·P) / r`

where `S` is the bundle size (the UI font read, paid by every level), `O` is the level's offset in the bundle (the seek), `P` ≈ the PERM chunk's offset, `R` is the number of backward seeks in `ReadCompactMipAssets`, and `r` ≈ 77.5&nbsp;MB/s on cast1. `R` is 11 or 12 for 5 to 7 PERM assets, 8 or 9 for 4 assets and 14 for 8. Each extra asset that shares a sector with its neighbour adds about 2 (its header in pass 1, its copy in pass 3).

| Change | Cost for Yule Lads' Cove (last level, `P` ≈ 73&nbsp;MB) | Fixed or growing |
|---|---|---|
| One more PERM asset | about +2 rewinds ≈ **+1.9&nbsp;s** | grows per asset, multiplied by the offset |
| +1&nbsp;MB inside its own PERM | up to +12&nbsp;MB inflated ≈ +0.15&nbsp;s | grows per MB |
| +1&nbsp;MB in any level ahead of it in the roster | +13&nbsp;MB inflated ≈ +0.17&nbsp;s | grows per MB |
| +1&nbsp;MB anywhere in the bundle | +0.013&nbsp;s (UI font) for every level | grows per MB |
| The level's own content, read once | 0.165&nbsp;s for all 3.5&nbsp;MB (probe) | fixed |

Measured points: the pack's last level (offset 72.75&nbsp;MB, 7 assets) at 11.40–11.57&nbsp;s; the same level at offset 0 at 0.165&nbsp;s; Cloudgate Gompa (offset 32.36&nbsp;MB, 7 assets) at 9.67&nbsp;s against 9.39&nbsp;s predicted. Replay predictions for every level of `lavahalo1`: Minute Machine (L0, 5 assets) 0.01&nbsp;s, Tide Harbour (L1) 0.04&nbsp;s, Cuckoo Village (L5, 8 assets) 1.6&nbsp;s, Dutch Cuckoo Village (L12) 4.0&nbsp;s, Cloudgate Gompa (L16) 9.4&nbsp;s plus 0.9&nbsp;s in its header, Lantern Bridge (L17) 11.1&nbsp;s, Yule Lads' Cove (L18) 11.6&nbsp;s. With a stored (uncompressed) `cd.iff`, every term but the content read goes away, and the remainder grows with bytes read from flash and the GPU uploads, which already report progress.

### Options

**(a) Shorten it.**

| Option | Effect (predicted) | Effort, risk | Files |
|---|---|---|---|
| **A1. Store `cd.iff` uncompressed in the APK** (`androidResources.noCompress += "iff"`). A stored asset is served from the mapped APK, so a seek costs nothing. | Yule Lads' Cove: start → `assets=0/7` from 11.5&nbsp;s to about 0.1&nbsp;s; UI font from 1.0 to about 0.05&nbsp;s; seek to the level from 0.9&nbsp;s to about 0. Launch → first frame from about 14 to about 1&nbsp;s, for every level and every future asset. | T2. Low risk. The APK file grows from 34 to about 87&nbsp;MB (installed size on the device grows by 53&nbsp;MB; cast1 has room). A 79&nbsp;MB mapping in a 32-bit process. | `android/screensaver/build.gradle.kts` (all flavours); `scripts/check-screensaver-apk-assets.py` (assert `cd.iff` is stored and 4-byte aligned); `scripts/swap-apk-assets.py` (keeps each entry's compression, so variants inherit it) |
| **A2. Read the PERM chunk once, forward, and parse it in memory**; let `ReadAlignedFileRange` reuse the sector it has just read instead of seeking back. | With the APK still deflated: 12 rewinds → 0 or 1, so start → `assets=0/7` drops to about 1&nbsp;s. The font's 1.0&nbsp;s and the seek's 0.9&nbsp;s remain and grow with the bundle. Room loads and mip restores still rewind. | T3. Medium risk: the asset path on every platform; needs Debug-first tests and a device check. | `wfsource/source/asset/mipstream.hp`, `wfsource/source/asset/diskrange.hp`, `wfsource/source/asset/assets.cc`, a test beside the existing asset tests; relates to the `DiskFileHD::ReadBytes` T3 TODO (`wfsource/source/hal/dfhd.cc`) |
| A3. Both | A1's result, and the engine stops depending on cheap seeks | A1 + A2 | as above |

Rejected: reordering the roster so the pinned level comes first (it moves the cost to other levels and breaks the saved index order); `AASSET_MODE_BUFFER` (inflates the whole 79&nbsp;MB into the heap for each of the two handles on a 1.4&nbsp;GB device); one asset per level (a large packaging change that still rewinds inside each level).

**(b) Report progress for the phase.**

| Option | What it counts | Effort, risk | Files |
|---|---|---|---|
| B0. Nothing new after A1 | After A1 the uncounted phase is about 0.1&nbsp;s; the existing 0/N to N/N count and the first frame cover the rest | none | none |
| B1. Count the reads in `ReadCompactMipAssets` | Known total once the headers are scanned: 2&nbsp;×&nbsp;assets + 2 range reads; each step is one rewind, about 1&nbsp;s, so the halo moves in 12 jumps. It counts the wrong thing: the cost is the hidden inflate, not the bytes. | T3, low to medium risk | `asset/mipstream.hp`, `asset/assets.cc`, `game/loading_events.h` (a stage field), `android/screensaver/src/main/cpp/dream_host.cc`, `LoadingProgress.java` |
| B2. Host-side estimate | Remember each level's last load time (SharedPreferences) and advance the halo against it until the real count arrives | T2, low risk; honest only approximately | `LoadingProgress.java`, `LoadingGeneration.java`, `TankPlayer.java` |

**Recommendation: A1, then measure.** It is a one-line build change that removes about 13 of the 14&nbsp;s on cast1 for every level, and it removes the term that would grow as Will adds assets. After it, the counted phase covers nearly all of what remains, so (b) is not needed. A2 is worth doing later as hygiene (T3), so the engine does not rely on cheap seeks, but it does not fix the font and seek costs on its own. Before landing A1, one cast1 check of the `lavahalo1` pack repacked with a stored `cd.iff` would confirm the prediction. It was not run here because the root disk was at 1.2&nbsp;GB free, below the 4&nbsp;GB stop line for building artefacts (the repack needs about 260&nbsp;MB).

**Possibly related, not verified.** The 2026‑12‑07 Gompa one-level test spent 8.25&nbsp;s *inside* its 0/13 to 13/13 count ([investigation](../investigations/2026-12-07-gompa-startup-performance.md)). That build streamed standalone mip levels from disk (`mipDisk`, `RestoreTextureMip`), and every such read seeks back. On a deflated bundle that is the same rewind. It was an older build that is no longer at hand, so this is a hypothesis for whoever picks up A2.

### Reproduce

- Timeline from a coordinator logcat: the `wf_dream` lines above (`start level`, `audio: miniaudio`, `UI_FONT`, `loading: start`, `Level::Level: leveldata`, `progress … assets=`, `presented`).
- Inflate cost per level and stage, and every backward seek: [`load_seek_replay.py`](2026-12-02-icelandic-cuckoo-village/load_seek_replay.py) `PACK.apk [LEVEL …] [--rewinds]`. It replays `game.cc`, `Level::Level`, `LoadLevelData`, `LoadPermanents`, `ReadCompactMipAssets` and `ReadAlignedFileRange` against the APK's own `cd.iff`. This copy defaults to the reader of the day (`--engine 5d2c651b9`) to reproduce the run below; for a current bundle use the shared copy, [`loading-and-load-time/load_seek_replay.py`](../howto/cuckoo-clock-village/loading-and-load-time/load_seek_replay.py), which defaults to `--engine a2` and whose tests prove it replays the committed clocks exactly as this one does.

```text
$ load_seek_replay.py screensaver-clocks-release-lavahalo1-fb8ec85dc.apk 0 16 17 18
assets/cd.iff: 79058944 bytes, deflated (25872311 in the APK)
UI font read (fresh handle, inflates to the end): 1.02 s; UIFT at 76.29 MB
level  assets  offset MB  seek s  header s  pre-count s (rewinds)  loop s
L0          5       0.00    0.00      0.00         0.01 (11)          0.00
L16         7      32.36    0.42      0.90         9.39 (12)          0.44
L17         7      69.68    0.90      0.00        11.08 (12)          0.03
L18         7      72.75    0.94      0.00        11.56 (12)          0.03
```

**Device left as found.** The probe was installed with `screensaver-install` (J‑1f0349378702), and `lavahalo1` (sha256 `4e8bc7f6…316d9a`, the newest full pack) was put back the same way (J‑6f151d821696, whose verify-launch confirmed that digest). `screensaver-list` before (J‑2fccf2e86f9b) and after (J‑fd1186075c15) are identical: Clocks dream selected, `enabled` 1, `activate_on_sleep` 1, `stay_on_while_plugged_in` 0, `clock` = `iceland_cuckoo_village`, the same 19-level roster, `change_after_minutes` 11, and every per-level field unchanged (Tide Harbour 0/0/0/0/0/0, krathongs 30, framerate on; Anamorphic Shards 0, framerate on; Yule Lads' Cove window lights on, camera Journey, Houses 13, seasonal events on, framerate on, mipmapping on). Logcats are in `build/coordinator-artifacts/loadtime-2026-12-11/` (not tracked).

### A1: stored bundles in every flavor (approved 2026‑12‑11)

Will approved A1 on 2026‑12‑11 ("A1 and update village HOWTO and level authoring docs"), then asked whether other levels have the same issue ("if so, we need to sweep and fix them, too"). They do: every flavor shipped deflated bundles, and the fix is the same build-wide setting.

**What changed** (commit `34f5b8122`):
- `androidResources { noCompress += ".iff" }` in `android/screensaver/build.gradle.kts`, set at the `android` level so it covers every flavor (clocks, aquarium, advent, seahorse, planted, tidespike, lavaspike), and in `android/app/build.gradle.kts` (the game apps).
- `scripts/check-screensaver-apk-assets.py` fails on any `assets/*.iff` that is deflated or not 4-byte aligned, and `--audit [APK|DIR …]` checks every APK in `~/tmp/wf-apk-frozen` and the Gradle outputs.
- `scripts/swap-apk-assets.py` always writes bundles stored. The six variant scripts that hard-coded a deflated `cd.iff` now store it.
- Tests: `tests/test_screensaver_apk_assets.py`.
- Docs: the level guide's [Load time on Android](../level-building.md#load-time-on-android-bundle-compression-and-level-position), the [FAQ entry](../level-design-troubleshooting.md#android-slow-load-deflated-bundle), the village HOWTO's [Load time and the pack](../howto/cuckoo-clock-village.md#load-time-and-the-pack), the pack HOWTO's [Loading screens](../howto/combine-levels-chooser-and-screensaver-launch.md#loading-screens), and notes in the [Gompa loading-screen plan](2026-12-06-gompa-loading-screen.md) and the [2026‑12‑07 investigation](../investigations/2026-12-07-gompa-startup-performance.md).

`zipalign` stays at `-p 4`: stored assets go on 4-byte boundaries, `.so` files on pages. A stored asset is mapped through `FileMap`, which rounds the offset down to a page itself, so page-aligning assets is not needed.

**Other assets read with seeks.** Nothing else in either Android project is both large and read with backward seeks. Every `cd.iff` and `menu-cd.iff` reader (`DiskFileHD`, the UI font, the level menu, room loads, `RestoreMipLevels`) uses the same bundle, so the setting covers them all. Sound effects and the MIDI soundfont (`audio/linux/sfx_library.cc`, `music.cc`) are read once, front to back. `wf_args.txt` is read with `AASSET_MODE_BUFFER`. `dream_host.cc`'s `bundleLevelCount` reads only the first sector. The Java side (loading PNGs, `levels.manifest`, settings JSON) reads each asset once.

**Sweep, every level of every bundle.** Replay of the deflated bundles as shipped or committed (`load_seek_replay.py --sweep`; rate 77.5&nbsp;MB/s). "Before A1: font + seek + header" is the UI font read plus everything before `Level::Level: leveldata`, paid before the loading counter can start. "Before A1: pre-count" is `ReadCompactMipAssets` plus any rewinds in the counted loop. "After A1" assumes PERM is read once at 100&nbsp;MB/s; only the device check measures it. The Clocks rows are the `lavahalo1` pack. The Aquarium rows are the committed bundles, because agent `ad9dbea08713c90bf` was rebuilding them on 2026‑12‑11. Advent, Tidespike and Lavaspike come from the last Gradle outputs, and the game apps from the committed `wflevels/*-cd.iff`.

Flagged over 2&nbsp;s before A1: Clocks 11 to 18 (The Corolla Gauge 2.2&nbsp;s, Dutch Cuckoo Village 4.0&nbsp;s, Mirror and Haze 3.5&nbsp;s, Globe 3.2&nbsp;s, Lava lamp 3.7&nbsp;s, Cloudgate Gompa 9.8&nbsp;s, Lantern Bridge 11.1&nbsp;s, Yule Lads' Cove 11.6&nbsp;s), and Aquarium Sea Stars (2.7&nbsp;s) and Discus (3.0&nbsp;s) in both of its bundles.

<details><summary>Full table (62 levels)</summary>

| Bundle | # | Level | Bundle MB | Level offset MB | PERM MB | Assets | Backward seeks | Before A1: font + seek + header s | Before A1: pre-count s | After A1: pre-count s |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Clocks cd.iff | 0 | Minute Machine | 79.1 | 0.00 | 0.00 | 5 | 11 | 1.02 | 0.01 | 0.00 |
| Clocks cd.iff | 1 | Tide Harbour | 79.1 | 0.21 | 0.00 | 4 | 9 | 1.02 | 0.04 | 0.00 |
| Clocks cd.iff | 2 | Train Loops | 79.1 | 1.18 | 0.00 | 4 | 9 | 1.04 | 0.14 | 0.00 |
| Clocks cd.iff | 3 | Bamboo Tipper and Pond | 79.1 | 1.48 | 0.14 | 4 | 8 | 1.04 | 0.17 | 0.00 |
| Clocks cd.iff | 4 | Triple-axis Tourbillon | 79.1 | 2.03 | 0.04 | 4 | 8 | 1.05 | 0.22 | 0.00 |
| Clocks cd.iff | 5 | Cuckoo Village | 79.1 | 3.24 | 6.48 | 8 | 14 | 1.06 | 1.67 | 0.06 |
| Clocks cd.iff | 6 | Moon Lantern | 79.1 | 12.56 | 0.14 | 4 | 8 | 1.18 | 1.31 | 0.00 |
| Clocks cd.iff | 7 | Metronome Forest | 79.1 | 13.59 | 0.04 | 4 | 8 | 1.20 | 1.42 | 0.00 |
| Clocks cd.iff | 8 | Lighthouse | 79.1 | 14.32 | 0.66 | 4 | 8 | 1.21 | 1.54 | 0.01 |
| Clocks cd.iff | 9 | Anamorphic Shards | 79.1 | 15.94 | 0.00 | 4 | 9 | 1.23 | 1.86 | 0.00 |
| Clocks cd.iff | 10 | Hour Tree | 79.1 | 16.02 | 0.07 | 4 | 8 | 1.23 | 1.67 | 0.00 |
| Clocks cd.iff | 11 | The Corolla Gauge | 79.1 | 17.20 | 4.20 | 4 | 9 | 1.53 | 2.16 **⚠** | 0.04 |
| Clocks cd.iff | 12 | Dutch Cuckoo Village | 79.1 | 22.12 | 4.39 | 7 | 12 | 1.31 | 4.04 **⚠** | 0.04 |
| Clocks cd.iff | 13 | Mirror and Haze | 79.1 | 30.20 | 0.00 | 4 | 9 | 1.41 | 3.51 **⚠** | 0.00 |
| Clocks cd.iff | 14 | Globe in a 24-hour Sun Ring | 79.1 | 30.41 | 1.05 | 4 | 8 | 1.41 | 3.24 **⚠** | 0.01 |
| Clocks cd.iff | 15 | Lava lamp | 79.1 | 31.75 | 0.00 | 4 | 9 | 1.43 | 3.70 **⚠** | 0.00 |
| Clocks cd.iff | 16 | Cloudgate Gompa | 79.1 | 32.36 | 33.75 | 7 | 13 | 2.34 | 9.82 **⚠** | 0.34 |
| Clocks cd.iff | 17 | Lantern Bridge | 79.1 | 69.68 | 2.29 | 7 | 12 | 1.92 | 11.11 **⚠** | 0.02 |
| Clocks cd.iff | 18 | Yule Lads' Cove | 79.1 | 72.75 | 2.29 | 7 | 12 | 1.96 | 11.59 **⚠** | 0.02 |
| Aquarium cd.iff | 0 | Clownfish & Sea Anemone | 26.5 | 0.00 | 0.01 | 5 | 11 | 0.34 | 0.01 | 0.00 |
| Aquarium cd.iff | 1 | Blue Shrimp | 26.5 | 0.20 | 0.01 | 5 | 11 | 0.35 | 0.04 | 0.00 |
| Aquarium cd.iff | 2 | Calm Betta | 26.5 | 0.52 | 0.01 | 5 | 11 | 0.35 | 0.08 | 0.00 |
| Aquarium cd.iff | 3 | Jellyfish | 26.5 | 0.75 | 0.01 | 5 | 11 | 0.35 | 0.12 | 0.00 |
| Aquarium cd.iff | 4 | Lionfish | 26.5 | 0.89 | 0.36 | 5 | 10 | 0.35 | 0.16 | 0.00 |
| Aquarium cd.iff | 5 | Planted Tank | 26.5 | 1.76 | 1.59 | 29 | 36 | 0.37 | 1.45 | 0.02 |
| Aquarium cd.iff | 6 | Asian Arowana | 26.5 | 3.59 | 0.13 | 5 | 11 | 0.39 | 0.52 | 0.00 |
| Aquarium cd.iff | 7 | Tiger Barbs | 26.5 | 3.94 | 0.07 | 5 | 10 | 0.39 | 0.53 | 0.00 |
| Aquarium cd.iff | 8 | Gulf of Thailand Reef | 26.5 | 4.24 | 2.10 | 5 | 10 | 0.40 | 0.80 | 0.02 |
| Aquarium cd.iff | 9 | Gulf of Thailand Reef - Anime | 26.5 | 12.34 | 2.10 | 5 | 10 | 0.50 | 1.85 | 0.02 |
| Aquarium cd.iff | 10 | Sea Stars | 26.5 | 20.19 | 0.53 | 5 | 10 | 0.60 | 2.68 **⚠** | 0.01 |
| Aquarium cd.iff | 11 | Discus | 26.5 | 22.53 | 0.54 | 5 | 11 | 0.94 | 2.98 **⚠** | 0.01 |
| Aquarium menu-cd.iff | 0 | Clownfish & Sea Anemone | 26.5 | 0.00 | 0.01 | 5 | 11 | 0.34 | 0.01 | 0.00 |
| Aquarium menu-cd.iff | 1 | Blue Shrimp | 26.5 | 0.19 | 0.01 | 5 | 11 | 0.35 | 0.04 | 0.00 |
| Aquarium menu-cd.iff | 2 | Calm Betta | 26.5 | 0.52 | 0.01 | 5 | 11 | 0.35 | 0.08 | 0.00 |
| Aquarium menu-cd.iff | 3 | Jellyfish | 26.5 | 0.74 | 0.01 | 5 | 11 | 0.35 | 0.12 | 0.00 |
| Aquarium menu-cd.iff | 4 | Lionfish | 26.5 | 0.89 | 0.36 | 5 | 10 | 0.35 | 0.16 | 0.00 |
| Aquarium menu-cd.iff | 5 | Planted Tank | 26.5 | 1.76 | 1.59 | 29 | 36 | 0.37 | 1.44 | 0.02 |
| Aquarium menu-cd.iff | 6 | Asian Arowana | 26.5 | 3.59 | 0.13 | 5 | 11 | 0.39 | 0.52 | 0.00 |
| Aquarium menu-cd.iff | 7 | Tiger Barbs | 26.5 | 3.94 | 0.07 | 5 | 10 | 0.39 | 0.53 | 0.00 |
| Aquarium menu-cd.iff | 8 | Gulf of Thailand Reef | 26.5 | 4.23 | 2.10 | 5 | 10 | 0.40 | 0.80 | 0.02 |
| Aquarium menu-cd.iff | 9 | Gulf of Thailand Reef - Anime | 26.5 | 12.33 | 2.10 | 5 | 10 | 0.50 | 1.85 | 0.02 |
| Aquarium menu-cd.iff | 10 | Sea Stars | 26.5 | 20.18 | 0.53 | 5 | 10 | 0.60 | 2.68 **⚠** | 0.01 |
| Aquarium menu-cd.iff | 11 | Discus | 26.5 | 22.52 | 0.54 | 5 | 11 | 0.94 | 2.98 **⚠** | 0.01 |
| Seahorse cd.iff | 0 | level 0 | 3.9 | 0.00 | 0.74 | 9 | 14 | 0.05 | 0.08 | 0.01 |
| Planted cd.iff | 0 | level 0 | 3.0 | 0.00 | 0.00 | 5 | 11 | 0.04 | 0.00 | 0.00 |
| Advent cd.iff | 0 | 24 Buildings | 11.3 | 0.00 | 0.00 | 4 | 9 | 0.15 | 0.01 | 0.00 |
| Advent menu-cd.iff | 0 | 24 Buildings | 11.3 | 0.00 | 0.00 | 4 | 9 | 0.15 | 0.01 | 0.00 |
| Tidespike cd.iff | 0 | level 0 | 3.5 | 0.00 | 0.00 | 4 | 9 | 0.05 | 0.01 | 0.00 |
| Lavaspike cd.iff | 0 | level 0 | 3.4 | 0.00 | 0.00 | 4 | 9 | 0.04 | 0.01 | 0.00 |
| Game condo | 0 | level 0 | 5.2 | 0.00 | 2.15 | 7 | 13 | 0.07 | 0.33 | 0.02 |
| Game qbert | 0 | level 0 | 3.1 | 0.00 | 0.02 | 5 | 11 | 0.04 | 0.01 | 0.00 |
| Game smb | 0 | level 0 | 3.4 | 0.00 | 0.01 | 12 | 23 | 0.04 | 0.02 | 0.00 |
| Game smb | 1 | level 1 | 3.4 | 0.16 | 0.01 | 11 | 21 | 0.05 | 0.06 | 0.00 |
| Game smb | 2 | level 2 | 3.4 | 0.32 | 0.01 | 8 | 16 | 0.05 | 0.08 | 0.00 |
| Game smb | 3 | level 3 | 3.4 | 0.46 | 0.01 | 10 | 19 | 0.05 | 0.13 | 0.00 |
| Game smb menu | 0 | World 1-1 | 3.4 | 0.00 | 0.01 | 12 | 23 | 0.04 | 0.02 | 0.00 |
| Game smb menu | 1 | World 1-2 | 3.4 | 0.16 | 0.01 | 11 | 21 | 0.05 | 0.06 | 0.00 |
| Game smb menu | 2 | World 1-3 | 3.4 | 0.32 | 0.01 | 8 | 16 | 0.05 | 0.08 | 0.00 |
| Game smb menu | 3 | World 1-4 | 3.4 | 0.46 | 0.01 | 10 | 19 | 0.05 | 0.13 | 0.00 |
| Game snowgoons | 0 | level 0 | 3.0 | 0.00 | 0.04 | 8 | 13 | 0.04 | 0.01 | 0.00 |
| Game aquarium | 0 | level 0 | 3.0 | 0.00 | 0.01 | 5 | 11 | 0.04 | 0.01 | 0.00 |

</details>

**Where the rewinds came from.** The 12 backward seeks are recent. Commit `5d2c651b9` ("Add Textile-packed mipmaps and measure cast1 memory", 2026‑12‑06 20:55) replaced `LoadPermanents`'s single forward `ReadBytes` of the PERM chunk with `ReadCompactMipAssets`, which reads each asset through `ReadAlignedFileRange`. Before it, a deflated bundle cost only the forward seek to the level and the UI font read. This fits Will's recollection, in the [2026‑12‑07 investigation](../investigations/2026-12-07-gompa-startup-performance.md), that Gompa used to load faster. The Aquarium APK of 2026‑12‑06 22:38 still carries the old engine (its `libwf_dream.so` has neither `invalid permanent asset chunk` nor `loading: start`), and it showed no pre-count gap even deflated (below). A2 would restore the single read (TODO).

**Device verification (2026‑12‑11, 19:13 to 19:30).**

`screensaver-clocks-release-stored1-fb8ec85dc.apk` is `lavahalo1` with only `assets/cd.iff` rewritten stored by `swap-apk-assets.py` (identical bytes; 87&nbsp;079&nbsp;193 bytes; sha256 `e07caf73…541919`). It passes `check-screensaver-apk-assets.py clocks` against HEAD's bundle, roster and art, where `lavahalo1` fails only on storage. Its 87&nbsp;MB is above the coordinator's 64&nbsp;MB default upload limit, so it was installed with `WF_CC_LARGE_APK=87079193 task chromecast:submit WORKFLOW=install APP=clocks` (cast1 J‑0f17e26d037b, tablet J‑f57a4025bdff, Pixel J‑0fec335063a9; each verify-launch passed).

cast1, seconds after `loading: start`, against the deflated baselines above:

| Stage | Yule Lads' Cove J‑efd900a04167 (first after install) | Yule Lads' Cove J‑fd941f3635d4 | Deflated baseline (J‑2e6d445b270c) | Cloudgate Gompa J‑6826abaaf39a | Deflated baseline (J‑80cb83f4a1ae) |
|---|---:|---:|---:|---:|---:|
| audio → `UI_FONT` | 0.075 | 0.020 | 0.988 | 0.023 | 1.036 |
| `UI_FONT` → `loading: start` | 0.029 | 0.020 | 0.937 | 0.022 | 0.352 |
| → `leveldata` | 0.008 | 0.009 | 0.002 | 0.016 | 0.960 |
| → `assets=0/N` | **0.049** | **0.016** | 11.419 | **0.518** | 10.631 |
| → `assets=N/N` | 0.124 | 0.090 | 11.471 | 1.208 | 11.242 |
| → `presented` | 0.511 | 0.433 | 11.776 | 2.189 | 12.655 |
| host start → `presented` | **0.78** | **0.54** | 13.82 | **2.28** | 14.12 |

Gompa's remaining 0.5&nbsp;s before its count is reading its 33.75&nbsp;MB PERM chunk once (about 67&nbsp;MB/s), and its 0.69&nbsp;s count is the atlas upload. Both now grow with the bytes, not with the offset.

**Aquarium, last tank (Discus, L11 of 12, offset 22.5&nbsp;MB).** Aquarium was not installed on cast1. Its newest build (Gradle output of 2026‑12‑06 22:38, `6470f9b7…`) was installed deflated (J‑536719f8cf27) and checked (J‑7a71318f8f5f), then installed stored (`d32d5bf3…`, J‑487860e8a168) and checked (J‑10570becc8b7), both with `LEVEL=aquarium_discus`. That build has no `loading:` lines, so the markers are stdio. Seconds after host start:

| Stage | Deflated | Stored |
|---|---:|---:|
| audio → `UI_FONT` | 0.431 | 0.045 |
| `UI_FONT` → `leveldata` (shell, seek to the level, header) | 0.542 | 0.032 |
| `leveldata` → first asset `PixelMap::Load` | 0.011 | 0.012 |
| host start → `ROOM-RENDER` | 1.180 | 0.306 |

The fix is bundle-wide: the font and seek terms go in Aquarium as in Clocks. The pre-count term shows no change here only because this engine predates `5d2c651b9`. An Aquarium build with the current engine would have paid the predicted 3.0&nbsp;s for Discus.

**cast1 afterwards** (J‑ef1031de0e22, compared field by field with J‑6040071bb84c from before): Clocks Dream selected, `enabled` 1, `activate_on_sleep` 1, `stay_on_while_plugged_in` 0, `clock` = `iceland_cuckoo_village`, the same 19-level roster, and every setting identical. Two things differ by design: cast1 now runs `stored1`, and the Aquarium app (stored, `d32d5bf3…`) is installed but not selected. The coordinator's `uninstall-package` is for an explicit user request only, so it was left for Will to decide.

**Tablet and Pixel.** `stored1` is installed on both. Tablet (J‑d096abcfc1d6): Clocks Dream selected, `clock` = `monastery_village`, 19 levels, and `screensaver-show` displayed it (J‑323476a84ea4; that workflow keeps no logcat, so no timing). Pixel (J‑98e4bc2f1d91): Clocks Dream selected, `clock` = `random`, `change_after_minutes` 1, 19 levels, the same choices as before. Nothing recorded, no touch input.

**Every flavor, converted and audited.** Each flavor's newest APK, rewritten with `swap-apk-assets.py` and checked with `check-screensaver-apk-assets.py`:

| Flavor | Source APK | Bundles | Before: size, check | After (stored): size, check |
|---|---|---|---|---|
| clocks | `screensaver-clocks-release-lavahalo1-fb8ec85dc.apk` | cd.iff 79.1&nbsp;MB | 33.9&nbsp;MB, FAIL (deflated) | 87.1&nbsp;MB, pass (stored, 4-byte aligned) |
| aquarium | `screensaver-aquarium-release.apk` | cd.iff 26.5&nbsp;MB, menu-cd.iff 26.5&nbsp;MB | 19.3&nbsp;MB, FAIL (deflated) | 58.1&nbsp;MB, pass (stored, 4-byte aligned) |
| advent | `screensaver-advent-release.apk` | cd.iff 11.3&nbsp;MB, menu-cd.iff 11.3&nbsp;MB | 11.5&nbsp;MB, FAIL (deflated) | 27.9&nbsp;MB, pass (stored, 4-byte aligned) |
| seahorse | `screensaver-seahorse-release.apk` | cd.iff 3.9&nbsp;MB | 4.6&nbsp;MB, FAIL (deflated) | 7.6&nbsp;MB, pass (stored, 4-byte aligned) |
| planted | `screensaver-planted-release.apk` | cd.iff 3.0&nbsp;MB | 4.6&nbsp;MB, FAIL (deflated) | 7.1&nbsp;MB, pass (stored, 4-byte aligned) |
| tidespike | `screensaver-tidespike-release.apk` | cd.iff 3.5&nbsp;MB | 4.4&nbsp;MB, FAIL (deflated) | 7.3&nbsp;MB, pass (stored, 4-byte aligned) |
| lavaspike | `screensaver-lavaspike-release.apk` | cd.iff 3.4&nbsp;MB | 4.4&nbsp;MB, FAIL (deflated) | 7.2&nbsp;MB, pass (stored, 4-byte aligned) |
| game aquarium | `worldfoundry-aquarium-release.apk` | cd.iff 25.2&nbsp;MB | 11.3&nbsp;MB, FAIL (deflated) | 29.7&nbsp;MB, pass (stored, 4-byte aligned) |
| game condo | `worldfoundry-condo-release.apk` | cd.iff 5.2&nbsp;MB | 4.1&nbsp;MB, FAIL (deflated) | 8.8&nbsp;MB, pass (stored, 4-byte aligned) |
| game qbert | `worldfoundry-qbert-release.apk` | cd.iff 3.1&nbsp;MB | 4.0&nbsp;MB, FAIL (deflated) | 6.7&nbsp;MB, pass (stored, 4-byte aligned) |
| game smb | `worldfoundry-smb-release.apk` | cd.iff 3.4&nbsp;MB | 3.8&nbsp;MB, FAIL (deflated) | 6.7&nbsp;MB, pass (stored, 4-byte aligned) |
| game snowgoons | `worldfoundry-snowgoons-release.apk` | cd.iff 3.0&nbsp;MB | 11.0&nbsp;MB, FAIL (deflated) | 13.5&nbsp;MB, pass (stored, 4-byte aligned) |

AGP's own asset step confirms the Gradle setting: `gradlew :screensaver:compressSeahorseReleaseAssets` with `noCompress += ".iff"` writes `assets/cd.iff` stored (3&nbsp;868&nbsp;672 bytes), where every APK built before it has the bundle deflated. No full Gradle APK was built for this change; the next pack build of each flavor will carry it, and `check-screensaver-apk-assets.py` will fail if it does not. No `test` flavor exists; `testAdvent` is a unit-test source set with no APK.

### A2: one forward read of the PERM chunk (2026‑12‑12)

Will said go on 2026‑12‑12. This is the TODO item "Read PERM once, forward, and reuse the sector in `ReadAlignedFileRange` (A2)".

**Cause.** Commit `5d2c651b9` replaced `LoadPermanents`'s single forward `ReadBytes` with `ReadCompactMipAssets`. That function read every asset header, then the RMUV, then every asset, each through `ReadAlignedFileRange`, which seeks back to the start of a sector it has already passed: 12 backward seeks for 7 assets. It also streamed each standalone mip level back from disk while the slot was built (`RestoreTextureMip(*mipDisk, …, false)`), and those reads seek back as well. With stored bundles (A1) each backward seek costs one sector re-read. With a deflated bundle it re-inflates from byte 0.

**Design.** `asset/permread.hp`'s `ReadPermanentAssets` reads the sector-aligned chunk named by the level's TOC with one `SeekRandom` and one `ReadBytes`, then validates every asset extent in memory. A malformed chunk returns false, and `LoadPermanents` stops with `FatalError("invalid permanent asset chunk")`. `AssetSlot` then reads every asset from that buffer, standalone mip levels included, and keeps each level's file offset and size, which a GL context loss needs to read the level back. `AssetSlot::RestoreMipLevels` restores a page's levels with one aligned read of the span they cover (`RestoreTextureMips`), not one read per level. A failed restore is now a `FatalError`, where it used to log and switch the mips off. The compaction step (`CompactMipAssets`, the 20-byte in-memory descriptors, the `mipDisk` path) is gone.

**Rejected: keep the in-memory compaction and stream the mip levels.** The descriptors existed only to keep standalone mip payloads out of RAM while the slot is built. That saving is the payload size: 5.5&nbsp;MB of a 51.9&nbsp;MB chunk for the 2026‑12‑07 Gompa, and nothing for any level in the current packs, none of which has a standalone mip page. Its price was reading those payloads back from disk, which seeks back. A single streaming pass cannot tell the mip levels apart before it reaches them either, because the RMUV that marks them comes after the first mip level (entry 8 of 13, after entry 4). So peak memory is now the whole chunk, as it was before `5d2c651b9`.

**Room loads and the other reads.** `LoadRoomSlot` and `ReloadPixelMap` already make one seek and one forward read per room or page, so they are unchanged. One backward seek remains in `Level::Level`: after reading an IPLT or DLOG locator's payload, it seeks back to resume (Cloudgate Gompa's 0.96&nbsp;s header while deflated). It costs one sector re-read with stored bundles, and it is left as a finding in the `DiskFileHD::ReadBytes` TODO.

**Seek counts, real code on real bundles** (a scratch harness linked against the Debug engine, with a disk that counts every call):

| PERM chunk | Old `ReadCompactMipAssets` | `ReadPermanentAssets` |
|---|---|---|
| Clocks L18, Yule Lads' Cove (2.3&nbsp;MB) | 27 seeks, **12 backward**, 26 reads | 1 seek, **0 backward**, 1 read |
| Clocks L16, Cloudgate Gompa (33.7&nbsp;MB) | 27 seeks, **12 backward**, 26 reads | 1 seek, **0 backward**, 1 read |
| 2026‑12‑07 Gompa, one-level bundle (51.9&nbsp;MB, 3 standalone mip levels) | 42 seeks, **14 backward**, 41 reads | 1 seek, **0 backward**, 1 read |

`load_seek_replay.py --engine a2` gives the same counts.

**Tests (Debug container build, asserts on).** `ctest -R perm_read` (new) and `pixelmap_context_loss` (span restore, under Xvfb) pass. The Debug desktop engine loads and presents Clocks L16, Clocks L18 and the 2026‑12‑07 Gompa with its standalone mip levels, with no error. The Android build of the change is `screensaver-clocks-release-a2perm1-a37d7d453.apk` (Gradle `assembleClocksRelease` from a clean worktree at `a37d7d453` plus A2; sha256 `422876f4…ce31d9377`). Its `cd.iff` is stored by the Gradle setting, which also proves A1 end to end, and it passes `check-screensaver-apk-assets.py clocks`.

**The 2026‑12‑07 Gompa hypothesis, settled on cast1.** A one-level bundle of the 2026‑12‑07 Gompa (13 assets, standalone mip levels as entries 4 to 6, from the bundle of that day), run with `LEVEL=monastery_village`:

| Probe | Engine | `cd.iff` | Pre-count | Count 0/13 → 13/13 | Three mip-level steps | Host → presented |
|---|---|---|---:|---:|---:|---:|
| P1 J‑fc26c1793db5 | old (`numerals1`) | deflated | 5.98 | 7.90 | 1.06 + 0.72 + 0.62 = 2.40 | 16.72 |
| P1 J‑f7c831d3a2d6 | old | deflated | 5.94 | 7.72 | | 16.19 |
| P2 J‑0608769d8c41 | old | stored | 0.77 | 6.25 | 0.55 + 0.13 + 0.04 = 0.72 | 8.35 |
| P3 J‑6783bbef58b4 | A2 | deflated | 0.69 | 6.14 | 0.49 + 0.11 + 0.04 = 0.64 | 9.67 |
| P4 J‑2489a1f65fa8 | A2 | stored | 1.01 | 6.12 | 0.47 + 0.11 + 0.03 = 0.61 | 8.43 |

P1 reproduces the 2026‑12‑07 trace: 5.89&nbsp;s before the count and 8.25&nbsp;s in it then, 5.98&nbsp;s and 7.90&nbsp;s now. **Answer: the hypothesis was partly right.** The mip-restore rewinds were about **1.8&nbsp;s** of the 8.25&nbsp;s in the count. Steps 2→3 and 3→4, about 3.5 and 2.0&nbsp;s in every probe whatever the engine and the storage, are the two large texture pages being converted and uploaded; that is the remaining 5.5&nbsp;s, and A1 and A2 do not touch it. A2 removes the rewinds even from a deflated bundle: P3's pre-count is 0.69&nbsp;s against P1's 5.98&nbsp;s. With stored bundles, P4's pre-count was 0.24&nbsp;s slower than P2's on this 51.9&nbsp;MB chunk. A2 now reads the 5.5&nbsp;MB of mip payloads in that one read, where the old code skipped them and read them in the count; the count is 0.13&nbsp;s shorter. Each is a single first-launch-after-install sample.

**The A2 pack on cast1** (`a2perm1`, installed with `WF_CC_LARGE_APK=87097833 task chromecast:submit WORKFLOW=install APP=clocks`, J‑f386a9348370; seconds after `loading: start`):

| Level | Run | → `assets=0/N` | Host → presented | stored1 baseline (2026‑12‑11) |
|---|---|---:|---:|---|
| Yule Lads' Cove | J‑1ce09106e4e3, first after install | **0.044** | 0.59 | 0.049, 0.78 |
| Yule Lads' Cove | J‑e3f598810848 | **0.013** | 0.49 | 0.016, 0.54 |
| Cloudgate Gompa | J‑5714958b56a3, first Gompa launch | **0.566** | 2.21 | 0.518, 2.28 |
| Cloudgate Gompa | J‑b3f5490bfee9 | **0.092** | 1.77 | — |

Yule Lads' Cove is as fast as stored1 or faster. Gompa's first launch is 48&nbsp;ms slower than stored1's single sample, inside what a cold 33.7&nbsp;MB flash read varies by, and its second launch is 0.092&nbsp;s. No regression found.

**cast1 afterwards** (J‑4b5c2691ebd6 against J‑fd1ec61c5242 from before): Clocks Dream selected, `enabled` 1, `activate_on_sleep` 1, `stay_on_while_plugged_in` 0, the same 19-level roster, and every setting identical, `clock` = `iceland_cuckoo_village` and the Numerals field included. cast1 now runs `a2perm1`. It was not installed on the tablet or the Pixel; that waits for Will.

**Every flavor needs a rebuild to get A2.** The change is in the shared engine, so it reaches each app only with a rebuilt native library: the screensaver flavors clocks, aquarium, advent, seahorse, planted, tidespike and lavaspike; the game apps (`android/app`: aquarium, condo, qbert, smb, snowgoons and the rest); and the desktop, macOS and iOS engines. Only Clocks was rebuilt. For the current content the difference is load speed only: no level in the current packs has a standalone mip page, so no level takes the changed upload path.

### Consecutive disk reads without a seek (2026‑12‑12)

Will said go on 2026‑12‑12. This is the TODO item "Allow consecutive disk reads without a redundant seek".

**What changed** (`hal/dfhd.cc`, `hal/diskfile.hp`):
- `DiskFileHD::ReadBytes` reads whole sectors from the current position. It no longer needs a `SeekRandom` first, and `_hasSeeked` is gone.
- `SeekRandom` to the current position makes no accessor call, because the handle already stands there after every seek and every whole read.
- A seek or read that is not whole sectors, a seek the backend refuses, and a read the backend cuts short are all `FatalError`s now, in every build. Before, they were asserts that Release compiles out: a short read near the end of a bundle went on with a half-filled buffer.

**Did anything rely on the rule? No.**
- **Callers:** every engine caller already seeks before it reads. Nothing reads expecting the old `FatalError("ReadBytes called without a seek")`.
- **The CD path:** `DiskFileCD` is declared in `diskfile.hp`, but there is no implementation in the tree. `DO_CD_STREAMING` is never defined, and the PlayStation and Windows `dfcd.cc` were deleted in `89446db5f`. That code also shows where the rule came from. The PlayStation `ReadBytes` read with `CdRead` from the last `CdlSetloc`, with a commented `//?Seek( _currentFilePosition ); // TEMP -- check hardware/software`. The Windows one re-seeked to its own position before every read, with the same note. The authors were unsure whether a CD read continues where the last one stopped, and the hard-disk rule kept callers portable to that path.
- **Backends:** the Android AAsset, POSIX, iOS and macOS accessors all keep one handle position that a read advances, and all return the new position from `SeekAbsolute`, which the new check relies on.
- **The two test mocks** in `perm_read_test.cc` and `pixelmap_context_loss_gl.cc` modelled the rule; they now model the new contract.

**Tests** (Debug container build, asserts on): `disk_file` (new, `tests/disk_file_test.cc`), `perm_read` and `pixelmap_context_loss` pass. `disk_file` drives the real `DiskFileHD` over an accessor that behaves like the AAsset handle, one position that a read advances, and counts what reaches it:
- a read after a read, and a read straight after opening, make no seek;
- a seek to the current position, including `SeekForward`, makes no accessor call;
- a seek forward and a seek back each make one, and the reads after them return the right bytes;
- the last sector reads exactly to the end.

In forked children, a seek inside a sector, a negative seek, a partial-sector read, an empty read, a read past the end, and a short read from the backend each stop with `FatalError` (exit 1), or the Debug assertion (exit 255) where one fires first. The real AAsset accessor needs the NDK and a device, so it is covered by the cast1 run below.

**No behaviour change on the desktop.** The Debug desktop engine, run with an `LD_PRELOAD` shim that counts `lseek` and `read` on `cd.iff`, before (A2, `4ba55744e`) and after:

| Level | `lseek` | of which to the current position | backward | `read` | bytes read |
|---|---:|---:|---:|---:|---:|
| Clocks L18, Yule Lads' Cove | 14 → **4** | 11 → 1 | 1 → 1 | 12 → 12 | 6&nbsp;329&nbsp;868 → 6&nbsp;329&nbsp;868 |
| Clocks L16, Cloudgate Gompa | 16 → **6** | 11 → 1 | 2 → 2 | 13 → 13 | 40&nbsp;099&nbsp;340 → 40&nbsp;099&nbsp;340 |
| 2026‑12‑07 Gompa, one-level | 16 → **6** | 11 → 1 | 2 → 2 | 13 → 13 | 58&nbsp;566&nbsp;156 → 58&nbsp;566&nbsp;156 |

All three load and present a frame before and after. The reads and bytes are identical; only the seeks that moved nothing are gone.

**`Level::Level`'s seek back after an IPLT or DLOG locator stays.** Removing it means reading those payloads after `LoadPermanents`. That reorders the indexed-palette and glyph-catalog setup ahead of the texture uploads, which may depend on the active palette. It costs one 2&nbsp;KB sector re-read with stored bundles, and that is not worth the reordering risk.

**On cast1.** `screensaver-clocks-release-dfhd1-4ba55744e.apk` (Gradle from a clean worktree at `4ba55744e` plus this change; sha256 `2fe345c9…`) passes `check-screensaver-apk-assets.py clocks`, and the change is in both ABIs. It was installed with `WF_CC_LARGE_APK=87099145 task chromecast:submit WORKFLOW=install` (J‑d440fc1e0c80, then J‑c88cf8b47d2f for the interleaved set). A later check that reused the installed APK by digest (J‑f95352db0997) confirms the build. In eight checks of Yule Lads' Cove and Cloudgate Gompa there was no `Fatal Error` and no `DiskFileHD:` message, and every load presented. Seconds after `loading: start`, against `a2perm1` on the same afternoon:

| Level | Measure | `dfhd1` (11:50, 12:30) | `a2perm1` (08:38, 12:10) |
|---|---|---|---|
| Yule Lads' Cove | → `assets=0/7`, first / second launch | 0.050, 0.064 / 0.009, 0.012 | 0.044, 0.063 / 0.013, 0.008 |
| Yule Lads' Cove | host → presented, second launch | 0.66, 0.49 | 0.49, 0.48 |
| Cloudgate Gompa | → `assets=0/7`, first / second launch | 0.586, 0.574 / 0.132, 0.224 | 0.566, 0.493 / 0.092, 0.258 |
| Cloudgate Gompa | counted phase `0/7` → `7/7` | 0.715, 0.725 / 0.813, 0.675 | 0.588, 0.623 / 0.639, 0.621 |

The disk phase (to `assets=0/N`) is the same. Two differences are still open:
- **The counted phase:** about 0.1&nbsp;s longer on `dfhd1` for Gompa. That phase uploads from memory and makes no disk reads.
- **The first launch after switching APKs:** longer between the `VIEW` line and the presented frame (0.26 and 0.21&nbsp;s against 0.07–0.09&nbsp;s). That window draws the first frame and makes no disk reads either.

`dfhd1` also carries `be3749333` (Aquarium phone settings, shared Java), which `a2perm1` predates. The 0.1&nbsp;s is within noise or comes from `be3749333`; it was not investigated, because Will does not care (2026‑12‑12: "don't think i care, shrug"). The attribution pack (`4ba55744e` without this change) was built but never installed. cast1's settings are identical before and after (J‑84319c9e7e09, J‑0885ac4b58f7): Clocks Dream selected, `enabled` 1, `activate_on_sleep` 1, `stay_on_while_plugged_in` 0, the 19-level roster, and `clock` = `iceland_cuckoo_village`. cast1 runs `dfhd1`. It is not installed on the tablet or the Pixel.
