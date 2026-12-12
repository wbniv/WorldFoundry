| Date | Change |
|------|--------|
| [2026-12-12](https://github.com/wbniv/WorldFoundry/commit/016fc7e9c) | A2 verified on cast1; the 2026-12-07 Gompa 8.25 s hypothesis settled |
| [2026-12-11](https://github.com/wbniv/WorldFoundry/commit/8f9b41f42) | Docs: load time on Android, stored bundles, and the sweep of every flavor |
| [2026-12-07](https://github.com/wbniv/WorldFoundry/commit/1e08e3ec8) | Restore Android per-level loading screens |

<!--history-meta v1
016fc7e9c	author	Will Norris
016fc7e9c	added	1
016fc7e9c	deleted	1
016fc7e9c	files	1
016fc7e9c	body	- Plan (Yule Lads' Cove, A2 section): design, the rejected compaction,\n  seek counts (12 -> 0, 14 -> 0), Debug tests, the a2perm1 pack, and cast1:\n  Yule Lads' Cove start -> 0/7 0.044 / 0.013 s (stored1 0.049 / 0.016),\n  Cloudgate Gompa 0.566 / 0.092 s (stored1 0.518), settings unchanged.\n- Hypothesis: one-level probes of the 2026-12-07 Gompa, old and A2 engine,\n  deflated and stored: about 1.8 s of its 8.25 s in-count time was\n  mip-restore rewinds; about 5.5 s is the two large page uploads.\n- Gompa loading-screen plan and the 2026-12-07 investigation: the answer.\n- Level guide: the engine rule (read a chunk whole, never piecewise).\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPPT2SLYzteykNGTrK
8f9b41f42	author	Will Norris
8f9b41f42	added	2
8f9b41f42	deleted	0
8f9b41f42	files	1
8f9b41f42	body	- level-building.md: "Load time on Android: bundle compression and level\n  position" (mechanism, the stored-bundle rule and check script, how to\n  measure, what to do if an APK must stay compressed, a compact sweep).\n- level-design-troubleshooting.md: FAQ entry for a slow Android load.\n- Village HOWTO: "Load time and the pack" (growth model while deflated,\n  what A1 changes, the progress indicator barely moving, a check for a\n  new village), step 7 and a pitfall line.\n- Pack HOWTO "Loading screens", the Gompa loading-screen plan and the\n  2026-12-07 investigation: a pointer, with the 8.25 s in-count time\n  marked as an unverified hypothesis.\n- Yule Lads' Cove plan: A1 section with the full 62-level sweep.\n- load_seek_replay.py: --sweep over APKs and bundles, level names from\n  manifests, and a flag for levels over 2 s.\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPPT2SLYzteykNGTrK
1e08e3ec8	author	Will Norris
1e08e3ec8	added	92
1e08e3ec8	deleted	0
1e08e3ec8	files	1
-->
