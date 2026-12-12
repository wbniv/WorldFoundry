| Date | Change |
|------|--------|
| [2026-12-12](https://github.com/wbniv/WorldFoundry/commit/e0acff028) | Gompa About sheet: touch-form capture, frame-based TV capture, cast1 evidence; plan results; TODO to verify |
| [2026-12-12](https://github.com/wbniv/WorldFoundry/commit/52e3ee0b5) | Gompa About sheet, phase 3: the Gompa carries its About card; no padlock on the card |
| [2026-12-12](https://github.com/wbniv/WorldFoundry/commit/fb2b27c00) | Gompa About sheet, phase 2: the engine reads the ABUT card and the forms draw it |
| [2026-12-12](https://github.com/wbniv/WorldFoundry/commit/3a75bb0b7) | Gompa About sheet, phase 1: ABUT chunk and SHOW_AS_ABOUT field |

<!--history-meta v1
e0acff028	author	Will Norris
e0acff028	added	104
e0acff028	deleted	6
e0acff028	files	1
e0acff028	body	The desktop engine never enables the touch form, so tests/about_touch_capture.cpp runs the engine's touch\nlayout over the Gompa's OAD catalog and the level's ABUT card and tests/capture_gompa_about_touch.py paints\nthe draw list (about-touch-real.png); test_gompa_about.py runs it and now fails, rather than skipping, when\nthe committed level lacks the card. capture_gompa_about_sheet.py presses keys frame by frame: its 1.2 s\nwall-clock hold never opened the form on a loaded host. The re-run TV capture on HEAD's engine is\npixel-identical to about-real.png.\n\ncast1 (J-2a89e06e5809, APK 848e7480...): the menu, the form and the About sheet with Name, Version and the\npicture. Load time is 7.4 to 7.9 s against 2.19 s before, from the 2026-12-06 mipmapped pages, not the card.\nThe plan records the triage of the shifted ids (b7620040b, harmless), the verification steps and results;\nTODO marks the item verify until the Pixel touch check.\n\nCo-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqQ27txgGawkBNgGXnh
52e3ee0b5	author	Will Norris
52e3ee0b5	added	5
52e3ee0b5	deleted	2
52e3ee0b5	files	1
52e3ee0b5	body	about_settings.inc adds the read-only About sheet after the globals;\nmonasterysettings.oas includes it and its .oad and .ht are regenerated.\nwflevels/monastery_village/about.py holds NAME, VERSION 1.0.0 and the art;\nbuild.sh attaches the ABUT card after the palette table, and the rebuilt\nstandalone carries it. The About row is a plain card on the TV and touch\nforms (Will: "a padlock???"). Tests: test_gompa_about.py; the global-sheet\ntests allow the About sheet after it. Real capture: tests/capture_gompa_about_sheet.py.\n\nThe rebuild also refreshed three stale phone-asset ids (the committed .oas\nalready lacked the old Mipmapping test field).\n\nCo-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqNVTtJGCu3CXS2Kq8W
fb2b27c00	author	Will Norris
fb2b27c00	added	1
fb2b27c00	deleted	1
fb2b27c00	files	1
fb2b27c00	body	engine/about_card.h parses the chunk; level.cc finds its locator beside IPLT;\nControl::About draws name, version and the thumbnail (runs of one colour, one\nrectangle each) on the TV form and, smaller, on the touch form. A damaged\ncard is logged and the sheet shows without it.\n\nCo-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqNVTtJGCu3CXS2Kq8W
3a75bb0b7	author	Will Norris
3a75bb0b7	added	45
3a75bb0b7	deleted	0
3a75bb0b7	files	1
3a75bb0b7	body	The About card (name, version, 256x144 concept-art thumbnail) lives in the\nlevel's own sectors as an ABUT chunk found through a RAM-padding locator,\nlike IPLT and DLOG. SHOW_AS_ABOUT (14) marks the read-only field; the phone\nasset lists it as an `about` entry. scripts/about_art.py cuts, packs,\nattaches and reads the card; the plan carries the decision and mockups.\nEngine drawing is phase 2.\n\nCo-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqNVTtJGCu3CXS2Kq8W
-->
