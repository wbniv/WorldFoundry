| Date | Change |
|------|--------|
| [2026-12-12](https://github.com/wbniv/WorldFoundry/commit/fc843b3b5) | Gompa renderer spikes and cast1 input frames, rescued from the gompa-deploy worktree archive |
| [2026-12-06](https://github.com/wbniv/WorldFoundry/commit/5d2c651b9) | Add Textile-packed mipmaps and measure cast1 memory |

<!--history-meta v1
fc843b3b5	author	Will Norris
fc843b3b5	added	1
fc843b3b5	deleted	1
fc843b3b5	files	1
fc843b3b5	body	From .worktree-preservation/gompa-deploy.tar.gz (the /tmp/wf-gompa-deploy worktree, base 808a76f07, removed\nin the 2026-12-07 cleanup). The three uncommitted engine spikes (mipmapping test, shader repeat inside a\npacked tile, page-flip profile scopes) are kept as a git diff from 808a76f07 with a README; it applies there\nand is reference only. The 23 untracked input frames (44 MB) the 30 FPS investigation read its FPS counter\nfrom become one 256-colour contact sheet (1.6 MB). The investigation now points at both.\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPPT2SLYzteykNGTrK
5d2c651b9	author	Will Norris
5d2c651b9	added	227
5d2c651b9	deleted	0
5d2c651b9	files	1
-->
