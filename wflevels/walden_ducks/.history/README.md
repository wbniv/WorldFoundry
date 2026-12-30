| Date | Change |
|------|--------|
| [2026-12-23](https://github.com/wbniv/WorldFoundry/commit/7fb82b9d5) | Record Walden Ducks on cast1: three launches at the 30 fps floor |
| [2026-12-23](https://github.com/wbniv/WorldFoundry/commit/fbfac4855) | Add Walden Ducks to the Clocks pack with the standard clock settings |
| [2026-12-23](https://github.com/wbniv/WorldFoundry/commit/a39c5b0c7) | Build the Walden Ducks level and prove it in the desktop engine |

<!--history-meta v1
7fb82b9d5	author	Will Norris
7fb82b9d5	added	4
7fb82b9d5	deleted	0
7fb82b9d5	files	1
7fb82b9d5	body	Three coordinator profile jobs on cast1 with APK 4156984b, each a fresh\nlaunch by level id with default settings: 29.97, 30.18 and 29.97 fps\npresented, every frame two refreshes, install verified by hash, the\nlevel on screen in each screenshot. Main-thread update plus render is\nabout 31 ms of the 33.4 ms budget; the Forth director is 5.3 to 6.4 ms.\n\nThe plan's checklist is filled in. Step 12 is not met as written: I\nchanged no device setting, but have no screensaver reading from before\nthe first job, and the installed APK is this build. Twelve ducklings on\ncast1 are an open TODO item.\n\nCo-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqMwFQ6ccdpbpsRCBAH
fbfac4855	author	Will Norris
fbfac4855	added	21
fbfac4855	deleted	4
fbfac4855	files	1
fbfac4855	body	The level is the last row of the Clocks menu, with an About picture, a\ndrawn loading picture (the hen and seven ducklings, from the poster's\nart, never an engine capture), a settings form and a registry row. The\npack has no supported way to keep a level out of rotation, so it is in.\n\nIts settings now follow the Clocks standard: Time of day (Local, Dawn,\nDay, Dusk, Night) plus a Fast day switch, default On, in place of the\nplan's Time; Camera motion (Journey, Still, Brood, Wood ducks,\nMerganser) in place of View. They map onto the director's unchanged\nindexes. The shared Time of day test passes for it without a skip.\n\nRerun by me: test_clock_time_of_day 30 passed; test-walden-ducks-engine\n13 passed, 224 positions matching the timeline. A subagent reported the\npack tests at 2 failed, 512 passed, both failures also on a clean HEAD\n(the 14 == 12 roster and balconysettings.oas), and both audits passing\nfor this level.\n\nCo-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqMwFQ6ccdpbpsRCBAH
a39c5b0c7	author	Will Norris
a39c5b0c7	added	95
a39c5b0c7	deleted	0
a39c5b0c7	files	1
a39c5b0c7	body	A cove with one flat water face, a north shore with rushes, a wooded\nwest bank and lily pads; the black duck hen with up to 12 ducklings, the\nwood duck pair and the merganser, each driven by the verified Forth\ndirector; a wake behind each adult; five camera views; light and sky\nfrom a private copy of the shared day-night module.\n\nAdds the waldenduckssettings settings object (Time, Season, Ducklings,\nView, Paddle, Wakes) by the level-building recipe. No other engine or\nexporter change.\n\ntask test-walden-ducks-engine, rerun by me: 12 passed in 161 s; 192\npositions match the timeline in 12 runs, worst 0.0001 cm of life size;\nDucklings 0, 7 and 12 show 0, 7 and 12; the director and bindings use\n35,537 of 131,072 bytes of dictionary. A subagent built it and measured\n43 to 45 FPS in a Release build with software rendering on this PC, and\n10 to 12 FPS in Debug with ASan. Nothing has run on a device.\n\nCo-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqMwFQ6ccdpbpsRCBAH
-->
