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

Build, test and capture (from the repository root):

```sh
bash wflevels/lantern_bridge/build.sh
scripts/in-linux-container.sh python3 -m pytest -q tests/test_lantern_bridge.py
scripts/in-linux-container.sh bash -c 'xvfb-run -a -s "-screen 0 1280x720x24" python3 wflevels/lantern_bridge/capture.py \
    --engine /build/wf-game/src/engine/wf_game /build/lantern-caps 10:08:00 12:00:08.4 21:40:00'
```

The engine must know the `LanternBridgeSettings` type (`scripts/build-wf-game-container.sh`). Hold OK for one
second for the settings: Camera motion (Journey or Still), Window and lantern lights, Time of day, Show framerate, Mipmapping and the About sheet. `LANTERN_NO_SETTINGS=1`
builds a probe without the holder, for an engine that predates the type; the director then uses the defaults.
