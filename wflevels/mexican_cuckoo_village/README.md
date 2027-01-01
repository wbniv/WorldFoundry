# Marigold Plaza (`mexican_cuckoo_village`)

A Mexican cuckoo clock village on Lake Pátzcuaro: a civic clock house with four performers in its portal and a Xoloitzcuintli at the hatch. The plan is the contract: [2026-12-12-mexican-cuckoo-village.md](../../docs/plans/2026-12-12-mexican-cuckoo-village.md).

**State: Phase 1, the grey-box, with its shared parts in the [Marigold kit](../marigold_common/README.md) (Phase S).** Flat-coloured blocks on the layout of record (the hillside east of the square), every house site at the maximum (35), and the Journey and Still cameras. No textures, no clock hands, no performers' animation, no settings holder; those are Phases 2 to 6.

## Files

| File | What it does |
|---|---|
| [build.sh](build.sh) | Builds the level in the Blender container: `generate.py`, then `build_level_binary.sh` into `wflevels/mexican_cuckoo_village{,-standalone}.iff` |
| [layout.py](layout.py) | The level's layout: imports the plan's numbers of record ([layout_data.py](../../docs/plans/2026-12-12-mexican-cuckoo-village/layout_data.py)) and adds the room, the Journey's look points and in-between points, the camera timing, the desktop overrides and the backdrop trial |
| [scene.py](scene.py) | This village's ground and backdrop trial, and which kit parts stand where (no `bpy`), each mesh resting on local z = 0 |
| [timeline.py](timeline.py) | The reference model: the kit's camera on this village's route, plus the backdrop trial; `python3 timeline.py` runs the self-test |
| [director.py](director.py) | The zForth director: the kit's, plus the backdrop trial's words |
| [generate.py](generate.py) | Hands the layout and scene to the kit's exporter, which runs the gates first and stops on a failure |
| [capture.py](capture.py) | Desktop engine captures with the camera checked against `timeline.py`, the dial's measured height, comparison sheets and the backdrop sheet |
| [spikes/](spikes/) | Phase 0 spike levels (build into `build-docker/mcv-spike/`) |

## Build and check

```bash
bash wflevels/mexican_cuckoo_village/build.sh                      # Blender container; fails on any gate
python3 docs/plans/2026-12-12-mexican-cuckoo-village/layout_data.py   # "layout holds together"
scripts/in-linux-container.sh scripts/build-wf-game-container.sh      # the desktop engine, once
scripts/in-linux-container.sh xvfb-run -a -s "-screen 0 1280x720x24" \
    python3 wflevels/mexican_cuckoo_village/capture.py /build/mcv-p1  # captures in build-docker/mcv-p1/
```

## Cameras

- **Journey** (the default): the plan's 14 stops plus 5 in-between points the clearance gate needed (`layout.VIA`), a Hermite spline, four eased laps a quarter (219 to 223 s a lap), each from and back to the front view, which holds through the show: 24 s on the hour, 8 s at the quarters.
- **Still**: the front view. With no settings holder yet, Still is reached through the desktop override.

**Desktop overrides** (debug bridge `set_mailbox`, zero on a device): mailbox 690 picks the camera (0 Journey, 1 Still, 2 to 5 the plan's review views: performance, market street, oblique, hillside); mailbox 691 picks the backdrop trial (0 none, 1 ridge, 2 slope).

## The backdrop trial (Phase 1 note, not a decision)

The held view lost the painting's hillside behind the clock house when the hillside moved east. Two stand-ins are built behind the north edge, outside the footprint so no house moves, hidden by default: a low far ridge, and a gentle slope rising from the north edge to meet the east hillside. Will decides; until then the level shows neither.
