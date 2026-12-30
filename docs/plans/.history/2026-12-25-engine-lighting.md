| Date | Change |
|------|--------|
| [2026-12-30](https://github.com/wbniv/WorldFoundry/commit/b56dd8f0e) | Lamp costs on cast1, headroom under the engine limits, 10,000 actors |
| [2026-12-26](https://github.com/wbniv/WorldFoundry/commit/b0478b0c3) | Docs: describe the engine's lamps and blockers everywhere lighting is explained |
| [2026-12-26](https://github.com/wbniv/WorldFoundry/commit/ba4d485ac) | Review the engine's new lamps before the merge |
| [2026-12-26](https://github.com/wbniv/WorldFoundry/commit/3e5188486) | Record the varying limit: what was found, the counts before and after, and the rebuilt packs |
| [2026-12-26](https://github.com/wbniv/WorldFoundry/commit/94426d362) | Record the engine's new lamps: what works on the desktop, how it was checked, and the packs for cast1 |
| [2026-12-26](https://github.com/wbniv/WorldFoundry/commit/751d54880) | Review the first half of Phase 3, and start the engine's new lamps on the desktop |
| [2026-12-26](https://github.com/wbniv/WorldFoundry/commit/31864d0ef) | Approve Phase 3 of the lighting study, with the engine's new lamps |
| [2026-12-25](https://github.com/wbniv/WorldFoundry/commit/a587fb705) | Plan the engine's first three lighting steps from the survey |

<!--history-meta v1
b56dd8f0e	author	Will Norris
b56dd8f0e	added	28
b56dd8f0e	deleted	14
b56dd8f0e	files	1
b56dd8f0e	body	- Engine lighting: 27 launches on cast1. Near lamps and beams hold 30 fps;\n  ring shadows and the strip lamp do not, and stay off by default.\n- Baseline pauses behind its form on cast1; the full Clocks pack is back.\n- No level can reach the see-through limit at any setting read; the closest\n  is Jellyfish, 7,982 of 8,192.\n- 10,000 actors load, show and reload inside the 64 MB engine heap.\n- Gnome benchmark generator: accept the fourth value of each part.\n\nCo-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPvBDrRFhhj8ZVgcfm
b0478b0c3	author	Will Norris
b0478b0c3	added	1
b0478b0c3	deleted	1
b0478b0c3	files	1
b0478b0c3	body	The actor reference, the level building and troubleshooting guides, the\nsurvey and the engine comparison still described the engine before them.\n--open-form joins the command-line switches. The level checklist gains the\nthree faults this work met: a settings row named like an actor field, a form\nopened over a loading level, and a shader too large for a TV. The device\nguides say that a newer install replaces one still waiting.\n\nCo-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqMvEdss8qsJZt9F1Uc
ba4d485ac	author	Will Norris
ba4d485ac	added	18
ba4d485ac	deleted	2
ba4d485ac	files	1
ba4d485ac	body	Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqMvEdss8qsJZt9F1Uc
3e5188486	author	Will Norris
3e5188486	added	29
3e5188486	deleted	16
3e5188486	files	1
3e5188486	body	Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqMvEdss8qsJZt9F1Uc
94426d362	author	Will Norris
94426d362	added	232
94426d362	deleted	13
94426d362	files	1
94426d362	body	Results under the engine lighting plan's own steps, with pictures and the check scripts; Lamps in a\nplace in the lighting HOWTO; the Lamp mailboxes; and what cast1 said about the first half.\n\nCo-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqMvEdss8qsJZt9F1Uc
751d54880	author	Will Norris
751d54880	added	1
751d54880	deleted	1
751d54880	files	1
751d54880	body	Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqMvEdss8qsJZt9F1Uc
31864d0ef	author	Will Norris
31864d0ef	added	1
31864d0ef	deleted	1
31864d0ef	files	1
31864d0ef	body	Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqMvEdss8qsJZt9F1Uc
a587fb705	author	Will Norris
a587fb705	added	109
a587fb705	deleted	0
a587fb705	files	1
a587fb705	body	Lamps that every material can use, calculated ring shadows and a strip lamp, with the tourbillon clock as their first user.\n\nCo-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqMvEdss8qsJZt9F1Uc
-->
