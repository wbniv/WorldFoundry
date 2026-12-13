# Advent 24 Buildings: stars and moon

**Status:** plan for review, 2026‑12‑13. Will chose a sky that changes colour with the time of day, with stars and a moon at night. This is the day/night cue for Advent's Follow the clock mode.

**Implementation in progress:** the level generator and director now include the four live sky settings, moon shapes, twinkling star groups and halo. [moon_phase.py](../../wflevels/advent_24_buildings/moon_phase.py) is the Python reference; [moon_forth.py](../../wflevels/advent_24_buildings/moon_forth.py) schedules the lunar calculation. The [real-VM tests](../../tests/test_advent_moon_forth.py) check the scheduler and [sky tests](../../tests/test_advent_sky_forth.py) exercise the switches and the 06:00/18:00 boundaries. The phase checks cover eight 2026 USNO primary phases, offsets and 32 bins, not the entire supported date range. An isolated full-detail review build has 40,158 triangles, above the previous 38,000 margin. Earlier cast1 startup failures were traced to the test APK's texture-page limit; two corrected review builds completed startup profiles. See the [capture record](../diagnostics/2026-12-13-advent-night-sky/README.md) for details. The level has not yet been accepted: measure each feature in the same running build, and complete final captures and normal level builds, including the subsequently implemented candle modes.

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
3. Preserve Dusk as the default and the existing Day and Night settings. The night elements are present in explicit Night and absent in Day and default Dusk. In Follow the clock they are enabled from 18:00 to 06:00 and retain at least 35% opacity while the night sky layer fades through blue hour, providing a cue at the transition midpoint. VM boundary checks pass; verify actual captures and visual readability across both transitions.
4. Implement in the level generator and its level-side timeline/director only if needed. Rebuild the affected level assets using the established workflow. Engine changes are outside this plan and require separate permission.

### Soft moon glow

![Concept study of glowing crescent, half and full moons](2026-12-13-advent-night-sky/moon-glow-concept.png)

**Concept study, not an engine capture:** crescent, half and full moon from left to right. The halo is soft and restrained, with less glow around the crescent and more around the full moon. Near new moon it should diminish further. The final in-game appearance and performance remain to be verified.

Try painting a subtle radial halo into the existing night-sky texture behind the moon, with brightness falling smoothly to zero at its edge. This uses the sky's existing prelit texture and night fade, and does not require a real-time light or a full-screen bloom effect. Keep the moon and halo aligned on the dome, check the 512 × 128 texture's resolution and seam, and assess the result from moving camera views. The visible moon's illuminated shape still changes with the real phase; a fixed halo must not imply a bright full moon at new moon. If that looks wrong, test a small phase-controlled glow layer instead, and verify its blending on the actual renderer before committing to it.

Capture crescent, quarter, full and near-new moons at night and through both sky fades. Compare the glow on and off using a live level setting with the camera, moon phase and other settings fixed; show FPS over recorded measurement windows on cast1. Preserve the chosen normal default. If the texture approach cannot support that live comparison with existing engine capabilities, document the limitation and seek permission before changing the engine.

### Live settings

Provide independently switchable live settings for **Stars**, **Stars twinkle**, **Moon** and **Moon glow**, each on by default. Twinkle depends on Stars being on; with twinkle off the stars remain steady. The glow depends on Moon being on, and all celestial elements appear only when the night sky is visible; changing one must not change the other setting values. Keep the existing **Time of day** setting and its Dusk default. The moon's actual phase is automatic, not a manual phase override. Compare each feature on and off in the same running build, with the time, camera and other settings fixed, and record FPS over each measurement window. If a proposed representation cannot be switched independently with the existing engine, record that limitation and seek permission before any engine change.

Twinkle should be subtle and staggered rather than having all stars flash together. Design it using level-side actors or materials and existing director facilities, and test that disabling it leaves steady stars. Record a moving capture as well as still images so the effect can be reviewed.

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

### The 32 shapes

![The 32 lunar phase samples, from new to waxing, full and waning](2026-12-13-advent-night-sky/phase-sequence.svg)

The numbered samples illustrate phases `i / 32`, ordered left to right and top to bottom: 00 new, 08 first quarter, 16 full and 24 last quarter. This is a mathematical diagram, not a capture of the actual Moon Lantern meshes. Its hemispheric orientation is illustrative. The existing implementation displays shape `i` for `i/32 ≤ p < (i+1)/32`, so it steps through the shapes and may lag the actual phase by nearly one thirty-second of a cycle. Measure this visual quantisation against the accuracy target.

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

- Check the generated texture and real engine captures in Follow the clock at 05:29, 05:59, 06:00, 06:01, 06:30, 12:00, 17:29, 17:59, 18:00, 18:01, 18:30 and midnight; inspect the normal camera's views for legibility, seams and occlusion. Check Dusk, Day and Night settings independently.
- Extend the existing time-of-day and real-VM director checks if visibility or timing logic changes. Verify the scene's default remains Dusk.
- Compare phase and illumination at new, quarter and full moons and intermediate dates across the supported range against [US Naval Observatory phase times](https://aa.usno.navy.mil/data/MoonPhases) and [illuminated fractions](https://aa.usno.navy.mil/data/MoonFraction); record numerical errors and the accepted accuracy. Test UTC offsets, daylight-saving changes, leap days, clock jumps, resume and both waxing and waning. Capture representative crescent, quarter, gibbous, full and near-new views.
- Measure FPS over recorded windows on cast1 with the camera and other settings held constant. For a meaningful comparison, expose the independently tested stars/moon feature as a live level setting, preserving the normal default; record its values and the measurement windows. If the existing engine cannot switch the chosen implementation live, document the limitation and seek permission before an engine change. A texture-only variant needs this comparison designed before claiming a measured cost.
- Record captures, settings and results, including whether the midpoint supplies a usable AM/PM cue. Update the task and level documentation after verification.
