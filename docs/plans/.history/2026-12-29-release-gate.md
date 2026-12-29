| Date | Change |
|------|--------|
| [2026-12-29](https://github.com/wbniv/WorldFoundry/commit/696643d83) | Android container build: integration check, TODO, plan index |
| [2026-12-29](https://github.com/wbniv/WorldFoundry/commit/d0969b164) | Web editor in the container: the record, repeated in a second worktree |
| [2026-12-29](https://github.com/wbniv/WorldFoundry/commit/1a9f52883) | Release gate in Gradle: the record, and a failing APK leaves its path |
| [2026-12-29](https://github.com/wbniv/WorldFoundry/commit/2f78a6989) | Release gate plan: name the commits in the checklist |
| [2026-12-29](https://github.com/wbniv/WorldFoundry/commit/16e76af92) | Release gate: fix six size-report findings and check each on every release build |

<!--history-meta v1
696643d83	author	Will Norris
696643d83	added	2
696643d83	deleted	2
696643d83	files	1
696643d83	body	The four commits of the container build are on 2026-new-level, over the gate's\n--set-aside option and the web editor's move into the container. Repeated in a second\nworktree: an APK host Gradle built earlier fails the new container-build check; host\nGradle itself is refused (stamp says container: false, build fails, APK set aside); the\ncontainer build over the same host-built trees passes 9 of 9, with the certificate of\nthe installed apps and the same library hashes as the agent's builds at another path.\n48 tests pass in the container.\n\nTODO.md: the item is in Done; four follow-ups (Clocks end to end in the container, the\nsigning certificate in the gate, the two APKs made without Gradle, byte-identical APK\nfiles); the device item names the container route. The plan index has the row, and the\nrelease-gate plan's out-of-scope line points here.\n\nCo-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqQagEPKbpXVLuM9GAx
d0969b164	author	Will Norris
d0969b164	added	110
d0969b164	deleted	1
d0969b164	files	1
d0969b164	body	The plan gains a follow-up section for the web editor and the JavaScript-only HOWTO:\nwhat moved into the container, what the agent found broken first (the editor had not\ncompiled or linked since c50ef618f and 33968b58e), and the builds repeated here: task\nbuild-web-edit (4,429,432 bytes of wasm), its browser check (38 actors, no page errors),\nthe HOWTO's build and check as written, task build-web through the gate, and the tests\n(45 passed, 3 older skips).\n\nThe HOWTO serves on port 8087: 8080 is taken on the lab machine by the container\nengine's own process.\n\nTODO.md: the item is in Done; three sub-items it left (the native editor's Rust link,\nthe levtree library's missing dependency, the website player's older bundle).\n\nCo-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqQagEPKbpXVLuM9GAx
1a9f52883	author	Will Norris
1a9f52883	added	244
1a9f52883	deleted	2
1a9f52883	files	1
1a9f52883	body	The plan gains a follow-up section with the real Gradle builds: 14 gate tasks, one per\nrelease variant; the gate on every route (assemble, install, package named directly, an\nup-to-date rerun); a cathedral screensaver APK and a qbert game APK assembled by Gradle\nwith 16 of 16 checks passing; a build that breaks before packaging not reaching the gate;\nand a planted build path failing the build.\n\nThat last run showed a hole: the failed build left the defective APK at the path an\ninstall job takes. release-gate.py binary --set-aside renames a failing artifact to\n<name>.failed-release-gate (a later pass removes the copy), and Gradle uses it.\n\nTODO.md: the item is in Done; the screensaver asset check from Gradle is its own item;\nthe libwf_dream.so link-flags item no longer claims it lacks --gc-sections (the NDK\ntoolchain file adds it); two items are marked in progress with their agents.\n\nCo-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqQagEPKbpXVLuM9GAx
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
