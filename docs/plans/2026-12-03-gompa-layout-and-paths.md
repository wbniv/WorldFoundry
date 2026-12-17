# Cloudgate Gompa: a layout that follows the concept, and paths that go somewhere

> **Superseded 2026‑12‑15:** the terraces, lanes and stair described here were replaced by [layout 3: the village is the climb](2026-12-15-gompa-village-climb.md). The kora, stable, tunnel, bridge, show and walker tables still stand.

**Status: built on PC, 2026‑12‑03; cast1 profile and packing still to do (phase E). Cost cut and stair wheels built 2026‑12‑04: see [Cost cut](#cost-cut).** Will passed the review round on dispatch; the decisions below are final. Layout 2 is in the level: phases B to D are done and the fourteen checks now run on the level's own `layout.py` (see [Built](#built) and [Verification](#verification)). The 3D mockup is in [the bundle](2026-12-03-gompa-layout-and-paths/layout-3d.html). Parent plan: [Cloudgate Gompa](2026-12-02-himalayan-monastery-cuckoo-village.md).

Will, 2026‑12‑03, first round:

- "we really need a better layout more closely representing the concept artwork. right now, the villager and yaks just scale into nothing because they cannot actually navigate to the top --- this is absurd! the design has them going into a tunnel"
- "i also don't see any actual village houses, btw"
- "3 houses isn't enough PLUS like many other village levels, number of houses should be a Settings"
- "clouds aren't generally opaque, are they?"

Second round, on the first mockup:

- "the houses should be more scattered/organic, not in lines"
- "i also want you to reconsider the prayer wheels / where should they be placed? how many should there be? i suspect we need many many more prayer wheels"
- "let's make the number of prayer wheels a level setting, too", range "0-500"

## Decisions

| Decision | Will's answer, 2026‑12‑03 | Where it lands |
|---|---|---|
| A Houses field in the Gompa's settings object (a settings-object change, as for the German village) | "YES" | [The village](#the-village-and-the-houses-setting) |
| A translucent cloud sea | "PROBABLY. MAKE IT A LEVEL SETTING AND WE'LL EVALUATE" | a Cloud sea setting, Translucent by default: [The cloud sea](#the-cloud-sea-setting) |
| The bridge view taken from south-east of the bridge | "OK" | [Cameras](#cameras) |
| The number of prayer wheels | a level setting, 0 to 500 | default 108: [Prayer wheels](#prayer-wheels-and-the-prayer-wheels-setting) |

[![Concept art, layout 2 from the fitted Still camera, and the shipped layout](2026-12-03-gompa-layout-and-paths/compare-concept.png)](2026-12-03-gompa-layout-and-paths/layout-3d.html)

## Built

[![Before and after: the shipped front view and the fitted Still view, by day and at 21:40](2026-12-03-gompa-layout-and-paths/engine-still.png)](2026-12-03-gompa-layout-and-paths/engine-still.png)

Every frame on this page marked "engine" is the real `wf_game` (container-built Release) under Xvfb in the Linux container, clock frozen, settings set with `--property` exactly as the Level Settings form sets them (`capture.py --set`).

**One source of numbers.** `newlayout.py` moved into the level as [`layout.py`](../../wflevels/monastery_village/layout.py) (the monastery top kept its coordinates), and the mockup's routes and timetable moved into [`paths.py`](../../wflevels/monastery_village/paths.py). The mockup now reads both ([`newlayout.py`](2026-12-03-gompa-layout-and-paths/newlayout.py) is a two-line shim; the shipped layout is frozen in [`shipped_layout.py`](2026-12-03-gompa-layout-and-paths/shipped_layout.py) for its comparison views). Rebuilding the mockup after the move gave a byte-identical `layout-3d.html` and `checks.json`.

**Walkers as tables.** The director is still one clockexpr programme compiled to zForth from [`timeline.py`](../../wflevels/monastery_village/timeline.py). Each walker is a distance `s` along its route, a function of the time in the quarter; the route itself is a table in the zForth dictionary (rows of `s, x, y, z, heading`), looked up with two new clockexpr operations, `tseg` and `tval` ([`clockexpr.py`](../../wflevels/clock_common/clockexpr.py); a row costs 25 bytes where an `ite` chain cost about 75 a vertex per axis). Tunnels and the road beyond keep only their ends, with their true lengths; the bridge is kept as its chord and its sag is added from x. A heading turns linearly over 0.7 m either side of each corner. The caravan backs out of its stall while turning round, over its first 2 m. Rejected: one `ite` chain per vertex and axis (the first attempt): with ten house routes per villager it would have overrun the 128 KB dictionary.

**What is drawn.** One visibility cell per walker (the caravan's four have their own, `CARAVAN_CELLS`), set from the route's visible stretches by the portal rule of `paths.visible_spans`. No walker or leg is ever written a scale. A villager or the pack yak sets out only if daylight is above 0.3 at the trip's start, and is never cut part-way.

**Settings.** `MonasterySettings` gained three fields ([`monasterysettings.oas`](../../wfsource/source/oas/monasterysettings.oas); `.ht` and `.oad` regenerated; the phone's capabilities by `build.sh`): **Houses** 0 to 24, default 14; **Prayer wheels** 0 to 500, default 108; **Cloud sea** Translucent or Opaque, default Translucent. The director reads them; `MonasterySettings::update` is unchanged (no engine logic changed, only the generated header). Houses and wheels switch whole sites through one cell each (`HOUSE_CELL0` 1520, `LIT_CELL0` 1550, `WHEEL_CELL0` 1000), set by a new clockexpr `cells_below` statement (one zForth loop). The houses are four shared meshes and the 500 wheels one shared mesh (86 triangles), placed as actors with a heading, so the level gains one `.iff` per shape, not per site. *(Superseded by the [cost cut](#cost-cut): the wheels are static chunk meshes, movable wheels and turning drums, and the houses are also drawn as blocks of four, with the cells listed there.)*

[![Houses 0, 14 and 24 in the Still view, and 24 at night](2026-12-03-gompa-layout-and-paths/engine-houses.png)](2026-12-03-gompa-layout-and-paths/engine-houses.png)

[![Prayer wheels 0, 108 and 500 from Journey stop 4](2026-12-03-gompa-layout-and-paths/engine-wheels.png)](2026-12-03-gompa-layout-and-paths/engine-wheels.png)

**Prayer wheels turn when passed.** A wheel rests at a whole turn; each time a villager comes within 1 m (found exactly, segment by segment, along every route a villager can take) it makes one clockwise turn eased over 3.5 s. Passes are timed from the villager's arrival at (or departure from) the stair foot, which the routes below it share, so one term serves every house whose route goes by; a pass within 3.5 s of the last is the same pass. 208 of the 500 wheels are ever passed, with 308 pass terms in all; the others are never written. *(Since the [cost cut](#cost-cut): 235 slots, 363 passes, read from tables by 24 turning drums.)*

[![Cloud sea: Translucent and Opaque, the Still view and the bridge view](2026-12-03-gompa-layout-and-paths/engine-cloud.png)](2026-12-03-gompa-layout-and-paths/engine-cloud.png)

**Cloud sea.** Translucent shows two mist layers (opacity 0.42) and the opaque floor 6 m below; Opaque shows one sea at the cloud top. The cloud top is 26 m below the courtyard, so from the Still view and the bridge view the two differ only in the bottom fifth of the picture (above): on the TV it may be hard to tell them apart. Will picks the default on the TV (phase E).

[![The Journey: the terraces, the stair, the stable and chorten, the bridge view with the gatehouse door, the hour call, night](2026-12-03-gompa-layout-and-paths/engine-journey.png)](2026-12-03-gompa-layout-and-paths/engine-journey.png)

**Changed from the plan.**

- ~~A Houses change while the level runs applies from the next trip~~: the director is a pure function of the clock and the settings, with no memory, so a villager out on a trip when Houses changes takes the new count's house at once (it can jump). Doing it as planned needs state the reference model cannot compare frame by frame.
- `stepUp=>5` is **not** on the Prayer wheels field yet: [Slider steps up and down](2026-12-03-slider-up-down-steps.md) is still in flight in its own worktree, and today's `oas2oad` would reject it. Add it when that lands (one line).
- The OAS help texts lost their commas (the preprocessor splits on them; `test_help_text_has_no_commas…`).
- Washing lines and bunting hang between houses 6 and 10, 2 and 10, 11 and 12, each shown with the later house.
- The waterfall moved to the crag on the pillar's front (x 20.6), the water wheel beside it; the summit plume to the far pinnacle.

**Cost** *(as first built; measured in [Cost on cast1](#cost-on-cast1-layout-2) and cut in [Cost cut](#cost-cut))*. Town triangles 46 168 (shipped, all drawn) to 90 416 (all placed); about 55 900 drawn at the defaults (14 houses, 108 wheels) and 90 100 at Houses 24 and Prayer wheels 500. Actors 157 to 683 (500 of them wheels, 48 houses and their lit windows). Draw calls at the defaults: about 100 more than shipped (78 more wheels, 14 houses, 14 lit-window sets at night); at the limits about 500 more. The translucent cloud adds two alpha-blended discs over the lower part of the screen (up to about a fifth of 1080p in the views above) on top of the opaque floor. The director: 789 statements (627 shipped), 28 tables of 607 rows, 74 099 bytes of the 131 072-byte dictionary (48 314 shipped), 54 922 left in the verifier's VM; [why](#why-the-director-is-74-kb). Not measured on cast1: that is phase E.

## What is wrong with the shipped level

1. **Walkers grow out of nothing and shrink into nothing.** No walker has anywhere real to come from or go to, so the timeline fades each one in and out by scaling it:
    - the caravan scales up at one end of the bridge and down at the other: `scale = sm((xe - L.CARAVAN_X0) / 1.6) * (1 - sm((xe - L.CARAVAN_X1 + 1.6) / 1.6))` ([`timeline.py:423`](../../wflevels/monastery_village/timeline.py));
    - the pack yak grows out of the ground at the stair foot: `scale = mx(sm(P.var('pks') / 1.5), .001)` ([`timeline.py:450`](../../wflevels/monastery_village/timeline.py));
    - villagers grow at the stair foot and shrink at the top: `sc_ = mx(sm(...) * (1 - sm((... - STAIR_LEN + 1.5) / 1.5)), .001)` ([`timeline.py:475`](../../wflevels/monastery_village/timeline.py)).
2. **The bridge goes from nowhere to nowhere.** It runs from a dead-end shoulder at z 12.6 to a blank far cliff (`BRIDGE`, `CARAVAN_X0/X1`, [`layout.py:118`](../../wflevels/monastery_village/layout.py)). Nothing joins it to the stable on the courtyard, 5.4 m higher. The concept sends the caravan into a tunnel; the level has none.
3. **Most houses cannot be seen.** Three of the nine shipped houses stand entirely inside the terrace above them (houses 1 and 3 under rock rising 2.4 m and 5.8 m above their floors, house 5 under 3.4 m) and a fourth is 14 % under it. From the shipped front view only a few of the rest show (bottom left of the comparison above). Check 4 below measures the burial against the shipped `layout.py`.
4. **The village is too small, fixed, and in rows.** Nine houses on straight terraces, no setting. The German village has had a live **Houses** slider (0 to 24) since 2026‑11‑24; this one should too.
5. **Thirty prayer wheels, all turning all the time.** Five at the stair head and 25 along the courtyard front (`STAIR_WHEELS`, `COURT_WHEELS` in `layout.py`), each turning steadily whether anyone is near or not; only the five at the stair head also get a push from a passing villager ([`timeline.py:480`](../../wflevels/monastery_village/timeline.py)). A monastery like this one has hundreds, and they turn when someone turns them.
6. **The cloud sea is an opaque floor.** [`generate.py:130`](../../wflevels/monastery_village/generate.py) gives every cloud the translucent cloud material *except* `CloudSea`, so the cliff stops at a hard white disc. The exception arrived with the first release (`a4caad986`) and no reason is recorded.
7. **A villager can vanish mid-climb.** Daylight gating is evaluated every frame on the villager's cell (`dl > .3`), so dusk can cut a trip halfway up the stair.

[![The shipped layout from above: red zones mark where walkers grow and shrink](2026-12-03-gompa-layout-and-paths/before-top.png)](2026-12-03-gompa-layout-and-paths/layout-3d.html#layout=old&view=top)

## Target

The concept art from the parent plan: the monastery on top of a sheer pillar, the village on terraces to its lower left joined to it by a zig-zag stair, the stable at the right end of the courtyard with yaks in it, and the caravan crossing a rope bridge on the right. In the bridge view the caravan heads for a gate in the cliff.

[![Concept and layout 2: the bridge view](2026-12-03-gompa-layout-and-paths/compare-bridge.png)](2026-12-03-gompa-layout-and-paths/layout-3d.html#view=bridge&t=88)

## The mockup

[`layout-3d.html`](2026-12-03-gompa-layout-and-paths/layout-3d.html) is a self-contained WebGL page on a 1440×900 canvas. Drag to orbit, shift-drag to pan, wheel to zoom. The panel switches between **layout 2** and the **shipped layout**, between nine views and three display modes (blocks, wireframe, x-ray). It plays the hour at 1×, 10× or 60×, lists where every walker is and why it is hidden, and opens the **Level Settings** form, whose Houses, Prayer wheels and Cloud sea fields change the scene live. Perspective views show the TV's 16:9 picture at the engine's 60° vertical field of view, with the rest of the panel dimmed.

[![The mockup, Still view, a villager in the village](2026-12-03-gompa-layout-and-paths/layout-3d.png)](2026-12-03-gompa-layout-and-paths/layout-3d.html)

It is generated, not hand-written: [`newlayout.py`](2026-12-03-gompa-layout-and-paths/newlayout.py) holds every number of layout 2 (rock, terrace pieces, 24 house sites, lanes and steps, walls and boulders, stair, bridge, tunnel, well, stalls, chorten, 500 wheel slots, path graph, walkers, timetable, cameras). [`build_mockup.py`](2026-12-03-gompa-layout-and-paths/build_mockup.py) turns it into blocks and prisms, routes and timed trips, runs the checks and writes the page and `checks.json`. [`capture.py`](2026-12-03-gompa-layout-and-paths/capture.py) renders every PNG here from the live page; each capture waits on the page's own frame-ready promise, not a delay. The monastery top (courtyard, hall, tower, dial, doors, horns, dance ring, the stable yak's home) is imported from the shipped `layout.py` and does not move.

The checks, all passing (since 2026‑12‑03 on the level's own `layout.py`; the raw output is under [Verification](#verification) step 1):

| # | Check | Result |
|---|---|---|
| 1 | Every trip begins and ends out of sight (inside a door, the hall, the tunnel) or at a stall | 64 trips an hour at 14 houses; 248 across all 25 Houses values |
| 2 | Every visible step of every route stands on rock, a terrace, a stair, a floor or the bridge deck | 1171 samples |
| 3 | No visible route passes through a wall, a house, a boulder, a parapet or the rock | 0 hits |
| 4 | Every house stands clear of the ground above it | 24 sites and the byre; the shipped layout buries 4 of its 9 |
| 5 | All 24 house sites and the byre clear each other, the stair, the steps, the walls, boulders and shrubs, the flag poles, the grazing yaks and every prayer wheel | 0 clashes |
| 6 | 500 prayer-wheel slots, each on the ground and clear of everything; the default 108 ends at the end of a gallery | 500; 108 ends with the kora's west side |
| 7 | No walker brushes a prayer wheel, with all 500 in place | nearest drum 0.15 m from the pack yak's side |
| 8 | No two walkers touch at any half second of the hour, at every Houses value 0 to 24 | closest 0.16 m |
| 9 | Every doorway and the well swallow the largest walker using them | all deep enough |
| 10 | Nobody crosses the courtyard or walks the kora during a show; the stable is still during the hour show | 0 clashes |
| 11 | Lanes, the kora, landings and floors are level; the spiral tunnel is at most 25 % | 0.0 %; tunnel 24 % |
| 12 | The dial is at least 10 % of picture height in the Still view | 11.7 % (the concept: 11.7 %) |
| 13 | The Still view frames every one of the default 14 houses (the concept shows about nine) | all 14, and site 18 |
| 14 | Every Journey stop is at least 1.5 m from rock and buildings | nearest 3.0 m (stop 3) |

## Layout 2

The monastery top keeps its coordinates. Everything under and around it is new.

| Part | Where (metres; X east, Y north away from the camera, Z up) | Notes |
|---|---|---|
| Courtyard, hall, tower, dial | unchanged, courtyard at z 18 | the hour show and its camera are untouched |
| Chorten | on the courtyard's north-east, centre (19.5, 15.3): two square steps, a dome, the harmika and a gilded spire, 5.8 m high | ringed by 39 prayer wheels; the kora goes round it |
| Kora | a level walk round the hall and the chorten, clockwise, 74.5 m from the stair head to the hall door | lined with wheels on the walker's right |
| Cloud | a Cloud sea setting: two translucent layers at z −8 and −10.5 over an opaque floor at −14, or one opaque sea at −8 | see [The cloud sea](#the-cloud-sea-setting) |
| Pillar | x −2 to 24, y −0.6 to 22, from the cloud floor to z 18 | ten buttresses and crags of different depths and heights, so it reads as fluted rock |
| Village | nine terrace pieces, A to I, at z 11, 9.5, 8, 7, 5.5, 4, 3, 1.5 and 0.5, south and west of the pillar | see [The village](#the-village-and-the-houses-setting) |
| Switchback stair | four flights of eight steps (rise 0.3125 m, tread 0.45 m) from piece C (z 8) to the courtyard's west end | climbs the 10 m in front of the pillar's west end |
| Byre | on piece C beside the stair foot, wide south door | the pack yak's home; always there, not a house |
| Gatehouse | on the east ledge (x 24 to 26.4, z 4 to 7.4) | the tunnel mouth; its door faces the bridge; six traders' wheels on its ledge |
| Bridge | x 27 to 45 at y 0.5, deck z 4, sag 1 m | lower and longer than the shipped one (18 m, was 10 m) |
| Far gate and far tunnel | far ledge and pinnacle, x 45 to 58 | the road beyond is out of sight |
| Spiral tunnel | inside the pillar: centre (18, 4), radius 3 m, 2.5 turns clockwise, z 4 to 15.4 | 48 m, 24 % at most; never drawn in the level |
| Stable well | a stair well in the stable floor, x 21 to 22.6, y 1.5 to 5.5, z 16 to 18 | where the caravan comes up and goes down |
| Stable | enlarged to x 14 to 23.5, y 1 to 10 (was 14 to 19.2, 2 to 9) | three stalls on the north wall, the herder's spot, the stable yak's home as before |

[![Layout 2 from above, with every path](2026-12-03-gompa-layout-and-paths/view-top.png)](2026-12-03-gompa-layout-and-paths/layout-3d.html#view=top)

### The Still view, fitted to the painting

The Still view (also Journey stop 1) is solved from the concept rather than placed by eye. A least-squares fit of six features (the dial's centre and top, the courtyard's front corners, the bridge's ends) puts the eye at (12, −36.2, 18), 7° down, turned 9° west; the residual is 5 % of the picture, since the painting's perspective is not strictly consistent. The dial is 11.7 % of picture height, as in the painting.

## The village and the Houses setting

The first mockup put the houses in rows along five straight terraces. Layout 2 now builds the village the way a hill village grows:

- **Nine terrace pieces at nine heights**, A (z 11) at the back to I (z 0.5) at the front. Each has a front edge that wanders, and the pieces are staggered so that no two fronts line up. Two spurs jut out over the piece below (C over E, B over D), each carrying a house whose door faces back up to its lane.
- **Lanes that bend.** Eighteen lanes follow the wandering fronts; eight short flights of steps (rise 0.3125 m) join the levels where the pieces overlap. The stair foot, the byre and every door are on a lane.
- **Houses of four kinds, each turned to its lane.** Ten cottages (3.2 × 2.8 m), eight houses (3.8 × 3.2 m), four two-storey tall houses (3.6 × 3.4 m, 4.4 m high) and two long houses (5 × 3 m). Each faces its own lane, so their doors face anywhere from 21° west to 30° east of due south (and the two spur houses face north), and each is set back by a different amount, so no two neighbours line up.
- **Dry-stone walls, boulders and shrubs.** 84 wall pieces, 0.5 m high, run along the terrace edges that drop to something lower, broken where a lane or a flight arrives and here and there at random; 18 boulders and 26 shrubs are scattered over the open ground (fixed seeds, so the village is the same every build).

Each site was found by a search for the nearest valid spot to a target along its lane (on its own piece, clear of lanes, steps, other houses and the rock above), then frozen in `newlayout.py` (`HOUSES_RAW`), so a later edit cannot move a house.

The village has **24 house sites** in a fixed placement order. The **Houses** setting shows the first N of them. Raising it by one adds the next complete house; lowering it removes the last one; no house ever moves. Sites 1 to 14 are the ones the Still view frames, most important first (check 13); 15 to 24 fill the far ends of the pieces and the front rows, seen on the Journey. The default is **14**. The range is 0 to 24, as in the German village, to be confirmed on cast1 before it ships; if 24 does not hold the frame rate, the measured limit becomes the range.

The settings object gains the field, following the German village's (`TYPEENTRYINT32(Houses,,0,24,13,...)`):

```
TYPEENTRYINT32(Houses,,0,24,14,"",SHOW_AS_SLIDER|SHOW_AS_LIVE,"Number of houses in the village; the monastery, the byre and the stair remain")
```

[![The Level Settings form at Houses 6](2026-12-03-gompa-layout-and-paths/houses-form.png)](2026-12-03-gompa-layout-and-paths/layout-3d.html#settings=1&houses=6)

In the mockup the count changes only through a replica of the Level Settings form (⚙ Level Settings in the panel), which the TV and the phone also open. The field is live, so the village changes as the slider moves.

[![Houses 0, 6, 14 and 24](2026-12-03-gompa-layout-and-paths/houses-range.png)](2026-12-03-gompa-layout-and-paths/layout-3d.html#houses=24&view=village)

What follows each house:

- **Its door, window lights and label.** The house actor, its lit-window mesh and its door recess share one visibility cell per site, as the German village's cottages do. Windows are lit on every face, so a house seen from behind still reads at night.
- **Villagers.** Each quarter's villager leaves from (and the other returns to) a site chosen as a fixed pick modulo N, so it is always a house that is there. At 0 houses there are no villagers; the pack yak, the caravan and the monastery are unaffected.
- **Flags.** Prayer-flag strings do not end on houses: they run from the tower and hall roof to three poles (by the stair foot, the west end of piece B, the east end of piece G) that are always there.
- **A change while the level runs** applies from the next trip. A villager already out finishes its trip; if its own house has gone, it goes into the nearest remaining door.

The mockup's checks 1, 8 and 10 run at every value from 0 to 24.

[![The village from the south-west](2026-12-03-gompa-layout-and-paths/view-village.png)](2026-12-03-gompa-layout-and-paths/layout-3d.html#view=village&t=150)

## Prayer wheels and the Prayer wheels setting

**Where they go.** Monasteries line the kora, the clockwise circuit pilgrims walk round the hall and the chorten, with galleries of wheels on the walker's right, so each is turned with the right hand in passing; villages put them along their lanes. Layout 2 has 500 slots, filled in a fixed order:

| Slots | Gallery | Count |
|---|---|---|
| *Superseded: since the [cost cut](#cost-cut) slots 46 to 73 are the stair and the ring has 35; the table there is current.* | | |
| 1 to 45 | the courtyard front, outer row, facing the village and the camera | 45 |
| 46 to 84 | the ring round the chorten | 39 |
| 85 to 99 | the kora, along the courtyard's west edge | 15 |
| 100 to 108 | the kora, along the hall's west wall | 9 |
| 109 to 138 | the kora, behind the hall | 30 |
| 139 to 154 | the kora, along the hall front either side of the door | 16 |
| 155 to 199 | the courtyard front, inner row, facing the courtyard | 45 |
| 200 to 245 | the kora's north wall, outer row | 46 |
| 246 to 500 | the village lanes, both sides, 0.9 m from the lane's centre: lane C first, then the gatehouse ledge (6), then the lanes outward from the stair | 255 |

[![The kora from the north-east: the chorten ring, the hall's back and the villager walking the kora, five wheels turning](2026-12-03-gompa-layout-and-paths/view-kora.png)](2026-12-03-gompa-layout-and-paths/layout-3d.html#view=kora&t=236)

**How many.** The **Prayer wheels** setting shows the first N slots, 0 to 500. Raising it adds the next slot in the order above; lowering it removes the last; no wheel moves. The default is **108**, the sacred number (a mala has 108 beads), and it falls exactly where a gallery ends: ~~the courtyard front row, the chorten ring and the whole west side of the kora~~ the courtyard front row, the stair and the chorten ring since the [cost cut](#cost-cut) (check 6). The shipped level has 30.

```
TYPEENTRYINT32(Prayer wheels,,0,500,108,"",SHOW_AS_SLIDER|SHOW_AS_LIVE,"Number of prayer wheels: the courtyard gallery, the chorten and the kora first, then the village lanes",stepUp=>5)
```

On the TV, Left and Right move a slider by exactly 1 today, with no repeat while held and no exact-value editor, so 108 to 500 is 392 presses. [Slider steps up and down](2026-12-03-slider-up-down-steps.md) adds `stepUp` and `stepDown` to the OAS field; this field will declare `stepUp=>5`, which makes it 79 presses and keeps 108 on every path back down. The mockup's form already steps that way; on a phone or tablet a tap on the track sets any value, as now.

[![The Level Settings form at Prayer wheels 250](2026-12-03-gompa-layout-and-paths/wheels-form.png)](2026-12-03-gompa-layout-and-paths/layout-3d.html#view=kora&t=236&settings=1&wheels=250)

[![Prayer wheels 0, 108, 250 and 500](2026-12-03-gompa-layout-and-paths/wheels-range.png)](2026-12-03-gompa-layout-and-paths/layout-3d.html#wheels=500)

**When they turn.** A wheel rests until a person walks within 1 m of it, then makes one full clockwise turn, eased over 3.5 s; each pass adds a turn. Yaks do not turn wheels. This replaces the shipped steady spin. The villager going up now walks the kora before going into the hall (see [The timetable](#the-timetable)), so in the mockup the courtyard and kora wheels turn one after another behind them, and at higher settings the lane wheels turn as villagers pass through the village.

```mermaid
stateDiagram-v2
  [*] --> Resting
  Resting --> Turning: a person comes within 1 m
  Turning --> Turning: another pass adds a turn
  Turning --> Resting: the turn ends, 3.5 s after the last pass began
  Resting --> Hidden: the Prayer wheels setting drops below its slot
  Hidden --> Resting: the setting reaches its slot again
```

**In the engine** *(superseded by the [cost cut](#cost-cut): static chunk meshes, 19 movable wheels and 24 turning drums)*. Each wheel is an actor sharing one mesh (drum, posts and roof); slots beyond the setting are switched off by visibility cell, as houses are. The director writes a rotation only for the wheels a walker is passing, a handful at a time, so 500 resting wheels cost draw calls, not script time. The engine has no texture scroll, and a scrolling texture would turn every wheel all the time rather than the one being passed, so the wheels stay individual actors. If 500 actors cost too much on cast1, each gallery's posts and roof merge into one static mesh and only the drums stay actors; if that is still too slow, the measured limit becomes the setting's maximum.

## Paths and portals

Every walker moves along a path graph (230 nodes, 225 edges). A walker is **never scaled**. It appears and disappears only inside a portal:

- **a door** (a house, the byre, the hall's west door, the gatehouse, the far tunnel): drawn until its centre is half its length plus 0.3 m inside the opening, so the whole body is already in the dark recess;
- **the well**: drawn until its top is 0.1 m below the stable floor;
- **hidden edges** (the spiral tunnel, the road beyond the far gate): never drawn.

```mermaid
flowchart LR
  classDef hidden stroke-dasharray: 5 4,fill:#f4f1e6
  BEY["Road beyond<br/>(hidden)"]:::hidden --> FT["Far tunnel mouth"] --> FG["Far gate"] --> BR["Gorge bridge<br/>18 m"] --> GH["Gatehouse door"] --> SP["Spiral tunnel<br/>48 m, 24 % at most<br/>(hidden)"]:::hidden --> WL["Stable well"] --> SF["Stable floor"]
  SF --> SS["Three stalls"]
  SF --> HS["Herder's spot"]
  HO["House doors<br/>(the Houses setting)"] --> LN["Lanes and steps<br/>pieces A to I"]
  BY["Byre door"] --> LN
  LN --> STF["Stair foot"] --> STR["Switchback stair<br/>4 flights"] --> CT["Stair head"]
  CT -->|villager going up| KO["Kora, clockwise<br/>round the hall and the chorten"] --> HD["Hall west door"]
  CT -->|pack yak, villager coming down| HD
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

[![The tunnel in x-ray: the caravan climbing inside the pillar](2026-12-03-gompa-layout-and-paths/view-xray.png)](2026-12-03-gompa-layout-and-paths/layout-3d.html#view=xray&t=128&mode=xray) [![The stable: three stalls, the herder's spot and the well in the floor](2026-12-03-gompa-layout-and-paths/view-stable.png)](2026-12-03-gompa-layout-and-paths/layout-3d.html#view=stable&t=200)

## The timetable

The hour repeats; every quarter has the same shape.

| Who | When (seconds into each quarter) | Route | Takes |
|---|---|---|---|
| Caravan: three yaks and the herder | 60, 350 and 640: three crossings a quarter | inbound: road beyond → bridge → gatehouse → tunnel → well → stalls; outbound the reverse | 136 s |
| Villager going up | 120 | a house → lanes → stair → the kora, clockwise round the hall and the chorten → hall west door | 131 to 178 s |
| Villager coming down | 640 | hall west door → courtyard → stair → lanes → a house | 67 to 113 s |
| Pack yak | 330 up, back 60 s after it arrives | byre → stair → courtyard → hall west door, and back | 92 s each way |

Rules the timetable keeps:

- Crossing n of the hour (n = 3 × quarter + k) is inbound when n is even. So the caravan is away during the hour show and in its stalls at :15 and :45.
- The caravan walks 3 m apart at one steady pace, so the spacing never closes up on the climb. Outbound, each starts so that all reach the well, where their routes join, 3 m apart; the order is reversed (yak 3, yak 2, yak 1, herder) so nobody passes anybody.
- Nobody is on the courtyard or the kora in the 20 s before a show or during it; nothing moves in the stable during the hour show.
- A villager trip starts only if it is daylight when it starts, and is never cut part-way (this replaces the per-frame `dl > .3` gate). At night no villager walks, so the wheels rest.

```mermaid
sequenceDiagram
  participant H as A house
  participant L as Lanes and stair
  participant K as Kora
  participant W as Prayer wheels
  participant D as Hall west door
  Note over H: 120 s into the quarter, daylight
  H->>L: out of the door, down the lanes, up the stair
  L->>K: at the stair head, turns north onto the kora
  K->>W: passes within 1 m of each wheel
  W-->>W: one clockwise turn each, 3.5 s
  K->>D: round the hall and the chorten, along the hall front
  Note over D: in at the door, switched off once inside
```

## The cloud sea setting

Clouds are not opaque, but whether the translucent sea looks right on the TV is for Will to judge, so it is a setting. **Cloud sea: Translucent** (the default) has two translucent mist layers (opacity 0.42 each, 2.5 m apart) over an opaque floor 6 m below the cloud top, and all the rock runs down past the floor, so the cliff and the terraces fade into the mist as they do in the painting. **Cloud sea: Opaque** is one solid sea at the cloud top, the shipped look. In the level the `CloudSea` exception in `generate.py:130` goes; the two layers, the floor and the opaque sea are all built, and the setting shows one set or the other.

```
TYPEENTRYINT32(Cloud sea,,0,1,0,"Translucent|Opaque",SHOW_AS_RADIOBUTTONS|SHOW_AS_LIVE,"Mist the cliff fades into, or a solid sea of cloud")
```

[![Cloud sea Translucent and Opaque, from the Still view and the bridge view](2026-12-03-gompa-layout-and-paths/cloud-setting.png)](2026-12-03-gompa-layout-and-paths/layout-3d.html#view=bridge&cloud=1)

## Cameras

| View | Change |
|---|---|
| Still view and Journey stop 1 | the fitted view: eye (12, −36.2, 18), target (4.8, 7.9, 12.6) |
| Hour show | the push-in on the stable yak starts from the front view as before; the pull-back now ends at the raised view over the courtyard front, eye (7, −11, 22), look-at (7, 7, 22) (`SHOW_RAISED`), not at the front view 6 m below the courtyard ([The hour show](#the-hour-show-are-the-dial-and-dancers-visible)) |
| Journey stop 2 | low along the terraces, unchanged in place |
| Journey stop 6 (the bridge view) | from south-east of the bridge, eye (47, −21, 10): the caravan heading for the gatehouse, the monastery and dial above, the village to the left (approved) |
| Other Journey stops | unchanged, re-checked for clearance against the new rock |

The concept's bridge view looks straight along the bridge at the dial. Here the dial faces south and the bridge runs east to west, so no view along the bridge can see the dial face-on. Stop 6 is taken from the south-east, where both the caravan and the dial read.

## Changes to the level

| File | Change |
|---|---|
| [`wflevels/monastery_village/layout.py`](../../wflevels/monastery_village/layout.py) | Port layout 2 from `newlayout.py`: rock, terrace pieces, lanes and steps, 24 house sites in order with their kinds and headings, walls, boulders and shrubs, byre, flag poles, the chorten, the 500 wheel slots in order, bridge, gatehouse, far gate and tunnel, spiral, well, enlarged stable and stalls, cloud layers, floor and opaque sea, the path graph with the kora, cameras. Afterwards `build_mockup.py` reads `layout.py`, so the mockup and the level cannot drift. |
| [`wfsource/source/oas/monasterysettings.oas`](../../wfsource/source/oas/monasterysettings.oas) | Add the Houses, Prayer wheels and Cloud sea fields (above); regenerate the `.ht` and `.oad` and the phone's settings capabilities (`scripts/gen-settings-capabilities.py`). |
| [`town.py`](../../wflevels/monastery_village/town.py) | Terrace pieces as extruded outlines; four house meshes (cottage, house, tall, long) placed at their headings as actors with one visibility cell per site; dark door recesses; walls, boulders, shrubs; the byre, poles, the chorten, gatehouse, far gate, tunnel mouths, stalls, the well opening; one prayer-wheel mesh placed as 500 actors in slot order (replacing `wheels()`); cloud layers, floor and opaque sea. |
| [`generate.py`](../../wflevels/monastery_village/generate.py) | Drop the `CloudSea` exception; houses and wheels as actors on their cells; the Cloud sea setting picks the layers or the opaque sea. |
| [`timeline.py`](../../wflevels/monastery_village/timeline.py) and the zForth director built from it | Remove every walker scale write (lines 423 to 429, 450 to 461, 475) and the steady wheel spin (480 to 484). Walkers follow the graph's polylines and switch only by the portal rule, one visibility cell per walker. Trip-level daylight gating. The Houses value drives the house cells, the window lights and the villagers' picks; the Prayer wheels value drives the wheel cells; a wheel turns once per pass of a person within 1 m. |
| [`clearance.py`](../../wflevels/monastery_village/clearance.py) | Clearance for the new Still view and stop 6 against the new rock. |
| `tests/test_monastery_layout.py` (new) | The mockup's checks, run against `layout.py`. Plus the regression guard for this bug: run the reference model for an hour at Houses 0, 1, 14 and 24, and fail if any walker is drawn at a scale other than 1. And a guard on the wheels: at rest unless a person is within 1 m, and never touched by a walker. |

## Phases

```mermaid
flowchart TD
  A["A. Review this plan<br/>and the mockup"] -->|approved| B["B. Port to layout.py,<br/>grey-box in the engine"]
  A -->|changes| A
  B --> C["C. Paths, portals, kora and timetable;<br/>no scaling; tests"]
  C --> D["D. Houses, Prayer wheels and Cloud sea settings,<br/>cameras, clearance"]
  D --> E["E. cast1 profile at the limits;<br/>Will judges the cloud sea; pack and deploy"]
```

- ~~**A. Review.** Will approves the organic village, the wheel placement and the paths. The Houses field, the Cloud sea setting, the Prayer wheels range and the bridge view are already decided (see [Decisions](#decisions)).~~ (passed on dispatch, 2026‑12‑03)
- ~~**B. Grey-box.** Port the numbers to `layout.py` and build the level with plain blocks. Gate: the PC Still view matches `compare-concept.png`'s layout 2 panel.~~ (done 2026‑12‑03, step 4)
- ~~**C. Paths and timetable.** Implement the graph, the portals, the kora and the timetable in the reference model and the director. Gate: the new test passes; an hour on PC shows no scaling and no walker popping in the open.~~ (done 2026‑12‑03, step 3)
- ~~**D. Settings and cameras.** The three fields, live changes, wheels turning on a pass, Journey stops. Gate: on PC, Houses changes live at 0, 1, 14 and 24 and Prayer wheels at 0, 108, 250 and 500, with stable placement; Cloud sea switches both ways.~~ (done 2026‑12‑03, step 5)
- **E. Device.** On cast1, profile Houses 24 with Prayer wheels 500 and Cloud sea Translucent, and the defaults: 60 fps is the aim and 30 the floor. Report the measurement and expose the tested limits honestly. Will looks at both cloud seas on the TV and picks the default. Before installing, check for a newer pack APK from other sessions, then pack and deploy.

## Cost on cast1 (layout 2)

*The numbers before the [cost cut](#cost-cut), which supersedes this section's verdict.*

**Over the ceiling.** At the defaults layout 2 costs **30.4 ms of CPU a frame** on chromecast‑test‑01 (29.0 fps), against the German village's 19.6 ms ceiling and round 2's 14.09 ms. At Houses 24 and Prayer wheels 500 it costs **51.4 ms (17.6 fps)**, under the 30 fps floor. The level loads and runs in every state (684 objects, no FatalError or assert in `wf.log`), so the dictionary and the larger `MonasterySettings` struct hold on the device; the frame time does not.

**Method.** The round‑2 method (one‑level probes, [prayer flags plan](2026-12-03-prayer-flag-jitter-and-texture.md), "Cost on cast1 (round 2)"): `screensaver-clocks-release-gompa11-e50f2efba.apk` with `assets/cd.iff` replaced by a one‑level bundle (cdpack, `shell.fth`) and `assets/wf_args.txt` given `--frame-profile`, by `scripts/swap-apk-assets.py`; each probe installed with `screensaver:install`, then a 100 s `check` job (`APP=clocks`). The coordinator cannot set an in‑level field and the Android host passes no `--property`, so the limits and Opaque probes carry a copy of `monastery_village-standalone.iff` (from `18fca127c`) with the settings object's three new int32 fields patched in place (offset 14884, the one match of `14, 108, 0` in the file, after Camera motion 0, Window lights 1 and the three zero choices): `24, 500, 0` and `14, 108, 1`. The triangle and draw counts below confirm the patch took. All three ran between 19:54 and 20:07 Bangkok time, so at night, with the houses' lit windows on. The first job waited behind another device job, so the runs are not at the same lap phase (defaults from 19:54:35, limits 20:00:30, Opaque 20:05:02); the gaps are far larger than lap‑to‑lap spread.

| Probe (job) | CPU ms a frame: median of the windows' p50 (p95) | worst window p95 | frames a 5 s window (median fps) | triangles drawn | draws | app PSS |
|---|---|---|---|---|---|---|
| Round 2, shipped layout (`J‑62c42574d4d9`, recorded) | 14.09 (15.61) | | 150–208 | 18 238 | | 94.8 MB |
| **Defaults**: Houses 14, Prayer wheels 108, Translucent (`J‑8317c69e0261`) | **30.37 (31.50)** | 35.6 | 140–159 (29.0) | 34 024 | 244 | 111.3 MB |
| **Limits**: Houses 24, Prayer wheels 500, Translucent (`J‑e27cd311d171`) | **51.39 (55.98)** | 62.0 | 82–91 (17.6) | 42 625 | 624 | 127.0 MB |
| **Opaque** at the defaults (`J‑ece5e709494f`) | **29.55 (31.23)** | 34.8 | 141–162 (29.4) | 31 846 | 235 | 109.0 MB |
| Ceiling (German village) | 19.6 | | 59.9 fps | | | 156 MB |

Where the time goes (median of the windows' p50, ms):

| Probe | update | of which actors | of which director | render |
|---|---|---|---|---|
| Defaults | 8.87 | 3.03 | 5.49 | 21.49 |
| Limits | 7.98 | 2.95 | 4.64 | 43.34 |
| Opaque | 8.88 | 2.99 | 5.54 | 20.70 |

- **Render is most of it, and it scales with draws.** 236 render actors and 233 static draws a frame at the defaults, 630 and 613 at the limits; render time goes from 21.5 to 43.3 ms, about 0.06 ms of CPU per extra draw. The wheels and houses are separate actors drawing one mesh each, so each adds a draw call.
- **The director is about 5.5 ms** a frame (an earlier frame‑profile run of the shipped layout on cast1 showed 1.8 ms), and update 8.9 ms in all.
- **Opaque saves about 0.8 ms** at the defaults (−2 200 triangles, −9 draws): the cloud sea is not the problem.
- Memory stays under 156 MB at every setting (127 MB at the limits). `thermal.txt` after the defaults run: status 0, SoC 46 °C.

[![cast1 during the defaults probe, 19:56, Journey camera, night](2026-12-03-gompa-layout-and-paths/cast1-defaults.png)](2026-12-03-gompa-layout-and-paths/cast1-defaults.png)

**Install record (2026‑12‑03).** Bundle `e50f2efba` (`wflevels/clocks-cd.iff`, sha256 `434c14db…`; only `monastery_village-standalone.iff` differs from the gompa10 bundle `be919941d`). APK `~/tmp/wf-apk-frozen/screensaver-clocks-release-gompa11-e50f2efba.apk`, sha256 `bfbb7c2e…`, `assets/cd.iff` equal to the bundle, native libraries built fresh in a new worktree (53 of 53 Gradle tasks executed). Before: all three devices had gompa10 (installs at 15:22 to 15:58), no newer pack. chromecast‑test‑01: probes, then gompa11 (`J‑9342c52fe167`), Clock read back as `monastery_village`, Clocks Dream still selected, stay‑on 0. Tablet and Pixel: **not installed**; both went offline during the install (Wireless debugging not advertising; `readd` failed with `device-not-found-on-network`), so they need Will. The tablet install job `J‑9105290145aa` was left queued.

## Cost cut

Will, 2026‑12‑03: "sure, cost cut prayer wheels", with a row of wheels up the stair folded in. The goal: under the German village's 19.6 ms of CPU a frame on chromecast‑test‑01 at the defaults, at least 30 fps (about 33 ms) at Houses 24 and Prayer wheels 500, memory under 156 MB, and the look unchanged. The numbers before are in [Cost on cast1 (layout 2)](#cost-on-cast1-layout-2): 30.4 ms at the defaults (update 8.9, of which the director 5.5; render 21.5), 51.4 ms at the limits, 683 actors, every wheel and house its own actor and draw call.

**What changed, and why it is cheaper.**

1. **Prayer wheels: 500 actors become 26 static meshes, 19 movable wheels and 24 turning drums.** A wheel's geometry is the same at every slot (every wheel has heading 0), so the slots are merged, in placement order, into one static mesh per chunk of consecutive slots (`L.WHEEL_CHUNKS`: 0, 18, 36, 54, 72, 90, **108**, 128, 148 … 488, 500; the default is a chunk boundary). A chunk is drawn while its last slot is below the setting. The slots of the one part‑filled chunk (at most 19) are drawn by the movable wheels `WheelPart0..18`, which the director places on those slots from a table of slot positions. A wheel being turned is covered by a **turning drum** (`WheelTurn0..23`): the drum alone, its corners 2.2 cm further out, so that turned to any angle it hides the resting drum inside it; the director puts one on the wheel for the 3.5 s of its turn and hides it after. So a frame draws 6 wheel meshes at the defaults and 26 at the limits, plus the drums turning at that moment (none most of the time, at most 14 on the kora), instead of 108 or 500.
2. **The turns come from tables, not from a term per pass.** `timeline.wheel_schedule()` lists every pass as (seconds from the stair foot, slot), one table for the passes every trip of a villager makes (the stair and the monastery top) and one per house site for the rest. The drums read the latest rows: drum i shows the i‑th latest pass begun, while it is under 3.5 s old. Fourteen drums serve the shared passes and ten a house's own (the most at once, asserted), and one set serves both villagers, whose trips never overlap (asserted). 235 of the 500 slots are ever passed (the 28 stair wheels by both villagers), 363 passes, 486 table rows.
3. **Houses: drawn four at a time.** Each whole block of four sites is one merged mesh (`HouseBlock0..5`), and its lit windows another (`LitWindowsBlock0..5`) once all four are lit; a house of the part‑filled block, and the windows of a block not yet all lit (the dusk stagger), are their own actors as before. Houses 14 at night draws 3 + 2 houses and 3 + 2 window sets instead of 14 and 14. The washing lines got cells of their own, and the first three chimneys are in block 0.
4. **The director works only on what moves or is seen.** clockexpr gained `when` blocks (a zForth `if` around a run of statements): each walker's pose is worked out only while it is under way (a hidden walker is not written; the caravan at its stalls and the stable yak in its stall write their at‑rest pose, which `Program.finish()` takes from the reference itself and checks is the same at 240 rest times), and so are the dancers and musicians (only during their show), the smoke, the vultures and the snow (only while their cell shows them). Also: `tseg` now bisects (a 68‑row table costs 7 probes, not up to 66), `trow` reads a table row exactly, the settings are read once a frame, and the chunk and part cells are one zForth loop each (`cells_below`, and a new `cells_range` for the part‑filled block's houses).
5. **The stair run** (below) is new; it is in the default 108, so the default's turning wheels went from 35 to 38 passable slots.

```mermaid
flowchart LR
    S["Prayer wheels setting N"] --> C["chunk cells 1000-1025:<br/>chunk c shown while N ≥ its end"]
    S --> P["part cells 1030-1048:<br/>WheelPart j on slot (chunk start + j)<br/>while j < N − chunk start"]
    V["villager under way:<br/>seconds from the stair foot"] --> T["pass tables:<br/>shared + this house's"]
    T --> D["turning drums 1060-1083:<br/>drum i on the i-th latest pass<br/>while under 3.5 s old and its slot < N"]
    S --> D
    C --> F["frame: 6 meshes at 108, 26 at 500,<br/>+ ≤ 19 movable wheels, + the drums turning now"]
    P --> F
    D --> F
```

```mermaid
sequenceDiagram
    participant V as Villager0 (going up)
    participant Dir as Director (zForth)
    participant W as Static chunk mesh (slot k)
    participant D as WheelTurn3
    V->>Dir: comes within 1 m of slot k (its row: u s from the stair foot)
    Dir->>D: cell on, x y z of slot k from the slot table, turn 0
    Note over W,D: the drum hides the resting drum of slot k
    loop 3.5 s
        Dir->>D: turn −smoothstep((t − u) / 3.5)
    end
    Dir->>D: cell off (one whole turn: the same pose as the resting wheel)
```

```mermaid
stateDiagram-v2
  [*] --> Hidden
  Hidden --> InChunk: N reaches the end of its chunk
  Hidden --> Movable: N passes the slot, chunk part-filled
  Movable --> InChunk: N reaches the end of its chunk
  InChunk --> Movable: N drops inside its chunk
  Movable --> Hidden: N drops to the slot
  InChunk --> Turning: a villager passes within 1 m
  Movable --> Turning: a villager passes within 1 m
  Turning --> InChunk: 3.5 s later (drum hidden)
```

**The cell scheme.**

| Cells | Actors | Shown while |
|---|---|---|
| 1000–1025 | `PrayerWheels0..25`, the chunks | the setting reaches the chunk's end |
| 1030–1048 | `WheelPart0..18` | j < setting − (start of the part‑filled chunk) |
| 1060–1083 | `WheelTurn0..23` | a pass began under 3.5 s ago, its slot below the setting, the trip set out |
| 1520–1543 | `House0..23` | 4 × ⌊Houses / 4⌋ ≤ k < Houses |
| 1550–1573 | `LitWindows0..23` | its stagger group lit, k < Houses, and not shown by its block |
| 1575–1577 | `Line0..2` | the later of its two houses is shown |
| 1580–1585 | `HouseBlock0..5` | 4b + 4 ≤ Houses |
| 1590–1595 | `LitWindowsBlock0..5` | 4b + 4 ≤ Houses and all four stagger groups lit |

**Is the look unchanged?** The director was rebuilt first on layout 2 as it was (no stair run) and compared with the shipped director frame by frame (a scratch harness: the VM verifier's 5 600 cases thinned to 6 137 frames over Houses/Prayer wheels 14/108, 24/500, 0/0, 1/1, 7/37, 13/250 and lights off): every visible actor's pose within 1e‑6, every cell, the set of wheels shown, and every turning wheel within 4e‑4 of a turn: **0 differences**. Two things do differ by construction: a turning drum is 2.2 cm wider at its corners than the resting drum for the 3.5 s of its turn (about a pixel at 10 m on a 1080p TV), and the gold stripe now lies 3 mm proud of the drum's face (it was 2.7 cm proud, floating), so the turning drum can cover it.

[![The stair run from the Journey and the Still view, and the defaults at 21:40](2026-12-03-gompa-layout-and-paths/engine-stair-wheels.png)](2026-12-03-gompa-layout-and-paths/engine-stair-wheels.png)

[![Prayer wheels 0, 108 and 500 from Journey stop 4, and 500 from the Still view](2026-12-03-gompa-layout-and-paths/engine-wheels-cost-cut.png)](2026-12-03-gompa-layout-and-paths/engine-wheels-cost-cut.png)

[![Houses 13 and 24 at 21:40](2026-12-03-gompa-layout-and-paths/engine-houses-cost-cut.png)](2026-12-03-gompa-layout-and-paths/engine-houses-cost-cut.png)

### Prayer wheels up the stair

`layout.stair_wheel_slots()`: one wheel on every tread but the lowest of each of the four flights, **28**, slots 46 to 73, right after the courtyard front row. Each stands on its tread (the drum within the tread's 0.45 m, its base at the tread's top) on the right of a walker going up: the south edge of flights 1, 3 and 4, and on flight 2 (which climbs westward) its north edge, along the third flight's flank. To keep the pack yak (0.9 m wide, the widest walker on the stair) clear, each flight's walking line now runs 0.82 m left of its row: the yak's side is 0.17 m from a drum, a villager passes within 0.82 m and so turns every wheel (both villagers turn all 28). That needed 0.2 m more on two flights: flight 2 is 1.8 m wide (to y −2.0) and the third flight moved 0.2 m north, and flight 4 is 1.85 m wide (from y −0.85), so that the pack yak's head at the last landing stays out of the shoulder rock. The top wheel of each flight reaches 7.5 cm over its landing with its roof, 1.6 m up; the clash check exempts the stair's wheels from the flights and landings they stand on, and the walker‑brush check still covers them (nearest drum 0.15 m, the pack yak on lane C as before).

To keep the default at 108 and at a run's end, the chorten ring has 35 wheels (0.56 m apart; 39 before) and the kora's west side (24) now follows the default instead of ending it. The default is the courtyard front row (45), the stair (28) and the chorten ring (35). With 500 kept as the maximum, the village lanes have 231 slots (255 before); two more boulders fit where lane wheels were.

| Slots | Gallery | Count |
|---|---|---|
| 1 to 45 | the courtyard front, outer row | 45 |
| 46 to 73 | the stair, right-hand side going up | 28 |
| 74 to 108 | the chorten ring | 35 |
| 109 to 132 | the kora along the courtyard's west edge (15) and the hall's west wall (9) | 24 |
| 133 to 178 | the kora behind the hall (30) and along the hall front (16) | 46 |
| 179 to 223 | the courtyard front, inner row | 45 |
| 224 to 269 | the kora's north wall, outer row | 46 |
| 270 to 500 | the village lanes | 231 |

Rejected: keeping the 235 wheels that are ever passed as actors and baking only the rest. At the limits that is still 235 draws (about 13 ms of render on cast1) and 235 written rotations; the drums keep the draws at 26 + the few turning, whatever the setting.

### Verification (PC)

All in the containers (`scripts/in-linux-container.sh`; the level in the Blender one), 2026‑12‑04:

1. Build the level: `bash wflevels/monastery_village/build.sh`

    ```
    Yak head clearance: 1.80 m from the camera at its closest (hour 12, 1.2 s); near plane 1.0 m
    Journey clearance: 1.34 m minimum eye distance; 42642 near-plane samples clear
    Cloudgate Gompa: 264 actors, 95206 town triangles
    ✓ built /src/wflevels/monastery_village-standalone.iff (8151040 bytes)
    ```

    **PASS.** 683 actors before; the Journey's clearance now includes the static wheel meshes (it skipped the wheel actors before). The standalone level grew from 6.0 to 8.2 MB (the merged wheels and house blocks are geometry of their own).

2. The director in the engine's VM, and its size: `python3 tests/verify_monastery_village_forth.py`, `python3 tests/forth_dict_usage.py`

    ```
    5599 frames; worst position 1.023 mm, rotation 7.01e-05 rev; 0 mismatches
    dictionary: 2060 bytes before the director, 82297 after; director 80237 bytes; 48775 of 131072 left
    ```

    **PASS.** The director grew by 6.0 KB (74 224 to 80 237 bytes): the slot positions (7.5 KB, a keyless array), the pass tables (4.4 KB) and the blocks' words, against the 20.4 KB of pass terms they replace. Run per statement in the VM on the PC (a scratch profiler, 195 frames of a quarter by day and night), the director costs 9.5 ms a frame there against 58.8 ms before (the PC VM is an unoptimised build; on cast1 the director went from 5.49 to 1.74 ms, below).

3. The reference model and the tests: `timeline.selftest()`; `python3 -m pytest tests/test_clockexpr_tables.py tests/test_monastery_layout.py tests/test_monastery_props_on_ground.py tests/test_monastery_tower_crown.py tests/test_monastery_village.py tests/test_monastery_yaks.py tests/test_monastery_yak_coats.py`

    ```
    timeline selftest: OK (closest dancers 2.40 m; dial 10.6 % of picture height; camera moves at most 4.87 m/s; ...)
    99 passed in 216.29s (0:03:36)
    2 passed in 3.57s        (tests/test_clockexpr_tables.py, with the blocks, trow, bisection and cells_range)
    ```

    **PASS.** New: `test_the_stair_has_a_row_of_wheels_on_the_right_going_up` (28 wheels, one a tread, on the walker's right, facing the walking line, in reach, the pack yak ≥ 0.15 m from a drum, both villagers turn all 28) and `test_wheel_slots_show_exactly_below_the_setting` (slot k shown exactly while k < N at N = 0, 1, 17, 18, 19, 107, 108, 109, 127, 128, 250, 487, 488, 499, 500, and no slot drawn twice); `test_settings_switch_whole_sites_and_nothing_moves` now also checks each house is drawn once (block or own actor) at Houses 0, 1, 3, 4, 14, 23, 24; the wheel-turn test reads the drums.

4. The mockup's 16 checks: `python3 docs/plans/2026-12-03-gompa-layout-and-paths/build_mockup.py`

    ```
    PASS ... the default 108 is whole runs (the courtyard front row, the stair, the chorten ring)
    PASS No walker brushes a prayer wheel: the nearest drum is 0.15 m from a walker's side (Pack yak at (-15.9, -7.1, 8.0)), with all 500 wheels in place
    PASS No two walkers touch at any half second of the hour, at any Houses value 0–24: closest 0.16 m (CaravanYak0 and StableYak at 06:00.0 with 0 houses)
    PASS The dial and the performers are in clear sight of the show cameras and large enough (dial ≥ 20 %, each dancer ≥ 8 % ...): sizes dial 22.2–61.2 %, Dancer0 8.3–35.9 %, Drummer 8.0–42.3 %, Dancer3 10.4–50.3 %
    layout-3d.html: 334 KB, 218 blocks and 436 prisms (layout 2), 179 (shipped), 225 path edges, 64 trips an hour
    ```

    **PASS**, 16 of 16; the stair's wheels do not block the show (check 16 runs with all 500 wheels).

5. Engine frames (container `wf_game` Release under Xvfb, `capture.py`): the stair run, Prayer wheels 0 / 108 / 500, Houses 13 and 24 at night (above). **PASS** by eye: the wheels step up the flights on the walker's right; 0, 108 and 500 show the runs in order; the houses and their lit windows are whole at 13 and 24.


### On cast1

**Met at the defaults and at the limits.** The same one‑level probe method as [Cost on cast1](#cost-on-cast1-layout-2): `screensaver-clocks-release-gompa11-e50f2efba.apk` with `assets/cd.iff` replaced by this level alone (cdpack, `shell.fth`) and `assets/wf_args.txt` given `--frame-profile`, by `scripts/swap-apk-assets.py`; the limits and Opaque probes patch the settings object's three int32 fields in a copy of the level (now at offset 15 256, the one match of `14, 108, 0`). Each probe installed with `screensaver:install`, then a 100 s `check` job (`APP=clocks`) on chromecast‑test‑01, at night (from 23:57 Bangkok time; the defaults job waited behind another session's Remote job, so it did not start at the lap phase).

| Probe (job) | CPU ms a frame: median of the windows' p50 (p95) | worst window p95 | median fps | triangles drawn | draws | objects | app PSS |
|---|---|---|---|---|---|---|---|
| Before: defaults (`J‑8317c69e0261`) | 30.37 (31.50) | 35.6 | 29.0 | 34 024 | 244 | 684 | 111.3 MB |
| **After: defaults**, Houses 14, Prayer wheels 108, Translucent (`J‑ce54646af3db`) | **15.21 (17.32)** | 20.1 | 30.2 | 23 288 | 88 | 264 | 119.4 MB |
| Before: limits (`J‑e27cd311d171`) | 51.39 (55.98) | 62.0 | 17.6 | 42 625 | 624 | 684 | 127.0 MB |
| **After: limits**, Houses 24, Prayer wheels 500 (`J‑1067a0aad5b0`) | **19.30 (20.67)** | 25.2 | 30.2 | 41 704 | 110 | 264 | 128.6 MB |
| Ceiling (German village) | 19.6 | | 59.9 | | | | 156 MB |

| Probe (job) | CPU ms a frame (p95) | worst window p95 | median fps | triangles drawn | draws | objects | app PSS |
|---|---|---|---|---|---|---|---|
| Before: Opaque at the defaults (`J‑ece5e709494f`) | 29.55 (31.23) | 34.8 | 29.4 | 31 846 | 235 | 684 | 109.0 MB |
| **After: Opaque at the defaults** (`J‑87cc0af9a534`) | **17.75 (19.47)** | 20.6 | 30.2 | 33 701 | 121 | 264 | 115.2 MB |

The Opaque probe started at the lap phase (00:14:00) and the defaults probe did not, so they saw different views (33 701 triangles and 121 draws against 23 288 and 88): the gap between them is the views, not the cloud sea. The update was 2.93 ms (actors 1.22, director 1.55) and render 14.80 ms.

Where the time goes (median of the windows' p50, ms):

| Probe | update | of which actors | of which director | render |
|---|---|---|---|---|
| Before: defaults | 8.87 | 3.03 | 5.49 | 21.49 |
| **After: defaults** | **3.19** | **1.30** | **1.74** | **11.96** |
| Before: limits | 7.98 | 2.95 | 4.64 | 43.34 |
| **After: limits** | **3.03** | **1.23** | **1.64** | **16.37** |

- **Both targets are met:** 15.2 ms at the defaults (under the 19.6 ms ceiling; round 2 of the old layout was 14.1) and 19.3 ms at the limits, at 30 fps. Draws fell from 244 to 88 and from 624 to 110; the director from 5.5 to 1.7 ms; the actors' update from 3.0 to 1.3 ms (264 objects, not 684); 202 actor‑mailbox writes a frame.
- **30 fps, not 60.** Both probes ran at a steady 30.2 fps with 15–19 ms of CPU a frame, so the frame rate is now held by something other than the CPU (the GPU's fill, or the frame pacing once a frame misses 16.7 ms: the p95 is above it). The German village reaches 59.9 fps at 19.6 ms. 60 is the ideal and 30 the floor; making it 60 is not part of this cut.
- **Memory** rose 8 MB at the defaults (the merged meshes are geometry of their own), and stays under 156 MB.
- The coordinator marked the limits job `recovery-required` after it: the check succeeded, but restoring the Aquarium Dream another session had running failed (`cleanup-unverified`); the device was `ready` again for the next install.

**With the shipped engine (gompa12), at the lap phase.** The same probes rebuilt on the gompa12 APK below (its engine and this level alone), both started at the lap phase (00:49 and 00:54 Bangkok time), so they see the same views as each other:

| Probe (job) | CPU ms a frame (p95) | worst window p95 | median fps | triangles drawn | draws | update (director) | render | app PSS |
|---|---|---|---|---|---|---|---|---|
| Defaults (`J‑edc5ecc4618d`) | **15.18 (17.39)** | 17.9 | 30.2 | 23 927 | 88 | 3.08 (1.66) | 12.11 | 111.1 MB |
| Limits, Houses 24, Prayer wheels 500 (`J‑455d651433af`) | **21.90 (23.02)** | 23.8 | 30.0 | 51 410 | 143 | 2.94 (1.61) | 18.94 | 138.8 MB |

At the lap phase the limits see more of the village than in round 1 (51 410 triangles against 41 704), so 21.9 ms rather than 19.3; both stay at 30 fps, the floor, and under 156 MB. The defaults are under the 19.6 ms ceiling in both rounds.

**Install record (2026‑12‑04).** Bundle `c60368461` (`wflevels/clocks-cd.iff`, sha256 `0a44c316…`; only `monastery_village-standalone.iff` differs from `e50f2efba`'s), packed by `scripts/pack-clocks-bundle.py` in a sparse worktree at `25afdbd63`. APK `~/tmp/wf-apk-frozen/screensaver-clocks-release-gompa12-c60368461.apk`, sha256 `174aa732…`, 15.9 MB, `assets/cd.iff` equal to the bundle, native libraries built fresh (53 of 53 Gradle tasks executed). No newer pack existed (gompa11 was the last).

- **chromecast‑test‑01:** probes, then gompa12 (`J‑c09a9ac4834e`, ready); Clock saved and read back as `monastery_village`; Clocks Dream selected and enabled (the Aquarium Dream another session had selected was not restored by the coordinator after the first probes; Will wants Clocks, so it stays); stay‑on 0.
- **Tablet:** install `J‑08c564ec19cc` queued; the tablet is held for Will's personal use since 22:36, so it waits for him to release it.
- **Pixel:** not installed. It is offline (Wireless debugging not advertising); one `readd` failed with `device-not-found-on-network`. It needs Wireless debugging switched off and on, then `task chromecast:readd DEVICE=phone-pixel-8-pro` and the install.
- chromecast‑test‑02: deferred, as asked; earlier queued gompa11 install jobs for it and the Pixel were left alone.


## Fix: grazing yak off the terrace

Will, 2026‑12‑03: "a yak floating in the air on the edge of the town".

[![Before and after from the Journey at 10:01:32: HerdYak3 over the void, then on terrace H](2026-12-03-gompa-layout-and-paths/engine-herd-fix.png)](2026-12-03-gompa-layout-and-paths/engine-herd-fix.png)

**What.** `HerdYak3`, a grazing yak, stood at (−30, −25), where `top_z` is `None`: over the void just in front of terrace H (z 1.5). It now stands at **(−32.5, −20)** on terrace H, 3.5 m from the terrace's front edge and 3.0 m from the riser of terrace F behind it. The spot was found by a search with `layout.py`'s own functions (`top_z`, `pip`, `rect_poly`, `seg_dist`, `LANE_SEGS`, `SPURS`): clear of every house site, the byre, the lanes and their spurs, the flag poles, the other yaks (4 m), the walls and the stair. Of the 115 spots that passed, it is the one with the most ground all round that leaves `WHEELS` (and so `WALLS`, the wheel passes and the director) byte‑identical.

The new check below also caught `HerdYak2`: 2.05 m from the west end of terrace A, under the 2.5 m it asks for. It moved 0.8 m east to (−43.2, 9.0), with 2.85 m of ground all round, and `WHEELS` is still identical.

The same sweep found ten of the 44 boulders and shrubs (`DECOR`) with part of their footprint over a terrace edge. `_make_decor()` now drops a candidate unless the ground is there under its whole footprint (`on_ground`; rock rising behind a boulder is allowed). That leaves 41, all on the ground. The scatter's random sizes follow the order of the candidates, so 18 entries changed size or place. Prayer wheels, walls, houses and walkers are unchanged.

**Why the checks missed it.** Layout 2's checks covered what moves (every visible step of every route) and the house sites (check 4: not buried). Nothing checked the props that stand still. The grazing yaks appeared only as obstacles in the clearance checks (houses and wheels must not overlap them), and never against the ground.

**The new check.** Check 15, "Fixed props stand on ground", in `build_mockup.py`, and [`tests/test_monastery_props_on_ground.py`](../../tests/test_monastery_props_on_ground.py) in the normal suite. Every grazing yak must have `top_z` equal to its z and ground at no lower height for 2.5 m × its scale all round, with no rock rising into its body. Every flag pole must have ground for 0.5 m. Every house site and the byre must have ground under the whole footprint. The chorten, the stable yak, the herder's spot and the stalls must stand on the courtyard. Every boulder and shrub must have ground under its footprint, and every prayer wheel and wall must stand on its terrace. Step 8 below shows it failing on the old layout and passing on the fix.

**Deviation: the yak margin scales with the yak.** The brief asked for 2.5 m of ground round each yak. Applied as 2.5 m × scale, it gives 2.5 m for the full-size yaks and 1.75 m for `HerdYak4`, which is scale 0.7 and 2.05 m from the west end of terrace H. Taken literally, 2.5 m would have moved `HerdYak4` too, and terrace H has no free spot left for it: the house H24 and the lanes surround it, and `HerdYak3` now takes the open middle.

## The hour show: are the dial and dancers visible?

Will, 2026‑12‑03: "have we verified that the clock and dancers are visible (mostly closely)? last time the view was too far away AND obstructed by the prayer wheels", and "make sure that's a regression test".

**Before the fix, no, not for most of the dance.** The first engine frames (10:00:03 to :25 of the hour show and the solos at :15, :30 and :45) and the check, every 0.5 s, found this:

1. **0 to 14 s: the camera is in the stable, close on the stable yak's call.** The dancers come out of the hall door beside and behind the camera, big (20–44 % of picture height) but mostly out of frame. The dial is out of frame until 15.5 s.
2. **15 to 17 s: the one clear moment,** as the camera pulls back over the courtyard.
3. **From 17 s: the courtyard front's wheel rows hide them.** The camera eased down to the shipped front view, eye (7, −34, 12), 6 m *below* the courtyard (z 18). Every line to a dancer's chest, then head, passed through the courtyard front's outer and inner wheel rows (wheels 10–19 and 168–169, both in the default 108), and from 21.5 s through the courtyard's own edge. The dancers were 4–5 % of picture height by then: 94 blocked sightlines, 47 in each dance hour checked (10:00 and 12:00).
4. **The solos were fine:** at :30 the drummer and the cymbalist 8.7–12.4 %, at :45 the solo dancer 10.0–13.5 % and the dial 20–26 %.

**Will's decision, 2026‑12‑03: "raise the end of the pull-back above the courtyard front".** The hour show's pull-back now ends at **`SHOW_RAISED`: eye (7, −11, 22), looking at (7, 7, 22)**. That is 4 m above the courtyard and 10.6 m in front of its edge, on the dial's centre line. It holds there until the show is over, and then releases into the Journey as before (`HOLD_HOUR` 26 s, then the 8 s release).

- **How the path changed.** The push-in starts from the front view as before, so the hour call's shots are unchanged from −18 s to the start of the pull-back (`push` and `close` are untouched). While the camera is on the yak (push exactly 1, +2 to +8 s), the base it returns to eases from the front view to the raised view (`rb` in `timeline.py`), which no frame shows. The pull-back from the yak's close shot (+10 s, over 13.5 s) then lands on the raised view instead of dropping 8 m below the courtyard. The dolly's arc (`YAK_ARCH`) is kept: without it the camera passes 1.5 m from the drummer's head; with it no performer comes nearer than 3.6 m (at +3.1 s, in the unchanged push-in).
- **How the spot was chosen.** A grid search with the check's own sampler (`show_visibility`) over eye y −14 to −3, z 20.5 to 27.5, x 7 and 8.5, and look-at y 4 to 8, z 19 to 24. Every candidate cleared every sightline. The choice is the nearest one that keeps the smallest dancer at 8 % or more and the camera within the speed limit. The release from the raised view into the Journey is the fastest stretch: 4.87 m/s, against selftest's 5 m/s ceiling (4.96 m/s before). Nearer spots give bigger dancers but break the limit (y −10: 5.03 m/s); farther ones (y −14) drop the smallest dancer to 7.4 %.
- **What the check measures now** (every 0.5 s, hours 10 and 12 for 0–30 s and the solos, Prayer wheels 500, Houses 24): **0 blocked sightlines**. The smallest dancer is **8.3 %** (Dancer0) and the dial **22.2–61.2 %**. Drummer and cymbalist are 8.0 % at their farthest, set by the unchanged :30 shot. The dancers are in frame for more of the show than before (Dancer3 50 of 62 samples), but not during the yak's close shot (0–14 s), which is unchanged by design.
- **Clearance.** `build.sh` passes: yak head 1.80 m from the camera at its closest (1.52 m before), Journey 1.34 m minimum eye distance. The hour camera is now sampled from −12 s to +50 s, through the hold and the release; it used to stop at +24 s.

[![10:00:17, :20 and :25 at Prayer wheels 108: before (front view) and after (raised view)](2026-12-03-gompa-layout-and-paths/engine-show-before-after.png)](2026-12-03-gompa-layout-and-paths/engine-show-before-after.png)

**What the engine frames show.**

- **10:00:17:** the six dancers in their ring, the drummer and the yak, all large and unobstructed. The dial is above the frame for this second.
- **:20:** the dial large at the top, the last dancers going in at the door, the front wheel row along the bottom of the frame and not in front of anyone.
- **:25:** the raised view held; the dancers are inside.
- **:14:** while the camera arcs back from the yak it looks steeply down onto the courtyard (dancers and yak clear, seen from above). This is the kept `YAK_ARCH`.
- **Solos:** unchanged.

[![Hour show and solos at Prayer wheels 108 (default), Houses 14](2026-12-03-gompa-layout-and-paths/engine-show-wheels108.png)](2026-12-03-gompa-layout-and-paths/engine-show-wheels108.png)

[![Hour show and solos at Prayer wheels 0](2026-12-03-gompa-layout-and-paths/engine-show-wheels0.png)](2026-12-03-gompa-layout-and-paths/engine-show-wheels0.png)

[![Hour show and solos at Prayer wheels 500](2026-12-03-gompa-layout-and-paths/engine-show-wheels500.png)](2026-12-03-gompa-layout-and-paths/engine-show-wheels500.png)

[![Hour show and solos at Houses 24](2026-12-03-gompa-layout-and-paths/engine-show-houses24.png)](2026-12-03-gompa-layout-and-paths/engine-show-houses24.png)

**The regression test.** Check 16 in `build_mockup.py` and `test_the_show_keeps_the_dial_and_dancers_in_clear_sight` in [`tests/test_monastery_layout.py`](../../tests/test_monastery_layout.py) step through timeline's own show camera every 0.5 s: hours 10 and 12 for 0–30 s, and :30 and :45 for 0–12 s, with Prayer wheels 500 and Houses 24. Each step casts lines to the dial centre and to each performer's head and chest. The solids are the mockup's (rock, terraces, houses, hall, tower, parapets), plus every prayer wheel (drum and roof, 1.72 m, the kora's included) and the flag poles.

- **Thresholds** (`build_mockup.SHOW_MIN`) are raised to what the raised view achieves: dial 20 %, every dancer 8 %, drummer and cymbalist 7.5 %. The test also asserts they never fall below the plan's floor of 10 % and 5 % / 3 %.
- **No xfail.** The strict-xfail marker is gone; the test now passes.
- **Negative control.** `test_the_show_check_can_fail`: a synthetic wheel put on a clear line to the dial must be reported, and moving the camera 40 m back must break the size rule.

## The gate tower's crown: a dome

Will, 2026‑12‑03: "the top of the clock should be more like a dome, like the concept art, not a stack of 2 blocks".

[![The gate tower's top before (two gold blocks and a ball) and after (eave, drum, onion dome, spire): the :15 shot, the Still view by day and at 21:40, and the Still view enlarged](2026-12-03-gompa-layout-and-paths/engine-tower-top.png)](2026-12-03-gompa-layout-and-paths/engine-tower-top.png)

`town.tower_crown()` replaces the two gold boxes and the ball on the gate tower (`town.py`). The tower's footprint, its dark-red body and the dial are unchanged. From the tower's top (z 35.2) up:

| Part | Shape | Height (z) |
|---|---|---|
| Eave | an oblong gilded skirt 0.7 m beyond the walls (the old eave box was 0.6 m), sloping up to the drum. Its four corners turn up 0.35 m. A 0.3 m gilded fascia runs round its edge, the face the cameras below see; the soffit is dark red | edge 34.95–35.25, corners to 35.55, deck 35.95 |
| Drum | elliptical in plan to fit the oblong top: 3.0 × 2.2 m half-axes, 14 segments | 35.95–36.40 |
| Dome | a squat onion, a lathe of 7 rings × 14 segments. It swells to 1.11 × the drum at 1.0 m up, then closes smoothly to a point (radius factor per ring 1.10, 1.11, 1.01, 0.81, 0.54, 0.25, 0.06) | 36.40–38.70 |
| Spire | a slim cone (0.14 m to 0.04 m) with a 0.16 m ball | 38.70–39.30 |

- **Height.** The new top is 39.3, 0.4 m above the old finial's 38.9. In the Still view the spire's tip is 2.5 px inside the 720 px frame; the old finial was 9 px inside. A taller first try (top 39.8) put the tip outside the frame, so the dome was lowered.
- **Cost.** 360 triangles for the crown, against 88 for the old boxes and ball. The town goes from 90 368 to 90 640 triangles, all gold, one material.
- **Unchanged.** Sightlines and clearance are as before: mockup check 16 still passes (its solids are the mockup's own, which keep the old top), the yak head clearance is 1.80 m and the Journey 1.34 m. The dial is still 10.6 % in the Still view (selftest) and 11.7 % in check 12.
- **What the frames show.** In the :15 shot the crown reads as a gilded eave under a rounded golden dome. In the Still view, by day and at 21:40, it is a small golden dome on the tower; the spire is about 2 px wide at that distance.
- **The test.** [`tests/test_monastery_tower_crown.py`](../../tests/test_monastery_tower_crown.py) checks four things. The dome is rounded: at least 6 rings, swelling past the drum, then closing smoothly to a point. It keeps within the tower's footprint plus the eave and not below the eave's fascia. Its top is within −0.5 to +1.0 m of the old one. It stays in the Still view and costs 150–450 triangles.

    ```
    $ scripts/in-linux-container.sh bash -c 'cd /src && python3 -m pytest -q -p no:cacheprovider -rxX tests/test_monastery_tower_crown.py tests/test_monastery_props_on_ground.py tests/test_monastery_layout.py tests/test_monastery_village.py'
    ........................................................................ [ 91%]
    .......                                                                  [100%]
    79 passed in 752.18s (0:12:32)
    $ scripts/in-linux-container.sh python3 tests/verify_monastery_village_forth.py
    5599 frames; worst position 1.023 mm, rotation 7.01e-05 rev; 0 mismatches
    $ bash wflevels/monastery_village/build.sh          # the Blender container
    Yak head clearance: 1.80 m from the camera at its closest (hour 12, 1.2 s); near plane 1.0 m
    Journey clearance: 1.34 m minimum eye distance; 42642 near-plane samples clear
    Cloudgate Gompa: 683 actors, 90640 town triangles
    ```

## Verification

1. Build the mockup and run its checks: `python3 docs/plans/2026-12-03-gompa-layout-and-paths/build_mockup.py`. Expect fourteen PASS lines and exit 0.

    ```
    $ python3 docs/plans/2026-12-03-gompa-layout-and-paths/build_mockup.py   # in the Linux container, now reading wflevels/monastery_village/layout.py and paths.py
    PASS Every trip begins and ends out of sight (inside a door, the hall, the tunnel) or at a stall: 64 trips an hour at the default 14 houses, 248 across all 25 Houses values
    PASS Every visible step of every route stands on rock, a terrace, a stair, a floor or the bridge deck: 1171 samples
    PASS No visible route passes through a wall, a house, a boulder, a parapet or the rock
    PASS Every house stands clear of the ground above it: 24 houses and the byre (the shipped layout buries 4 of its 9: house 1 (100 % of it under ground rising 2.4 m), house 2 (14 % of it under ground rising 2.4 m), house 3 (100 % of it under ground rising 5.8 m), house 5 (100 % of it under ground rising 3.4 m))
    PASS All 24 house sites and the byre stand clear of each other, the stair, the steps, the walls, the boulders and shrubs, the flag poles, the grazing yaks and every prayer wheel
    PASS 500 prayer-wheel slots for the setting's 0–500, every one on the ground and clear of the steps, walls, boulders, poles, grazing yaks, the chorten and the other galleries; the default 108 is whole runs (the courtyard front row, the chorten ring, the west side of the kora)
    PASS No walker brushes a prayer wheel: the nearest drum is 0.15 m from a walker's side (Pack yak at (-15.9, -7.1, 8.0)), with all 500 wheels in place
    PASS No two walkers touch at any half second of the hour, at any Houses value 0–24: closest 0.16 m (CaravanYak0 and StableYak at 06:00.0 with 0 houses)
    PASS Every doorway and the well are deep enough to swallow the largest walker using them
    PASS Nobody crosses the courtyard or walks the kora during a show, and the stable is still during the hour show
    PASS Lanes, the kora, landings and floors are level (steepest 0.0 %); the spiral tunnel climbs at most 24 %, inside the 25 % a laden yak can walk
    PASS The dial is 11.7 % of picture height in the Still view (needs 10 %)
    PASS The Still view frames all 14 of the default 14 houses (the concept shows about nine): sites 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 18
    PASS Every Journey stop is at least 1.5 m from the rock and buildings: 1: 22.3 m, 2: 7.6 m, 3: 3.0 m, 4: 17.6 m, 5: 9.2 m, 6: 12.1 m, 7: 20.9 m
    layout-3d.html: 334 KB, 218 blocks and 437 prisms (layout 2), 179 (shipped), 225 path edges, 64 trips an hour
    $ echo $?
    0
    ```

    **PASS** (2026‑12‑03, after the move into the level: `layout-3d.html` and `checks.json` rebuilt byte-identical).

    Re-run 2026‑12‑03 after the raised show camera (16 checks since the herd fix and the show check):

    ```
    $ scripts/in-linux-container.sh bash -c 'cd /src && python3 docs/plans/2026-12-03-gompa-layout-and-paths/build_mockup.py; echo "exit $?"'
    PASS Every trip begins and ends out of sight (inside a door, the hall, the tunnel) or at a stall: 64 trips an hour at the default 14 houses, 248 across all 25 Houses values
    PASS Every visible step of every route stands on rock, a terrace, a stair, a floor or the bridge deck: 1171 samples
    PASS No visible route passes through a wall, a house, a boulder, a parapet or the rock
    PASS Every house stands clear of the ground above it: 24 houses and the byre (the shipped layout buries 4 of its 9: house 1 (100 % of it under ground rising 2.4 m), house 2 (14 % of it under ground rising 2.4 m), house 3 (100 % of it under ground rising 5.8 m), house 5 (100 % of it under ground rising 3.4 m))
    PASS All 24 house sites and the byre stand clear of each other, the stair, the steps, the walls, the boulders and shrubs, the flag poles, the grazing yaks and every prayer wheel
    PASS 500 prayer-wheel slots for the setting's 0–500, every one on the ground and clear of the steps, walls, boulders, poles, grazing yaks, the chorten and the other galleries; the default 108 is whole runs (the courtyard front row, the chorten ring, the west side of the kora)
    PASS No walker brushes a prayer wheel: the nearest drum is 0.15 m from a walker's side (Pack yak at (-15.9, -7.1, 8.0)), with all 500 wheels in place
    PASS No two walkers touch at any half second of the hour, at any Houses value 0–24: closest 0.16 m (CaravanYak0 and StableYak at 06:00.0 with 0 houses)
    PASS Every doorway and the well are deep enough to swallow the largest walker using them
    PASS Nobody crosses the courtyard or walks the kora during a show, and the stable is still during the hour show
    PASS Lanes, the kora, landings and floors are level (steepest 0.0 %); the spiral tunnel climbs at most 24 %, inside the 25 % a laden yak can walk
    PASS The dial is 11.7 % of picture height in the Still view (needs 10 %)
    PASS The Still view frames all 14 of the default 14 houses (the concept shows about nine): sites 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 18
    PASS Every Journey stop is at least 1.5 m from the rock and buildings: 1: 22.3 m, 2: 7.6 m, 3: 3.0 m, 4: 17.6 m, 5: 9.2 m, 6: 12.1 m, 7: 20.9 m
    PASS Fixed props stand on ground: all 5 grazing yaks (2.5 m x scale of ground all round), 3 flag poles (0.5 m) and 41 boulders and shrubs (their whole footprint)
    PASS The dial and the performers are in clear sight of the show cameras and large enough (dial ≥ 20 %, each dancer ≥ 8 % of picture height, drummer and cymbalist ≥ 7.5 %, every 0.5 s, Prayer wheels 500, Houses 24): sizes dial 22.2–61.2 %, Dancer0 8.3–35.9 %, Drummer 8.0–42.3 %, Dancer3 10.4–50.3 %; in frame dial 45/123, Dancer0 37/95, Dancer3 50/62
    layout-3d.html: 334 KB, 218 blocks and 434 prisms (layout 2), 179 (shipped), 225 path edges, 64 trips an hour
    exit 0
    ```

    **PASS** (2026‑12‑03): sixteen PASS lines, exit 0.

2. Regenerate the PNGs from the live page: `python3 docs/plans/2026-12-03-gompa-layout-and-paths/capture.py`. Expect no page errors and every PNG under 512 KB.

    **Not re-run**: the page the PNGs were taken from is byte-identical to the one the level's `layout.py` now builds (`cmp` of `layout-3d.html` and `checks.json` before and after the move: identical), so the mockup PNGs still show it.

3. After phase C: `python3 -m pytest tests/test_monastery_layout.py -q`. All pass, including the no-scaling guard at Houses 0, 1, 14 and 24 and the wheel guard.

    ```
    $ python3 -m pytest -q -p no:cacheprovider -s tests/test_monastery_layout.py
    ..houses 0: worst 20.44 mm, 0 portal-instant differences
    .houses 1: worst 20.44 mm, 0 portal-instant differences
    .houses 14: worst 20.44 mm, 0 portal-instant differences
    .houses 24: worst 20.44 mm, 0 portal-instant differences
    .........
    $ python3 -m pytest -q -p no:cacheprovider tests/test_monastery_layout.py tests/test_monastery_village.py tests/test_monastery_yaks.py tests/test_monastery_yak_coats.py tests/test_yak_gait_study.py tests/test_clock_dependencies.py tests/test_clockexpr_tables.py
    ...............................................................          [100%]
    63 passed in 683.15s (0:11:23)
    $ python3 tests/verify_monastery_village_forth.py
    5599 frames; worst position 1.023 mm, rotation 7.01e-05 rev; 0 mismatches
    $ python3 tests/forth_dict_usage.py
    dictionary: 2060 bytes before the director, 76150 after; director 74090 bytes; 54922 of 131072 left
    $ python3 -c "import timeline as tl; tl.selftest()"     # in wflevels/monastery_village
    timeline selftest: OK (closest dancers 2.40 m; dial 10.6 % of picture height; camera moves at most 4.96 m/s; planted hooves slide at most 0.0000 mm/s (stable yak), 5.2072 mm/s (caravan); the stable yak walks out in 8.0 s at 0.40 m/s, peak 0.60 m/s, shortest swing 0.38 s, and back in 6.5 s, shortest swing 0.31 s)
    ```

    **PASS**. `test_monastery_layout.py` runs the fourteen checks on `layout.py`, the director against `paths.py`'s timetable at Houses 0, 1, 14 and 24 (the 20 mm worst is on the bridge, kept as its chord), the no-scaling guard at the same four counts by day and night, the daylight rule, the wheel guard (a wheel off a whole turn only within reach of a visible villager in the last 3.5 s), the settings cells and the Still view.

4. After phase B: render the Still view on PC with `wflevels/monastery_village/capture.py` and compare it with the layout 2 panel of `compare-concept.png`.

    ```
    $ bash wflevels/monastery_village/build.sh          # the Blender container
    Yak head clearance: 1.52 m from the camera at its closest (hour 12, 12.0 s); near plane 1.0 m
    Journey clearance: 1.34 m minimum eye distance; 33282 near-plane samples clear
    Cloudgate Gompa: 683 actors, 90416 town triangles
    $ xvfb-run python3 wflevels/monastery_village/capture.py /build/gompa-l2/still 10:02:45 21:40:00 --still --engine /build/wf-game/src/engine/wf_game
    /build/gompa-l2/still/10-02-45-still.png
    /build/gompa-l2/still/21-40-00-still.png
    ```

    **PASS** by eye: [engine-still.png](2026-12-03-gompa-layout-and-paths/engine-still.png) frames the village to the lower left, the stair, the pillar with the waterfall, the gatehouse and the bridge on the right, as the layout 2 panel of `compare-concept.png` does.

5. After phase D: on PC, open the Level Settings form and, while the level runs, set Houses to 0, 1, 14 and 24 and count the visible houses; set Prayer wheels to 0, 108, 250 and 500 and count the wheels in the kora view; switch Cloud sea both ways. Check that no house or wheel moves, that every door and light follows its house, and that a wheel turns once as the villager passes it.

    ```
    $ xvfb-run python3 wflevels/monastery_village/capture.py ... --set Houses=0 | 24, --set "Prayer wheels=0" | 500, --set "Cloud sea=1"
    /build/gompa-l2/houses0/10-02-45-still.png
    /build/gompa-l2/houses24/10-02-45-still.png
    /build/gompa-l2/houses24/21-40-00-still.png
    /build/gompa-l2/wheels0/10-02-46.png
    /build/gompa-l2/wheels500/10-02-46.png
    /build/gompa-l2/opaque/10-02-45-still.png
    /build/gompa-l2/opaque/10-04-22.png
    CAPTURES-DONE
    ```

    **PASS, with two gaps.** The frames ([houses](2026-12-03-gompa-layout-and-paths/engine-houses.png), [wheels](2026-12-03-gompa-layout-and-paths/engine-wheels.png), [cloud](2026-12-03-gompa-layout-and-paths/engine-cloud.png)) show whole houses and wheels added in place and both cloud seas; the counts, the doors and lights following their houses and the wheel turning once per pass are checked in step 3 (`test_settings_switch_whole_sites_and_nothing_moves`, `test_prayer_wheels_turn_only_as_a_person_passes`) and in the VM at Houses 0, 1, 7, 14, 24 and Prayer wheels 0, 37, 108, 250, 500. Gaps: each value was set at launch (`--property`), not changed through the form while the level ran, and Prayer wheels 250 was not captured as a frame.

6. After phase E: profile cast1 at Houses 24, Prayer wheels 500, Cloud sea Translucent, and at the defaults. Record the fps; 30 is the floor.

    ```
    $ task chromecast:check DEVICE=chromecast-test-01 APP=clocks DURATION=100   # after installing each probe; summarize.py over the run's wf.log windows
    J-8317c69e0261: completed {"error": null, "health": "ready"}
    defaults: windows 21 (+1 dropped); p50 30.37 ms (p95 31.50); worst window p95 35.6; frames/5 s 140-159 (median 145 = 29.0 fps); triangles median 34024, draws median 244; PSS 111.3 MB
    J-e27cd311d171: completed {"error": null, "health": "ready"}
    limits: windows 22 (+1 dropped); p50 51.39 ms (p95 55.98); worst window p95 62.0; frames/5 s 82-91 (median 88 = 17.6 fps); triangles median 42625, draws median 624; PSS 127.0 MB
    J-ece5e709494f: completed {"error": null, "health": "ready"}
    opaque: windows 22 (+1 dropped); p50 29.55 ms (p95 31.23); worst window p95 34.8; frames/5 s 141-162 (median 147 = 29.4 fps); triangles median 31846, draws median 235; PSS 109.0 MB
    ```

    **FAIL** (2026‑12‑03). The defaults run at 29.0 fps (30.4 ms CPU, ceiling 19.6 ms), the limits at 17.6 fps, under the 30 floor. See [Cost on cast1 (layout 2)](#cost-on-cast1-layout-2).

    **Re-run on layout 3, 2026‑12‑17** (Houses 24 and Cloud sea Translucent set in the TV form; Prayer wheels is now On/Off and was On; the installed Clocks app, not reinstalled, its hash not recorded; one launch, about 15:00 local, so day lighting):

    ```
    $ task chromecast:submit DEVICE=chromecast-test-01 APP=clocks WORKFLOW=check RECIPE=h24.json   # J-70b8a7680b1b
    on-screen frame counter in seven captures, 12 to 57 s after Apply, every 7.5 s:
    28.8 28.7 26.7 26.1 27.9 30.2 27.9   (median 27.9)
    ```

    **FAIL** against the 30 fps floor. These are counter readings, not presented-frame timing, and cover only the first minute of the Journey. The job ended early (a recipe error), and there is no 14-house run to compare. [Captures](2026-12-03-gompa-layout-and-paths/houses-24-cast1-2026-12-17.png).

7. After phase E: pack, check that no newer pack APK exists, install, and confirm the level on cast1 and the tablet.

    ```
    $ scripts/in-linux-container.sh bash -c 'python3 scripts/pack-clocks-bundle.py'   # sparse worktree at 58a916262
      L16: 5988352 bytes at sector 15384 (monastery_village-standalone.iff)
      MENU: 431 bytes at sector 19831 ("WF Clocks", 18 entries)
    $ sha256sum wflevels/clocks-cd.iff
    434c14db4311c2f6971ee414b76aed5c09e8cfecf893946fe72c2ece48d94bfb  wflevels/clocks-cd.iff   # L16 byte-identical to 18fca127c's level; pushed as e50f2efba
    $ ./gradlew :screensaver:assembleClocksRelease --offline
    BUILD SUCCESSFUL in 24m 59s
    53 actionable tasks: 53 executed
    $ unzip -p screensaver-clocks-release-gompa11-e50f2efba.apk assets/cd.iff | sha256sum
    434c14db4311c2f6971ee414b76aed5c09e8cfecf893946fe72c2ece48d94bfb  -
    $ task chromecast:screensaver:install DEVICE=chromecast-test-01 APK=…gompa11-e50f2efba.apk
    J-9342c52fe167: completed {"error": null, "health": "ready"}
    $ task chromecast:screensaver:setting DEVICE=chromecast-test-01 SETTING_ID=clock VALUE=monastery_village; task chromecast:screensaver:list DEVICE=chromecast-test-01
      "selected_component": "org.worldfoundry.game.clocks/org.worldfoundry.screensaver.ClocksDreamService",
      "stay_on_while_plugged_in": 0,
                "value": "monastery_village",
    $ task chromecast:readd DEVICE=tablet-lenovo-tab-p11-pro-19a57145
    J-b6e1b9ca87a6: failed: device-not-found-on-network
    $ task chromecast:readd DEVICE=phone-pixel-8-pro
    J-065691205b2e: failed: device-not-found-on-network
    ```

    **FAIL, partly.** No newer pack existed (all three devices had gompa10). cast1 has gompa11 and the level loads and runs there (684 objects, no FatalError, frame above). The tablet and the Pixel lost their transport during the install and need Will (Wireless debugging); the tablet capture and the Level Settings check on the tablet were not run.


8. Fixed props stand on ground: `python3 -m pytest -q tests/test_monastery_props_on_ground.py` fails on the layout before the fix and passes after it, and the mockup's check 15 passes.

    ```
    $ scripts/in-linux-container.sh python3 -m pytest /src/tests/test_monastery_props_on_ground.py -q -p no:cacheprovider --tb=line   # layout.py as on origin (HerdYak3 at (-30, -25))
    /src/tests/test_monastery_props_on_ground.py:57: AssertionError: HerdYak2 at (-44.0, 9.0, 11.0): edge or void within 2.50 m at (-46.03, 9.54, None)
    /src/tests/test_monastery_props_on_ground.py:55: AssertionError: HerdYak3 at (-30.0, -25.0) has z 1.5, ground None
    /src/tests/test_monastery_props_on_ground.py:99: AssertionError: [('boulder', -45.38, -17.8, 1.5), ('boulder', -29.05, -20.24, 1.5), ('boulder', -29.69, -16.06, 1.5), ('boulder', -0.45, -9.5, 5.5), ('shrub', -25.92, -26.47, 0.5), ('shrub', -45.6, -13.33, 4.0), ...]
    FAILED tests/test_monastery_props_on_ground.py::test_grazing_yak_stands_on_its_terrace[HerdYak2]
    FAILED tests/test_monastery_props_on_ground.py::test_grazing_yak_stands_on_its_terrace[HerdYak3]
    FAILED tests/test_monastery_props_on_ground.py::test_boulders_and_shrubs_do_not_hang_over_an_edge
    3 failed, 38 passed in 10.47s
    $ scripts/in-linux-container.sh python3 -m pytest /src/tests/test_monastery_props_on_ground.py -q -p no:cacheprovider   # after the fix
    .........................................                                [100%]
    41 passed in 10.70s
    $ scripts/in-linux-container.sh bash -c 'cd /src && python3 docs/plans/2026-12-03-gompa-layout-and-paths/build_mockup.py'
    PASS Fixed props stand on ground: all 5 grazing yaks (2.5 m x scale of ground all round), 3 flag poles (0.5 m) and 41 boulders and shrubs (their whole footprint)
    ```

    **PASS** (2026‑12‑03). Checks 1–14 print the same text as in step 1, so the move left every route, house and wheel check unchanged. The level was rebuilt with `build.sh` ("Cloudgate Gompa: 683 actors, 90368 town triangles"). The suite, the forth verifier and the selftest:

    ```
    $ scripts/in-linux-container.sh bash -c 'cd /src && python3 -m pytest -q -p no:cacheprovider -rxX tests/test_monastery_props_on_ground.py tests/test_monastery_layout.py tests/test_monastery_village.py'
    ..........................................x............................. [ 96%]
    ...                                                                      [100%]
    =========================== short test summary info ============================
    XFAIL tests/test_monastery_layout.py::test_the_show_keeps_the_dial_and_dancers_in_clear_sight - 2026-12-03: from +17 s of the hour show the camera eases back down to the front view (eye z 12, 6 m below the courtyard), and the courtyard front's two wheel rows, then the courtyard edge, hide the dancers; the fix (camera or wheel rows) is Will's call. strict: this test fails the suite once it passes, so remove the marker with the fix
    74 passed, 1 xfailed in 354.47s (0:05:54)
    $ scripts/in-linux-container.sh python3 tests/verify_monastery_village_forth.py
    5599 frames; worst position 1.023 mm, rotation 7.01e-05 rev; 0 mismatches
    $ scripts/in-linux-container.sh bash -c 'cd /src/wflevels/monastery_village && python3 -c "import timeline as tl; tl.selftest()"'
    timeline selftest: OK (closest dancers 2.40 m; dial 10.6 % of picture height; camera moves at most 4.96 m/s; planted hooves slide at most 0.0000 mm/s (stable yak), 5.2072 mm/s (caravan); the stable yak walks out in 8.0 s at 0.40 m/s, peak 0.60 m/s, shortest swing 0.38 s, and back in 6.5 s, shortest swing 0.31 s)
    ```

9. The dial and the dancers in clear sight of the hour-show and solo cameras, and large enough: the mockup's check 16 and `test_the_show_keeps_the_dial_and_dancers_in_clear_sight` (see [The hour show](#the-hour-show-are-the-dial-and-dancers-visible)).

    ```
    $ scripts/in-linux-container.sh bash -c 'cd /src && python3 docs/plans/2026-12-03-gompa-layout-and-paths/build_mockup.py; echo "exit $?"'
    PASS ... (checks 1-15 as above)
    FAIL The dial and the performers are in clear sight of the show cameras and large enough (dial ≥ 10 %, each dancer ≥ 5 % at its closest and ≥ 3 % at its farthest, every 0.5 s, Prayer wheels 500, Houses 24): sizes dial 10.7–51.9 %, Dancer0 4.1–35.9 %, Drummer 4.0–58.1 %, Dancer3 5.6–70.9 %; in frame dial 61/123, Dancer0 43/95, Dancer3 44/62; 94 sightlines blocked: the prayer wheels of the courtyard front, inner row 4× (the hour show at 10:00 +17.0–18.0 s, the hour show at 12:00 +17.0–18.0 s); the prayer wheels of the courtyard front, outer row 84× (the hour show at 10:00 +17.5–21.5 s, the hour show at 12:00 +17.5–21.5 s); the rock or a building [-2.0, -0.6, -15.0, 24.0, 22.0, 18.0] 6× (the hour show at 10:00 +21.5–22.0 s, the hour show at 12:00 +21.5–22.0 s)
    layout-3d.html: 335 KB, 218 blocks and 434 prisms (layout 2), 179 (shipped), 225 path edges, 64 trips an hour
    exit 1
    $ scripts/in-linux-container.sh bash -c 'cd /src && python3 -m pytest -q -p no:cacheprovider -rxX tests/test_monastery_layout.py -k "fifteen or show"'
    .x.                                                                      [100%]
    =========================== short test summary info ============================
    XFAIL tests/test_monastery_layout.py::test_the_show_keeps_the_dial_and_dancers_in_clear_sight - 2026-12-03: from +17 s of the hour show the camera eases back down to the front view (eye z 12, 6 m below the courtyard), and the courtyard front's two wheel rows, then the courtyard edge, hide the dancers; the fix (camera or wheel rows) is Will's call. strict: this test fails the suite once it passes, so remove the marker with the fix
    2 passed, 13 deselected, 1 xfailed in 54.33s
    ```

    ~~**FAIL** (2026‑12‑03), recorded as a strict xfail.~~ Superseded by the re-run below. The negative control (`test_the_show_check_can_fail`) passes, so the check can fail. The sizes pass. The sightlines fail from +17 s of each dance hour: the courtyard front's two wheel rows, then the courtyard edge, stand between the front view and the dancers. Step 1's `build_mockup.py` therefore exits 1 until the camera or the wheel rows change, which is Will's decision. Engine frames: [Prayer wheels 108](2026-12-03-gompa-layout-and-paths/engine-show-wheels108.png), [0](2026-12-03-gompa-layout-and-paths/engine-show-wheels0.png), [500](2026-12-03-gompa-layout-and-paths/engine-show-wheels500.png), [Houses 24](2026-12-03-gompa-layout-and-paths/engine-show-houses24.png).

    Re-run 2026‑12‑03 after Will's decision (the pull-back ends at `SHOW_RAISED`), with the xfail marker removed:

    ```
    $ scripts/in-linux-container.sh bash -c 'cd /src && python3 docs/plans/2026-12-03-gompa-layout-and-paths/build_mockup.py; echo "exit $?"'
    PASS ... (checks 1-15 as in step 1)
    PASS The dial and the performers are in clear sight of the show cameras and large enough (dial ≥ 20 %, each dancer ≥ 8 % of picture height, drummer and cymbalist ≥ 7.5 %, every 0.5 s, Prayer wheels 500, Houses 24): sizes dial 22.2–61.2 %, Dancer0 8.3–35.9 %, Drummer 8.0–42.3 %, Dancer3 10.4–50.3 %; in frame dial 45/123, Dancer0 37/95, Dancer3 50/62
    exit 0
    $ scripts/in-linux-container.sh bash -c 'cd /src && python3 -m pytest -q -p no:cacheprovider -rxX tests/test_monastery_layout.py -k "fifteen or show"'
    ...                                                                      [100%]
    3 passed, 13 deselected in 103.90s (0:01:43)
    $ scripts/in-linux-container.sh bash -c 'cd /src && python3 -m pytest -q -p no:cacheprovider -rxX tests/test_monastery_props_on_ground.py tests/test_monastery_layout.py tests/test_monastery_village.py'
    ........................................................................ [ 96%]
    ...                                                                      [100%]
    75 passed in 449.10s (0:07:29)
    $ scripts/in-linux-container.sh python3 tests/verify_monastery_village_forth.py
    5599 frames; worst position 1.023 mm, rotation 7.01e-05 rev; 0 mismatches
    $ scripts/in-linux-container.sh python3 tests/forth_dict_usage.py
    dictionary: 2060 bytes before the director, 76284 after; director 74224 bytes; 54788 of 131072 left
    $ bash wflevels/monastery_village/build.sh          # the Blender container
    Yak head clearance: 1.80 m from the camera at its closest (hour 12, 1.2 s); near plane 1.0 m
    Journey clearance: 1.34 m minimum eye distance; 42642 near-plane samples clear
    Cloudgate Gompa: 683 actors, 90368 town triangles
    $ scripts/in-linux-container.sh bash -c 'cd /src/wflevels/monastery_village && python3 -c "import timeline as tl; tl.selftest()"'
    timeline selftest: OK (closest dancers 2.40 m; dial 10.6 % of picture height; camera moves at most 4.87 m/s; planted hooves slide at most 0.0000 mm/s (stable yak), 5.2072 mm/s (caravan); the stable yak walks out in 8.0 s at 0.40 m/s, peak 0.60 m/s, shortest swing 0.38 s, and back in 6.5 s, shortest swing 0.31 s)
    ```

    **PASS** (2026‑12‑03). 0 blocked sightlines. The smallest dancer is 8.3 % of picture height and the dial 22.2 %, against the raised thresholds (dial 20 %, dancer 8 %, musicians 7.5 %). The director grew by 134 bytes (74 090 to 74 224). The camera's top speed fell from 4.96 to 4.87 m/s. Engine frames: [before and after](2026-12-03-gompa-layout-and-paths/engine-show-before-after.png), [Prayer wheels 108](2026-12-03-gompa-layout-and-paths/engine-show-wheels108.png), [0](2026-12-03-gompa-layout-and-paths/engine-show-wheels0.png), [500](2026-12-03-gompa-layout-and-paths/engine-show-wheels500.png), [Houses 24](2026-12-03-gompa-layout-and-paths/engine-show-houses24.png).

## Why the director is 74 KB

*Since the [cost cut](#cost-cut) the wheels' 308 pass terms (20.4 KB) are gone: the passes are tables (4.4 KB) read by the turning drums, with a 7.5 KB array of slot positions; the director is 80 237 bytes, 48 775 left in the verifier's VM.*

Will, 2026‑12‑03: "why so much? detail that in the plan." The director is the one zForth programme that moves every actor each frame. zForth has no compression and no loops the compiler can fold, so its size follows from what is written in it: **every number is a 5 byte literal** (one opcode, one 32-bit float) and every operation is 1 or 2 bytes. Layout 2 adds three things made of numbers, and takes one away.

The director compiles to **74 099 bytes** (72.4 KiB; 124 KB as text) of the dictionary's **131 072 bytes** (128 KiB): 57 % of it. The shipped director took 48 314 bytes (47.2 KiB), so layout 2 adds 25 785 bytes. Measured by [`tests/forth_dict_breakdown.py`](../../tests/forth_dict_breakdown.py), which loads the director a piece at a time and reads `here` after each (it agrees with `tests/forth_dict_usage.py` to 9 bytes; that tool's baseline includes `mg!`). The same probe on the shipped director (`b9dfe26ea`) gives the "shipped" column.

![Bytes of dictionary by part, shipped against layout 2](2026-12-03-gompa-layout-and-paths/dict-by-group.png)

| Part | Shipped | Layout 2 | Change | What it is |
| --- | ---: | ---: | ---: | --- |
| Route tables | 0 | 14 665 | +14 665 | 28 tables, 607 rows, 2 849 numbers at 5 bytes, plus the 84-number index |
| Villagers and prayer wheels | 7 521 | 25 233 | +17 712 | villagers 4 857; wheels 20 376 (208 wheels, 308 pass terms) |
| Caravan, herder, pack yak | 19 027 | 8 474 | −10 553 | their routes moved out of the code into the tables |
| Weather and scenery | 3 384 | 6 216 | +2 832 | waterfall, water wheel, plumes, moved to the crag, and snow |
| Dancers, stable yak, clouds | 6 502 | 6 683 | +181 | the same |
| Camera, cuts, visibility cells | 11 573 | 12 225 | +652 | the same, with the Houses and Prayer wheels cells |
| Helpers and `mg-tick` | 307 | 603 | +296 | the table lookup words (`mg-row`, `mg-seg`, `mg-lerp`) |
| **Total** | **48 314** | **74 099** | **+25 785** | |

```mermaid
pie showData title "Layout 2's 74 099 bytes by part"
    "Villagers and prayer wheels" : 25233
    "Route tables" : 14665
    "Camera, cuts, cells" : 12225
    "Caravan, herder, pack yak" : 8474
    "Dancers, stable yak, clouds" : 6683
    "Weather and scenery" : 6216
    "Helpers" : 603
```

### Where the new bytes come from

1. **The route tables, 14.7 KB.** A walker is a distance along a route, and the route is a table of rows (distance, x, y, z, heading), looked up with `tseg` and `tval`. The tables hold the caravan's, the pack yak's, the herder's and the villagers' routes, each as route rows plus a (time, distance) table: 28 tables, 607 rows. A route row (distance, x, y, z, heading) costs 25 bytes, and a time row 10 bytes. The first attempt wrote each route as an `ite` chain in the code at about 75 bytes a vertex per axis, which would have overrun the dictionary. This is the cheapest way found to hold the real paths; it is why the caravan's code fell by 10.6 KB while the tables grew by 14.7 KB.
2. **The prayer wheels, 20.4 KB, the biggest single cost.** A wheel turns once each time a villager passes within 1 m. Each wheel's angle is the sum, over every pass it gets, of a term the compiler writes out in full, so its size is the number of passes times the size of a term:

```mermaid
flowchart LR
    A["a villager passes<br/>within 1 m of a wheel"] --> B["term = ite(house site in set,<br/>smoothstep((time since the stair foot<br/>- moment of the pass) / 3.5 s), 0)"]
    B --> C["sum of the villager's terms<br/>x gate (the trip set out)"]
    C --> D["sum over Villager0 and Villager1"]
    D --> E["write the wheel's turn:<br/>-total, once round per pass"]
```

   The membership test `ite(house site in set, ...)` costs two compares for each run of house sites in the set, each compare a variable read and a 5 byte literal, and the smoothstep adds three more literals, so a term is about 66 bytes (20 376 bytes for 308 terms). The 208 wheels that any trip can reach are written whatever the Prayer wheels setting says: the setting only chooses which wheel actors are visible, and the other 292 are never written. Cutting the default from 108 would not make the director smaller.
3. **Weather and scenery, +2.8 KB.** The waterfall and water wheel moved to the crag and the summit plume to the far pinnacle, so their positions are new literals. I did not trace the rest of this increase; it is small beside the other two.

What did not change is the camera, the cuts and the visibility cells (12.2 KB, 16 %), the dancers and the stable yak.

![The director in program order, tables and wheels highlighted](2026-12-03-gompa-layout-and-paths/dict-by-piece.png)

### What it leaves

![The 128 KiB dictionary: bootstrap, director and what is left](2026-12-03-gompa-layout-and-paths/dict-budget.png)

The verifier's VM has 54 922 bytes left (53.6 KiB). The engine fills part of that before the director loads: `scripting_zforth.cc` defines every `INDEXOF_*` constant as a word and loads its own bootstrap, and I could not measure that share here. The real engine did load this director: the Release `wf_game` frames above (`engine-wheels.png`, `engine-houses.png`) were rendered by it, so the director fits with the engine's own words in the same dictionary. What is unknown is how much room is left, and so how many more routes or wheels can be added.

| Option | Saves | Costs | Verdict |
| --- | ---: | --- | --- |
| Leave it | 0 | nothing | **Take this now.** It fits in the real engine; the margin is unmeasured. |
| Put the wheel passes in a table (row: wheel, house set, moment) and loop over them | about 11 KB (an estimate: 308 terms at about 30 instead of 66 bytes) | script time: 308 table reads a frame instead of 308 inline terms; a new clockexpr loop | Only if the measured room is under about 20 KiB or a later level needs the space. |
| Raise `ZF_DICT_SIZE` in `engine/stubs/zfconf.h` | adds room | RAM on every level, a rebuild of every host | No: a last resort. |

**To measure the room**, log `here` once after the director finishes loading, in `scripting_zforth.cc` (a diagnostic line, no change in behaviour). That is an engine change, so it is left for Will to ask for; the tablet run in Verification 5 shows only whether the director loads.

## Risks and open questions

- ~~**Five hundred wheel actors on cast1.** Not measured. Resting wheels cost only draw calls, but 500 of them may still be too many; the fallbacks are in [Prayer wheels](#prayer-wheels-and-the-prayer-wheels-setting), and the measured limit becomes the range if needed.~~ Measured (51.4 ms at the limits) and cut: see [Cost cut](#cost-cut).
- **Translucent cloud cost.** Two full-screen translucent layers add overdraw on cast1, and they must sort correctly with the cloud puffs. The opaque exception may have been made for one of these reasons; none is recorded, so measure both settings.
- **Twenty-four houses on cast1.** Not measured with 24 houses. If they cost too much, ship the tested limit rather than silently showing fewer houses.
- **Tight places.** The closest walkers come in the hour is 0.16 m (caravan yak 1 and the stable yak), and the nearest wheel to a walker is 0.15 m (the pack yak on lane C). Both pass, but the engine's yak meshes are larger than the mockup's boxes, so re-measure after phase C.
- **The painting is not a camera.** The fit leaves a 5 % residual. Where the two disagree, the layout follows the geometry the walkers need, not the painting.
- **The bridge view** cannot face the dial (see Cameras).
- **The dictionary margin.** The director takes 57 % of zForth's 128 KiB, and the engine's own constants take an unmeasured share of the rest ([Why the director is 74 KB](#why-the-director-is-74-kb)). It loads in the real engine; a new route, wheel or house set may not. Measure the room before adding to it.

## Files

All in [`2026-12-03-gompa-layout-and-paths/`](2026-12-03-gompa-layout-and-paths/): `layout-3d.html` (live mockup) and `layout-3d.png`, `newlayout.py`, `build_mockup.py`, `gompa3d.js`, `layout-3d.template.html`, `capture.py`, `checks.json`, `dict_charts.py` with its three `dict-*.png` charts (the dictionary breakdown), and the PNGs above.
