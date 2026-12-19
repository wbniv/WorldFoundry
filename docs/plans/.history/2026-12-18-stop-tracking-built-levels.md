| Date | Change |
|------|--------|
| [2026-12-18](https://github.com/wbniv/WorldFoundry/commit/c7fbd9cb2) | Level plan: D1 and D2 decided; list the 66 levels behind the 123 files |
| [2026-12-18](https://github.com/wbniv/WorldFoundry/commit/b32fce747) | Plan: stop tracking built levels and mesh pieces (for Will's review) |

<!--history-meta v1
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
