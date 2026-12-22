| Date | Change |
|------|--------|
| [2026-11-13](https://github.com/wbniv/WorldFoundry/commit/d56e58265) | Reef plan: status notes from the 2026-11-04..07 sessions and refreshed mockups |
| [2026-11-09](https://github.com/wbniv/WorldFoundry/commit/380337c3e) | Reef D10: the humbug pair becomes Dascyllus reticulatus in both styles |
| [2026-11-08](https://github.com/wbniv/WorldFoundry/commit/d01674d34) | Record reef interaction and live recovery results |
| [2026-11-08](https://github.com/wbniv/WorldFoundry/commit/c1fd1d105) | Complete cast1 reef frame-rate gate |
| [2026-11-08](https://github.com/wbniv/WorldFoundry/commit/c59997236) | Record cast1 reef performance progress |
| [2026-11-08](https://github.com/wbniv/WorldFoundry/commit/71f23c4d2) | Record reef motion and tablet performance checks |
| [2026-11-07](https://github.com/wbniv/WorldFoundry/commit/fec5f37ca) | Polish reef coral textures and anime outlines |
| [2026-11-02](https://github.com/wbniv/WorldFoundry/commit/9dab404c7) | Plan: the content rule is species only |
| [2026-11-02](https://github.com/wbniv/WorldFoundry/commit/2e8f756bd) | Plan: Gulf of Thailand Reef decisions D1-D10 accepted |
| [2026-11-02](https://github.com/wbniv/WorldFoundry/commit/dc27d7804) | Plan: a tank shell is not covered by the content rule |
| [2026-11-02](https://github.com/wbniv/WorldFoundry/commit/ecc095dda) | Plan: Gulf of Thailand Reef in two visual styles |
| [2026-11-02](https://github.com/wbniv/WorldFoundry/commit/a0c95dda0) | Plan: Gulf of Thailand Reef tank, A3 poster and DFRM v2 |

<!--history-meta v1
d56e58265	author	Will Norris
d56e58265	added	148
d56e58265	deleted	17
d56e58265	files	1
d56e58265	body	Commits work an earlier reef session left uncommitted: the 2026-11-06 implementation\nand verification status, the approved baked vertex lighting change (2026-11-03), the\nprovisional static budget increases (2026-11-04), roster and D7 notes, and the\nre-rendered tank, styles and poster mockups.\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqR6tvK6k2yfENoAXy7
380337c3e	author	Will Norris
380337c3e	added	2
380337c3e	deleted	2
380337c3e	files	1
380337c3e	body	Will, 2026-11-09: swap the humbug (no citable Gulf of Thailand record)\nfor the reticulated dascyllus. Internal names stay "humbug" (headband\nhumbug); scene.py's species string is 'Dascyllus reticulatus'.\n\n- Skin (fishes.humbug, atlas cell 15, uvmap): one black bar behind the\n  head onto the front dorsal and pelvic fins, a faint grey rear bar,\n  pale grey body with a dark scale-margin net (realistic only; anime\n  flat), grey rear dorsal and anal fins, pectoral-base spot, pale snout\n  and tail. New fish_grey swatch after the water bands; 64 px scale\n  square at rows 192-255. Silhouette and behaviour unchanged; 292\n  triangles per fish (was 286); anime worst hull set 23,594 of 24,000.\n- Deleted the uncalled life._humbug().\n- Rebuilt both levels, the Aquarium menu bundle (other tanks at HEAD)\n  and the reef Dream variants (ignored outputs).\n- Docs: original plan D1 and species rows, mockup labels, finishing\n  plan W2 rows, skins-review note; review renders in\n  docs/diagnostics/reef-humbug-swap-2026-11-09/.\n\ntexcov --check PASS. Reef suites: 191 passed; failures are the 4 known\nones (worm harness, two menu-Taskfile tests, one screensaver import)\nplus the parked poster's visual-review gate.\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqR6tvK6k2yfENoAXy7
d01674d34	author	Will Norris
d01674d34	added	4
d01674d34	deleted	0
d01674d34	files	1
c1fd1d105	author	Will Norris
c1fd1d105	added	4
c1fd1d105	deleted	5
c1fd1d105	files	1
c59997236	author	Will Norris
c59997236	added	4
c59997236	deleted	0
c59997236	files	1
71f23c4d2	author	Will Norris
71f23c4d2	added	24
71f23c4d2	deleted	0
71f23c4d2	files	1
fec5f37ca	author	Will Norris
fec5f37ca	added	4
fec5f37ca	deleted	0
fec5f37ca	files	1
9dab404c7	author	Will Norris
9dab404c7	added	10
9dab404c7	deleted	22
9dab404c7	files	1
9dab404c7	body	Will narrowed the rule to "no species already in a tank". Meshes, rigs,\ntextures, Forth controllers, helpers and shells from other tanks may be\nreused. The plan's rule section, D1's rationale, the roster note,\nverification step 5 and the TODO item now say so.\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqSDDhrLioJf35p1WRH
2e8f756bd	author	Will Norris
2e8f756bd	added	15
2e8f756bd	deleted	13
2e8f756bd	files	1
2e8f756bd	body	Will accepted every recommendation ("D1-D10: i accept your\nrecommendations"), which grants engine permission for exactly E1-E7\n(multi-curve DFRM) and S1-S3 (style shading) as the plan specifies.\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqSDDhrLioJf35p1WRH
dc27d7804	author	Will Norris
dc27d7804	added	5
dc27d7804	deleted	4
dc27d7804	files	1
dc27d7804	body	Will queried the plan citing his content rule against reusing the\nexisting tank shell. A shell (glass, colliders, cameras) is not tank\ncontents, so reuse is allowed; D4 now recommends the new 60 cm-deep\nshell on its merits (the old one is 33 cm deep, too shallow for an\narch and a cave).\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqSDDhrLioJf35p1WRH
ecc095dda	author	Will Norris
ecc095dda	added	131
ecc095dda	deleted	28
ecc095dda	files	1
ecc095dda	body	Will asked for two versions of the reef tank: ultra-realistic and\ncartoon/anime/cel-shaded. One seeded scene is cooked as two levels\n(selector rows 9 and 10, both in the Dream list) with shared behaviour\nand per-style assets, light, water and outlines. Adds the style-shading\nengine proposal S1-S3 (absorption, caustics, toon bands; off by default,\nD10), a side-by-side style mockup and four more diagrams. TODO gains the\nS1-S3 item and Will's saved two-habitats idea; the commit hook's six\ncaptured deferrals for this plan are included.\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqSDDhrLioJf35p1WRH
a0c95dda0	author	Will Norris
a0c95dda0	added	519
a0c95dda0	deleted	0
a0c95dda0	files	1
a0c95dda0	body	A ninth aquarium tank: live-rock arch and cave, 22 invertebrate kinds\n(including a Trapezia coral guard crab), a humbug pair and a juvenile\nboxfish, every model new under Will's content rule. It adds the tank to\nthe TV selector and the Dream list, and plans an A3 poster of the\nhabitat, the invertebrates and the two fishes. Includes a full engine\nproposal (multi-curve DFRM, D7) with scope, cost and tests. Four\nmockups, eight diagrams; two TODO items, waiting on decisions D1-D8.\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqSDDhrLioJf35p1WRH
-->
