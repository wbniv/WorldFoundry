| Date | Change |
|------|--------|
| [2026-11-02](https://github.com/wbniv/WorldFoundry/commit/e9cc59248) | Field presentations: the Powerup value from the cast2 check did not persist |
| [2026-11-02](https://github.com/wbniv/WorldFoundry/commit/86ce73122) | Notes: hook ledger item, Dream log gap, cast2 state, Powerup value unverified |
| [2026-11-01](https://github.com/wbniv/WorldFoundry/commit/d8ebd3caf) | Correct the phone input claim: phone-input jobs exist but cannot walk a modal flow |
| [2026-11-01](https://github.com/wbniv/WorldFoundry/commit/52ddbb41c) | Field presentations: step 6 on cast2, TV form (frames and what was not seen) |
| [2026-11-01](https://github.com/wbniv/WorldFoundry/commit/1c1e90964) | Field presentations: APK on a refreshed runtime; Release desktop build task |
| [2026-11-01](https://github.com/wbniv/WorldFoundry/commit/0ff491943) | Field presentations: a distinct control for every settings case |

<!--history-meta v1
e9cc59248	author	Will Norris
e9cc59248	added	1
e9cc59248	deleted	2
e9cc59248	files	1
e9cc59248	body	An interactive job on cast2 read the Choices section after relaunch: Powerup\nshows Flying, the fixture default.\n\nCo-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqSWpcGmU9ZTVy7HDyx
86ce73122	author	Will Norris
86ce73122	added	5
86ce73122	deleted	0
86ce73122	files	1
86ce73122	body	File the deferral hook's missing-ledger bug as a T2 item; record that the\nscreensaver goldfish proof is visual (the same Director logged GF 1 in the\nplain aquarium run) and what state cast2 was left in; record that the\nPowerup value cycled on cast2 is not verified.\n\nCo-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqSWpcGmU9ZTVy7HDyx
d8ebd3caf	author	Will Norris
d8ebd3caf	added	1
d8ebd3caf	deleted	1
d8ebd3caf	files	1
d8ebd3caf	body	Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqSWpcGmU9ZTVy7HDyx
52ddbb41c	author	Will Norris
52ddbb41c	added	17
52ddbb41c	deleted	2
52ddbb41c	files	1
52ddbb41c	body	Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqSWpcGmU9ZTVy7HDyx
1c1e90964	author	Will Norris
1c1e90964	added	17
1c1e90964	deleted	2
1c1e90964	files	1
1c1e90964	body	- Plan step 5: baseline-5b47e27b5516e543.apk (SHA-256 5b47e27b…7f47) on the\n  condo diagnostic runtime 205b4ede…f617, built from a clean worktree at\n  0ff49194; both ABIs carry the new controls.\n- Taskfile: build-desktop-release (CMake + Ninja in build-docker/jelly-engine)\n  as baseline:check's dependency. task build's debug binary cannot run the\n  baseline: it stops on the teapot's polygon assertion and has no\n  source-tree UI font fallback.\n- TODO: the item moves to verify; the cast1 capture remains.\n\nCo-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqSWpcGmU9ZTVy7HDyx
0ff491943	author	Will Norris
0ff491943	added	210
0ff491943	deleted	0
0ff491943	files	1
0ff491943	body	The eleven "proposed" Field types cases now draw their own control on the\nTV form and on the phone touch form (docs/plans/2026-11-01-field-presentations.md):\n\n- engine/runtime_property_presentation.hpp maps a field's compiled kind,\n  showAs, rule and options to its control, and holds the row-key table\n  wfprops::keys(). Choice rows follow Will's option 6: up to\n  kCycleChoicesMax (4) options cycle with Left / Right and leave to the\n  rail from the first option; more only open the list; A opens it either way.\n- TV: choice boxes with a down-arrow and an open list (numbered ids,\n  wrapped long options), two-segment toggle, pill switch, mailbox bounds,\n  path with a file mark. Rows draw no text under an open list.\n- Touch: numbered and wrapping choice sheets, checkbox and switch drawn\n  differently, bounds and path marks; segment taps now choose the segment\n  (the row target used to swallow them).\n- The OAD normalizer makes an integer TOGGLE without choices a Bool; the\n  Field types catalog, level and main cd.iff are rebuilt.\n- Engine validation refuses a FILENAME value that is not a relative path.\n- Tests: each of the 27 cases asserts its control (engine, TV render, touch\n  fixture); key tests follow the rule table for 2, 4, 5 and 12 options;\n  every committed catalog still loads.\n\nCo-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqSWpcGmU9ZTVy7HDyx
-->
