# Cloudgate Gompa: cast1 input frames behind the 2026‑12‑05 FPS readings

![All 23 frames, labelled with their job and frame number](contact-sheet.png)

These are the coordinator input frames (`input-frame-J-<job>-<n>.png`, 1920 × 1080) that the
Gompa 30 FPS work read its on-screen FPS counter from. They were left untracked in the
`/tmp/wf-gompa-deploy` worktree and survived only in `.worktree-preservation/gompa-deploy.tar.gz`
after the 2026‑12‑07 cleanup. On 2026‑12‑12 the 23 frames (44 MB) were reduced to the one
contact sheet above: 640 × 360 tiles, 256 colours, 1.6 MB. The counter in each tile's
lower-right corner is still legible. The full-size originals were not kept.

| Job | Frames | What the docs say it measured |
|---|---|---|
| J‑32fdcf1c6ea8 | 004, 007, 009, 012, 014 | scene groups hidden in the Still view ([investigation](../../investigations/2026-12-05-gompa-path-to-30-fps.md), [texture plan](../../plans/2026-12-05-gompa-texture-review-and-flags.md)) |
| J‑64582c182469 | 004, 006, 009, 011, 014, 016 | smoke and snow switches ([investigation](../../investigations/2026-12-05-gompa-path-to-30-fps.md)) |
| J‑308aef237ee9 | 004, 005 | the 720p diagnostic ([investigation](../../investigations/2026-12-05-gompa-path-to-30-fps.md)) |
| J‑048d6f943fa5 | 002, 003 | restored snow ([texture plan](../../plans/2026-12-05-gompa-texture-review-and-flags.md)) |
| J‑b472d9d9e4c3 | 002, 003 | textured-snow replacement, instrumented full release ([texture plan](../../plans/2026-12-05-gompa-texture-review-and-flags.md)) |
| J‑b0168d17c589 | 002, 003 | full release with the redistributed houses ([texture plan](../../plans/2026-12-05-gompa-texture-review-and-flags.md)) |
| J‑e30ede7e5c9a | 003, 005, 007, 009 | no doc names this job; the frames are settings-menu and scene views |

The settings-menu frames (about 90 KB each) show which switch was set before the next scene
frame was read.
