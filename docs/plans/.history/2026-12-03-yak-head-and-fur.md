| Date | Change |
|------|--------|
| [2026-12-03](https://github.com/wbniv/WorldFoundry/commit/7feac2888) | Gompa yak coats, the Discus way: one indexed sheet, a live Yak coat setting, banks shared with the flags |
| [2026-12-03](https://github.com/wbniv/WorldFoundry/commit/1a8a32ff3) | Plan: yak head and fur, rebased hashes, the bundle and the checks on the merged tree |
| [2026-12-03](https://github.com/wbniv/WorldFoundry/commit/9e129c15d) | Plan: Gompa yak head and fur, with references, before and after, and the cast1 cost |

<!--history-meta v1
7feac2888	author	Will Norris
7feac2888	added	2
7feac2888	deleted	0
7feac2888	files	1
7feac2888	body	The yak sheet is now one indexed image (yak_coats.py -> yak-index.png, the Discus\nRGB555 index encoding) and the level's palette table holds 5 coats x 5 prayer-flag\ncolour sets (palettes.py; yak indices 0-127, flags 128-255, table = coat x 5 + set).\nMonasterySettings gets a live "Yak coat" field (Black, Brown, Grey, Honey, White;\nBlack is the painted sheet, byte for byte the tables of the reviewed set) and now\nupdates to select the table. Will dropped Piebald ("rather ugly"); White replaces it.\n\nTwo small engine fixes on the Discus path:\n- backend_modern.cc: the indexed lookup keeps the index texel's alpha, so\n  ALPHA_CUTOUT holes survive (the cut fur drew black fringes without it).\n- static_mesh.cc: indexed meshes bake like any other (the run sets\n  SetIndexedPalette from its material flags). Streaming every yak cost cast1\n  +8.75 ms a frame; with the bake the coats cost +0.33 ms (matched lap phase).\n\nAlso folds in Will's 10 % bigger yak head (yaks.HEAD_SCALE = 1.1; head clearance\n1.52 m, near plane 1 m). Tests: tests/test_monastery_yak_coats.py (the cutout\nregression guard among them). Plan: docs/plans/2026-12-03-gompa-yak-coats.md.\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqNTUqFTmHmqAtzA9X1
1a8a32ff3	author	Will Norris
1a8a32ff3	added	11
1a8a32ff3	deleted	3
1a8a32ff3	files	1
1a8a32ff3	body	Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqNTUqFTmHmqAtzA9X1
9e129c15d	author	Will Norris
9e129c15d	added	214
9e129c15d	deleted	0
9e129c15d	files	1
9e129c15d	body	The plan for 05560d99a: the head's proportions measured from nine Wikimedia Commons photographs\n(kept with credits and licences in refs/, for measuring only) and a published 20-skull study; how\nthe engine cuts holes (textile-rs black to the zero texel, wf_alpha_cutout discards it); which fur\nideas were done and why; engine frames and Cycles portraits before and after; and the cast1 cost\nfrom a one-level probe compared at matched Journey lap phase (+1.30 ms CPU, +2 490 triangles,\n14.67 ms against the 19.6 ms ceiling). TODO entry added. Breed colours per yak await Will's call.\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqNTUqFTmHmqAtzA9X1
-->
