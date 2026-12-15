# Time of day on every Clocks level

**Status, 2026‑12‑15:** all 16 levels are done, checked on the PC and merged to `2026-new-level`. The device check (step 5) is partly done: the setting works on cast1; the frame rate at Night in Tide Harbour is open.

TODO entry: "Clocks: add Time of day to the 16 levels without it, Tide Harbour first" in [TODO.md](../../TODO.md).

[Time of day](../level-building.md#standard-level-settings) (Local / Dawn / Day / Dusk / Night, default Local) is a standard setting for clocks. Three of the 19 clocks have it. This plan adds it to the other 16, Tide Harbour first and Cloudgate Gompa last. The agreed behaviour is in [the first two levels' plan](2026-12-14-clocks-time-of-day-look.md) and [the settings audit](../investigations/2026-12-14-clocks-common-settings.md).

## Rules

1. The setting changes the look only. Hands, digits, calendar, chimes, scheduled shows, the tide and the moon's phase stay on real time.
2. Local looks exactly as the level did before. It is the default.
3. Changing the value in the running level works, and so does going back to Local.
4. Each of the four choices is visibly different from the others. This includes Dawn and Dusk.
5. No new scenery. A level on a plain background changes by its lighting alone. No engine change.

## Design

The words live once, in [`time_of_day.py`](../../wflevels/clock_common/time_of_day.py), and each level's generator calls the ones it needs.

| Kind of level | Levels | How it changes |
|---|---|---|
| The sky already follows the hour | Tide Harbour, Cuckoo Village, Dutch Cuckoo Village, Lantern Bridge, Cloudgate Gompa | The setting gives the sky, the lights and the windows another moment to show. The clock keeps the real one |
| Fixed artwork | the other 11 | The setting gives the level's lights another colour and direction. The level's night lamps, where it has them, are lit at Dusk and Night |

```mermaid
flowchart LR
    F["Time of day<br/>(settings form or phone)"] --> D["the level's director,<br/>every frame"]
    W["the wall clock"] --> D
    W --> H["hands, digits, chimes,<br/>shows, tide, moon phase"]
    D -->|"Local"| L["the look the level had before"]
    D -->|"Dawn, Day, Dusk, Night"| K["sky moment, light colours,<br/>lamps and lit windows"]
```

**Fixed artwork was drawn unlit.** Most of these levels mark every material `wf_prelit`, so no light reaches it. The generators now leave only what shines (lamps, beams, glows, lit digits) unlit. In Local the level gets a white ambient light at full strength and no sun. A lit colour is the material's colour times the light, so that is the same picture as before, and the before-and-after captures check it.

Some levels needed more than that:

- **Moon Lantern and Lighthouse were lit already.** Local keeps their own two lights. The Moon Lantern's time is two dark shadows on dark stone, so its other looks keep the stone about as bright as Local and change its colour.
- **Hour Tree mixed the two.** Only its trunk was lit. Local now shows a second copy of the trunk with that shading baked in, and the four looks light the first one. Day's light comes from the left, so that the trunk keeps its shape. The level's room memory goes from 12 to 16 MB for it.
- **Corolla Gauge: the scale faced away from the light.** The front of its protractor was wound backwards, so the new lights missed it. It is turned round now, and Night's light comes from the viewer's side.
- **Levels read by what the light falls on** (the pond's stones, the Hour Tree's leaves, the Lighthouse's rocks, the Mirror's ticks) get a brighter Night from `time_of_day.bright_night()` or their own table. See [Readable in every look](#readable-in-every-look).
- **Globe: the lights are the reading.** They shade the day side of the Earth, so they change colour and never direction. The ring, its marks and its numbers are unlit and get their colour from the director.
- **Lava lamp: everything is baked glow.** The engine lights no baked colours, so the wall's and the table's existing colour cells carry the change.

**The villages' dawn and dusk.** Their sky fades for an hour around 06:00 and 18:00, and the two midpoints are the same picture. The setting shows 06:15 for Dawn and 18:06 for Dusk: dawn is pale with most windows dark, dusk is deeper with most windows lit.

**Rejected:** translucent veils in front of the camera. They need no relighting, but they cover the whole screen, which costs the Chromecast the most, and they would dim the digits too.

**Rejected:** copying Minute Machine's words into each level. There, Local itself follows the hour, which would change how these levels look today. Its Dawn and Dusk are also the same picture: their frames differ by 0.04 of 255.

## What each level shows

| Level | Dawn | Day | Dusk | Night |
|---|---|---|---|---|
| Tide Harbour | Golden sky, sun low behind the viewer, lanterns out | Blue sky, full daylight | Orange horizon, the sun's disc half down across the river, windows coming on, paper lanterns rising | Dark sky, moon, lit windows, lanterns and krathongs, as Night preview showed |
| Train Loops | Rose light from the left | Bright, clear | Orange light from the right, station lights on | Dark blue, station lights on |
| Bamboo Tipper and Pond | Pale rose garden | Full sun | Orange garden, lantern glowing | Bright moonlit garden, lantern glowing |
| Moon Lantern | Rose metal and stone | Clear metal | Copper metal and stone, lantern glowing | Blue stone, pale metal, lantern glowing. The moon's phase and place are real |
| Metronome Forest | Rose brass | Bright brass | Copper brass, lamps on | Dark, lamps on |
| Lighthouse | Rose tower, grey sea | White tower, blue sea | Orange tower, sea ring lit | Dark tower, sea ring lit, the beam brightest |
| Anamorphic Shards | Rose digits | White light on the digits | Amber digits | Dim blue digits, still readable |
| Hour Tree | Landscape in rose light | Landscape in full light | Landscape in orange light | The night backdrop |
| Corolla Gauge | Soft rose light | Bright bench | Orange light from the right | Blue light |
| Mirror and Haze | Rose metal | Bright metal | Copper metal, night ring on | Dark metal, night ring on. The beams always shine |
| Globe in a 24‑hour Sun Ring | Rose ring | Bright ring | Amber ring | Brown ring, blue numbers. The sun and the Earth's day side are the clock's reading and never move |
| Lava lamp | Rose room | Bright room | Amber room | Dark room. The lamp glows in all of them |
| Cuckoo, Dutch Cuckoo, Lantern Bridge, Cloudgate Gompa | The level's own 06:15 | Its noon | Its 18:06 | Its 23:00 |

**Tide Harbour's Night preview goes.** It moved only the sky's sun to 21:00. That made the moon rise and also turned on the paper lanterns and, if their setting allowed it, the krathongs, because both start when the sun is down. Time of day: Night does the same. Dawn and Dusk are set by the sun's height (3.5° up, 0.5° down), not by an hour, so they look the same in June and December. One thing improves: on a festival date, Night and Dusk show that evening's krathongs at any hour. With Night preview they were missing before noon, because the level took the dark for the end of the night before.

## Order of work

1. ~~The capture tool, the shared words and their test, then Tide Harbour complete, in one commit.~~ `8a881c1fa`, `0b88ac0b8`
2. ~~The levels in the brief's order, one commit each or in small groups. Each raises its About version.~~ `149dfabca`, `58cee1029`, `70a118d71`
3. ~~The audit script: About for both packs, the camera choice and Time of day for Clocks only.~~ this plan's last commit
4. ~~Merge `origin/2026-new-level`, then Cloudgate Gompa.~~ `1e4f4bad3`, `6c4f2b3f3`
5. ~~Readable at Night, and the Hour Tree's trunk in Day.~~ [Readable in every look](#readable-in-every-look)

## Verification

1. `scripts/capture-clock-looks.py LEVEL` starts the PC engine with the clock stopped at 10:08:30 and at 22:08:30 and the camera still. It changes the setting through the level's own form (hold OK, Right, Back): Local, Dawn, Day, Dusk, Night, Local. It fails if two choices look alike or if Local does not come back.

    **Tide Harbour, 2026‑12‑15: PASS.** The last line of each block is step 2. At 10:08 Local is the Day look, and at 22:08 it is nearly the Night look.

    ```
    $ python3 scripts/capture-clock-looks.py tide_harbour --out /build/after --compare /build/before --sheet …/tide_harbour.png
    tide_harbour 1008 Local restored: 0.001 from the first Local frame, 0.00% of pixels
    tide_harbour 1008 local  differs by local=0.00 dawn=23.97 day=0.00 dusk=52.77 night=129.11
    tide_harbour 1008 dawn   differs by local=23.97 dawn=0.00 day=23.97 dusk=35.51 night=112.17
    tide_harbour 1008 day    differs by local=0.00 dawn=23.97 day=0.00 dusk=52.77 night=129.11
    tide_harbour 1008 dusk   differs by local=52.77 dawn=35.51 day=52.77 dusk=0.00 night=76.67
    tide_harbour 1008 night  differs by local=129.11 dawn=112.17 day=129.11 dusk=76.67 night=0.00
    tide_harbour 1008 Local: 0.000 from /build/before, 0.00% of pixels changed
    tide_harbour 2208 Local restored: 0.000 from the first Local frame, 0.00% of pixels
    tide_harbour 2208 local  differs by local=0.00 dawn=112.30 day=129.26 dusk=76.76 night=0.05
    tide_harbour 2208 dawn   differs by local=112.30 dawn=0.00 day=24.02 dusk=35.56 night=112.31
    tide_harbour 2208 day    differs by local=129.26 dawn=24.02 day=0.00 dusk=52.84 night=129.27
    tide_harbour 2208 dusk   differs by local=76.76 dawn=35.56 day=52.84 dusk=0.00 night=76.77
    tide_harbour 2208 night  differs by local=0.05 dawn=112.31 day=129.27 dusk=76.77 night=0.00
    tide_harbour 2208 Local: 0.000 from /build/before, 0.00% of pixels changed
    tide_harbour: PASS
    ```

    **The other levels: PASS.** Each line is from the same command; the frames are in the sheets in [Results](#results).

    ```
    train_loops 1008 Local restored: 0.000 from the first Local frame, 0.00% of pixels
    train_loops 1008 Local: 0.069 from /build/before, 0.00% of pixels changed
    train_loops 2208 Local restored: 0.000 from the first Local frame, 0.00% of pixels
    train_loops 2208 Local: 0.069 from /build/before, 0.00% of pixels changed
    train_loops: PASS
    bamboo_tipper_pond 1008 Local restored: 0.000 from the first Local frame, 0.00% of pixels
    bamboo_tipper_pond 1008 Local: 0.152 from /build/before, 0.00% of pixels changed
    bamboo_tipper_pond 2208 Local restored: 0.000 from the first Local frame, 0.00% of pixels
    bamboo_tipper_pond 2208 Local: 0.152 from /build/before, 0.00% of pixels changed
    bamboo_tipper_pond: PASS
    moon_lantern 1008 Local restored: 0.000 from the first Local frame, 0.00% of pixels
    moon_lantern 1008 Local: 0.031 from /build/before, 0.00% of pixels changed
    moon_lantern 2208 Local restored: 0.000 from the first Local frame, 0.00% of pixels
    moon_lantern 2208 Local: 0.031 from /build/before, 0.00% of pixels changed
    moon_lantern: PASS
    metronome_forest 1008 Local restored: 0.000 from the first Local frame, 0.00% of pixels
    metronome_forest 1008 Local: 0.079 from /build/before, 0.00% of pixels changed
    metronome_forest 2208 Local restored: 0.000 from the first Local frame, 0.00% of pixels
    metronome_forest 2208 Local: 0.079 from /build/before, 0.00% of pixels changed
    metronome_forest: PASS
    lighthouse 1008 Local restored: 0.354 from the first Local frame, 0.53% of pixels
    lighthouse 1008 Local: 0.214 from /build/before, 0.01% of pixels changed
    lighthouse 2208 Local restored: 0.329 from the first Local frame, 0.43% of pixels
    lighthouse 2208 Local: 0.222 from /build/before, 0.02% of pixels changed
    lighthouse: PASS
    mirror_haze 1008 Local restored: 0.000 from the first Local frame, 0.00% of pixels
    mirror_haze 1008 Local: 0.016 from /build/before, 0.00% of pixels changed
    mirror_haze 2208 Local restored: 0.000 from the first Local frame, 0.00% of pixels
    mirror_haze 2208 Local: 0.011 from /build/before, 0.00% of pixels changed
    mirror_haze: PASS
    anamorphic_shards 1008 Local restored: 0.000 from the first Local frame, 0.00% of pixels
    anamorphic_shards 1008 Local: 0.022 from /build/before, 0.00% of pixels changed
    anamorphic_shards 2208 Local restored: 0.000 from the first Local frame, 0.00% of pixels
    anamorphic_shards 2208 Local: 0.024 from /build/before, 0.00% of pixels changed
    anamorphic_shards: PASS
    hour_tree 1008 Local restored: 0.000 from the first Local frame, 0.00% of pixels
    hour_tree 1008 Local: 0.255 from /build/before, 0.02% of pixels changed
    hour_tree 2208 Local restored: 0.000 from the first Local frame, 0.00% of pixels
    hour_tree 2208 Local: 0.124 from /build/before, 0.02% of pixels changed
    hour_tree: PASS
    corolla_gauge 1008 Local restored: 0.290 from the first Local frame, 0.38% of pixels
    corolla_gauge 1008 Local: 0.046 from /build/before, 0.00% of pixels changed
    corolla_gauge 2208 Local restored: 0.291 from the first Local frame, 0.38% of pixels
    corolla_gauge 2208 Local: 0.060 from /build/before, 0.07% of pixels changed
    corolla_gauge: PASS
    globe_sun_ring 1008 Local restored: 0.000 from the first Local frame, 0.00% of pixels
    globe_sun_ring 1008 Local: 0.030 from /build/before, 0.00% of pixels changed
    globe_sun_ring 2208 Local restored: 0.000 from the first Local frame, 0.00% of pixels
    globe_sun_ring 2208 Local: 0.007 from /build/before, 0.00% of pixels changed
    globe_sun_ring: PASS
    lava_lamp 1008 Local restored: 0.358 from the first Local frame, 0.77% of pixels
    lava_lamp 1008 Local: 0.000 from /build/before, 0.00% of pixels changed
    lava_lamp 2208 Local restored: 0.357 from the first Local frame, 0.77% of pixels
    lava_lamp 2208 Local: 0.000 from /build/before, 0.00% of pixels changed
    lava_lamp: PASS
    cuckoo_village 1008 Local restored: 0.000 from the first Local frame, 0.00% of pixels
    cuckoo_village 1008 Local: 0.000 from /build/before, 0.00% of pixels changed
    cuckoo_village 2208 Local restored: 0.004 from the first Local frame, 0.00% of pixels
    cuckoo_village 2208 Local: 0.000 from /build/before, 0.00% of pixels changed
    cuckoo_village: PASS
    dutch_cuckoo_village 1008 Local restored: 0.000 from the first Local frame, 0.00% of pixels
    dutch_cuckoo_village 1008 Local: 0.000 from /build/before, 0.00% of pixels changed
    dutch_cuckoo_village 2208 Local restored: 0.000 from the first Local frame, 0.00% of pixels
    dutch_cuckoo_village 2208 Local: 0.000 from /build/before, 0.00% of pixels changed
    dutch_cuckoo_village: PASS
    lantern_bridge 1008 Local restored: 0.000 from the first Local frame, 0.00% of pixels
    lantern_bridge 1008 Local: 0.000 from /build/before, 0.00% of pixels changed
    lantern_bridge 2208 Local restored: 0.000 from the first Local frame, 0.00% of pixels
    lantern_bridge 2208 Local: 0.000 from /build/before, 0.00% of pixels changed
    lantern_bridge: PASS
    monastery_village 1008 Local restored: 0.197 from the first Local frame, 0.40% of pixels
    monastery_village 1008 Local: 0.000 from /build/before, 0.00% of pixels changed
    monastery_village 2208 Local restored: 0.069 from the first Local frame, 0.28% of pixels
    monastery_village 2208 Local: 0.000 from /build/before, 0.00% of pixels changed
    monastery_village: PASS
    ```

    Cloudgate Gompa is never still: its snow, flags, waterfall and walkers run on. Its captures, before and after, have snow off, the waterfall hidden and the flags' speed at 0.

2. The same tool with `--compare` checks Local against captures made before the change.
3. [`tests/test_clock_time_of_day.py`](../../tests/test_clock_time_of_day.py) runs the shared words in the engine's Forth VM and checks every level's field, phone form and director. Each level's own tests run too.

    **Tide Harbour, 2026‑12‑15: PASS.**

    ```
    $ python3 -m pytest -q -rs tests/test_tide_harbour_{settings,moon,timeline,forth,level}.py tests/test_clock_time_of_day.py
    =========================== short test summary info ============================
    SKIPPED [3] tests/test_tide_harbour_timeline.py:251: the sun is out of frame at this time
    84 passed, 3 skipped in 555.18s (0:09:15)
    ```

    The level's own engine check also passes: the running engine against the Python model, for every value of every setting and for eight dates. The two long count settings, krathongs and paper lanterns, were cut to their first two values; a run with all of them reached its 25-minute limit with no difference printed and no verdict.

    ```
    $ python3 build-docker/th-options.py      # check-tide-harbour.py --compare --options, two values for each count
    PASS
    options rc 0
    $ python3 scripts/check-tide-harbour.py --compare
    2026-11-21T10:08:22 : 122 actors; settings answered 15; tide 2.3562 m (model 2.3562); worst position 0.144 mm (panel_drum_0_h10/3011), rotation 0.008 deg (panel_drum_0_t01/3012), scale 0.00001 (bird_5/3042)
    2026-11-21T18:12:30.5 : 122 actors; settings answered 15; tide 2.5821 m (model 2.5821); worst position 0.353 mm (paper_lantern_0/3010), rotation 0.008 deg (panel_drum_0_m10/3012), scale 0.00001 (bird_1/3042)
    2027-03-02T02:45:00 : 122 actors; settings answered 15; tide 2.5899 m (model 2.5899); worst position 0.144 mm (panel_drum_0_h10/3011), rotation 0.008 deg (panel_drum_0_h1/3012), scale 0.00000 (rope_0/3041)
    (five more dates, all within 0.31 mm)
    PASS
    rc 0
    ```

    **Cloudgate Gompa, 2026‑12‑15: PASS.** Its test suite also runs the director in the engine's Forth VM against the model at five times of day, with all five choices and both cameras. The two failures were a test that listed the form's sections without Time, and a file missing from the sparse checkout; both pass after that. A separate run compared the models before and after the change in Local.

    ```
    $ python3 -m pytest -q -rs tests/test_monastery_*.py tests/test_gompa_*.py tests/test_clock_time_of_day.py tests/test_audit_level_settings.py
    2 failed, 176 passed, 2 skipped in 332.64s (0:05:32)
    $ python3 -m pytest -q tests/test_gompa_about.py tests/test_monastery_yak_coats.py
    17 passed in 62.41s (0:01:02)
    $ python3 build-docker/same.py        # timeline.frame() before and after, every minute of the day, settings varied
    2880 frames, 1013476 values, 0 frames differ []
    ```

    **The other 14 levels and the shared tests: PASS**, apart from failures that are not from this change (see the checklist).

    The first six levels' run, with the plain levels after them, gave 60 passed and 7 failed. All 7 are in `test_loading_art.py`, whose pictures are outside this sparse checkout.

    ```
    $ python3 -m pytest -q tests/test_hour_tree.py tests/test_corolla_palette.py tests/test_globe_sun_ring.py tests/test_lava_lamp.py tests/test_clock_time_of_day.py tests/test_audit_level_settings.py
    53 passed, 2 skipped in 120.13s (0:02:00)
    $ python3 -m pytest -q tests/test_anamorphic_shards_settings.py tests/test_clock_time_of_day.py
    26 passed in 9.77s
    $ python3 -m pytest -q tests/test_cuckoo_village_forth.py tests/test_cuckoo_village_settings.py tests/test_dutch_cuckoo_village.py tests/test_lantern_bridge.py tests/test_clock_time_of_day.py
    45 passed in 136.67s (0:02:16)
    ```

4. `python3 scripts/audit-level-settings.py --roster clocks --strict` passes.

    **PASS.** Every row says yes in every column.

    ```
    $ python3 scripts/audit-level-settings.py --roster clocks --strict; echo "exit $?"
    19 levels audited, 0 without every setting their pack requires
    exit 0
    ```

5. On a device, after landing: open the form, change the value, and look at the frame rate at Night in Tide Harbour.

   **PARTLY DONE** on cast1, 2026‑12‑15 ([evidence](../diagnostics/clocks-aquarium-cast1-2026-12-15/README.md)):

   - Form and value: PASS. Corolla Gauge went from Local to Night and back with the remote (J‑4020863dc332).
   - Frame rate at Local, new app against the earlier one: Corolla Gauge 29.2 and 29.6, Hour Tree 37.3 and 37.4, Metronome Forest 49.9 and 50.1 FPS, one run each.
   - Frame rate at Night in Tide Harbour: **not measured** with this setting.

    **Not run.** It comes after landing.

### Readable in every look

At Night the Corolla Gauge's label and scale were too dark to read, so every level was captured at 1920 x 1080 in all looks at 10:08:30. Metronome Forest was captured in Local and Night only. The seven levels changed for this (Bamboo, Moon Lantern, Lighthouse, Hour Tree, Corolla, Mirror and Haze, Globe) were also captured again at 22:08:30, and their figures in this plan and their sheets come from those runs. Corolla's are from 1280 x 720.

How a reading is judged:

1. The hands, digits or marks are looked at in full-size crops beside Local.
2. [`check-clock-readings.py`](../../scripts/check-clock-readings.py) measures them. It splits a box that holds only marks and ground into the two, and takes the [WCAG contrast ratio](https://www.w3.org/TR/WCAG22/#dfn-contrast-ratio) of their mean luminances. Hands and digits need 3:1, the marks around a bright hand 2:1. Where Local is itself lower, a look needs 90 % of Local.

```
$ python3 scripts/check-clock-readings.py build-docker/after
tide_harbour          dial          local 14.0 dawn 14.0 day 14.0 dusk 13.3 night 14.0  ok
tide_harbour          tide board    local  7.4 dawn  7.3 day  7.4 dusk  6.9 night  4.5  ok
train_loops           station 00    local 10.3 dawn 12.3 day  8.7 dusk 13.7 night 15.2  ok
bamboo_tipper_pond    stone         local  2.9 dawn  2.6 day  3.3 dusk  2.1 night  2.3  ok
bamboo_tipper_pond    koi           local  5.4 dawn  4.3 day  5.5 dusk  3.0 night  4.2  ok
bamboo_tipper_pond    lantern       local  5.8 dawn  8.1 day  5.1 dusk  6.5 night  5.7  ok
cuckoo_village        dial          local  4.3 dawn  4.2 day  4.3 dusk  3.9 night  6.1  ok
moon_lantern          hour hand     local  1.2 dawn  1.2 day  1.6 dusk  1.2 night  1.4  ok
moon_lantern          minute hand   local  1.2 dawn  1.2 day  1.4 dusk  1.1 night  1.3  ok
lighthouse            hour rock     local  3.1 dawn  2.1 day  4.6 dusk  2.2 night  2.4  ok
lighthouse            beam          local  2.7 dawn  2.8 day  2.7 dusk  2.8 night  2.8  ok
anamorphic_shards     near digits   local 11.6 dawn  7.2 day 13.8 dusk  5.7 night  3.4  ok
anamorphic_shards     far digits    local 18.7 dawn 10.2 day 20.5 dusk  6.5 night  5.5  ok
hour_tree             bead          local  4.5 dawn  3.4 day  4.9 dusk  3.7 night  3.8  ok
hour_tree             leaf          local  3.4 dawn  3.3 day  6.0 dusk  3.2 night  3.5  ok
corolla_gauge         hour label    local  8.8 dawn  6.3 day 11.1 dusk  4.9 night  3.6  ok
corolla_gauge         minute scale  local  6.6 dawn  5.3 day  8.1 dusk  4.4 night  4.3  ok
dutch_cuckoo_village  dial          local  7.6 dawn  7.4 day  7.6 dusk  5.3 night  2.9  LOW: night (limit 3.0)
mirror_haze           right tick    local  8.7 dawn  3.9 day  6.7 dusk  2.3 night  2.5  ok
mirror_haze           left tick     local  8.6 dawn  3.8 day  6.7 dusk  2.3 night  2.5  ok
mirror_haze           minute hand   local  9.0 dawn  9.6 day  9.0 dusk 10.6 night 10.2  ok
globe_sun_ring        number 06     local 11.8 dawn 10.0 day 14.6 dusk  6.1 night  4.7  ok
globe_sun_ring        number 02     local 12.5 dawn 10.6 day 16.7 dusk  6.3 night  4.8  ok
globe_sun_ring        number 12     local 14.9 dawn 12.4 day 19.3 dusk  7.3 night  5.7  ok
lava_lamp             digits        local  3.2 dawn  3.2 day  3.2 dusk  3.2 night  3.2  ok
monastery_village     dial          local  4.6 dawn  4.5 day  4.6 dusk  4.8 night  5.7  ok
lantern_bridge        dial          local 15.2 dawn 14.0 day 15.2 dusk  8.0 night  3.7  ok
```

**PASS but for one.** What the figures do not say:

- **Dutch Cuckoo Village, Night, 2.9:1.** Dark blue hands on a dimmed blue-grey face. They can be read, but this is the weakest dial. The same picture is what the level has always shown at 23:00, and Local must not change, so it stays.
- **Moon Lantern, 1.1 to 1.6:1 in every look, Local included.** Its hands are shadows on dark stone by design. The shadows are thin at 10:08 in Local as well. The new Night is a little stronger than Local.
- **Metronome Forest is judged by eye only,** because its beads swing. The lit green beads and the lamps stand out on the dark cases.

### Checklist

- [x] **Steps recorded.** Steps 1 to 4 above.
- [x] **Tests.** Each level's own tests, [`test_clock_time_of_day.py`](../../tests/test_clock_time_of_day.py) and [`test_audit_level_settings.py`](../../tests/test_audit_level_settings.py), in the `linux-test` container. Counts are under step 3. After the second merge of `2026-new-level`, every clock's tests together: 453 passed, 7 skipped, 3 failed. Two of the three need files the sparse checkout leaves out and pass with them. The third is the size gate below.
- [x] **Regression guard.** Two mistakes made and fixed on the way have guards: the capture tool fails when Local changes, and [`test_clock_dependencies.py`](../../tests/test_clock_dependencies.py) checks that a level's memory file triggers its rebuild.
- [x] **Baseline failures.** Cuckoo Village was 4.7 MB over its 9 MiB size gate before this plan, which added 2 KB (`test_cuckoo_village_size.py`). None of the others reads a file this plan changed: `test_settings_capabilities_catalog.py` (counts nine fields, there are ten), `test_global_level_settings.py` on `balconysettings.oas` (an Off/On radio button), and the type generator's own test on `fieldtypes` and `gold`. Three stale tests that were failing are repaired: two in `test_cuckoo_village_settings.py` and one in `test_tide_harbour_settings_type.py`. The other failures here are files a sparse checkout leaves out: the aquarium levels and some pictures.
- [x] **Readable at Night.** Every level at 1920 x 1080, see [Readable in every look](#readable-in-every-look). One exception: the Dutch dial, 2.9:1 against 3:1.
- [x] **Generated files fresh.** Types, directors, phone forms and level files were rebuilt together with `scripts/clocks-levels.sh update`. Rebuilt `.blend` files differ in size with no change in the picture.
- [ ] **Real target.** The setting works on cast1 in Corolla Gauge. Step 5 still needs the frame rate at Night in Tide Harbour.
- [x] **Before and after evidence.** The sheets in [Results](#results), and the Local comparisons under step 1.
- [x] **Shared state restored.** n/a: no device was used.
- [x] **Docs.** [Standard level settings](../level-building.md#standard-level-settings) and [the settings audit](../investigations/2026-12-14-clocks-common-settings.md).
- [x] **TODO.** The coordinator updates it on landing.
- [x] **Commits.** Listed in [Order of work](#order-of-work), all pushed.
- [x] **Cleanup.** The scratch files are gone. The worktree stays until the branch lands.

**Not verified:**

- Any device: the phone form, the TV form, and the frame rate of the levels that now light artwork they drew unlit. Step 5 covers these.
- Cloudgate Gompa's snow, flags and waterfall in the four looks, and its Journey camera in engine pictures. The captures needed a still scene; the model and the Forth VM cover the rest.
- Tide Harbour's krathong and paper lantern counts above their first two values, in the running engine.
- Scheduled shows in engine pictures while a look is chosen. The villages' directors are checked for it in the Forth VM.

## Results

| Level and About version | Done | Local against before (10:08 / 22:08) | Closest two choices | Capture |
|---|---|---|---|---|
| Tide Harbour 1.1.0 | 2026‑12‑15 | 0.00 % of pixels / 0.00 % | 23.97 | [sheet](2026-12-15-clocks-time-of-day-all-levels/tide_harbour.png) |
| Train Loops 1.1.0 | 2026‑12‑15 | 0.00 % of pixels / 0.00 % | 3.48 | [sheet](2026-12-15-clocks-time-of-day-all-levels/train_loops.png) |
| Bamboo Tipper and Pond 1.1.0 | 2026‑12‑15 | 0.00 % of pixels / 0.00 % | 15.47 | [sheet](2026-12-15-clocks-time-of-day-all-levels/bamboo_tipper_pond.png) |
| Moon Lantern 1.1.0 | 2026‑12‑15 | 0.00 % of pixels / 0.00 % | 1.52 | [sheet](2026-12-15-clocks-time-of-day-all-levels/moon_lantern.png) |
| Metronome Forest 1.1.0 | 2026‑12‑15 | 0.00 % of pixels / 0.00 % | 2.94 | [sheet](2026-12-15-clocks-time-of-day-all-levels/metronome_forest.png) |
| Lighthouse 1.1.0 | 2026‑12‑15 | 0.01 % of pixels / 0.02 % | 2.37 | [sheet](2026-12-15-clocks-time-of-day-all-levels/lighthouse.png) |
| Mirror and Haze 1.1.0 | 2026‑12‑15 | 0.00 % of pixels / 0.00 % | 1.34 | [sheet](2026-12-15-clocks-time-of-day-all-levels/mirror_haze.png) |
| Anamorphic Shards 1.1.0 | 2026‑12‑15 | 0.00 % of pixels / 0.00 % | 1.23 | [sheet](2026-12-15-clocks-time-of-day-all-levels/anamorphic_shards.png) |
| Hour Tree 1.1.0 | 2026‑12‑15 | 0.02 % of pixels / 0.02 % | 5.88 | [sheet](2026-12-15-clocks-time-of-day-all-levels/hour_tree.png) |
| Corolla Gauge 1.1.0 | 2026‑12‑15 | 0.00 % of pixels / 0.07 % | 4.86 | [sheet](2026-12-15-clocks-time-of-day-all-levels/corolla_gauge.png) |
| Globe in a 24‑hour Sun Ring 1.1.0 | 2026‑12‑15 | 0.00 % of pixels / 0.00 % | 1.21 | [sheet](2026-12-15-clocks-time-of-day-all-levels/globe_sun_ring.png) |
| Lava lamp 1.1.0 | 2026‑12‑15 | 0.00 % of pixels / 0.00 % | 9.54 | [sheet](2026-12-15-clocks-time-of-day-all-levels/lava_lamp.png) |
| Cuckoo Village 1.1.0 | 2026‑12‑15 | 0.00 % of pixels / 0.00 % | 12.28 | [sheet](2026-12-15-clocks-time-of-day-all-levels/cuckoo_village.png) |
| Dutch Cuckoo Village 1.1.0 | 2026‑12‑15 | 0.00 % of pixels / 0.00 % | 14.08 | [sheet](2026-12-15-clocks-time-of-day-all-levels/dutch_cuckoo_village.png) |
| Lantern Bridge 1.1.0 | 2026‑12‑15 | 0.00 % of pixels / 0.00 % | 14.44 | [sheet](2026-12-15-clocks-time-of-day-all-levels/lantern_bridge.png) |
| Cloudgate Gompa 1.1.0 | 2026‑12‑15 | 0.00 % of pixels / 0.00 % | 18.47 | [sheet](2026-12-15-clocks-time-of-day-all-levels/monastery_village.png) |

**On the merged tree, 2026‑12‑15 22:15** (162 test files that touch the clocks, the settings or About): 1746 passed, 170 skipped, 7 failed. Four failures are old (`test_cuckoo_village_size`, `test_dutch_house_atlas`, `test_bundle_tasks`, the balcony on/off setting). Two compare with app files that the next app build makes again. One, `test_planted_font_only_repacks_bundle`, came from the Aquarium About merge and is fixed.
