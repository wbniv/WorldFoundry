# Cloudgate Gompa: a layout that follows the concept, and paths that go somewhere

**Status: plan for review, 2026‑12‑03.** A 3D placeholder-block mockup of the new layout (layout 2) is in [the bundle](2026-12-03-gompa-layout-and-paths/layout-3d.html), with its path network, an hour of traffic and twelve checks that all pass. Nothing in the level has changed yet. Parent plan: [Cloudgate Gompa](2026-12-02-himalayan-monastery-cuckoo-village.md).

Will, 2026‑12‑03:

- "we really need a better layout more closely representing the concept artwork. right now, the villager and yaks just scale into nothing because they cannot actually navigate to the top --- this is absurd! the design has them going into a tunnel"
- "i also don't see any actual village houses, btw"
- "3 houses isn't enough PLUS like many other village levels, number of houses should be a Settings"
- "clouds aren't generally opaque, are they?"

[![Concept art, layout 2 from the fitted Still camera, and the shipped layout](2026-12-03-gompa-layout-and-paths/compare-concept.png)](2026-12-03-gompa-layout-and-paths/layout-3d.html)

## What is wrong with the shipped level

1. **Walkers grow out of nothing and shrink into nothing.** No walker has anywhere real to come from or go to, so the timeline fades each one in and out by scaling it:
    - the caravan scales up at one end of the bridge and down at the other: `scale = sm((xe - L.CARAVAN_X0) / 1.6) * (1 - sm((xe - L.CARAVAN_X1 + 1.6) / 1.6))` ([`timeline.py:343`](../../wflevels/monastery_village/timeline.py));
    - the pack yak grows out of the ground at the stair foot: `scale = mx(sm(P.var('pks') / 1.5), .001)` ([`timeline.py:370`](../../wflevels/monastery_village/timeline.py));
    - villagers grow at the stair foot and shrink at the top: `sc_ = mx(sm(...) * (1 - sm((... - STAIR_LEN + 1.5) / 1.5)), .001)` ([`timeline.py:395`](../../wflevels/monastery_village/timeline.py)).
2. **The bridge goes from nowhere to nowhere.** It runs from a dead-end shoulder at z 12.6 to a blank far cliff (`BRIDGE`, `CARAVAN_X0/X1`, [`layout.py:118`](../../wflevels/monastery_village/layout.py)). Nothing joins it to the stable on the courtyard, 5.4 m higher. The concept sends the caravan into a tunnel; the level has none.
3. **Most houses cannot be seen.** Three of the nine shipped houses stand entirely inside the terrace above them: houses 1 and 3 under rock rising 2.4 m above their floors, house 5 under 3.4 m. From the shipped front view only a few of the rest show (bottom left of the comparison above). The new check 4 (below) measures the burial against the shipped `layout.py`.
4. **The village is too small and fixed.** Nine houses, no setting. The German village has had a live **Houses** slider (0 to 24) since 2026‑11‑24; this one should too.
5. **The cloud sea is an opaque floor.** [`generate.py:130`](../../wflevels/monastery_village/generate.py) gives every cloud the translucent cloud material *except* `CloudSea`, so the cliff stops at a hard white disc. The exception arrived with the first release (`a4caad986`) and no reason is recorded.
6. **A villager can vanish mid-climb.** Daylight gating is evaluated every frame on the villager's cell (`dl > .3`), so dusk can cut a trip halfway up the stair.

