| Date | Change |
|------|--------|
| [2026-12-12](https://github.com/wbniv/WorldFoundry/commit/e0acff028) | Gompa About sheet: touch-form capture, frame-based TV capture, cast1 evidence; plan results; TODO to verify |

<!--history-meta v1
e0acff028	author	Will Norris
e0acff028	added	35
e0acff028	deleted	0
e0acff028	files	1
e0acff028	body	The desktop engine never enables the touch form, so tests/about_touch_capture.cpp runs the engine's touch\nlayout over the Gompa's OAD catalog and the level's ABUT card and tests/capture_gompa_about_touch.py paints\nthe draw list (about-touch-real.png); test_gompa_about.py runs it and now fails, rather than skipping, when\nthe committed level lacks the card. capture_gompa_about_sheet.py presses keys frame by frame: its 1.2 s\nwall-clock hold never opened the form on a loaded host. The re-run TV capture on HEAD's engine is\npixel-identical to about-real.png.\n\ncast1 (J-2a89e06e5809, APK 848e7480...): the menu, the form and the About sheet with Name, Version and the\npicture. Load time is 7.4 to 7.9 s against 2.19 s before, from the 2026-12-06 mipmapped pages, not the card.\nThe plan records the triage of the shifted ids (b7620040b, harmless), the verification steps and results;\nTODO marks the item verify until the Pixel touch check.\n\nCo-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqQ27txgGawkBNgGXnh
-->
