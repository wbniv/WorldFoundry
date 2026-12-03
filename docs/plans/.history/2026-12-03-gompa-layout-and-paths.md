| Date | Change |
|------|--------|
| [2026-12-03](https://github.com/wbniv/WorldFoundry/commit/a7c49082c) | Gompa layout 2 mockup: the stable yak walks out before the hour, as timeline.py now does |
| [2026-12-03](https://github.com/wbniv/WorldFoundry/commit/7ab08a0ef) | Gompa layout 2: organic village, kora and chorten, Prayer wheels and Cloud sea settings |
| [2026-12-03](https://github.com/wbniv/WorldFoundry/commit/79171a6ea) | Gompa layout 2 plan: cite timeline.py's scaling lines as they stand after the planted-hoof merge |
| [2026-12-03](https://github.com/wbniv/WorldFoundry/commit/ffccf9b14) | Plan: Cloudgate Gompa layout 2 and walker paths, with a live 3D mockup |

<!--history-meta v1
a7c49082c	author	Will Norris
a7c49082c	added	5
a7c49082c	deleted	5
a7c49082c	files	1
a7c49082c	body	Follows ce3cdb8c1 (the stable yak leaves 8 s before the hour and backs in from 17.5 s): the\nmockup's walker-separation check and its renderer use the same timing, and the plan cites\ntimeline.py's scaling and wheel-spin lines as they stand after it (+10 lines). All 14\nchecks still pass; the closest pair is unchanged at 0.16 m.\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPyLUPsri5CqR9WK8y
7ab08a0ef	author	Will Norris
7ab08a0ef	added	164
7ab08a0ef	deleted	79
7ab08a0ef	files	1
7ab08a0ef	body	Second round of the Cloudgate Gompa layout plan, on Will's review of the first mockup:\n\n- The village is no longer in rows: nine staggered terrace pieces at nine heights with\n  wandering fronts, eighteen bending lanes and eight flights of steps, 24 houses of four\n  kinds each turned to its lane (two on spurs facing back up), dry-stone walls, boulders\n  and shrubs. Sites frozen in newlayout.py; the Still view frames all 14 defaults.\n- Prayer wheels: 500 slots in a fixed order (courtyard gallery, chorten ring, the kora\n  clockwise round the hall and a new chorten, then the village lanes) behind a Prayer\n  wheels setting, 0-500, default 108, which ends at the end of a gallery. Wheels rest\n  until a person passes within 1 m, then make one clockwise turn. The villager going up\n  walks the kora before entering the hall.\n- Cloud sea becomes a setting (Translucent default, Opaque) for evaluation on the TV.\n- Decisions recorded: Houses field yes, cloud as a setting, bridge view OK.\n- The mockup draws prisms (turned houses, terrace outlines), wheel drums that turn on a\n  pass, and the two new form fields; checks are polygon-aware, with new wheel checks\n  (on the ground, clear of everything, no walker brushes one). 14 checks pass.\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPyLUPsri5CqR9WK8y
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
