| Date | Change |
|------|--------|
| [2026-11-01](https://github.com/wbniv/WorldFoundry/commit/2c2b45c30) | Record the partial Pixel check of the touch-controls fix |
| [2026-11-01](https://github.com/wbniv/WorldFoundry/commit/17ef73174) | Hide the touch joystick, B and D while a story card is open |
| [2026-11-01](https://github.com/wbniv/WorldFoundry/commit/f8f048117) | Plan: hide the touch joystick, B and D while a story card is open |

<!--history-meta v1
2c2b45c30	author	Will Norris
2c2b45c30	added	13
2c2b45c30	deleted	1
2c2b45c30	files	1
2c2b45c30	body	Card open on the Pixel 8 Pro: joystick, B and D hidden, A and C lighter\n(J-9ec308aae2c2). The before, after-close and hit-test checks were not\nrun: coordinator phone-input jobs restore the launcher in cleanup.\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqQyeM3LP5N8Hj286mr
17ef73174	author	Will Norris
17ef73174	added	57
17ef73174	deleted	0
17ef73174	files	1
17ef73174	body	On phones the touch HUD was drawn over every frame, so an open card had\nthe joystick over its controls line and the A to D block over its last\nlines (Pixel 8 Pro, v0.11), and a thumb on the covered joystick could\nsend LEFT and close the card.\n\nThe bitmap-text presenter now reports when it is drawing a card\n(bitmaptext::ReaderOpen). TouchLayout() then narrows the layout with\nandroidtouch::reading(): the stick, B and D are neither drawn nor\nhit-tested, a finger already on them lets go, and A (select) and C\n(close) stay, drawn lighter so a full page reads through them.\n\nThe touch-control test gains the card-open checks and is now built and\nrun by CTest (android_touch_controls); nothing built it before.\n\nPlan: docs/plans/2026-11-01-touch-controls-over-cards.md\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqQyeM3LP5N8Hj286mr
f8f048117	author	Will Norris
f8f048117	added	78
f8f048117	deleted	0
f8f048117	files	1
f8f048117	body	On phones the touch HUD is drawn over every frame, so an open card had\nthe joystick over its controls line and the A to D block over its last\nlines (Pixel 8 Pro, v0.11). The plan keeps A (select) and C (close),\ndimmed, and takes the hidden controls out of the hit-test too.\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqQyeM3LP5N8Hj286mr
-->
