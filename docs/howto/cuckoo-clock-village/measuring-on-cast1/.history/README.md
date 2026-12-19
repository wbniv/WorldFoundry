| Date | Change |
|------|--------|
| [2026-12-17](https://github.com/wbniv/WorldFoundry/commit/48b8580bc) | Village HOWTO: the shared modules match the shipped levels again, and local CI runs their tests |
| [2026-12-12](https://github.com/wbniv/WorldFoundry/commit/9eff57b9e) | Village HOWTO: cast1 measurement resources (frame-profile reader, presented-frame gate, log template) |

<!--history-meta v1
48b8580bc	author	Will Norris
48b8580bc	added	1
48b8580bc	deleted	1
48b8580bc	files	1
48b8580bc	body	Nine tests failed. In each real mismatch the level or the host was right and the HOWTO had not followed:\n- sky_forth reads <p>-look-sod, the Time of day word the Dutch village uses since 70a118d71; override_daylight goes,\n  clock_common/time_of_day.py is the setting.\n- sky takes `drawn`, for Yule Lads' Cove's two sets of domes and Sky Off (c43158b97).\n- smoke_pose takes `wind`: the cove's turning drift and lean (3057f9a54, 05f409146); smoke_sway goes.\n- cloud_sea takes a radius, 140 m as Cloudgate Gompa has it (19f68df61). Gompa's director and meshes do not change.\n- load_timeline.py reads the staged progress lines of 41490ddb5; it had silently lost the asset markers.\nThe rest needed files that are not in git: a profile run is now a fixture, and the replay tests pack the committed\nclocks instead of skipping without the local pack.\n\nscripts/local-ci.sh has a village-howto step, on every commit.\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqQVYey3ZE9Gs2g3nNQ
9eff57b9e	author	Will Norris
9eff57b9e	added	34
9eff57b9e	deleted	0
9eff57b9e	files	1
9eff57b9e	body	frame_profile.py reads --frame-profile windows, summarises a run as plans report it,\ncompares A/B/A against the A-to-A drift and pairs Journey windows by lap phase;\npresented.py generalises the flowers report's profile-job statistics, cadence, memory\nand gate. 14 tests in the container, including the Yule Lads' Cove cast1 table and the\nflowers verdict reproduced.\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPPT2SLYzteykNGTrK
-->
