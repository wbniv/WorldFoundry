# Cloudgate Gompa layout 3: the village is the climb

**Status:** built in the level 2026‑12‑15 (Will: “implement”); **done 2026‑12‑17**: Will accepted 27 fps at Dusk. · **Level:** `monastery_village` · **Replaces:** the terraces, village lanes and winding stair of [layout 2](2026-12-03-gompa-layout-and-paths.md)

Will, 2026‑12‑15: “instead of having rows of houses on terraces which then leads to stairs, have the houses and prayer beads all be part of the inclined path (use stairs sparingly) … connect to top level better than current … just come at it on just 1 side, not a corner.” Earlier the same day, on a first sketch: “not such a smooth, S shape. more jagged and organic”, and “consider how people and animals walking up will fit the whole way, including the top.” I read “prayer beads” as the prayer wheels.

## In short

- **One lane, 129 m, from the lowest house to the monastery.** It climbs 17.5 m at about 1 in 7, with **no steps at all**.
- **Every house opens onto that lane.** 24 sites, 12 on each side, each turned its own way and set back its own distance. The pack yak’s byre is on it too, just before the second big turn.
- **108 prayer wheels climb with it**, one full *mala*, always on your right going up.
- **The lane meets the monastery square on, in the middle of its west side**, through a roofed gate. The corner entrance and the stair go away.
- **Cliff, waterfall, bridge, stable, hall, clock and hour show stay where they are.**

[![Wireframe of the whole climb](2026-12-15-gompa-village-climb/climb-3d.png)](2026-12-15-gompa-village-climb/climb-3d.html)

The wireframe is live: open [climb-3d.html](2026-12-15-gompa-village-climb/climb-3d.html) to orbit it, jump between cameras, change Houses, and watch a loaded yak and two villagers walk it.

## Placement, from above

![Measured plan](2026-12-15-gompa-village-climb/plan-wireframe.svg)

The lane starts at the low south-west end and zigzags up the ridge in three uneven runs, kinking every 5 to 8 m. There are only two big turns; both are widened into paved bays about 4.5 m across. The ground between runs is open hillside for the grazing yaks, boulders and shrubs.

## The climb, pulled out straight

![Unrolled section](2026-12-15-gompa-village-climb/section.svg)

Each house floor is level with the lane at its own door, so nobody climbs steps to get home. Uphill houses are dug into the bank; downhill houses stand on a stone foundation, 2.3 m at the tallest. The last 8 m before the gate is the steepest stretch, at about 1 in 5.

## The top: one side, roofed

![Arrival today and proposed](2026-12-15-gompa-village-climb/arrival.svg)

**What is wrong today.** The stair reaches the court at its south-west corner, so every walker makes two quick kinks to get round it. The rock under the stair is an open strip with no lid, which is why you can see in.

**What replaces it.** The last 8 m runs due east to a *kani*, the walk-through gateway with a small chorten on top that stands at the edge of Himalayan villages. Its walls go down into the rock and its roof covers the join. The hillside is one closed surface that meets the cliff all along the west side, so there is no opening to look into. Inside, walkers make one easy turn north on open court and go straight in at the hall’s existing west door.

| From below, at the gate | From the court |
|---|---|
| [![Gate wireframe](2026-12-15-gompa-village-climb/gate-wire.png)](2026-12-15-gompa-village-climb/gate-wire.png) | [![Gate from the court](2026-12-15-gompa-village-climb/court-blocks.png)](2026-12-15-gompa-village-climb/court-blocks.png) |

## What the TV shows

| Still view, 24 houses | Still view, the default 14 houses |
|---|---|
| [![Still view wireframe](2026-12-15-gompa-village-climb/still-wire.png)](2026-12-15-gompa-village-climb/still-wire.png) | [![Still view blocks](2026-12-15-gompa-village-climb/still-blocks.png)](2026-12-15-gompa-village-climb/still-blocks.png) |

