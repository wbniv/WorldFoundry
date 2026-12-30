| Date | Change |
|------|--------|
| [2026-12-31](https://github.com/wbniv/WorldFoundry/commit/8ae5da529) | Tourbillon: open as the mix; every runtime light open to any level |
| [2026-12-30](https://github.com/wbniv/WorldFoundry/commit/86a0dd352) | Tourbillon plan: the mix ships on this clock; runtime lights open to any level |
| [2026-12-30](https://github.com/wbniv/WorldFoundry/commit/a5c3042dc) | Tourbillon: reflections of the lamps in the metal, off by default, 30 fps on cast1 |
| [2026-12-30](https://github.com/wbniv/WorldFoundry/commit/638740700) | Tourbillon: relief on the metal, off by default, 30 fps on cast1 |
| [2026-12-30](https://github.com/wbniv/WorldFoundry/commit/b56dd8f0e) | Lamp costs on cast1, headroom under the engine limits, 10,000 actors |
| [2026-12-26](https://github.com/wbniv/WorldFoundry/commit/94426d362) | Record the engine's new lamps: what works on the desktop, how it was checked, and the packs for cast1 |
| [2026-12-26](https://github.com/wbniv/WorldFoundry/commit/751d54880) | Review the first half of Phase 3, and start the engine's new lamps on the desktop |
| [2026-12-26](https://github.com/wbniv/WorldFoundry/commit/f2af09953) | Record the lighting study's Phase 3, first half: lamps and the open form hold 30 fps on cast1 |
| [2026-12-26](https://github.com/wbniv/WorldFoundry/commit/55f60ebbc) | Draw the standing form's backgrounds with a plain shader, so the open form holds 30 fps on cast1 |
| [2026-12-26](https://github.com/wbniv/WorldFoundry/commit/7f1ce2655) | Give the tourbillon's viewer its lamps, and let its settings form stand among the rings |
| [2026-12-26](https://github.com/wbniv/WorldFoundry/commit/31864d0ef) | Approve Phase 3 of the lighting study, with the engine's new lamps |
| [2026-12-25](https://github.com/wbniv/WorldFoundry/commit/b3b40bf6d) | Review Phase 2: the texture packer still packs other levels the same |
| [2026-12-25](https://github.com/wbniv/WorldFoundry/commit/1640749fb) | Record the lighting study's Phase 2: highlights hold 30 fps on cast1 |
| [2026-12-25](https://github.com/wbniv/WorldFoundry/commit/a587fb705) | Plan the engine's first three lighting steps from the survey |
| [2026-12-25](https://github.com/wbniv/WorldFoundry/commit/67756ffca) | Open the tourbillon's settings form among the rings by default |
| [2026-12-25](https://github.com/wbniv/WorldFoundry/commit/6b69968d7) | Plan a settings form with depth and opacity for the tourbillon's lighting phase |
| [2026-12-25](https://github.com/wbniv/WorldFoundry/commit/b1c2f42e2) | Add a lighting control phase to the tourbillon study, with five ideas to try |
| [2026-12-25](https://github.com/wbniv/WorldFoundry/commit/7ecdf9f73) | Give the tourbillon unlit textures and relief maps, and measure its baseline |
| [2026-12-25](https://github.com/wbniv/WorldFoundry/commit/43aca8f6a) | Close the tourbillon textures and starry sky: shipped, 43.5 to 50.1 fps on cast1 |
| [2026-12-25](https://github.com/wbniv/WorldFoundry/commit/c0b573b86) | Plan the tourbillon runtime lighting study |

<!--history-meta v1
8ae5da529	author	Will Norris
8ae5da529	added	81
8ae5da529	deleted	2
8ae5da529	files	1
8ae5da529	body	The clock now opens with one lamp, Brushed on every group and reflections over\nthe painted pictures. The code-painted and unlit picture sets and their reliefs\nleave the level, which shrinks by a third.\n\nA level opts in with one to four shader rows under its own names and\nhighlights.inc; any row may be left out. relief.py makes relief pictures for\nany level. tests/runtime_lights is a level that uses all of it.\n\nCo-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPvBDrRFhhj8ZVgcfm
86a0dd352	author	Will Norris
86a0dd352	added	69
86a0dd352	deleted	6
86a0dd352	files	1
86a0dd352	body	Will picked the painted pictures with live highlights and reflections. Phase 6\nmakes that the clock's default; Phase 7 lets any level opt in to every light.\nAlso logs Wind Orchard's narrow night sky.\n\nCo-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPvBDrRFhhj8ZVgcfm
a5c3042dc	author	Will Norris
a5c3042dc	added	60
a5c3042dc	deleted	3
a5c3042dc	files	1
a5c3042dc	body	A second, wide lobe from the same half vector mirrors each lamp as a soft pool\nin the metal's colour (METL, Reflections row). It is a program of its own, and\nmetal that uses it is drawn for depth first. The study now waits for the pick\nbetween painted, hybrid and runtime light.\n\nCo-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPvBDrRFhhj8ZVgcfm
638740700	author	Will Norris
638740700	added	86
638740700	deleted	7
638740700	files	1
638740700	body	Bevels, slots, screws and jewels catch the lamp through a slope picture kept\nin the grain's frame (METL's RLF input and the Relief row). Metal in relief\nuses the depth pass, so hidden parts are not lit. Textile keeps reliefs in\nbordered free space, the level build shows Textile's errors, and programs\nwithout a palette stop passing one on. Too slow with ring shadows on cast1.\n\nCo-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPvBDrRFhhj8ZVgcfm
b56dd8f0e	author	Will Norris
b56dd8f0e	added	5
b56dd8f0e	deleted	5
b56dd8f0e	files	1
b56dd8f0e	body	- Engine lighting: 27 launches on cast1. Near lamps and beams hold 30 fps;\n  ring shadows and the strip lamp do not, and stay off by default.\n- Baseline pauses behind its form on cast1; the full Clocks pack is back.\n- No level can reach the see-through limit at any setting read; the closest\n  is Jellyfish, 7,982 of 8,192.\n- 10,000 actors load, show and reload inside the 64 MB engine heap.\n- Gnome benchmark generator: accept the fourth value of each part.\n\nCo-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPvBDrRFhhj8ZVgcfm
94426d362	author	Will Norris
94426d362	added	17
94426d362	deleted	2
94426d362	files	1
94426d362	body	Results under the engine lighting plan's own steps, with pictures and the check scripts; Lamps in a\nplace in the lighting HOWTO; the Lamp mailboxes; and what cast1 said about the first half.\n\nCo-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqMvEdss8qsJZt9F1Uc
751d54880	author	Will Norris
751d54880	added	15
751d54880	deleted	1
751d54880	files	1
751d54880	body	Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqMvEdss8qsJZt9F1Uc
f2af09953	author	Will Norris
f2af09953	added	122
f2af09953	deleted	12
f2af09953	files	1
f2af09953	body	Baseline's pause on the TV and the restore of cast1's full pack are queued, not run: cast1 is offline.\n\nCo-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqMvEdss8qsJZt9F1Uc
55f60ebbc	author	Will Norris
55f60ebbc	added	10
55f60ebbc	deleted	10
55f60ebbc	files	1
55f60ebbc	body	The glyph shader's discard kept the GPU from skipping covered points: Showcase with Brushed on every\npart and the form open fell to 20 fps in the close-up. The pictures are the same to the pixel. Also\nlet --open-form work on a level whose settings start with a list, such as Baseline.\n\nCo-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqMvEdss8qsJZt9F1Uc
7f1ce2655	author	Will Norris
7f1ce2655	added	216
7f1ce2655	deleted	4
7f1ce2655	files	1
7f1ce2655	body	Lighting sheet: six scenes, Turn, Raise, Brightness, Warmth, Room light and Movement, all in the\nclock's director; the arrow keys steer the same Turn and Raise, with a small dial. As now is the\ndefault and matches the shipped clock pixel for pixel.\n\nForm sheet: Form depth and Form opacity. The clock runs on behind its form and changes show at once.\nLevels without the sheet keep their form and their pause unchanged. Apple Metal falls back to the\nsolid form.\n\nNew Forth words: property! and aim-dial. New engine option: --open-form.\n\nCo-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqMvEdss8qsJZt9F1Uc
31864d0ef	author	Will Norris
31864d0ef	added	2
31864d0ef	deleted	2
31864d0ef	files	1
31864d0ef	body	Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqMvEdss8qsJZt9F1Uc
b3b40bf6d	author	Will Norris
b3b40bf6d	added	14
b3b40bf6d	deleted	0
b3b40bf6d	files	1
b3b40bf6d	body	Six levels pack byte for byte as before the metal shader. The packer no longer\naccepts GRAN, a field the engine refuses and nothing writes.\n\nCo-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqMvEdss8qsJZt9F1Uc
1640749fb	author	Will Norris
1640749fb	added	305
1640749fb	deleted	16
1640749fb	files	1
1640749fb	body	Results, settings, raw output for steps 1 to 6 and the check scripts. Blinn-Phong, GGX and Brushed keep the 30 fps\nfloor in the close-up; Cel and Watercolor do not. The clock's own light leaves highlights no room, so Phase 3's lamps\ncome before anyone can judge them.\n\nCo-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqMvEdss8qsJZt9F1Uc
a587fb705	author	Will Norris
a587fb705	added	13
a587fb705	deleted	9
a587fb705	files	1
a587fb705	body	Lamps that every material can use, calculated ring shadows and a strip lamp, with the tourbillon clock as their first user.\n\nCo-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqMvEdss8qsJZt9F1Uc
67756ffca	author	Will Norris
67756ffca	added	8
67756ffca	deleted	5
67756ffca	files	1
67756ffca	body	Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqMvEdss8qsJZt9F1Uc
6b69968d7	author	Will Norris
6b69968d7	added	50
6b69968d7	deleted	13
6b69968d7	files	1
6b69968d7	body	The form hides and pauses the level today, so a lamp could not be seen while it is moved. Steering by arrow keys joins the recommended set.\n\nCo-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqMvEdss8qsJZt9F1Uc
b1c2f42e2	author	Will Norris
b1c2f42e2	added	95
b1c2f42e2	deleted	19
b1c2f42e2	files	1
b1c2f42e2	body	The clock's reflections become pure light, with no room to see, and the later phases move up by one.\n\nCo-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqMvEdss8qsJZt9F1Uc
7ecdf9f73	author	Will Norris
7ecdf9f73	added	82
7ecdf9f73	deleted	11
7ecdf9f73	files	1
7ecdf9f73	body	Phases 0 and 1 of the runtime lighting study. metal.py paints the fourteen\ntextures with no light in them, and a relief map for each; TOURBILLON_MAPS=flat\nbuilds the clock from them. The clock that ships is byte for byte the same.\n\nOn cast1 shipped and flat both average 42 fps over a camera lap, 30 in the\nclose-up. The untextured clock spent 50 ms of CPU a frame against 9 ms now.\n\nThe build now tracks the Codex pictures and stops when one is missing. The\nprofile reader shows the GPU timer, and the guide says what it leaves out.\n\nCo-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqMvEdss8qsJZt9F1Uc
43aca8f6a	author	Will Norris
43aca8f6a	added	1
43aca8f6a	deleted	1
43aca8f6a	files	1
43aca8f6a	body	Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqMvEdss8qsJZt9F1Uc
c0b573b86	author	Will Norris
c0b573b86	added	139
c0b573b86	deleted	0
c0b573b86	files	1
c0b573b86	body	Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqMvEdss8qsJZt9F1Uc
-->
