# Shackleton Shift

[Astronaut rig and gait checks](../../docs/plans/2026-12-21-shackleton-astronaut-rig.md) · Two independently posed suits.

Clock 22 in [3D Clocks](../clocks-menu.manifest). This is an imaginary working base near the lunar south pole. The [design and references](../../docs/plans/2026-12-20-shackleton-shift-cuckoo-village.md) inform the equipment silhouettes and layout. The terrain, illumination cycle and vehicles are artistic approximations. The dial shows the device's local time.

## Build and review

Run from the repository root. Rebuild the runtime after registering the settings type.

```sh
scripts/in-linux-container.sh scripts/build-wf-game-container.sh --dev
bash scripts/clocks-levels.sh update shackleton_shift_cuckoo_village
python3 -m pytest -q tests/test_shackleton_shift.py
WF_WALL_CLOCK=2026-12-20T11:59:55@1 wflevels/shackleton_shift_cuckoo_village/run.sh --property=ShackletonSettings.Houses=12
scripts/in-linux-container.sh xvfb-run -a -s "-screen 0 1280x720x24" python3 wflevels/shackleton_shift_cuckoo_village/capture.py /build/ssdev SkyPass Survey21 Survey15 Survey8 FullFront Dial Disk0 Disk12 Disk23 Stride Profile Helmet Overhead Roman journey
ANDROID_HOME=/home/will/android-sdk-local task build-clocks-apk
```

The targeted build updates the level and its settings. The APK task packs the entire roster and verifies each standalone against the installed assets. The Dream rotation timer is supplied at build time. The original shift-change illustration supplies the loading screen and About artwork.

## Lunar sky

The [Connecting Ridge survey](../../docs/plans/2026-12-21-shackleton-sky.md) defines world +Y at 137.501985° true. **Earth**, **Sun disk**, **Stars** and **Solar lighting** are separate live switches. The first three control visibility. The fourth aims the directional light opposite the apparent Sun vector and attenuates it near the horizontal. Switching it off restores the earlier artistic light. The local time preview still controls ambient light and work lamps. Turn off all four to compare the previous sky.

The astronomical controls use UTC from 2025-01-01 through 2035-12-31 inclusive. Outside those dates the director hides the added sky and restores the original light. Inspect global cell 814 for coverage, zero outside the interval. A camera-relative placement keeps the bodies at infinity as the camera travels. The physical-angular-size spheres can be hidden by the ridge or the tower. Inspect mailbox 690 at 11 for an elevated survey facing +Y. The capture presets Survey8, Survey15 and Survey21 use UTC midnight in December 2026. SkyPass follows the actual Journey 40 seconds into December 21.

The level uses approximate surface illumination. The Moon’s local relief can block the disk without casting a matching shadow across the yard. Earth's globe uses the same directional and ambient light as the scene. It has a fixed Blue Marble map and no real-time weather. The distant skyline is a radial sample at the camp, with the authored foreground still in place.

## What to look for

- **Clock design** defaults to [50E · Terminator](../../docs/investigations/2026-12-21-shackleton-clock.html#50E). Read local 24-hour time across the centre. The gold disk fills from left to right over the local day and resets at midnight. The cyan ring counts elapsed minutes clockwise from twelve. Select Analog for the original moving hands and Numerals options.
- **Suit animation** switches between the articulated gait and a neutral pose on the same route. Turning off **EVA crew** parks both astronauts. The two walkers share a 15-joint mesh and have independent poses, step timing and ground shadows.
- The Journey follows the site loop four times a quarter. The camera rises over the two moving vehicle paths. The hold is 20.5 m south of the airlock to allow for the hauler. Still uses that same eye.
- At 15, 30 and 45 minutes past the hour the survey camera, reel and manipulator take eight-second solos. On the hour the sample rack leads. All carts return within 24 seconds. A shutter reveals the inspection head for one to twelve silent nods. Time continues to advance when the show is disabled.
- Houses adds up to twelve barrel modules in the plan's order. Six are visible initially. Daylight follows local time by default. The lighting override changes the work lamps and ports independently of the dial.
- Each job on the Movement sheet can be switched live. The hauler shuttles on the straight central freight lane, the excavator works a separate cut and two crew members patrol the frontage. Their positions and wheel angles are computed from wall time. The crane slews with its suspended load. Relay, outer hatch and service tools use independent cycles.
- Inspection mailbox 690 selects normal playback at 0, hold at 1, overview at 2, west at 3, ridge at 4 and front label studies at 5 and 6. Use 7 for the dial and 8, 9 and 10 for the profile, helmet and overhead views of the west walker at 10:00:15.400.

## Sources

The generator uses [the plan's site coordinates](../../docs/plans/2026-12-20-shackleton-shift-cuckoo-village/layout.json) and [the four-material source](textures/PROVENANCE.md). The procedural kit, props and terrain are in scene.py. Materials are cropped and packed into one mipmapped atlas. Contact patches stand in for projected shadows. Camera interpolation, dial labels, level export and the zForth helper conventions follow [Pier Boogie](../mondriaan_cuckoo_village/README.md). The Forth tests exercise the actual interpreter with live settings and jumps across midnight.

## Desktop captures

Captured at 1280 × 720 in the Linux development runtime under Xvfb. The on-screen counters are from the capture environment. Use physical-device measurements for playback performance.

[50E and articulated crew](../../docs/plans/2026-12-21-shackleton-astronaut-rig.md)

Earlier analog build · [Hour show with twelve modules](../../docs/diagnostics/shackleton-shift-2026-12-20/FullFront.png) · [Night and 24-hour numerals](../../docs/diagnostics/shackleton-shift-2026-12-20/NightArabic.png) · [Journey behind the solar wings](../../docs/diagnostics/shackleton-shift-2026-12-20/journey.png)

## Earlier Cast1 playback

On 2026-12-20 coordinator job J‑c536c4633ee8 recorded the nighttime Journey on Chromecast HD with the installed 22-clock bundle. The recording shows the camera moving past the habitat modules and solar field. To retrieve the clip and logs, run `task chromecast:evidence JOB=J-c536c4633ee8 OUT=build-docker/shackleton-deploy/cast1`.
