# Advent 24 Buildings: camera motion that shows the buildings are solid, and a way to steer it

**Tablet return-flight report, 2026‑12‑14:** Will saw a jerk in the automatic sequence. Dream's flight and door schedule sampled wall time directly, while the wide camera used a smoothed clock. The automatic sequence now uses the smoothed clock, maintaining the clock-anchored schedule while filtering frame-to-frame variation; interactive flights use smoothed frame time. Will watched the tablet and reported that it looked better, then approved the smooth version as the sole behavior. The precise cause of the original jerk remains unverified.

**TODO:** "Advent camera: motion, effects and user control" (T4), in [`TODO.md`](../../TODO.md). Parent plans: [Advent 24 Buildings](2026-12-01-advent-24-buildings.md), [building detail](2026-12-03-advent-building-detail.md).

**Will, 2026‑12‑03:** "now that we have true 3d buildings, we should do more camera motion/effects to actually show that off!!!" and "and/or a way for user to control the camera?" Also, about the yaw of the buildings (the building-detail plan asked whether it should be switchable): "why not?"

**Status:** decisions made 2026‑12‑03 (Will: "sure, take all your recommendations"): Orbit is the default with the Tour on top of it, steering is by holding the D-pad, the Tour plays in the Dream and in the app when idle, the haze is faint and a setting, touch drag and pinch follow, and the yaw becomes switchable (Phase Y). **Built and committed (2026‑12‑03): C0 the reference model, C1 the director with the Camera motion setting (Still, Drift, Orbit, Orbit and tour; default Orbit and tour), the tour pass in the Dream and in the idle app, C2 Camera control (hold the D-pad to turn and dolly, glide back after 4 s), and a faint build-time depth haze (the engine has no runtime write for fog, so it is not a checkbox; `ADVENT_NO_HAZE=1` builds without it). The generated director matches the reference over 31 000 frames of the zForth VM (worst 0.6 mm); [orbit capture](../diagnostics/advent-building-detail-2026-12-03/orbit-wide.png). **cast1 with the camera (release APK `9296fac639…`, J‑ffa4eff9c920, two 30 s runs, default settings, no castle): 33.2 and 31.8 fps, median 32.5, against 39.4 before it ([summary](../diagnostics/advent-building-detail-2026-12-03/cast1-camera-summary.json)): about 7 fps, above the 30 fps floor but the biggest single cost of the day. The camera moves no geometry, so the cost is what the orbit shows: from ±30° the side walls and the roofs fill more of the screen than the straight-on view did, and those are the textured parts. Untried levers, cheapest first: Camera motion Drift on the TV (the old straight-on view, to confirm the cause), a smaller sweep (ORBIT_DEG 20), the Roof texture and Wood side texture and Plaster side texture checkboxes.** **The close-up now arcs (part of C3): over the open-door hold the eye swings ±12° round the plaque and pushes in 12 %, eased at both ends so it joins the fly-in and the fly-out without a jump, and rests at the end of the arc through the fly-out; it is off when Camera motion is Still. The holds now ease in too (a steer and the glide back start gently), and the missing left side walls of the fitted wood and plaster buildings are fixed. The build with those two fixes is on cast1: 32.0 fps ([screen](../diagnostics/advent-building-detail-2026-12-03/closeup-arc-door12.png)).** The switchable yaw (Phase Y) is **dropped** (Will, 2026‑12‑04: "i don't think it's needed"): it needed about 70 extra actors for a 0.8° effect; the yaw stays baked in. **Everything together on cast1 (release APK `3d93d5b567…`: close-up arc, eased steering, side-wall fix, day 13; J‑f5fe99e1b31b, two 30 s runs): 31.6 and 32.1 fps, median 31.8, the same as before the arc and day 13 ([summary](../diagnostics/advent-building-detail-2026-12-03/cast1-final2-summary.json)).** Touch drag and pinch (C4) was built 2026‑12‑04 (see "Touch: drag to turn, pinch to dolly"). **The touch build on cast1 (release APK `4dbdaff354…`, default settings, J‑3d78775a44d2 installed it, J‑bfa14248adb4 profiled it, two 30 s runs after a 10 s warm-up): 31.3 and 31.4 fps, p50 33.4 ms, the same as the 31.8 before it ([summary](../diagnostics/advent-camera-touch-2026-12-04/summary.json), [screen](../diagnostics/advent-camera-touch-2026-12-04/screenshot.png)). The install job reported `install-foreground-changed` after the install was verified (another job had the TV); the profile then ran the new build. cast1 has no touch screen, so this run only shows that the touch code costs nothing.** **The faster touch (gain 3 for both, `kTau` 0.08; 7c40cd64d; the turn went to 6 afterwards, see "Touch") is in the `candles` release APK `f63771e193…`, built from a tree that holds it together with the six refitted fronts, the forest and the candles; registered as `advent-calendar` and installed on cast1 (J‑076873ea0624, 2026‑12‑04). The candles session measured that build on cast1 at 30.2 fps (58879a61e), so the six new fronts are inside the measurement.** Still to do: the tablet install (disconnected, `transport-unavailable` on readd J‑1b3eefe6f20b) and the Pixel (needs Wireless debugging), then Will's check of the faster touch on the tablet.** Rank T4 (a new input model across the reference model, the generated director and the settings, and a wrong turn is expensive); phases after the first are T3.

