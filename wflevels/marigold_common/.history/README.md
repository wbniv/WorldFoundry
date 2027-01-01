| Date | Change |
|------|--------|
| [2027-01-02](https://github.com/wbniv/WorldFoundry/commit/637e95e4d) | Marigold Plaza phase 3, part 2: the promenade on the hour and the three solos |
| [2027-01-02](https://github.com/wbniv/WorldFoundry/commit/053ee4683) | Marigold Plaza phase 3, part 1: the four performers and the Xoloitzcuintli, modelled, textured and rigged |
| [2027-01-02](https://github.com/wbniv/WorldFoundry/commit/075d4fa3b) | Marigold Plaza phase 2: a working clock in the shared kit, with the Xoloitzcuintli calling the hours |
| [2027-01-01](https://github.com/wbniv/WorldFoundry/commit/d730cd8fe) | Marigold kit: split the parts both villages share out of Marigold Plaza (Phase S) |

<!--history-meta v1
637e95e4d	author	Will Norris
637e95e4d	added	3
637e95e4d	deleted	1
637e95e4d	files	1
637e95e4d	body	The troupe's show is a pure function of the clock (marigold_troupe.py), its\nformulas written once and compiled to both the Python model and the zForth\ndirector (marigold_expr.py). Walks are driven by distance, so planted feet\nstay put. Between shows no skeleton is posed.\n\nThe promenade loop moved back (y -2.2 to -0.6, depth 2.6 to 2.2 m): its near\nside ran off the bottom of the held view. A solo takes 14 s with the steps\nout and back, and the camera holds for it.\n\n4725 VM frames with every bone, 0 mismatches; 58 to 60 fps on cast1 during\nthe hour's show.\n\nCo-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPvBDrRFhhj8ZVgcfm
053ee4683	author	Will Norris
053ee4683	added	3
053ee4683	deleted	1
053ee4683	files	1
053ee4683	body	Each musician is modelled in its playing position, so a zero pose holds the instrument; the catrina's skirt flares on eight hinges. Tests cover joint directions, the bow's stroke, the skirt and flickering faces. They stand in their arches; the movement follows cultural review 1.\n\nCo-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPvBDrRFhhj8ZVgcfm
075d4fa3b	author	Will Norris
075d4fa3b	added	3
075d4fa3b	deleted	2
075d4fa3b	files	1
075d4fa3b	body	Hands, Roman and Arabic numeral rings, the sun and moon aperture, the hatch and its niche, compiled to zForth and checked against timeline.py in the real VM (3444 frames, 0 mismatches). 0.14 ms of director time a frame on cast1. The test loader now forgets a village's plan modules, so the next village gets its own layout_data.\n\nCo-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPvBDrRFhhj8ZVgcfm
d730cd8fe	author	Will Norris
d730cd8fe	added	20
d730cd8fe	deleted	0
d730cd8fe	files	1
d730cd8fe	body	wflevels/marigold_common holds the mesh shapes, parts, palette, camera, director, clearance gate,\nexporter and texture maps. Marigold Plaza rebuilds byte-identical.\n\nCo-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPvBDrRFhhj8ZVgcfm
-->
