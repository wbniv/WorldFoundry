# A starry sky for the Triple-axis Tourbillon

**Status:** built 2026‑12‑24; checked in the desktop engine; passed on cast1 2026‑12‑25 at 43.5 to 50.1 fps, and approved on the TV. · **Asked:** "change turbillion's background (does it have any?) to be a skydome with stars that twinkle and such"

## Does it have a background now?

Only a flat colour. [`generate.py`](../../wflevels/triple_axis_tourbillon/generate.py) has one `Color` matte, `0x21180f` (a very dark brown), which clears the screen behind the clock. There is no sky mesh and no picture. An earlier background panel was removed ([first plan](2026-11-24-triple-axis-tourbillon.md)).

![Today: desktop engine, 22:08, flat brown behind the clock](2026-12-24-tourbillon-starry-sky/before.png)

## What you will get

The clock floating inside a sphere of stars:

- **A deep blue night sky** with a faint Milky Way across it.
- **About 1,600 faint stars** that hold still and **240 brighter ones that twinkle**, thirty of them four-pointed.
- **A shooting star** now and then, under a second long.
- **The stars stay at infinity.** The camera circles the clock and the sky turns behind it without sliding.

[![Mockup: the clock under the proposed night sky, with the new settings](2026-12-24-tourbillon-starry-sky/sky.png)](2026-12-24-tourbillon-starry-sky/sky.html)

The [live mockup](2026-12-24-tourbillon-starry-sky/sky.html) twinkles and lets you try the settings. It is today's engine capture with the brown cut out and the sky drawn by the page, using the plan's star counts and the engine's camera projection. It is **not** an engine capture, and the clock does not move in it.

## Decisions I have made for you

Each can be changed before or after the build.