## What the camera does today

The wide shot sits 46 m in front of the front shelf and 30 m up, looking at the middle of the village ([`layout.py`](../../wflevels/advent_24_buildings/layout.py), `WIDE_EYE`, `WIDE_LOOK`). It drifts: the eye slides 4 m left and right over 30 s and 1.5 m up and down over 36 s, the look point 3 m. That is 8 m of travel against a 100 m wide set, so the buildings barely change angle and the facades read as flat pictures. The D-pad moves a focus ring from door to door, OK opens the door (a 2.5 s fly to a fixed three-quarter close-up, a 1.5 s swing, a hold), and holding OK for 1 s opens Level Settings ([`timeline.py`](../../wflevels/advent_24_buildings/timeline.py), `App.step`). The close-up is a fixed offset from the plaque. The renderer draws every view at 60° vertical, so there is no zoom or depth of field to play with: only the camera's position and look point, and the fog.

[![Camera paths from above, the remote's controls and the new settings rows](2026-12-03-advent-camera/planned-camera.png)](2026-12-03-advent-camera/planned-camera.html)

## What it needs to show off true 3D

Parallax is the cue that tells the eye a building is solid: the roof, the dormers, the awning, the plinth and the side walls change as the viewpoint moves. So the camera has to **move far enough to change the angle**, not just slide. These are proposals; each is a live setting or a plain default, in the same spirit as the texture rows.

1. **Orbit (the wide shot's new default).** The eye travels along an arc about the middle of the village, ±30° over about 70 s, with a slow rise and fall, instead of sliding 8 m. At ±30° the side walls, the roofs' undersides and the awning's depth come into view while the facades stay readable. The framing check in `timeline.py` (`wide_margin`) already proves no building leaves the screen over a drift cycle; it is extended to the arc, and the arc is shortened where it would fail.
2. **Tour.** Every 90 s the camera descends to a low pass along the front shelf (eye 7 m up, 17 m out), glides left to right in about 25 s looking slightly ahead, and rises back to the wide shot. A close, low, moving view is the one that makes the awning, dormers and relief look real. In the Dream, which plays itself, it is part of the cycle; in the app it plays when nobody has pressed a key for 60 s.
3. **Close-ups that move.** The three-quarter close-up becomes a slow arc of ±12° with a small push-in over the hold, so the open door and the building around it are seen from more than one side.
4. **Depth haze.** Fog is effectively off today (`FoggingStartDistance` 900 m). A faint haze that starts at 120 m and is full at 260 m pushes the back shelf and the ridge into the distance, which strengthens depth and costs nothing in triangles.
5. **User control (Will: "a way for user to control the camera?").** With only a D-pad, an OK and a Back, the cleanest scheme uses **holding**, so a tap keeps its meaning: a tap on a direction still moves the door focus; **holding** left or right (after 0.5 s) orbits, **holding** up or down dollies in and out and tilts a little, with limits (±40° and 22 to 70 m). When the key is released the camera stays for 4 s, then glides back to the automatic path. OK's tap and 1 s hold are unchanged. On the phone and tablet the same moves are a drag and a pinch (Q5).

Constraints that shape all of it: the generated director must mirror `timeline.py` exactly (the zForth VM test compares them frame by frame), the engine ignores a camshot's FOV, and every moving view must keep each building inside the screen (the margin test).

```mermaid
stateDiagram-v2
    [*] --> Auto
    Auto: Auto<br/>Orbit, Drift, Still or Tour<br/>by the Camera motion setting
    Manual: Manual<br/>the user holds a direction
    Hold: Hold<br/>released, 4 s
    Door: Door<br/>fly in, open, fly out
    Auto --> Manual: hold a direction 0.5 s
    Manual --> Hold: direction released
    Hold --> Manual: hold again
    Hold --> Auto: 4 s, glide back
    Auto --> Door: OK tap on an open door
    Manual --> Door: OK tap
    Door --> Auto: fly out ends
    Auto --> Tour: 90 s (Dream), 60 s idle (app)
    Tour --> Auto: pass ends
```

## Touch: drag to turn, pinch to dolly (phase C4, built 2026‑12‑04)

**What was there.** On a touchscreen phone or tablet the combined app draws no controller inside a level (`WFAndroidTouchLayout` hides it) and `dream_host.cc` hands touches only to the settings form and the menu rows, so the Advent app had no way to steer by touch at all. A TV remote reaches the level as joystick bits through `menuKeys`; so does a gamepad.

**What was added.** A small pure-C++ recogniser, [`level_gestures.h`](../../android/screensaver/src/main/cpp/level_gestures.h), turns touches into four spare joystick bits (`EJ_BUTTONB_E..H`, `0x10 0x20 0x40 0x80`). The Advent app switches it on (`TankPlayer.levelGestures(true)` from `AdventActivity`); no other flavor changes. The director reads the bits from the same raw-buttons mailbox as the D-pad and treats each as the **twin of a D-pad key**: the same hold timer, limits and glide back four seconds after release, but the timer starts at once and eases in over 0.2 s instead of waiting 0.5 s then easing over 0.6 s, and the rates are a multiple of the key's so a short drag or pinch shows: the dolly `TOUCH_GAIN` = 3 (27 m a second), the turn `TOUCH_AZ_GAIN` = 6 (90° a second). Will, 2026‑12‑04, on the tablet: "touch on tablet works, but it requires too much motion for too little change" (the first build had the key's rates); then, on the Pixel and the tablet with gain 3: "zoom is ok on both; rotate is too slow on both with touch", so the turn went to 6 and the dolly stayed at 3. A touch bit is not a D-pad bit, so it never moves the door focus or opens a door.

| Gesture | Bit | Same as | Effect |
| --- | --- | --- | --- |
| One finger dragged right | `BTN_TURN_L` | Left held | the camera turns left round the village, so the scene follows the finger |
| One finger dragged left | `BTN_TURN_R` | Right held | the camera turns right |
| Two fingers spread | `BTN_IN` | Up held | dolly in (to 22 m) |
| Two fingers pinched | `BTN_OUT` | Down held | dolly out (to 70 m) |
| Tap, a resting finger, a vertical drag | none | none | nothing, as before |

The recogniser is a **floating stick, not a position**: each finger has an anchor that trails it (time constant 0.08 s, never more than 40 dp behind). A bit is set while the finger is more than 3 dp (drag) or 4 dp (pinch) from its anchor, so the camera keeps turning while the finger keeps moving, stops about a fifth of a second after the finger does, and answers a reversal within three frames. The steering speed is fixed (three times the D-pad's), not the finger's. A direct position mapping would need an analog channel into the director, which the engine does not have; that is the trade made here.

```mermaid
flowchart LR
    F["fingers on the view<br/>(UI thread, MotionEvent)"] --> Q["touch queue<br/>(nativeTouch)"]
    Q --> P["pumpTouch on the game thread"]
    P -->|"settings form or menu row takes it"| R["release the gesture bits"]
    P -->|"otherwise, Advent app on a phone or tablet"| G["LevelGestures.event + tick<br/>(anchors trail the fingers)"]
    G -->|"bits E..H"| K["menuKeys<br/>(held mask and press latch)"]
    K --> J["HALInjectJoystickButtons"]
    J --> D["zForth director: av-steer<br/>raw bit = D-pad twin, no 0.5 s wait"]
    D --> C["camera eye and look"]
```

```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> Drag: one finger down
    Drag --> Drag: finger moves, bit set beyond 3 dp of its anchor
    Drag --> Pinch: second finger down, anchors reset
    Pinch --> Drag: a finger lifts, anchors reset
    Pinch --> Pinch: distance changes, bit set beyond 4 dp
    Drag --> Idle: last finger up or cancel, bits released
    Pinch --> Idle: cancel, bits released
    Idle --> [*]
```

**Tests.** `task test-level-gestures` (host, `tests/level_gestures_test.cpp`: dead zone, directions, the coast after the finger stops, reversing, two fingers, re-anchoring, pointers by id, cancel; a swapped direction was checked to fail it). `tests/test_advent_camera.py` gains the touch cases (a touch hold steers within 0.1 s where the key does not, a spread dollies, touch never moves the focus, the sign of the turn, the Camera control setting turns it off), and `tests/verify_advent_24_buildings_forth.py` adds touch segments to its frame-by-frame comparison against the zForth VM.

## The yaw switch (Will: "why not?")

Every building is turned by up to 0.8°, baked into its vertices. The reason it was not switchable is mechanical, not a judgment: a mesh actor turns about its own origin, and today the buildings' meshes sit in world coordinates with the actor at the origin, so a rotation would swing a building about the middle of the set. The fix is to give each building's actors their own origin at the building's centre (the geometry made local to it) and let the director write each building's heading from the **Building detail** checkbox. The shared aggregates (the roof, wood, plaster and pane meshes of all buildings) become one actor per building, which adds about 70 actors; the director writes the 170 or so headings only when the checkbox changes. The cost is measured, not assumed: actors and draw calls rise by about a third, so the phase ends with a cast1 profile, and if the draw calls cost more than 1 fps the shared meshes stay shared and the yaw stays baked in.

## Phases

| Phase | Work | Tier | Done when |
|---|---|---|---|
| C0 | The reference model: `timeline.py` gains the orbit, tour, manual steer and haze as pure functions, with the margin test over each path | T3 | the self-test and the margin test pass for every path |
| C1 | The generated director mirrors it; the **Camera motion** setting (Still, Drift, Orbit, Tour; default Orbit) and **Depth haze** | T3 | the VM test matches the reference frame by frame; the desktop capture shows the arc |
| C2 | **Camera control**: hold-to-steer in the reference and the director, with the settings row and the release glide | T4 | the scripted remote steers and returns; the existing key run still passes |
| C3 | The Tour pass, the moving close-up, the idle trigger | T3 | captures along the pass; the Dream cycle still ends on time |
| Y | The yaw switch: per-building actor origins and the heading write | T4 | the all-off review level is exactly square; the cast1 profile is recorded |
| C4 | Phone and tablet drag and pinch (Q5 = yes), README, install | T3 | **built 2026‑12‑04** (host test, model, VM match); the install and the touch run on the Pixel and tablet are pending |

Each phase ends with its own commit, the desktop check, and a 30 s cast1 profile of the default settings.

## Questions for Will

| # | Question | Recommendation |
|---|---|---|
| ~~Q1~~ | Default **Camera motion**: Orbit (±30° about the village), the old Drift, or Tour. | Orbit; Tour on top of it after a pause. |
| ~~Q2~~ | User control by **holding** the D-pad (taps keep their meaning), or a mode you switch into with a key. | Holding: no mode to forget, and OK and Back keep their jobs. |
| ~~Q3~~ | The Tour in the Dream only, or also in the app when idle. | Both: the app is also shown on a TV that nobody is pressing keys on. |
| ~~Q4~~ | Depth haze strength: faint (starts 120 m, full at 260 m), or none. | Faint, as a setting you can untick. |
| ~~Q5~~ | Phone and tablet: a drag orbits and a pinch dollies. | Yes, after the TV scheme works. |

## Verification (to run at the end of each phase; none run yet)

1. `python3 wflevels/advent_24_buildings/timeline.py --selftest` and `python3 -m pytest tests/test_advent_24_buildings_forth.py -q`: every camera path keeps all 24 buildings on screen, and the generated director matches the reference frame by frame, including a scripted hold and release.
2. `scripts/check-advent-24-buildings.py --capture-set --app`, plus a new `--camera` run that captures the arc, the tour pass and a held-key steer.
3. `task build-advent-apk`, then a 30 s cast1 profile of the default settings (the camera must not cost frames: it moves a camera, not geometry).
4. The Pixel and the tablet drive the same moves by touch, once lent.

### Pan jitter on the tour pass: the camera's own clock (2026‑12‑04)

**Will, 2026‑12‑04:** "the camera is jittery on pan of first row", the automatic pass. The tablet's frame pacing was steady (60 fps, 0.08 % missed refreshes), so a 150 s screen recording was measured instead: the picture advanced 1.2, 1.5 and 2.6 px in a repeating three-frame cycle (38 % standard deviation of the step). The cause is the wall clock being sampled when a frame starts, 12.5, 12.5 and 25 ms apart, while the frames are shown 16.7 ms apart. The fix keeps the camera on its own clock that moves a tenth of the way towards the wall clock each frame (`layout.CAM_SMOOTH`; a gap of a second snaps), and the steering on a smoothed frame time; `timeline.CameraClock` is the reference and the zForth VM matches it over 34 830 app frames. After: 11 % standard deviation and no cycle; cast1 29.97 and 30.05 fps. Numbers: [pan-steps.json](../diagnostics/advent-camera-2026-12-04/pan-steps.json); regression test `test_the_tour_pan_steps_evenly_when_the_wall_clock_is_sampled_unevenly`.

### The Depth haze checkbox (2026‑12‑05)

**Will, 2026‑12‑04: "do the depth haze checkbox".** Settings rows cannot reach the camera's fog from zForth, and a row added to `global_settings.inc` would appear in every level, so the engine gets two generic system mailboxes instead: `FOG_NEAR` (1937) and `FOG_FAR` (1938) in `mailbox.inc`. Writing one moves that distance of the camera's fog at once (`Level::WriteSystemMailbox`, with `RenderCamera::FogNear/FogFar/FogColor` accessors); reading returns the current value; the colour stays the Camera object's. A level that never writes them is unchanged. A new row **Depth haze** (checkbox, live, on by default, the last row so no field id moves; `forth.HAZE_FIELD` 151) is read by the director each frame (`av-haze`): ticked writes 110 m and 250 m (`layout.HAZE_ON`, the haze the Camera object starts with), unticked 900 m and 1000 m (`layout.HAZE_OFF`, out of sight). The director reads the two distances back into cells 596 and 597 after writing them.

Evidence, desktop Release engine, 12 December 18:00 (`docs/diagnostics/advent-haze-2026-12-04/capture_haze.py`; the unticked case is the review build `nohaze_build.sh`, `ADVENT_NO_HAZE=1`): ticked, the engine reports fog near 110 m and far 250 m ([haze-on-fog.txt](../diagnostics/advent-haze-2026-12-04/haze-on-fog.txt)); unticked, 900 m and 1000 m ([haze-off-fog.txt](../diagnostics/advent-haze-2026-12-04/haze-off-fog.txt)); [wide, haze on](../diagnostics/advent-haze-2026-12-04/day12-haze-on-wide.png) and [haze off](../diagnostics/advent-haze-2026-12-04/day12-haze-off-wide.png). At the wide shot the haze is faint by design (the back shelf is about 80 to 100 m away and the fog starts at 110 m), so the two pictures differ little. The zForth VM matches the model with the haze on and off. The Debug engine (`--dev`) builds with the new code but cannot load Advent: `binstrm.cc:301` asserts `len < 8000000` and the level's data is 9.7 MB, which is older than this change. The level is 37 659 triangles. APK `0540eb3c…`.

**Device check, cast1, 2026‑12‑12: FAIL, the app leaves the screen at launch, so the checkbox was not reached.** The release APK `95b808a55e6f…` (`task build-advent-apk` in a clean sparse worktree of `eed92974f`; the Advent texture sources are committed since `e1c8f60f2`) was registered as `advent-calendar` and installed on cast1 (J‑02cbb74752dc, verified) and on the Pixel 8 Pro (J‑05735db7c80c: installed, launch check `device-locked`). The haze check (hold OK for the Level Settings form, 22 rows down to Depth haze, Left for Off and Back, then Right for On and Back, a capture after each) never got a capture: `am start -W` returned and 5 s later the Google TV home screen was in front, so the job failed `target-left-foreground` (J‑62dce66bee27, and again with `foreground: observe`, J‑9504220ea3dd). A 20 s `record` job (J‑d16008cf684c) failed the same way before logcat was read, so there is no crash log yet. cast1 was restored to the build it had before, `advent-textures.apk` `05a9ce8332e9…` (J‑632fea798e15, re-registered as `advent-calendar`). Open: find why the build from `eed92974f` exits at launch (a logcat of the launch, then a Debug engine run of its levels), then repeat the check.

**Cause, 2026‑12‑12: Advent's `wf_args.txt` capped the perm page at 1024 × 1024, and the level's cooked perm page is now 2048 × 1920.** Not the haze. cast1's exit history (`task chromecast:app:diagnostics`, J‑12b06d53ac70) shows each launch of `95b808a55e6f…` as `native-crash`, status 6 (SIGABRT), about 2 s after the start; the coordinator keeps no logcat for an app that dies before its first foreground check, so the message came from the desktop engine instead (the container engine of 20:25 that day, the app's `wf_args.txt` flags, 40 s runs):

| Level | Perm limit | Result |
|---|---|---|
| `advent_24_buildings`, built 2026‑12‑04 (8.55 MB) | 1024 × 1024 | runs |
| `advent_24_buildings`, built from `eed92974f` (9.74 MB) | 1024 × 1024 | `Fatal Error: VideoMemory: the level's perm page is 2048x1920, over its 1024x1024 limit (--vram-perm-width/height)` |
| both levels from `eed92974f` (app and Dream) | engine default (8192) | run |

Since `b7ebf8f5d` (2026‑12‑04) a one-room level cooks its textures into the perm page, and the [perm-VRAM plan](2026-12-04-single-room-levels-use-perm-vram.md) decided that an app's `wf_args.txt` keeps only its slot and leaves the perm page and the page-edge ceiling to the engine defaults; the Clocks and the Aquarium were changed then, Advent was missed. **Fix:** `scripts/advent-levels.sh` writes only `--vram-slot-width=2048 --vram-slot-height=2048` (both its writers), and `scripts/check-advent-24-buildings.py` passes the same. `tests/test_advent_vram_args.py` (3 tests, PASS in the container) fails on the old script. Left as they were: the probe and review scripts (`device_test_apk.sh`, `package_assets.sh fps`, `atlas_probe_capture.py`, `texture_probe_capture.py`), which build their own levels. **Still to do:** the fixed APK on cast1 and the Pixel and the Depth haze Off and On captures; the APK build was held because the disk had 2.9 GB free. A second try from `9b74d54bc` (its bundle's `wf_args.txt` holds only the two slot lines) was stopped in the native build when the disk reached the 2 GB floor set for it; the worktree was removed. The Pixel was restored to `05a9ce8332e9…` (J‑d31632f9851c), as cast1 was.

**Other apps with their own `wf_args.txt` (read-only check, 2026‑12‑12).** The Dream-host flavors without the file (Planted, Seahorse, the test and spike flavors) take the host's 8192 perm default; the Clocks and the Aquarium set only a slot. Only the Condo app (`android/app/src/condo/assets/wf_args.txt`) still sets `--vram-perm-width/height=1024` (and a 4096 × 2048 ceiling). Its three levels (`condo_639_640`, `_touch`, `_tour`) are one-room levels last cooked in September and October 2026, before `b7ebf8f5d`; their perm page is 1024 × 1024 under `PERMPAGEX/Y=1024` in `textile.flags`, and `Room0.tga` is a 4 × 16 stub, so a rebuild should still fit, but that is not checked. At risk only if the Condo levels are re-cooked with more texture than the 1024 cap holds.

**Device check, cast1, 2026‑12‑13: PASS.** The fixed APK `0752d3525f04…` (`task advent-update` and `task build-advent-apk` from `c7bcb0e53`, which holds `9b74d54bc`; the bundle's `wf_args.txt` is the two slot lines) was installed on cast1 (J‑ac1e1e214ad5, launch verified) and the Pixel 8 Pro (J‑45f3fca64b65: installed; its launch check stopped at `device-locked`, and the coordinator does not unlock a phone). The check J‑b98dca745156 (`foreground: observe`) held OK for the Level Settings form, went 22 rows down to **Depth haze** (row 23 of 23 of the Advent Calendar sheet), pressed Left (Off) and Back, then opened the form again and pressed Right (On) and Back. The app stayed in front for all nine captures: [form, Off](../diagnostics/advent-haze-2026-12-04/cast1-haze-off-form.png), [scene, Off](../diagnostics/advent-haze-2026-12-04/cast1-haze-off.png), [form, On](../diagnostics/advent-haze-2026-12-04/cast1-haze-on-form.png), [scene, On](../diagnostics/advent-haze-2026-12-04/cast1-haze-on.png). With the haze off the far ridge and the hills behind the forest are sharp; with it on they fade into the blue of the sky. The orbiting camera is in a different place in the two scene captures, so they are compared by eye, not pixel by pixel. The frame counter read 29.7 (Off) and 30.1 (On). The job ended `failed`, `runtime-log-failure`, after every capture: its `logcat.txt` also holds the three earlier crashes of `95b808a55e6f…`, each `Abort message: 'FatalError: VideoMemory: the level's perm page is 2048x1920, over its 1024x1024 limit'`, which confirms the cause found on the desktop. Both devices were then restored to the build they had, `05a9ce8332e9…` (J‑e95dc704d056, J‑afc7465e574e), and `advent-calendar` is registered to it again; the fixed APK is kept as `~/tmp/wf-apk-frozen/screensaver-advent-release-vramfix-0752d352.apk`. **Not checked:** the Pixel launch (needs the phone unlocked) and the tablet (offline).

**Deployed, 2026‑12‑13 (Will: yes).** `0752d3525f04…` is registered as `advent-calendar` and installed on cast1 (J‑40be7dfa2d63: before `05a9ce8332e9…`, after `0752d3525f04…`, verified; no newer Advent APK existed in `~/tmp/wf-apk-frozen` or `build/coordinator-artifacts`). Launch check J‑c4d3d724ebfc: completed, the app in front at 8 s and 18 s, the village drawing at 30.0 fps, no abort in its logcat. Not deployed: the tablet (`readd` failed, no Wireless debugging advertisement; needs Wireless debugging on) and the Pixel (left on `05a9ce8332e9…` by Will's choice; it is locked).

**Pixel 8 Pro, 2026‑12‑13 (unlocked by Will).** Install J‑9be40758ef2a: before `05a9ce8332e9…`, after `0752d3525f04…`, verified. Launch check J‑070ae5385594: completed, the app in front for the 20 s run, its screenshot shows the village, and its logcat has no abort or `FatalError`. `advent-calendar` stays registered to `0752d3525f04…`. Still without it: the tablet (Wireless debugging off).
