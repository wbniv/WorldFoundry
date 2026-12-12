| Date | Change |
|------|--------|
| [2026-12-03](https://github.com/wbniv/WorldFoundry/commit/3e8165fa9) | Plan: slider steps up and down (stepUp/stepDown in OAS and OAD); Gompa form steps like the engine |

<!--history-meta v1
3e8165fa9	author	Will Norris
3e8165fa9	added	268
3e8165fa9	deleted	0
3e8165fa9	files	1
3e8165fa9	body	Will asked for sliders that go up X and down Y at a time, declared in the\nOAS. The TV form moves a slider by exactly 1 per press today (no repeat,\nno exact editor), so Prayer wheels 108 -> 500 is 392 presses.\n\nThe plan stores int32 stepUp/stepDown in the typeDescriptor's xdata union\n(bytes 201-208, entry size unchanged, 0 = not given; all 1,544 OADs in the\ntree are zero there), passes them as prep named arguments, and steps on a\nlattice anchored at the default. Mockup bundle with nine states.\n\nAlso corrects the Gompa plan's wrong claim that the TV moves a quarter of\nthe range per press; its mockup form now steps 1, or 5 for Prayer wheels.\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPyLUPsri5CqR9WK8y
-->
