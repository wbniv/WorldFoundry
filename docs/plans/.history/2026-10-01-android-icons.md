| Date | Change |
|------|--------|
| [2026-10-02](https://github.com/wbniv/WorldFoundry/commit/1bfe10f5c) | Update Android badges and aquarium banner; fix NativeActivity reopening |
| [2026-10-01](https://github.com/wbniv/WorldFoundry/commit/ccede0767) | The snowgoons app is called Snowgoons |
| [2026-10-01](https://github.com/wbniv/WorldFoundry/commit/5b439e7f0) | Icons: keep the adaptive logo inside the visible circle (add-wf-logo.py --safe-circle); verification results from the Chromecast |
| [2026-10-01](https://github.com/wbniv/WorldFoundry/commit/a74144058) | Icons: elbow joints on every snowgoon arm; the aquarium fish rests higher relative to the anemone (a real engine capture) |
| [2026-10-01](https://github.com/wbniv/WorldFoundry/commit/5d8ea10a4) | Icons: snowgoon third arm angled up from the chest centre; aquarium stalk water fill fixed and the fish raised in the icon |
| [2026-10-01](https://github.com/wbniv/WorldFoundry/commit/735bc2b80) | Snowgoon: the third arm on the centre of the upper chest, between the two raised arms; source research recorded |
| [2026-10-01](https://github.com/wbniv/WorldFoundry/commit/4a2dfa260) | Icons: three snowgoon arms from the upper torso (third centred), aquarium without the brown stalk, condo icon half and half at the front; plan and mockups updated |
| [2026-10-01](https://github.com/wbniv/WorldFoundry/commit/019a88ede) | New launcher icons and TV banners for the three Android games, one layout, with the logo as a separate script |

<!--history-meta v1
1bfe10f5c	author	Will Norris
1bfe10f5c	added	2
1bfe10f5c	deleted	0
1bfe10f5c	files	1
ccede0767	author	Will Norris
ccede0767	added	1
ccede0767	deleted	1
ccede0767	files	1
ccede0767	body	Asked by the user. android/app/src/snowgoons/res/values/strings.xml overrides\nmain's "World Foundry" (log viewer: "Snowgoons Log"); the id stays\norg.worldfoundry.wf_game so installs upgrade in place, and the other labels are\nunchanged. Its launcher icons already override main's in every density and\nform (the snowman); a new test pins that, another pins every app's label.\nREADME, the split plan (Icons table, mockups) and a note in the icons plan\nfollow.\nPlan: docs/plans/2026-10-01-split-cd-iff-one-app-per-game.md\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01DxMP4jUNjCjDz8E9DWzXcM
5b439e7f0	author	Will Norris
5b439e7f0	added	14
5b439e7f0	deleted	2
5b439e7f0	files	1
5b439e7f0	body	Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01NNPhRbrqjqMDkScPvTE9yC
a74144058	author	Will Norris
a74144058	added	5
a74144058	deleted	4
a74144058	files	1
a74144058	body	The fish is steered 0.6 m above the crown's host point through the aquarium harness; the icon art cuts the frame under the crown and continues\nthe water, dropping the stalk, rock and sand. Replaces the failed crop and capture-editing attempts (derock-aquarium-frame.py removed).\n\nCo-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01NNPhRbrqjqMDkScPvTE9yC
5d8ea10a4	author	Will Norris
5d8ea10a4	added	3
5d8ea10a4	deleted	3
5d8ea10a4	files	1
5d8ea10a4	body	Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01NNPhRbrqjqMDkScPvTE9yC
735bc2b80	author	Will Norris
735bc2b80	added	1
735bc2b80	deleted	1
735bc2b80	files	1
735bc2b80	body	Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01NNPhRbrqjqMDkScPvTE9yC
4a2dfa260	author	Will Norris
4a2dfa260	added	7
4a2dfa260	deleted	6
4a2dfa260	files	1
4a2dfa260	body	Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01NNPhRbrqjqMDkScPvTE9yC
019a88ede	author	Will Norris
019a88ede	added	134
019a88ede	deleted	0
019a88ede	files	1
019a88ede	body	Layout for every game on mobile and Chromecast: the game's art fills the icon, the World Foundry logo (the website\nfavicon) sits bottom-right. scripts/add-wf-logo.py stamps the logo onto ANY existing icon (in place, -o, many files,\n--safe-inset for adaptive foregrounds, --circle for round icons); scripts/gen-android-icons.py prepares each game's art\nand calls it, replacing the two per-flavor generators (now stubs that point to it).\n\nArt: snowgoons gets an original menacing three-armed snowman (Blender, scripts/render-snowgoon.py; the repo has no\nsnowman mesh); the aquarium icon is just the fish and the anemone (rock and sand removed from camshot B by\nscripts/derock-aquarium-frame.py, an edit of the capture); the condo is pulled back and lowered as far as the game's\ncamera controls allow (scripts/capture-condo-pullback.py, driven through the debug bridge). The snowgoons flavor now\noverrides main's icons with src/snowgoons/res.\n\nPlan with rendered mockups: docs/plans/2026-10-01-android-icons.md. Not yet built into an APK or seen on a device.\nAdds two TODO items (split the multi-level cd.iff into apps; a menu selector for it).\n\nCo-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01NNPhRbrqjqMDkScPvTE9yC
-->
