| Date | Change |
|------|--------|
| [2026-12-29](https://github.com/wbniv/WorldFoundry/commit/62dcbea60) | Web editor and JavaScript-only HOWTO build and run in containers |
| [2026-12-29](https://github.com/wbniv/WorldFoundry/commit/16e76af92) | Release gate: fix six size-report findings and check each on every release build |
| [2026-12-19](https://github.com/wbniv/WorldFoundry/commit/05e58a02f) | web/README: update from the working tree |
| [2026-06-12](https://github.com/wbniv/WorldFoundry/commit/b1e605d15) | docs(web): plan + README reflect publish to /v2/play/ and fullscreen fix |
| [2026-06-12](https://github.com/wbniv/WorldFoundry/commit/06797647f) | fix(web): moon_site01 renders — pass its VRAM-override args from the shell |
| [2026-06-12](https://github.com/wbniv/WorldFoundry/commit/e5d53c083) | feat(web): deploy bundle + fix task build-web; record ASYNCIFY tax |

<!--history-meta v1
62dcbea60	author	Will Norris
62dcbea60	added	6
62dcbea60	deleted	1
62dcbea60	files	1
62dcbea60	body	task build-web-edit now runs scripts/build-web-edit-container.sh in the Linux\ntest image (its Emscripten 6.0.0 and Rust 1.85.1), from build-docker/web-edit-tree\ninto build-web-edit/. The script applies the yrs emscripten patch itself, once,\nand builds the native levtree that pre-parses the demo level; levtree's Cargo\noutput moves out of the source tree (WF_LEVTREE_TARGET_DIR).\nscripts/web-edit/smoke.sh loads the page in headless Chromium, waits for the\neditor's own report of a live level and exports the level with Ctrl+S.\n\nThe JavaScript-only HOWTO re-links the Ninja tree task build-web leaves (the\nlink command comes from `ninja -t commands`), inside the same container. Its\ncheck moves from a host Python/Chrome script (verify.py) to verify.sh and\nverify.js in the Playwright container.\n\nRemoved, with nothing left that uses a host SDK: build-web-host, emsdk-manager,\nsetup-emsdk, dev-setup-web-edit. tests/forth_math_agreement.py --target wasm\ncompiles and runs in the same image as its pc target.\n\nCo-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqQagEPKbpXVLuM9GAx
16e76af92	author	Will Norris
16e76af92	added	1
16e76af92	deleted	1
16e76af92	files	1
16e76af92	body	The engine-size investigation (docs/investigations/2026-12-29-webassembly-engine-size.md,\nsection 6) found six defects in release builds. Each is fixed here and has a check in\nscripts/release-gate.py, which every release build task now runs on what it builds\n(task build-web, build-apk, the screensaver APK tasks) and which task release-gate runs\nend to end. A missing input fails; nothing skips.\n\n1. exports: the Android libraries exported what they should hide. libwf_game.so had\n   1,843 dynamic symbols (the Rust core joined the link after --exclude-libs was\n   written); libwf_dream.so, the screensaver library, never had the trim and exported\n   3,961. Both now link with a version script written from one allow-list\n   (scripts/android_exports.py); the gate also requires a Java_ function for every\n   native method the Java sources declare. arm64: 4,205,256 -> 3,332,624 and\n   4,724,816 -> 3,250,624 bytes.\n2. container-build: the linux-test image carries Emscripten 6.0.0 and the wasm target\n   for Rust 1.85.1; task build-web builds there (scripts/build-web-container.sh) and\n   stamps its output. The Rust core is built as a static library only (its cdylib does\n   not link for Emscripten with 1.85.1). task build-web-host keeps the host route for\n   the JavaScript-only HOWTO.\n3. no-self-tests: WF_SELF_TESTS is off for Android, web and iOS. It leaves out\n   memory/pooltest.cc and the Jolt start-up self-test; --memory-test there fails with\n   a named error.\n4. quiet-run: debug leftovers moved behind DBSTREAM; the five lines per slow frame are\n   one DBSTREAM1 line. 240 frames of Snowgoons in the browser print 17 lines, from\n   147 to 1,087.\n5. no-build-paths: -fmacro-prefix-map for C and C++, --remap-path-prefix for Rust.\n6. no-foreign-shader: each backend defines the shared shader files' type aliases\n   itself, so the GL build carries no Metal branch (it was 19 lines, not the "half"\n   the report claimed; the report is corrected). Old and new sources preprocess to\n   the same tokens on both backends.\n\nAlso: scripts/android-native-libs.sh (both libraries, both ABIs, no APK needed),\nscripts/apk-swap-native-libs.sh (new libraries into an existing APK, for device\nchecks), the gate's tests as a local CI step, and the size harness on the image's\ntoolchain instead of the host's.\n\nNot verified on a device: no device was free. The plan's Not verified list has the\ncommands; TODO.md carries the item.\n\nPlan: docs/plans/2026-12-29-release-gate.md\n\nCo-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqQagEPKbpXVLuM9GAx
05e58a02f	author	Will Norris
05e58a02f	added	4
05e58a02f	deleted	0
05e58a02f	files	1
05e58a02f	body	Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqQ9uDjrg9ufGTdbTgg
b1e605d15	author	Will Norris
b1e605d15	added	18
b1e605d15	deleted	9
b1e605d15	files	1
b1e605d15	body	- Plan: Phase 6 marked done (P6.4 profiling measured; published to\n  worldfoundry.org/v2/play/ — committed there as d825379, live on next v* tag).\n  Added fullscreen-blank and task-build-web/status-bar fixes to the bug list.\n- README: Deploy section rewritten — the site is Astro on Cloudflare Workers\n  Static Assets (not Pages), embedded at /v2/play/ via an Astro page + iframe,\n  shipped by a v* tag. Publish recipe updated.\n\nCo-Authored-By: Claude Opus 4.8 (1M context) <noreply@anthropic.com>
06797647f	author	Will Norris
06797647f	added	10
06797647f	deleted	3
06797647f	files	1
06797647f	body	moon_site01's 1024² NAC terrain texture overflowed the default VRAM slot\n(texture.cc:74 RangeCheckExclusive: width 1024 vs slot 256), showing a black\nframe. NOT web-specific — native needs the same switches (task run-moon). The\nshell now carries a per-level arg map (LEVEL_ARGS) and passes moon's\n--vram-width=4096 --vram-height=2048 --vram-slot-width=1024 --vram-slot-height=1024\nthrough Module.arguments. Verified rendering in headless Chrome\n(screenshots/2026-06-12-web-moon-site01-render.png). Corrects the earlier\n"reproduces on native / data-specific assert" note in the plan.\n\nCo-Authored-By: Claude Opus 4.8 (1M context) <noreply@anthropic.com>
e5d53c083	author	Will Norris
e5d53c083	added	69
e5d53c083	deleted	0
e5d53c083	files	1
e5d53c083	body	- task build-web was broken: emsdk_env.sh has bashisms Task's POSIX shell\n  (mvdan/sh) can't source, so under errexit the build aborted before emcmake\n  ever ran (manual bash builds masked it). Run it through the system bash.\n- task bundle-web: stage build-web/ → dist/web/ (+ index.html) for Cloudflare\n  Pages; web/README.md documents build/run/embed/deploy. dist/ is gitignored.\n- P6.4 ASYNCIFY-tax: filled the investigation's v1 column from measurement —\n  wasm 3.11 MB / 982 KB gz, 3,995 instrumented functions. ASYNCIFY_ONLY/\n  IGNORE_INDIRECT narrowing is NOT viable (HALStart reaches RunGameScript via\n  PIGS function-pointer dispatch → an indirect frame is on the unwind stack),\n  which is the empirical case for the v2 inversion (Phase 7).\n\nCo-Authored-By: Claude Opus 4.8 (1M context) <noreply@anthropic.com>
-->
