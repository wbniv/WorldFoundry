# Yak gait study

A study level in the manner of `flag_spike`: Cloudgate Gompa's lead caravan yak (`CaravanYak0`, the village's own body,
leg models and yak sheet) walking on a striped ground, so its four-leg lateral-sequence walk can be watched and filmed.
Plan: [docs/plans/2026-12-03-yak-gait-study.md](../../docs/plans/2026-12-03-yak-gait-study.md).

| File | What it does |
|---|---|
| `gait.py` | The programme: reference model, self-test, zForth director (`script`). The legs are posed by the village's own `timeline.yak_legs`. |
| `generate.py` | Blender: the yak (via the village's `town.py`, `yaks.py`, `yaktex.py`), the ground and sky box, the camera, the director. |
| `build.sh` | Blender container, then `build_level_binary.sh` → `wflevels/yak_gait_study-standalone.iff`. |
| `capture.py` / `capture.sh` | One engine run per frame with the clock frozen (container, xvfb), then ffmpeg on the host: mp4, GIF, PNG strip. Frames from another level or engine build are discarded, not reused. |
| `hoof_plot.py` | Host (git, matplotlib): each hoof along the ground against time, before the planted-hoof fix (read from git) and now. |

The walk is a function of the wall clock (`mm*60 + ss`): 0.4375 m/s, a 1.6 s gait cycle of one 0.70 m stride (duty
factor 0.75, each planted hoof fixed to the ground; see the plan's "Planted hooves"), a 6.3 m track of nine strides crossed
in 14.4 s and jumped back. The camera jumps with the yak and the ground repeats every stride, so the poses and the ground
are exactly the same either side of the jump; only the sky box's far corners, at the frame's sides, shift on the horizon.
Shots alternate per lap (side-on, then three-quarter front), so live the jump falls on the cut. Red ground markers are one
stride apart; the light and dark stripes are 17.5 cm (a quarter stride), so a planted hoof's slide would show against them.

    bash wflevels/yak_gait_study/build.sh
    bash wflevels/yak_gait_study/capture.sh          # frames into build-docker/yak-gait-study/, media into the Gompa plan's yaks/
    python3 tests/verify_yak_gait_study_forth.py     # the director in the real zForth VM against gait.py (run in the container)