| Decision | Why | If you want otherwise |
|---|---|---|
| **A whole sphere, not a dome on a horizon.** No ground. | The camera looks down: over its 60 s route, about 65% of the sky in the picture is below eye level. A half dome would leave that empty. | A dome with a dim ground or horizon. |
| **Sky = Stars by default**, whatever the time. | You asked for twinkling stars, and in daytime a sky that follows the clock would show none. | Default to **Follow Time of day**. |
| **Twinkle = Real by default**: little high up, more near the horizon. | Your correction on the Advent sky, "i think the stars twinkle too fast. model reality". The amounts come from that [measured table](2026-12-13-advent-night-sky.md#natural-twinkle-20261217). | **Lively** (twice the amount) is a setting. |
| **Stars are small shapes, not painted into a texture.** | A panorama stretched round a sphere gives about 3 texels a degree against about 18 screen pixels at 1080p, so painted stars would be soft blobs. | None proposed. |
| **The clock's own lights do not change.** | This is about the background. At Night the clock is already dim; against a lighter sky it may read as a silhouette. I will look at it on the TV. | Lift the night light a little. |
| **No moon.** | Not asked for. The repo can draw the real phase ([moon phase and glow](../howto/cuckoo-clock-village/moon-phase-and-glow.md)), which would suit a watchmaker's piece. | Say the word and it joins this plan. |

## Settings

Three new rows in the Triple-axis Tourbillon level settings:

| Setting | Values | Default | What it does |
|---|---|---|---|
| **Sky** | Stars, Follow Time of day, Plain | Stars | **Stars:** always night. **Follow Time of day:** blue by day, a warm band at dawn and dusk, stars at night, driven by the existing Time of day setting. **Plain:** today's brown. |
| **Twinkle** | Off, Real, Lively | Real | Lively doubles the real amount. |
| **Shooting stars** | On, Off | On | One roughly every 40 s to 90 s, at the same moments for the same clock time. |

[![Follow Time of day at dusk and by day, and Plain](2026-12-24-tourbillon-starry-sky/states.png)](2026-12-24-tourbillon-starry-sky/sky.html)

*Mockup states: Follow Time of day at Dusk, at Day, and Plain. The clock keeps its night lighting in all three pictures; in the engine its lights follow Time of day as they do now.*

## How it works

No engine code. The sky is built from **Mesh mattes**, which the engine draws round the camera's eye, behind the world, and only on pixels the clock left empty ([Backgrounds](../level-building.md#backgrounds--the-matte)).

```mermaid
flowchart TB
    subgraph SKY["Mesh mattes, drawn farthest first"]
        direction TB
        B["Base sphere, radius 100<br/>painted gradient and Milky Way<br/>(night; dusk and day for Follow)"]
        S["Faint stars, one mesh<br/>about 1,600, never change"]
        T["24 twinkle groups<br/>10 bright stars each,<br/>one colour, one material"]
        M["Shooting star, one streak"]
    end
    D["Director script,<br/>every frame"] -->|"visibility"| B
    D -->|"visibility"| S
    D -->|"opacity of each group"| T
    D -->|"visibility, turn, opacity"| M
    C["Wall clock<br/>minute and second"] --> D
    P["Settings:<br/>Sky, Twinkle, Shooting stars,<br/>Time of day"] --> D
    B --> S --> T --> M --> W["Then the clock, on top"]
```

- **The pieces are generated by a script** in the level's folder, seeded, so a rebuild gives the same sky. The base texture is painted procedurally at 512 × 256, or 1024 × 512 if the gradient bands.
- **Why 24 groups.** The engine can fade an actor's first material only, so each group is one actor of one colour. The Advent sky started with 4 groups and you saw no twinkling; it ended with one actor per star. 24 groups, each spread over the whole sphere, puts neighbours in different groups for much less than 240 actors.
- **Groups are banded by height.** Six groups in each of four bands (0° to 10°, 10° to 20°, 20° to 30°, above 30° from eye level), so low stars can twinkle more, as real ones do.

### Twinkle

Each group's brightness is a sum of three sines with different periods, a fixed function of the clock. Nothing is random at run time, so a restart, a clock jump or a resume shows the right picture at once. Every period divides an hour exactly, so nothing jumps when the hour turns.

```mermaid
sequenceDiagram
    participant C as Clock
    participant D as Director
    participant G as Twinkle group (of 24)
    C->>D: minute and second, with the fraction
    D->>D: t = minute × 60 + second
    D->>D: n = sum of three sines at this group's periods
    D->>G: opacity = steady + n × amount(band) × strength × night
    Note over D,G: Twinkle Off: strength = 0, stars steady. Sky Plain: every matte hidden
```

`night` is 1 for Sky = Stars. For Follow Time of day it is one minus the daylight value the level already computes for its lights (`tb-vday`).

### Sky setting

```mermaid
stateDiagram-v2
    [*] --> Stars
    Stars --> Follow: Sky = Follow Time of day
    Follow --> Plain: Sky = Plain
    Plain --> Stars: Sky = Stars
    state Follow {
        direction LR
        Night --> Dawn: 05:30
        Dawn --> Day: 06:30
        Day --> Dusk: 17:30
        Dusk --> Night: 18:30
    }
```

## Files

| File | Change |
|---|---|
| `wflevels/triple_axis_tourbillon/sky.py` (new) | Star positions, group and band for each star, twinkle periods. Pure Python, no Blender, so it can be tested. |
| `wflevels/triple_axis_tourbillon/generate.py` | Builds the mattes from `sky.py`, using the dome mesh in [`sky_dome.py`](../../wflevels/clock_common/sky_dome.py). Adds the sky words to the director. New actors go **after** the existing ones, so their numbers do not move. |
| `wfsource/source/oas/tourbillonsettings.oas` and its generated `.oad`, `.ht` | The three settings. New settings fields are pre-approved engine changes. |
| `android/screensaver/src/clocks/assets/triple-axis-tourbillon-settings.json` | Regenerated for the phone and TV settings screens. |
| `tests/test_tourbillon_sky.py` (new) | See Verification. |

**Two things to watch, because other sessions have uncommitted work in this tree.** `task gen-oas-headers` can rewrite Færy Garden's headers too, and only the tourbillon's are mine to commit. A Clocks pack built here also contains whatever else is uncommitted.

## Cost

Unmeasured. The mattes draw only the uncovered pixels, but behind this clock that is most of the screen. The tourbillon's frame rate on cast1 is not recorded anywhere I found, so Phase 0 measures it first. The floor is 30 fps. If the sky breaks it, the order of cuts is: the 512 × 256 texture stays, then fewer faint stars, then 12 twinkle groups.

## Phases

| Phase | Work | Tier |
|---|---|---|
| 0 | Measure today's tourbillon on cast1, three launches. Check in the desktop engine that a turned Mesh matte turns (the shooting star needs it; if not, it becomes a few fixed streaks shown in turn). | T2 |
| 1 | `sky.py`, the base sphere and the faint stars; the **Sky** setting with Stars and Plain. | T3 |
| 2 | Twinkle groups, shooting star, Follow Time of day, the other two settings, tests. | T3 |
| 3 | Rebuild the Clocks pack, install on cast1, measure, look at it on the TV. | T3 |

**Installed:** the Clocks pack with the sky (SHA‑256 `ad5814ac…`) is on the Pixel 8 Pro (J‑20e8c187fe6c) and cast2 (J‑34bf2ec7222b), each verified by installed hash. The tablet was offline, and cast1 had no room for it.

**Frame rate with the sky on cast1:** measured later on the pack with the connected rings: 17.94 to 18.32 fps, against 18.4 to 18.9 without the sky (on the old rings).

## What changed from the plan

- **Faint stars are two meshes,** dim and brighter, not one, because the engine fades only an actor's first material.
- **The brass coordinates are inset by one texel.** The brass now shares the texture atlas with the sky, and its outermost texels were blending with the neighbours, which darkened the thin gold edges.
- **The dusk layer is stronger** (0.85, was to be 0.6 in my first build), to get the warm band the mockup showed.
- **The night texture is dithered with random grain.** An ordered dither showed as a grid on screen.
- **Turned mattes work** (the Phase 0 question), so the shooting star is one mesh turned to each event.
- **A build script was fixed:** [`build-wf-game-container.sh`](../../scripts/build-wf-game-container.sh) did not copy `wflevels/about_copy.inc`, so the engine would not build in the container.

## Frame rate before the sky

Today's clock, without the sky, on cast1, three launches of the pack built at 09:10: **18.5, 18.9 and 18.4 fps** (p50 frame 50 ms; thermal status 0). It was already under the 30 fps floor this plan set, so the floor cannot be the test. The comparison is with these figures. Evidence: [cast1 runs](../diagnostics/tourbillon-sky-cast1-2026-12-24/README.md).

## Verification

1. `sky.py` tests: 240 bright stars in 24 groups of 10, six groups a band; each band inside its height limits; every twinkle period divides 3,600 s; no star's opacity leaves 0 to 1 at Lively; the same seed gives the same sky.


    ```console
    $ python3 -m pytest -v -p no:cacheprovider tests/test_tourbillon_sky.py -k "not vm"     (linux-test container)
    test_bright_stars_fill_24_groups_in_four_bands PASSED
    test_every_group_and_the_faint_stars_go_right_round_the_sky PASSED
    test_the_same_seed_gives_the_same_sky PASSED
    test_twinkle_wraps_with_the_hour_and_stays_in_range PASSED
    test_low_stars_twinkle_more_and_about_as_much_as_measured PASSED
    test_a_shooting_star_every_40_to_80_seconds_each_under_a_second PASSED
    test_the_streak_turns_from_plus_x PASSED
    test_textures_are_never_black_and_day_is_lighter_than_night PASSED
    8 passed, 4 deselected in 9.19s
    ```

    **PASS**
2. The director in the real zForth VM agrees with `sky.py` for every group's opacity at 00:00:00, 05:59:59, 12:00:00, 17:59:59 and 23:59:59, and after a jump backwards.


    ```console
    $ python3 -m pytest -v -p no:cacheprovider tests/test_tourbillon_sky.py -k vm
    test_vm_group_opacities_match_python PASSED
    test_vm_sky_setting_shows_the_right_pieces PASSED
    test_vm_a_clock_jump_back_gives_the_same_frame PASSED
    test_vm_shooting_star_matches_python PASSED
    4 passed, 8 deselected in 6.20s
    ```

    The opacity test compares all 24 groups at seven times, at each Twinkle value.

    **PASS**
3. The existing tests still pass: `tests/test_triple_axis_tourbillon.py`, `tests/test_clocks_settings_forth.py`, `tests/test_clock_time_of_day.py`, and the hand, cage, bead and camera checks in [`capture_pc.py`](../../wflevels/triple_axis_tourbillon/capture_pc.py).


    ```console
    $ python3 -m pytest -q -p no:cacheprovider tests/test_triple_axis_tourbillon.py tests/test_clocks_settings_forth.py tests/test_clock_time_of_day.py
    50 passed in 82.27s (0:01:22)
    $ xvfb-run python3 wflevels/triple_axis_tourbillon/capture_pc.py 10:08:22 check-1008.png
    verified 10:08:22 {...}
    $ xvfb-run python3 wflevels/triple_axis_tourbillon/capture_pc.py 23:47:43 check-still.png '--property=TourbillonSettings.Camera drift=1'
    verified 23:47:43 {...}
    $ xvfb-run python3 wflevels/triple_axis_tourbillon/rollover_pc.py
    cage phase samples: [(0.967514, 0.983749, 0.989166), ... (0.000778, 0.000381, 0.000259), (0.007538, 0.003769, ...   (exit 0)
    ```

    **PASS**
4. Desktop captures at three points of the camera route with Sky on Stars: stars visible all round, above and below the clock; no seam, gap or edge of the sphere.


    ```console
    $ capture_sky.py route00=22:08:00 route20=22:08:20 route40=22:08:40 shoot=09:41:22.4
    shot route00
    shot route20
    shot route40
    shot shoot
    ```

    Stars all round, above and below the clock, at all three points; no seam, gap or edge of the sphere in these pictures. The fourth is a shooting star.

    <img src="2026-12-24-tourbillon-starry-sky/engine-route.png" width="700">

    **PASS**
5. Desktop captures a few seconds apart with Twinkle Real differ in the bright stars only; with Twinkle Off they match.


    ```console
    $ capture_sky.py real-a / real-b (22:08:00 and 22:08:03, Camera drift Off), off-a / off-b (same, Twinkle Off), plain-a / plain-b
    $ python3 check_sky.py      (compares only pixels that are background in both Plain captures)
    Twinkle off: sky pixels that changed in 3 s: 0 in 0 12-px cells (of 793497 sky pixels)
    Twinkle real: sky pixels that changed in 3 s: 450 in 48 12-px cells (of 793497 sky pixels)
    ```

    **PASS**
6. Sky Plain gives the same picture as today, pixel for pixel, at a frozen clock.


    The capture in this plan was made by another engine build, so this compares the committed level and the new one with Sky on Plain in the same engine.

    ```console
    $ SKY_LEVEL=<HEAD's standalone .iff> capture_sky.py head=22:08:00
    $ capture_sky.py plain=22:08:00,Sky=2
    Plain vs HEAD: differing pixels 17962 over 8 levels 0 max 8 mean diff of those 1.6
    ```

    **FAIL** as written: not pixel for pixel. The brass pixels differ by at most 8 of 255 (one step of a 16-bit texture), from the one-texel inset. Without the inset, 369 edge pixels differed by up to 35. The background and everything untextured are the same. Since then every brass surface has been repainted, so there is no longer an old picture to match.
7. Follow Time of day captured at Day, Dusk and Night.


    ```console
    $ capture_sky.py follow-day=...,Sky=1,Time of day=2 follow-dusk=...,Sky=1,Time of day=3 follow-night=...,Sky=1,Time of day=4 plain=...,Sky=2
    shot follow-day
    shot follow-dusk
    shot follow-night
    shot plain
    ```

    <img src="2026-12-24-tourbillon-starry-sky/engine-states.png" width="700">

    **PASS**
8. cast1, three launches of the built pack: frames per second recorded next to the Phase 0 figure, at least 30. Install verified by hash.


    ```console
    $ task chromecast:profile DEVICE=chromecast-test-01 APP=clocks APK=clocks-joints-214a809d.apk LARGE_APK=336149077   (×3)
    J-f0f77ab40a5e installed 214a809d  fps 18.32  p50 50.1 ms
    J-72a93548a9fb installed 214a809d  fps 17.94  p50 50.1 ms
    J-d94abbdd5df5 installed 214a809d  fps 18.06  p50 50.1 ms
    ```

    **FAIL:** installed and verified by hash, but 17.9 to 18.3 fps, under the 30 fps floor. The clock was already at 18.4 to 18.9 fps without the sky. These runs are on the pack with the connected rings; three earlier attempts with the sky alone were refused for storage, then one launch gave 17.53 fps.

    Again on 2026‑12‑25, in the full pack with the painted textures, whose simpler shapes cut the scene from 59,798 triangles to 11,664:

    ```console
    $ task chromecast:profile DEVICE=chromecast-test-01 APP=clocks APK=clocks-full-47c5293a.apk LARGE_APK=336182131   (LEVEL triple_axis_tourbillon, ×3)
    J-67e8dd8f0c41 installed 47c5293a  fps 43.50  p50 16.7 ms
    J-36d4a45089dd installed 47c5293a  fps 49.48  p50 16.7 ms
    J-4ed384cdff3d installed 47c5293a  fps 50.10  p50 16.7 ms
    ```

    **PASS:** 43.5 to 50.1 fps with the sky on.

9. On the TV: the twinkling can be seen and is not distracting, and the clock still reads at Night. That is your call.


    Will, 2026‑12‑24, after the Pixel and cast2 installs: "looks good".

    **PASS:** your call. Later the same day, watching it on cast1: "sky looks amazing!"

### Checklist

- [x] **Steps recorded.** All nine above.
- [x] **Tests.** New [`tests/test_tourbillon_sky.py`](../../tests/test_tourbillon_sky.py), 12 tests, in the linux-test container.
- [x] **Regression guard.** n/a: new feature. The brass-edge bleed was found by step 6's pixel comparison, which has no unit test.
- [x] **Baseline failures.** `test_global_level_settings.py`: 180 passed, 1 failed on `balconysettings.oas` (Off|On radio buttons), which this work does not touch.
- [x] **Generated files fresh.** Level, settings header and schema, phone settings asset rebuilt from sources. Three settings rows moved the ID numbers of the Display and About rows; saved values are stored by name, so none is lost.
- [x] **Real target.** cast1, three launches with the sky and connected rings; under the 30 fps floor; over it since the textures (step 8). Installed on cast2 and the Pixel too.
- [x] **Before and after evidence.** [before](2026-12-24-tourbillon-starry-sky/before.png), [after](2026-12-24-tourbillon-starry-sky/engine-night.png).
- [x] **Shared state restored.** cast1 keeps its earlier pack (hash read back after each refused install); no setting was changed.
- [x] **Docs.** This plan; a background note in the first tourbillon plan.
- [x] **TODO.** `[verify T3]`, linking this plan.
- [x] **Commits.** Only my files and my own lines of `TODO.md`.
- [x] **Cleanup.** The captures are in `build-docker/tourbillon-captures/` (ignored by Git).

**Not verified:** the sky on a TV or a phone by me (your "looks good" is the only check); how the twinkling looks in motion (only stills and pixel differences were checked); a portrait screen; OpenGL ES (only the desktop's Mesa).
