| Date | Change |
|------|--------|
| [2026-12-30](https://github.com/wbniv/WorldFoundry/commit/63d283054) | Walden Ducks: twelve ducklings hold 30 fps; engine limits run on cast1 |
| [2026-12-30](https://github.com/wbniv/WorldFoundry/commit/b56dd8f0e) | Lamp costs on cast1, headroom under the engine limits, 10,000 actors |
| [2026-12-30](https://github.com/wbniv/WorldFoundry/commit/8a4b1a073) | Engine limits: all five checks pass on the desktop |
| [2026-12-30](https://github.com/wbniv/WorldFoundry/commit/41dde7e48) | Engine limits stop loudly in every build |

<!--history-meta v1
63d283054	author	Will Norris
63d283054	added	22
63d283054	deleted	4
63d283054	files	1
63d283054	body	Six launches with twelve ducklings, Paddle on and off, including two full\nfour-minute loops and the whistle. The new engine ran five Clocks levels on\ncast1; its own pack was put back and checked by hash.\n\nCo-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPvBDrRFhhj8ZVgcfm
b56dd8f0e	author	Will Norris
b56dd8f0e	added	42
b56dd8f0e	deleted	4
b56dd8f0e	files	1
b56dd8f0e	body	- Engine lighting: 27 launches on cast1. Near lamps and beams hold 30 fps;\n  ring shadows and the strip lamp do not, and stay off by default.\n- Baseline pauses behind its form on cast1; the full Clocks pack is back.\n- No level can reach the see-through limit at any setting read; the closest\n  is Jellyfish, 7,982 of 8,192.\n- 10,000 actors load, show and reload inside the 64 MB engine heap.\n- Gnome benchmark generator: accept the fourth value of each part.\n\nCo-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPvBDrRFhhj8ZVgcfm
8a4b1a073	author	Will Norris
8a4b1a073	added	34
8a4b1a073	deleted	8
8a4b1a073	files	1
8a4b1a073	body	Release and assertions builds, 95 standalone levels, three damaged levels.\n\nCo-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPvBDrRFhhj8ZVgcfm
41dde7e48	author	Will Norris
41dde7e48	added	89
41dde7e48	deleted	0
41dde7e48	files	1
41dde7e48	body	The see-through triangle queue (8,192 triangles, 64 states) was checked only\nby assertions, so a release build wrote past its end. It now calls FatalError.\nActor lists, and object, room and count values in level data, are checked the\nsame way. Arbitrary 5,000 and 10,000 limits become the container's own size and\n32,767, the highest 16-bit actor index; levcomp-rs refuses more objects.\n\nAlso: Array::end() returned the beginning, ArrayIter::Validate() had no\ndefinition, and Int16List[0] failed its range check.\n\nUnit tests pass with assertions on and off. The full engine and the levels\nhave not run with this yet.\n\nCo-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPvBDrRFhhj8ZVgcfm
-->
