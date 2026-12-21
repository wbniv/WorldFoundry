| Date | Change |
|------|--------|
| [2026-11-14](https://github.com/wbniv/WorldFoundry/commit/63aeb0a67) | UI font: close the item; the fixed-pitch FPS counter is the intended end state |
| [2026-11-13](https://github.com/wbniv/WorldFoundry/commit/0532c59be) | UI font step 8: last three device checks PASS on both casts |
| [2026-10-25](https://github.com/wbniv/WorldFoundry/commit/5aa92f1d6) | docs: fixed-pitch FPS counter built, tests and desktop before/after |
| [2026-10-25](https://github.com/wbniv/WorldFoundry/commit/1f0d63e12) | docs: correct the old font's advance claim (digits equal, other characters vary) |
| [2026-10-25](https://github.com/wbniv/WorldFoundry/commit/c3eed5757) | docs: fixed-width decisions for the FPS counter and classic-game HUD text |
| [2026-10-25](https://github.com/wbniv/WorldFoundry/commit/31af9c8b4) | docs: scope the fixed-width HUD requirement (display.cc HUD is designer-build only) |
| [2026-10-25](https://github.com/wbniv/WorldFoundry/commit/347cc2776) | docs: classic games keep a fixed-width HUD font (open requirement for the UI font work) |
| [2026-10-25](https://github.com/wbniv/WorldFoundry/commit/a8f4f9b15) | docs: UI font step 8 on both casts with the refreshed builds (14 of 16 checks) |
| [2026-10-17](https://github.com/wbniv/WorldFoundry/commit/80acb882d) | UI font step 8: second round stopped before installs; device inspections |
| [2026-10-17](https://github.com/wbniv/WorldFoundry/commit/61e4504a7) | UI font plan: step 8 is not complete until Cast2 and every app run |
| [2026-10-17](https://github.com/wbniv/WorldFoundry/commit/228b9cd43) | UI font Phase 3: Chromecast 1 verification; settings row counter moved |
| [2026-10-17](https://github.com/wbniv/WorldFoundry/commit/f5ea4849c) | UI font plan: implementation notes and verification 1-10 |
| [2026-10-17](https://github.com/wbniv/WorldFoundry/commit/20c9e0804) | UI font plan: F2-F6 approved |
| [2026-10-17](https://github.com/wbniv/WorldFoundry/commit/65adad34d) | Plan: Atkinson replaces stb_easy_font everywhere, and stb_easy_font is deleted |
| [2026-10-17](https://github.com/wbniv/WorldFoundry/commit/6bc62d469) | Plan: the settings editor in Atkinson Hyperlegible Next, as finding-your-way |

<!--history-meta v1
63aeb0a67	author	Will Norris
63aeb0a67	added	2
63aeb0a67	deleted	1
63aeb0a67	files	1
63aeb0a67	body	Will, 2026-11-14: classic games' HUD state is intended. Also mark the\nQ*bert Blender pipeline repair as in progress.\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqR6tvK6k2yfENoAXy7
0532c59be	author	Will Norris
0532c59be	added	54
0532c59be	deleted	0
0532c59be	files	1
0532c59be	body	Cast2 baseline-picker (J-f05dab47872d, 12/12 on 5b47e27b) and Q*bert\npoke-resume with the zForth-fixed 3b33384c build on cast1\n(J-039fff98daaf) and cast2 (J-80fd6c7f8ad5) complete step 8, 16 of 16.\nJ-a48af2bde6a6 briefly installed the older baseline eebab09d over\n5b47e27b on cast2; J-f05dab47872d restored it. The TODO no longer lists\nstep 9 as left (its PASS was already recorded); only the fixed-width\nHUD requirement remains. Stale agent stamp removed.\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqR6tvK6k2yfENoAXy7
5aa92f1d6	author	Will Norris
5aa92f1d6	added	90
5aa92f1d6	deleted	0
5aa92f1d6	files	1
5aa92f1d6	body	Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01PkFSbo6jcue9Gfyb6U9HVs
1f0d63e12	author	Will Norris
1f0d63e12	added	1
1f0d63e12	deleted	1
1f0d63e12	files	1
1f0d63e12	body	Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01PkFSbo6jcue9Gfyb6U9HVs
c3eed5757	author	Will Norris
c3eed5757	added	2
c3eed5757	deleted	1
c3eed5757	files	1
c3eed5757	body	Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01PkFSbo6jcue9Gfyb6U9HVs
31af9c8b4	author	Will Norris
31af9c8b4	added	8
31af9c8b4	deleted	0
31af9c8b4	files	1
31af9c8b4	body	Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01PkFSbo6jcue9Gfyb6U9HVs
347cc2776	author	Will Norris
347cc2776	added	7
347cc2776	deleted	1
347cc2776	files	1
347cc2776	body	Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01PkFSbo6jcue9Gfyb6U9HVs
a8f4f9b15	author	Will Norris
a8f4f9b15	added	15
a8f4f9b15	deleted	0
a8f4f9b15	files	1
a8f4f9b15	body	Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01PkFSbo6jcue9Gfyb6U9HVs
80acb882d	author	Will Norris
80acb882d	added	24
80acb882d	deleted	0
80acb882d	files	1
80acb882d	body	Cast2 and the other apps cannot run without breaking the exact-restore rule:\nmenu-back covers aquarium only, the new APKs are versionCode 7 over installed\n5s, Cast2 lacks smb/snowgoons/qbert and the coordinator cannot uninstall or\ndowngrade. Read-only inspections of both devices are recorded.\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01T3gB59hNsFhWnCTTKHc1yk
61e4504a7	author	Will Norris
61e4504a7	added	1
61e4504a7	deleted	1
61e4504a7	files	1
61e4504a7	body	Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01T3gB59hNsFhWnCTTKHc1yk
228b9cd43	author	Will Norris
228b9cd43	added	72
228b9cd43	deleted	11
228b9cd43	files	1
228b9cd43	body	Verification 8 and 9 of docs/plans/2026-10-17-settings-editor-font.md, on Cast1:\nmenu-back (aquarium, all eight tanks), baseline-settings 21/21, baseline-picker 12/12\nand aquarium-seahorses 13/13 pass with armeabi-v7a UI-font APKs; the previous apps\nare restored and their hashes verified (aquarium 3d796c77, baseline 72a39130).\nFrame times, APK and cd.iff sizes are recorded; the surface is 1920x1080, so the\natlas is 1:1 and nearest sampling shows no artifacts there. The macOS Codemagic\nresult is noted.\n\nThe device showed the form's row counter (1 / 7) overlapping the help line in\nRegular 28; it now sits right-aligned above the rows. Evidence is in\ndocs/diagnostics/ui-font/cast1/.\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01T3gB59hNsFhWnCTTKHc1yk
f5ea4849c	author	Will Norris
f5ea4849c	added	180
f5ea4849c	deleted	3
f5ea4849c	files	1
f5ea4849c	body	Steps 1-7 and 10 pass (7 with two noted gaps); 8 and 9 are not done: the disk\nfilled during the APK build and Cast1 needs an administrator re-add.\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01T3gB59hNsFhWnCTTKHc1yk
20c9e0804	author	Will Norris
20c9e0804	added	6
20c9e0804	deleted	11
20c9e0804	files	1
20c9e0804	body	Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01T3gB59hNsFhWnCTTKHc1yk
65adad34d	author	Will Norris
65adad34d	added	91
65adad34d	deleted	53
65adad34d	files	1
65adad34d	body	Will widened the scope: the new font replaces the old one entirely and is\nused on the fishtank menu and every other place stb_easy_font draws (eight\nfiles). Seven variants (1024x2048 atlas), a missing atlas stops start-up,\nand a third mockup page compares the fishtank menu and the HUD strip with\ntheir Cast1 captures.\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01T3gB59hNsFhWnCTTKHc1yk
6bc62d469	author	Will Norris
6bc62d469	added	128
6bc62d469	deleted	0
6bc62d469	files	1
6bc62d469	body	One shared WFGA atlas baked at build time (both pinned OFL weights, 198\ncode points, 4 variants, 1024x1024), shipped in every cd.iff and drawn\nthrough the existing bitmaptext/DrawGlyphs path, with an stb_easy_font\nfallback. Mockups compare Cast1 captures with the same layout in\nAtkinson; TODO [T3] waits on F2-F5.\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01T3gB59hNsFhWnCTTKHc1yk
-->
