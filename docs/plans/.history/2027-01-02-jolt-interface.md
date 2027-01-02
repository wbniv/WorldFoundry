| Date | Change |
|------|--------|
| [2027-01-02](https://github.com/wbniv/WorldFoundry/commit/16cc57417) | Let Jolt move actors: Rigid box and Rigid ball, with Block stack running from its level alone |
| [2027-01-02](https://github.com/wbniv/WorldFoundry/commit/8310ebbbf) | Time Jolt on cast1 and size the ragdoll pile from the results |
| [2027-01-02](https://github.com/wbniv/WorldFoundry/commit/64c4f049c) | Plan reusable Jolt bodies and ragdoll actors with Ragdoll Pile as their second user |
| [2027-01-02](https://github.com/wbniv/WorldFoundry/commit/cab87e631) | Bring the December studio stack to life with nine rounded cubes and a side-fired Jolt ball |
| [2027-01-02](https://github.com/wbniv/WorldFoundry/commit/19b6af81e) | Plan reusable actor physics and standalone Jolt studies |

<!--history-meta v1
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
