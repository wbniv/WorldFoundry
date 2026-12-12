| Date | Change |
|------|--------|
| [2026-12-12](https://github.com/wbniv/WorldFoundry/commit/1c80961d9) | cast1 perm page: 8192x8192 held 600 s in Gompa; results table and proposed art budget |
| [2026-12-12](https://github.com/wbniv/WorldFoundry/commit/1b9219330) | cast1 perm page: probe results in the plan; Gompa 4096x3584, 4096x4096, 8192x4096 sustained runs |
| [2026-12-12](https://github.com/wbniv/WorldFoundry/commit/442ef21c1) | cast1 perm page: measurement plan, gl-vram-probe keep/stack passes, first probe run |

<!--history-meta v1
1c80961d9	author	Will Norris
1c80961d9	added	31
1c80961d9	deleted	1
1c80961d9	files	1
1c80961d9	body	J-75d9fe03eeae: 8192x8192 RGB5_A1 perm page, 29.1 fps, GL mtrack 215 MB, load 23.5 s,\nno kill. Proposed: engine default unchanged (8192x8192 is safe), measured ceiling 128 MiB,\nper-level art budget 64 MiB, for Will to approve.\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPPT2SLYzteykNGTrK
1b9219330	author	Will Norris
1b9219330	added	19
1b9219330	deleted	1
1b9219330	files	1
1b9219330	body	600 s coordinator profiles of Cloudgate Gompa cooked in a scratch copy at three perm\npages (J-1e16627ed675, J-836d57ed94fe, J-e911e081dc9c): 29.0 / 29.3 / 28.9 fps,\nGL mtrack 99.6 / 103.6 / 139.7 MB, no kill or fatal in logcat.\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPPT2SLYzteykNGTrK
442ef21c1	author	Will Norris
442ef21c1	added	54
442ef21c1	deleted	0
442ef21c1	files	1
442ef21c1	body	The probe holds one perm page per size (2048x4096 to 8192x4096 kept, 8192x8192\nskipped at the 256 MiB MemAvailable floor) in RGB5_A1 and RGBA8 with no GL\nerror, and stacks nine 32 MiB pages (288 MiB) before the floor. Job J-774b780340eb,\nAPK wf-native-tests-481faa02addf6ac3.\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPPT2SLYzteykNGTrK
-->
