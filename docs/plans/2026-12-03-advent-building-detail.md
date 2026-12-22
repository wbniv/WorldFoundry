# Advent 24 Buildings: modelled detail, fitted bodies and real geometry

**TODO:** "Advent building detail: modelled geometry, fitted bodies" (T4), in [`TODO.md`](../../TODO.md). Parent plan: [Advent 24 Buildings](2026-12-01-advent-24-buildings.md).

**Will, 2026‑12‑03:** "textures look really good, but models are too basic. increase the number of polygons used. some things need to be turned into 3d themselves (eg, awning on day 10, tudor house, perhaps all the windows in general? not sure. don't make them exagerated. same also applies to the building frames themselves. they're PERFECTLY square). also day 14 japanese temple needs more detail and refinement in the model. it's completely flat yet there should be many curved parts at the ends. also, the building for day 24 doesn't fit correctly. house 3's roof is bizaree. the box is the wrong shape and there's a texture for the roof already (not used), then something supposed to resemble the steep roof was placed on top. you have the texture already; just fix the geometry."

## Where it stands

**2026‑12‑16.** Most of the plan is built and has been on the devices since 2026‑12‑05. This table is the summary; the long Status paragraph below is the history.

| Phase | Built | Open |
|---|---|---|
| 0 Measure | The triangle cost on cast1, the 38 000 cap, the tracers (`trace_outline.py`, `trace_windows.py`) | Nothing |
| 1 Fitted fronts | 19 doors: 1, 2, 3, 4, 6 to 15, 17, 19, 21, 22 and 24 (`fronts.KINDS`) | 16 and 18 (timber houses) and 5, 20 and 23 (round towers) keep plain bodies: 19 + 5 = 24, none is missing. Q5 (day 9 as a gatehouse) has no answer from Will |
| 2 Window relief | Frame, reveal and sill on the 21 buildings that are not round | Nothing |
| 3 Landmarks | Day 10 awning, day 14 curved roofs and skirts, day 7 hood, dormers and beams; Will approved days 3, 7, 10, 14 and 24 on 2026‑12‑04 | Nothing |
| 4 Frames not square | The yaw (at most 0.8°) and the plinth; **since 2026‑12‑16 also the bevels, the batter and the ridge sag** (`fronts.Soft`), always on | Nothing. The bevel and the batter had been left out on purpose, because the painting is flat over the full width and would have floated at a bevelled corner; it is now folded round the corner |
| 5 Finish | The Building detail checkbox, its distance level of detail, tests, releases, verification steps 1 to 4 ([record](#verification)) | Nothing. Step 5 passed on the Pixel; the tablet check was dropped 2026‑12‑19 (same APK, same step) |
| 6 Side walls (added 2026‑12‑16) | Windows, bands and quoins of the front carried round the corner on all 24, in [`sides.py`](../../wflevels/advent_24_buildings/sides.py), behind Building detail ([what each costs](#side-walls-what-each-building-got)) | Nothing |

**Triangles:** 37 974 of 38 000 in the app level (`actor-map.json`) since the [painted roof tops](#painted-roof-tops-days-5-9-14-and-23-20261217), so **26 are left**: anything more has to be paid for by taking something away. It was 37 774 on 2026‑12‑16 and 35 882 before this work. With Building detail off it draws 27 079 of them (27 295 on 2026‑12‑16, 27 085 before this work); the rest stay in memory, so the cap counts them either way.

### Finishing it

1. **Point 5, always on.** The painting is trimmed and folded, not floated: the front plane ends where the bevel starts, and the bevel face carries the strip of the painting that belongs there, at the same scale. The batter leans the wall back and trims the side of the painting by the same amount, so every painted point keeps its x and z. One function in `fronts.py` gives the softened outline at any height, and the body, the painting, the frames, the plinth, the niche and the side textures all take it from there. *Rejected:* squeezing the painting into the narrower top, which moves painted windows out of their modelled frames.
2. **Side walls, behind Building detail.** The cornice, the string courses and the plinth of the front go round the corner as modelled bands in the colour the art has there. Windows on the side walls are the front's own painted windows, on a small pane with a modelled frame and sill, at the height of the front's rows; they light up with the front. *Rejected:* covering the whole side wall with a strip of the painting. It is cheaper, but it would hide the wood and plaster side textures, whose checkboxes Will uses. (The nine houses whose sides had one plain colour and no texture do get whole bays of the painting: there was nothing to hide.)
3. **Where the triangles go.** The automatic orbit swings 30° each way and the remote 40°, from 58 m. A building left of the middle shows its right side, and the other way round; the four middle columns show both. So each building gets windows on the sides this camera sees, and bands only on the others. Faces that point straight back are never seen by any camera of the level and are dropped to pay for it.
4. A fresh sweep of all 24 beside their art, then the verification steps.

### Side walls: what each building got

Two kinds, by what the side had before. **Bays:** the nine houses with plain-coloured sides (3, 7, 9, 10, 11, 14, 16, 17, 21) get upright strips of their own front, at its scale, with the windows in them. **Panels:** the twelve with a wood or plaster side texture (1, 2, 4, 6, 8, 12, 13, 15, 18, 19, 22, 24) keep it, and get the front's windows as separate panes on it. Both get the front's cornice and string courses as bands that stand out from the wall, at the front's heights. The three round towers (5, 20, 23) have no corner; their painting goes on past its edge, where a bare stripe showed. Everything is made from the fronts' own textures, so it lights up with the front.

A side the camera sees in the orbit gets frames, sills and all its courses; the other side gets the painting and the cornice. Triangles:

| Day | Left side | Right side | Together |
|---|---|---|---|
| 1 | 16 (plain) | 44 | 60 |
| 2 | 16 (plain) | 52 | 68 |
| 3 | 64 | 64 | 128 |
| 4 | 52 | 52 | 104 |
| 6 | 52 | 52 | 104 |
| 7 | 80 | 16 (plain) | 96 |
| 8 | 44 | 16 (plain) | 60 |
| 9 | 20 (plain) | 44 | 64 |
| 10 | 26 (plain) | 62 | 88 |
| 11 | 64 | 64 | 128 |
| 12 | 52 | 52 | 104 |
| 13 | 60 | 60 | 120 |
| 14 | 36 | 36 | 72 |
| 15 | 52 | 16 (plain) | 68 |
| 16 | 72 | 16 (plain) | 88 |
| 17 | 20 (plain) | 60 | 80 |
| 18 | 32 (plain) | 116 | 148 |
| 19 | 60 | 60 | 120 |
| 21 | 40 | 40 | 80 |
| 22 | 60 | 60 | 120 |
| 24 | 36 | 16 (plain) | 52 |
| 5, 20, 23 | 12 each | 12 each | 72 |
| **All** | | | **2 024** |

Day 17 gave back 270: it lost the square frames round its arched iron centre, which stood in front of the ironwork. Walls that face straight back get nothing, because no camera sees them.

**Off is unchanged:** with Building detail unticked, the desktop engine's pictures before and after this step are the same, pixel for pixel (1920 × 1080; the wide shot and the steering's two ends, held still).

**The distance at which detail is dropped goes from 90 m to 97 m** (`layout.DETAIL_LOD_DISTANCE`). At the ends of the orbit the far houses are up to 91.9 m away, and 94.4 m at the remote's 40°, so they lost their frames, and would have lost their side walls, just when the camera turned to them. The 90 had no recorded reason. Zoomed all the way out (106 m) the far houses still drop it.

**Detail LOD seen in the desktop engine, 2026‑12‑19** (rebuilt Advent level, 1920 × 1080, Linux container, `scripts/capture-engine-feature-shots.py --lod-far`): the camera held at the far end of the remote's range (Down and Right held: 12 m back, 40° round), both shots at 18:00:40 on the level clock. With **Detail LOD on, 21 of the 24 houses are drawn with detail; days 1, 2 and 9 drop it** (their side walls and window relief); with it off, all 24 keep it. At the usual camera distance, and at every view of the Dream tour and orbit (checked at five clocks), all 24 keep their detail either way, as the 97 m cutoff intends. The difference is small in the wide shot: the back-row cream house (day 2) has a plain white side wall with LOD on and a painted one with it off. Pictures: [LOD on](../diagnostics/engine-feature-shots-2026-12-19/lod-far-lod1-view.png), [LOD off](../diagnostics/engine-feature-shots-2026-12-19/lod-far-lod0-view.png). Not looked at on the TV.

### Sweep of all 24, 2026‑12‑16

Each model square‑on in the desktop engine (doors shut, Dusk), beside its painted front: [days 1 to 12](2026-12-03-advent-building-detail/sweep-2026-12-16-1.png), [days 13 to 24](2026-12-03-advent-building-detail/sweep-2026-12-16-2.png).

[![Sweep of days 1 to 12, model beside art](2026-12-03-advent-building-detail/sweep-2026-12-16-1.png)](2026-12-03-advent-building-detail/sweep-2026-12-16-1.png)
[![Sweep of days 13 to 24, model beside art](2026-12-03-advent-building-detail/sweep-2026-12-16-2.png)](2026-12-03-advent-building-detail/sweep-2026-12-16-2.png)

**Fixed, because the model plainly disagreed with its art:**

| Day | What was wrong | Now |
|---|---|---|
| 9 | One plain block on each tower and nothing on the curtain, where the art paints battlements | The painted merlons, cut out and 0.35 m deep: seven on the curtain, three on each tower |
| 23 | The upper red collar lay on the white brick, a third stripe, and the lower one stood out above its band | Each lies inside its painted red band |
| 16, 18 | From a level eye you looked under the eaves and through the hollow roof at the sky | The roof is closed underneath |
| 16 | Pale stone corner posts on a timber house | Dark timber |
| 14 | The four snowy ledges were pink | Snow on a red edge, as painted |
| 6, 8, 9, 14, 17 | A strip of painted sky at the art's edge showed on the corner | The corner takes the wall next to it |
| 3, 8, 9, 11 to 15, 17, 19, 21, 22 | Window frames in one mixed cream, pinkish on the red houses and bright on the dark ones | The stone, iron, wood or gold sampled round each house's own painted windows |
| 10, 12, 13, 15, 17 | Square frames round a lamp, and round the glass in arched doorways | Those frames are gone |
| All with a textured hip or gable roof | A dashed light line along the ridges and hips: the roof faces were each moved outwards and came apart | They move straight up and stay joined |

The battlements, the corners, the joined roofs, the closed eaves, day 16's posts and the collars belong to the bodies, so they show with Building detail off as well; the frames and the ledges belong to Building detail.

**For Will to judge** (he has answered S1 to S4 and S6; [built 2026‑12‑17](#twelve-houses-corrected-20261217)):

| # | Day | What | Recommendation |
|---|---|---|---|
| S1 | 1, 18, 24 | The wood texture on the sides is blue‑grey, the painted fronts are orange and brown. It shows more now that the sides have windows | ✓ Brown, each from its own front |
| S2 | 20 | The plaque covers the painted door. The art leaves the wall above the door empty | ✓ Moved up 2.6 m |
| S3 | 7 | The two dormers are blank boxes with white roofs; the art paints a window and slate on them | ✓ The art's own dormers |
| S4 | 12, 14, 15, 19, 21, 22 | Square frames round arched windows, 83 of them | An arch of three pieces adds 12 triangles a window, about 1 000 for all, and there is room for 226. ✓ Days 19 and 21 only |
| S5 | 15, 22 | Gold domes that the painted fronts do not show | Keep: they give the skyline its variety |
| S6 | 17 | The glass roof is one flat pale green | ✓ Kept green as copper patina, with seams and weathering |
| S7 | 14 | You approved day 14 with pink ledges. They are now white on red, as in the art, and stand out more | Keep the white; if it is too strong, make the ledges half as deep |

### Twelve houses corrected, 2026‑12‑17

Will went through close‑ups of all 24 houses and approved these one by one. The middle column is what he said, or the suggestion he sent back.

| Day | Asked for | Built |
|---|---|---|
| 1, 18, 24 | "brown side wall, not blue‑grey" | Days 1 and 24: the boards and logs of the front’s own painting (`sides.PLANKS`). Day 18’s front has beams but no boards to take, so its sides keep the wood texture, dyed in its beams’ brown (`sides.TINTS`). Windows and stone base as before |
| 2 | "yes, a little" | Door 0.25 m lower |
| 5 | "make them round" | A parapet on the tower’s own sixteen sides and as wide as its top, with a merlon on every second side, in the tower’s own painting at its own scale (`fronts.crown`). Snow on the deck and the merlons |
| 6 | "door is mis‑aligned" | Door 0.49 m lower, on its ring; the square frame round the painted entrance is gone |
| 7 | "paint the two blank roof windows from the art" | The art’s own dormers: front, window, snowy slates. The cheeks, which the art does not show, take the braced plaster from under its left windows. The windows light with the rest |
| 12 | "a bit too high" | Door 0.17 m lower, on its ring; the clock sits inside the small ring in the gable (1.0 m across, it was 1.24) |
| 17 | "let’s say it’s copper patina", "add the seams and weathering" | The same green, with seams down every slope about every 0.5 m, faint streaks, and a few brown patches near the edges. Painted by [copper.py](../../wflevels/advent_24_buildings/copper.py); no triangles |
| 19 | "a bit too high" | Door 0.58 m lower, on its ring; arched window frames |
| 20 | "number plaque up about 2 m, off the painted door" | Up 2.6 m. At 2 m the rim would still cover the stones of the door’s arch |
| 21 | Arched window frames | Arched window frames |
| All | No patches in the lit windows | One rule for all 24 and their side walls (below) |

Each picture shows the house before and after, beside its art: [1](../diagnostics/advent-house-fixes-2026-12-17/day-01.png), [2](../diagnostics/advent-house-fixes-2026-12-17/day-02.png), [5](../diagnostics/advent-house-fixes-2026-12-17/day-05.png), [6](../diagnostics/advent-house-fixes-2026-12-17/day-06.png), [7](../diagnostics/advent-house-fixes-2026-12-17/day-07.png), [12](../diagnostics/advent-house-fixes-2026-12-17/day-12.png), [17](../diagnostics/advent-house-fixes-2026-12-17/day-17.png), [18](../diagnostics/advent-house-fixes-2026-12-17/day-18.png), [19](../diagnostics/advent-house-fixes-2026-12-17/day-19.png), [20](../diagnostics/advent-house-fixes-2026-12-17/day-20.png), [21](../diagnostics/advent-house-fixes-2026-12-17/day-21.png), [24](../diagnostics/advent-house-fixes-2026-12-17/day-24.png).

[![Day 7 before and after, beside its art](../diagnostics/advent-house-fixes-2026-12-17/day-07.png)](../diagnostics/advent-house-fixes-2026-12-17/day-07.png)

**Patches in lit windows.** The lit front is the dark painting with only its glass taken from the lit one. Glass was "any pixel darker than 0.32", so panes painted in a brighter evening blue stayed dark: up to half the glass of day 2 and two thirds of day 15. A pixel now also counts when it is cold, bluer than it is red ([lit_glass.py](../../wflevels/advent_24_buildings/lit_glass.py)). It still has to turn warm and brighter in the lit painting, so blue doors, the painted sky, snow and day 22’s blue stone stay as they were. *Rejected:* raising the darkness limit alone; that lit red doors and walls on days 10, 14, 21, 23 and 24.

**Doors and rings.** The rings are measured in the art itself, by rays from the middle and a fitted circle. Before this, a door was placed from a hand‑written table, and its test read the same table. Off by more than 0.1 m and left alone, as agreed: day 8 (0.89 m above the middle of its blank panel), 22 (about 0.36 m) and 21 (about 0.2 m). These three have a panel, not a ring.

**Triangles, 37 928 of 38 000.** To pay for the arches, the crown and the dormers, these went: the back side of every forest tree, four faces of the crown that point straight back, the undersides of the arched frames, and the 7 cm ledge behind each arched frame’s bottom bar. No camera of the level sees the trees’ backs, the crown’s backs or the arches’ undersides (the first two are tested against every eye); the ledge would show its edge from above, and cannot be told from the painted sill. The arches have seven straight pieces: with four there was a corner at the top, and they looked pointed.

### Painted roof tops: days 5, 9, 14 and 23, 2026‑12‑17

Will, asked whether the plain white tops of days 5, 9 and 23 and day 14’s plain blue roof should get a texture: "sure, why not?"

| Day | Was | Now |
|---|---|---|
| 5 | A plain white disc | Stone flags, swept in the middle, with snow blown against the battlements |
| 9 | Plain white, the left tower’s top nearly black | Flags with snow behind the merlons and along the towers; both tower tops alike |
| 14 | One plain blue | Blue glazed tiles in rolls and courses, snow on the ridge, along the eaves and in some channels |
| 23 | A plain white disc | Red metal plates round a snowy ventilator, snow at the rim |

[![The four tops before (upper row) and after: days 5, 9, 14, 14 from the left, 23](2026-12-03-advent-building-detail/roof-tops-before-after.png)](2026-12-03-advent-building-detail/roof-tops-before-after.png)

Two 256 × 256 pictures painted in code ([rooftops.py](../../wflevels/advent_24_buildings/rooftops.py)) replace the plain faces, so the texture itself costs no triangles. Like day 17’s copper they have no checkbox.

Three faults found on the way, each with a test in [test_advent_rooftops.py](../../tests/test_advent_rooftops.py):

- **Day 9’s dark left tower.** Its top named one corner twice, so it had no normal and was shaded as if it faced away.
- **Day 14’s roof vanished from the low side views.** Roof faces are one‑sided. It now has dark red boards under the eaves (60 triangles), paid for by the 48 of the low roof that lay hidden under the raised one.
- **A thin red line across day 14’s tiles** was the top of the wall coming through; the eaves are 5 cm higher.

### Verification of the roof tops, 2026‑12‑17

1. All the Advent tests and the Forth check, in containers, on the rebuilt levels.

   ```
   $ python3 -m pytest -q <each of tests/test_advent_*.py, tests/test_incremental_advent.py>
   tests/test_advent_candles_forth.py: 1 passed in 6.86s (8 s)
   tests/test_advent_candles.py: 10 passed in 7.24s (9 s)
   tests/test_advent_camera.py: 18 passed in 9.63s (11 s)
   tests/test_advent_camera_transition.py: 2 passed in 11.54s (13 s)
   tests/test_advent_detail_lod.py: 4 passed in 7.97s (9 s)
   tests/test_advent_dependencies.py: 18 passed in 21.09s (22 s)
   tests/test_advent_moon_accuracy.py: 7 passed in 12.40s (13 s)
   tests/test_advent_moon_forth.py: 3 passed in 6.94s (8 s)
   tests/test_advent_moon_geometry.py: 1 passed in 0.57s (2 s)
   tests/test_advent_moon_phase.py: 3 passed in 1.09s (2 s)
   tests/test_advent_fronts.py: 76 passed in 25.40s (26 s)
   tests/test_advent_roofs.py: 3 passed in 0.99s (2 s)
   tests/test_advent_inspect.py: 11 passed in 23.50s (24 s)
   tests/test_advent_roof_faces.py: 22 passed in 7.41s (8 s)
   tests/test_advent_settings.py: 12 passed in 4.82s (5 s)
   tests/test_advent_night_sky.py: 21 passed in 10.65s (11 s)
   tests/test_advent_rooftops.py: 9 passed in 8.06s (9 s)
   tests/test_advent_sides.py: 73 passed in 18.60s (20 s)
   tests/test_advent_smoke.py: 7 passed in 30.71s (31 s)
   tests/test_advent_vram_args.py: 3 passed in 1.71s (3 s)
   tests/test_advent_settings_hold.py: 9 passed in 39.69s (41 s)
   tests/test_incremental_advent.py: 1 passed in 7.24s (9 s)
   tests/test_advent_soft_bodies.py: 132 passed in 32.90s (34 s)
   tests/test_advent_house_fixes.py: 77 passed in 243.57s (0:04:03) (245 s)
   tests/test_advent_24_buildings_forth.py: 2 passed in 527.71s (0:08:47) (529 s)
   tests/test_advent_sky_forth.py: 33 passed in 709.55s (0:11:49) (711 s)
   ```

   **PASS:** 558 tests.

2. The four houses walked with the remote in the desktop engine, every view, and the wide view at 18:00.

   ```
   $ python3 scripts/check-advent-24-buildings.py --out /build/inspect/tops --inspect 5 9 14 23
     ok   back in the wide view, marker on: 1 (want 1)
   PASS
   ```

   **PASS:** the roof, left and right views of all four looked at (picture above); after the eaves were raised, day 14’s roof and whole views and the wide view again.

3. On cast1.

   ```
   installed_sha256 811d875c482e58ef7f52c0a395e1705b2aa7afc65553face0517af9434afc8d0, status verified
   summary.json: frames 6716, fps 37.2, duration_seconds 178; seconds 2 to 44, before the first key: 37.4 fps
   ```

   **PASS:** installed, and over the 30 fps floor in two launches (37.2 and 36.6 fps over three minutes of touring). Will was using the remote during both tours, so neither kept to its route, but the second shows all four roofs on the TV: days 5, 14 and 23 on the left, day 9 on the right. cast1’s debugging connection was lost after that tour, cause not known.

   [![The roofs on cast1](2026-12-03-advent-building-detail/roof-tops-cast1.png)](2026-12-03-advent-building-detail/roof-tops-cast1.png)

Will looked at days 1 and 2 on the TV (the slates and the eaves of `76c1a3da4`): "1 and 2 look fine".

**Accepted, 2026‑12‑17.** Asked whether the four new roofs are right, and the other corrected houses (days 3, 5, 6, 7, 12, 17, 18, 19, 20 and 24), Will answered "yes" to both.

### Verification of the twelve houses, 2026‑12‑17

1. All the Advent tests and the Forth check, in containers.

   ```
   $ python3 -m pytest -q <each of tests/test_advent_*.py, tests/test_incremental_advent.py>
   tests/test_advent_24_buildings_forth.py: 2 passed in 292.27s (0:04:52) (293 s)
   tests/test_advent_camera.py: 18 passed in 8.94s (10 s)
   tests/test_advent_camera_transition.py: 2 passed in 7.21s (8 s)
   tests/test_advent_candles.py: 10 passed in 5.96s (7 s)
   tests/test_advent_candles_forth.py: 1 passed in 5.15s (6 s)
   tests/test_advent_dependencies.py: 18 passed in 14.21s (15 s)
   tests/test_advent_detail_lod.py: 4 passed in 6.69s (8 s)
   tests/test_advent_fronts.py: 76 passed in 19.87s (20 s)
   tests/test_advent_house_fixes.py: 77 passed in 200.04s (0:03:20) (201 s)
   tests/test_advent_moon_accuracy.py: 7 passed in 12.62s (14 s)
   tests/test_advent_moon_forth.py: 3 passed in 6.63s (7 s)
   tests/test_advent_moon_geometry.py: 1 passed in 0.41s (2 s)
   tests/test_advent_moon_phase.py: 3 passed in 1.16s (2 s)
   tests/test_advent_night_sky.py: 21 passed in 6.88s (7 s)
   tests/test_advent_roofs.py: 3 passed in 1.04s (2 s)
   tests/test_advent_settings.py: 12 passed in 3.48s (4 s)
   tests/test_advent_settings_hold.py: 9 passed in 29.35s (30 s)
   tests/test_advent_sides.py: 73 passed in 16.72s (18 s)
   tests/test_advent_sky_forth.py: 33 passed in 477.92s (0:07:57) (479 s)
   tests/test_advent_smoke.py: 7 passed in 23.19s (24 s)
   tests/test_advent_soft_bodies.py: 132 passed in 22.50s (23 s)
   tests/test_advent_vram_args.py: 3 passed in 0.72s (2 s)
   tests/test_incremental_advent.py: 1 passed in 4.42s (5 s)
   $ python3 tests/verify_advent_24_buildings_forth.py
   dream: 1044 frames, worst position 2.39e-03 m, worst heading 1.83e-05 rev, 0 mismatches
   app: 35928 frames, worst position 9.40e-04 m, worst heading 2.36e-05 rev, 0 mismatches
   PASS
   ```

   516 tests.

   **PASS**

2. The desktop engine: the capture set, every sky and star setting, the settings changed live with the remote’s keys, and the pages of the form.

   ```
   $ xvfb-run -a python3 scripts/check-advent-24-buildings.py --<set> --app --out OUT
   --capture-set      22 ok, PASS
   --night-sky        51 ok, PASS
   --night-sky-live   35 ok, PASS
   --settings-pages   12 ok, PASS
   ```

   All but `--night-sky` ran again on the final level, after the class number below was put right.

   **PASS**

3. Each house from its close‑up (windows dark and lit), the wide shot and both ends of the camera’s range, before and after beside the art: the twelve pictures above, looked at one by one. Days 2 and 6 have only their close‑ups there; in the wide shot and at both ends they were checked in the full pictures.

   **PASS**

4. Day 17’s seams must not shimmer in the wide shot while the camera moves. 180 frames, 1/30 s of level time apart, 1920 × 1080; for each pixel of the roof, the part that the frames before and after do not explain:

   ```
   before copper pixels a frame 5972 jitter mean 0.25, 99th percentile 12.17 of 255
   after copper pixels a frame 5980 jitter mean 0.57, 99th percentile 11.17 of 255
   ```

   **PASS** on the desktop engine. On the TV it has not been looked at in motion.

5. cast1: three launches at the defaults and at Night, 30 fps at both. `advent-45f1e3a97.apk`, `installed_sha256` `9ea047aa4c786a73…` before each launch; it stays installed.

   ```
   $ python3 scripts/advent-sky-fps.py --set night --window 72 analyse fixes-1 fixes-2 fixes-3
   fixes-1 on=31.8 Night=30.0 on=30.0
   fixes-2 on=31.8 Night=30.0 on=30.0
   fixes-3 on=31.3 Night=29.9 on=30.0
   Night: -1.00 ms a frame (median of 3: -1.03, -1.00, -0.78)
   ```

   Jobs J‑30bf1fd63dea, J‑21a6d1e973fb and J‑01c641b06331. "on" is the defaults (Dusk, snow, moving camera); each window is 72 s. The frames are tied to the screen’s refresh, so 30.0 says that the level fits, not how much room is left. Late frames (50 ms or more): 2.2 to 3.8% in the first window, 2.1 to 2.7% at Night, 0.6 to 0.8% in the last.

   The [device’s own pictures](../diagnostics/advent-house-fixes-2026-12-17/cast1-night-and-dusk.png) of the first launch show Night and the return to Dusk.

   **PASS**

**Found on the way:** the schema regenerated by hand for the new star style had lost the settings object’s class number (0 instead of 56). The APK was built with the right one. Now `test_every_actor_of_the_level_knows_its_own_class` checks it; it failed on the committed level and passes on the corrected one.

**The second set of keys.** On 2026‑12‑16 the second press of OK in a run did not open the settings in two launches (`new-2`, `merged-2`). Looked at with three ideas, none of which holds: slow or missing frames (the key was down for 1 493 to 1 513 ms and no gap was longer than 50 ms, in the good and the bad launches alike); a key left pressed in the app (every way in releases what it presses); a lost release (every key edge was accepted on time). In these three launches it worked each time, and in the desktop engine’s live checks too. The cause is not known. What is missing is the form’s state and the pressed buttons, logged on the device during a press that fails.

**Cause found, 2026‑12‑20.** It is not the app and not the engine. With the gesture and every Android key event logged on cast1, a failed press shows `ACTION_UP` for OK flagged cancelled (`isCanceled()`, `flags=0x20`)  879 ms into a hold the script keeps for 1 500 ms, and the engine, which opens the form after a 1 s hold, sees only 0.84 s. The cancel arrives when the coordinator's keep-awake `input keyevent KEYCODE_WAKEUP` lands inside the hold (a `profile` job sends it about every 10 s). Of six profile launches, the two with a cancel before 1 s failed (+393 ms and +879 ms into a hold), the one with a cancel at 1 398 ms did not, and the three without a cancel worked. A control: one 14 s OK hold in a `profile` job was cut at 4.063 s, 40 ms from a WAKEUP at 4.1 s; the same hold in a `check` job (which sends no periodic WAKEUP) ran the whole 14.002 s. The request to the coordinator is [2026‑12‑20-keep-awake-wakeup-cancels-held-keys-request.md](/home/will/chromecast-coordinator/docs/handoffs/2026-12-20-keep-awake-wakeup-cancels-held-keys-request.md). Until it lands, a profile window that did not switch Building detail is rerun, not read as a result.

**Rerun, 2026‑12‑19.** Will asked whether he had used the remote; he had not. The `detail` recipe on `advent-roof-tops.apk` (sha256 `811d875c…`), four launches on cast1 with nobody touching the remote, gave Building detail on, off, on of 31.8, 30.1, 30.0 (J‑fead1c53ff78), 32.5, 31.1, 30.7 (J‑f4ab13c0dcca), 30.4, 40.0, 30.1 (J‑a0180d7c4ea0) and 32.6, 30.1, 30.6 (J‑16ce96dade75). Only the third switched Building detail off (the middle window reads about 40 when it does); the capture at the off moment of the first shows the frame counter at 31.1 and no form. So the presses failed in 3 of 4 launches, and not only the second set. Every launch's `input-timeline.csv` has all 40 events delivered, the passing one included. Ruled out now: a person on the remote, and key delivery. Still unexplained. Evidence is in `~/tmp/ok-press-rerun-2026-12-19/` (not committed).

**Not verified:**

- The frame rate in a door’s close‑up, and the Dream on a device. The Dream level has the same sources and triangles.
- The tablet. (The Pixel passed later, 2026‑12‑17: [step 5](#verification).)
- Will has not seen this build yet.

## History

**Status:** decisions made 2026‑12‑03 (Will): **grow** days 12 and 17 to the art's proportions, **move** the plaques to the painted medallions, window relief on **all** buildings with windows, triangle target **about 35 000**; Q5 (day 9 gatehouse) not yet answered, built to the recommendation behind its checkbox until Will says otherwise. **The back-shelf castle is removed (Will, 2026‑12‑03: "get rid of the castle on the top shelf"; the snowy ridge stayed until 2026‑12‑04, when Will found its four snow mounds "weird": they are gone,; the top shelf was shortened to 14.5 m behind its buildings the same day ([capture](../diagnostics/advent-building-detail-2026-12-03/dec24-wide-short-shelf.png)) and then restored to its full depth, planted with a forest instead ([plan](2026-12-04-advent-candles-and-time-of-day.md)); [capture](../diagnostics/advent-building-detail-2026-12-03/dec24-wide-no-castle.png)). Everything together on cast1 (release APK `d6607ce5d4…`, J‑451ee098ef31, two 30 s runs; this build still has the castle): 39.1 and 39.7 fps, median 39.4 ([summary](../diagnostics/advent-building-detail-2026-12-03/cast1-final-summary.json)), against 47.3 before the fitted fronts and the detail.** **Phase 4 built (frames not square): each building is turned by a seeded yaw of at most 0.8° about its own centre, baked into its geometry (the cylinders and the plaques are not turned), and gets a 0.28 m plinth (behind Building detail); 22 200 triangles in all ([capture](../diagnostics/advent-building-detail-2026-12-03/dec24-wide-phase4.png)). The bevelled corners and the 1 % batter of the design were dropped: the facade planes are flat over the full width, so a bevel would leave the painting floating at the corners, and the yaw gives the same hand-built look at no such cost.** **Phase 3 built (landmarks, behind the same Building detail checkbox, about 370 triangles, 21 900 in all): the day 10 awning (sloped, scalloped, mapped with the front's own striped band), the day 14 curved skirts at its four snow ledges, and the day 7 door hood, two dormers and floor beams ([capture](../diagnostics/advent-building-detail-2026-12-03/dec24-wide-phase3.png)).** **Phase 2 built (window relief): a shallow frame, reveal and sill around every painted window of the 21 buildings that have them, about 7 900 triangles (21 600 in all), behind one Building detail checkbox (default on; [capture](../diagnostics/advent-building-detail-2026-12-03/dec24-wide-detail-on.png)); the windows are found by `trace_windows.py` from the lit/unlit art. cast1, Building detail on (release APK `10bd2c4802…`, J‑fadc20e1f013, two 30 s runs): 39.9 and 39.6 fps, median 39.7, against 44.8 without the relief ([summary](../diagnostics/advent-building-detail-2026-12-03/cast1-summary.json)): about 5 fps for 7 900 triangles, in line with the probe (+10 000 triangles: 40.4). That is under the 45 fps line this plan set for defaulting the checkbox on, but above Will's standing floor of 30, so it stays **on by default** and the cost is for Will to judge: unticking Building detail on the TV gives the 44.8 back.** **Phase 1 mostly done: 18 of the 24 fronts are fitted** (1, 2, 3, 4, 6, 7, 8, 9, 10, 11, 12, 14, 15, 17, 19, 21, 22, 24: outline, roof, plaque on the medallion; [default capture](../diagnostics/advent-fitted-fronts-2026-12-03/dec24-wide-default.png), [all textures on](../diagnostics/advent-fitted-fronts-2026-12-03/looks-1-wide.png)); **day 13 is now fitted too** (2026‑12‑04, [below](#day-13-the-gothic-front-fitted-to-the-art)); the timber houses 16 and 18 and the three cylinders (5, 20, 23) are left, then relief, landmarks and frames. **cast1, default settings (release APK `9e367f43e2ba…`, J‑2c254fe2ed79, two 30 s runs): 45.5 and 44.1 fps, median 44.8**, against 47.3 before the fitted fronts ([summary](../diagnostics/advent-fitted-fronts-2026-12-03/cast1-summary.json)). The 2.5 fps is textured area: taller buildings and more roof faces under the roof texture, not triangles (13 700). The Roof texture and Terrace checkboxes still let you trade it. Rank T4 (design and implementation, cross-cutting, and a wrong turn is expensive); once Phase 1's rules are agreed the later phases are T3.

## What Will asked for, and what the evidence says

| # | Will's point | Finding (from the code, the art and the engine capture) | Plan |
|---|---|---|---|
| 1 | Models too basic; more polygons | 13 006 triangles against a 60 000 assert (`blender_create_advent_24_buildings.py`; the Phase 0 probe found the device cannot load more than about 42 000, so the assert is now 38 000). Every body is a box plus a few added boxes ([`buildings.py`](../../wflevels/advent_24_buildings/buildings.py)). | Raise to about 30 000 to 45 000 triangles, spent where it shows, in staged steps that are each measured on cast1 (Phase 0 first measures what a triangle costs there) |
| 2 | Awning (10), Tudor house (7), windows, frames | The art is painted flat: awning, half-timbering, dormers, door hood, shutters and every window. All 24 bodies are axis-aligned boxes with square corners. | Real geometry for the awning, hood, dormers, timber, window reveals and sills; bevelled corners, plinth, eave and a slight lean, all small |
| 3 | Day 14 flat, needs curves | Three stacked boxes and flat slabs; the art shows three tiers with curved, upturned eaves. The box is 6.0 × 3.4 m and the square art is squashed to 0.57 of its height. | A pagoda built from curved hips and upturned tips, tiers matched to the art |
| 4 | Day 24 does not fit (Will, later the same day: "i suppose it does, after all"; the real fault is the **snow painted in the top corners**, which looks disconnected in 3D) | The box reads fine. The art paints a gable edge with snow along it; on a flat wall under a differently shaped modelled roof that snow floats. | Day 24 keeps its box; its front becomes a gable end whose outline is the painted one, so the painted snow sits on a real roof edge |
| 5 | House 3's roof | Box is 5.4 × 9.0 m (art stretched 1.7× upward). The art already paints the stepped Dutch gable; the model stacks three boxes on top, so the gable is drawn twice. | The body's outline **is** the painted outline; the stacked boxes go |

[![What the painted fronts expect and what the model gives](2026-12-03-advent-building-detail/current-state.png)](2026-12-03-advent-building-detail/current-state.html)

### Sweep of all 24 (Will: "do a sweep of all the buildings; i just gave you some examples")

Every model was set beside its painted front ([days 1 to 12](2026-12-03-advent-building-detail/sweep-1.html), [days 13 to 24](2026-12-03-advent-building-detail/sweep-2.html)). Three faults recur, plus flat detail:

- **Roofline disagrees with the art** (the most common and the most visible). The art paints its own roof or gable (3 stepped gable, 4 mansard with dormers, 6 domes, 7 slate roof with dormers, 8 pediment, 12 arched shed, 13 gothic gable, 14 curved tiers, 15 arched top, 24 snowy gable), and the model adds a different roof on top or behind: a generic slate gable (1, 4, 10, 11, 17, 24), a cone on a slab (6, 15, 22), stacked boxes (3, 14), crenellated blocks (13). The painted roof is then drawn twice, or its snow floats.
- **Fit** (square art on a box of another shape). All 24 painted fronts are 1254 × 1254 squares and the grey-box sizes in [`layout.py`](../../wflevels/advent_24_buildings/layout.py) (`BODY`) were chosen before the art. The numbers are worst for 12 (0.40 of the art's height), 17 (0.44), 8 and 14 (0.57), 19 (0.60) and 3 (stretched 1.67×). Some squashes read acceptably by eye (Will on day 24), so the plan fixes the ones that visibly distort and leaves the rest to Phase 1's skyline review (Q1).
- **Wrong kind of building: day 9.** The art is a square gatehouse with two corner towers and an arch; it is modelled as one round tower with a half-cylinder mapping. It leaves the cylinder group.
- **Flat detail**: awning (10), shutters and window boxes (1, 10), half-timbering (7, 16, 18), carved frontages (2, 19, 21), arrow slits (5), lantern room (23), and every window.

| Day | box w × h (m) | h / w | roofline | fit | type | flat detail |
|---|---|---|---|---|---|---|
| 1 chalet | 6.5 × 5.0 | 0.77 | slate gable over barge-boards | mild | | shutters, carving |
| 2 palace | 8.4 × 6.0 | 0.71 | flat | mild | | balustrade, cornice |
| 3 Dutch | 5.4 × 9.0 | 1.67 | **stacked boxes over painted gable** | **bad** | | |
| 4 Paris | 7.6 × 8.0 | 1.05 | **slate gable over painted mansard** | ok | | dormers, balconies |
| 5 tower | 5.0 × 10.0 (cyl.) | | flat | | | arrow slits |
| 6 golden palace | 7.6 × 5.0 | 0.66 | **one cone for five painted domes** | mild | | |
| 7 Tudor | 6.6 × 6.0 | 0.91 | **ridge the wrong way, no dormers** | ok | | timber, hood |
| 8 temple | 8.0 × 4.6 | 0.57 | **flat slab under painted pediment** | **bad** | | columns, steps |
| 9 gatehouse | 5.6 × 10.0 (cyl.) | | | | **round tower for a gatehouse** | arch, towers |
| 10 patisserie | 7.0 × 6.0 | 0.86 | slate gable over flat-topped art | ok | | **awning**, shutters |
| 11 ivy house | 7.0 × 6.4 | 0.91 | slate gable over flat cornice | ok | | |
| 12 station | 10.0 × 4.0 | 0.40 | **box and gable over painted arch** | **bad** | | |
| 13 gothic | 6.4 × 7.0 | 1.09 | **crenellations for a painted gable** | ok | | tracery |
| 14 pagoda | 6.0 × 3.4 | 0.57 | **flat slabs for curved tiers** | **bad** | | brackets, balcony |
| 15 observatory | 6.0 × 5.0 | 0.83 | cone over painted arch | ok | | |
| 16 mill | 6.6 × 5.0 | 0.76 | slate gable | mild | | timber |
| 17 conservatory | 9.0 × 4.0 | 0.44 | **heavy slate over a glass house** | **bad** | | |
| 18 cottage | 6.2 × 4.6 | 0.74 | slate gable | mild | | timber |
| 19 library | 9.0 × 5.4 | 0.60 | flat | **bad** | | carving |
| 20 windmill | 4.4 × 7.5 (cyl.) | | cone and sails | | | windows |
| 21 theatre | 9.0 × 6.8 | 0.76 | flat band | mild | | gilt trim |
| 22 pavilion | 7.6 × 5.0 | 0.66 | **cone on a slab** | mild | | |
| 23 lighthouse | 3.8 × 11.0 (cyl.) | | cone | | | lantern room, gallery |
| 24 lodge | 9.0 × 4.8 | 0.53 | **painted snow corners on a flat wall** | reads fine | | log ends, carving |

[![Sweep of days 1 to 12](2026-12-03-advent-building-detail/sweep-1.png)](2026-12-03-advent-building-detail/sweep-1.html)
[![Sweep of days 13 to 24](2026-12-03-advent-building-detail/sweep-2.png)](2026-12-03-advent-building-detail/sweep-2.html)

## Design

```mermaid
flowchart LR
    A["painted fronts<br/>24 square PNGs"] --> T["tracer<br/>(tools, run once, output committed)"]
    T --> O["outline polygons<br/>(UV space)"]
    T --> W["window rectangles<br/>(from lit minus unlit)"]
    T --> M["medallion and door<br/>centres"]
    O --> G["generator<br/>blender_create_advent_24_buildings.py"]
    W --> G
    M --> G
    G --> X["detailed actor<br/>(new geometry)"]
    G --> P["plain twin<br/>(today's box)"]
    X --> D["director<br/>forth.look_words"]
    P --> D
    S["Level Settings<br/>1 new checkbox: Building detail"] --> D
    D --> R["draw one of each pair"]
```

1. **Fitted fronts (the base of everything).** Where the fit visibly distorts (3, 8, 12, 14, 17, 19 and any the skyline review adds), a front elevation is drawn at the art's own proportions: the face height equals the face width times the art's height over its width (1.0). The painted roofline is part of the face, so the **face is an extrusion of the painted outline** (traced once into a table of polygons in UV space, committed under `wflevels/advent_24_buildings/`) instead of a rectangle, and the facade planes (unlit, lit) take the same polygon. The roofline cases in the sweep (3, 4, 6, 7, 8, 12, 13, 14, 15, 24 and the generic slate gables of 1, 10, 11, 17) then come from the art, not from stacked boxes, and day 24's painted snow sits on a real gable edge with its box left as it is. Today's modelled roofs (`gable`, the textured roof skin) are kept only where the art shows a hip or gable seen from the side.
   - Widths stay within the 10.4 m column spacing (at most 9.4 m); heights follow the art. Illustrative: day 3 about 7.0 × 7.0 m, day 14 about 6.4 × 6.4 m (the same as today's three tiers); day 24 keeps 9.0 × 4.8 m; days 12 and 17 need a decision (Q1). Day 9 is rebuilt as a square gatehouse with two corner towers and an arch. Phase 1 ends with a one-page skyline mock-up for Will to approve before anything else builds on it.
2. **Windows and doors in relief (day by day, not exaggerated).** The lit and unlit art of each pair already differ exactly at the windows (the generator's composite step uses that mask), so connected components of that mask give every window rectangle with no hand tracing. Each gets a reveal (0.10 m deep), a sill (0.12 m projecting) and, where the art has one, a lintel or shutters; doors get a reveal and a step. The glass stays painted. About 18 windows a building, 20 to 30 triangles each: roughly 10 000 triangles in all.
3. **Real awning, hood and dormers.** Day 10: a sloped awning (0.9 m out, 0.45 m down) cut from the art's own striped band, with a scalloped valance of 12 lobes and two side gussets, over the shop windows. Day 7: the door hood, the two dormers (small gables standing on the roof plane over the painted dormers), floor-line beams and posts as 0.08 m relief; the diagonal bracing stays paint. Eaves on the gabled houses overhang 0.30 m.
4. **Day 14 pagoda.** Three tiers matched to the art's eave lines, each a hip roof whose eave edges rise toward the corners (a smooth cubic, at least 8 segments per edge) with upturned tips, a ridge finial, simple bracket blocks under the eaves, a railed balcony, red columns (8-sided), and a stepped base. About 1 200 triangles. (Day 8 is the classical temple; the Japanese one is day 14.)
5. **Frames that are not perfectly square, subtly.** Each body gets 0.10 m bevels on its vertical edges, a 0.12 m plinth, a 1 % batter (the top is inset), and a yaw of at most 0.8° and a ridge sag of 0.05 m, all from a seeded random per door so the same build gives the same houses. The plaque stays 0.12 m proud of the front (it is 0.08 m today) so a 0.8° yaw cannot bury its edge. Limits are written into the generator as constants and tested.
6. **Triangle budget and cost (measured 2026‑12‑03, Phase 0).** Estimate: today 13 700; window relief +10 000; landmarks +3 000; Will's target about 35 000. cast1, default settings, two 30 s runs each: fitted baseline **44.8 fps**, **+10 000 triangles 40.4**, **+20 000 triangles 40.1** (the fps does not fall in proportion: the 60/30 cadence quantises it, so the first 10 000 cost 4.4 fps and the next 10 000 only 0.3). **The ceiling is memory, not speed:** the room's memory pool holds about 136 bytes a triangle. A 53 700 triangle build dies at load on cast1 (the app leaves the foreground, J‑a67628983852 and J‑40a6e1547fa6), and the desktop engine with Android's 64 MB heap reproduces it: 41 200 triangles run, 43 700 die with `Lmalloc … out of memory … Named Room #0`. The generator's cap is therefore **38 000 triangles** (about 10 % under the largest level that ran), not the old 60 000; the probe knob `ADVENT_TRI_PROBE` is exempt. Will's 35 000 fits, with 3 000 to spare, so relief has to be budgeted: about 10 000 for windows leaves about 11 000 for everything else.
7. **One checkbox for all the additions** (Will, 2026‑12‑03: "put ALL of these additions behind 1 checkox"). **Building detail** switches window and door relief, awnings, hoods and dormers, the day 14 pagoda roofs, and the plinth, quoins and eave additions, together, through the same visibility cells as the texture rows ([texture settings](2026-12-01-advent-24-buildings.md#texture-settings-2026-12-03)). Each addition is built as its own actor (or, for the pagoda, next to a twin of today's three tiers), so "off" is today's building. Fitted building shapes have **no checkbox**: they fix a defect, and a plain twin of every fitted body would need its own twin of every texture checkbox. The **bevelled corners, the 1 % batter and the yaw** are part of each body's own geometry, so they are always on at their small limits (they are the answer to "perfectly square"); if you want them switchable too, say so and each fitted body gets a plain twin. The row defaults on if Phase 0's measurement leaves the app above 45 fps with it on; otherwise it defaults off and Will turns it on.

[![Planned geometry and the Level Settings rows](2026-12-03-advent-building-detail/planned-geometry.png)](2026-12-03-advent-building-detail/planned-geometry.html)

## Phases

```mermaid
flowchart TD
    P0["Phase 0 (T3)<br/>triangle cost on cast1;<br/>tracer and aspect table"] --> G0{{"budget set"}}
    G0 --> P1["Phase 1 (T4)<br/>fit rule + outline extrusion,<br/>all 24; skyline mock-up"]
    P1 --> G1{{"Will approves the skyline"}}
    G1 --> P2["Phase 2 (T3)<br/>window and door relief"]
    G1 --> P3["Phase 3 (T4)<br/>days 14, 10, 7 landmarks"]
    G1 --> P4["Phase 4 (T3)<br/>soft corners, plinth, lean"]
    P2 --> P5["Phase 5 (T2)<br/>settings rows, twins, tests, docs,<br/>cast1 fps, install"]
    P3 --> P5
    P4 --> P5
```

| Phase | Work | Tier | Done when |
|---|---|---|---|
| 0 | Three triangle-count probe builds profiled on cast1; the tracer for outlines, windows and medallions; the aspect table as a test | T3 | the cost per 10 000 triangles is recorded and the budget set |
| 1 | Fitted fronts and outline polygons for the roofline cases, bodies and facade planes from them, days 3, 7, 8, 9 and 24 fixed, plaque and medallion alignment (Q2), skyline mock-up | T4 | Will approves the skyline; desktop check passes; fps recorded |
| 2 | Window and door relief for all buildings | T3 | desktop captures show relief at the wide shot and at a close-up; fps recorded |
| 3 | Day 14 pagoda, day 10 awning, day 7 timber, hood and dormers | T4 | captures of each beside its art; fps recorded |
| 4 | Bevels, plinth, eave, lean and yaw with the limits as tests | T3 | tests pass; captures show the corners without reading as crooked |
| 5 | The Building detail row and twins, tests, README and plan, release APK, cast1 profile, installs | T2 | the verification steps below pass |

Each phase ends with its own commit, the desktop capture check, and a 30 s cast1 profile (the app, default settings), so a phase that costs too much is found before the next one is built on it.

### Day 13: the gothic front fitted to the art

**2026‑12‑04, commits `66f05b1cd` (generator, tracer, test) and the level outputs after it.** The sweep's verdict was "the art paints a gothic gable; crenellated blocks are modelled instead". Day 13 was a 6.4 × 7.0 m box (the square art stretched to 1.09 of its width) under five stone blocks. The art paints a pierced parapet at v 0.084 with four spired pinnacles, eight balustrade finials and a gable finial standing up into a painted slate roof.

- **Kind `gothic_gable`** (`fronts.py`): uniform scale, so the face is 6.4 m wide and the art keeps its own proportions. The wall is the art from the parapet down (5.86 m, `layout.BODY` h). Each skyline piece is a convex polygon in UV, cut out of the art at its own UVs and extruded back by its own width (pinnacles 0.2 m, finials 0.13 m, the gable foot and finial 0.32 m). A hip roof (rise 2.3 m, inset 2.8 m) takes the roof texture where the art painted slate. The plaque sits on the medallion at (0.5, 0.445), 3.55 m up, instead of 4.2 m.
- **The painted skyline is traced, not guessed:** `trace_outline.py` takes the top of the pale stone in each of 256 columns (after an opening that removes the snow flakes) and writes `outlines.json`. The test holds the modelled envelope to that trace: mean error **0.006** of the face width and 90th percentile 0.016. The old full-height box scores 0.072, and a flat parapet line alone 0.016, so the pieces are what make the fit.
- **Rejected:** a single extruded outline polygon for the whole skyline. It is concave (the spires), so it needs triangulating and the facade layers need the same triangulation. The convex pieces triangulate as fans, and the facade planes and the solids share the same lists.
- **Cost:** 244 triangles for the fitted front. The level goes from 21 642 to **21 906** triangles in both modes, well under the 38 000 cap. **Measured on cast1 (2026‑12‑04, release APK `1826831bfd…`, J‑c1d513961c7f, two 30 s runs, default settings): 31.28 and 31.29 fps, median 31.3** ([summary](../diagnostics/advent-building-detail-2026-12-03/cast1-day13-committed-summary.json)), against 31.8 for the same build with the first version of day 13: no visible cost. The APK is the earlier build with its two asset bundles replaced by ones packed from the committed levels.

```mermaid
flowchart LR
    A["gothic-unlit-concept.png"] --> T["trace_outline.py<br/>top of the pale stone, 256 columns"]
    T --> J["outlines.json"]
    G["fronts.GOTHIC_13<br/>convex pieces in UV"] --> E["gothic_envelope(u)"]
    J --> X{{"test: mean ≤ 0.01,<br/>p90 ≤ 0.025"}}
    E --> X
    G --> F["gothic_gable()<br/>wall + extruded pieces + hip roof"]
    F --> B["blender_create_advent_24_buildings.py<br/>Building13, Facade13Unlit/Lit, roof skin"]
```

[![Day 13 before and after, the model beside its painted front](2026-12-03-advent-building-detail/day13-sweep-row.png)](2026-12-03-advent-building-detail/day13-sweep-row.png)

[![Day 13 before and after in the desktop engine: front, close-up, lit close-up, lit front](2026-12-03-advent-building-detail/day13-before-after.png)](2026-12-03-advent-building-detail/day13-before-after.png)

Captures come from the desktop engine on 13 December at 18:00 (`capture_day13.py`, signals only), and `build_day13_row.py` renders the sweep card. The checks were the 102 Advent tests, the framing self-test, and the desktop capture set and key run (`check-advent-24-buildings.py --capture-set --app`), all passing. One flaw shows in the close-up and is older than this change: Phase 2's rectangular relief frame sits over the gable's pointed window.

### The remaining fronts: days 3, 8, 12, 14, 17 and 19 revised the same way

**Will, 2026‑12‑04: "they all need to be revised".** Each day gets the day 13 method: the art at uniform scale, its skyline traced by `trace_outline.py` into `outlines.json`, and the modelled skyline held to that trace by `test_a_revised_front_is_uniform_and_its_skyline_follows_the_traced_art` (mean error at most 0.01 of the face width, 90th percentile at most 0.025). The tracer has a second mode for these arts: the backdrop above the building (sky, or day 3's brick) is flood-filled from the top corners after a 9 px blur, so whatever it cannot reach is the building. `fronts.painted_envelope` reads the top of the painted front from any fit's facade UVs, so the one test serves every kind. Captures are `capture_day13.py --day N`, on December N at 18:00.

- **Day 3 (stepped gable):** the steps, the finial ball and the wing ends (a ball at each corner, a scroll at each foot of the gable) are cut from the art and extruded (`STEPS_3`, `FINIAL_3`, `WINGS_3`, via `fronts.extrude_pieces`, which day 13 now uses too). The wall is to the cornice at v 0.305. The skyline error falls from 0.021 to **0.002** (90th percentile 0.005). 22 003 triangles. [Before and after](2026-12-03-advent-building-detail/day3-before-after.png).
- **Day 8 (temple):** a new kind, `pediment`. The art is now at uniform scale: the body grows from 5.4 m to 6.76 m (the art was squashed to 0.79 before), which no plaque in the wide shots is hidden behind. The wall goes to the cornice at v 0.155, and the pediment triangle is cut from the art and stands 0.35 m deep, with a gable roof behind ridged at its apex. The plaque moves to its medallion at 4.16 m. Skyline error **0.002**. 22 012 triangles. [Before and after](2026-12-03-advent-building-detail/day8-before-after.png).
- **Day 12 (station):** the old arch was a parabola. It is now the traced skyline (`ARCH_12`): the corner towers, the glazed shed's arch with its two ribs, and the pediment. Strips cut from the art stand 0.3 m deep on the wall top (v 0.147), with a barrel roof of the same profile behind. The tracer drops features under 27 px wide here (`ARTS` third field), so the thin iron cresting is not part of the skyline. Skyline error falls from 0.010 to **0.003**. 22 632 triangles. [Before and after](2026-12-03-advent-building-detail/day12-before-after.png).
- **Day 17 (conservatory):** the trace shows a flat top (v at most 0.012), so the glazed low roof stays. The only fault left was scale: 7.6 m tall for 8 m wide. The body is now 8.0 m, with the plaque on the medallion at 5.04 m. Skyline error **0.004**. 22 632 triangles. [Before and after](2026-12-03-advent-building-detail/day17-before-after.png).
- **Day 19 (library):** the trace is flat: the frieze is at v 0.014 and the pilaster caps reach v 0. The art had been squashed to 0.80; the body grows from 7.2 m to 9.0 m and the plaque moves onto the medallion at 7.2 m. The 13 cm pilaster caps are not cut out. Skyline error **0.0095**, just inside the 0.01 limit, with a 90th percentile of 0.015. No plaque behind it is hidden in any automatic wide pose. 22 648 triangles. [Before and after](2026-12-03-advent-building-detail/day19-before-after.png).
- **Day 14 (pagoda), option B (Will, 2026‑12‑04):** the 3D curved roofs stay, and they take the art's traced two-level silhouette. There are low side roofs, ridged at v 0.077 nearly to the ends with the corners turned up, and a raised central roof over u 0.275 to 0.725, ridged at v 0.029, with its eave on the low roof. A single gold finial reaches the top of the art; it replaces the two ridge posts, which stood 0.9 m above it. `fronts.silhouette_envelope` reads the top of everything modelled over each column. Its error falls from 0.045 to **0.005** (90th percentile 0.019). The roof is lower and less dramatic than before (rise 0.96 m, was 1.86 m), because that is what the art paints. The Phase 3 skirts are unchanged. 23 190 triangles, which includes the day 13 lancet relief (`1472e2539`), now in the level outputs for the first time. [Before and after](2026-12-03-advent-building-detail/day14-before-after.png).

## Questions for Will

| # | Question | Recommendation |
|---|---|---|
| ~~Q1~~ | A square art on a very wide body (day 12 station 10 × 4 m, day 17 conservatory 9 × 4 m, day 19 library 9 × 5.4 m) either **grows** the building to the art's proportions (about 8 m tall) or **crops** the art to a band. Some squashes read fine (day 24), so where is the line? | Grow 12 and 17, the worst. A crop would cut the painted roofline off. Leave a squash alone unless it visibly distorts, and judge the rest on the Phase 1 skyline mock-up. **Will: "GROWING".** |
| ~~Q2~~ | Most arts leave a blank round medallion for the plaque (7, 10, 14, 4, 6, 11, 13, 15 and others), but plaques sit at the old grey-box heights, on top of painted windows. Moving each plaque to its medallion changes the close-up camera framing. | Yes, move them; the close-up camera already derives from `plaque_centre`. **Will: "MOVING".** |
| ~~Q3~~ | Triangle target: about 30 000 (recommended) or up to 45 000. | Decide after Phase 0's measurement. **Will: about 35 000.** |
| ~~Q4~~ | Window relief on all 21 buildings with windows or only on the landmarks. | All; it is the largest part of "more polygons" and it is one checkbox. **Will: all** ("on all 20 non-cylinder buildings"; the count is 21 with windows once day 9's gatehouse is built). |
| Q5 | Day 9 is a square gatehouse in the art but a round tower in the model. | Rebuild it as the gatehouse; the plaque keeps its place on the front. |

## Verification

Run on 2026‑12‑16 at commit `4f2fcf4ca`, in the containers and on cast1.

1. `python3 -m pytest tests/test_advent_building_fit.py tests/test_advent_settings.py -q`: every non-cylinder body's face is the art's proportion within 1 %; every outline polygon is simple and closed; the Building detail row exists as a live checkbox; the new cells collide with no other mailbox; bevel, plinth, lean and yaw stay within their limits.

    ```text
    $ python3 -m pytest tests/test_advent_building_fit.py tests/test_advent_settings.py -q
    ERROR: file or directory not found: tests/test_advent_building_fit.py
    no tests ran in 0.00s
    ```

    **FAIL as written:** `test_advent_building_fit.py` never existed under that name. Its checks are in these files, and they pass:

    ```text
    $ python3 -m pytest tests/test_advent_fronts.py tests/test_advent_soft_bodies.py tests/test_advent_sides.py tests/test_advent_detail_lod.py tests/test_advent_settings.py -q
    ........................................................................ [ 24%]
    ........................................................................ [ 48%]
    ........................................................................ [ 72%]
    ........................................................................ [ 97%]
    ........                                                                 [100%]
    296 passed in 38.23s
    ```

    **PASS.** Proportion, outlines and yaw: `test_advent_fronts.py`. Bevel, batter, ridge sag, and the painting staying in place: `test_advent_soft_bodies.py`. The checkbox and the mailbox cells: `test_advent_settings.py`. The side walls: `test_advent_sides.py`.

2. `scripts/check-advent-24-buildings.py --capture-set --app` PASS on the default level, and `--looks 0` and `--looks 1` PASS with the new rows included.

    ```text
    $ python3 scripts/check-advent-24-buildings.py --capture-set --app
      ok   2026-12-01: doors shown open: 0 (want 0)
      ok   2026-12-01: closed card: 0 (want 0)
      ok   2026-12-01: finale tree: 0 (want 0)
      ok   2026-12-01: focus on today: 1 (want 1)
      captured /build/v2/app-dec01-wide.png
      ok   2026-12-12: doors shown open: 11 (want 11)
      ok   2026-12-12: closed card: 0 (want 0)
      ok   2026-12-12: finale tree: 0 (want 0)
      ok   2026-12-12: focus on today: 12 (want 12)
      captured /build/v2/app-dec12-wide.png
      ok   2026-12-24: doors shown open: 23 (want 23)
      ok   2026-12-24: closed card: 0 (want 0)
      ok   2026-12-24: finale tree: 1 (want 1)
      ok   2026-12-24: focus on today: 24 (want 24)
      captured /build/v2/app-dec24-wide.png
      ok   2026-11-15: doors shown open: 0 (want 0)
      ok   2026-11-15: closed card: 1 (want 1)
      ok   2026-11-15: finale tree: 0 (want 0)
      ok   2026-11-15: focus on today: 1 (want 1)
      captured /build/v2/app-nov15-wide.png
      ok   dream hold: doors shown open: 12 (want 12)
      captured /build/v2/dream-hold-frame.png
      ok   dream reveal5: doors shown open: 5 (want 5)
      captured /build/v2/dream-reveal5-frame.png
      captured /build/v2/app-keys-0-launch.png
      ok   door 12 surprise visible: 1 (want 1)
      captured /build/v2/app-keys-1-door12-open.png
      ok   door 12 stays open: 1 (want 1)
      captured /build/v2/app-keys-2-back-wide.png
      ok   padlock shown on 13: 1 (want 1)
      captured /build/v2/app-keys-3-future13-shake.png
      ok   door 13 still shut: 0 (want 0)
    PASS
    ```

    ```text
    $ python3 scripts/check-advent-24-buildings.py --looks 0      # after looks_build.sh 0
      ok   Terrace snow texture = 0: (textured, plain): (0, 1) (want (0, 1))
      ok   Terrace stone texture = 0: (textured, plain): (0, 1) (want (0, 1))
      ok   River ice texture = 0: (textured, plain): (0, 1) (want (0, 1))
      ok   Bank snow texture = 0: (textured, plain): (0, 1) (want (0, 1))
      ok   Roof texture = 0: (textured, plain): (0, 1) (want (0, 1))
      ok   Wood side texture = 0: (textured, plain): (0, 1) (want (0, 1))
      ok   Plaster side texture = 0: (textured, plain): (0, 1) (want (0, 1))
      ok   Painted facades = 0: (textured, plain): (0, 1) (want (0, 1))
      ok   Building detail = 0: cell: 0 (want 0)
      ok   some building has its windows lit on 12 December: True (want True)
      ok   door 1: (painted lit facade, plain lit windows): (0, 1) (want (0, 1))
      ok   door 2: (painted lit facade, plain lit windows): (0, 1) (want (0, 1))
      ok   door 3: (painted lit facade, plain lit windows): (0, 1) (want (0, 1))
      captured /build/v2l0/looks-0-wide.png
      captured /build/v2l0/looks-0-door12.png
    PASS
    ```

    ```text
    $ python3 scripts/check-advent-24-buildings.py --looks 1      # after looks_build.sh 1
      ok   Terrace snow texture = 1: (textured, plain): (1, 0) (want (1, 0))
      ok   Terrace stone texture = 1: (textured, plain): (1, 0) (want (1, 0))
      ok   River ice texture = 1: (textured, plain): (1, 0) (want (1, 0))
      ok   Bank snow texture = 1: (textured, plain): (1, 0) (want (1, 0))
      ok   Roof texture = 1: (textured, plain): (1, 0) (want (1, 0))
      ok   Wood side texture = 1: (textured, plain): (1, 0) (want (1, 0))
      ok   Plaster side texture = 1: (textured, plain): (1, 0) (want (1, 0))
      ok   Painted facades = 1: (textured, plain): (1, 0) (want (1, 0))
      ok   Building detail = 1: cell: 1 (want 1)
      ok   some building has its windows lit on 12 December: True (want True)
      ok   door 1: (painted lit facade, plain lit windows): (1, 0) (want (1, 0))
      ok   door 2: (painted lit facade, plain lit windows): (1, 0) (want (1, 0))
      ok   door 3: (painted lit facade, plain lit windows): (1, 0) (want (1, 0))
      captured /build/v2l1/looks-1-wide.png
      captured /build/v2l1/looks-1-door12.png
    PASS
    ```

    **PASS,** all three.

3. Captures of days 3, 7, 10, 14 and 24 at the wide shot and at the close-up, each beside its painted front, with the geometry registered to the art within 2 px of 1254.

    [![Days 3, 7, 10, 14 and 24: wide shot, close‑up shut and lit, painted front](../diagnostics/advent-building-detail-2026-12-16/landmarks.png)](../diagnostics/advent-building-detail-2026-12-16/landmarks.png)

    ```text
    $ python3 -m pytest tests/test_advent_soft_bodies.py -k 'painting_keeps_its_place or turned_to_the_viewer' -v
    collecting ... collected 132 items / 90 deselected / 42 selected
    tests/test_advent_soft_bodies.py::test_the_painting_keeps_its_place_and_its_scale[1] PASSED [  2%]
    tests/test_advent_soft_bodies.py::test_the_painting_keeps_its_place_and_its_scale[2] PASSED [  4%]
    tests/test_advent_soft_bodies.py::test_the_painting_keeps_its_place_and_its_scale[3] PASSED [  7%]
    tests/test_advent_soft_bodies.py::test_the_painting_keeps_its_place_and_its_scale[4] PASSED [  9%]
    tests/test_advent_soft_bodies.py::test_the_painting_keeps_its_place_and_its_scale[6] PASSED [ 11%]
    tests/test_advent_soft_bodies.py::test_the_painting_keeps_its_place_and_its_scale[7] PASSED [ 14%]
    tests/test_advent_soft_bodies.py::test_the_painting_keeps_its_place_and_its_scale[8] PASSED [ 16%]
    tests/test_advent_soft_bodies.py::test_the_painting_keeps_its_place_and_its_scale[9] PASSED [ 19%]
    tests/test_advent_soft_bodies.py::test_the_painting_keeps_its_place_and_its_scale[10] PASSED [ 21%]
    tests/test_advent_soft_bodies.py::test_the_painting_keeps_its_place_and_its_scale[11] PASSED [ 23%]
    tests/test_advent_soft_bodies.py::test_the_painting_keeps_its_place_and_its_scale[12] PASSED [ 26%]
    tests/test_advent_soft_bodies.py::test_the_painting_keeps_its_place_and_its_scale[13] PASSED [ 28%]
    tests/test_advent_soft_bodies.py::test_the_painting_keeps_its_place_and_its_scale[14] PASSED [ 30%]
    tests/test_advent_soft_bodies.py::test_the_painting_keeps_its_place_and_its_scale[15] PASSED [ 33%]
    tests/test_advent_soft_bodies.py::test_the_painting_keeps_its_place_and_its_scale[16] PASSED [ 35%]
    tests/test_advent_soft_bodies.py::test_the_painting_keeps_its_place_and_its_scale[17] PASSED [ 38%]
    tests/test_advent_soft_bodies.py::test_the_painting_keeps_its_place_and_its_scale[18] PASSED [ 40%]
    tests/test_advent_soft_bodies.py::test_the_painting_keeps_its_place_and_its_scale[19] PASSED [ 42%]
    tests/test_advent_soft_bodies.py::test_the_painting_keeps_its_place_and_its_scale[21] PASSED [ 45%]
    tests/test_advent_soft_bodies.py::test_the_painting_keeps_its_place_and_its_scale[22] PASSED [ 47%]
    tests/test_advent_soft_bodies.py::test_the_painting_keeps_its_place_and_its_scale[24] PASSED [ 50%]
    tests/test_advent_soft_bodies.py::test_every_painted_face_is_turned_to_the_viewer[1] PASSED [ 52%]
    tests/test_advent_soft_bodies.py::test_every_painted_face_is_turned_to_the_viewer[2] PASSED [ 54%]
    tests/test_advent_soft_bodies.py::test_every_painted_face_is_turned_to_the_viewer[3] PASSED [ 57%]
    tests/test_advent_soft_bodies.py::test_every_painted_face_is_turned_to_the_viewer[4] PASSED [ 59%]
    tests/test_advent_soft_bodies.py::test_every_painted_face_is_turned_to_the_viewer[6] PASSED [ 61%]
    tests/test_advent_soft_bodies.py::test_every_painted_face_is_turned_to_the_viewer[7] PASSED [ 64%]
    tests/test_advent_soft_bodies.py::test_every_painted_face_is_turned_to_the_viewer[8] PASSED [ 66%]
    tests/test_advent_soft_bodies.py::test_every_painted_face_is_turned_to_the_viewer[9] PASSED [ 69%]
    tests/test_advent_soft_bodies.py::test_every_painted_face_is_turned_to_the_viewer[10] PASSED [ 71%]
    tests/test_advent_soft_bodies.py::test_every_painted_face_is_turned_to_the_viewer[11] PASSED [ 73%]
    tests/test_advent_soft_bodies.py::test_every_painted_face_is_turned_to_the_viewer[12] PASSED [ 76%]
    tests/test_advent_soft_bodies.py::test_every_painted_face_is_turned_to_the_viewer[13] PASSED [ 78%]
    tests/test_advent_soft_bodies.py::test_every_painted_face_is_turned_to_the_viewer[14] PASSED [ 80%]
    tests/test_advent_soft_bodies.py::test_every_painted_face_is_turned_to_the_viewer[15] PASSED [ 83%]
    tests/test_advent_soft_bodies.py::test_every_painted_face_is_turned_to_the_viewer[16] PASSED [ 85%]
    tests/test_advent_soft_bodies.py::test_every_painted_face_is_turned_to_the_viewer[17] PASSED [ 88%]
    tests/test_advent_soft_bodies.py::test_every_painted_face_is_turned_to_the_viewer[18] PASSED [ 90%]
    tests/test_advent_soft_bodies.py::test_every_painted_face_is_turned_to_the_viewer[19] PASSED [ 92%]
    tests/test_advent_soft_bodies.py::test_every_painted_face_is_turned_to_the_viewer[21] PASSED [ 95%]
    tests/test_advent_soft_bodies.py::test_every_painted_face_is_turned_to_the_viewer[22] PASSED [ 97%]
    tests/test_advent_soft_bodies.py::test_every_painted_face_is_turned_to_the_viewer[24] PASSED [100%]
    ====================== 42 passed, 90 deselected in 4.96s =======================
    ```

    **PASS.** The test holds every painted corner of every square house within 0.00016 of the front’s width, 0.2 px of 1254, so the 2 px are met by a factor of ten. The frames, the plaque and the side walls stand on the same outline.

4. `task build-advent-apk`, then a 30 s cast1 profile with default settings and with Building detail off, for the cost of all the details together; the default stays above 45 fps or Building detail defaults off.

    ```text
    $ task build-advent-apk
    BUILD SUCCESSFUL in 5s
    ```

    ```text
    $ python3 scripts/advent-sky-fps.py --set detail --window 72 recipe > detail.json      # then task chromecast:submit, three launches of each build
    $ python3 scripts/advent-sky-fps.py --set detail --window 72 analyse DIR
    new-1 on=32.2 Building detail off=40.0 on=30.0
    new-2 on=31.5 Building detail off=40.5 on=40.3
    new-3 on=32.3 Building detail off=40.3 on=30.0
    ```

    The 45 FPS in this step is out of date: the level now runs at a locked 30 FPS, and the line it has to hold is 30 (coordinator, 2026‑12‑16). Against the old 45 FPS line it would fail.

    **PASS for the new build, against 30 FPS.** Three launches of `advent-4f2fcf4ca.apk`, each 72 s of the defaults (Dusk, snow, moving camera), then Building detail off, then on again; `installed_sha256` `e9509eb2…` each time (jobs J‑9fe17b13d0c9, J‑06c9a6684a98, J‑5530edf59ce1). The default holds 30 FPS: 32.2, 31.5 and 32.3 in the first window, 30.0 and 30.0 in the last. Building detail off gives 40.0, 40.5 and 40.3, so all the details together cost about 8 ms a frame. In the first window about 3 % of the frames came one refresh late (50 ms).

    The 40.3 for "on" in `new-2` does not count: the second set of key presses missed the form and steered the camera instead (its last picture is a zoomed-in day 20 with plain side walls), so Building detail was still off.

    **NOT MEASURED: the previous build in the same session.** The comparison run J‑b941745de8c6 lost cast1 at 23:52 on 2026‑12‑16, when the PC changed Wi‑Fi network, and the one readd allowed did not bring it back. So there is no figure here for how much slower the new build is than `advent-923a157cb.apk`.

5. The Pixel and the tablet launch the release build once they are lent.

    ```
    J-40dbcd74458c install: installed_sha256 811d875c482e58ef… (advent-roof-tops.apk), status verified
    J-8eb9ea6a31b3 touch session, Pixel 8 Pro, Android 17, 2244 x 1008: completed
    frame rate counter in six pictures: 123.9  122.7  143.7  98.4  118.7  87.9
    ```

    **PASS on the Pixel, 2026‑12‑17; NOT RUN on the tablet** (unreachable). The whole village is drawn, the Settings button opens the form, its first page fits the screen, and Cancel returns to the village. The install job itself ended as `install-foreground-changed`: another app came to the front after the file was verified. Not shown: that a swipe turns the view, because the camera was moving by itself. A tap on a house did nothing visible.

    <img src="2026-12-03-advent-building-detail/pixel-first-launch.png" width="700">


### Checklist

- [x] **Steps recorded.** Steps 1 to 4 above, with raw output. Step 5 was run on the Pixel 2026‑12‑17, not on the tablet.
- [x] **Tests.** `test_advent_sides.py` and `test_advent_soft_bodies.py` are new, `test_advent_fronts.py` is updated. All 22 Advent test files pass in the container: 427 tests. `verify_advent_24_buildings_forth.py`: 35 928 frames, 0 mismatches.
- [x] **Regression guard.** The pale beam on day 8's left corner: `test_every_painted_face_is_turned_to_the_viewer` failed on days 6, 8, 9 and 14 before the fix and passes after.
- [x] **Baseline failures.** None in the Advent tests. Seen before and after this work: a thin dark curved line in the sky at the left end of the orbit. Not part of this plan.
- [x] **Generated files fresh.** Both levels were rebuilt from the committed sources: 37 774 triangles each. A rebuild changes only the `.blend` files, which Blender never writes the same way twice.
- [x] **Real target.** cast1, jobs J‑9fe17b13d0c9, J‑06c9a6684a98 and J‑5530edf59ce1, three launches.
- [x] **Before and after evidence.** [Wide shot](../diagnostics/advent-building-detail-2026-12-16/before-after-wide.png), [left end](../diagnostics/advent-building-detail-2026-12-16/before-after-orbit-left.png) and [right end](../diagnostics/advent-building-detail-2026-12-16/before-after-orbit-right.png) of the camera's range, the same evening and pose; [cast1's own picture at the defaults](../diagnostics/advent-building-detail-2026-12-16/cast1-default.png).
- [ ] **Shared state restored.** In part. `advent-923a157cb.apk` is registered again, and was installed on cast1 and verified by `installed_sha256` `2af66aff…` (job J‑b941745de8c6). That job lost the device afterwards, so the app in the foreground and a few temporary files are still to be put back; the coordinator does that at the next readd. The settings were never saved: each launch started with Building detail on.
- [x] **Docs.** This plan, the level's [README](../../wflevels/advent_24_buildings/README.md), the header of `scripts/advent-sky-fps.py`.
- [x] **TODO.** The item says what is left: the review, Will's look, step 5.
- [x] **Commits.** Branch `advent-building-detail`, pushed, not merged. `257ba0f8a` was merged into it from `2026-new-level`, because the Android engine does not compile without it.
- [ ] **Cleanup.** Open until the branch is merged: the worktree stays for the review.

**Not verified:**

- The frame rate of the previous build beside the new one (step 4).
- The tablet (step 5), dropped 2026‑12‑19 by Will's decision: the Pixel passed the same step with the same build. On the Pixel: steering the view by touch.
- The cause of the second press of OK that did not open the settings on cast1 (see "The second set of keys"): its own TODO item since 2026‑12‑19, not shown to come from this work.
- Detail LOD and the mip maps on the TV: the LOD was captured in the desktop engine only (see the 2026‑12‑19 note on the 97 m cutoff); the look on cast1 is listed under Not verified in the [night-sky plan](2026-12-13-advent-night-sky.md).
- The Dream on a device. The Dream level is built from the same sources, with the same 37 774 triangles, and passes the desktop capture set.
- Frame rate during a door's close‑up or with the stars on. The default view was measured: Dusk, snow, moving camera.
- Will has not seen any of this yet.

## Not in scope

New textures, new surprises, the plaque swing or the camera rig (other than the plaque move in Q2), and the mapping of the three cylindrical towers (5, 20, 23).

### Days 20 and 23: the windmill's cap and the lighthouse's top

**2026‑12‑04.** Will: day 20 "comical", day 23's roof "non-sensical". **Day 20** was a flat-topped cylinder under the generic cottage gable (the gable rule only excluded the other cylinders), with the sails hovering 1.84 m above it. It now has a conical cap (radius `w/2 + 0.25`, 2.8 m high, starting 0.45 m below the tower top, 16 sides, no snow tint) and the sails hub stands on its front, 1.0 m above the tower top, on a short axle (`buildings.WINDMILL_HUB_DZ`; the director only turns the sails, so nothing else changed). **Day 23**'s dark box and brown cone gave way to a gallery ring, a glowing lantern room and a red cone with a gold ball. About 90 triangles in all (34 938 for the level). [before and after](../diagnostics/advent-building-detail-2026-12-03/roofs-20-23-before-after.png). Regression test: `tests/test_advent_roofs.py`.

**Day 3's roof (Will, 2026‑12‑04: "your roof goes to the ends of the buildings rather than the steeper slope the roof should be ... make sure roof is entirely behind the front, otherwise we see thru to the forest along the top/roofline ... you might need to add some geometry to cap the tops of the sides").** The old roof was a shallow 21° gable running out to the ends of the house with eaves 0.3 m beyond the walls; the stepped plate's silhouette drops to the wall top outside its widest step (±1.64 m), so the straight roof line showed above the lower steps as a dark diagonal and the open wall tops let the forest through. Now the roof is a **45° gable wholly behind the plate**: eaves on the wall tops 0.14 m inside the widest step (±1.5 m), ridge 6.36 m under a 6.71 m central step, no overhang, with a **flat cap on each wall top** outside the eaves and the back gable closed (`fronts.stepped`, `STEPPED_PITCH`, `STEPPED_EAVE_INSET`). [before and after](../diagnostics/advent-building-detail-2026-12-03/day3-roof-before-after.png). Regression test: `test_day_threes_roof_is_steep_wholly_behind_the_stepped_front_and_capped` (the roof's profile stays inside the stepped silhouette with a margin).

### Capture check of day 13's frames and day 3's roof (2026‑12‑04)

Desktop engine, December 13 and December 3 at 18:00, built from `37941ee04` (`capture_day13.py --day N`, and `capture_steer.py` for the two ends of the azimuth range). Captures are in [diagnostics/advent-building-detail-2026-12-03](../diagnostics/advent-building-detail-2026-12-03/): `check-day13-front-lit.png`, `check-day13-close.png`, `check-day3-front.png`, `check-day3-azimuth-end-a.png`, `check-day3-azimuth-end-b.png`.

| Item | Result |
|---|---|
| Day 13's pointed window frames | PASS: every frame follows its lancet top, sits flush on the front, no z‑fighting at the dollied front or the close-up, and they read at the wide shot (the lit windows show the pointed heads). |
| Day 3's roof from the front and from both ends of the azimuth range (±40°) | PASS: the roof stands wholly behind the stepped plate, nothing of the forest shows through along the roofline, and the flat caps cover the tops of both side walls; the closed back gable is not visible from these views, so it stays covered by the geometry test only. |
| Caps snow‑white or not | Judgment call, no change made: the caps take the slate material like every other roof. A snow-white cap would be the only snow on a roof in the village, and the step edges already carry painted snow; recommendation is to leave them slate. If wanted: move the two cap quads in `fronts.stepped()` from `fit.roof` to a snow material and rebuild; no triangles change. |

### Day 3 is a row of three houses (2026‑12‑04)

**Will, 2026‑12‑04:** "that house is waaaaay too wide, make it 40% the current width and place 3 of them in a row together like touching (cuz rowhouse)". Each house is now the whole art squeezed across to 40% of its old 7.0 m width (2.8 m, `fronts.row_xscale`), height unchanged; three stand touching across the same slot (8.4 m, `layout.BODY[3]`, inside the 9.4 m limit). Every house has its own stepped gable, its own 45° roof wholly behind it and its own caps, and the back gables are closed; the plaque stays on the middle house, and no window frames are built behind it. The squeeze makes the painted windows narrow (about 0.3 m); repainting the art as a narrow front would fix that and is a texture job, not done. Cost: +264 triangles for the fit and +240 for the window frames (before the plaque's exclusions), about 35 400 for the level against the 38 000 cap.

[![day 3 as a row of three houses, wide shot](../diagnostics/advent-building-detail-2026-12-03/day3-row-houses-wide.png)](../diagnostics/advent-building-detail-2026-12-03/day3-row-houses-wide.png)
[![day 3's row of houses, plaque open, windows lit](../diagnostics/advent-building-detail-2026-12-03/day3-row-houses-close-lit.png)](../diagnostics/advent-building-detail-2026-12-03/day3-row-houses-close-lit.png)

### Day 7's roof (2026‑12‑04)

**Will, 2026‑12‑04:** days 10, 14 and 24 good; "day 7 roof has topology issues, afaict, but it's hard to zoom in on that building". Enlarged engine close-ups ([before](../diagnostics/advent-building-detail-2026-12-03/day7-roof-before.png), [after](../diagnostics/advent-building-detail-2026-12-03/day7-roof-after.png)) showed: the two dormer boxes stood 0.7 m back on the slope, higher than the painted dormers, whose window frames showed under them (now `DORMER_SETBACK` 0.42 m, tested against the painted windows); the cross gable's two side slopes are seen edge-on from the front and their roof texture aliased into a shimmering dark strip (now plain slate); the chimney's snow cap was a snowy box and grew cones (now `snowy=False`). The stack of white cones above the chimney is the rising smoke effect, not geometry. 37 753 triangles. APK `f0a5bc58…`.

**Will's confirmations on the tablet, 2026‑12‑04:** day 3 ("ok", as a row of three houses), days 10, 14 and 24 ("good"), day 7's roof ("looks good"). Not yet confirmed by him: days 8, 12, 13, 17 and 19 (revised earlier), and the three towers (5, 20, 23).

### Days 20 and 23, again (2026‑12‑04)

**Will, 2026‑12‑04:** "day 23 addition is missing a texture", then "you could just get rid of the new top, too, it's already a very tall building", and "dome on 23 looks comically small": the lighthouse's added gallery, lantern, red cone and gold ball are **removed**; the tower ends flat after its two red bands, as the art shows (`test_the_lighthouse_has_its_two_red_bands_and_no_new_top`). And "why is windmill not spinning?": it did turn, once every 30 s, 12 degrees a second (two engine captures 5 s apart show the sails 60 degrees on), which reads as stuck; `layout.WINDMILL_PERIOD` is now 10 s. If the tablet's Ambient motion checkbox is off, the windmill, water wheel, smoke and train all stand still.

### Roof texture scale (2026‑12‑04)

**Will, 2026‑12‑04: "roof textures are scaled too big on roofs".** The slate texture was mapped 0 to 1 across each whole roof face, so a 9 m roof showed about six slates across (1.5 m each) and a small roof small ones. It is now mapped at a fixed physical scale, `ROOF_TILE_M` 3.5 m a repeat (the engine repeats UVs above 1), on every roof, so the slates are about 0.65 m wide and 0.4 m high everywhere. This build used a 128 px tile with level-zero filtering to limit shimmer on pans. The current [Advent texture list](../../wflevels/advent_24_buildings/textile.flags) includes `rooftiles.tga` for mipmapping. Recheck pans with the live switch when changing resolution. APK `d24b2798…`.

### Day 5's crown and day 20's cap take textures (2026‑12‑05)

**Will, 2026‑12‑05: "fix": day 5's crenellated crown flat grey-brown, not stone; day 20's conical cap flat brown, but the art shows shingles.** The review of days 8, 12, 13, 17, 19 and the three towers found nothing else: their fronts are clean at the wide and dollied views. A face can now be routed to a textured actor (`Geo.face(tex=...)`; the two actors have no checkbox, as the faces had no plain twin): the day 5 parapet and merlons use the keep's stone (`stone-concept.png`, 2.5 m a repeat), the windmill's cap the weathered planks (`wood-concept.png`, 1.6 m a repeat, horizontal rows up the cone). The shingles are blue-grey rather than the art's warm grey-brown, the nearest texture the level has. 37 659 triangles; APK `05a9ce83…`.
