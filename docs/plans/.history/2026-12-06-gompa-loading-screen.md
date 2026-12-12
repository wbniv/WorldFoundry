| Date | Change |
|------|--------|
| [2026-12-11](https://github.com/wbniv/WorldFoundry/commit/8f9b41f42) | Docs: load time on Android, stored bundles, and the sweep of every flavor |
| [2026-12-11](https://github.com/wbniv/WorldFoundry/commit/75b43a8b3) | Yule Lads' Cove: loading screen art from the day concept |
| [2026-12-07](https://github.com/wbniv/WorldFoundry/commit/9c5c2ce77) | Track Apple loading verification builds |
| [2026-12-07](https://github.com/wbniv/WorldFoundry/commit/c9c786c59) | Add Apple per-level loading overlays |
| [2026-12-07](https://github.com/wbniv/WorldFoundry/commit/1ef6d7434) | Document Apple loading screen follow-up |
| [2026-12-07](https://github.com/wbniv/WorldFoundry/commit/781a2eba8) | Record loading screen device checks |
| [2026-12-07](https://github.com/wbniv/WorldFoundry/commit/1e08e3ec8) | Restore Android per-level loading screens |

<!--history-meta v1
8f9b41f42	author	Will Norris
8f9b41f42	added	2
8f9b41f42	deleted	0
8f9b41f42	files	1
8f9b41f42	body	- level-building.md: "Load time on Android: bundle compression and level\n  position" (mechanism, the stored-bundle rule and check script, how to\n  measure, what to do if an APK must stay compressed, a compact sweep).\n- level-design-troubleshooting.md: FAQ entry for a slow Android load.\n- Village HOWTO: "Load time and the pack" (growth model while deflated,\n  what A1 changes, the progress indicator barely moving, a check for a\n  new village), step 7 and a pitfall line.\n- Pack HOWTO "Loading screens", the Gompa loading-screen plan and the\n  2026-12-07 investigation: a pointer, with the 8.25 s in-count time\n  marked as an unverified hypothesis.\n- Yule Lads' Cove plan: A1 section with the full 62-level sweep.\n- load_seek_replay.py: --sweep over APKs and bundles, level names from\n  manifests, and a flag for levels over 2 s.\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPPT2SLYzteykNGTrK
75b43a8b3	author	Will Norris
75b43a8b3	added	2
75b43a8b3	deleted	0
75b43a8b3	files	1
75b43a8b3	body	Android shows loading/iceland_cuckoo_village.png from the moment the\nlevel is selected until its first frame is presented. The art is\nvillage-day.png resized to 1280x720 (2.04 MB, make_loading_screen.py);\nthe source is unchanged.\n\n- build.gradle.kts: copyClocksLoadingArt takes (source, asset) pairs in\n  clocksLoadingArt; Gompa's pair is unchanged.\n- check-screensaver-apk-assets.py reads those pairs and compares each\n  packaged image with its source; tests/test_loading_art.py requires\n  each image to decode at its recorded size and to name a roster\n  level, and guards the neutral screen for levels without art.\n- HOWTO "Loading screens": per-level mapping table and how to add one.\n- Plan: layout mocks at 1920x1080 and 1280x720, and the cast1 check\n  J-95888f8f6e8f (art drawn for level 18, presented after 11.7 s,\n  overlay captured on the TV). APK loadingart1-fb8ec85dc.\n\nCo-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPPT2SLYzteykNGTrK
9c5c2ce77	author	Will Norris
9c5c2ce77	added	2
9c5c2ce77	deleted	0
9c5c2ce77	files	1
c9c786c59	author	Will Norris
c9c786c59	added	3
c9c786c59	deleted	1
c9c786c59	files	1
1ef6d7434	author	Will Norris
1ef6d7434	added	6
1ef6d7434	deleted	0
1ef6d7434	files	1
781a2eba8	author	Will Norris
781a2eba8	added	4
781a2eba8	deleted	0
781a2eba8	files	1
1e08e3ec8	author	Will Norris
1e08e3ec8	added	240
1e08e3ec8	deleted	0
1e08e3ec8	files	1
-->
