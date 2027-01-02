| Date | Change |
|------|--------|
| [2027-01-02](https://github.com/wbniv/WorldFoundry/commit/827314f62) | Show Ember and Pepe in two live views of the same embedded study |
| [2027-01-02](https://github.com/wbniv/WorldFoundry/commit/0cc25134c) | Add Ragdoll pile: up to 160 figures, with physics sized by the level |
| [2027-01-02](https://github.com/wbniv/WorldFoundry/commit/339bc71a7) | Try Soda fizz for calculated shadows and hide About sheets from both galleries |
| [2027-01-02](https://github.com/wbniv/WorldFoundry/commit/325b1bd29) | Illustrate twenty interactive alternatives to Pocket Saturn |
| [2027-01-02](https://github.com/wbniv/WorldFoundry/commit/9c8ab4767) | Show live palette settings in Kinetic bloom and capture the panel for both cards |
| [2027-01-02](https://github.com/wbniv/WorldFoundry/commit/855a5337b) | Add ragdoll actors: a rigged mesh whose joints Jolt moves |
| [2027-01-02](https://github.com/wbniv/WorldFoundry/commit/16cc57417) | Let Jolt move actors: Rigid box and Rigid ball, with Block stack running from its level alone |
| [2027-01-02](https://github.com/wbniv/WorldFoundry/commit/8310ebbbf) | Time Jolt on cast1 and size the ragdoll pile from the results |
| [2027-01-02](https://github.com/wbniv/WorldFoundry/commit/64c4f049c) | Plan reusable Jolt bodies and ragdoll actors with Ragdoll Pile as their second user |
| [2027-01-02](https://github.com/wbniv/WorldFoundry/commit/cab87e631) | Bring the December studio stack to life with nine rounded cubes and a side-fired Jolt ball |
| [2027-01-02](https://github.com/wbniv/WorldFoundry/commit/19b6af81e) | Plan reusable actor physics and standalone Jolt studies |
| [2027-01-02](https://github.com/wbniv/WorldFoundry/commit/88fe38690) | Fire a striped ball at a twelve-block stack with live Jolt physics in the gallery |
| [2027-01-02](https://github.com/wbniv/WorldFoundry/commit/0f94b8634) | Choose the twelve-block Jolt study and defer the ragdoll stress test |
| [2027-01-02](https://github.com/wbniv/WorldFoundry/commit/751942e1c) | Convert Jolt rigs, poses and scenes offline and verify the reference pile inputs |
| [2027-01-02](https://github.com/wbniv/WorldFoundry/commit/d0f17e43d) | Define ragdoll reuse through shared assets and the existing actor lifecycle |
| [2027-01-02](https://github.com/wbniv/WorldFoundry/commit/49a52266d) | Select Jolt’s 160-ragdoll showcase and plan the World Foundry reproduction |
| [2027-01-02](https://github.com/wbniv/WorldFoundry/commit/9734e69b3) | Illustrate twenty Jolt Physics card concepts with original demo designs |
| [2027-01-02](https://github.com/wbniv/WorldFoundry/commit/d4c381514) | Launch the actual Baseline starter level from both gallery cards |
| [2027-01-02](https://github.com/wbniv/WorldFoundry/commit/b9071ccee) | Resize the center pine live and show the zForth scale mailbox writes on the release card |
| [2027-01-02](https://github.com/wbniv/WorldFoundry/commit/d136b967b) | Verify touch launches and card restoration at three study positions |
| [2027-01-02](https://github.com/wbniv/WorldFoundry/commit/7fcb2fb99) | Add ten host studies, wire live player controls and gate the two Android sessions |
| [2027-01-02](https://github.com/wbniv/WorldFoundry/commit/2bb256be1) | Plan a dedicated World Foundry study for every playable feature card |

<!--history-meta v1
827314f62	author	Will Norris
827314f62	added	6
827314f62	deleted	5
827314f62	files	1
0cc25134c	author	Will Norris
0cc25134c	added	3
0cc25134c	deleted	3
0cc25134c	files	1
0cc25134c	body	The engine counts a level's rigid bodies and ragdolls and sizes the physics\nworld before loading. From 100 moving bodies it uses three threads on desktop\nand Android. Levels without rigid bodies keep the standard world.\n\n- Steps that run longer than they simulate turn into slow motion. Fixed-rate\n  runs never do this, so they repeat exactly.\n- --frame-profile lists physics on its own line.\n- The web engine gets an 8 MB stack, which ragdolls need, and SIMD.\n- study_ragdoll_pile drops 1 to 160 figures into a yard. On cast1, 10 figures\n  run at about 25 FPS in the fall and 44 at rest.\n- docs/howto/physics-actors.md explains how to add physics to a level.\n\nCo-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPvBDrRFhhj8ZVgcfm
339bc71a7	author	Will Norris
339bc71a7	added	15
339bc71a7	deleted	11
339bc71a7	files	1
325b1bd29	author	Will Norris
325b1bd29	added	2
325b1bd29	deleted	0
325b1bd29	files	1
9c8ab4767	author	Will Norris
9c8ab4767	added	2
9c8ab4767	deleted	2
9c8ab4767	files	1
855a5337b	author	Will Norris
855a5337b	added	2
855a5337b	deleted	2
855a5337b	files	1
855a5337b	body	Mobility "Ragdoll" gives an actor one jointed figure. The mesh carries the rig\nin a RAGD chunk (parts, joints, shapes, masses, poses) written by the Blender\nexporter. Solved joints feed the existing POSE skinning. The KEYFRAME mailbox\npicks a pose to hold, or -1 for limp.\n\nA ragdoll owns its mesh memory, so figures can be spawned and removed without\nfilling room memory. The container build now notices a source saved while the\nprevious build was compiling.\n\nCo-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPvBDrRFhhj8ZVgcfm
16cc57417	author	Will Norris
16cc57417	added	2
16cc57417	deleted	2
16cc57417	files	1
16cc57417	body	Two new Mobility choices give any actor gravity, collisions and spin. Mass,\nfriction and elasticity reuse existing fields, and scripts act through the\nposition, rotation and speed mailboxes. Platforms carry and push rigid bodies.\nBlock stack no longer needs its separate browser simulation.\n\nThe physics clock starts from zero on each level load. Bad data (no mass, no\nsize, a full world) stops every build and names the actor.\n\nCo-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPvBDrRFhhj8ZVgcfm
8310ebbbf	author	Will Norris
8310ebbbf	added	1
8310ebbbf	deleted	1
8310ebbbf	files	1
8310ebbbf	body	Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPvBDrRFhhj8ZVgcfm
64c4f049c	author	Will Norris
64c4f049c	added	4
64c4f049c	deleted	4
64c4f049c	files	1
64c4f049c	body	Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPvBDrRFhhj8ZVgcfm
cab87e631	author	Will Norris
cab87e631	added	5
cab87e631	deleted	5
cab87e631	files	1
19b6af81e	author	Will Norris
19b6af81e	added	2
19b6af81e	deleted	0
19b6af81e	files	1
88fe38690	author	Will Norris
88fe38690	added	2
88fe38690	deleted	2
88fe38690	files	1
0f94b8634	author	Will Norris
0f94b8634	added	14
0f94b8634	deleted	6
0f94b8634	files	1
751942e1c	author	Will Norris
751942e1c	added	3
751942e1c	deleted	1
751942e1c	files	1
d0f17e43d	author	Will Norris
d0f17e43d	added	14
d0f17e43d	deleted	0
d0f17e43d	files	1
49a52266d	author	Will Norris
49a52266d	added	28
49a52266d	deleted	2
49a52266d	files	1
9734e69b3	author	Will Norris
9734e69b3	added	1
9734e69b3	deleted	1
9734e69b3	files	1
d4c381514	author	Will Norris
d4c381514	added	4
d4c381514	deleted	4
d4c381514	files	1
b9071ccee	author	Will Norris
b9071ccee	added	1
b9071ccee	deleted	1
b9071ccee	files	1
d136b967b	author	Will Norris
d136b967b	added	4
d136b967b	deleted	1
d136b967b	files	1
7fcb2fb99	author	Will Norris
7fcb2fb99	added	19
7fcb2fb99	deleted	2
7fcb2fb99	files	1
2bb256be1	author	Will Norris
2bb256be1	added	143
2bb256be1	deleted	0
2bb256be1	files	1
-->
