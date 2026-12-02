| Date | Change |
|------|--------|
| [2026-12-02](https://github.com/wbniv/WorldFoundry/commit/a35731190) | Lantern Bridge: device probe results (tablet 60.8 fps, cast1 43.7 fps median) |
| [2026-12-02](https://github.com/wbniv/WorldFoundry/commit/5d8cd8764) | Build Lantern Bridge, the Chinese water-town cuckoo clock (idea 21) |
| [2026-12-02](https://github.com/wbniv/WorldFoundry/commit/44abad632) | Plan the Lantern Bridge Chinese water-town cuckoo clock (idea 21) |

<!--history-meta v1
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
