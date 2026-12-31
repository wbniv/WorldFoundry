| Date | Change |
|------|--------|
| [2026-12-31](https://github.com/wbniv/WorldFoundry/commit/c8778e195) | Compile the level tools once per machine and share them between checkouts |
| [2026-12-29](https://github.com/wbniv/WorldFoundry/commit/5b071626d) | Android APKs are built in a container, and the release gate requires it |
| [2026-12-29](https://github.com/wbniv/WorldFoundry/commit/62dcbea60) | Web editor and JavaScript-only HOWTO build and run in containers |
| [2026-12-29](https://github.com/wbniv/WorldFoundry/commit/16e76af92) | Release gate: fix six size-report findings and check each on every release build |
| [2026-11-28](https://github.com/wbniv/WorldFoundry/commit/153ec22c9) | docs: CI is local now; Cuckoo Village Houses/Trees sliders; fl_walk; level verdicts |
| [2026-11-14](https://github.com/wbniv/WorldFoundry/commit/0c6761810) | docs: sweep living docs for stale claims |
| [2026-11-09](https://github.com/wbniv/WorldFoundry/commit/b49e88517) | CLAUDE.md: catalog the build/test containers and what each can run |
| [2026-06-13](https://github.com/wbniv/WorldFoundry/commit/3031c87f1) | docs(wf-edit/web): document the browser build + finalize plan as completed record |
| [2026-06-12](https://github.com/wbniv/WorldFoundry/commit/7223ff917) | fix(filesys): base-pivot templates; promote base-pivot to a WF convention |
| [2026-05-16](https://github.com/wbniv/WorldFoundry/commit/987e80fec) | feat(smb): add SMB W1-1 initial level port + fix window X-button close |
| [2026-04-30](https://github.com/wbniv/WorldFoundry/commit/b10d115fc) | chore: baseline standardization — hooks, CLAUDE.md, migrate prompts/ |

<!--history-meta v1
c8778e195	author	Will Norris
c8778e195	added	2
c8778e195	deleted	0
c8778e195	files	1
c8778e195	body	Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPvBDrRFhhj8ZVgcfm
5b071626d	author	Will Norris
5b071626d	added	4
5b071626d	deleted	2
5b071626d	files	1
5b071626d	body	docker/Dockerfile.android-build (wf-android-build:local) holds the pinned SDK,\nNDK 26.2.11394342, JDK 21 and the Android Rust targets. scripts/android-gradle.sh\nruns Gradle in it, with the Gradle cache in the volume wf-gradle-cache and the\nhost's debug keystore read-only, and every caller goes through it. Each release\nAPK carries assets/wf-build-stamp.json; the gate's container-build check fails an\nAPK that host Gradle built.\n\nRemoved: the Taskfile's JAVA_HOME search and ANDROID_HOME entries, and\nandroid-sdk-install as a build dependency. TODO.md: the three lines the deferral\nhook added with the plan are taken out again.\n\nCo-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqQagEPKbpXVLuM9GAx
62dcbea60	author	Will Norris
62dcbea60	added	2
62dcbea60	deleted	2
62dcbea60	files	1
62dcbea60	body	task build-web-edit now runs scripts/build-web-edit-container.sh in the Linux\ntest image (its Emscripten 6.0.0 and Rust 1.85.1), from build-docker/web-edit-tree\ninto build-web-edit/. The script applies the yrs emscripten patch itself, once,\nand builds the native levtree that pre-parses the demo level; levtree's Cargo\noutput moves out of the source tree (WF_LEVTREE_TARGET_DIR).\nscripts/web-edit/smoke.sh loads the page in headless Chromium, waits for the\neditor's own report of a live level and exports the level with Ctrl+S.\n\nThe JavaScript-only HOWTO re-links the Ninja tree task build-web leaves (the\nlink command comes from `ninja -t commands`), inside the same container. Its\ncheck moves from a host Python/Chrome script (verify.py) to verify.sh and\nverify.js in the Playwright container.\n\nRemoved, with nothing left that uses a host SDK: build-web-host, emsdk-manager,\nsetup-emsdk, dev-setup-web-edit. tests/forth_math_agreement.py --target wasm\ncompiles and runs in the same image as its pc target.\n\nCo-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqQagEPKbpXVLuM9GAx
16e76af92	author	Will Norris
16e76af92	added	3
16e76af92	deleted	1
16e76af92	files	1
16e76af92	body	The engine-size investigation (docs/investigations/2026-12-29-webassembly-engine-size.md,\nsection 6) found six defects in release builds. Each is fixed here and has a check in\nscripts/release-gate.py, which every release build task now runs on what it builds\n(task build-web, build-apk, the screensaver APK tasks) and which task release-gate runs\nend to end. A missing input fails; nothing skips.\n\n1. exports: the Android libraries exported what they should hide. libwf_game.so had\n   1,843 dynamic symbols (the Rust core joined the link after --exclude-libs was\n   written); libwf_dream.so, the screensaver library, never had the trim and exported\n   3,961. Both now link with a version script written from one allow-list\n   (scripts/android_exports.py); the gate also requires a Java_ function for every\n   native method the Java sources declare. arm64: 4,205,256 -> 3,332,624 and\n   4,724,816 -> 3,250,624 bytes.\n2. container-build: the linux-test image carries Emscripten 6.0.0 and the wasm target\n   for Rust 1.85.1; task build-web builds there (scripts/build-web-container.sh) and\n   stamps its output. The Rust core is built as a static library only (its cdylib does\n   not link for Emscripten with 1.85.1). task build-web-host keeps the host route for\n   the JavaScript-only HOWTO.\n3. no-self-tests: WF_SELF_TESTS is off for Android, web and iOS. It leaves out\n   memory/pooltest.cc and the Jolt start-up self-test; --memory-test there fails with\n   a named error.\n4. quiet-run: debug leftovers moved behind DBSTREAM; the five lines per slow frame are\n   one DBSTREAM1 line. 240 frames of Snowgoons in the browser print 17 lines, from\n   147 to 1,087.\n5. no-build-paths: -fmacro-prefix-map for C and C++, --remap-path-prefix for Rust.\n6. no-foreign-shader: each backend defines the shared shader files' type aliases\n   itself, so the GL build carries no Metal branch (it was 19 lines, not the "half"\n   the report claimed; the report is corrected). Old and new sources preprocess to\n   the same tokens on both backends.\n\nAlso: scripts/android-native-libs.sh (both libraries, both ABIs, no APK needed),\nscripts/apk-swap-native-libs.sh (new libraries into an existing APK, for device\nchecks), the gate's tests as a local CI step, and the size harness on the image's\ntoolchain instead of the host's.\n\nNot verified on a device: no device was free. The plan's Not verified list has the\ncommands; TODO.md carries the item.\n\nPlan: docs/plans/2026-12-29-release-gate.md\n\nCo-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqQagEPKbpXVLuM9GAx
153ec22c9	author	Will Norris
153ec22c9	added	1
153ec22c9	deleted	1
153ec22c9	files	1
153ec22c9	body	CLAUDE.md stack table drops GitHub Actions for the local CI timer. The\nCuckoo Village plan lists Houses and Trees (sliders, Cast1 check). The\nfilesystem-viz plan notes fl_walk and check-fl-scan. The unreachable-levels\nreview records Will's 2026-11-28 verdicts and flags its stale screenshots.\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqNTUqFTmHmqAtzA9X1
0c6761810	author	Will Norris
0c6761810	added	2
0c6761810	deleted	2
0c6761810	files	1
0c6761810	body	Fix facts the code at origin contradicts (Will, 2026-11-14: "sweep docs\nfor other stale items"):\n\n- scripting_stub.cc lives at engine/stubs/, not wftools/engine/stubs/ (4 docs)\n- zForth dictionary is 128 KB (ZF_DICT_SIZE=131072 since 310b1062)\n- write-actor-mailbox stays; drop the 'chopping block' line\n- Jolt collision mailboxes fixed in 6bb9a14a; MOBILITY_VEHICLE exists\n  since a3e02904 (troubleshooting + physics memory)\n- engine/stubs, engine/include and prep outputs are committed (dev-setup)\n- CLAUDE.md: no chargrab-rs crate; movement.cc comment is at :711\n- memory: Scheme .s level scripts gone, negate/abs and cross-actor\n  mailbox words exist, glossary at ~/docs, task md uses md-to-html.sh,\n  asset_browser.py moved to blender_asset_finder\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqR6tvK6k2yfENoAXy7
b49e88517	author	Will Norris
b49e88517	added	12
b49e88517	deleted	0
b49e88517	files	1
b49e88517	body	linux-test runs wf_game headless (Xvfb + llvmpipe); blender has no GL.\nNotes that linux-test is still on 24.04 while the host is 26.04.\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqR6tvK6k2yfENoAXy7
3031c87f1	author	Will Norris
3031c87f1	added	4
3031c87f1	deleted	0
3031c87f1	files	1
3031c87f1	body	- wf-edit-manual.md: new "Running in the browser (WASM/WebGL2)" section (toolchain\n  setup, build/serve tasks, query-string options, join-and-receive co-edit, web Save\n  semantics, headless CDP verification + the simultaneous-seed-race caveat); add a\n  browser row to the v1-scope table; amend the "Linux/X11 only" platform notes; add\n  WF_EDIT_AUTO_SELECT / WF_EDIT_CHAT_SEND to the headless-hooks table; link the plan.\n- 2026-06-12-wf-edit-in-the-browser.md: add an "Outcome (2026-06-13)" summary near the\n  top with the per-phase commit trail and open follow-ups.\n- CLAUDE.md: add build-wf-edit / build-wf-edit-fast / build-web-edit / serve-web-edit\n  to Key Commands.\n\nCo-Authored-By: Claude Opus 4.8 (1M context) <noreply@anthropic.com>
7223ff917	author	Will Norris
7223ff917	added	1
7223ff917	deleted	0
7223ff917	files	1
7223ff917	body	FSN towers/boxes sank through the floor: templates were centered on their\nlocal origin (Z ∈ [-1,+1]), and the scale mailboxes column-multiply about the\norigin (rendacto.cc:481-483), so each scaled box grew symmetrically — half\nbelow z=0. Re-author DirTemplate to local Z [0,2] and FileTemplate to [0,0.5]\n(base at the origin) so scale grows them upward from the floor.\n\nThis is the third time the same sinking bug has been fixed (Mario 2026-05-17,\nqbert Slick/Sam 2026-05-22, now filesys), so promote it from a physics-only\nfootnote to a general authoring rule:\n\n- docs/level-building.md: new "Mesh origin — base (lowest vertex) at local z=0"\n  section under Authoring conventions, with BOTH rationales (placement +\n  scale-about-origin); re-scope the physics-mobility rule #1 to reference it.\n- docs/level-design-troubleshooting.md: add the scale-pivot gotcha to the\n  X/Y/Z_SCALE mailbox note.\n- CLAUDE.md: one-line standard under Conventions.\n\nCo-Authored-By: Claude Opus 4.8 (1M context) <noreply@anthropic.com>
987e80fec	author	Will Norris
987e80fec	added	48
987e80fec	deleted	0
987e80fec	files	1
987e80fec	body	SMB W1-1: player Euler C=π/2 (not 0) so joystick RIGHT maps to +X (screen-right)\ninstead of -Y (toward camera); full movement and jump working. Includes Blender\nscript, compiled .lev/.lvl/.iff, and coordinate-system investigation doc.\n\nWindow close: clicking the title-bar X now closes the game immediately. Two bugs\nfixed: (1) RunGameScript's for(;;) outer loop never checked HALWindowCloseRequested()\nand restarted the level on exit; (2) no XDestroyWindow/XCloseDisplay was ever called\nso the window lingered until OS reclaimed the connection. Added HALCloseWindow() to\nmesa.cc, called from main.cc after RunGameScript() returns, with Display::~Display()\nguarded to skip PageFlip on an already-destroyed window. Android gets a no-op stub.\n\nAlso: coordinate system section in CLAUDE.md, troubleshooting guide entry for player\norientation, investigation doc with mermaid diagrams, mermaid support in md-to-pdf.sh.\n\nCo-Authored-By: Claude Sonnet 4.6 <noreply@anthropic.com>
b10d115fc	author	Will Norris
b10d115fc	added	33
b10d115fc	deleted	0
b10d115fc	files	1
b10d115fc	body	Co-Authored-By: Claude Sonnet 4.6 <noreply@anthropic.com>
-->
