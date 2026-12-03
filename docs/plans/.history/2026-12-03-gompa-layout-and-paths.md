| Date | Change |
|------|--------|
| [2026-12-03](https://github.com/wbniv/WorldFoundry/commit/79171a6ea) | Gompa layout 2 plan: cite timeline.py's scaling lines as they stand after the planted-hoof merge |
| [2026-12-03](https://github.com/wbniv/WorldFoundry/commit/ffccf9b14) | Plan: Cloudgate Gompa layout 2 and walker paths, with a live 3D mockup |

<!--history-meta v1
79171a6ea	author	Will Norris
79171a6ea	added	4
79171a6ea	deleted	4
79171a6ea	files	1
79171a6ea	body	Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPyLUPsri5CqR9WK8y
ffccf9b14	author	Will Norris
ffccf9b14	added	240
ffccf9b14	deleted	0
ffccf9b14	files	1
ffccf9b14	body	The shipped Gompa scales its caravan, pack yak and villagers in and out\nbecause none of them has anywhere to go; it buries three of its nine\nhouses in the terrace above them and its cloud sea is an opaque disc.\n\nLayout 2, as placeholder blocks in a generated WebGL mockup:\n- village terraces T1-T5 in the concept's lower left, 24 house sites in a\n  fixed placement order behind a live Houses setting (0-24, default 14),\n  changed through a Level Settings form replica\n- gatehouse, spiral tunnel inside the pillar and a stable well, so the\n  caravan crosses the bridge into the rock and comes up into its stalls\n- door and well portals instead of scaling; trip-level daylight gating\n- translucent cloud layers over an opaque floor\n- Still view fitted to the concept painting (dial 11.7 %, as painted)\n\nbuild_mockup.py runs twelve checks (supported, unobstructed routes; no\nburied houses; no walkers touching at any Houses value; portal depth;\nshow windows; grades; framing); all pass. capture.py renders the PNGs\nfrom the live page, waiting on its frame-ready promise.\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPyLUPsri5CqR9WK8y
-->
