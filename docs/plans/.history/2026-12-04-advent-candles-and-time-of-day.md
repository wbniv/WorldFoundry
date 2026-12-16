| Date | Change |
|------|--------|
| [2026-12-16](https://github.com/wbniv/WorldFoundry/commit/a9e6d22eb) | Advent candles: Off, On and Night checked through the form on the desktop |
| [2026-12-13](https://github.com/wbniv/WorldFoundry/commit/fdf4f0e97) | Add Advent night sky and live scene controls |
| [2026-12-04](https://github.com/wbniv/WorldFoundry/commit/f67dee6bb) | Advent: the forest's flames are a deeper amber |
| [2026-12-04](https://github.com/wbniv/WorldFoundry/commit/1c5263e92) | Advent: every-tree forest flames measured on cast1 at a locked 30 fps |
| [2026-12-04](https://github.com/wbniv/WorldFoundry/commit/2ef1f0051) | Advent: Candles on every forest tree, two flame-only candles on each of the 280 firs |
| [2026-12-04](https://github.com/wbniv/WorldFoundry/commit/0ea42c01a) | Advent: More forest candles measured on cast1 at a locked 30 fps; review build script |
| [2026-12-04](https://github.com/wbniv/WorldFoundry/commit/0ed01d30c) | Advent: the camera runs on its own clock so the tour pass pans evenly; More forest candles setting; framerate on by default |
| [2026-12-04](https://github.com/wbniv/WorldFoundry/commit/3e9bd7cc7) | Advent: Time of day and Forest candles settings, the forest and candles measured on cast1 at a locked 30 |
| [2026-12-04](https://github.com/wbniv/WorldFoundry/commit/58879a61e) | Advent: the forest and the candles measured on cast1 at 30.2 fps |
| [2026-12-04](https://github.com/wbniv/WorldFoundry/commit/d8942f1bc) | Advent: a forest on the back shelf, candles with flickering flames, and the Forest, Candles and Flicker settings |
| [2026-12-04](https://github.com/wbniv/WorldFoundry/commit/3193acf94) | Plan: the Advent forest on the full-depth back shelf, optional candles, scope of this build |
| [2026-12-04](https://github.com/wbniv/WorldFoundry/commit/8bd5d24ec) | Plan: Advent candles with flickering flames, and Candles, Flicker and Time of day settings |

<!--history-meta v1
a9e6d22eb	author	Will Norris
a9e6d22eb	added	21
a9e6d22eb	deleted	1
a9e6d22eb	files	1
a9e6d22eb	body	check-advent-24-buildings.py --candles-live changes each candle setting with the\nremote's keys, and runs Night across 18:00 and 06:00 on the desktop level's own\nclock. Will chose the desktop over cast1 for this. advent-sky-fps.py has the\nmatching --set candles recipe.\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqQVYey3ZE9Gs2g3nNQ
fdf4f0e97	author	Will Norris
fdf4f0e97	added	6
fdf4f0e97	deleted	0
fdf4f0e97	files	1
f67dee6bb	author	Will Norris
f67dee6bb	added	2
f67dee6bb	deleted	0
f67dee6bb	files	1
f67dee6bb	body	Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPppk9jKe5BWyufKyH
1c5263e92	author	Will Norris
1c5263e92	added	2
1c5263e92	deleted	0
1c5263e92	files	1
1c5263e92	body	Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPppk9jKe5BWyufKyH
2ef1f0051	author	Will Norris
2ef1f0051	added	2
2ef1f0051	deleted	0
2ef1f0051	files	1
2ef1f0051	body	Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPppk9jKe5BWyufKyH
0ea42c01a	author	Will Norris
0ea42c01a	added	2
0ea42c01a	deleted	0
0ea42c01a	files	1
0ea42c01a	body	Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPppk9jKe5BWyufKyH
0ed01d30c	author	Will Norris
0ed01d30c	added	4
0ed01d30c	deleted	0
0ed01d30c	files	1
0ed01d30c	body	Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPppk9jKe5BWyufKyH
3e9bd7cc7	author	Will Norris
3e9bd7cc7	added	37
3e9bd7cc7	deleted	12
3e9bd7cc7	files	1
3e9bd7cc7	body	Will, 2026-12-04: "add another setting for candles in back row forest", and Time of day from "settings like in german cuckoo village". Time of day (Dusk, Follow the clock, Day, Night; default Dusk) fades a day and a night sky layer by the engine's per-actor opacity and lightens or darkens the baked buildings with two camera-following veil cubes; no engine change, and a layer is hidden while its amount is zero. Forest candles gets its own stick actor and 4 flame classes. The zForth VM matches the model over 34 830 app frames; the level is 34 846 triangles; cast1 holds 29.97 fps. The plan records the four verification steps and the TODO item moves to Done.\n\nCo-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPppk9jKe5BWyufKyH
58879a61e	author	Will Norris
58879a61e	added	1
58879a61e	deleted	1
58879a61e	files	1
58879a61e	body	Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPppk9jKe5BWyufKyH
d8942f1bc	author	Will Norris
d8942f1bc	added	1
d8942f1bc	deleted	1
d8942f1bc	files	1
d8942f1bc	body	Will, 2026-12-04: "keep top shelf same depth but plant a LOT of trees (with optional candles)", after "i want candles and flickering flames and settings like in german cuckoo village". candles.py plants 280 firs on the full-depth back shelf and puts 178 candles on the hero trees, the finale tree and 24 forest trees; each flame is two built poses swapped by the cuckoo village's rule, in 8 phase classes (plus the finale tree's), so the level adds 18 flame actors, one stick actor, one forest actor. The director (av-candles) lights them from Candles, Window lights and the season and reads Forest and Flicker; the reference model (flame_x, candle_cells) matches the zForth VM over 33 874 app frames. Level outputs regenerated (28 934 triangles). Time of day stays at its spike.\n\nCo-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPppk9jKe5BWyufKyH
3193acf94	author	Will Norris
3193acf94	added	19
3193acf94	deleted	6
3193acf94	files	1
3193acf94	body	Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPppk9jKe5BWyufKyH
8bd5d24ec	author	Will Norris
8bd5d24ec	added	105
8bd5d24ec	deleted	0
8bd5d24ec	files	1
8bd5d24ec	body	Will, 2026-12-04: candles on all the trees, flames that swap two shapes, the cuckoo village's settings. Plan, settings mockup and TODO item;\nnothing built yet.\n\nCo-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPppk9jKe5BWyufKyH
-->
