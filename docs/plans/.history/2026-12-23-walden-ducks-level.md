| Date | Change |
|------|--------|
| [2026-12-23](https://github.com/wbniv/WorldFoundry/commit/bf29cad81) | Record the fixed Walden Ducks build on cast1: one launch at 32.4 fps |
| [2026-12-23](https://github.com/wbniv/WorldFoundry/commit/52993e4d0) | Walden Ducks: thinner wake crests and a feathered wing patch |
| [2026-12-23](https://github.com/wbniv/WorldFoundry/commit/7fb82b9d5) | Record Walden Ducks on cast1: three launches at the 30 fps floor |
| [2026-12-23](https://github.com/wbniv/WorldFoundry/commit/fbfac4855) | Add Walden Ducks to the Clocks pack with the standard clock settings |
| [2026-12-23](https://github.com/wbniv/WorldFoundry/commit/a39c5b0c7) | Build the Walden Ducks level and prove it in the desktop engine |
| [2026-12-23](https://github.com/wbniv/WorldFoundry/commit/584a3ce43) | Port the Walden Ducks timeline to zForth and prove they agree |
| [2026-12-23](https://github.com/wbniv/WorldFoundry/commit/5dfadcdeb) | Add the Walden Ducks reference timeline and its tests |
| [2026-12-23](https://github.com/wbniv/WorldFoundry/commit/679604131) | Prove the Walden duck models in the desktop engine |
| [2026-12-23](https://github.com/wbniv/WorldFoundry/commit/d3546233f) | Plan the Walden Ducks level: a cove, a brood and a day's schedule |

<!--history-meta v1
bf29cad81	author	Will Norris
bf29cad81	added	12
bf29cad81	deleted	2
bf29cad81	files	1
bf29cad81	body	Build ef4de472 installed over another session's ae2f1cfa and verified by hash.\nThe Journey camera was too far off to judge the wake or wing patch on the TV.\n\nCo-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqMwFQ6ccdpbpsRCBAH
52993e4d0	author	Will Norris
52993e4d0	added	28
52993e4d0	deleted	0
52993e4d0	files	1
52993e4d0	body	Seen in the brood-crossing capture: the wake's crests were fat shards from the\nlow Brood camera, and the wing patch was a flat parallelogram. The crests now\nstart clear of the hull and thin out along the arm; the patch is drawn as\nfeathers in the shared art.py, so the poster, textures, atlas, title pictures\nand menu preview are rebuilt. The legs seen through the water are by design.\n\ntask walden-ducks-engine: 9 passed. task test-walden-ducks-engine: 13 passed,\n224 positions matched. Not yet on cast1.\n\nCo-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqMwFQ6ccdpbpsRCBAH
7fb82b9d5	author	Will Norris
7fb82b9d5	added	55
7fb82b9d5	deleted	16
7fb82b9d5	files	1
7fb82b9d5	body	Three coordinator profile jobs on cast1 with APK 4156984b, each a fresh\nlaunch by level id with default settings: 29.97, 30.18 and 29.97 fps\npresented, every frame two refreshes, install verified by hash, the\nlevel on screen in each screenshot. Main-thread update plus render is\nabout 31 ms of the 33.4 ms budget; the Forth director is 5.3 to 6.4 ms.\n\nThe plan's checklist is filled in. Step 12 is not met as written: I\nchanged no device setting, but have no screensaver reading from before\nthe first job, and the installed APK is this build. Twelve ducklings on\ncast1 are an open TODO item.\n\nCo-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqMwFQ6ccdpbpsRCBAH
fbfac4855	author	Will Norris
fbfac4855	added	119
fbfac4855	deleted	2
fbfac4855	files	1
fbfac4855	body	The level is the last row of the Clocks menu, with an About picture, a\ndrawn loading picture (the hen and seven ducklings, from the poster's\nart, never an engine capture), a settings form and a registry row. The\npack has no supported way to keep a level out of rotation, so it is in.\n\nIts settings now follow the Clocks standard: Time of day (Local, Dawn,\nDay, Dusk, Night) plus a Fast day switch, default On, in place of the\nplan's Time; Camera motion (Journey, Still, Brood, Wood ducks,\nMerganser) in place of View. They map onto the director's unchanged\nindexes. The shared Time of day test passes for it without a skip.\n\nRerun by me: test_clock_time_of_day 30 passed; test-walden-ducks-engine\n13 passed, 224 positions matching the timeline. A subagent reported the\npack tests at 2 failed, 512 passed, both failures also on a clean HEAD\n(the 14 == 12 roster and balconysettings.oas), and both audits passing\nfor this level.\n\nCo-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqMwFQ6ccdpbpsRCBAH
a39c5b0c7	author	Will Norris
a39c5b0c7	added	151
a39c5b0c7	deleted	1
a39c5b0c7	files	1
a39c5b0c7	body	A cove with one flat water face, a north shore with rushes, a wooded\nwest bank and lily pads; the black duck hen with up to 12 ducklings, the\nwood duck pair and the merganser, each driven by the verified Forth\ndirector; a wake behind each adult; five camera views; light and sky\nfrom a private copy of the shared day-night module.\n\nAdds the waldenduckssettings settings object (Time, Season, Ducklings,\nView, Paddle, Wakes) by the level-building recipe. No other engine or\nexporter change.\n\ntask test-walden-ducks-engine, rerun by me: 12 passed in 161 s; 192\npositions match the timeline in 12 runs, worst 0.0001 cm of life size;\nDucklings 0, 7 and 12 show 0, 7 and 12; the director and bindings use\n35,537 of 131,072 bytes of dictionary. A subagent built it and measured\n43 to 45 FPS in a Release build with software rendering on this PC, and\n10 to 12 FPS in Debug with ASan. Nothing has run on a device.\n\nCo-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqMwFQ6ccdpbpsRCBAH
584a3ce43	author	Will Norris
584a3ce43	added	5
584a3ce43	deleted	2
584a3ce43	files	1
584a3ce43	body	wflevels/walden_ducks/director.py generates the level's Forth from\ntimeline.py's own constants and route tables. Inputs (wall clock and six\nsettings) and outputs (place and pose for each of 16 actors) go through\noverridable words for the next phase to bind to the engine.\n\ntask test-walden-ducks-forth runs it in the real zForth VM: 12,133\nsamples, worst position 0.006 mm of life size, worst heading 0.000001\nturns, worst joint 0.00007 turns, 49 clock jumps identical to a fresh\nstart. The director takes 19,645 bytes of the 131,072 byte dictionary.\nI reran it and the 66 level tests; both pass.\n\ntimeline.py: inline numbers became named constants and two helpers were\nsplit out; no behaviour change.\n\nCo-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqMwFQ6ccdpbpsRCBAH
5dfadcdeb	author	Will Norris
5dfadcdeb	added	17
5dfadcdeb	deleted	1
5dfadcdeb	files	1
5dfadcdeb	body	wflevels/walden_ducks/timeline.py is the single source for the cove's\nroutes, the daily and seasonal schedule, the hourly whistle and every\nduck's place and pose, as one stateless function of the clock. 66 tests\ncover the plan's steps 1 to 5: schedule by block and season, single file\nat 15 cm for broods of 0 to 12, speed ceilings, continuity, room bounds\nand clock jumps. 66 passed in 266 s in the container.\n\nThe plan records the readings phase 2 had to make, chiefly that Fast day\ndoes not share its four minutes evenly. The level scale is set to 4.\n\nCo-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqMwFQ6ccdpbpsRCBAH
679604131	author	Will Norris
679604131	added	3
679604131	deleted	3
679604131	files	1
679604131	body	task walden-ducks-engine exports the committed .blend through the\nstandard exporter, level compiler and texture cook, runs the review\nlevel headless in the container and compares engine captures with a\ndrawing of the exported mesh. A subagent built and ran it and reported\n6 passed: outlines overlap fully, the atlas is the right way up, tail,\nleg and head pulses on the black duck match at four headings, all 27\nchannels pass, and a neutral block returns to rest. I have looked at the\ncaptures; I have not rerun the 7 to 17 minute suite myself.\n\nAlso corrects the Walden Ducks level plan: life-size ducks did not trip\nthe small-triangle assertion, so the level is scaled four times for the\nengine's fixed 1 m near plane instead.\n\nCo-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqMwFQ6ccdpbpsRCBAH
d3546233f	author	Will Norris
d3546233f	added	232
d3546233f	deleted	0
d3546233f	files	1
d3546233f	body	The Walden Pond level is not built, so the ducks get a small level of\ntheir own that ships at the end of the Clocks pack. The plan fixes the\ncast, the stateless movement rules, the daily and seasonal schedule, the\nhourly whistle, the settings and twelve verification steps.\n\nCo-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqMwFQ6ccdpbpsRCBAH
-->
