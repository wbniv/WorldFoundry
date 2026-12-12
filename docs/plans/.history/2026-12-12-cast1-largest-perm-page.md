| Date | Change |
|------|--------|
| [2026-12-12](https://github.com/wbniv/WorldFoundry/commit/442ef21c1) | cast1 perm page: measurement plan, gl-vram-probe keep/stack passes, first probe run |

<!--history-meta v1
442ef21c1	author	Will Norris
442ef21c1	added	54
442ef21c1	deleted	0
442ef21c1	files	1
442ef21c1	body	The probe holds one perm page per size (2048x4096 to 8192x4096 kept, 8192x8192\nskipped at the 256 MiB MemAvailable floor) in RGB5_A1 and RGBA8 with no GL\nerror, and stacks nine 32 MiB pages (288 MiB) before the floor. Job J-774b780340eb,\nAPK wf-native-tests-481faa02addf6ac3.\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPPT2SLYzteykNGTrK
-->
