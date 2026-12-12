| Date | Change |
|------|--------|
| [2026-12-12](https://github.com/wbniv/WorldFoundry/commit/a858281f8) | Village HOWTO: smoke, steam, cloud and translucency sub-HOWTO and its module |

<!--history-meta v1
a858281f8	author	Will Norris
a858281f8	added	39
a858281f8	deleted	0
a858281f8	files	1
a858281f8	body	docs/howto/cuckoo-clock-village/smoke-and-translucency.md is the standard for chimney\nsmoke, steam, cloud seas (translucent layers over a deeper floor), snow, translucent\nsheets and the depth rules: how the engine sorts and draws translucency (read from the\nsource), the four material properties, measured and assumed costs, settings, pitfalls.\n\nsmoke-and-translucency/zfight.py carries Yule Lads' Cove's coplanar check unchanged and\na stacked-layer check across models; translucency.py rebuilds Yule Lads' Cove's smoke\nand Cloudgate Gompa's smoke cards and pose, cloud sea and snow exactly\n(test_translucency.py, 13 tests in the Linux container). The checks run over four\nshipped villages list coplanar pairs to look at; Gompa's smoke fade by mailbox 3051\nappears by the source to reach a slot its cards do not use (not yet captured).\n\nwater.md gains Yule Lads' Cove's foam lines and opaque waterfall.\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPPT2SLYzteykNGTrK
-->
