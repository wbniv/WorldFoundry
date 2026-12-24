# Walden Pond · Mirror Cove

The camera holds Mirror Cove while the calendar, sky and water change. The dial and hourly performance always track the device’s local time. It is included in the WF Clocks rotation as Walden Pond.

See the [implementation audit and outstanding features](../../docs/plans/2026-12-22-walden-pond.md#implementation-audit) for the difference between this level and the proposed village. Screen drift keeps the eye fixed. Journey, Tour and the cabin exterior are still planned.

**Winter preview** · Select Winter and enable Seasonal ice with Manual ice off. For a moving freeze and thaw, choose Cycle and a five-minute year with Year position at zero. Leave Seasonal ice enabled and select Patches or Continuous. Ducks require completely open water. The dive and rain impacts stop at 1% coverage.

The [Walden Ducks study](../../docs/plans/2026-12-23-walden-ducks-level.md) remains a separate chooser entry with its own daily schedules and camera tour. Mirror Cove uses the same four adult rigs and shared black duckling model. The hen leads her brood around a 36-second circuit, the wood ducks take 49 seconds and the merganser takes 63 seconds. The hen leads her ducklings through the lower half of the open dial, over the reflection and out to the right. Farther back, the wood ducks cross the upper half going left. The merganser circles in open water on the right. The birds and wakes turn along the tangent to each route. The solid sapling can obscure distant ducks. Nearby birds pass in front of it. The reflected lower rim stays beneath the swimmers.

### Crossings in the desktop engine

The [capture checks](verify.py) compare matching frames with the flock on and off. Screen drift is off for these comparisons. Select a frame to see the full image.

| Hen over the reflection · 2.55 s | Drake behind the arch · 4.2 s | Drake in front on the return · 32.4 s |
|---|---|---|
| [![Hen crossing the lower rim][hen]][hen] | [![Drake disappearing behind the sapling][far]][far] | [![Drake covering the three o’clock mark][near]][near] |

[hen]: ../../docs/investigations/2026-12-24-walden-crossings/flock-51.png
[far]: ../../docs/investigations/2026-12-24-walden-crossings/flock-84.png
[near]: ../../docs/investigations/2026-12-24-walden-crossings/return-near.png

## Build and compare

Use the engine and tools from this checkout. The new settings actor changes the generated object tables. See the [level build guide](../../docs/level-building.md) for prerequisites.

```sh
task build
bash wflevels/walden_pond/build.sh
WF_WALL_CLOCK=2026-06-21T07:35:00@0 wflevels/walden_pond/run.sh -width=960 -height=540
python3 wflevels/walden_pond/verify.py --out /tmp/walden-check
```

Omit the wall-clock override to run in real time. The verification script saves matched frames and logs. It turns off the FPS overlay for pixel comparisons. For hardware profiling leave Show framerate enabled.

| Live option | Effect |
|---|---|
| Screen drift | Pan + zoom by default. Choose Off for the original framing, Pan for a moving crop or Zoom to keep the centre fixed. |
| Drift amount | 0–100%, default 80%. Zero restores the original frame. |
| Drift speed | 25–200%, default 100%. Only the projection changes speed. |
| Bank trees | Show the three rooted foreground trees and their seasonal foliage on the left. The right bank stays open above the reeds. |
| Season | Local follows the device date with New England seasons. Spring starts March 1, Summer June 1, Autumn September 1 and Winter December 1. Choose a fixed season or Cycle for an accelerated year. |
| Year length and position | Cycle lasts 5, 15, 30 or 60 minutes. Zero position follows local time modulo the period. Positions 1–100 hold the year in one-percent steps from March. |
| Parade | Master switch for the hourly performance, railway and quarter-hour wildlife. |
| Red squirrel, Kingfisher, Deer | Each defaults to on. Bank trees also controls the squirrel. |
| Wildlife timing | Quarter hours follows wall time. Review repeats the three solos every 30 seconds. |
| Ducks | On by default. The flock swims when the pond is completely ice-free. Any visible ice hides the flock until thaw. |
| Adult ducks | Choose 0–4 adults. The default is four. The limit counts enabled birds in menu order, skipping disabled birds. |
| Black duck hen, Wood duck drake, Wood duck hen, Merganser | Each adult has its own switch, on by default. Hiding an adult also hides its wake. |
| Show ducklings | On by default. Switch the brood off without losing the count. Hiding the black duck hen or setting Adult ducks to zero hides the brood. Restoring her brings back the selected count. |
| Ducklings | Seven by default. Choose 0–12 to follow the black duck hen. |
| Paddle | On by default. Turn off joint movement while the birds continue to swim and bob. |
| Wakes | On by default. Show short crests behind the four adults. |
| Loon size | Small, Medium and Large span 8%, 10% and 12% of the dial including the bill. Medium is the default. The wing tips stay on the time axes. |
| Breathing | The clock loon’s breast rises and settles over 4.6 seconds. |
| Blinking | The red eye closes for about 0.18 seconds every 7.7 seconds. |
| Head turns | The loon glances toward the viewer every 16 seconds and turns as the swimming loon approaches its dive. |
| Loon dive | Let a second loon swim in, dive and resurface on the opposite side. Frozen water keeps this bird offstage. |
| Hourly waves | Count the hour with expanding rings, independent of ambient Ripples. A light ring crosses the ice in winter. |
| Marker flashes | Light all twelve cuts for 0.2 seconds per count, even if Hourly waves is off. |
| Time of day | Local follows an illustrated seasonal day. Force Dawn, Day, Dusk or Night for comparisons. |
| Daylight loop | Independently cycle one day in 5, 15, 30 or 60 minutes with Local selected. |
| Weather | Calm, Changing, Mist, Rain, Snow or Overcast. Mist, Precipitation, Impact rings, Cloud shading and Dial protection can each be disabled. |
| Seasonal ice | Off by default. Enable to freeze and thaw with the calendar, fixed season or Cycle. |
| Manual ice | Overrides Seasonal ice. Enable to use Ice coverage from 0 to 100%. Ice transition selects Abrupt, Patches or Continuous. |
| Reflection quality | Low keeps authored copies. Medium through Ultra use the shared planar pass where supported. Off leaves the clock complete. |
| Smooth wood | At zero Wash select diffuse Phong or face lighting on both arcs. |
| Wash | Raise Watercolor from zero to 25%, then 100%. Positive Wash selects the WCOL versions of both arcs. Return to zero to restore the Smooth wood choice. Both pairs stay resident. |
| Granulation, Edge pigment, Paper tooth | For comparison use 30%, 20%, 0%. Reset uses the defaults in the [shared sheet](../../wfsource/source/oas/watercolor.inc). |
| Shore reflection | Hide the inverted banks, trackside trees and moving train reflection. The lower clock arc and marks remain. |
| Sky sheen | On by default. Reflect the warm opening in the dusk sky. Independent of Ripples and Shore reflection. Cloud shading, night and ice suppress the highlight. |
| Ripples | Move the sun glints and rock the reeds in the same rhythm. The colour texture retains quiet water detail. |
| Breeze | Set wind strength from 0 to 100. The default is 15. A travelling gust passes through 14 clumps on both banks. Set Breeze to zero to see just the water motion. Switch Ripples off as well to hold the reeds still. |
| Train | Show the locomotive, tender, two coaches and their effects. The track and trees stay in place. |
| Crossing | On the hour by default. Every minute and Every 20 seconds repeat the event without speeding up the hands. |
| Smoke | Master switch for stack animation and drawing. Cylinder steam remains independent. |
| Smoke detail | Under Locomotive smoke select Light, Balanced (default), Soft or Full. The next frame takes its phase from the wall clock. |
| Draw smoke | On by default. Turn off with Smoke enabled to measure animation while hiding the plume. |
| Steam | Toggle the small cylinder jets timed to the driving wheels. |
| Train reflection | Keep the shore visible while hiding just the reflected vehicles. |

## Seasonal wildlife

All five switches in **Seasonal wildlife** default to on. For the [illustrated review](../../docs/plans/2026-12-24-walden-seasonal-wildlife.md), force Season and Time of day, then change one setting at a time.

| Switch | How to see it |
|---|---|
| Blue jay | Choose Winter, enable Seasonal ice and keep Parade on. Choose Quarter hours → Wildlife timing → Review to repeat the landing, counting nods and departure every 30 seconds. In normal playback the bird arrives two seconds before the hour. The centre loon stays on the dial. |
| Fish rises | With no ice, look right of the hands. A high jump alternates with a shallow rise every 12 seconds. Both leave two spreading rings. |
| Fireflies | Choose Summer and Dusk or Night. Fourteen lights drift above the two banks. Translucent halos pulse without changing the scene exposure or using point lights. |
| Migrating geese | In Spring and Autumn, seven geese travel in opposite seasonal directions during the first 18 seconds of each elapsed minute. |
| Floating leaves | Choose Autumn and open water. Ten groups turn and move aside near adult duck wakes. Disable Wakes or Ducks to see the current alone. |

To scrub seasonal motion, follow the [Blender instructions](#scrub-the-solos-in-blender) below and append `--season autumn` to the Python command. The other choices are `spring`, `summer` and `winter`. These 720 frames isolate the seasonal cast at dusk, including the wake response without the duck models. The winter study forces ice and Review timing. Inspect transparency, reflections and final lighting in the engine.

## Quarter-hour wildlife

Choose **Quarter hours → Wildlife timing → Review** or run the command below. The hands and hourly performance keep wall time. Each visitor has eight seconds onstage, followed by two quiet seconds in Review. Turning an animal off leaves its slot empty. Entering midway through a solo shows its current pose.

```sh
wflevels/walden_pond/run.sh '--property=WaldenSettings.Wildlife timing=1'
```

| Local minute | Review start | Animal and motion | POSE joints |
|---|---:|---|---:|
| :15 | 0 s | Red squirrel runs down the oak, pauses, reverses and climbs back. Its tail follows the body with a delay. | 12 |
| :30 | 10 s | Kingfisher skims in from the right, banks and flies out. Wing tips trail the shoulder stroke. | 7 |
| :45 | 20 s | Doe steps to the far shore, drinks and backs away. Knees and ankles flex on the return stroke. | 18 |

See [desktop frames](../../docs/plans/2026-12-22-walden-pond.md#quarter-hour-wildlife). The [rig generator](wildlife.py) builds native armatures and weighted meshes. Only the active solo writes the shared pose block at mailboxes 1250–1303. Visibility uses 1236–1238 and the director uses 1240–1243 for timing and placement.

### Scrub the solos in Blender

After building the level, sample the exported director in the zForth VM. Supply the resulting keys as the second preview argument. Without this argument the preview still shows the original ice study.

```sh
mkdir -p build-docker
python3 tests/verify_walden_wildlife.py build-docker/walden-solos.json
WF_CONTAINER_IMAGE=blender scripts/in-linux-container.sh blender --background --factory-startup \
  --python-exit-code 1 --python wflevels/walden_pond/generate.py \
  --python wflevels/walden_pond/preview.py -- /build/walden-solos.blend /build/walden-solos.json
blender build-docker/walden-solos.blend
```

The three timeline markers start at frames 1, 241 and 481 at 24 FPS. The preview uses the runtime joint order and actor transforms. It holds open water and approximates the lit materials with emission for inspection. Check final shading in World Foundry.

## Watch the six o’clock show

[Silent autumn capture](../../docs/plans/2026-12-22-walden-pond/desktop/six-oclock.mp4) · [Seasonal models and timing](performance.py)

```sh
WF_WALL_CLOCK=2026-10-10T05:59:55@1 wflevels/walden_pond/run.sh -width=1280 -height=720
pytest -q tests/test_walden_pond_settings.py
```

The clock loon stays at the pivot through every season. Its three motion controls default to on and work independently of Ducks and Parade. The swimming loon arrives two seconds before the hour and dives on the right. Look for a small wake, then count the larger rings from the centre. They start one second after the hour and repeat every 1.4 seconds. Each marker flash starts one second after its ring launches. The last flash at six starts at +9 seconds. Noon and midnight count twelve, ending with a flash at +17.4 seconds. The loon surfaces on the left and swims out of view. The wall clock determines each pose directly, so a late start skips elapsed counts.

Spring has budding branches. Summer has a green canopy and open water. Autumn has copper foliage and floating leaves. With Seasonal ice enabled, winter replaces the reflected lower arc with bubbles and adds frost to the upper wood. The shore, train reflections and ambient water motion switch off on the ice. Breeze can still move the reeds. The calendar staggers eight canopy groups. The ice begins at the margins in November and recedes from the centre in March. The illustrated dates are independent of observed weather.

## Watch the crossing

[Desktop recording](../../docs/plans/2026-12-22-walden-pond/desktop/crossing.mp4) · [Railway models and director](railway.py)

```sh
WF_WALL_CLOCK=2026-06-21T09:59:55@1 wflevels/walden_pond/run.sh -width=1280 -height=720
wflevels/walden_pond/run.sh '--property=WaldenSettings.Crossing=2'
```

Smoke starts to gather two seconds before the hour. The locomotive emerges from behind the trees, then the tender and two coaches cross. By 16 seconds past the hour, all moving railway actors are hidden. The director reads the wall clock each tick, so entering halfway through shows the current pose. Wheel angle follows distance divided by wheel radius. The crank pin and coupling rod share that angle. Mirrored copies turn in the opposite direction. The scene is silent.

### Locomotive smoke

For a matched comparison use Every 20 seconds, Low reflections, Rain, Summer and Dusk. Enable all four adults, twelve ducklings and Pan + zoom. Keep the train reflection and cylinder steam on. The [Cast1 study](../../docs/diagnostics/walden-train-2026-12-24/README.md) found that the original plume cost 7.88 FPS during seconds 3–8 of each crossing. In the [follow-up](../../docs/diagnostics/walden-smoke-2026-12-24/README.md), Balanced raised the crossing from 20.80 to 28.04 FPS at 1080p.

| Smoke detail | Active puffs | Layers each | Quads |
|---|---:|---:|---:|
| Light | 5 | 2 | 10 |
| Balanced | 10 | 2 | 20 |
| Soft | 10 | 4 | 40 |
| Full | 30 | 4 | 120 |

The [director](railway.py) updates only the selected group. Each puff grows and fades over four seconds. Light and Balanced lean the cards along the trail and keep young puffs close to the chimney. Soft uses every third Full puff. Five cylinder jets have their own gate. All share one 256 × 256 RGBA texture with four nested alpha contours. The stock shader discards transparent texels with `wf_alpha_cutout`. The director fades the layers together via material slot zero. Keep `covevapour.tga` off the mipmap list. In this build adding it blackened the transparent margins. The verification script checks the sunset against the same shot without smoke.

## How the dial stays whole

[Blender generator](generate.py) · [Colour maps](maps.py) · [Clock plan](../../docs/plans/2026-12-22-walden-pond.md) · [Material authoring](../../docs/howto/shaders.md#camera-styles-and-watercolor)

The working dimensions use metres, with two engine units per metre for near-plane clearance. The eye is 0.65 m high and 3.35 m back. A slender 8.2 cm sapling follows a smooth semicircle spanning 2.4 m. The generator builds the upper wood as a curved tube and inverts the lower profile through the waterline. Short strokes of shadow sit at the feet. Grain follows the bend. Both profiles use the same source pattern, with a cooler tint below water. Corner normals provide continuous lighting across the UV seam.

For an opaque pond, place each virtual point P on its eye ray at E + s(P − E). A constant positive s preserves perspective. Use the same scale of 0.28 for the solid arch, upper marks, birds, their swimming paths and wakes. This preserves their relative depth. The pond copies of the rigs are clipped at the waterline before export. The reflected arc uses 0.30 and the wet cuts use 0.27. Both stay ahead of the ice at 1.29 m and behind swimmers crossing those pixels. The hour wing uses 0.235, minute wing 0.25 and hub 0.22. Seven upper marks own both endpoints. Five lower marks complete the dial. The short hour wing rotates in front of the long minute wing. Both are seen edge-on. A curved wrist and fine dark tip match the original painting. Their centre lines bend in opposite directions, with the tips exactly on the time axes. The wing meshes use separate feather maps with a shared UV pattern. A small loon sits at the common wing root. Only the breast scales vertically. The head and eye share a yaw axis through the neck. The wing roots and short strokes of reflected plumage stay fixed. The Blender preview keys these movements. The runtime also responds to the approaching diver. The shore copies use separate depths behind the dial.

This trick requires a fixed eye. Moving the camera without reprojection will separate the feet from the water. The [shared reflection pass](../../docs/howto/shaders.md#planar-reflections) changes scenery behind the clock. The lower arch still uses the fixed eye. The sky and ice are composed for this lens.

## Check screen drift

The [interactive study](../../docs/plans/2026-12-23-screensaver-drift.html) uses the same framing formula as the [Blender preview](preview.py). [Bank geometry](bank.py) includes forked trunks, exposed roots and stones. The eye stays fixed through the entire path, so the two halves of the dial continue to meet at the waterline.

To repeat the exposure estimate, capture the same night view at 10:08 with the FPS counter off and on. Run from the repository root after building the level.

```sh
mkdir -p /tmp/walden-exposure
python3 - <<'PY'
from pathlib import Path
from wflevels.walden_pond.verify import capture

for name, fps in (("winter", 0), ("nightfps", 1)):
    capture(Path("/tmp/walden-exposure"), name, Ducks=0, Season=4,
            **{"Time of day": 4, "Screen drift": 0, "Show framerate": fps})
PY
python3 wflevels/walden_pond/exposure.py /tmp/walden-exposure
```

The [script](exposure.py) holds the picture and digits still and applies the default drift once per simulated second for an hour. It writes `still.png`, `moving.png` and `rim.png`. The counter digits can vary between runs. The rim uses a conservative 16-pixel band. These maps estimate where details spend time and do not measure panel wear.

## Review a year

```sh
wflevels/walden_pond/run.sh --property=WaldenSettings.Season=5 \
  '--property=WaldenSettings.Seasonal ice=1' \
  '--property=WaldenSettings.Reflection quality=3' \
  '--property=WaldenSettings.Ice transition=2' \
  '--property=WaldenSettings.Weather=1'
```

Set Time of day to Dusk for the original sunset. The [implementation plan](../../docs/plans/2026-12-23-walden-pond.md) includes an interactive timing diagram. In Blender the packed ice map shows control channels. Review the actual threshold, live reflections, opacity animation and calendar in the running level.


## Review Mirror Cove in Blender

The preview keys the camera’s focal length and sensor shift through ten minutes of default drift in ten seconds. Compare the lens at the same elapsed drift time in the engine. The calendar and loon use their own animation timing.

Run this after building Walden Pond. The preview runs after export, so its camera, keyframes, UV flips and display materials stay out of the level.

```sh
WF_CONTAINER_IMAGE=blender scripts/in-linux-container.sh blender --background --factory-startup \
  --python-exit-code 1 --python wflevels/walden_pond/generate.py \
  --python wflevels/walden_pond/preview.py -- /build/cove.blend
blender build-docker/cove.blend
```

Use camera view and render frames 1, 61 and 121 for open water, half coverage and full freeze. The timeline runs through a freeze and thaw in ten seconds, starting at 10:08 in summer with Dusk forced. It shows the authored shore, the default bird, wing movement, head turn, blink and breathing. Compare against the [fixed-frame checks](verify.py) with Ducks off. Blender uses unlit paint and linear compositing, so the dusk water looks warmer and bark shading is flatter. Check live reflections, texture filtering, weather, wildlife and the continuous mask in the engine.

[Freeze contours](shore_ice.py) rank the pond samples visible through the fixed camera. A single field drives the threshold texture and sixteen bands cut from a shared triangular grid. Patches rounds to the nearest band. Continuous uses a packed threshold when supported and fades the leading band on the fallback path. Abrupt changes at half coverage. The director samples the lower arc at export and fades from reflected bark to trapped air as the middle third of those samples freezes. The upper sapling stays visible. See the [recovery study](../../docs/plans/2026-12-23-mirror-cove.html) for the earlier failure and comparison settings.
