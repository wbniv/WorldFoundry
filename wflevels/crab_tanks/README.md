# WF Crab Tanks

[![Eight different crabs riding a mixed signal](../../docs/diagnostics/2027-01-01-crab-tanks/mix.png)](../../docs/diagnostics/2027-01-01-crab-tanks/mix.png)

Start local playback in Homeboard and choose **Home settings → Screensaver → WF Crab Tanks → Preview**. Each waterline and its crab follow one of Sound Check’s eight bands. From left to right the residents are Red, Spider, Fiddler, Ghost, Decorator, the female fiddler, Blue and Bubbler. A quiet band leaves its crab afloat at 1.20 m. A full band raises the surface to 3.90 m.

An ordinary Android Dream or a direct launch has no audio session. For a silent demonstration, open the level settings and switch **Test pattern** from Homeboard to Sweep or Ensemble. Restore Homeboard to follow playback again. The [audio companion guide](../../docs/howto/audio-reactive-screensavers.md) covers the explicit session and its 300 ms expiry. No microphone is needed.

## Crab momentum

Watch a sharp beat. The water throws the crab up, then the crab keeps climbing as the water recedes. The crab lands on the moving surface, even if the next wave reaches it early. A slow swell carries it the whole way. Each crab responds to its own tank.

**Tanks → Crab momentum** is on by default. Turn it off to keep the claws and legs moving while the crab stays on the waterline. Turning off **Crab motion** or enabling reduced motion also cancels the flight. Switching **Full crab detail** preserves the flight.

[See the predicted paths, engine captures and TV deployment checks](../../docs/plans/2027-01-02-crab-tanks-momentum.md).

## Crab detail

The default meshes use fewer faces on the joints, eyes, shells and claws. Both mesh sets share the same skeleton and waterline offset. Only the visible set receives the pose each frame. Switch **Tanks → Full crab detail** on for the original close-up models. The setting takes effect during playback and leaves all eight bands, lights, bubbles and camera motion unchanged.

## What to look for

| Quiet | All bands high |
|---|---|
| ![All eight crabs at rest](../../docs/diagnostics/2026-12-31-crab-tanks/quiet.png) | ![All eight crabs near the rims](../../docs/diagnostics/2026-12-31-crab-tanks/full.png) |
| Fiddler only, with reflection enabled | Reduced motion |
| ![Raised golden tank](../../docs/diagnostics/2026-12-31-crab-tanks/fx-solo-Fiddler.png) | ![Water heights still follow the input](../../docs/diagnostics/2026-12-31-crab-tanks/fx-reduced.png) |

The **Tanks** section adjusts response, claw and leg motion, surface tilt, bubbles, camera drift and test input. Turning off crab motion leaves the crab on the moving surface. Reduced motion overrides the extra animation, holds light levels steady and slows the water.

**Tank lights** switches the emitting sills, eight Point lights, surface highlights and rising pulses independently. **Lighting** has the shared bloom and reflection controls. A single primary Point follows a band after it leads for 180 ms. A challenger needs a margin of 12 percentage points. Below 20% the leader releases. The primary and all eight secondary lights fit together.

The [design study](../../docs/plans/2026-12-31-crab-tanks.md) shows the intended square footprints. The level uses shallow glass sides to keep the outside columns clear of one another at the engine’s fixed 60-degree vertical field of view. The bubbles move as a group in each column. The lighting comparison in the study is simulated. The images here are native desktop captures.

[Walk through Homeboard Preview on both TVs](../../docs/diagnostics/2027-01-01-crab-tanks/verification/picker.md) · [Compare Blender with the native renderer](../../docs/diagnostics/2027-01-01-crab-tanks/verification/README.md)

[Open the Blender lighting preview](../../docs/diagnostics/2027-01-01-crab-tanks/verification/CrabTanks.blend) to adjust the eight spill lights in Rendered view. The [floor comparison](../../docs/plans/2027-01-02-crab-tanks-floor-lighting.md) shows the original and updated previews against the game.

## Android performance

With the camera moving, the lighter meshes raised [Cast1 from 26.14 to 29.96 FPS](../../docs/diagnostics/2027-01-01-crab-tanks/README.md). Cast2 held about 30 FPS at either setting. Light remains the default across devices.

The [Lenovo Tab P11 Pro](../../docs/diagnostics/2027-01-01-crab-tanks/tablet/README.md) sustained about 61 FPS at either setting. For smoother claw contours on the tablet, enable **Tanks → Full crab detail**. The [replay](../../docs/diagnostics/2027-01-01-crab-tanks/reproduce.md) drove all eight bands without live audio decoding.

[See the Android screenshots, install receipts and Cast1 FPS over time](../../docs/diagnostics/2026-12-31-crab-tanks/README.md).

The [Pixel 8 Pro](../../docs/diagnostics/2027-01-01-crab-tanks/pixel/README.md) averaged 119.95 rendered FPS in the replay. In a separate [live Homeboard test on the Lenovo](../../docs/diagnostics/2027-01-01-crab-tanks/tablet/live/README.md), the scene rendered at 60.75 FPS during MP3 decoding and 60.83 FPS at rest.

## Reproduce the checks

Build the level tools first. The builder imports the Crabs mesh factory, Crab Choir’s cast, eye treatment and bone poses, the Blender exporter and the live property catalog. It always regenerates the standalone and Android bundle together. The Android app uses the shared Choir receiver with a separate package and Dream.

```sh
WF_CONTAINER_IMAGE=blender scripts/in-linux-container.sh bash wflevels/crab_tanks/build.sh
scripts/in-linux-container.sh scripts/build-wf-game-container.sh --out /build/tanks -- -DWF_DEBUG_BRIDGE=ON
scripts/in-linux-container.sh env WF_GAME=/build/tanks/src/engine/wf_game xvfb-run -a python3 wflevels/crab_tanks/check.py --effects
scripts/in-linux-container.sh env WF_GAME=/build/tanks/src/engine/wf_game xvfb-run -a python3 wflevels/crab_tanks/check.py --flight
python3 -m pytest -q tests/test_crab_tanks.py
task build-crabtanks-apk
```

Use `--flight` to capture the push, upward coast and landing with a 30 Hz simulation. The VM tests run the same motion words at 20, 30, 60 and 120 Hz.

Run the check without `--effects` for the default lights. Use `--full-detail` to check the original rigs and their visibility switch. The check drives the eight input slots, waits for each envelope, checks the surface, edge, shell offset, Point power and pose status, and captures frames in `build/crab_tanks/`. With effects enabled it also checks leadership on each solo band and reset during reduced motion and silence. The optional pulse is short and may have faded before the settled screenshot.

To refresh Android art, copy a reviewed 1280 × 720 mix capture without an FPS counter to `docs/diagnostics/2027-01-01-crab-tanks/mix.png` and run `python3 scripts/gen-screensaver-android-icons.py crabtanks`. The [gallery preview](../../docs/release-2/README.md) uses the default detail capture listed in `docs/release-2/sources.json`.
