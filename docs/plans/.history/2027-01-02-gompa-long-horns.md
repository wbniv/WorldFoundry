| Date | Change |
|------|--------|
| [2027-01-02](https://github.com/wbniv/WorldFoundry/commit/2cab93746) | Clocks pack: rebuild 13 clocks with the sky seam fix; record the Gompa horns' checks |
| [2027-01-02](https://github.com/wbniv/WorldFoundry/commit/3c4e4c170) | Gompa: long horns beside either clockface, swelling as they sound every quarter |
| [2027-01-02](https://github.com/wbniv/WorldFoundry/commit/4b003ca34) | Plan: Gompa's long horns beside the prayer wheels, swelling as they sound |

<!--history-meta v1
2cab93746	author	Will Norris
2cab93746	added	20
2cab93746	deleted	11
2cab93746	files	1
2cab93746	body	task build-clocks-apk rebuilt every clock. Thirteen changed only in their sky\ndomes' texture positions, from the seam fix in 8b14978a6. The horns' cast1\nframe rate matches the old level's. The new pack is on cast2; cast1 refused it\nfor lack of storage.\n\nCo-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPvBDrRFhhj8ZVgcfm
3c4e4c170	author	Will Norris
3c4e4c170	added	50
3c4e4c170	deleted	2
3c4e4c170	files	1
3c4e4c170	body	The horns stand on the hall roof's corners, outside the prayer-wheel rack. A\n12 % bulge runs to the bell every 1.2 s while they would sound: six morph\ntargets, weighted by the director. They also play at :30 and :45, and until\n28 s on the hour. Fixes their tilt (they drooped) and the right-hand horn's\ninward faces. Lists texture_geometry, moved to clock_common yesterday, in the\nclocks' audited sources.\n\nCo-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPvBDrRFhhj8ZVgcfm
4b003ca34	author	Will Norris
4b003ca34	added	126
4b003ca34	deleted	0
4b003ca34	files	1
4b003ca34	body	Wireframes are drawn from the level's own meshes and cameras.\n\nCo-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPvBDrRFhhj8ZVgcfm
-->
