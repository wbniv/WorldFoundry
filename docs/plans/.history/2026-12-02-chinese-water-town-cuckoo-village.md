| Date | Change |
|------|--------|
| [2026-12-20](https://github.com/wbniv/WorldFoundry/commit/93b97f764) | Document the Lantern Bridge desktop rebuild and separate earlier Android evidence |
| [2026-12-02](https://github.com/wbniv/WorldFoundry/commit/5be9979af) | Lantern Bridge: acceptance pass, all six checks met |
| [2026-12-02](https://github.com/wbniv/WorldFoundry/commit/bd096c69a) | Lantern Bridge and Gompa: the Pixel runs the gompa3 Clocks build |
| [2026-12-02](https://github.com/wbniv/WorldFoundry/commit/e21fa016c) | Lantern Bridge: deployed in the 3D Clocks package (cast1, tablet) |
| [2026-12-02](https://github.com/wbniv/WorldFoundry/commit/8af98ca5f) | Lantern Bridge: cast1 budget pass and Will's fixes (doors, water, dragon through the wall) |
| [2026-12-02](https://github.com/wbniv/WorldFoundry/commit/a35731190) | Lantern Bridge: device probe results (tablet 60.8 fps, cast1 43.7 fps median) |
| [2026-12-02](https://github.com/wbniv/WorldFoundry/commit/5d8cd8764) | Build Lantern Bridge, the Chinese water-town cuckoo clock (idea 21) |
| [2026-12-02](https://github.com/wbniv/WorldFoundry/commit/44abad632) | Plan the Lantern Bridge Chinese water-town cuckoo clock (idea 21) |

<!--history-meta v1
93b97f764	author	Will Norris
93b97f764	added	16
93b97f764	deleted	2
93b97f764	files	1
5be9979af	author	Will Norris
5be9979af	added	28
5be9979af	deleted	7
5be9979af	files	1
5be9979af	body	Desktop frames for 10:08, dusk, night, lights off, all four solo cases, the one- and\ntwelve-leap hours and the return home (capture.py gains --property and --tag). cast1:\nquarter median 56.1 fps (J‑8715c74b093b), hour 56.4 fps (J‑ba1efe623e3a); the 20:00\nshow runs 55.1 fps against 57.3 after it; 90 MB PSS. TODO item moved to Done.\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPppk9jKe5BWyufKyH
bd096c69a	author	Will Norris
bd096c69a	added	1
bd096c69a	deleted	1
bd096c69a	files	1
bd096c69a	body	The Pixel's Clocks install of e12e3b44f (J‑bbc7ce31c074) briefly replaced the newer\ngompa3-3afde1452 build another session had installed; J‑be79c8ed5ee1 put gompa3 back.\nIt carries Lantern Bridge as well. Cast2 remains unreachable.\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPppk9jKe5BWyufKyH
e21fa016c	author	Will Norris
e21fa016c	added	1
e21fa016c	deleted	1
e21fa016c	files	1
e21fa016c	body	Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPppk9jKe5BWyufKyH
8af98ca5f	author	Will Norris
8af98ca5f	added	5
8af98ca5f	deleted	0
8af98ca5f	files	1
8af98ca5f	body	Budget (cast1, front view held): double-sided with three sky layers 47.2 fps, single-sided 52.8, one opaque\ndome 58.6, no dome 59.3. The level is now single-sided and the director draws only the dome layers each\nmoment needs (day by day, night by night, all three only through dawn and dusk): 56.6 fps held, 57.1 on the\nJourney, up from 43.7 (J‑c560f4f93187, J‑f17857a5bfb8).\n\nWill, on the device:\n- "all of the doors are flickering at the bottom": doors lay in their plinth's plane; now 5 cm proud.\n- "water has gaps": the lake lay 1 cm under the canal; it is now cells outside the footprint, level with\n  the canal, and the glints, reflections, paving and dial layers stand clear of what they lie on.\n- "dragon parade entered thru a wall, missed the door by a little": the loop's turns crossed the wall face\n  at x = +-3.9. It now leaves and enters on straights at x = +-2.3 with an S-bend below the wall; the lions\n  and drummer turn on the square and back into their bays; the pearl bearer steps out before joining.\n  Regression guard: timeline.py's self-test fails if anything reaching past the wall face leaves a bay\n  opening or touches a bay's back.\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPppk9jKe5BWyufKyH
a35731190	author	Will Norris
a35731190	added	3
a35731190	deleted	1
a35731190	files	1
a35731190	body	Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPppk9jKe5BWyufKyH
5d8cd8764	author	Will Norris
5d8cd8764	added	23
5d8cd8764	deleted	7
5d8cd8764	files	1
5d8cd8764	body	wflevels/lantern_bridge/: a white-walled canal town with a stone arch bridge, a clock gable over the square and\na troupe in five bays. On the hour the pearl bearer leads a jointed five-piece dragon round a closed 31.4 m loop,\ntwo lions dance on their marks, the drummer plays, and a golden carp leaps from its lidded pool once per hour\n(1.4 s apart). The quarters are the pearl, a lion (left on even hours) and the drum.\n\n- layout.py / timeline.py: every number and every pose as a pure function of the local clock; the self-test\n  checks the loop, the carp counts and that no two performers come within 5 cm (closest 0.71 m).\n- director.py: the same formulas compiled to zForth; tests/verify_lantern_bridge_forth.py runs it in the\n  engine's VM against timeline.py: 3283 frames, worst 0.03 mm.\n- town.py, materials.py, generate.py: original procedural geometry and atlas, exported as the Dutch village is;\n  skydome from a Codex panorama through clock_common/sky_dome.py; the town stands in a lake.\n- clearance.py: build gate for the 12-keyframe Journey (eye >= 0.91 m, 17388 near-plane rays clear) and the\n  boat under the arch (0.88 m).\n- LanternBridgeSettings (Camera motion, Window and lantern lights, Show framerate): the pre-approved settings\n  holder, registered after BalconySettings in the eight registry files.\n- scripts/level-build.sh forwards LANTERN_* (LANTERN_NO_SETTINGS=1 builds a holder-less frame-rate probe).\n\nPlan: docs/plans/2026-12-02-chinese-water-town-cuckoo-village.md ("Built"). Not yet in the 3D Clocks roster or\nbundle: that waits for Will's word to deploy.\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPppk9jKe5BWyufKyH
44abad632	author	Will Norris
44abad632	added	172
44abad632	deleted	0
44abad632	files	1
44abad632	body	Take over a Codex session's draft at Will's request and finish it for review:\ndecisions D1-D12 with recommendations, an overhead plan and front elevation\nfrom one layout module, Codex concept art (gpt-6.1-terra, high) painted from\nthe layout, live 3D mockups through the engine's 60-degree view (day, night,\nthe 24 s hour show with the dragon's poles and the carp's twelve leaps, a\nstoryboard, the Journey, the settings form), and show, schedule and clock\ndiagrams. The front view is recomposed for the fixed view: the bridge, willow\nand landing move in so the canal scene frames as the concept does, with the\ndial at 10.5 % of picture height. Texture budget within the 3D Clocks package.\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPppk9jKe5BWyufKyH
-->
