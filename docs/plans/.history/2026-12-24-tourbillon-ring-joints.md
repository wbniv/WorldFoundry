| Date | Change |
|------|--------|
| [2026-12-27](https://github.com/wbniv/WorldFoundry/commit/21be6b76f) | Tourbillon: the dial's hands run clockwise |
| [2026-12-27](https://github.com/wbniv/WorldFoundry/commit/0a8266c74) | Record the full WF Clocks pack that holds the tourbillon's fixed gears |
| [2026-12-27](https://github.com/wbniv/WorldFoundry/commit/b9df9bb4a) | Tourbillon: the stand's gears no longer flicker and the inner gears mesh in one plane |
| [2026-12-24](https://github.com/wbniv/WorldFoundry/commit/5ace5271a) | Make levels say how their parts connect, and test it |
| [2026-12-24](https://github.com/wbniv/WorldFoundry/commit/1802323e4) | Close the tourbillon ring joints: passed on cast1 |
| [2026-12-24](https://github.com/wbniv/WorldFoundry/commit/949bdee72) | Record cast1 frame rates with the starry sky and connected rings |
| [2026-12-24](https://github.com/wbniv/WorldFoundry/commit/5171f7320) | Restore the tourbillon settings object's class and fix the rollover check |
| [2026-12-24](https://github.com/wbniv/WorldFoundry/commit/b2e7b9f9e) | Connect the Triple-axis Tourbillon's rings |
| [2026-12-24](https://github.com/wbniv/WorldFoundry/commit/29815d72a) | Plan connected rings for the Triple-axis Tourbillon |

<!--history-meta v1
21be6b76f	author	Will Norris
21be6b76f	added	17
21be6b76f	deleted	0
21be6b76f	files	1
21be6b76f	body	Both hands turned backwards since the level was first built, so 15:00 read as 9:00. The engine check\nexpected the same negated angles and passed. A new test works out where each hand's tip lands.\n\nCo-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqMvEdss8qsJZt9F1Uc
0a8266c74	author	Will Norris
0a8266c74	added	1
0a8266c74	deleted	1
0a8266c74	files	1
0a8266c74	body	Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqMvEdss8qsJZt9F1Uc
b9df9bb4a	author	Will Norris
b9df9bb4a	added	24
b9df9bb4a	deleted	0
b9df9bb4a	files	1
b9df9bb4a	body	The stand's three wheels shared planes with each other and with the hub pin. They now have air\nbetween them. The seven small wheels behind the balance sat at seven depths, off its axle; now one\nis on the axle and six mesh with it. A new test finds any two surfaces that share a plane; it also\nfound the inner ring's pins, fixed here.\n\nCo-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqMvEdss8qsJZt9F1Uc
5ace5271a	author	Will Norris
5ace5271a	added	2
5ace5271a	deleted	0
5ace5271a	files	1
5ace5271a	body	The tourbillon shipped with no ring mounted on another: its plan never said\nthe parts connect, and its checks only compared the engine with the model.\nThe level checklist now asks for the mounts in the plan with a test from the\nmodel alone, a capture beside the concept picture against a written list,\nand never the engine-matches-model check on its own. The village plan\ntemplate carries the same gates, with the nested rotations HOWTO.\n\nCo-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqMwFQ6ccdpbpsRCBAH
1802323e4	author	Will Norris
1802323e4	added	5
1802323e4	deleted	3
1802323e4	files	1
1802323e4	body	Will, watching it on cast1: "rings are connected, too". The TODO item moves\nto Done and the plan records the verdict.\n\nCo-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqMwFQ6ccdpbpsRCBAH
949bdee72	author	Will Norris
949bdee72	added	14
949bdee72	deleted	5
949bdee72	files	1
949bdee72	body	17.94 to 18.32 fps over three launches, installed and verified by hash. No\nslower than before the rings, still under the 30 fps floor.\n\nCo-Authored-By: Claude Sonnet 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqMwFQ6ccdpbpsRCBAH
5171f7320	author	Will Norris
5171f7320	added	12
5171f7320	deleted	10
5171f7320	files	1
5171f7320	body	The starry sky commit compiled tourbillonsettings.oad without the class list,\nso its default MovementClass went from 45 to 0 and the next level build saved\nthat. Recompiled with --objects-lc; a test now fails on a zero class.\n\nThe rollover check assumed little time between samples. It now matches each\nsample to the model at its own moment and requires both sides of the boundary.\n\nCo-Authored-By: Claude Sonnet 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqMwFQ6ccdpbpsRCBAH
b2e7b9f9e	author	Will Norris
b2e7b9f9e	added	73
b2e7b9f9e	deleted	8
b2e7b9f9e	files	1
b2e7b9f9e	body	Each ring now hangs from the one outside it by pins in bearings, the outer one\non two curved arms, and the balance has a staff. The director composes each\nring's angles down the chain. The loose tilted rings are gone and the small\nwheels sit on a bar behind the balance.\n\nCo-Authored-By: Claude Sonnet 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqMwFQ6ccdpbpsRCBAH
29815d72a	author	Will Norris
29815d72a	added	126
29815d72a	deleted	0
29815d72a	files	1
29815d72a	body	None of the rings is mounted on the one outside it, and the outer ring passes\nthrough its side posts. The plan hangs each on pins in bearings, with a mockup.\nAlso records the one cast1 launch with the starry sky (17.53 fps).\n\nCo-Authored-By: Claude Sonnet 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqMwFQ6ccdpbpsRCBAH
-->
