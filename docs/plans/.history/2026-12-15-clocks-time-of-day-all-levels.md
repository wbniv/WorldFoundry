| Date | Change |
|------|--------|
| [2026-12-15](https://github.com/wbniv/WorldFoundry/commit/bf794dc37) | Clocks Time of day merged: TODO and plan; fix a test the Aquarium merge broke |
| [2026-12-15](https://github.com/wbniv/WorldFoundry/commit/86193878d) | Time of day plan: the merged tree's test results |
| [2026-12-15](https://github.com/wbniv/WorldFoundry/commit/8368c79f8) | Time of day: the clock is readable in every look |
| [2026-12-15](https://github.com/wbniv/WorldFoundry/commit/632dd9c90) | Audit: require About in both packs, the camera choice and Time of day on clocks |
| [2026-12-15](https://github.com/wbniv/WorldFoundry/commit/6c4f2b3f3) | Time of day on Cloudgate Gompa |
| [2026-12-15](https://github.com/wbniv/WorldFoundry/commit/70a118d71) | Time of day on Cuckoo Village, Dutch Cuckoo Village and Lantern Bridge |
| [2026-12-15](https://github.com/wbniv/WorldFoundry/commit/58cee1029) | Time of day on Anamorphic Shards, Hour Tree, Corolla Gauge, Globe and Lava lamp |
| [2026-12-15](https://github.com/wbniv/WorldFoundry/commit/149dfabca) | Six clocks: Time of day for trains, pond, moon lantern, metronomes, lighthouse, mirrors |
| [2026-12-15](https://github.com/wbniv/WorldFoundry/commit/0b88ac0b8) | Time of day plan: Tide Harbour's evidence; take back the hook's TODO lines |
| [2026-12-15](https://github.com/wbniv/WorldFoundry/commit/8a881c1fa) | Tide Harbour: Time of day replaces Night preview; shared words and capture tool |

<!--history-meta v1
bf794dc37	author	Will Norris
bf794dc37	added	3
bf794dc37	deleted	1
bf794dc37	files	1
bf794dc37	body	test_incremental_single_screensavers copies the build scripts it runs, and\ntank_dependencies.py now imports aquarium_about.py.\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqQVYey3ZE9Gs2g3nNQ
86193878d	author	Will Norris
86193878d	added	2
86193878d	deleted	2
86193878d	files	1
86193878d	body	Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqQVYey3ZE9Gs2g3nNQ
8368c79f8	author	Will Norris
8368c79f8	added	67
8368c79f8	deleted	17
8368c79f8	files	1
8368c79f8	body	Corolla Gauge's scale was wound backwards, so Night left it dark; Hour Tree's Day flattened the trunk. Bamboo, Moon\nLantern, Lighthouse, Mirror and Haze, Hour Tree and Globe get a brighter Night, and two a brighter Dusk.\nscripts/check-clock-readings.py measures the contrast of each reading in captures.\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqQVYey3ZE9Gs2g3nNQ
632dd9c90	author	Will Norris
632dd9c90	added	51
632dd9c90	deleted	5
632dd9c90	files	1
632dd9c90	body	scripts/audit-level-settings.py checks that the form has each field, that the level's script reads it, and that the\nbuilt level carries its About card. --strict passes on the Clocks roster: all 19 levels have everything.\n\nThe level-building guide and the settings audit now say 19 of 19. The Time of day plan has its results, checklist and\nthe list of what was not checked. Tide Harbour's type test, stale since the moon and paper lantern fields, is repaired.\n\nPlan: docs/plans/2026-12-15-clocks-time-of-day-all-levels.md\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqQVYey3ZE9Gs2g3nNQ
6c4f2b3f3	author	Will Norris
6c4f2b3f3	added	19
6c4f2b3f3	deleted	0
6c4f2b3f3	files	1
6c4f2b3f3	body	Dawn, Day, Dusk and Night give the sky, the lights, the lit windows, the lamps, the dial's glow, the chimney smoke\nand the vultures another moment to show: 06:15, 12:00, 18:06 or 23:00. The hands, the shows, the walkers, the herd\nand the snow's months keep the real time. Local is the same as before: the old and new models agree on every value\nof 2,880 frames.\n\nThe field comes after the level's own, because the engine reads Yak coat and Flag colours by their place in the\nstructure. The edit in timeline.py stays out of the camera block. About 1.1.0.\n\nPlan: docs/plans/2026-12-15-clocks-time-of-day-all-levels.md\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqQVYey3ZE9Gs2g3nNQ
70a118d71	author	Will Norris
70a118d71	added	18
70a118d71	deleted	0
70a118d71	files	1
70a118d71	body	The setting gives the sky, the lights and the windows another moment to show: 06:15, 12:00, 18:06 or 23:00. The\ndial, the cuckoo, the parades and the lanterns' count keep the real time. Local is the script's old result.\n\nNew checks in the engine's Forth VM prove that a choice writes only the look. Two checks in\ntests/test_cuckoo_village_settings.py that already failed are repaired: Mipmapping was missing from the list, and\noas2oad needs its types file. All three are About 1.1.0.\n\nPlan: docs/plans/2026-12-15-clocks-time-of-day-all-levels.md\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqQVYey3ZE9Gs2g3nNQ
58cee1029	author	Will Norris
58cee1029	added	45
58cee1029	deleted	0
58cee1029	files	1
58cee1029	body	Local is the picture each level had before. The other four choices recolour the level's own lights; the Lava\nlamp's wall and table are baked colours, so their colour cells carry it. The digits, the tree, the gauge and the\nEarth's day side keep the real time.\n\nHour Tree: only its trunk was lit before, so Local shows a second trunk with that shading baked in, and its room\nmemory goes from 12 to 16 MB. Corolla Gauge: the new field comes after Palette, which the engine reads by its\nplace in the structure. All five are About 1.1.0.\n\nThe capture tool now takes Local once the picture has stopped moving, so a busy machine reports no false change.\n\nPlan: docs/plans/2026-12-15-clocks-time-of-day-all-levels.md\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqQVYey3ZE9Gs2g3nNQ
149dfabca	author	Will Norris
149dfabca	added	44
149dfabca	deleted	3
149dfabca	files	1
149dfabca	body	Their artwork was drawn unlit, so only what shines stays unlit and the two\nlights do the rest. Local is a white ambient light, which is the old picture\n(at most 0.02 % of pixels differ). Moon Lantern and Lighthouse keep their own\nlights in Local. The Moon Lantern's stone stays as bright as Local in every\nlook, because its hands are dark shadows on it.\n\nThe clocks build now rebuilds a level when its standalone wrapper, which holds\nthe memory sizes, changes. About versions 1.1.0.\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqQVYey3ZE9Gs2g3nNQ
0b88ac0b8	author	Will Norris
0b88ac0b8	added	32
0b88ac0b8	deleted	0
0b88ac0b8	files	1
0b88ac0b8	body	The pre-commit hook captured five old deferrals of the Tide Harbour plan into\nTODO.md. They are not part of this work.\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqQVYey3ZE9Gs2g3nNQ
8a881c1fa	author	Will Norris
8a881c1fa	added	89
8a881c1fa	deleted	0
8a881c1fa	files	1
8a881c1fa	body	Local, Dawn, Day, Dusk and Night change the sky, the lights, the windows and\nthe lanterns. The hands, the tide, the moon's phase and the calendar stay on\nreal time. Local is unchanged: 0.00 % of pixels at 10:08 and at 22:08.\n\nclock_common/time_of_day.py holds the words every clock will use, and\nscripts/capture-clock-looks.py changes the value through the level's own form\nin one running engine and compares the frames. About version 1.1.0.\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqQVYey3ZE9Gs2g3nNQ
-->
