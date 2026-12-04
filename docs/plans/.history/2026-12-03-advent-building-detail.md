| Date | Change |
|------|--------|
| [2026-12-04](https://github.com/wbniv/WorldFoundry/commit/e1f05b7d2) | Advent: level outputs with day 13's fitted gothic front, before/after captures and plan note |
| [2026-12-04](https://github.com/wbniv/WorldFoundry/commit/bb4c27d47) | Revert "Advent: day 13 gets a fitted gothic front" |
| [2026-12-04](https://github.com/wbniv/WorldFoundry/commit/a2db4a469) | Advent: day 13 gets a fitted gothic front |
| [2026-12-03](https://github.com/wbniv/WorldFoundry/commit/cd8397277) | Advent: remove the castle from the back shelf |
| [2026-12-03](https://github.com/wbniv/WorldFoundry/commit/b2987391c) | Advent: each building turned a little, and a plinth under each (frames no longer perfectly square) |
| [2026-12-03](https://github.com/wbniv/WorldFoundry/commit/8f20893b6) | Advent: the day 10 awning, the day 14 skirts and the day 7 hood, dormers and beams |
| [2026-12-03](https://github.com/wbniv/WorldFoundry/commit/9d6b86277) | Plan: window relief measured on cast1 at 39.7 fps (44.8 without) |
| [2026-12-03](https://github.com/wbniv/WorldFoundry/commit/c31d9edc1) | Advent: window relief for 21 buildings behind one Building detail checkbox |
| [2026-12-03](https://github.com/wbniv/WorldFoundry/commit/136b7635f) | Advent: triangle cap 38 000 (the device cannot load more than about 42 000); probe results in the plan |
| [2026-12-03](https://github.com/wbniv/WorldFoundry/commit/9961f5271) | Plan: fitted fronts measured on cast1 at 44.8 fps |
| [2026-12-03](https://github.com/wbniv/WorldFoundry/commit/64ea7af35) | Advent: fitted fronts for 18 of the 24 buildings |
| [2026-12-03](https://github.com/wbniv/WorldFoundry/commit/c48ce2945) | Plan: one Building detail checkbox for all the additions |
| [2026-12-03](https://github.com/wbniv/WorldFoundry/commit/594d0874e) | Advent: fitted fronts for days 3, 7 and 24 (outline from the painted art, real roofs, plaques on the medallions) |
| [2026-12-03](https://github.com/wbniv/WorldFoundry/commit/81f708b00) | Plan: Advent building detail (fitted fronts, outline roofs, relief, landmarks); sweep of all 24; Will's decisions |

<!--history-meta v1
e1f05b7d2	author	Will Norris
e1f05b7d2	added	27
e1f05b7d2	deleted	1
e1f05b7d2	files	1
e1f05b7d2	body	Regenerates both modes from 66f05b1cd's generator in the rebuilt wf-blender:local:\n21 642 -> 21 906 triangles (app and Dream). Day 13's crenellated blocks are gone; the\npinnacles, finials and gable finial are cut from the art and a hip roof stands where the\nart paints slate. The plaque moves to the medallion (3.55 m).\n\nThe before build, from the old fronts.py/layout.py at this tip, reproduces the committed\n.lev byte for byte. capture_day13.py captures both in the desktop engine (13 December at\n18:00: front, close-up, lit close-up, lit front) and build_day13_row.py renders the sweep\ncard. The plan gets a "Day 13" section with the trace, the error against it, the rejected\ndesign and the cost.\n\nChecks: 102 Advent tests, timeline --selftest, and check-advent-24-buildings.py\n--capture-set --app all PASS. Not yet profiled on cast1.\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqNTUqFTmHmqAtzA9X1
bb4c27d47	author	Will Norris
bb4c27d47	added	1
bb4c27d47	deleted	1
bb4c27d47	files	1
bb4c27d47	body	This reverts commit a2db4a469f2c183affa5acde070a7f2d665da0ed.
a2db4a469	author	Will Norris
a2db4a469	added	1
a2db4a469	deleted	1
a2db4a469	files	1
a2db4a469	body	The wall is the art below the wing tops (5.84 m), a small gable tip and twelve pinnacles stand on it as plates in the front\nplane, and a slate hip roof sits behind them, as the art paints it. The plaque hangs on the big circular medallion (0.5, 0.44),\nits height from the art. Measured on a 0.01 grid of the art by the day 13 agent, whose edit was lost to a full disk and redone.\nTests (65 fronts, 100 Advent), the framing self-test, the desktop capture set and key run, and the 31 000 frame VM comparison pass.\n\nCo-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPppk9jKe5BWyufKyH
cd8397277	author	Will Norris
cd8397277	added	1
cd8397277	deleted	1
cd8397277	files	1
cd8397277	body	Will, 2026-12-03: "get rid of the castle on the top shelf". The snowy ridge behind the village stays. The 21 600 triangle\nlevel passes the desktop capture set and key run. Everything together measured on cast1 (the build before this removal): 39.4 fps.\n\nCo-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPppk9jKe5BWyufKyH
b2987391c	author	Will Norris
b2987391c	added	1
b2987391c	deleted	1
b2987391c	files	1
b2987391c	body	A seeded yaw of at most 0.8 degrees about each building's own centre is baked into its geometry (cylinders and plaques are not\nturned), and a 0.28 m plinth is added behind the Building detail checkbox. The bevels and the batter of the plan are dropped:\nthe painted facades are flat over the full width, so a bevel would leave the paint floating at the corners. The desktop key\nrun now uses 1280x720: at 1920x1080 the software renderer takes over 0.3 s a frame on the full level and the press no longer\nlands as a short press.\n\nCo-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPppk9jKe5BWyufKyH
8f20893b6	author	Will Norris
8f20893b6	added	1
8f20893b6	deleted	1
8f20893b6	files	1
8f20893b6	body	All behind the one Building detail checkbox (about 370 triangles). The awning is a sloped, scalloped mesh mapped with the\nfront's own striped band; the pagoda gets curved skirts at its four snow ledges; the Tudor house gets a door hood, two\ndormers on the slate slope and three floor beams. Desktop capture set, key run and the review levels pass.\n\nCo-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPppk9jKe5BWyufKyH
9d6b86277	author	Will Norris
9d6b86277	added	1
9d6b86277	deleted	1
9d6b86277	files	1
9d6b86277	body	Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPppk9jKe5BWyufKyH
c31d9edc1	author	Will Norris
c31d9edc1	added	1
c31d9edc1	deleted	1
c31d9edc1	files	1
c31d9edc1	body	A shallow frame, reveal and sill around every painted window (about 7 900 triangles, 21 600 in all), found by\ntrace_windows.py from where the lit art differs from the unlit art. One Level Settings checkbox, Building detail (default\non), switches it and every later modelled extra through its own visibility cell. Desktop capture set, key run and the\nall-on and all-off review levels pass.\n\nCo-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPppk9jKe5BWyufKyH
136b7635f	author	Will Norris
136b7635f	added	2
136b7635f	deleted	2
136b7635f	files	1
136b7635f	body	cast1 baseline 44.8 fps, +10 000 triangles 40.4, +20 000 triangles 40.1; a 53 700 triangle build dies at load. The desktop\nengine with Android's 64 MB heap reproduces it (41 200 run, 43 700 die: Lmalloc out of memory, Named Room #0). The room pool\nholds about 136 bytes a triangle. The old assert of 60 000 would have let a build through that cannot start.\n\nCo-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPppk9jKe5BWyufKyH
9961f5271	author	Will Norris
9961f5271	added	1
9961f5271	deleted	1
9961f5271	files	1
9961f5271	body	Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPppk9jKe5BWyufKyH
64ea7af35	author	Will Norris
64ea7af35	added	1
64ea7af35	deleted	1
64ea7af35	files	1
64ea7af35	body	Low hip roofs behind flat-topped art (2, 10, 11, 17, 19, 21), gable ends (1, 8), the Paris mansard (4), real domes\n(6, 15, 22), an arched station roof (12), a curved-eave pagoda roof (14), and a square gatehouse with two towers in place of\nthe round tower (9). Each building takes the art's proportions where it visibly distorted (12, 17, 19, 22, 8), and every\nplaque hangs on the painted medallion. Desktop capture set, key run and the all-on review level pass.\n\nCo-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPppk9jKe5BWyufKyH
c48ce2945	author	Will Norris
c48ce2945	added	5
c48ce2945	deleted	5
c48ce2945	files	1
c48ce2945	body	Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPppk9jKe5BWyufKyH
594d0874e	author	Will Norris
594d0874e	added	4
594d0874e	deleted	4
594d0874e	files	1
594d0874e	body	Day 3: the stepped brick gable is a plate in front of a gable-end roof; the stacked boxes are gone. Day 7: slate roof with\nthe art's own slate band, a cross gable and the timber triangle. Day 24: keeps its box; the front is a gable end whose\nbargeboards bound the art, and the painted slate-and-snow corners are now a real roof. fronts.py holds the traced\ngeometry (pure data, tested); BODY's h is the eave line for these doors and ROOF_RISE/CHIMNEY_DZ carry the rest.\nDesktop capture set, key run and the all-on and all-off review levels pass.\n\nCo-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPppk9jKe5BWyufKyH
81f708b00	author	Will Norris
81f708b00	added	136
81f708b00	deleted	0
81f708b00	files	1
81f708b00	body	Grow days 12 and 17, move plaques to medallions, window relief on all, about 35 000 triangles.\n\nCo-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPppk9jKe5BWyufKyH
-->
