| Date | Change |
|------|--------|
| [2026-12-17](https://github.com/wbniv/WorldFoundry/commit/bd5b0b458) | Docs: check plan statuses, TODO.md and long guides against the code |
| [2026-12-03](https://github.com/wbniv/WorldFoundry/commit/ea48d852f) | Advent: every texture is a live Level Settings checkbox, each with a plain twin |
| [2026-12-03](https://github.com/wbniv/WorldFoundry/commit/47800fdff) | Advent: plain stone fronts measured on cast1 at 47.6 fps; decision recorded |
| [2026-12-03](https://github.com/wbniv/WorldFoundry/commit/073a93270) | Advent: ADVENT_GROUND_PARTS knob; the textured stone fronts cost the most (30 fps alone) |
| [2026-12-03](https://github.com/wbniv/WorldFoundry/commit/cf8d34f42) | Advent: the textured ground costs about 15 fps on cast1; roofs and walls about 2 |
| [2026-12-03](https://github.com/wbniv/WorldFoundry/commit/f7f40bd13) | Advent: three runs each on cast1; the castle and foreground cost about 4 fps |
| [2026-12-03](https://github.com/wbniv/WorldFoundry/commit/7040a4352) | Advent: cast1 baseline profile (before castle and foreground), 43.5 fps vs 39.7 |
| [2026-12-03](https://github.com/wbniv/WorldFoundry/commit/52fa60fb9) | Advent: cast1 profile of the release build, 39.7 fps (below the earlier readings) |
| [2026-12-03](https://github.com/wbniv/WorldFoundry/commit/2fec4358a) | Advent plan: launch verified on the Pixel and the tablet |
| [2026-12-03](https://github.com/wbniv/WorldFoundry/commit/a828c5460) | Advent plan: release APK installed on cast1, the Pixel and the tablet |
| [2026-12-03](https://github.com/wbniv/WorldFoundry/commit/f43ea5341) | Advent: a real castle and a dressed foreground |
| [2026-12-03](https://github.com/wbniv/WorldFoundry/commit/2048c2be4) | Advent plan: 24 Buildings progress through 2026-12-03, plus concept art and handoff |
| [2026-12-02](https://github.com/wbniv/WorldFoundry/commit/f9fb82bef) | Advent: prototype generated chalet facade and FPS review |
| [2026-12-02](https://github.com/wbniv/WorldFoundry/commit/cb7b9fb5a) | Advent preview: add windows and launcher concept |
| [2026-12-02](https://github.com/wbniv/WorldFoundry/commit/3bd79f7cb) | Advent calendar: add initial models and winter sky |
| [2026-12-02](https://github.com/wbniv/WorldFoundry/commit/bcfdf4294) | Advent 24 Buildings: texture budget settled at 2048^2 (D13); park mipmaps and texture-copy work |
| [2026-12-02](https://github.com/wbniv/WorldFoundry/commit/ab58cea85) | Advent 24 Buildings: texture probe result (2048^2 holds 60 fps; 4096^2 halves it) |
| [2026-12-02](https://github.com/wbniv/WorldFoundry/commit/e2ac217f4) | Advent 24 Buildings: texture-budget probe (2048^2 on cast1 at 59.6 fps) |
| [2026-12-02](https://github.com/wbniv/WorldFoundry/commit/3dc8f0811) | Advent 24 Buildings: Phase 0 result (cast1 59.7 fps, findings, framing check) |
| [2026-12-02](https://github.com/wbniv/WorldFoundry/commit/bcc6bb3d6) | Advent 24 Buildings: Will accepted D1-D12; start Phase 0 |
| [2026-12-01](https://github.com/wbniv/WorldFoundry/commit/58b4a67e7) | Advent 24 Buildings mockups: castle hill as a ridge of low hills, not a dome |
| [2026-12-01](https://github.com/wbniv/WorldFoundry/commit/6587aac4a) | Plan the Advent calendar's 24 Buildings World Foundry level |

<!--history-meta v1
bd5b0b458	author	Will Norris
bd5b0b458	added	1
bd5b0b458	deleted	1
bd5b0b458	files	1
bd5b0b458	body	Reads the text rather than only links: 35 plan status lines, TODO.md items\n(7 done, 27 updated, 20 duplicate Inbox lines removed), the HOWTOs and the\nlonger guides, and six plan index rows.\n\nCo-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqMvLbCk1N6KgKCsoio
ea48d852f	author	Will Norris
ea48d852f	added	23
ea48d852f	deleted	0
ea48d852f	files	1
ea48d852f	body	Terrace snow, terrace stone (default off), river ice, bank snow, roofs, wood sides, plaster sides and the painted\nfacades are eight checkboxes in the Advent Calendar sheet. Each surface is built twice, textured and plain, and the\ndirector writes both visibility cells from the checkbox every frame, so each texture can be tried on the TV without a\nrebuild. The ADVENT_NO_SURFACES, ADVENT_SURFACE_MODE and ADVENT_GROUND_PARTS knobs are gone; ADVENT_LOOKS sets the\nstarting values of a review level (looks_build.sh).\n\ncast1, default settings: 47.3 and 47.4 fps (47.6 before), so the hidden twins cost about 0.3 fps. Desktop checks\n(capture set, key run, all-off and all-on review levels) pass. The settings holder's MovementClass stays 0 as\ncommitted; a fresh oas2oad build gives 56.\n\nCo-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPppk9jKe5BWyufKyH
47800fdff	author	Will Norris
47800fdff	added	4
47800fdff	deleted	0
47800fdff	files	1
47800fdff	body	Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPppk9jKe5BWyufKyH
073a93270	author	Will Norris
073a93270	added	16
073a93270	deleted	0
073a93270	files	1
073a93270	body	Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPppk9jKe5BWyufKyH
cf8d34f42	author	Will Norris
cf8d34f42	added	13
cf8d34f42	deleted	0
cf8d34f42	files	1
cf8d34f42	body	Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPppk9jKe5BWyufKyH
f7f40bd13	author	Will Norris
f7f40bd13	added	11
f7f40bd13	deleted	0
f7f40bd13	files	1
f7f40bd13	body	Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPppk9jKe5BWyufKyH
7040a4352	author	Will Norris
7040a4352	added	4
7040a4352	deleted	0
7040a4352	files	1
7040a4352	body	Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPppk9jKe5BWyufKyH
52fa60fb9	author	Will Norris
52fa60fb9	added	4
52fa60fb9	deleted	0
52fa60fb9	files	1
52fa60fb9	body	Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPppk9jKe5BWyufKyH
2fec4358a	author	Will Norris
2fec4358a	added	1
2fec4358a	deleted	1
2fec4358a	files	1
2fec4358a	body	Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPppk9jKe5BWyufKyH
a828c5460	author	Will Norris
a828c5460	added	4
a828c5460	deleted	0
a828c5460	files	1
a828c5460	body	Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPppk9jKe5BWyufKyH
f43ea5341	author	Will Norris
f43ea5341	added	4
f43ea5341	deleted	0
f43ea5341	files	1
f43ea5341	body	The back-terrace castle is crenellated walls round a gate, four slate-coned towers, a\nkeep with a gable roof, lit windows and banners. The near bank, flat white at the foot\nof the wide shot, takes the existing terrace snow texture and gains a packed path from\nthe bridge, lanterns, firs, low drifts and a snowman. No new texture; the capture set\npasses. Geo.cylinder now accepts the same keyword options as the other primitives.\nOpen plaques are left as they are (Will, 2026-12-03).\n\nCo-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPppk9jKe5BWyufKyH
2048c2be4	author	Will Norris
2048c2be4	added	16
2048c2be4	deleted	0
2048c2be4	files	1
2048c2be4	body	The plan's Phase 1 first pass, chalet trial, camera review and 2 December progress\nnotes, and the 2026-12-03 desktop recheck (stale container engine aborted every level\nat "Missing editable descriptors for actor 152"; rebuilt, capture set PASS, three\nvisual faults still open). Also the earlier Advent concept images and the Kanamara\nMatsuri handoff left untracked.\n\nCo-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPppk9jKe5BWyufKyH
f9fb82bef	author	Will Norris
f9fb82bef	added	8
f9fb82bef	deleted	0
f9fb82bef	files	1
cb7b9fb5a	author	Will Norris
cb7b9fb5a	added	7
cb7b9fb5a	deleted	1
cb7b9fb5a	files	1
3bd79f7cb	author	Will Norris
3bd79f7cb	added	4
3bd79f7cb	deleted	0
3bd79f7cb	files	1
bcfdf4294	author	Will Norris
bcfdf4294	added	3
bcfdf4294	deleted	3
bcfdf4294	files	1
bcfdf4294	body	Will: "no to both ... not now, anyway". The level takes one 2048^2 room page\nplus the 1024^2 perm page with 'SLOT' 1 (holds 60 fps on cast1); no engine\nchanges. Opt-in mipmaps and the engine texture-copy investigation move to\nParked with his words, tiers kept.\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPppk9jKe5BWyufKyH
ab58cea85	author	Will Norris
ab58cea85	added	10
ab58cea85	deleted	4
ab58cea85	files	1
ab58cea85	body	Correct the memory explanation after Will asked why texture memory comes out of\nthe heap: it only passes through it. LoadRoomSlot reads a whole room chunk into\na temporary heap buffer and AssetSlot sends the texture page from there to its\nvideo slot; the ROOM block never holds it. The 4096^2 failures were the probe's\nown: a ROOM block sized for the texture, tripled by the default three room\nslots. With 'SLOT' 1 and the stock 12 MB ROOM block, 4096^2 loads on the desktop\nand cast1. In a held wide shot cast1 runs 2048^2 at 59.5 fps (J‑e5fd455e4f18)\nand 4096^2 at 30.0 (J‑2acad24c660a): the engine samples without mipmaps.\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPppk9jKe5BWyufKyH
e2ac217f4	author	Will Norris
e2ac217f4	added	16
e2ac217f4	deleted	0
e2ac217f4	files	1
e2ac217f4	body	Will: the budget is "as big as can handle" (D13). probe_build.sh N builds the\ngrey-box Dream with one N x N test card into its own level; device_test_apk.sh\nprobeN adds the matching wf_args.txt slot sizes; check-advent-24-buildings.py\n--probe N captures it. A 2048^2 room page renders on the desktop and runs on\ncast1 at a median 59.6 fps (PSS 105 MB, J‑e2d6af048d1f). 4096^2 cannot load:\nthe engine's level heap is a fixed 64 MB on Android (cbHalLmalloc) and a room\npage costs about 8 bytes of it per texel. scripts/level-build.sh forwards\nADVENT_* generator knobs into the Blender container.\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPppk9jKe5BWyufKyH
3dc8f0811	author	Will Norris
3dc8f0811	added	26
3dc8f0811	deleted	2
3dc8f0811	files	1
3dc8f0811	body	Record the Phase 0 result in the plan: self-test, VM and desktop engine checks\npass; the grey-box Dream runs at a median 59.7 fps on cast1 (J‑dccd5a64fcf1).\nFindings: the engine's 60-degree vertical view and the camera it led to; Select\non short-press release (holding OK opens the settings form); the remote reaches\na level only in menu mode; the stock texture budget is 2 x 1024^2 (open\nquestion for Will); the black background; small back-row numerals. Adds the\nwide-shot framing check to the self-test, the level README, and the throwaway\ndevice APK script (package renamed to org.worldfoundry.adventspk).\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPppk9jKe5BWyufKyH
bcc6bb3d6	author	Will Norris
bcc6bb3d6	added	2
bcc6bb3d6	deleted	2
bcc6bb3d6	files	1
bcc6bb3d6	body	Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPppk9jKe5BWyufKyH
58b4a67e7	author	Will Norris
58b4a67e7	added	1
58b4a67e7	deleted	1
58b4a67e7	files	1
58b4a67e7	body	Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPppk9jKe5BWyufKyH
6587aac4a	author	Will Norris
6587aac4a	added	269
6587aac4a	deleted	0
6587aac4a	files	1
6587aac4a	body	First Advent style as a WF level: three terraces of 24 solid buildings,\nhinged numbered plaques revealing the shared 24 surprises, an elevated\nthree-quarter camera that drifts and arcs into close-ups, app and Dream\nlevels, December-only from WALL_DAY, landscape only. Claude models;\nCodex makes the texture maps. Live 3D mockups (inline canvas renderer)\nshow the camera motion and that the buildings read as 3D.\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPppk9jKe5BWyufKyH
-->
