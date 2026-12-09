| Date | Change |
|------|--------|
| [2026-12-09](https://github.com/wbniv/WorldFoundry/commit/312b523a1) | Icelandic village plan: record front-eye and cast-scale decisions |
| [2026-12-09](https://github.com/wbniv/WorldFoundry/commit/daad0092f) | Yule Lads' Cove: grey-box level, clearance gate and real-engine captures |
| [2026-12-09](https://github.com/wbniv/WorldFoundry/commit/6ea1907b2) | Icelandic village plan: record Will's decisions (2026-12-09) |
| [2026-12-09](https://github.com/wbniv/WorldFoundry/commit/53dfb2e89) | Add Yule Lads' Cove plan mockups and village HOWTO attachments |

<!--history-meta v1
312b523a1	author	Will Norris
312b523a1	added	2
312b523a1	deleted	0
312b523a1	files	1
312b523a1	body	Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPPT2SLYzteykNGTrK
daad0092f	author	Will Norris
daad0092f	added	77
daad0092f	deleted	7
daad0092f	files	1
daad0092f	body	Plan docs/plans/2026-12-02-icelandic-cuckoo-village.md, build gate 2 (HOWTO process step 2):\n- scene.py: bank with 13 bays on the arc, clock gable, dial, puffin hatch and\n  burrow, 13 differently shaped lads with props, low wicket gates, lane and marks,\n  24 house actors on the Houses cells, ridge, waterfall, stream, beach, jetty, boat\n- clearance.py (NumPy, runs in the Blender export and the tests): Journey eye and\n  near plane clear the scene with all 24 houses; front view sees dial, hatch,\n  puffin, 13 lads, 13 marks\n- generate.py + build.sh -> wflevels/iceland_cuckoo_village-standalone.iff\n  (byte-identical on rebuild); capture.py checks every frame against timeline.py\n- grey-box changes found by the gates and the first capture: front eye back to\n  (0,-26,9) with the dial at r 1.95 (the plan's eye cut bays 1 and 13 off), low\n  gates (lads visible between shows), stream, puffin rock and sheds 19/20/23 moved\n- plan: gates 2 and 3 struck through, acceptance 3 ticked, verification section\n  with raw output and captures under greybox/\n\nCo-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPPT2SLYzteykNGTrK
6ea1907b2	author	Will Norris
6ea1907b2	added	6
6ea1907b2	deleted	6
6ea1907b2	files	1
6ea1907b2	body	Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPPT2SLYzteykNGTrK
53dfb2e89	author	Will Norris
53dfb2e89	added	168
53dfb2e89	deleted	0
53dfb2e89	files	1
53dfb2e89	body	Start the Icelandic village from the HOWTO: the HOWTO gains a Houses\nstandard (about 24 sites, live slider, fixed placement order, never in\nrows), a "Starting a village" section, and an attached directory with the\nshared layout checks and a PNG renderer. The plan gains a 48 x 36 m layout\n(13 bays, clock gable, 24 house sites), overhead plan, front elevation,\nHouses drawing, Level Settings form replica and mermaid diagrams. The\nlayout passes the shared checks (dial 11.3 % of picture height). TODO entry\nupdated. Nothing is built yet.\n\nCo-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPPT2SLYzteykNGTrK
-->