| On the lane | Journey stop 3 |
|---|---|
| [![On the lane](2026-12-15-gompa-village-climb/lane-blocks.png)](2026-12-15-gompa-village-climb/lane-blocks.png) | [![Journey stop 3](2026-12-15-gompa-village-climb/journey3-blocks.png)](2026-12-15-gompa-village-climb/journey3-blocks.png) |

**The Still camera has to turn.** From today’s position much of the climb is outside the picture. Turned west and raised 8 m, it shows 16 of 24 roofs instead of 12, and a walker for 71 % of the climb instead of 43 %. The dial stays 10.5 % of the picture height, above our 10 % minimum. Journey stops 1, 2 and 3 move with it; stops 4 to 7 and the hour-show cameras do not. “Still camera as shipped” in the live wireframe shows the difference.

## Does everyone fit?

These checks run on the real level numbers ([layout_data.py](2026-12-15-gompa-village-climb/layout_data.py) reads the level’s own `layout.py`).

| Check | Result |
|---|---|
| Slope | 13.6 % on average; single stretches run from 9 % to 21 % |
| Ground under the lane | solid the whole way, within 14 cm at both edges |
| Loaded yak, every corner | stays on the paving; 1.0 m from the nearest house, 0.6 m from the nearest wheel |
| Yak passing a villager | 1.1 m to spare in the 2.8 m lane |
| Loaded yak through the gate | 0.78 m clear on each side |
| Loaded yak into the hall | 0.28 m from the nearest wheel (this is the tightest spot) |
| Houses | no overlaps; the bank behind a house never reaches its eaves |
| Time to climb | villager 154 s from the bottom, pack yak 91 s from the byre; nobody is on the court during a show |

The yak check uses the pack yak at its level size, 2.07 m long, with a load 1.17 m wide. It tests the footprint, not the animated legs or horns; the engine run below covers those.

## What changes in the level

```mermaid
flowchart LR
    A["layout.py<br/>lane, houses, wheels,<br/>gate, cameras"] --> B["town.py<br/>hillside, paving,<br/>gate, foundations"]
    A --> C["paths.py<br/>one lane, door spurs,<br/>court route"]
    A --> D["timeline.py and director<br/>trips, wheel turns,<br/>Journey stops"]
    B --> E["build.sh<br/>checks, then the level"]
    C --> E
    D --> E
    E --> F["Desktop captures"] --> G["cast1: look and FPS"]
```

| Part | Today | Layout 3 |
|---|---|---|
| Ground | nine flat terraces with stone fronts | one sloping hillside, broken rock away from the lane |
| Way up | 60-step stair plus village flights | one inclined lane, no steps |
| Houses | 24 sites on terraces | 24 new sites on the lane; the Houses setting (0 to 24, default 14) is unchanged |
| Prayer wheels | 30 on the stair, 34 on the court | 108 on the lane, 20 on the court; still one On/Off setting |
| Court’s west wheel row | 15 in an unbroken row | 2 remain; the other 13 make way for the gate and the yak |
| Entrance | open corner | roofed gate, 2.8 m wide, 3 m headroom |
| Flag poles, grazing yaks | on terraces | moved to the slope |

No engine change is needed. Walkers already follow sloping paths on today’s stair.

## Risks

- **Frame rate.** Today’s terraces are big flat faces, and Gompa already runs near 30 fps on cast1. A sloping hillside has more triangles, and there are 64 more wheels. The drawing’s 1 m grid is a placeholder: the build should use larger facets away from the lane, keep mip levels, and be measured on cast1 before it ships.
- **Texture on a slope.** The terrace earth and stone textures need new mapping so the stone does not smear down the banks.
- **The kani** comes from my general knowledge, not a checked source. Find a source and a reference photograph before modelling it.

## Build order

1. Move the new numbers into the level’s `layout.py`, with these checks as tests.
2. Hillside, lane and gate. Capture the Still view and the gate from above.
3. Houses, byre, foundations, washing lines, chimneys, lamps.
4. Prayer wheels and their turning; walkers on the new routes; timetable.
5. Cameras, flags, grazing yaks, boulders and shrubs.
6. Textures, then cast1: look, frame rate, install.

