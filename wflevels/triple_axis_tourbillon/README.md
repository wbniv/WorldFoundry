# Triple-axis Tourbillon

A clock for the [WF Clocks](../clocks-menu.manifest) pack: three rings, each turning inside the one outside it, round a balance wheel, on a pedestal with an hour dial, under a starry sky. A bead on the outer ring goes round once a minute. The rings take 60, 120 and 180 seconds a turn, so the whole pose repeats every six minutes. Close behind the balance wheel, a small gear swings with it and rocks the six gears round it the other way, tooth for tooth.

| Plan | What it added |
|---|---|
| [Triple-axis Tourbillon](../../docs/plans/2026-11-24-triple-axis-tourbillon.md) | The level and its concept picture |
| [Time of day lighting](../../docs/plans/2026-12-14-clocks-time-of-day-look.md) | Day, Dusk and Night light |
| [Starry sky](../../docs/plans/2026-12-24-tourbillon-starry-sky.md) | Stars that twinkle, a Milky Way, shooting stars |
| [Ring joints](../../docs/plans/2026-12-24-tourbillon-ring-joints.md) | Every ring hung on the one outside it |
| [Painted textures](../../docs/plans/2026-12-24-tourbillon-textures.md) | Textures after the concept picture |
| [Runtime lighting study](../../docs/plans/2026-12-25-tourbillon-runtime-lighting.md) | The lamp's own light over the painted textures: brushed highlights and reflections that stay toward the lamp as the rings turn |
| [The gears move](../../docs/plans/2026-12-31-tourbillon-moving-gears.md) | Gears that turn, close behind the balance wheel, and lamps that dim at Night |

## Files

| File | What it is |
|---|---|
| [`joints.py`](joints.py) | The clockwork as plain Python: what hangs from what, the meshes with their texture corners, the rotations. No Blender. |
| [`textures.py`](textures.py) | The fourteen painted textures, as numpy. `python3 textures.py sheet.png` writes a contact sheet. |
| `*-source.png` | Codex's pictures of the same fourteen textures. They are what ships; the build stops if one is missing. |
| [`lighting.py`](lighting.py) | The Lighting sheet's scenes, movements and steering, as director words. |
| [`sky.py`](sky.py) | The star plan, the twinkle waves, the shooting stars and the sky's director words. |
| [`model.py`](model.py) | The camera's route and the dial's phases. |
| [`generate.py`](generate.py) | Blender: turns all of the above into actors, materials and the director script, and exports the level. |
| [`build.sh`](build.sh) | Builds the level in the Blender container. |
| [`capture_pc.py`](capture_pc.py), [`rollover_pc.py`](rollover_pc.py), [`capture_sky.py`](capture_sky.py), [`settings_pc.py`](settings_pc.py) | Desktop engine checks and captures. `settings_pc.py` proves that every Metal, Highlights and Lighting row changes the picture. |
| `textile.flags` | The atlas page sizes. |

## Settings

The settings object is `TourbillonSettings` ([schema](../../wfsource/source/oas/tourbillonsettings.oas)): **Camera drift**, **Time of day**, **Sky** (Stars, Follow Time of day, Plain), **Twinkle** (Off, Real, Lively) and **Shooting stars**, plus the shared Show framerate and Mipmapping.

Four sheets came from the lighting study. The clock opens with one lamp, Brushed on every group and Reflections at 100%. For the clock as painted, set Lighting to As painted, the four groups to Plain and Reflections to 0:

- **Lighting** picks a set of lamps (As painted, One lamp, Two lamps, Showcase, From behind, Candlelight) and adjusts it: Turn, Raise, Brightness, Night lamps (how much of the lamps is left at Night), Warmth, Room light, and Movement (Still, Slow circle, Swing, Minute hand, Follow the day). Four more rows make the first lamp a [lamp in a place](../../docs/howto/lighting.md#lamps-in-a-place): Distance, Spread, Lamp shape (Point, Strip) and Ring shadows, which holds for all three lamps. With the form closed the arrow keys change the same Turn and Raise, and a small dial shows where the lamp is.
- **Form** sets how far back this form stands among the rings and how solid it is. The clock runs on behind it.
- **Metal** picks a shader for each group of parts: Rings, Wheels, Base and arms, Dial. The choices are Plain, Phong, Cel, Watercolor, Blinn-Phong, GGX and Brushed.
- **Highlights** shapes them: strength, size, Brushed stretch, Reflections, Grain, Metal colour, Steady small parts, Cel bands, Watercolor wash. Each row's help says which shader it needs.

The parts are material `METL` ([shader HOWTO](../../docs/howto/shaders.md#metal)); the hands, the seconds bead and the night lamps are not.

## Build and check

```sh
bash wflevels/triple_axis_tourbillon/build.sh                          # what ships
TOURBILLON_SETTINGS='Rings=GGX,Lighting=Showcase' bash wflevels/triple_axis_tourbillon/build.sh   # other defaults, to measure; do not commit
scripts/in-linux-container.sh python3 -m pytest tests/test_triple_axis_tourbillon.py tests/test_tourbillon_sky.py tests/test_tourbillon_joints.py tests/test_tourbillon_textures.py tests/test_metal_settings.py tests/test_tourbillon_lamps.py
scripts/in-linux-container.sh xvfb-run -a python3 wflevels/triple_axis_tourbillon/capture_pc.py 10:08:22 check.png
scripts/in-linux-container.sh xvfb-run -a python3 wflevels/triple_axis_tourbillon/rollover_pc.py
scripts/in-linux-container.sh python3 wflevels/triple_axis_tourbillon/settings_pc.py
```

The engine checks need a desktop engine at `build-docker/tourbillon/` (`scripts/in-linux-container.sh scripts/build-wf-game-container.sh --out /build/tourbillon`).

To compare this tree's clock with the untextured and code-painted ones on a device, `task build-clocks-tourbillon-test-apk` builds a WF Clocks pack holding just those three. It replaces the shipped pack on the device, so install the full pack again afterwards.

## How it works

- **Rings.** See [parts that turn inside turning parts](../../docs/howto/nested-rotations.md).
- **Surfaces.** See [painted textures made in code](../../docs/howto/painted-textures.md).
- **Sky.** Mesh mattes round the camera's eye: three domes, two layers of faint stars, 24 groups of bright stars that fade in and out, and one streak. See [the skydome](../../docs/howto/cuckoo-clock-village/day-night-and-sky.md#the-skydome).

## Measured

On cast1 the clock ran at 18.4 to 18.9 fps before the sky and 17.9 to 18.3 fps with the sky and the connected rings (2026‑12‑24). The painted version, which shipped until 2026‑12‑30, runs at 41 to 43 fps over a full camera lap, 30 in the close-up (2026‑12‑25, [the lighting study](../../docs/plans/2026-12-25-tourbillon-runtime-lighting.md#results-of-phases-0-and-1)).

With a Blinn-Phong, GGX or Brushed highlight on every part it holds 30 fps throughout, with one, two or three lamps, and with its settings form open ([Phase 3](../../docs/plans/2026-12-25-tourbillon-runtime-lighting.md#what-the-lamps-and-the-form-cost-on-cast1)). Cel (18 to 20 in the close-up) and Watercolor (9) do not reach our floor ([Phase 2](../../docs/plans/2026-12-25-tourbillon-runtime-lighting.md#what-it-costs-on-cast1)).
