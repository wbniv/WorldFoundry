# Marigold Plaza (`mexican_cuckoo_village`)

A Mexican cuckoo clock village on Lake Pátzcuaro: a civic clock house with four performers in its portal and a Xoloitzcuintli at the hatch. The plan is the contract: [2026-12-12-mexican-cuckoo-village.md](../../docs/plans/2026-12-12-mexican-cuckoo-village.md).

**State: built, waiting for the release review** (Phases 0 to 6; not in the Clocks pack). The textured village with its day and night, lit windows and candles, papel picado, fountain and lake; the clock with the Xoloitzcuintli calling the hours; four performers who walk round the square on the hour and play a solo each at `:15`, `:30` and `:45`; the island off the lakeshore; three seasonal sets by the date; and eleven live settings. Its shared parts are the [Marigold kit](../marigold_common/README.md).

## Files

| File | What it does |
|---|---|
| [build.sh](build.sh) | Builds the level in the Blender container: `generate.py`, then `build_level_binary.sh` into `wflevels/mexican_cuckoo_village{,-standalone}.iff` |
| [layout.py](layout.py) | The level's layout: imports the plan's numbers of record ([layout_data.py](../../docs/plans/2026-12-12-mexican-cuckoo-village/layout_data.py)) and adds the room, the Journey's look points and in-between points, the land behind the village, the candles and beds, the camera timing and the desktop override |
| [scene.py](scene.py) | This village's ground, ridge, pines and lake, and which kit parts stand where (no `bpy`), each mesh resting on local z = 0 |
| [timeline.py](timeline.py) | The reference model: the kit's camera on this village's route, its clock, troupe and life, by the clock, the date and the settings; `python3 timeline.py` runs the self-test |
| [director.py](director.py) | The zForth director: the kit's, for this village |
| [generate.py](generate.py) | Hands the layout and scene to the kit's exporter, which runs the gates first and stops on a failure |
| [capture.py](capture.py) | Desktop engine captures with the camera and clock checked against `timeline.py`, the dial's measured height, comparison sheets, the day, the seasonal sets, each setting, a one-call and a twelve-call hour, the promenade and the solos |
| [about.py](about.py) | The About card: name, version and picture (a stand-in until the dusk picture exists) |
| [record_show.py](record_show.py), [encode_show.sh](encode_show.sh) | A clip of the promenade and the solos from the desktop engine |
| [probe.sh](probe.sh) | Packs the built level into a one-level app for a cast1 measurement; with a minute, it plays that show over and over, and it can fix settings or switch each effect off and on in turn |
| [spikes/](spikes/) | Phase 0 spike levels (build into `build-docker/mcv-spike/`) |

## Build and check

```bash
bash wflevels/mexican_cuckoo_village/build.sh                      # Blender container; fails on any gate
python3 docs/plans/2026-12-12-mexican-cuckoo-village/layout_data.py   # "layout holds together"
scripts/in-linux-container.sh scripts/build-wf-game-container.sh      # the desktop engine, once
scripts/in-linux-container.sh xvfb-run -a -s "-screen 0 1920x1080x24" \
    python3 wflevels/mexican_cuckoo_village/capture.py /build/mcv-p4  # captures in build-docker/mcv-p4/
scripts/in-linux-container.sh python3 tests/verify_marigold_forth.py    # the director in the real VM against timeline.py
```

## Cameras

- **Journey** (the default): the plan's 14 stops plus 5 in-between points the clearance gate needed (`layout.VIA`), a Hermite spline, four eased laps a quarter (219 to 222 s a lap), each from and back to the front view, which holds through the show: 24 s on the hour, 14 s at the quarters.
- **Still**: the front view. Camera motion picks between the two.

**Desktop override** (debug bridge `set_mailbox`, zero on a device): mailbox 690 picks the camera: 0 the setting's, 1 Still, 2 to 6 the plan's review views (performance, market street, oblique, hillside, island).

## Settings

`MexicanVillageSettings` ([.oas](../../wfsource/source/oas/mexicanvillagesettings.oas)): Time of day, Camera motion, Parade, Houses (0 to 35, default 18), Numerals, Seasonal events, Marigold density, Candle glow, Window lights, Fountain and Papel picado, with the shared Rendering, Display and About pages. The director reads each with `property@`; field numbers are appended, never moved. On the desktop, set one with `--property="MexicanVillageSettings.Houses=35"`.