## Built

What the engine shows, at 24 houses:

<a href="2026-12-15-gompa-village-climb/engine/still-24.png"><img src="2026-12-15-gompa-village-climb/engine/still-24.png" width="700" alt="Still view with all 24 houses"></a>

Changes from the placement plan, each found by a check:

- Two grazing yaks stood against houses H13 and H14; they moved to open ground.
- The *kani* follows photographs of the gates at Ghap and Kagbeni (links in the [level README](../../wflevels/monastery_village/README.md)): two slab roofs, a painted ceiling, a small chorten on top.
- The Still view looks 2.5 m higher, so the tower top is in frame.
- 128 prayer wheels in all: 108 on the climb, 20 at the hall.

## Verification

1. The level’s layout and path tests pass with every check in the table above, at Houses 0, 14 and 24.

    ```
    $ scripts/in-linux-container.sh python3 -m pytest -q tests/test_monastery_layout.py tests/test_monastery_props_on_ground.py tests/test_monastery_village.py tests/test_gompa*.py
    FAILED tests/test_gompa_about.py::test_the_touch_form_draws_the_about_row_from_the_real_catalog_and_card
    1 failed, 92 passed, 25 skipped in 79.58s (0:01:19)
    $ scripts/in-linux-container.sh python3 tests/verify_monastery_village_forth.py
    5831 frames; worst position 0.930 mm, rotation 9.00e-05 rev, fin-deform 4.76e-05; 0 mismatches
    $ scripts/in-linux-container.sh python3 tests/forth_dict_usage.py
    dictionary: 2118 bytes before the director, 104429 after; director 102311 bytes; 26643 of 131072 left
    ```

    **PASS.** The checks now cast rays at the meshes the level draws, instead of at footprint boxes. The one failure, the About touch form, also failed before this work: the trimmed worktree has no built `libwf_attr_edit.a`.

    Run again after the dial, bridge and flag fixes, now with no test skipped (the 25 skipped above needed tools this worktree had not built, and two of them failed once they ran; both faults are fixed, see step 7):

    ```
    3 failed, 140 passed in 233.30s (0:03:53)
    $ scripts/in-linux-container.sh python3 -m pytest -q tests/test_gompa_review.py tests/test_monastery_layout.py
    34 passed in 55.59s
    $ scripts/in-linux-container.sh python3 tests/verify_monastery_village_forth.py
    5831 frames; worst position 0.930 mm, rotation 9.00e-05 rev, fin-deform 4.76e-05; 0 mismatches
    ```

    The three: the About touch form as before, and two in `test_gompa_review.py` that pinned the old washing lines, updated and passing in the second run.

2. In the engine, a camera above and behind the gate sees no gap or hollow at the join.

    <a href="2026-12-15-gompa-village-climb/engine/gate-from-court.png"><img src="2026-12-15-gompa-village-climb/engine/gate-from-court.png" width="700" alt="The gate from above the court"></a>

    <a href="2026-12-15-gompa-village-climb/engine/gate-from-lane.png"><img src="2026-12-15-gompa-village-climb/engine/gate-from-lane.png" width="700" alt="The gate from the lane, with a villager walking in"></a>

    **PASS.** `test_no_sky_shows_round_the_gate` and `test_the_gate_is_roofed_and_its_floor_has_no_gap` check the same from five cameras.

3. An engine recording follows the loaded pack yak from the byre to the hall door: no foot off the ground, no part through a wall, wheel or gate.

    [![The pack yak, followed](2026-12-15-gompa-village-climb/engine/follow-yak.png)](2026-12-15-gompa-village-climb/engine/follow-yak.mp4)

    **PASS.** [Recording](2026-12-15-gompa-village-climb/engine/follow-yak.mp4): one engine frame every 2 s, 55 in all, sped up 8 times. In a few frames the camera itself is inside a house or the gate. `test_every_walker_stands_on_the_drawn_ground` and `test_no_walker_passes_through_anything` check the whole path every 0.3 m.

