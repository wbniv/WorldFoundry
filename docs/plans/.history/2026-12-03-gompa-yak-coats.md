| Date | Change |
|------|--------|
| [2026-12-03](https://github.com/wbniv/WorldFoundry/commit/b0df8f2be) | Gompa yak coats plan: indices 48-95 reserved for per-yak coats (a second sheet stored at +48), with its VRAM cost |
| [2026-12-03](https://github.com/wbniv/WorldFoundry/commit/7feac2888) | Gompa yak coats, the Discus way: one indexed sheet, a live Yak coat setting, banks shared with the flags |

<!--history-meta v1
b0df8f2be	author	Will Norris
b0df8f2be	added	5
b0df8f2be	deleted	3
b0df8f2be	files	1
b0df8f2be	body	Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqNTUqFTmHmqAtzA9X1
7feac2888	author	Will Norris
7feac2888	added	292
7feac2888	deleted	0
7feac2888	files	1
7feac2888	body	The yak sheet is now one indexed image (yak_coats.py -> yak-index.png, the Discus\nRGB555 index encoding) and the level's palette table holds 5 coats x 5 prayer-flag\ncolour sets (palettes.py; yak indices 0-127, flags 128-255, table = coat x 5 + set).\nMonasterySettings gets a live "Yak coat" field (Black, Brown, Grey, Honey, White;\nBlack is the painted sheet, byte for byte the tables of the reviewed set) and now\nupdates to select the table. Will dropped Piebald ("rather ugly"); White replaces it.\n\nTwo small engine fixes on the Discus path:\n- backend_modern.cc: the indexed lookup keeps the index texel's alpha, so\n  ALPHA_CUTOUT holes survive (the cut fur drew black fringes without it).\n- static_mesh.cc: indexed meshes bake like any other (the run sets\n  SetIndexedPalette from its material flags). Streaming every yak cost cast1\n  +8.75 ms a frame; with the bake the coats cost +0.33 ms (matched lap phase).\n\nAlso folds in Will's 10 % bigger yak head (yaks.HEAD_SCALE = 1.1; head clearance\n1.52 m, near plane 1 m). Tests: tests/test_monastery_yak_coats.py (the cutout\nregression guard among them). Plan: docs/plans/2026-12-03-gompa-yak-coats.md.\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqNTUqFTmHmqAtzA9X1
-->
