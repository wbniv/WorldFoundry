| Date | Change |
|------|--------|
| [2027-01-02](https://github.com/wbniv/WorldFoundry/commit/8b14978a6) | Marigold Plaza: the island, the dressed village, its day and night, and its settings |
| [2027-01-02](https://github.com/wbniv/WorldFoundry/commit/637e95e4d) | Marigold Plaza phase 3, part 2: the promenade on the hour and the three solos |
| [2027-01-02](https://github.com/wbniv/WorldFoundry/commit/053ee4683) | Marigold Plaza phase 3, part 1: the four performers and the Xoloitzcuintli, modelled, textured and rigged |
| [2027-01-02](https://github.com/wbniv/WorldFoundry/commit/075d4fa3b) | Marigold Plaza phase 2: a working clock in the shared kit, with the Xoloitzcuintli calling the hours |
| [2027-01-01](https://github.com/wbniv/WorldFoundry/commit/d730cd8fe) | Marigold kit: split the parts both villages share out of Marigold Plaza (Phase S) |
| [2026-12-12](https://github.com/wbniv/WorldFoundry/commit/6c3c31df1) | Marigold Plaza Phase 1: grey-box level (layout of record, Journey and Still, 35 houses, clearance gate, engine captures) |

<!--history-meta v1
8b14978a6	author	Will Norris
8b14978a6	added	13
8b14978a6	deleted	12
8b14978a6	files	1
8b14978a6	body	Phases A-I, 4, 5 and 6 of version A, in one pass. The village wears its\ntexture maps; the sky, lights, windows, candles, papel picado, fountain,\nhouses and three seasonal sets follow the clock, the date and eleven live\nsettings (new type MexicanVillageSettings), from one set of formulas in\nmarigold_life.py that gives both the Python model and the zForth director.\n\nThe real-VM test now covers every setting, a holder-less level and every\ndate of two years: 6,018 frames, 0 mismatches. On cast1 no 5 s window\nfalls under 30 fps, at the defaults or with everything on during the show.\n\nsky_dome.py insets the sky picture by 2.5 texels: its outer columns\nblended with the black beside them and drew a thin line in the sky.\ntexture_geometry.py moves from Gompa to clock_common, for both.\n\nNot in the Clocks pack: that waits for the release review.\n\nCo-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPvBDrRFhhj8ZVgcfm
637e95e4d	author	Will Norris
637e95e4d	added	6
637e95e4d	deleted	5
637e95e4d	files	1
637e95e4d	body	The troupe's show is a pure function of the clock (marigold_troupe.py), its\nformulas written once and compiled to both the Python model and the zForth\ndirector (marigold_expr.py). Walks are driven by distance, so planted feet\nstay put. Between shows no skeleton is posed.\n\nThe promenade loop moved back (y -2.2 to -0.6, depth 2.6 to 2.2 m): its near\nside ran off the bottom of the held view. A solo takes 14 s with the steps\nout and back, and the camera holds for it.\n\n4725 VM frames with every bone, 0 mismatches; 58 to 60 fps on cast1 during\nthe hour's show.\n\nCo-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPvBDrRFhhj8ZVgcfm
053ee4683	author	Will Norris
053ee4683	added	1
053ee4683	deleted	1
053ee4683	files	1
053ee4683	body	Each musician is modelled in its playing position, so a zero pose holds the instrument; the catrina's skirt flares on eight hinges. Tests cover joint directions, the bow's stroke, the skirt and flickering faces. They stand in their arches; the movement follows cultural review 1.\n\nCo-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPvBDrRFhhj8ZVgcfm
075d4fa3b	author	Will Norris
075d4fa3b	added	8
075d4fa3b	deleted	6
075d4fa3b	files	1
075d4fa3b	body	Hands, Roman and Arabic numeral rings, the sun and moon aperture, the hatch and its niche, compiled to zForth and checked against timeline.py in the real VM (3444 frames, 0 mismatches). 0.14 ms of director time a frame on cast1. The test loader now forgets a village's plan modules, so the next village gets its own layout_data.\n\nCo-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPvBDrRFhhj8ZVgcfm
d730cd8fe	author	Will Norris
d730cd8fe	added	5
d730cd8fe	deleted	8
d730cd8fe	files	1
d730cd8fe	body	wflevels/marigold_common holds the mesh shapes, parts, palette, camera, director, clearance gate,\nexporter and texture maps. Marigold Plaza rebuilds byte-identical.\n\nCo-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPvBDrRFhhj8ZVgcfm
6c3c31df1	author	Will Norris
6c3c31df1	added	42
6c3c31df1	deleted	0
6c3c31df1	files	1
6c3c31df1	body	wflevels/mexican_cuckoo_village/: build.sh, layout.py (imports the plan's layout_data.py), scene.py,\ntimeline.py, forth.py/director.py, clearance.py, generate.py, capture.py, README. The Journey keeps the\nplan's 14 stops and adds 5 in-between points the spline clearance needed. Hidden backdrop trial (ridge,\nslope) behind the north edge for Will. Engine captures beside the plan's grey-box views in phase1/.\n\nCo-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqQ27txgGawkBNgGXnh
-->