4. The same for a villager from the lowest house, through the gate and round the kora.

    [![The villager, followed](2026-12-15-gompa-village-climb/engine/follow-vil.png)](2026-12-15-gompa-village-climb/engine/follow-vil.mp4)

    **PASS.** [Recording](2026-12-15-gompa-village-climb/engine/follow-vil.mp4): 113 frames, made the same way.

5. Stills from the Still view and all seven Journey stops, day and night; the dial is at least 10 % of picture height.

    <a href="2026-12-15-gompa-village-climb/engine/journey-day.png"><img src="2026-12-15-gompa-village-climb/engine/journey-day.png" width="700" alt="Journey stops by day"></a>

    <a href="2026-12-15-gompa-village-climb/engine/night-and-show.png"><img src="2026-12-15-gompa-village-climb/engine/night-and-show.png" width="700" alt="Still view and Journey stops by night, and the show"></a>

    **PASS.** `test_the_still_view_shows_the_dial_large_enough`. The rings at the rim of the cloud at stop 5 were there before this change.

6. The hour show is unchanged from its cameras.

    **PASS.** The last row of the sheet above, and `test_the_show_keeps_the_dial_and_dancers_in_clear_sight`: no sightline blocked, dial ≥ 20 %, dancers ≥ 8 %. The gate is new at the left of the wide shots.

