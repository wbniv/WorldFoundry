# Advent 24 Buildings: stars and moon

**Status:** built and measured on cast1, 2026‑12‑17 (30 fps at the defaults and at Night, three launches); the stars twinkle [as real ones do](#natural-twinkle-20261217) since then. Will, 2026‑12‑17: "stars ok", then "ok" to the chimney smoke and the moon at Night on cast1. Done. Will chose a sky that changes colour with the time of day, with stars and a moon at night. This is the day/night cue for Advent's Follow the clock mode.

**State, 2026‑12‑16: built, checked on the desktop and measured on cast1 (30 fps in every setup); Will’s look on the TV is open.** The stars, the moon and the halo were re-placed so that the wide shot and the moving camera see them, the phase is proven against the US Naval Observatory for 2026 to 2050, the level is at 35 882 triangles (it was 40 158), and both normal levels are rebuilt. Each star is its own actor since then, with five settings, and the chimney smoke was rebuilt ([stars](#one-actor-for-each-star-and-five-star-settings-2026-12-16), [smoke](#chimney-smoke-2026-12-16)). Not done: Will's own look at it on a TV. Results are under [Verification](#verification); what changed and why is under [Placement and legibility](#placement-and-legibility-2026-12-16).

[night_sky.py](../../wflevels/advent_24_buildings/night_sky.py) places the moon, the halo and the stars; [moon_phase.py](../../wflevels/clock_common/moon_phase.py) is the Python reference and [moon_forth.py](../../wflevels/clock_common/moon_forth.py) schedules the lunar calculation; `sky_words` in [forth.py](../../wflevels/advent_24_buildings/forth.py) drives the settings and the opacities.

**Mipmaps and LOD, requested by Will:** both Advent `textile.flags` files now select the opaque terrace snow, tower stone, river, roofs, wood and plaster textures for mip generation. The isolated review build emitted packed mip assets; target-device sampling, atlas edges, visual quality and FPS remain to be checked. A live **Detail LOD** setting defaults on and selects per-building relief by camera distance, with a 90 m cutoff and 2 m hysteresis; disabling it keeps Building detail at full range. The fixed normal wide view remains within the near threshold. The [real-VM LOD test](../../tests/test_advent_detail_lod.py) covers movement, hysteresis and both settings; real camera views, visual transitions, memory and same-build cast1 A/B/A still need verification.

## Visual proposal

![Concept of a crescent moon and stars above Advent 24 Buildings](2026-12-13-advent-night-sky/night-concept.png)

**Concept mockup, not an engine capture.** A small moon and sparse stars sit above the winter forest. The pictured crescent is only an example: Will requires the actual current lunar phase, so the final moon changes through the cycle. Generated from the existing night capture; the image generator also altered some scene details, so use it to judge the sky, not the buildings or exact camera framing. Final size and position need checking from the moving camera.

**Moon glow:** Will wants the soft, fuzzy halo shown here. An initial version is in the review build and still needs device validation.

The first [real engine review captures](../diagnostics/2026-12-13-advent-night-sky/README.md) show the full moon and a crescent in the level. They are fixed-camera desktop captures of an intermediate build; the transition rule and cast1 measurements still need verification.

| Existing day, 12:00 | Existing night, 23:00 |
| --- | --- |
| ![Existing day scene](../diagnostics/advent-candles-2026-12-04/time-of-day-12-00.png) | ![Existing night scene](../diagnostics/advent-candles-2026-12-04/time-of-day-23-00.png) |

These are existing engine captures, before the proposed sky additions. White flecks may include snowfall; they should not be mistaken for a verified star field.

## Existing behaviour

The level already has a Time of day setting: Dusk (the default), Follow the clock, Day and Night. Follow the clock blends the existing sky between night and day through the blue-hour base from 05:30 to 06:30 and from 17:30 to 18:30. Day and night veils adjust the prelit scene. The work below adds the celestial details; it does not require a new sky-colour system. See the [time-of-day plan](2026-12-04-advent-candles-and-time-of-day.md) and [timeline](../../wflevels/advent_24_buildings/timeline.py).

## Design and implementation

1. Add a winter-appropriate moon and a restrained field of stars to the night sky, visible from the normal camera views. The moon must show the actual current lunar phase, including waxing and waning, using the current instant; a fixed crescent or a fixed-length cycle alone does not meet that requirement. Investigate reusing the existing [Moon Lantern phase model](../../wflevels/moon_lantern/model.py), establish its error against authoritative reference data over the supported date range, and improve the calculation if needed. Confirm the director can obtain the UTC instant, including time-zone and daylight-saving offsets; document any limitation and seek permission before an engine change. Update after clock jumps and resume without a restart, and work offline.
2. Design a phase-dependent moon representation that fits the level's renderer and allows a smooth, recognizable progression from new through full and back, with correct waxing/waning orientation for the chosen scene viewpoint. The fixed sky texture may carry stars, but cannot alone carry the changing moon. Check texture resolution, dome seam, pole, placement and moving-camera framing. Near new moon, the moon can be nearly invisible: stars must still provide the night cue. Do not imply that moon position, rise/set or apparent tilt are astronomically accurate unless separately implemented and verified.
3. Preserve Dusk as the default and the existing Day and Night settings. The night elements are present in explicit Night and absent in Day and default Dusk. In Follow the clock they are enabled from 18:00 to 06:00. While the night sky layer fades through blue hour the stars keep at least 75% opacity and the moon 95% (both were 35% until 2026‑12‑16, when the moon was faint against the 18:00 sky), so there is a cue at the transition midpoint; they ease in over ten seconds from 18:00 and out over the last ten before 06:00.
4. Implement in the level generator and its level-side timeline/director only if needed. Rebuild the affected level assets using the established workflow. Engine changes are outside this plan and require separate permission.

```mermaid
flowchart LR
  C["Local date, time<br/>and UTC offset"] --> P["Lunar phase<br/>(moon_forth.py)"]
  C --> N{"Night?<br/>18:00 to 06:00,<br/>or Time of day = Night"}
  S["Stars, Stars twinkle,<br/>Moon, Moon glow"] --> D["Director<br/>(sky_words)"]
  N --> D
  P -->|"nearest of 32 shapes"| D
  K["Camera heading"] --> D
  D -->|"visible, opacity"| A["4 star groups"]
  D -->|"visible, opacity, turn"| M["1 moon shape"]
  D -->|"opacity by lit part, turn"| G["Halo"]
```

### Soft moon glow

![Concept study of glowing crescent, half and full moons](2026-12-13-advent-night-sky/moon-glow-concept.png)

**Concept study, not an engine capture:** crescent, half and full moon from left to right. The halo is soft and restrained, with less glow around the crescent and more around the full moon. Near new moon it should diminish further. The final in-game appearance and performance remain to be verified.

Try painting a subtle radial halo into the existing night-sky texture behind the moon, with brightness falling smoothly to zero at its edge. This uses the sky's existing prelit texture and night fade, and does not require a real-time light or a full-screen bloom effect. Keep the moon and halo aligned on the dome, check the 512 × 128 texture's resolution and seam, and assess the result from moving camera views. The visible moon's illuminated shape still changes with the real phase; a fixed halo must not imply a bright full moon at new moon. If that looks wrong, test a small phase-controlled glow layer instead, and verify its blending on the actual renderer before committing to it.

Capture crescent, quarter, full and near-new moons at night and through both sky fades. Compare the glow on and off using a live level setting with the camera, moon phase and other settings fixed; show FPS over recorded measurement windows on cast1. Preserve the chosen normal default. If the texture approach cannot support that live comparison with existing engine capabilities, document the limitation and seek permission before changing the engine.

### Placement and legibility, 2026‑12‑16

What made the first version hard to read was placement, not brightness:

| Found | Cause | Change |
| --- | --- | --- |
| The flecks in the wide shot were snow, hardly any of them stars | The wide shot looks 23° down, so its picture ends 6.7° above the horizon; most of the 96 stars stood higher, on one flat panel only ±85 m wide that the orbiting camera turned away from | 80 stars on an arc of ±125° round the look point, most of them low enough to be in the picture |
| A star could not be told from a snowflake | Both were plain specks of 1 to 3 pixels | 32 of the stars are larger and four-pointed, which no flake is; they stay still while the snow falls |
| The moon looked grey | It stood 150 m deep in the camera's haze, which starts at 110 m: 28% haze colour | Moon, halo and stars stand just behind the forest, at most 10% into the haze |
| The moon was an oval, slanting at the ends of the orbit | Its disc was upright and fixed, while the picture plane is tilted and turns | The disc is tilted with the wide shot and the director turns it with the camera's heading |
| A crescent had a dark hole beside it | The halo was rings round the disc | The halo is twelve stacked discs behind the moon, which also cover its dark side |
| The shape could lag the phase by a whole step (11°) | The index was rounded down | The nearest shape is shown: half a step at most |

**Rejected: keeping the night veil off the moon.** The veil darkens everything the camera sees by 55%, so the full moon is drawn at about 45% of white at night (undimmed at 18:00). Three level-side ways round it fail. A hole in the veil where the moon is would leave a bright disc on any building that passes in front of it. A moon inside the veil would be in front of the buildings, and the veil's one frame of lag behind the camera, harmless for a veil, would shake the moon by degrees. A veil built so that it sorts behind the moon (translucent triangles are sorted by the mean depth of their corners) needs corners hundreds of metres away and must turn exactly with the camera. The clean way is a small engine change, a per-material "draw after the veil" order; it needs Will's permission and is only worth it if the moon looks too dim on the TV.

**A bug found on the way:** from 21 December the desktop engine drew its arcade HUD and GAME OVER over the level. Door 21's lit front used mailbox 420, which the engine reads as "game over". Those 24 cells moved to 1020 and up, with a test that the level keeps clear of the HUD's mailboxes. The Android app does not compile that HUD.

**A second bug, found by the live check:** opening Level Settings with the remote and closing it again flew the camera to a door. The engine opens the form on the frame that completes a one-second hold of OK and stops the level on that frame, so the level had counted slightly less than its own one-second limit and took the hold for a short press. The limit is 0.75 s now (`T_SETTINGS_HOLD`), with [a test](../../tests/test_advent_settings_hold.py) that fails at the old value.

### Triangles

The level was at 40 158 in both modes. The limit is the room's memory on Android: a level of 41 200 ran and one of 43 700 died ([building-detail plan](2026-12-03-advent-building-detail.md)), which is why the cap was 38 000. The cap is back in the generator. 8 832 of the triangles were three copies of the sky dome, most of it in bands no camera sees. Leaving ten of its 24 bands out, all outside the part on screen, gives a picture that is the same to within one step of 255 ([evidence](#verification)), and the shapes of the moon need half the rows when they are spaced by angle.

| Part | Before | After |
| --- | --- | --- |
| Three sky domes | 8 832 | 4 992 |
| 32 moon shapes | 1 923 | 807 |
| Halo | 384 | 264 |
| Stars | 192 | 224 |
| Everything else | 28 827 | 28 827 |
| **Level** | **40 158** | **35 114** |

### Live settings

Provide independently switchable live settings for **Stars**, **Stars twinkle**, **Moon** and **Moon glow**, each on by default. Twinkle depends on Stars being on; with twinkle off the stars remain steady. The glow depends on Moon being on, and all celestial elements appear only when the night sky is visible; changing one must not change the other setting values. Keep the existing **Time of day** setting and its Dusk default. The moon's actual phase is automatic, not a manual phase override. Compare each feature on and off in the same running build, with the time, camera and other settings fixed, and record FPS over each measurement window. If a proposed representation cannot be switched independently with the existing engine, record that limitation and seek permission before any engine change.

Twinkle should be subtle and staggered rather than having all stars flash together. Design it using level-side actors or materials and existing director facilities, and test that disabling it leaves steady stars. Record a moving capture as well as still images so the effect can be reviewed.

### One actor for each star, and five star settings, 2026‑12‑16

Will, 2026‑12‑16: "split the stars into more groups so they flicker more independently", then "finish the star split and add the five settings", then, having looked at the build with four groups on the TV, "the stars don't twinkle". They did: twenty stars at a time, each down to 68% and back in 5 s. On a TV that is too little and too slow to see.

**Each star is its own actor.** The engine queues every see-through triangle of a frame, sorts them and draws them in batches with the opacity in the vertices ([backend_factory.cc](../../wfsource/source/gfx/glpipeline/backend_factory.cc)), so more actors do not mean more draw calls. The 240 actors share six meshes of unit radius: four-pointed and plain, in three colours. Nothing in the engine changes.

| Setting | Control | Default | In the level |
|---|---|---|---|
| **Star count** | slider, 0 to 240, ten a press | 80 | Stars 0 to 79 stand where the old ones stood; 80 to 239 are new, one in five of them four-pointed. Any count is spread over the whole arc. Ten stars share a visibility cell, and the rest of the last ten get opacity 0, which the engine does not draw |
| **Star size** | Small, Medium, Large | Medium | The actor's scale mailboxes: 0.65, 1 and 1.6 times the star's own radius |
| **Twinkle strength** | slider, 0 to 200%, ten a press | 100 (80 until 2026‑12‑17, 32 before) | Natural: per cent of the real amount. Breathe and Sparkle: how far a star dims from full, at most all the way |
| **Twinkle speed** | slider, 1 to 10 s | 3 (it was 5) | The middle of the stars' periods; each star has its own, 0.72 to 1.28 times that |
| **Twinkle style** | Natural, Breathe, Sparkle | Natural (Breathe until 2026‑12‑17) | [Natural](#natural-twinkle-20261217): as real stars do. Breathe is a sine, Sparkle its 16th power: a short flash and a long dim |

Every star makes a whole number of twinkles a day, so nothing jumps at midnight. No two stars have the same period: at the defaults, two within 9° of each other drift a whole twinkle apart in under 4 minutes, and the slowest pair anywhere takes 10. **Stars twinkle** off still holds them steady.

### Natural twinkle, 2026‑12‑17

Will, 2026‑12‑17: "i think the stars twinkle too fast. model reality". The build he saw had every star swing between 20% and 100% on a plain sine, about once in 3 s. Real stars do not pulse: their brightness wanders at random, little overhead and much near the horizon.

[![Brightness of a high and a low star over 30 s, before and now](../diagnostics/advent-star-twinkle-2026-12-17/brightness.png)](../diagnostics/advent-star-twinkle-2026-12-17/brightness.png)

[Video, 12 s in real time, before on the left and now on the right](../diagnostics/advent-star-twinkle-2026-12-17/before-after.mp4): the desktop engine, Time of day Night, camera still, no snow.

**What the measurements say**

| Property | Published | Source |
|---|---|---|
| Distribution | Log‑normal near the zenith; less exactly so low down | [Dravins et al. 1997](https://iopscience.iop.org/article/10.1086/133872) |
| Amount | For openings under about 5 cm the size of the opening stops mattering, so a 2.5 cm telescope stands for the pupil. At 45° from the zenith its power is flat at about 2 × 10⁻³ per Hz up to about 30 Hz (read off their Fig. 1) | [Dravins et al. 1998](https://iopscience.iop.org/article/10.1086/316161) |
| Elevation | For small openings the variance goes as sec(Z)^(11/6), Z being the angle from the zenith. The amount grows to a Z of 60° or 70° and then saturates | [Dravins et al. 1997](https://iopscience.iop.org/article/10.1086/133872), [1998](https://iopscience.iop.org/article/10.1086/316161), [Osborn et al. 2015](https://arxiv.org/abs/1506.06921) |
| Speed | One light‑and‑dark pattern lasts about 10 ms; nothing is left of it after 60 ms. The eye sees no flicker faster than about 15 Hz. Low stars change more slowly, roughly as sec(Z) | [Dravins et al. 1997](https://iopscience.iop.org/article/10.1086/133872) |
| By eye | Little twinkling near the zenith; almost none in good summer air on La Palma | [NBS Technical Note 225](https://www.govinfo.gov/content/pkg/GOVPUB-C13-25e8f6a9029e9512530c959bd47f5642/pdf/GOVPUB-C13-25e8f6a9029e9512530c959bd47f5642.pdf), [Dravins et al. 1997](https://iopscience.iop.org/article/10.1086/133872) |

**Not found:** a published figure for the amount the eye itself sees (a pupil, nothing above 15 Hz) against elevation. The amounts below are derived from the rows above: 2 × 10⁻³ per Hz times 15 Hz at 45°, then scaled by sec(Z)^(17/6), which is the 11/6 of the total and one more for the slowing that brings more of it under the eye’s limit.

| Elevation | Light, rms | On screen (opacity), rms |
|---|---|---|
| 90° | 10.6% | 4.8% |
| 45° | 17.3% | 7.8% |
| 38° (the highest star) | 20.8% | 9.4% |
| 30° | 28% | 12.6% |
| 20° and lower | 48.5% | 20.9% |

The level blends opacity in display values, and light goes with about their 2.2th power, which gives the last column.

**Modelled:** the log‑normal distribution, the amount at each star’s own elevation (seen from the middle of the village), the saturation near the horizon, and stars that know nothing of each other.

**Approximated: the speed.** Real twinkling runs up to the eye’s limit of 15 Hz. At the app’s 30 frames a second that would be a flicker from frame to frame, and it is the opposite of what Will asked for. So the whole amount the eye sees is kept, and its pace is slowed until a star makes on average one swing in **Twinkle speed** seconds, 3 by default. *Rejected:* showing only the part of the real spectrum that is this slow. It comes to about 6% on screen, less than the 32% that was "the stars don’t twinkle".

**How.** Each star’s log brightness is a sum of four sines, each in its own quarter of a flat band, scaled to the star’s rms and shifted so that its brightest moment is full. Every sine makes a whole number of cycles an hour, so nothing jumps at the minute, the hour or midnight, and no pattern is seen to return. The elevations go into 240 cells once, when the level starts (`star-sways` and `star-natural` in [forth.py](../../wflevels/advent_24_buildings/forth.py), with the engine’s own `sin-rev` and `exp`). [layout.py](../../wflevels/advent_24_buildings/layout.py) holds the same formulas as the Python reference.

On average a star now changes by 0.18 of full brightness a second. It was 0.53, three times as much.

**For the other two styles** nothing changed except the default strength, which is shared: at 100% they dim all the way to dark, where the old 80% left a fifth. **Saved values:** none need converting. Snowfall is the only Advent setting the app stores, so moving Breathe from the first to the second place disturbs nobody.

### Chimney smoke, 2026‑12‑16

Will, 2026‑12‑16: "the smoke is stuck". The smoke of each chimney (doors 1, 7, 18 and 24) was one rigid clump of three cones that slid 3 m up in 12 s and jumped back. Each clump looked like a small fir hung in the air ([cast1, six moments](../diagnostics/2026-12-13-advent-night-sky/2026-12-16-stars/smoke-before-cast1.png)).

Each chimney now has five see-through puffs ([smoke.py](../../wflevels/advent_24_buildings/smoke.py)). A puff appears small at the chimney, rises 4.2 m in 10 s while it grows to four and a half times its size, drifts with a slowly changing wind and has faded out before it starts again. All twenty share one mesh of three stacked discs that turns with the camera. **Ambient motion** off holds them still. Door 18's chimney was buried under its gable, so its smoke came from behind the ridge; it is 3.6 m high now.

The level has 35 882 triangles (it had 35 114; the cap is 38 000).

### Verification of the stars and the smoke

1. Tests in the real zForth VM and of the geometry: independence, the midnight change, each setting's effect and its range, the old stars' places, and the smoke against its reference.

   ```
   $ scripts/in-linux-container.sh python3 -m pytest -q tests/test_advent*.py
   216 passed in 489.86s (0:08:09)
   $ scripts/in-linux-container.sh python3 -m pytest -q tests/test_advent_smoke.py tests/test_advent_roofs.py tests/test_advent_fronts.py tests/test_advent_night_sky.py tests/test_advent_settings.py      # after door 18's chimney
   116 passed in 23.32s
   $ scripts/in-linux-container.sh python3 tests/verify_advent_24_buildings_forth.py
   dream: 1044 frames, worst position 2.39e-03 m, worst heading 1.83e-05 rev, 0 mismatches
   app: 35928 frames, worst position 9.40e-04 m, worst heading 2.36e-05 rev, 0 mismatches
   PASS
   ```

   **PASS**

2. Desktop engine captures: counts of 0, 10, 80 and 240; the three sizes; Sparkle; the twinkle and the smoke at steps of 1.5 s.

   ```
   $ scripts/in-linux-container.sh xvfb-run -a python3 scripts/check-advent-24-buildings.py --out OUT --size 1280x720 --night-sky motion-0 motion-1 motion-2 motion-3 motion-4 stars-default stars-0 stars-10 stars-240 stars-small stars-large stars-sparkle stars-most setting-dusk
   PASS
   ```

   Of 30 stars found in the still view, the 16 I read swing between about 55 and 118 of 255, each at its own time: [twinkle](../diagnostics/2026-12-13-advent-night-sky/2026-12-16-stars/twinkle.png). The other pictures: [settings](../diagnostics/2026-12-13-advent-night-sky/2026-12-16-stars/settings.png) (with snow, whose flakes look like faint stars), [smoke](../diagnostics/2026-12-13-advent-night-sky/2026-12-16-stars/smoke-1500ms-steps.png), [door 18's chimney](../diagnostics/2026-12-13-advent-night-sky/2026-12-16-stars/door18-chimney.png).

   **PASS**

3. The Level Settings form in the desktop engine: the remote's keys change each of the five settings and put it back, and the director's cells are read each time.

   ```
   $ scripts/in-linux-container.sh xvfb-run -a python3 scripts/check-advent-24-buildings.py --out OUT --size 960x540 --night-sky-live
     ok   live, the star settings start at their defaults: (80.0, 1.0, 0.8, 3.0, 0.0) (want (80, 1.0, 0.8, 3, 0))
     ok   live, 240 large stars: (count, size, strength, seconds, style): (240.0, 1.6, 0.8, 3.0, 0.0) (want (240, 1.6, 0.8, 3, 0))
     ok   live, Sparkle: (count, size, strength, seconds, style): (80.0, 1.0, 0.8, 3.0, 1.0) (want (80, 1.0, 0.8, 3, 1))
     ok   live, No stars: (count, size, strength, seconds, style): (0.0, 1.0, 0.8, 3.0, 0.0) (want (0, 1.0, 0.8, 3, 0))
     ok   live, Full strength: (count, size, strength, seconds, style): (80.0, 1.0, 1.0, 3.0, 0.0) (want (80, 1.0, 1.0, 3, 0))
     ok   live, Slowest: (count, size, strength, seconds, style): (80.0, 1.0, 0.8, 10.0, 0.0) (want (80, 1.0, 0.8, 10, 0))
   PASS
   ```

   **PASS**

4. cast1: frame rate at Night with 80 stars, 240 stars, 240 large stars, Sparkle, no stars, and snow with the moving camera (`scripts/advent-sky-fps.py --set stars`), against the build with four groups (30.0 fps).

   Job J‑697cafb1ec77, `advent-6d502ebb2.apk` (installed SHA-256 `23226f99a878…`, read back from the device), 30 s a window, every key edge accepted:

   ```
   $ python3 scripts/advent-sky-fps.py --set stars analyse EVIDENCE
   on=30.0 240 stars=30.0 on=30.0 240 large stars=30.0 on=29.9 Sparkle=30.0 on=30.0 No stars=30.0 on=30.0 Snow and moving camera=30.0 on=30.0
   240 stars: +0.00 ms a frame (median of 1: +0.00)
   240 large stars: +0.07 ms a frame (median of 1: +0.07)
   Sparkle: +0.08 ms a frame (median of 1: +0.08)
   No stars: +0.00 ms a frame (median of 1: +0.00)
   Snow and moving camera: -0.00 ms a frame (median of 1: -0.00)
   ```

   The [pictures from the device](../diagnostics/2026-12-13-advent-night-sky/2026-12-16-stars/cast1.png) show that each setting took effect. This is one launch. The level runs at 30 fps with no stars too, so the run shows that the stars fit, not how much room is left.

   **PASS**

### Verification of the natural twinkle, 2026‑12‑17

1. The level’s own script in the real zForth VM, against the Python reference: every star at every speed, the amount by elevation, no jump at the minute, the hour or midnight, the pace against the old default, and Breathe and Sparkle unchanged.

   ```
   $ python3 -m pytest -q tests/test_advent_sky_forth.py tests/test_advent_night_sky.py tests/test_advent_settings.py
   tests/test_advent_night_sky.py: 21 passed in 6.88s (7 s)
   tests/test_advent_settings.py: 12 passed in 3.48s (4 s)
   tests/test_advent_sky_forth.py: 33 passed in 477.92s (0:07:57) (479 s)
   ```

   Four of the sky tests failed first, and the tests were wrong, not the level. One sampled an hour 2 628 times, and two sines of star 21 add up to exactly that many cycles; it takes 4 500 samples now, and its limit went from 6% to 1%. The other compared Breathe and Sparkle with an exact sine, where the level rounds each step to 32 bits; it rounds the same way now, and its limit went from 0.06 to 0.002.

   **PASS**

2. The stars in the engine, old beside new, the camera still: 12 s recorded at about 18 pictures a second of level time, played in real time.

   ```
   before 23 stars; mean change a second 0.485 of the star's own maximum; lowest/highest mean 0.34
   after 24 stars; mean change a second 0.154 of the star's own maximum; lowest/highest mean 0.63
   ```

   Measured on the brightest stars in the picture: 3.1 times calmer, as calculated (0.53 and 0.18 over all 80).

   **PASS**

3. cast1: three launches at the defaults and at Night with stars, snow and the moving camera; 30 fps at both.

   ```
   $ python3 scripts/advent-sky-fps.py --set night --window 72 analyse fixes-1 fixes-2 fixes-3
   fixes-1 on=31.8 Night=30.0 on=30.0
   fixes-2 on=31.8 Night=30.0 on=30.0
   fixes-3 on=31.3 Night=29.9 on=30.0
   Night: -1.00 ms a frame (median of 3: -1.03, -1.00, -0.78)
   ```

   Jobs J‑30bf1fd63dea, J‑21a6d1e973fb and J‑01c641b06331. "on" is the defaults (Dusk, snow, moving camera); each window is 72 s. The frames are tied to the screen’s refresh, so 30.0 says that the level fits, not how much room is left. Late frames (50 ms or more): 2.2 to 3.8% in the first window, 2.1 to 2.7% at Night, 0.6 to 0.8% in the last.

   **PASS**

**Will’s verdict, 2026‑12‑17:** "stars ok". Natural stays the default, at 100% strength and 3 s.

**Not verified:** Breathe and Sparkle at their new shared strength of 100% by eye.

## Lunar-phase math

The existing Moon Lantern model provides a concrete starting point, not yet a proven accuracy guarantee for this level. Convert the local date and time, including its UTC offset, to UTC, and let `d` be the fractional number of days since 2000-01-01 12:00 UTC. Its approximate geocentric ecliptic longitudes, in degrees, are:

```math
L_m = 218.316 + 13.176396d + 6.289\sin(134.963 + 13.064993d)
```

```math
L_s = 280.460 + 0.9856474d + 1.915\sin(357.528 + 0.9856003d)
```

The angles inside each sine are in degrees. Reduce the difference to a cycle `p` from 0 up to, but not including, 1:

```math
p = \frac{(L_m-L_s)\;\mathrm{mod}\;360}{360},\qquad k = \frac{1-\cos(2\pi p)}{2}
```

Here `k` is the model's approximate illuminated fraction. The ordered phase is essential: `k` alone cannot distinguish waxing from waning.

| Phase `p` | Appearance | Approximate illuminated fraction |
| --- | --- | --- |
| 0 | New | 0% |
| 0.125 | Waxing crescent | 15% |
| 0.25 | First quarter | 50% |
| 0.375 | Waxing gibbous | 85% |
| 0.5 | Full | 100% |
| 0.625 | Waning gibbous | 85% |
| 0.75 | Last quarter | 50% |
| 0.875 | Waning crescent | 15% |

For a simple projected disc, let `x` and `y` be coordinates centred on the moon, measured in moon radii, with `y` vertical. Inside the disc, the limb is `a = sqrt(1 - y²)`. In a northern-hemisphere convention, while waxing (`0 < p < 0.5`) illuminate the part **right** of `x = a cos(2πp)`; while waning (`0.5 < p < 1`) illuminate the part **left** of `x = −a cos(2πp)`. Handle new and full explicitly. This is a visual projection, not a model of surface detail, libration or local orientation. Validate the orientation against the chosen viewpoint before implementation.

Actual lunar motion is not a constant-length cycle. Compare the model with [US Naval Observatory phase times](https://aa.usno.navy.mil/data/MoonPhases) and [illuminated fractions](https://aa.usno.navy.mil/data/MoonFraction), report the errors and establish an accuracy target before treating the calculation as sufficient.

## Existing Forth implementation

This adapts the phase calculation generated for Moon Lantern in [generate.py](../../wflevels/moon_lantern/generate.py), reformatted for readability and with a proposed name for the output mailbox. It is an approximation to evaluate, not yet Advent code. `INDEXOF_WALL_DAY` is days since 2000-01-01, and the UTC offset is in minutes. `sin-rev` takes revolutions, so the degree angles are divided by 360.

```forth
\ Fractional UTC days since 2000-01-01 12:00.
: ml-day
  INDEXOF_WALL_DAY read-mailbox
  INDEXOF_WALL_HOUR read-mailbox 24 / +
  INDEXOF_WALL_MINUTE read-mailbox 1440 / +
  INDEXOF_WALL_SECOND read-mailbox 86400 / +
  INDEXOF_WALL_UTC_OFFSET read-mailbox 1440 / -
  .5 - ;

\ Wrap a real value into [0, 1).
: ml-frac dup floor - dup 1 >= if 1 - then ;

: ml-moon
  218.316 ml-day 13.176396 * +
  ml-day 13.064993 * 134.963 + 360 / sin-rev 6.289 * + ;

: ml-sun
  280.460 ml-day .9856474 * +
  ml-day .9856003 * 357.528 + 360 / sin-rev 1.915 * + ;

\ Store the phase using the proposed descriptive mailbox name.
ml-moon ml-sun - 360 / ml-frac MOON_PHASE write-mailbox
```

Moon Lantern selects one of 32 prebuilt moon shapes from that phase. That quantisation and the numerical accuracy must be assessed for Advent; the example does not yet establish the final appearance or accuracy.

### Accuracy

**Target:** from 2026 to 2050, the phase angle within 2.5° of the truth (about five hours of the moon's motion), the computed illuminated part within 3 points of 100, and the shape on the screen within 7. A 1/32 step of the phase is 11.25°, so half a step, 5.6°, is the larger part of what one sees; a finer sum would not show.

**Measured** in the real zForth VM with its float32 cells, against [USNO data](../../tests/data/usno_moon.json) for every primary phase and every day at 00:00 UT of 2026 to 2050, and of 2060, 2080 and 2099:

| Check | Cases | Worst | Mean |
| --- | --- | --- | --- |
| Phase angle at new, quarter and full moon | 1 385 | 1.96° (2034‑11‑03) | 0.88° |
| Computed illuminated fraction | 10 228 days | 0.025 (2041‑02‑25) | 0.006 |
| Illuminated fraction of the shape shown | 10 228 days | 0.061 (2099‑02‑11) | 0.016 |

Adding the next five terms of the moon's longitude (evection, variation and the annual equation among them) would cut the worst phase error to 0.26° and the shape's error only from 0.07 to 0.05 (2026 to 2050), so the model stays as it is. Within about eleven hours of new moon no moon is drawn, as in the real sky. The moon's place, rising, setting and tilt are not astronomical.

### The 32 shapes

![The 32 lunar phase samples, from new to waxing, full and waning](2026-12-13-advent-night-sky/phase-sequence.svg)

The numbered samples illustrate phases `i / 32`, ordered left to right and top to bottom: 00 new, 08 first quarter, 16 full and 24 last quarter. This is a mathematical diagram, not a capture of the actual Moon Lantern meshes. Its hemispheric orientation is illustrative. Moon Lantern and Tide Harbour display shape `i` for `i/32 ≤ p < (i+1)/32`, so they may lag the actual phase by nearly one thirty-second of a cycle. Advent shows the nearest shape (`moon_forth.definitions(nearest=True)`).

Define a word for the half-open phase interval, then loop over all 32 shapes. Each shape's visibility mailbox is the base plus its phase number:

```forth
\ ( lower upper -- flag ), lower inclusive, upper exclusive
: ml-phase-in-range
  MOON_PHASE read-mailbox swap <
  swap MOON_PHASE read-mailbox swap >= & ;

: ml-update-moon-visibility
  MOON_PHASE_COUNT 0 do
    i MOON_PHASE_COUNT /  i 1 + MOON_PHASE_COUNT /  ml-phase-in-range
    MOON_VISIBILITY_BASE i + write-mailbox
  loop ;

\ Run once on initialization, and again only when the displayed
\ phase number changes (see scheduling below).
```

`MOON_PHASE_COUNT` is 32. `MOON_PHASE` and `MOON_VISIBILITY_BASE` are proposed level-side names for the phase mailbox and the first of those consecutive visibility mailboxes; define their bindings in the level's supported Forth generation mechanism. They are not existing engine constants. Reserve and verify the complete range so it does not overlap other mailboxes. The loop initializes every shape, making exactly one visible for a phase in `[0, 1)`. The current Moon Lantern generator also positions and deforms each moon actor; the visibility loop above does not replace those separate operations.

**Scheduling:** Do not run the astronomical calculation or write all 32 visibility mailboxes every frame. On initialization, calculate the phase and initialize visibility. Check the wall clock for a change of minute, date or UTC offset; on a change, recompute the phase and its displayed index. If the index changed, hide the previous shape and show the new one with two writes. A clock jump, time-zone change or resume must trigger a fresh calculation from the current clock rather than advancing an old phase. Minute sampling can lag a phase boundary by up to one minute; include that in the accuracy budget. If the mailbox state may be reset independently, reinitialize all 32 on that event. Check the scheduler, loop, stack behaviour, numeric precision, wraparound and boundary cases in the real VM before adopting it; measure its cost rather than assuming it is negligible.

## Verification

Run on 2026‑12‑16 in the `linux-test` container with the desktop engine (Mesa llvmpipe), on the rebuilt normal levels, 35 114 triangles each.

- Check the generated texture and real engine captures in Follow the clock at 05:29, 05:59, 06:00, 06:01, 06:30, 12:00, 17:29, 17:59, 18:00, 18:01, 18:30 and midnight; inspect the normal camera's views for legibility, seams and occlusion. Check Dusk, Day and Night settings independently.

  `scripts/check-advent-24-buildings.py --night-sky`, 34 captures at 1280 × 720. Each line compares what the engine shows with what the date, the time and the settings ask for:

  ```text
  $ scripts/in-linux-container.sh xvfb-run -a python3 scripts/check-advent-24-buildings.py --out OUT --size 1280x720 --night-sky
    ok   clock-0529: (stars, moon shape, halo): (1, 3, 1) (want (1, 3, 1))
    ok   clock-0559: (stars, moon shape, halo): (1, 3, 1) (want (1, 3, 1))
    ok   clock-0600: (stars, moon shape, halo): (0, None, 0) (want (0, None, 0))
    ok   clock-0601: (stars, moon shape, halo): (0, None, 0) (want (0, None, 0))
    ok   clock-0630: (stars, moon shape, halo): (0, None, 0) (want (0, None, 0))
    ok   clock-1200: (stars, moon shape, halo): (0, None, 0) (want (0, None, 0))
    ok   clock-1729: (stars, moon shape, halo): (0, None, 0) (want (0, None, 0))
    ok   clock-1759: (stars, moon shape, halo): (0, None, 0) (want (0, None, 0))
    ok   clock-1800: (stars, moon shape, halo): (1, 4, 1) (want (1, 4, 1))
    ok   clock-1801: (stars, moon shape, halo): (1, 4, 1) (want (1, 4, 1))
    ok   clock-1830: (stars, moon shape, halo): (1, 4, 1) (want (1, 4, 1))
    ok   clock-0000: (stars, moon shape, halo): (1, 3, 1) (want (1, 3, 1))
    ok   phase-new: (stars, moon shape, halo): (1, 1, 1) (want (1, 1, 1))
    ok   phase-near-new: (stars, moon shape, halo): (1, 2, 1) (want (1, 2, 1))
    ok   phase-waxing-crescent: (stars, moon shape, halo): (1, 4, 1) (want (1, 4, 1))
    ok   phase-first-quarter: (stars, moon shape, halo): (1, 9, 1) (want (1, 9, 1))
    ok   phase-waxing-gibbous: (stars, moon shape, halo): (1, 12, 1) (want (1, 12, 1))
    ok   phase-full: (stars, moon shape, halo): (1, 17, 1) (want (1, 17, 1))
    ok   phase-waning-gibbous: (stars, moon shape, halo): (1, 21, 1) (want (1, 21, 1))
    ok   phase-last-quarter: (stars, moon shape, halo): (1, 24, 1) (want (1, 24, 1))
    ok   phase-waning-crescent: (stars, moon shape, halo): (1, 29, 1) (want (1, 29, 1))
    ok   view-orbit-right: (stars, moon shape, halo): (1, 12, 1) (want (1, 12, 1))
    ok   view-orbit-left: (stars, moon shape, halo): (1, 12, 1) (want (1, 12, 1))
    ok   view-dream-tour-start: (stars, moon shape, halo): (1, 12, 1) (want (1, 12, 1))
    ok   view-dream-tour-middle: (stars, moon shape, halo): (1, 12, 1) (want (1, 12, 1))
    ok   view-dream-tour-end: (stars, moon shape, halo): (1, 12, 1) (want (1, 12, 1))
    ok   view-dream-door: (stars, moon shape, halo): (1, 12, 1) (want (1, 12, 1))
    ok   setting-dusk: (stars, moon shape, halo): (0, None, 0) (want (0, None, 0))
    ok   setting-day: (stars, moon shape, halo): (0, None, 0) (want (0, None, 0))
    ok   setting-night: (stars, moon shape, halo): (1, 3, 1) (want (1, 3, 1))
    ok   off-stars: (stars, moon shape, halo): (0, 12, 1) (want (0, 12, 1))
    ok   off-stars-twinkle: (stars, moon shape, halo): (1, 12, 1) (want (1, 12, 1))
    ok   off-moon: (stars, moon shape, halo): (1, None, 0) (want (1, None, 0))
    ok   off-moon-glow: (stars, moon shape, halo): (1, 12, 0) (want (1, 12, 0))
  PASS
  ```

  Seen in the captures: day, the fade, both edges, [the moving views](../diagnostics/2026-12-13-advent-night-sky/2026-12-16/views.png) and [the settings](../diagnostics/2026-12-13-advent-night-sky/2026-12-16/settings.png). No seam; trees and buildings pass in front of the moon correctly. At a close-up door the moon is often out of the picture.

  ![The clock's twelve times](../diagnostics/2026-12-13-advent-night-sky/2026-12-16/clock.png)

  **PASS**

- Extend the existing time-of-day and real-VM director checks if visibility or timing logic changes. Verify the scene's default remains Dusk.

  ```text
  $ scripts/in-linux-container.sh python3 -m pytest -q tests/test_advent_*.py; scripts/in-linux-container.sh python3 tests/verify_advent_24_buildings_forth.py
  ......................................................                   [100%]
  198 passed in 246.61s (0:04:06)
  dream: 1044 frames, worst position 2.39e-03 m, worst heading 1.83e-05 rev, 0 mismatches
  app: 35928 frames, worst position 9.40e-04 m, worst heading 2.36e-05 rev, 0 mismatches
  PASS
  ```

  The existing remote and date checks of the level (`--capture-set --app`):

  ```text
  $ scripts/in-linux-container.sh xvfb-run -a python3 scripts/check-advent-24-buildings.py --out OUT --size 960x540 --capture-set --app
    ok   2026-12-01: doors shown open: 0 (want 0)
    ok   2026-12-01: closed card: 0 (want 0)
    ok   2026-12-01: finale tree: 0 (want 0)
    ok   2026-12-01: focus on today: 1 (want 1)
    ok   2026-12-12: doors shown open: 11 (want 11)
    ok   2026-12-12: closed card: 0 (want 0)
    ok   2026-12-12: finale tree: 0 (want 0)
    ok   2026-12-12: focus on today: 12 (want 12)
    ok   2026-12-24: doors shown open: 23 (want 23)
    ok   2026-12-24: closed card: 0 (want 0)
    ok   2026-12-24: finale tree: 1 (want 1)
    ok   2026-12-24: focus on today: 24 (want 24)
    ok   2026-11-15: doors shown open: 0 (want 0)
    ok   2026-11-15: closed card: 1 (want 1)
    ok   2026-11-15: finale tree: 0 (want 0)
    ok   2026-11-15: focus on today: 1 (want 1)
    ok   dream hold: doors shown open: 12 (want 12)
    ok   dream reveal5: doors shown open: 5 (want 5)
    ok   door 12 surprise visible: 1 (want 1)
    ok   door 12 stays open: 1 (want 1)
    ok   padlock shown on 13: 1 (want 1)
    ok   door 13 still shut: 0 (want 0)
  PASS
  ```

  The default is unchanged: with the clock frozen, the old and the new build give the same picture in Dusk, in Day and at 17:45 in the fade (differences are in steps of 255):

  ```text
  dusk
  max 1 mean 0.0003 pixels>2 0 >8 0 of 921600
  rows>8 None
  sky rows 0-150: max 0 >2 0
  day
  max 1 mean 0.0003 pixels>2 0 >8 0 of 921600
  rows>8 None
  sky rows 0-150: max 0 >2 0
  fade
  max 1 mean 0.0004 pixels>2 0 >8 0 of 921600
  rows>8 None
  sky rows 0-150: max 0 >2 0
  ```

  **PASS**

- Compare phase and illumination at new, quarter and full moons and intermediate dates across the supported range against [US Naval Observatory phase times](https://aa.usno.navy.mil/data/MoonPhases) and [illuminated fractions](https://aa.usno.navy.mil/data/MoonFraction); record numerical errors and the accepted accuracy. Test UTC offsets, daylight-saving changes, leap days, clock jumps, resume and both waxing and waning. Capture representative crescent, quarter, gibbous, full and near-new views.

  `tests/test_advent_moon_accuracy.py`, in the real zForth VM. The targets and the table are under [Accuracy](#accuracy). The same file tests nine UTC offsets from −12:00 to +14:00, the daylight-saving changes, jumps and a resume after days, the lit side on every day, and leap days, which are among the days of the range.

  ```text
  $ scripts/in-linux-container.sh python3 -m pytest -q -s tests/test_advent_moon_accuracy.py
  1385 primary phases, worst phase error (1.9555664400000028, '2034-11-03T03:27:00')
  10228 days: computed within (0.02492802700000002, '2041-02-25'), mean 0.0056; shape shown within (0.061341716182545136, '2099-02-11')
  7 passed in 7.53s
  ```

  ![Nine phases from the engine](../diagnostics/2026-12-13-advent-night-sky/2026-12-16/phases.png)

  **PASS**

- Measure FPS over recorded windows on cast1 with the camera and other settings held constant. For a meaningful comparison, expose the independently tested stars/moon feature as a live level setting, preserving the normal default; record its values and the measurement windows. If the existing engine cannot switch the chosen implementation live, document the limitation and seek permission before an engine change. A texture-only variant needs this comparison designed before claiming a measured cost.

  The four settings are live, and no engine change was needed. In one desktop run, from the level's defaults, the remote's own route through Level Settings (`--night-sky-live`) set Night, then switched each one off and on again:

  ```text
  $ scripts/in-linux-container.sh xvfb-run -a python3 scripts/check-advent-24-buildings.py --out OUT --size 1280x720 --night-sky-live
    ok   live, 0 defaults: (stars, moon, halo, phase of the app): (0, 0, 0, 0) (want (0, 0, 0, 0))
    ok   live, 1 Night: (stars, moon, halo, phase of the app): (1, 1, 1, 0) (want (1, 1, 1, 0))
    ok   live, 2 Stars off: (stars, moon, halo, phase of the app): (0, 1, 1, 0) (want (0, 1, 1, 0))
    ok   live, 2 Stars on: (stars, moon, halo, phase of the app): (1, 1, 1, 0) (want (1, 1, 1, 0))
    ok   live, 3 Stars twinkle off: (stars, moon, halo, phase of the app): (1, 1, 1, 0) (want (1, 1, 1, 0))
    ok   live, 3 Stars twinkle on: (stars, moon, halo, phase of the app): (1, 1, 1, 0) (want (1, 1, 1, 0))
    ok   live, 4 Moon off: (stars, moon, halo, phase of the app): (1, 0, 0, 0) (want (1, 0, 0, 0))
    ok   live, 4 Moon on: (stars, moon, halo, phase of the app): (1, 1, 1, 0) (want (1, 1, 1, 0))
    ok   live, 5 Moon glow off: (stars, moon, halo, phase of the app): (1, 1, 0, 0) (want (1, 1, 0, 0))
    ok   live, 5 Moon glow on: (stars, moon, halo, phase of the app): (1, 1, 1, 0) (want (1, 1, 1, 0))
    ok   live, 6 All four off: (stars, moon, halo, phase of the app): (0, 0, 0, 0) (want (0, 0, 0, 0))
    ok   live, 6 All four on: (stars, moon, halo, phase of the app): (1, 1, 1, 0) (want (1, 1, 1, 0))
  PASS
  ```

  Twinkle, from six frames over five seconds with the camera still: the star pixels change by up to 89 of 765 with twinkle on and by 0 with it off ([frames](../diagnostics/2026-12-13-advent-night-sky/2026-12-16/twinkle.png), on at the left, off at the right).

  **PASS** for the live settings. **PASS** for FPS on cast1, one run (2026‑12‑16, J‑9de94bbf106c, APK `8484a4b8c5c6…` built from `7b5573d8f`, installed hash verified): 30.0 fps in all eleven 30 s windows, with everything on and with Stars, Stars twinkle, Moon, Moon glow or all four off. All 616 key edges were accepted and [the pictures](../diagnostics/2026-12-13-advent-night-sky/2026-12-16/cast1.png) show each setting off in its turn (everything on, then Stars, twinkle, Moon, Moon glow and all four off). The level runs at half the TV's refresh rate, so this shows that the night sky does not push it under 30 fps; it does not show how much time is left in a frame. Camera still, no snow, Night. [advent-sky-fps.py](../../scripts/advent-sky-fps.py) writes the recipe and works out the costs; the app is registered as `advent-calendar` (a new build needs `chromecast:app:register … ACTIVITY=org.worldfoundry.screensaver.AdventActivity REPLACE=true`). The second and third runs were skipped because the stars are being changed.

- Record captures, settings and results, including whether the midpoint supplies a usable AM/PM cue. Update the task and level documentation after verification.

  ![Day, 17:59, 18:00, midnight, crescent, full and near-new](../diagnostics/2026-12-13-advent-night-sky/2026-12-16/contact.png)

  The midpoint gives a usable cue: 17:59 has no star and no moon, and at 18:00 a bright crescent and four-pointed stars stand in the same pink sky ([1920 × 1080](../diagnostics/2026-12-13-advent-night-sky/2026-12-16/1800-1080p.png)). The cue is the stars alone for about a day round new moon. The evidence's [README](../diagnostics/2026-12-13-advent-night-sky/README.md) and the [level's README](../../wflevels/advent_24_buildings/README.md) are updated.

  **PASS**

### Checklist

- [x] **Steps recorded.** All five, above; the FPS part of the fourth is open.
- [x] **Tests.** `tests/test_advent_*.py` in the `linux-test` container, and the director verifier; counts above.
- [x] **Regression guard.** GAME OVER from 21 December: `test_advent_settings.py` keeps the level off the HUD's mailboxes. The door that opened after Level Settings: `test_advent_settings_hold.py`, 5 failed before the fix and 9 passed after it.
- [x] **Baseline failures.** None.
- [x] **Generated files fresh.** Both levels were rebuilt by the two commands of their `build.sh`. `task advent-update` was not run, because its Rust build did not fit on the disk.
- [x] **Real target.** cast1, 2026‑12‑16: two runs, the sky settings with four star groups and the star settings with an actor a star; 30 fps in every window.
- [x] **Before and after evidence.** The [first captures](../diagnostics/2026-12-13-advent-night-sky/README.md) and those of this date beside them.
- [x] n/a — **Shared state restored.** No device and no shared setting was touched.
- [x] **Docs.** This plan, the evidence README and the level README.
- [x] **TODO.** Moved to Done, 2026‑12‑17.
- [x] **Commits.** On branch `advent-night-sky`, pushed.
- [x] **Cleanup.** Landed on `2026-new-level` on 2026‑12‑16; the worktree and the branch are removed.

**Not verified:**

- How much room is left above 30 fps on cast1. (More than one launch was measured on 2026‑12‑17.)
- ~~How bright the moon and how clear the faint stars look on a TV; the captures were judged on a monitor.~~ Accepted by Will on cast1, 2026‑12‑17.
- The twinkle in motion by eye. Its steps and its steadiness were measured from frames.
- Detail LOD and the mip maps on the TV, which this work did not touch. Detail LOD was captured in the desktop engine on 2026‑12‑19 ([Advent building detail plan](2026-12-03-advent-building-detail.md)); the mip maps and both on cast1 have not been looked at. One short cast1 job would do it; no TODO item, by Will's choice.
- The moon's direction of light for the southern hemisphere: the level shows the northern view everywhere.
