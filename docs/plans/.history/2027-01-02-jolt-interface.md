| Date | Change |
|------|--------|
| [2027-01-03](https://github.com/wbniv/WorldFoundry/commit/5d2e4a69b) | Record Loose cargo and the full Clocks pack on cast1 |
| [2027-01-02](https://github.com/wbniv/WorldFoundry/commit/192e0473d) | Add Loose cargo: crates held on a moving tray by friction alone |
| [2027-01-02](https://github.com/wbniv/WorldFoundry/commit/eaff64b2a) | Round the Block stack edges and record the remote test on cast2 |
| [2027-01-02](https://github.com/wbniv/WorldFoundry/commit/0cc25134c) | Add Ragdoll pile: up to 160 figures, with physics sized by the level |
| [2027-01-02](https://github.com/wbniv/WorldFoundry/commit/855a5337b) | Add ragdoll actors: a rigged mesh whose joints Jolt moves |
| [2027-01-02](https://github.com/wbniv/WorldFoundry/commit/16cc57417) | Let Jolt move actors: Rigid box and Rigid ball, with Block stack running from its level alone |
| [2027-01-02](https://github.com/wbniv/WorldFoundry/commit/8310ebbbf) | Time Jolt on cast1 and size the ragdoll pile from the results |
| [2027-01-02](https://github.com/wbniv/WorldFoundry/commit/64c4f049c) | Plan reusable Jolt bodies and ragdoll actors with Ragdoll Pile as their second user |
| [2027-01-02](https://github.com/wbniv/WorldFoundry/commit/cab87e631) | Bring the December studio stack to life with nine rounded cubes and a side-fired Jolt ball |
| [2027-01-02](https://github.com/wbniv/WorldFoundry/commit/19b6af81e) | Plan reusable actor physics and standalone Jolt studies |

<!--history-meta v1
5d2e4a69b	author	Will Norris
5d2e4a69b	added	4
5d2e4a69b	deleted	0
5d2e4a69b	files	1
5d2e4a69b	body	Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPvBDrRFhhj8ZVgcfm
192e0473d	author	Will Norris
192e0473d	added	9
192e0473d	deleted	0
192e0473d	files	1
192e0473d	body	Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPvBDrRFhhj8ZVgcfm
eaff64b2a	author	Will Norris
eaff64b2a	added	4
eaff64b2a	deleted	0
eaff64b2a	files	1
eaff64b2a	body	Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPvBDrRFhhj8ZVgcfm
0cc25134c	author	Will Norris
0cc25134c	added	25
0cc25134c	deleted	3
0cc25134c	files	1
0cc25134c	body	The engine counts a level's rigid bodies and ragdolls and sizes the physics\nworld before loading. From 100 moving bodies it uses three threads on desktop\nand Android. Levels without rigid bodies keep the standard world.\n\n- Steps that run longer than they simulate turn into slow motion. Fixed-rate\n  runs never do this, so they repeat exactly.\n- --frame-profile lists physics on its own line.\n- The web engine gets an 8 MB stack, which ragdolls need, and SIMD.\n- study_ragdoll_pile drops 1 to 160 figures into a yard. On cast1, 10 figures\n  run at about 25 FPS in the fall and 44 at rest.\n- docs/howto/physics-actors.md explains how to add physics to a level.\n\nCo-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPvBDrRFhhj8ZVgcfm
855a5337b	author	Will Norris
855a5337b	added	21
855a5337b	deleted	1
855a5337b	files	1
855a5337b	body	Mobility "Ragdoll" gives an actor one jointed figure. The mesh carries the rig\nin a RAGD chunk (parts, joints, shapes, masses, poses) written by the Blender\nexporter. Solved joints feed the existing POSE skinning. The KEYFRAME mailbox\npicks a pose to hold, or -1 for limp.\n\nA ragdoll owns its mesh memory, so figures can be spawned and removed without\nfilling room memory. The container build now notices a source saved while the\nprevious build was compiling.\n\nCo-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPvBDrRFhhj8ZVgcfm
16cc57417	author	Will Norris
16cc57417	added	16
16cc57417	deleted	3
16cc57417	files	1
16cc57417	body	Two new Mobility choices give any actor gravity, collisions and spin. Mass,\nfriction and elasticity reuse existing fields, and scripts act through the\nposition, rotation and speed mailboxes. Platforms carry and push rigid bodies.\nBlock stack no longer needs its separate browser simulation.\n\nThe physics clock starts from zero on each level load. Bad data (no mass, no\nsize, a full world) stops every build and names the actor.\n\nCo-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPvBDrRFhhj8ZVgcfm
8310ebbbf	author	Will Norris
8310ebbbf	added	38
8310ebbbf	deleted	5
8310ebbbf	files	1
8310ebbbf	body	Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPvBDrRFhhj8ZVgcfm
64c4f049c	author	Will Norris
64c4f049c	added	46
64c4f049c	deleted	9
64c4f049c	files	1
64c4f049c	body	Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPvBDrRFhhj8ZVgcfm
cab87e631	author	Will Norris
cab87e631	added	2
cab87e631	deleted	2
cab87e631	files	1
19b6af81e	author	Will Norris
19b6af81e	added	43
19b6af81e	deleted	0
19b6af81e	files	1
-->
