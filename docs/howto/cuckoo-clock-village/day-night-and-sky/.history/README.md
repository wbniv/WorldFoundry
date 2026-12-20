| Date | Change |
|------|--------|
| [2026-12-18](https://github.com/wbniv/WorldFoundry/commit/22ca51d7b) | Day-night module: five villages call it, and it is the standard for every village |
| [2026-12-17](https://github.com/wbniv/WorldFoundry/commit/48b8580bc) | Village HOWTO: the shared modules match the shipped levels again, and local CI runs their tests |
| [2026-12-12](https://github.com/wbniv/WorldFoundry/commit/4d7c39a6c) | TODO: move villages onto the shared water and smoke-and-translucency modules |

<!--history-meta v1
22ca51d7b	author	Will Norris
22ca51d7b	added	8
22ca51d7b	deleted	6
22ca51d7b	files	1
22ca51d7b	body	The German and Dutch villages, Yule Lads' Cove, Lantern Bridge and Cloudgate\nGompa now take their day-night envelope, sky layers, light tables and window\nstagger from docs/howto/cuckoo-clock-village/day-night-and-sky/day_night.py.\nEach level was rebuilt before and after the change, and all 15 outputs\n(.lev, .iff, -standalone.iff) are byte-identical. Every timeline frame() and\ndirector's Forth text is also identical, and the builds are deterministic.\n\n- Module: daylight(smooth=) and sky(ite=) for clockexpr (Gompa),\n  LIGHTS_GERMAN; the Dutch sky Forth pinned literally; a clockexpr test.\n- sky_dome.build(flat_nadir=True): nadir flattening is optional. Every\n  village keeps the default, Gompa included, because turning it off changes\n  how the sky looks; GOMPA_FLAT_NADIR=0 builds the variant to compare.\n  check_sky_dome.py checks both settings.\n- German village: envelope, light table and window times from the module;\n  alpine_sky.py stays (moving it changes the look; the plan lists why).\n- HOWTO: the module and builder are standard for every village (Will,\n  2026-12-18), with an acceptance-checklist line; Marigold Plaza's plan\n  specifies its day and night on the module.\n\nPlan: docs/plans/2026-12-18-day-night-module-adoption.md\n\nCo-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqQVYey3ZE9Gs2g3nNQ
48b8580bc	author	Will Norris
48b8580bc	added	2
48b8580bc	deleted	2
48b8580bc	files	1
48b8580bc	body	Nine tests failed. In each real mismatch the level or the host was right and the HOWTO had not followed:\n- sky_forth reads <p>-look-sod, the Time of day word the Dutch village uses since 70a118d71; override_daylight goes,\n  clock_common/time_of_day.py is the setting.\n- sky takes `drawn`, for Yule Lads' Cove's two sets of domes and Sky Off (c43158b97).\n- smoke_pose takes `wind`: the cove's turning drift and lean (3057f9a54, 05f409146); smoke_sway goes.\n- cloud_sea takes a radius, 140 m as Cloudgate Gompa has it (19f68df61). Gompa's director and meshes do not change.\n- load_timeline.py reads the staged progress lines of 41490ddb5; it had silently lost the asset markers.\nThe rest needed files that are not in git: a profile run is now a fixture, and the replay tests pack the committed\nclocks instead of skipping without the local pack.\n\nscripts/local-ci.sh has a village-howto step, on every commit.\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqQVYey3ZE9Gs2g3nNQ
4d7c39a6c	author	Will Norris
4d7c39a6c	added	45
4d7c39a6c	deleted	0
4d7c39a6c	files	1
4d7c39a6c	body	Two T3 items for the new sub-HOWTOs' modules, with the captures they leave open\n(Gompa's smoke fade slot, the coplanar pairs found in shipped villages).\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPPT2SLYzteykNGTrK
-->
