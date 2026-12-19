| Date | Change |
|------|--------|
| [2026-12-19](https://github.com/wbniv/WorldFoundry/commit/855f939ff) | TODO and plan: Phase 1 of stop-tracking is done; two corrections to the census proposal |
| [2026-12-19](https://github.com/wbniv/WorldFoundry/commit/fbece2288) | TODO and plan: the level drift is closed, Phase 0 is done, Phase 1 is next |
| [2026-12-19](https://github.com/wbniv/WorldFoundry/commit/a3bbde3be) | Stop-tracking plan: Phase 0 census results |
| [2026-12-18](https://github.com/wbniv/WorldFoundry/commit/c7fbd9cb2) | Level plan: D1 and D2 decided; list the 66 levels behind the 123 files |
| [2026-12-18](https://github.com/wbniv/WorldFoundry/commit/b32fce747) | Plan: stop tracking built levels and mesh pieces (for Will's review) |

<!--history-meta v1
855f939ff	author	Will Norris
855f939ff	added	5
855f939ff	deleted	0
855f939ff	files	1
855f939ff	body	Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqQ9uDjrg9ufGTdbTgg
fbece2288	author	Will Norris
fbece2288	added	4
fbece2288	deleted	0
fbece2288	files	1
fbece2288	body	Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqQ9uDjrg9ufGTdbTgg
a3bbde3be	author	Will Norris
a3bbde3be	added	144
a3bbde3be	deleted	1
a3bbde3be	files	1
a3bbde3be	body	The census of 3f21ea05b (2026-new-level c963480bd plus the census) accounts for all\n1,357 tracked .iff: 368 rebuild identical, 149 different, 524 producer failed, 316\nno producer. All 19 clocks and 14 Aquarium tanks rebuild byte for byte: the drift in\nthe TODO item was the Mipmapping global (5d2c651b9), the one-room perm cook\n(b7ebf8f5d) and the Gompa About card (52e3ee0b5), since committed. What is broken\nis the rebuild tooling: clocks-levels.sh update refuses six clocks (day_night and\nseason_calendar not audited), Corolla's update fails in a fresh tree\n(tulip-palettes.json), and clocks-check/aquarium-check fail on the prep node before\nbuilding anything. The other different levels are stale but deterministic; the\n.blend files Blender writes hold process memory and never repeat. D2 list and what\nPhase 1 would untrack included; per-file table in census-3f21ea05b573.tsv.\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqQ9uDjrg9ufGTdbTgg
c7fbd9cb2	author	Will Norris
c7fbd9cb2	added	37
c7fbd9cb2	deleted	2
c7fbd9cb2	files	1
c7fbd9cb2	body	Will 2026-12-18: "D1, D2: as you recommend" (level cache in R2; unbuildable\nlevels stay tracked and listed). Will also asked for the level file names:\nthe 123 files are 66 levels, most stored as NAME.iff and NAME-standalone.iff;\nmonastery_village alone is 124 MB. Phase 0 census started.\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqNpfJ8nbYox2z1KzCP
b32fce747	author	Will Norris
b32fce747	added	201
b32fce747	deleted	0
b32fce747	files	1
b32fce747	body	Git tracks 1,357 .iff files (453 MB at HEAD), almost all build output: 123\nlevel files hold 426 MB and changed 723 times in a month; 1,185 mesh pieces\nthe exporter rewrites are most of the count. Phase 0 is a census of what\nmakes each file and whether it rebuilds byte for byte; then the pieces and\nthe levels leave Git as the bundles did on 2026-12-15. Open for Will:\nD1, where Codemagic gets levels; D2, levels that cannot be rebuilt.\nDiagrams and a terminal-output mockup with three states.\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqNpfJ8nbYox2z1KzCP
-->
