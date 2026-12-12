| Date | Change |
|------|--------|
| [2026-12-12](https://github.com/wbniv/WorldFoundry/commit/3a75bb0b7) | Gompa About sheet, phase 1: ABUT chunk and SHOW_AS_ABOUT field |

<!--history-meta v1
3a75bb0b7	author	Will Norris
3a75bb0b7	added	45
3a75bb0b7	deleted	0
3a75bb0b7	files	1
3a75bb0b7	body	The About card (name, version, 256x144 concept-art thumbnail) lives in the\nlevel's own sectors as an ABUT chunk found through a RAM-padding locator,\nlike IPLT and DLOG. SHOW_AS_ABOUT (14) marks the read-only field; the phone\nasset lists it as an `about` entry. scripts/about_art.py cuts, packs,\nattaches and reads the card; the plan carries the decision and mockups.\nEngine drawing is phase 2.\n\nCo-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqNVTtJGCu3CXS2Kq8W
-->
