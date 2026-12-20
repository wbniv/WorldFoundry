# Lantern Bridge

A Chinese water-town cuckoo clock (idea 21): a white-walled town of dark tiled roofs around a canal and a stone
arch bridge, a clock gable over the waterside square, and a troupe in five bays. At the hour the pearl bearer leads
a jointed dragon on its poles round the square, two lions dance on their marks, the drummer plays, and a golden
carp leaps from its pool once for each hour. The pearl, a lion (left on even hours, right on odd) and the drum take
the quarters. [Plan](../../docs/plans/2026-12-02-chinese-water-town-cuckoo-village.md)

| File | What it is |
|---|---|
| `layout.py` | every number: the town, the bays, the dragon's loop, the marks, the Journey keyframes, the mailboxes |
| `timeline.py` | the reference model: every pose from the local clock; `python3 timeline.py` runs its self-test. Its sky, lights and lit windows call the [shared day-night module](../../docs/howto/cuckoo-clock-village/day-night-and-sky/README.md) (`daylight`, `warmth`, `sky`, `light_writes`, `window_lit`) |
| `director.py` | compiles the same formulas to the level's zForth director |
| `town.py`, `materials.py` | the original procedural geometry and its material atlas; the water disc comes from the shared [water module](../../docs/howto/cuckoo-clock-village/water/README.md) |
| `clearance.py` | build gate: the Journey and its near plane clear the town; the boat clears the arch |
| `generate.py`, `build.sh` | the Blender export and the build (Blender container, then levcomp and iffcomp) |
| `capture.py` | desktop captures at any local time |
| `lantern-panorama-source.png` | the skydome panorama (Codex, `gpt-6.1-terra`), tinted for dusk and night by `clock_common/sky_dome.py` |
| [willow.png](willow.png) | Four original willow sprays with an alpha channel, generated with OpenAI image generation on 20 December 2026. |

## Stone bridge

[Before](../../docs/diagnostics/lantern-bridge-2026-12-20/bridge/before.png) · [After](../../docs/diagnostics/lantern-bridge-2026-12-20/bridge/after.png) · Journey at 10:03:38

The deck follows a continuous curve over a 24-segment arch. The stone ring projects 7 cm on both sides. Open balustrades follow the deck with bevelled caps. The bridge uses 1,300 triangles including the lantern posts, up from 1,040. The build checks the underside of the exported geometry at 17 points across the boat’s beam.

## Willow at the landing

[Before](../../docs/diagnostics/lantern-bridge-2026-12-20/willow/before.png) · [After](../../docs/diagnostics/lantern-bridge-2026-12-20/willow/after.png) · Journey at 10:03:14

Hold OK for one second and adjust **Lantern Bridge → Trees** from **1 to 6**. The default keeps the original willow by the landing. Higher values add the west bridge approach, basin, west and east ends of the near bank, then the rear waterfront. The setting takes effect during the same run. Use Journey to see all six sites. [Compare one and six trees across the front view and Journey](../../docs/diagnostics/lantern-bridge-2026-12-20/willow/trees.jpg).

The full-size willow’s hanging sprays extend 30 cm farther down. The shorter crown shoots keep their original length. Nine tapered forks support 54 curved leaf sprays. Three groups sway independently with the original director timing. The trunk and twigs use separate bark tiles. Blender scales the foliage to 512 × 256 for the existing 1024 × 1024 permanent texture page. The two-sided cutout material lets the canal show through the leaves.

Use Journey at 10:03:20 for the close pass. The packed-level test checks all three materials and verifies that each spray contains holes and visible pixels.

## Build, test and capture

Run from the repository root.


```sh
bash wflevels/lantern_bridge/build.sh
scripts/in-linux-container.sh python3 -m pytest -q tests/test_lantern_bridge.py
scripts/in-linux-container.sh bash -c 'xvfb-run -a -s "-screen 0 1280x720x24" python3 wflevels/lantern_bridge/capture.py \
    --engine /build/wf-game/src/engine/wf_game /build/lantern-caps 10:08:00 12:00:08.4 21:40:00'
```

The engine must know the `LanternBridgeSettings` type (`scripts/build-wf-game-container.sh`). Hold OK for one
second for the settings: Camera motion (Journey or Still), Window and lantern lights, Trees, Time of day, Show framerate, Mipmapping and the About sheet. `LANTERN_NO_SETTINGS=1`
builds a probe without the holder, for an engine that predates the type; the director then uses the defaults.