7. cast1: presented frame rate over the whole Journey, before and after, same settings.

    Presented frames, one whole Journey (300 s after a 40 s warm-up), default settings, 2026‑12‑15 between 17:55 and 18:15, the same engine, each level alone in the app:

    ```
    | Set | runs | fps | p50 ms | p95 ms | p99 ms | worst ms | missed % | PSS MiB | GL mtrack MiB | thermal |
    | ev-J-8995d1cdfc34 (layout 2) | 1 | 12.34 | 83.42 | 116.78 | 133.47 | 150.2 | 100.0 | 225.6 | 114.5 | 0 |
    | ev-J-5ce530ad1839 (layout 3) | 1 | 11.99 | 83.42 | 116.78 | 133.47 | 200.2 | 100.0 | 189.7 | 110.0 | 0 |
    ```

    **FAIL against the 30 fps floor, before and after.** The layouts cost the same within 0.4 fps. On 2026‑12‑06 the level presented 29.7 fps in the Still view and 22.8 to 30.0 on the Journey ([summary](../investigations/2026-12-12-gompa-30-fps-and-snow-summary.md)), so either something since then slowed it or the dusk and snow of this run cost far more than that day's scene; not found yet. Layout 3 also put two images without mip levels on its largest surfaces (`flagstones`, `granite`). They have them now, with the walls, roofs and dial, and it did **not** raise the frame rate (J‑5fb9f9b3499f, one run):

    ```
    | ev-J-5fb9f9b3499f (layout 3, mips) | 1 | 11.05 | 83.42 | 116.78 | 150.15 | 350.4 | 99.9 | 204.7 | 121.2 | 0 |
    ```

    So texture sampling is not what holds it near 12 fps today. The mips stay because the dial and the stone read better from a distance; they cost about 11 MiB of GPU memory. Next: a `--frame-profile` run to split CPU from the rest, and the 2026‑12‑04 and 2026‑12‑12 builds on cast1 to find when it slowed.

    **Night runs, 2026‑12‑15 23:38 to 2026‑12‑16 00:11 (after Will's look):** the 12 fps belongs to dusk, not to layout 3.

    - **On screen** (profile jobs, Journey, night): today's level 29.84&nbsp;fps (J‑81cfbef950b6), and the very APK that gave 11.99 at 18:00 now gives 29.95 (J‑1c171cff03ac). 86&nbsp;% of frames last two refreshes. At 18:00 the same APK's frames lasted four to six refreshes, and its screenshots show dusk: the clouded pink sky, counter 8 to 9.
    - **Engine windows** (`--frame-profile`, one-level probes on the Clocks app `d5eac20ea`, 200&nbsp;s each), from the logcats:

    ```
    | Run | windows | CPU ms a frame: median p50 (p95) | worst window p95 | frames a window (median fps) | update p50 | render p50 | triangles | draws |
    | today's level, J‑f7d0c13b9ab6 | 37 | 29.10 (33.23) | 39.81 | 130–150 (28.8) | 4.90 | 24.30 | 36 040 | 309 |
    | level of 2026‑12‑05 (20365e1f0), J‑f295e242d07d | 38 | 29.95 (35.97) | 47.15 | 108–150 (27.6) | 3.67 | 26.37 | 37 543 | 316 |
    | level of 2026‑12‑13 (e65931d63), J‑4ef196422d03 | 37 | 24.11 (28.98) | 36.56 | 140–165 (29.8) | 3.84 | 20.36 | 34 196 | 235 |
    ```

    At night layout 3 costs what the old layouts cost. Drawing is main-thread CPU, 19 to 28&nbsp;ms a frame, so the busiest stretches of the Journey (the court and cliff, about 40&nbsp;k triangles and 320 draws) dip to 26 to 28&nbsp;fps; the rest holds 30.
    - **Not found yet:** what dusk costs. Pinning Time of day to Dusk did not work in a test launch: the saved value read back 3, but the check job (J‑580b374e2feb) still drew the night sky: a one-level build starts through the engine's menu path, which does not apply saved settings (the full Clocks app does: it drew Day when Day was saved, J‑76682be7f1f8). Every run above installed the APK it names (`apk-installations.json`). Next: measure at a real dusk (about 18:00), with `--frame-profile`, to see whether the cost is CPU (render time rises) or the GPU (render time flat, frames slower), and then the sky and clouds that only dusk shows.
    - **Dusk, 2026‑12‑16 08:07 (Will: "don't wait for 18:00, just change time of day to dusk in level settings"):** a copy of the level with the settings object's Time of day default set to Dusk (one byte differs from the committed level, 0 → 3), and a control with Day (0 → 2), both run at the same morning hour. Each job installed its own APK (`installed_sha256` `eb929b72bd66…` and `0c9faa6aa754…`).

      | Profile job | Time of day | fps on screen | render p50 ms | draws | uploads (bytes) a frame | actors drawn | triangles |
      |---|---|---:|---:|---:|---:|---:|---:|
      | J‑caccd70340f0 | Dusk | 11.15 | 76.2 | 902 | 772 (1.93&nbsp;MB) | 119 | 46&nbsp;555 |
      | J‑da2c486bde21 | Day | 29.18 | 23.2 | 238 | 146 (0.58&nbsp;MB) | 90 | 31&nbsp;041 |
      | J‑f7d0c13b9ab6 (2026‑12‑15 23:38) | Local, night | 28.8 | 24.3 | 264 | 167 (0.58&nbsp;MB) | 96 | 31&nbsp;108 |

      **The cost is the dusk lighting, not the hour's activity, and it is on the CPU's render side:** update, director and actors take the same time in all three; render alone triples. Two candidates, not yet separated: (a) at dusk the day and warm sky domes (about 1&nbsp;500 triangles each) are both part-transparent, so every one of their triangles joins the engine's depth-sorted translucent queue (`backend_factory.cc` `Drain`), where each change of texture or opacity between neighbours breaks the batch; (b) at 18:06 not all houses' windows are lit, so lit windows use the per-house actors instead of the merged blocks. Next: count draws and uploads in a desktop engine run (the counts do not depend on the device) with the domes opaque, and with all windows lit, to see which one it is. The 200‑second check job (J‑8b95b4a6f66e) failed with `target-left-foreground`, cause not found; the profile job logged the same counters. cast1 was restored to `clocks-d5eac20ea` (J‑52373ae611ba, `installed_sha256` `8234a77650df…`) and its screensaver clock read back as `iceland_cuckoo_village` (J‑77a917185c97).

      **Which dusk content, 2026‑12‑16 (desktop engine in the `linux-test` container, Release, `WF_WALL_CLOCK=08:07:00`, 75&nbsp;s a run, first four windows skipped).** The counters do not depend on the GPU, and the desktop Day run matches cast1 (230 draws against 238). Each variant is the committed level with one change in a scratch copy ([`dusk-variants.sh`](2026-12-15-gompa-village-climb/dusk-variants.sh)):

      | Variant | draws | uploads a frame | upload bytes | actors drawn | triangles |
      |---|---:|---:|---:|---:|---:|
      | Day | 230 | 141 | 0.58&nbsp;MB | 89 | 30&nbsp;564 |
      | Dusk | 839 | 740 | 1.93&nbsp;MB | 105 | 36&nbsp;642 |
      | Dusk, day and warm sky layers hidden | 247 | 148 | 0.59&nbsp;MB | 103 | 30&nbsp;754 |
      | Dusk, day and warm sky layers at opacity 1 | 249 | 148 | 0.59&nbsp;MB | 105 | 36&nbsp;639 |
      | Dusk, every house's windows lit | 838 | 742 | 1.93&nbsp;MB | 102 | 36&nbsp;718 |

      **Found: the part-transparent sky domes.** At dusk the day dome (opacity = daylight) and the warm dome (0.85 × warm) are both between 0 and 1, so their 3&nbsp;000‑odd triangles go one by one through the engine's depth-sorted translucent queue, and the batch breaks at nearly every triangle: about 600 extra draws and uploads a frame. Drawn opaque, the same triangles cost nothing extra, so the layers themselves are not the cost; their transparency is. The windows are not it. In Local this happens for about an hour at each dawn and dusk (the crossfade); with Time of day set to Dawn or Dusk, all the time. A fix needs a choice: a level-side one (opaque domes, with the crossfade baked into a few precomposed dome textures) or an engine one (draw a whole translucent mesh that sits behind everything as one batch, outside the sort), which needs Will's permission.
      **Engine fix, 2026‑12‑16 (Will: "fix engine"):** a new material flag, `Material::BACKDROP` (4096, `wf_backdrop` in Blender, `backdrop=True` in `sky_dome.build`), tells the translucent queue in `backend_factory.cc` to draw that material's faces first and in submission order, one batch each, instead of depth‑sorting them face by face; the sky layers are submitted outermost first. Only Gompa opts in. `tests/test_translucent_queue.py` covers two nested domes whose faces alternate in depth, and fails with the ordering taken out. The same probe, the engine library rebuilt (installed hash checked):

      | cast1, 08:07 | fps on screen | render p50 | draws | upload bytes |
      |---|---:|---:|---:|---:|
      | Dusk before (J‑caccd70340f0) | 11.15 | 77.1 ms | 810 | 1.93 MB |
      | Dusk, backdrop skies (J‑864288b528d7) | 20.38 | 38.7 ms | 253 | 1.93 MB |
      | Day (J‑da2c486bde21) | 29.18 | 22.4 ms | 273 | 0.58 MB |

      The draws are back to Day's, but Dusk still streams 1.93 MB a frame: the part‑transparent dome triangles go through the per‑frame vertex stream, where opaque ones stay in the static‑mesh cache on the GPU. The rest of the gap is that stream and the blending of two full‑screen domes.

      **Stream or blend? 2026‑12‑16, three launches each, the same new engine:**

      | cast1, 08:07, Dusk | fps on screen | render p50 (3 launches) | upload bytes |
      |---|---:|---|---:|
      | backdrop skies, as committed (J‑a662ed2dcd23) | 19.99 | 41.7, 38.7, 39.7 ms | 1.93 MB |
      | the same domes drawn opaque (J‑44b8be1f77d1) | 27.65 | 26.4, 23.3, 26.9 ms | 0.59 MB |

      Opaque domes stay in the static‑mesh cache and cost about what Day costs (29.18 fps, one launch), so the stream is most of the gap and the blending little of it. Next (proposal, 2026‑12‑16): opacity applied at draw time instead of baked into the static mesh (so a fade is not a re‑bake, and two fades no longer demote an object to streaming for good), and backdrop runs drawn from the static‑mesh cache before the sorted queue; a per‑object sort class later, when another translucent object needs it.

      **Done as [Mesh mattes](2026-12-16-mesh-mattes.md), 2026‑12‑16,** which replaced the backdrop flag. Three launches each: Dusk 20.97 fps with the skies cached on the GPU but drawn first, then **27.18** with them drawn after the solid world, only where nothing covers them; Day 29.41. So there were two limits at about the same level, not mostly the stream, as written above: 44 ms of CPU a frame, and the GPU blending sky that the world then covered. Removing the first alone gained 1 fps.

      **Accepted.** Will, 2026‑12‑17: "27 fps at Dusk good enough to close it". Dusk 27.2 fps and Day 29.4, medians of three launches with test builds; the shipped Clocks app does not have the new sky drawing yet.
    - `wf.log` on the device keeps earlier runs, so read each job's `logcat.txt`, not its `wf.log`.

    **Fixed after Will watched it on cast1 (2026‑12‑15):** the twelve dark discs left over the dial's painted numerals; the bridge's first planks sunk in a ledge 1 m too long. Found on the way, in tests my earlier run had *skipped* because this worktree lacked `catalog`, `oas2oad` and `prep`: a prayer-flag string through house H4's roof, another through house H7 and the hillside (now strung along the lower village), and washing lines between houses 35 cm apart. Each has a test.

8. Added 2026‑12‑15 (Will: "i just don't want the camera seeing through or cutting thru walls/rocks/etc"): the camera as the director flies it, side trips included, for whole hours.

    ```
    Whole-hour camera: 3.76 m closest outside the hour show, at 22:26:47; hours (10, 11, 22, 23)
    ```

    **PASS**, and now part of every build (`clearance.whole_hours`): no surface crossed, at least 3 m of room outside the hour show. Layout 2's camera flew in through the hall wall at 3:12 past the hour and out at 3:15; layout 3 as first built crossed nothing but came within 0.95 m of the cliff at 17:13, inside the near plane. The old check sampled only the plain loop and the show. The side trips to the bridge and the gate were straight blends; they now bow out in front of the cliff and round the hall, and Journey stop 6 moved 3 m west. 31 500 sight lines over half an hour met no wall or rock from behind.

    On cast1 (2026‑12‑15), with the Clocks app built from `d5eac20ea`, where the bridge shot is retimed for the slower caravan (closest 3.17 m): Will, "camera ok". **PASS**

### Checklist

- [x] Tests: see step 1
- [x] Baseline failures noted: the two in `test_gompa_about.py` (files missing from the trimmed worktree)
- [x] Generated files rebuilt: `climb.json`, the level; a second build was byte-identical
- [x] Seen on cast1: Will watched it and reported the dial and the bridge (both fixed since; since installed, with the yak walk fix; Will: "camera ok"; Time of day: "time of day checks out")
- [x] Evidence saved: [engine/](2026-12-15-gompa-village-climb/engine/)
- [x] Device restored: the full Clocks app with its menu is back (J‑36e77f32371c)
- [x] Docs and level README
- [x] TODO
- [x] Commits
- [x] Worktree removed (`gompa-village-climb`); the frame‑rate work was done in `gompa-camera-route`

**Not verified:** the new sky drawing in a shipped Clocks app; the dial, bridge and flag fixes on the TV.

## Files

[render.sh](2026-12-15-gompa-village-climb/render.sh) rebuilds every drawing from [layout_data.py](2026-12-15-gompa-village-climb/layout_data.py), [draw.py](2026-12-15-gompa-village-climb/draw.py) and [climb-3d.template.html](2026-12-15-gompa-village-climb/climb-3d.template.html). The earlier sketch by a Codex session (`2026-12-15-gompa-inclined-village/`, uncommitted) is superseded: its route ran through the cliff and over empty air.