[![The shipped layout from above: red zones mark where walkers grow and shrink](2026-12-03-gompa-layout-and-paths/before-top.png)](2026-12-03-gompa-layout-and-paths/layout-3d.html#layout=old&view=top)

## Target

The concept art from the parent plan: the monastery on top of a sheer pillar, the village on terraces to its lower left joined to it by a zig-zag stair, the stable at the right end of the courtyard with yaks in it, and the caravan crossing a rope bridge on the right. In the bridge view the caravan heads for a gate in the cliff.

[![Concept and layout 2: the bridge view](2026-12-03-gompa-layout-and-paths/compare-bridge.png)](2026-12-03-gompa-layout-and-paths/layout-3d.html#view=bridge&t=88)

## The mockup

[`layout-3d.html`](2026-12-03-gompa-layout-and-paths/layout-3d.html) is a self-contained WebGL page on a 1440×900 canvas. Drag to orbit, shift-drag to pan, wheel to zoom. The panel switches between **layout 2** and the **shipped layout**, between eight views and three display modes (blocks, wireframe, x-ray). It plays the hour at 1×, 10× or 60×, lists where every walker is and why it is hidden, and opens the **Level Settings** form. Perspective views show the TV's 16:9 picture at the engine's 60° vertical field of view, with the rest of the panel dimmed.

[![The mockup, Still view, a villager on the stair](2026-12-03-gompa-layout-and-paths/layout-3d.png)](2026-12-03-gompa-layout-and-paths/layout-3d.html)

It is generated, not hand-written: [`newlayout.py`](2026-12-03-gompa-layout-and-paths/newlayout.py) holds every number of layout 2 (rock, terraces, 24 house sites, stair, bridge, tunnel, well, stalls, path graph, walkers, timetable, cameras). [`build_mockup.py`](2026-12-03-gompa-layout-and-paths/build_mockup.py) turns it into blocks, routes and timed trips, runs the checks and writes the page and `checks.json`. [`capture.py`](2026-12-03-gompa-layout-and-paths/capture.py) renders every PNG here from the live page; each capture waits on the page's own frame-ready promise, not a delay. The monastery top (courtyard, hall, tower, dial, doors, horns, dance ring, the stable yak's home) is imported from the shipped `layout.py` and does not change.

The checks, all passing:

| # | Check | Result |
|---|---|---|
| 1 | Every trip begins and ends out of sight (inside a door, the hall, the tunnel) or at a stall | 64 trips an hour at 14 houses; 248 across all 25 Houses values |
| 2 | Every visible step of every route stands on rock, a stair, a floor or the bridge deck | 705 samples |
| 3 | No visible route passes through a wall, a house, a parapet or the rock | 0 hits |
| 4 | Every house stands clear of the terrace above it | 24 sites and the byre; the shipped layout buries 3 of its 9 |
| 5 | All 24 house sites and the byre clear each other, the stair, the step flights, the flag poles and the grazing yaks | 0 clashes |
| 6 | No two walkers touch at any half second of the hour, at every Houses value 0 to 24 | closest 0.16 m |
| 7 | Every doorway and the well swallow the largest walker using them | all deep enough |
| 8 | Nobody crosses the courtyard during a show; the stable is still during the hour show | 0 clashes |
| 9 | Lanes, landings and floors are level; the spiral tunnel is at most 25 % | 0.0 %; tunnel 24 % |
| 10 | The dial is at least 10 % of picture height in the Still view | 11.7 % (the concept: 11.7 %) |
| 11 | The Still view frames at least nine houses at the default (the concept shows about nine) | 14 |
| 12 | Every Journey stop is at least 1.5 m from rock and buildings | nearest 4.8 m |

## Layout 2

The monastery top keeps its coordinates. Everything under and around it is new.

| Part | Where (metres; X east, Y north away from the camera, Z up) | Notes |
|---|---|---|
| Courtyard, hall, tower, dial | unchanged, courtyard at z 18 | the hour show and its camera are untouched |
| Cloud | top layer z −8 (was 2), a second layer at −10.5, opaque floor at −14 | the cliff drops 26 m into mist, as in the concept |
| Pillar | x −2 to 24, y −0.6 to 22, from the cloud floor to z 18 | ten buttresses and crags of different depths and heights, so it reads as fluted rock |
| Village terraces | T5 z 10.5 behind; T4 z 8 (the stair terrace); T3 z 5.5; T2 z 3; T1 z 0.5 nearest the camera | stone-faced blocks stepping down to the south and west of the pillar; T2 and T3 stop short of the pillar so the cliff foot stays clear |
| Switchback stair | four flights of eight steps (rise 0.3125 m, tread 0.45 m) from T4 to the courtyard's west end | climbs the 10 m from T4 to the courtyard in front of the pillar's west end |
| Lanes and step flights | one lane along the front of each terrace; four 0.9 m step flights join them | every door faces south onto a lane |
| Byre | on T4 beside the stair foot, wide south door | the pack yak's home; always there, not a house |
| Gatehouse | on the east ledge (x 24 to 26.4, z 4 to 7.4) | the tunnel mouth; its door faces the bridge |
| Bridge | x 27 to 45 at y 0.5, deck z 4, sag 1 m | lower and longer than the shipped one (18 m, was 10 m) |
| Far gate and far tunnel | far ledge and pinnacle, x 45 to 58 | the road beyond is out of sight |
| Spiral tunnel | inside the pillar: centre (18, 4), radius 3 m, 2.5 turns clockwise, z 4 to 15.4 | 48 m, 24 % at most; never drawn in the level |
| Stable well | a stair well in the stable floor, x 21 to 22.6, y 1.5 to 5.5, z 16 to 18 | where the caravan comes up and goes down |
| Stable | enlarged to x 14 to 23.5, y 1 to 10 (was 14 to 19.2, 2 to 9) | three stalls on the north wall, the herder's spot, the stable yak's home as before |

[![Layout 2 from above, with every path](2026-12-03-gompa-layout-and-paths/view-top.png)](2026-12-03-gompa-layout-and-paths/layout-3d.html#view=top)

### The Still view, fitted to the painting

The Still view (also Journey stop 1) is solved from the concept rather than placed by eye. A least-squares fit of six features (the dial's centre and top, the courtyard's front corners, the bridge's ends) puts the eye at (12, −36.2, 18), 7° down, turned 9° west; the residual is 5 % of the picture, since the painting's perspective is not strictly consistent. The dial is 11.7 % of picture height, as in the painting. Each terrace row then lands in the band the painting gives it: T4 is the upper row, T3 the middle, T2 the lower.

## The village and the Houses setting

The village has **24 house sites** in a fixed placement order. The **Houses** setting shows the first N of them. Raising it by one adds the next complete house; lowering it removes the last one; no house ever moves. Sites 1 to 14 are the ones the Still view sees, most important first; 15 to 24 fill the west ends of the terraces and T1, seen on the Journey. The default is **14**. The range is 0 to 24, as in the German village, to be confirmed on cast1 before it ships; if 24 does not hold the frame rate, the measured limit becomes the range.

The settings object gains one field, following the German village's (`TYPEENTRYINT32(Houses,,0,24,13,...)`):

```
TYPEENTRYINT32(Houses,,0,24,14,"",SHOW_AS_SLIDER|SHOW_AS_LIVE,"Number of houses in the village; the monastery, the byre and the stair remain")
```

[![The Level Settings form at Houses 6](2026-12-03-gompa-layout-and-paths/houses-form.png)](2026-12-03-gompa-layout-and-paths/layout-3d.html#settings=1&houses=6)

In the mockup the count changes only through a replica of the Level Settings form (⚙ Level Settings in the panel), which the TV and the phone also open. The field is live, so the village changes as the slider moves.

[![Houses 0, 6, 14 and 24](2026-12-03-gompa-layout-and-paths/houses-range.png)](2026-12-03-gompa-layout-and-paths/layout-3d.html#houses=24&view=village)

What follows each house:

- **Its door, window lights and label.** The house actor, its lit-window mesh and its door recess share one visibility cell per site, as the German village's cottages do.
- **Villagers.** Each quarter's villager leaves from (and the other returns to) a site chosen as a fixed pick modulo N, so it is always a house that is there. At 0 houses there are no villagers; the pack yak, the caravan and the monastery are unaffected.
- **Flags.** Prayer-flag strings no longer end on houses: they run from the tower and hall roof to three poles (the stair foot, the west end of T5, the east end of T2) that are always there.
- **A change while the level runs** applies from the next trip. A villager already out finishes its trip; if its own house has gone, it goes into the nearest remaining door.

The mockup's checks 1, 6 and 8 run at every value from 0 to 24.

## Paths and portals

Every walker moves along a path graph (139 nodes, 136 edges). A walker is **never scaled**. It appears and disappears only inside a portal:

- **a door** (a house, the byre, the hall's west door, the gatehouse, the far tunnel): drawn until its centre is half its length plus 0.3 m inside the opening, so the whole body is already in the dark recess;
- **the well**: drawn until its top is 0.1 m below the stable floor;
- **hidden edges** (the spiral tunnel, the road beyond the far gate): never drawn.

```mermaid
flowchart LR
  classDef hidden stroke-dasharray: 5 4,fill:#f4f1e6
  BEY["Road beyond<br/>(hidden)"]:::hidden --> FT["Far tunnel mouth"] --> FG["Far gate"] --> BR["Gorge bridge<br/>18 m"] --> GH["Gatehouse door"] --> SP["Spiral tunnel<br/>48 m, 24 % at most<br/>(hidden)"]:::hidden --> WL["Stable well"] --> SF["Stable floor"]
  SF --> SS["Three stalls"]
  SF --> HS["Herder's spot"]
  HO["House doors<br/>(the Houses setting)"] --> LN["Terrace lanes<br/>T1 to T5"]
  BY["Byre door"] --> LN
  LN --> STF["Stair foot"] --> STR["Switchback stair<br/>4 flights"] --> CT["Courtyard"] --> HD["Hall west door"]
```

```mermaid
stateDiagram-v2
  [*] --> Inside
  Inside --> Emerging: trip starts behind a door or below the well
  Emerging --> Visible: body clears the opening
  Visible --> Entering: reaches a door or the well
  Entering --> Inside: whole body inside, switched off
  Visible --> AtRest: reaches a stall or the herder's spot
  AtRest --> Visible: next crossing
  Inside --> [*]
```

[![The tunnel in x-ray: the caravan climbing inside the pillar](2026-12-03-gompa-layout-and-paths/view-xray.png)](2026-12-03-gompa-layout-and-paths/layout-3d.html#view=xray&t=128&mode=xray) [![The stable: three stalls, the herder's spot and the well in the floor](2026-12-03-gompa-layout-and-paths/view-stable.png)](2026-12-03-gompa-layout-and-paths/layout-3d.html#view=stable&t=200) [![The village from the south-west](2026-12-03-gompa-layout-and-paths/view-village.png)](2026-12-03-gompa-layout-and-paths/layout-3d.html#view=village&t=150)

## The timetable

The hour repeats; every quarter has the same shape.

| Who | When (seconds into each quarter) | Route | Takes |
|---|---|---|---|
| Caravan: three yaks and the herder | 60, 350 and 640: three crossings a quarter | inbound: road beyond → bridge → gatehouse → tunnel → well → stalls; outbound the reverse | 136 s |
| Villager going up | 120 | a house → lanes → stair → courtyard → hall west door | 79 to 93 s |
| Villager coming down | 640 | hall west door → courtyard → stair → lanes → a house | 79 to 93 s |
| Pack yak | 330 up, back 60 s after it arrives | byre → stair → courtyard → hall west door, and back | 92 s each way |

Rules the timetable keeps:

- Crossing n of the hour (n = 3 × quarter + k) is inbound when n is even. So the caravan is away during the hour show and in its stalls at :15 and :45.
- The caravan walks 3 m apart at one steady pace, so the spacing never closes up on the climb. Outbound, each starts so that all reach the well, where their routes join, 3 m apart; the order is reversed (yak 3, yak 2, yak 1, herder) so nobody passes anybody.
- Nobody is on the courtyard in the 20 s before a show or during it; nothing moves in the stable during the hour show.
- A villager trip starts only if it is daylight when it starts, and is never cut part-way (this replaces the per-frame `dl > .3` gate).

```mermaid
sequenceDiagram
  participant R as Road beyond
  participant B as Bridge
  participant T as Tunnel
  participant S as Stable
  Note over R: inbound crossing, 60 s into the quarter
  R->>B: yak 1, yak 2, yak 3, herder, 3 m apart
  B->>T: in at the gatehouse door, switched off once inside
  T->>S: up the spiral and the well, switched on as each clears the floor
  S->>S: yaks into their stalls, herder to his spot
  Note over S: still until the next crossing, and through the hour show
```

## The cloud sea

Clouds are not opaque. Layout 2 has two translucent mist layers (opacity 0.42 each, 2.5 m apart) over an opaque floor 6 m below the cloud top, and all the rock runs down past the floor. The cliff and the terraces fade into the mist as they do in the painting, rather than stopping at a white disc. The level gets the same: the `CloudSea` exception in `generate.py:130` goes, the sea becomes two translucent layers, and an opaque floor is added below them. The mockup's shipped-layout view keeps the opaque disc, because that is how the level ships.

## Cameras

| View | Change |
|---|---|
| Still view and Journey stop 1 | the fitted view: eye (12, −36.2, 18), target (4.8, 7.9, 12.6) |
| Hour show | unchanged: the shipped front view and its push-ins |
| Journey stop 2 | low along the terraces, unchanged in place |
| Journey stop 6 (the bridge view) | from south-east of the bridge, eye (47, −21, 10): the caravan heading for the gatehouse, the monastery and dial above, the village to the left |
| Other Journey stops | unchanged, re-checked for clearance against the new rock |

The concept's bridge view looks straight along the bridge at the dial. Here the dial faces south and the bridge runs east to west, so no view along the bridge can see the dial face-on. Stop 6 is taken from the south-east, where both the caravan and the dial read.

## Changes to the level

| File | Change |
|---|---|
| [`wflevels/monastery_village/layout.py`](../../wflevels/monastery_village/layout.py) | Port layout 2 from `newlayout.py`: rock, terraces, 24 house sites in order, byre, flag poles, bridge, gatehouse, far gate and tunnel, spiral, well, enlarged stable and stalls, cloud layers and floor, the path graph, cameras. Afterwards `build_mockup.py` reads `layout.py`, so the mockup and the level cannot drift. |
| [`wfsource/source/oas/monasterysettings.oas`](../../wfsource/source/oas/monasterysettings.oas) | Add the Houses field (above); regenerate the `.ht` and `.oad` and the phone's settings capabilities (`scripts/gen-settings-capabilities.py`). |
| [`town.py`](../../wflevels/monastery_village/town.py) | Terrace blocks, one shared house mesh placed 24 times as actors with one visibility cell each, dark door recesses, the byre, poles, gatehouse, far gate, tunnel mouths, stalls, the well opening, cloud layers and floor. |
| [`generate.py`](../../wflevels/monastery_village/generate.py) | Drop the `CloudSea` exception; houses as actors on their cells. |
| [`timeline.py`](../../wflevels/monastery_village/timeline.py) and the zForth director built from it | Remove every walker scale write (lines 343 to 349, 370 to 381, 395). Walkers follow the graph's polylines and switch only by the portal rule, one visibility cell per walker. Trip-level daylight gating. The Houses value drives the house cells, the window lights and the villagers' picks. |
| [`clearance.py`](../../wflevels/monastery_village/clearance.py) | Clearance for the new Still view and stop 6 against the new rock. |
| `tests/test_monastery_layout.py` (new) | The mockup's checks, run against `layout.py`. Plus the regression guard for this bug: run the reference model for an hour at Houses 0, 1, 14 and 24, and fail if any walker is drawn at a scale other than 1. |

## Phases

```mermaid
flowchart TD
  A["A. Review this plan<br/>and the mockup"] -->|approved| B["B. Port to layout.py,<br/>grey-box in the engine"]
  A -->|changes| A
  B --> C["C. Paths, portals and timetable;<br/>no scaling; tests"]
  C --> D["D. Houses setting,<br/>cameras, clearance"]
  D --> E["E. Translucent cloud;<br/>cast1 profile; pack and deploy"]
```

- **A. Review.** Will approves the layout and the paths, and three decisions: the Houses field (a settings-object change, so it needs his word, as the German village's did), the translucent cloud sea, and the bridge view from the south-east.
- **B. Grey-box.** Port the numbers to `layout.py` and build the level with plain blocks. Gate: the PC Still view matches `compare-concept.png`'s layout 2 panel.
- **C. Paths and timetable.** Implement the graph, the portals and the timetable in the reference model and the director. Gate: the new test passes; an hour on PC shows no scaling and no walker popping in the open.
- **D. Settings and cameras.** Houses field, live changes, Journey stops. Gate: Houses changes live at 0, 1, 14 and 24 on PC, with stable placement and lights and doors following each house.
- **E. Device.** Translucent cloud and 24 houses on cast1: 60 fps is the aim and 30 the floor. Report the measurement and expose the tested limit honestly. Before installing, check for a newer pack APK from other sessions, then pack and deploy.

## Verification

1. Build the mockup and run its checks: `python3 docs/plans/2026-12-03-gompa-layout-and-paths/build_mockup.py`. Expect twelve PASS lines and exit 0.
2. Regenerate the PNGs from the live page: `python3 docs/plans/2026-12-03-gompa-layout-and-paths/capture.py`. Expect no page errors and every PNG under 512 KB.
3. After phase C: `python3 -m pytest tests/test_monastery_layout.py -q`. All pass, including the no-scaling guard at Houses 0, 1, 14 and 24.
4. After phase B: render the Still view on PC with `wflevels/monastery_village/capture.py` and compare it with the layout 2 panel of `compare-concept.png`.
5. After phase D: on PC, open the Level Settings form, set Houses to 0, 1, 14 and 24 while the level runs, and count the visible houses in each. Check that no house moves and that every door and light follows its house.
6. After phase E: profile cast1 at Houses 14 and 24 with the translucent cloud. Record the fps; 30 is the floor.
7. After phase E: pack, check that no newer pack APK exists, install, and confirm the level on cast1 and the tablet.

## Risks and open questions

- **Translucent cloud cost.** Two full-screen translucent layers add overdraw on cast1, and they must sort correctly with the cloud puffs. The opaque exception may have been made for one of these reasons; none is recorded, so measure before and after.
- **Twenty-four houses on cast1.** Cast1 has not been measured with 24 houses. If they cost too much, ship the tested limit rather than silently showing fewer houses.
- **A tight pair.** The closest approach in the hour is 0.16 m, between caravan yak 1 and the stable yak. It passes the check, but the engine's yak meshes are larger than the mockup's boxes, so re-measure after phase C.
- **The painting is not a camera.** The fit leaves a 5 % residual. Where the two disagree, the layout follows the geometry the walkers need, not the painting.
- **The bridge view** cannot face the dial (see Cameras).

## Files

All in [`2026-12-03-gompa-layout-and-paths/`](2026-12-03-gompa-layout-and-paths/): `layout-3d.html` (live mockup) and `layout-3d.png`, `newlayout.py`, `build_mockup.py`, `gompa3d.js`, `layout-3d.template.html`, `capture.py`, `checks.json`, and the PNGs above.
