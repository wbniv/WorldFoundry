| Date | Change |
|------|--------|
| [2026-12-29](https://github.com/wbniv/WorldFoundry/commit/2f78a6989) | Release gate plan: name the commits in the checklist |
| [2026-12-29](https://github.com/wbniv/WorldFoundry/commit/16e76af92) | Release gate: fix six size-report findings and check each on every release build |

<!--history-meta v1
2f78a6989	author	Will Norris
2f78a6989	added	1
2f78a6989	deleted	1
2f78a6989	files	1
2f78a6989	body	Co-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqQagEPKbpXVLuM9GAx
16e76af92	author	Will Norris
16e76af92	added	379
16e76af92	deleted	0
16e76af92	files	1
16e76af92	body	The engine-size investigation (docs/investigations/2026-12-29-webassembly-engine-size.md,\nsection 6) found six defects in release builds. Each is fixed here and has a check in\nscripts/release-gate.py, which every release build task now runs on what it builds\n(task build-web, build-apk, the screensaver APK tasks) and which task release-gate runs\nend to end. A missing input fails; nothing skips.\n\n1. exports: the Android libraries exported what they should hide. libwf_game.so had\n   1,843 dynamic symbols (the Rust core joined the link after --exclude-libs was\n   written); libwf_dream.so, the screensaver library, never had the trim and exported\n   3,961. Both now link with a version script written from one allow-list\n   (scripts/android_exports.py); the gate also requires a Java_ function for every\n   native method the Java sources declare. arm64: 4,205,256 -> 3,332,624 and\n   4,724,816 -> 3,250,624 bytes.\n2. container-build: the linux-test image carries Emscripten 6.0.0 and the wasm target\n   for Rust 1.85.1; task build-web builds there (scripts/build-web-container.sh) and\n   stamps its output. The Rust core is built as a static library only (its cdylib does\n   not link for Emscripten with 1.85.1). task build-web-host keeps the host route for\n   the JavaScript-only HOWTO.\n3. no-self-tests: WF_SELF_TESTS is off for Android, web and iOS. It leaves out\n   memory/pooltest.cc and the Jolt start-up self-test; --memory-test there fails with\n   a named error.\n4. quiet-run: debug leftovers moved behind DBSTREAM; the five lines per slow frame are\n   one DBSTREAM1 line. 240 frames of Snowgoons in the browser print 17 lines, from\n   147 to 1,087.\n5. no-build-paths: -fmacro-prefix-map for C and C++, --remap-path-prefix for Rust.\n6. no-foreign-shader: each backend defines the shared shader files' type aliases\n   itself, so the GL build carries no Metal branch (it was 19 lines, not the "half"\n   the report claimed; the report is corrected). Old and new sources preprocess to\n   the same tokens on both backends.\n\nAlso: scripts/android-native-libs.sh (both libraries, both ABIs, no APK needed),\nscripts/apk-swap-native-libs.sh (new libraries into an existing APK, for device\nchecks), the gate's tests as a local CI step, and the size harness on the image's\ntoolchain instead of the host's.\n\nNot verified on a device: no device was free. The plan's Not verified list has the\ncommands; TODO.md carries the item.\n\nPlan: docs/plans/2026-12-29-release-gate.md\n\nCo-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqQagEPKbpXVLuM9GAx
-->
