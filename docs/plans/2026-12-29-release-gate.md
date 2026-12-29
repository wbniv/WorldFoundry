# Release gate: fix six findings of the engine-size investigation and keep them fixed

## Context

The [WebAssembly engine size investigation](../investigations/2026-12-29-webassembly-engine-size.md) (section 6) recorded six defects in release builds that are not about size alone. Will, 2026‑12‑29: "fix these AND turn into release gate checks".

What is true today, measured on commit `dad2a9ab2`:

| # | Finding | Evidence |
|---|---|---|
| 1 | The Android library exports Rust symbols | `libwf_game.so` in the 2026‑12‑26 condo APK has 1,843 defined dynamic symbols; the list in `tests/test_android_size_trim.py` has 27. `libwf_attr_edit.a` is not in `--exclude-libs`. The test that pins the list skips when no APK is built, so nobody saw it fail. |
| 2 | The web build cannot run in a container | `task build-web` sources the host's `engine/vendor/emsdk-6.0.0` and uses the host's Rust; the `linux-test` image has neither Emscripten nor the `wasm32-unknown-emscripten` target. |
| 3 | A self-test ships in release | `memory/pooltest.cc` (`--memory-test`) is linked into every `wf_game`; so is the Jolt start-up self-test (`RunSelftest`), which runs on every launch. |
| 4 | The release build prints | 240 frames of Snowgoons in the browser: 147 console lines on an idle machine, up to 1,200 on a loaded one. Five lines per slow frame come from `gfx/gl/display.cc` ("delta too large"); the rest are start-up leftovers (`[Actor] idx=`, `material: texture=`, `jolt: Factory`, …). |
| 5 | Build paths are in the binary | 7 strings under `/src/` (six `__FILE__`s and one Rust source path). |
| 6 | The GL shader carries Metal branches | `gfx/watercolor.inc` and `gfx/underwater.inc` are shared by both backends and choose their types with `#ifdef __METAL_VERSION__`. The report called this the shader's "Metal half"; it is 19 lines, about 0.3 KB of 22.7 KB. The report is corrected in this change. |

The common cause of 1 is the one worth designing against: a check that exists but only runs when someone remembers, and passes by skipping.

## Approach

One checker, `scripts/release-gate.py`, holds one check per finding. It runs in two places:

- **Inside every task that makes a release artifact** (`build-web`, `build-apk`, the five screensaver APK tasks). The task fails when a check fails, so a release artifact that breaks a check cannot come out of a `task`.
- **`task release-gate`** (`scripts/release-gate.sh`), which builds the web engine in the container, runs it in headless Chromium, builds both Android libraries with the NDK (`scripts/android-native-libs.sh`, ten minutes, no level assets needed), checks any APK named on the command line, and prints one table. A missing input is a failure, never a skip.

`tests/test_release_gate.py` proves each check fails on a planted defect and passes on a clean input, and pins the wiring (every release task calls the gate). It has no skips, so the local CI can run it.

The fixes, one per finding:

1. **Exports.** Both Android libraries link with a version script written from one allow-list, [`scripts/android_exports.py`](../../scripts/android_exports.py): the linker hides every symbol the list does not name, whatever archive joins the link later. The list is what the sources mark (`WF_ANDROID_EXPORT`, JNI functions); the gate also requires what Android looks up by name (`ANativeActivity_onCreate`, and one `Java_…` function for every `native` method in the Java sources). `libwf_attr_edit.a` also joins `--exclude-libs`, as first planned. Found while fixing: `libwf_dream.so`, the screensaver library, never had the trim at all and exported 3,961 symbols, so the script went on both libraries from the start instead of being the fallback this plan first described. `tests/test_android_size_trim.py` reads the same list.
2. **Container.** `docker/Dockerfile.linux-test` gains two late layers: the wasm target for the pinned Rust 1.85.1, and Emscripten 6.0.0 installed by the emsdk manager at the commit the Taskfile already pins. `task build-web` becomes `scripts/in-linux-container.sh scripts/build-web-container.sh`: the CMake tree is `build-docker/web-tree`, the four files to serve go to `build-web/` with `wf-build-stamp.json` (image, compiler versions, the wasm's SHA‑256), and the gate requires the stamp to name the file. `scripts/wasm-size/run.sh` stops mounting the host's SDK and Rust. The old host build stays as `task build-web-host`, because [the JavaScript-only HOWTO](../howto/wf-game-without-webassembly.md) re-links from a host tree.
3. **Self-tests.** `option(WF_SELF_TESTS)`: on for desktop builds, where ctest and `tests/check_engine_lifetimes.py` run `--memory-test`; off for Android, Emscripten and iOS. Off leaves out `memory/pooltest.cc` and the Jolt start-up self-test; `--memory-test` then stops with a named error and a non-zero exit, so a caller cannot take a missing test for a passing one.
4. **Output.** Leftover debug prints move behind `DBSTREAM` (compiled out of Release) or go; the per-frame timing dump is one `DBSTREAM1` line. Lines other tools read stay (`VIEW authored=`, `UI_FONT`, `Level::Level: leveldata=`, the varying count). The gate's rule: every line a release run prints matches an allow-list entry that names its reader or reason, and nothing prints after frame 60.
5. **Paths.** `-fmacro-prefix-map=<source dir>/=` on every C and C++ target, and `--remap-path-prefix` for the Rust core. `__FILE__` becomes `wfsource/source/…` in every configuration. Rejected: `-ffile-prefix-map`, which also rewrites debug info and would make gdb in the dev build need a path substitution.
6. **Shader.** Each backend defines the type aliases (`WC2`, `UW3`, …) in its own source just before the include; the shared files keep only the common body. No build step. Rejected: preprocessing at build time, which would break the harnesses that compile `backend_modern.cc` without CMake, for the same bytes.

Critical files: `CMakeLists.txt`, `docker/Dockerfile.linux-test`, `Taskfile.yml`, `scripts/release-gate.py`, `scripts/release-gate.sh`, `scripts/build-web-container.sh`, `scripts/android_exports.py`, `scripts/wasm-size/smoke.js`, `wfsource/source/gfx/{watercolor,underwater}.inc`, `wfsource/source/gfx/glpipeline/backend_modern.cc`, `wfsource/source/gfx/metal/backend_metal.mm`, `wfsource/source/game/main.cc`, `engine/stubs/physics_jolt.cc`, and the print sites (`game/actor.cc`, `gfx/material.cc`, `gfx/pixelmap.cc`, `gfx/gl/display.cc`, `movement/movementmanager.cc`, `engine/stubs/scripting_zforth.cc`).

## Diagrams

Where the gate runs, and what each run needs:

```mermaid
flowchart TD
    subgraph tasks["Release build tasks"]
        BW["task build-web<br/>(linux-test container)"]
        BA["task build-apk and<br/>build-*-apk (Gradle)"]
    end
    BW --> WASM["build-web/wf_game.wasm<br/>wf-build-stamp.json"]
    BA --> APK["release APKs"]
    WASM --> BIN["release-gate.py binary"]
    APK --> BIN
    BIN -->|a check fails| STOP["task fails:<br/>no artifact to ship"]
    BIN -->|all pass| OK["artifact stands"]

    RG["task release-gate"] --> BW
    RG --> NDK["android-native-libs.sh<br/>(NDK, both ABIs)"]
    NDK --> LIBS["libwf_game.so, libwf_dream.so"]
    LIBS --> BIN
    RG --> SMOKE["headless Chromium<br/>240 frames (Playwright container)"]
    WASM --> SMOKE
    SMOKE --> LOG["console log with frame numbers"]
    LOG --> OUT["release-gate.py output"]
    RG --> APK
    BIN --> TABLE["one table: PASS or FAIL per check"]
    OUT --> TABLE
```

Which check guards which finding:

```mermaid
flowchart LR
    F1["1 Rust exports"] --> C1["exports: dynamic symbols<br/>equal the allowed set"]
    F2["2 host-built web engine"] --> C2["container-build: stamp present<br/>and written in the image"]
    F3["3 self-tests in release"] --> C3["no-self-tests: no string of<br/>pooltest.cc or the Jolt self-test"]
    F4["4 release prints"] --> C4["quiet-run: allow-list,<br/>nothing after frame 60"]
    F5["5 build paths"] --> C5["no-build-paths: no absolute<br/>source path outside the toolchain's"]
    F6["6 Metal in GL shader"] --> C6["no-foreign-shader: no Metal<br/>token in a GL binary"]
```

## Mockups

The gate's only visible surface is its table on the terminal: all passing, one failing, and an input that is missing.

[![Release gate output: pass, fail, missing input](2026-12-29-release-gate/gate-output.png)](2026-12-29-release-gate/gate-output.html)

Three states of the same table. A failure names the check, the artifact and the first offending items; a missing input reads FAIL with what to build. [Open the mockup](2026-12-29-release-gate/gate-output.html).

### Design review

By the [Alan Cooper design filter](../../../docs/howtos/alan-cooper-design-filter.md), scaled to a command with one table.

- **Scope and baseline:** the output of `task release-gate` and of the gate step inside a build task, in a terminal. Baseline: no gate; `pytest tests/test_android_size_trim.py` printed `7 passed, 2 skipped` while the defect was live.
- **Primary profile and goal:** Will, or an agent working for him, about to ship a build. Goal: know in one look whether this artifact may ship, and if not, what to fix. Evidence: finding 1 went unseen for weeks behind a skip. Assumption: the reader does not open log files unless a line tells them to.
- **Scenarios:** (a) everything passes; (b) one check fails on one APK of several; (c) an APK was never built; (d) the browser run crashes before frame 240.
- **Findings:** a skip that reads as success → the defect ships → a missing input is FAIL with the command that builds it (blocks the goal). A failure that only says "FAIL" → a second run to find out why → each failure prints up to five offending items and the path of the full list (substantial friction). Colour as the only signal → unreadable in a log file → the words PASS and FAIL carry it, colour is extra (polish).
- **Proposed framework:** the mockup above. One row per check and artifact, verdict first; a final line with the count and the exit status. No prompts, no state to restore: the gate only reads.
- **Acceptance:** verification steps 6 to 8 below show the three states on real artifacts.
- **Disposition:** resolved as designed. Remaining: the gate does not build APKs itself (see Out of scope).

## Out of scope

- Giving `libwf_dream.so` the release link flags `libwf_game.so` has (`--gc-sections`, `--icf=safe`). It has none; that is a size and speed change that needs a device.
- ~~Running the gate from Gradle. Typing `./gradlew assembleClocksRelease` skips it.~~ Done the same day: see [Follow-up: the gate inside Gradle](#follow-up-the-gate-inside-gradle).
- ~~Building the Android APKs in a container. They are built by Gradle on the host today; the gate checks the APKs but does not make them reproducible.~~ Done the same day: [Android APK builds in a container](2026-12-29-android-apk-container-build.md). The gate's `container-build` check now applies to release APKs too.
- ~~Containerising `task build-web-edit` (the browser editor). The image now has what it needs; the task still uses the host's SDK. The same goes for the JavaScript-only HOWTO and its `task build-web-host`.~~ Done the same day: see [Follow-up: the web editor and the JavaScript-only HOWTO in the container](#follow-up-the-web-editor-and-the-javascript-only-howto-in-the-container).
- A desktop (Linux, macOS) release gate. The desktop engine bakes the source path of the UI font on purpose, so the path check does not apply to it as written.
- The iOS build: `no-foreign-shader` has no Metal-side counterpart (GL tokens in a Metal binary) until an iOS artifact is at hand to test it on.
- Missing sound assets in the web bundle (`audio: sfx[N] not found`, no soundfont). The gate allow-lists these lines by name; the bundle is not fixed here.
- A size baseline that fails when the engine grows (already in `TODO.md`).

## Verification

1. `python3 -m pytest tests/test_release_gate.py tests/test_android_size_trim.py -v` in the container: every test passes, none skips in `test_release_gate.py`.

    ```
    $ WF_CONTAINER_MOUNTS="$HOME/WorldFoundry-wbniv/.git:$HOME/WorldFoundry-wbniv/.git:ro" scripts/in-linux-container.sh bash -c 'git config --global --add safe.directory "*"; python3 -m pytest -p no:cacheprovider -rs -v tests/test_release_gate.py tests/test_android_size_trim.py'
    ============================= test session starts ==============================
    platform linux -- Python 3.12.3, pytest-7.4.4, pluggy-1.4.0 -- /usr/bin/python3
    rootdir: /src
    collecting ... collected 29 items

    tests/test_release_gate.py::test_elf_reader_lists_the_defined_dynamic_symbols PASSED [  3%]
    tests/test_release_gate.py::test_exports_fails_on_a_leaked_symbol_and_on_a_missing_jni_function PASSED [  6%]
    tests/test_release_gate.py::test_exports_for_the_game_library_needs_its_entry_point PASSED [ 10%]
    tests/test_release_gate.py::test_apk_and_directory_artifacts_are_opened PASSED [ 13%]
    tests/test_release_gate.py::test_container_build_needs_a_stamp_that_names_this_wasm PASSED [ 17%]
    tests/test_release_gate.py::test_the_web_build_runs_in_the_container_with_the_pinned_toolchain PASSED [ 20%]
    tests/test_release_gate.py::test_no_self_tests_fails_when_pooltest_is_linked_in PASSED [ 24%]
    tests/test_release_gate.py::test_self_tests_are_off_in_shipping_builds_and_fail_loudly_when_asked_for PASSED [ 27%]
    tests/test_release_gate.py::test_quiet_run_allows_the_start_up_lines_and_nothing_else PASSED [ 31%]
    tests/test_release_gate.py::test_every_allowed_line_has_a_reason_and_the_frame_dump_is_gone PASSED [ 34%]
    tests/test_release_gate.py::test_the_smoke_log_carries_frame_numbers PASSED [ 37%]
    tests/test_release_gate.py::test_no_build_paths_fails_on_a_checkout_path_and_allows_the_toolchains PASSED [ 41%]
    tests/test_release_gate.py::test_the_builds_map_source_paths PASSED      [ 44%]
    tests/test_release_gate.py::test_no_foreign_shader_fails_on_metal_source PASSED [ 48%]
    tests/test_release_gate.py::test_shared_shader_files_leave_the_type_aliases_to_each_backend PASSED [ 51%]
    tests/test_release_gate.py::test_a_missing_artifact_is_a_failure_not_a_skip PASSED [ 55%]
    tests/test_release_gate.py::test_command_line_exit_codes_and_results_file PASSED [ 58%]
    tests/test_release_gate.py::test_every_release_build_task_runs_the_gate PASSED [ 62%]
    tests/test_android_size_trim.py::test_miniaudio_is_wav_only PASSED       [ 65%]
    tests/test_android_size_trim.py::test_sfx_decoder_init_names_the_wav_format PASSED [ 68%]
    tests/test_android_size_trim.py::test_wav_decoder_init_decodes_exactly_like_the_generic_init SKIPPED [ 72%]
    tests/test_android_size_trim.py::test_release_compile_options_trim_exceptions_and_visibility PASSED [ 75%]
    tests/test_android_size_trim.py::test_no_live_exception_code_in_android_sources PASSED [ 79%]
    tests/test_android_size_trim.py::test_source_exports_match_the_list PASSED [ 82%]
    tests/test_android_size_trim.py::test_android_link_hides_static_archives_by_name PASSED [ 86%]
    tests/test_android_size_trim.py::test_both_android_libraries_link_with_the_export_allow_list PASSED [ 89%]
    tests/test_android_size_trim.py::test_every_native_method_has_a_jni_function PASSED [ 93%]
    tests/test_android_size_trim.py::test_built_release_so_exports_exactly_the_list[arm64-v8a] SKIPPED [ 96%]
    tests/test_android_size_trim.py::test_built_release_so_exports_exactly_the_list[armeabi-v7a] SKIPPED [100%]

    =========================== short test summary info ============================
    SKIPPED [1] tests/test_android_size_trim.py:72: needs c++ and ffmpeg on PATH
    SKIPPED [2] tests/test_android_size_trim.py:228: llvm-nm / llvm-readelf not found (NDK or PATH)
    ======================== 26 passed, 3 skipped in 12.23s ========================
    exit status 0
    ```

    **PASS**: 26 passed; the 18 tests of `test_release_gate.py` all ran. The 3 skips are in `test_android_size_trim.py` and are older than this change (the image has no `ffmpeg` and no NDK `llvm-nm`); on the host, where the NDK is, that file runs 11 passed, 0 skipped. The `.git` mount is only needed in a worktree, whose `.git` points outside the container.

2. `task linux-test-image` builds; in the image, `emcc --version` reports 6.0.0 and `rustup target list --installed --toolchain 1.85.1` lists `wasm32-unknown-emscripten`.

    ```
    $ task linux-test-image   # then, in the image:
    $ scripts/in-linux-container.sh bash -c '. "$EMSDK/emsdk_env.sh"; emcc --version | head -1; rustup target list --installed --toolchain 1.85.1'
    emcc (Emscripten gcc/clang-like replacement + linker emulating GNU ld) 6.0.0 (afa15e0c56d1292e073c2c91bafc1d5e0cdf0dd3)
    wasm32-unknown-emscripten
    x86_64-unknown-linux-gnu
    ```

    **PASS**: Emscripten 6.0.0 and the wasm target are in the image (1.34 GB, from 0.80 GB).

3. `task build-web` builds the engine in the container with no host SDK mounted, and its gate step passes.

    ```
    $ task build-web
    task: [vendor-unpack-archives] test -d engine/vendor/jolt-physics-5.5.0 || tar -xzf engine/vendor/jolt-physics-5.5.0.tar.gz --one-top-level=engine/vendor/jolt-physics-5.5.0 --strip-components=1
    task: [vendor-unpack] git submodule update --init cmake/Corrosion wftools/y-crdt third_party/glfw third_party/imgui
    task: [build-web] scripts/in-linux-container.sh scripts/build-web-container.sh 
    2026-12-29T08:35:14Z build-web: configure (emcc 6.0.0, rustc 1.85.1)
    2026-12-29T08:35:16Z build-web: build
    2026-12-29T08:38:33Z build-web: done: 2390632 bytes of wasm, 142805 of JavaScript in /src/build-web
    PASS  container-build    /src/build-web/wf_game.wasm  wf-linux-test:local (docker/Dockerfile.linux-test), emcc 6.0.0, rustc 1.85.1
    PASS  no-self-tests      /src/build-web/wf_game.wasm  built with WF_SELF_TESTS=OFF
    PASS  no-build-paths     /src/build-web/wf_game.wasm  no absolute source path outside the toolchain's own
    PASS  no-foreign-shader  /src/build-web/wf_game.wasm  no Metal shader source

    release gate: 4 checks, 4 PASS, 0 FAIL
    rc=0
    ```

    **PASS**: built in the container with nothing of the host mounted, and its four gate checks pass. The first attempt failed in the Rust step (the crate's `cdylib` does not link for Emscripten with Rust 1.85.1: "undefined symbol: main"); `scripts/build-runtime-property-core.py` now builds only the static library the engine links.

4. `scripts/release-gate.py binary` on the engine built before this change (`build-docker/wasm-size/out/baseline/wf_game.wasm`) fails `no-self-tests`, `no-build-paths`, `no-foreign-shader` and `container-build`.

    ```
    $ scripts/release-gate.py binary build-docker/wasm-size/out/baseline/wf_game.wasm
    FAIL  container-build    build-docker/wasm-size/out/baseline/wf_game.wasm  no wf-build-stamp.json: build with `task build-web` (scripts/build-web-container.sh)
    FAIL  no-self-tests      build-docker/wasm-size/out/baseline/wf_game.wasm  memory/pooltest.cc is linked in (13 of its strings, e.g. " but the pool allocated "): configure with WF_SELF_TESTS=OFF
    FAIL  no-build-paths     build-docker/wasm-size/out/baseline/wf_game.wasm  7 absolute source paths: /src/wfsource/source/game/movecam.cc, /src/wfsource/source/hal/mempool.cc, /src/wfsource/source/hal/sjoystic.cc, /src/wfsource/source/memory/dmalloc.cc, /src/wfsource/source/memory/lmalloc.cc ...
    FAIL  no-foreign-shader  build-docker/wasm-size/out/baseline/wf_game.wasm  Metal shader source in a GL build: __METAL_VERSION__

    release gate: 4 checks, 0 PASS, 4 FAIL
    exit status 1
    ```

    **PASS**: the engine built before this change fails all four, as the step says.

5. `scripts/release-gate.py binary` on the condo APK of 2026‑12‑26 fails `exports`; on a condo release APK built from this change it passes, for both ABIs.

    ```
    $ scripts/release-gate.py binary android/app/build/outputs/apk/condo/release/worldfoundry-condo-release.apk build-docker/apk-swap/worldfoundry-condo-release-gate.apk
    FAIL  exports            worldfoundry-condo-release.apk: lib/arm64-v8a/libwf_game.so       1817 exported symbols are not in the allowed set: _RINvCsl399eANdNk8_6wf_oad14read_exact_bufINtNtNtCs6TP2fQJueZm_4core2io6cursor6CursorRShEKj1_ECsgqgrMBfzTdQ_12wf_attr_edit, _RINvCsl399eANdNk8_6wf_oad14read_exact_bufINtNtNtCs6TP2fQJueZm_4core2io6cursor6CursorRShEKj200_ECsgqgrMBfzTdQ_12wf_attr_edit, _RINvCsl399eANdNk8_6wf_oad14read_exact_bufINtNtNtCs6TP2fQJueZm_4core2io6cursor6CursorRShEKj2_ECsgqgrMBfzTdQ_12wf_attr_edit, _RINvCsl399eANdNk8_6wf_oad14read_exact_bufINtNtNtCs6TP2fQJueZm_4core2io6cursor6CursorRShEKj40_ECsgqgrMBfzTdQ_12wf_attr_edit, _RINvCsl399eANdNk8_6wf_oad14read_exact_bufINtNtNtCs6TP2fQJueZm_4core2io6cursor6CursorRShEKj44_ECsgqgrMBfzTdQ_12wf_attr_edit ...
    FAIL  no-self-tests      worldfoundry-condo-release.apk: lib/arm64-v8a/libwf_game.so       memory/pooltest.cc is linked in (13 of its strings, e.g. " but the pool allocated "): configure with WF_SELF_TESTS=OFF
    FAIL  no-build-paths     worldfoundry-condo-release.apk: lib/arm64-v8a/libwf_game.so       7 absolute source paths: /home/will/WorldFoundry-wbniv/wfsource/source/game/movecam.cc, /home/will/WorldFoundry-wbniv/wfsource/source/hal/mempool.cc, /home/will/WorldFoundry-wbniv/wfsource/source/hal/sjoystic.cc, /home/will/WorldFoundry-wbniv/wfsource/source/memory/dmalloc.cc, /home/will/WorldFoundry-wbniv/wfsource/source/memory/lmalloc.cc ...
    FAIL  no-foreign-shader  worldfoundry-condo-release.apk: lib/arm64-v8a/libwf_game.so       Metal shader source in a GL build: __METAL_VERSION__
    FAIL  exports            worldfoundry-condo-release.apk: lib/armeabi-v7a/libwf_game.so     1807 exported symbols are not in the allowed set: _RINvCslAkzB4QuPJT_6wf_oad14read_exact_bufINtNtNtCs5GRUs7vpIZJ_4core2io6cursor6CursorRShEKj1_ECs8OSu8xqIrdm_12wf_attr_edit, _RINvCslAkzB4QuPJT_6wf_oad14read_exact_bufINtNtNtCs5GRUs7vpIZJ_4core2io6cursor6CursorRShEKj200_ECs8OSu8xqIrdm_12wf_attr_edit, _RINvCslAkzB4QuPJT_6wf_oad14read_exact_bufINtNtNtCs5GRUs7vpIZJ_4core2io6cursor6CursorRShEKj2_ECs8OSu8xqIrdm_12wf_attr_edit, _RINvCslAkzB4QuPJT_6wf_oad14read_exact_bufINtNtNtCs5GRUs7vpIZJ_4core2io6cursor6CursorRShEKj40_ECs8OSu8xqIrdm_12wf_attr_edit, _RINvCslAkzB4QuPJT_6wf_oad14read_exact_bufINtNtNtCs5GRUs7vpIZJ_4core2io6cursor6CursorRShEKj44_ECs8OSu8xqIrdm_12wf_attr_edit ...
    FAIL  no-self-tests      worldfoundry-condo-release.apk: lib/armeabi-v7a/libwf_game.so     memory/pooltest.cc is linked in (13 of its strings, e.g. " but the pool allocated "): configure with WF_SELF_TESTS=OFF
    FAIL  no-build-paths     worldfoundry-condo-release.apk: lib/armeabi-v7a/libwf_game.so     7 absolute source paths: /home/will/WorldFoundry-wbniv/wfsource/source/game/movecam.cc, /home/will/WorldFoundry-wbniv/wfsource/source/hal/mempool.cc, /home/will/WorldFoundry-wbniv/wfsource/source/hal/sjoystic.cc, /home/will/WorldFoundry-wbniv/wfsource/source/memory/dmalloc.cc, /home/will/WorldFoundry-wbniv/wfsource/source/memory/lmalloc.cc ...
    FAIL  no-foreign-shader  worldfoundry-condo-release.apk: lib/armeabi-v7a/libwf_game.so     Metal shader source in a GL build: __METAL_VERSION__
    PASS  exports            worldfoundry-condo-release-gate.apk: lib/arm64-v8a/libwf_game.so  26 exported, all in the list, 2 required present
    PASS  no-self-tests      worldfoundry-condo-release-gate.apk: lib/arm64-v8a/libwf_game.so  built with WF_SELF_TESTS=OFF
    PASS  no-build-paths     worldfoundry-condo-release-gate.apk: lib/arm64-v8a/libwf_game.so  no absolute source path outside the toolchain's own
    PASS  no-foreign-shader  worldfoundry-condo-release-gate.apk: lib/arm64-v8a/libwf_game.so  no Metal shader source
    PASS  exports            …ldfoundry-condo-release-gate.apk: lib/armeabi-v7a/libwf_game.so  26 exported, all in the list, 2 required present
    PASS  no-self-tests      …ldfoundry-condo-release-gate.apk: lib/armeabi-v7a/libwf_game.so  built with WF_SELF_TESTS=OFF
    PASS  no-build-paths     …ldfoundry-condo-release-gate.apk: lib/armeabi-v7a/libwf_game.so  no absolute source path outside the toolchain's own
    PASS  no-foreign-shader  …ldfoundry-condo-release-gate.apk: lib/armeabi-v7a/libwf_game.so  no Metal shader source

    release gate: 16 checks, 8 PASS, 8 FAIL
    exit status 1
    ```

    **PASS, with one difference from the step as written**: the old APK fails `exports` (and the three other checks) on both ABIs. The second APK was not assembled by Gradle: it is the 2026‑12‑26 condo APK with the libraries of this change put in (`scripts/android-native-libs.sh`, then `scripts/apk-swap-native-libs.sh`), because a worktree has no level assets to assemble from. It passes on both ABIs.

6. `task release-gate` with the new web build: every row PASS, exit 0; the browser run shows a picture after 240 frames.

    ```
    $ task release-gate
    task: [release-gate] scripts/release-gate.sh 
    2026-12-29T08:47:08Z release-gate: web: building in the container (log: /home/will/WorldFoundry-wbniv/.worktrees/wasm-size/build-docker/release-gate/web-build.log)
    2026-12-29T08:47:16Z release-gate: web: 240 frames of Snowgoons in headless Chromium (log: /home/will/WorldFoundry-wbniv/.worktrees/wasm-size/build-docker/release-gate/web-run.log)
    2026-12-29T08:48:40Z release-gate: android: building both libraries for both ABIs (log: /home/will/WorldFoundry-wbniv/.worktrees/wasm-size/build-docker/release-gate/android-build.log)
    PASS  web-build          build-web                                                   built in the Linux test container
    PASS  container-build    build-web/wf_game.wasm                                      wf-linux-test:local (docker/Dockerfile.linux-test), emcc 6.0.0, rustc 1.85.1
    PASS  no-self-tests      build-web/wf_game.wasm                                      built with WF_SELF_TESTS=OFF
    PASS  no-build-paths     build-web/wf_game.wasm                                      no absolute source path outside the toolchain's own
    PASS  no-foreign-shader  build-web/wf_game.wasm                                      no Metal shader source
    PASS  browser-run        build-web                                                   240 frames drawn, no trap: build-web/smoke-snowgoons-standalone.png
    PASS  quiet-run          build-web/smoke-snowgoons-standalone.log                    16 lines, all on the allow-list, none after frame 60
    PASS  android-build      build-docker/android-native                                 libwf_game.so and libwf_dream.so, arm64-v8a and armeabi-v7a
    PASS  exports            build-docker/android-native/lib/arm64-v8a/libwf_game.so     26 exported, all in the list, 2 required present
    PASS  no-self-tests      build-docker/android-native/lib/arm64-v8a/libwf_game.so     built with WF_SELF_TESTS=OFF
    PASS  no-build-paths     build-docker/android-native/lib/arm64-v8a/libwf_game.so     no absolute source path outside the toolchain's own
    PASS  no-foreign-shader  build-docker/android-native/lib/arm64-v8a/libwf_game.so     no Metal shader source
    PASS  exports            build-docker/android-native/lib/arm64-v8a/libwf_dream.so    13 exported, all in the list, 13 required present
    PASS  no-self-tests      build-docker/android-native/lib/arm64-v8a/libwf_dream.so    built with WF_SELF_TESTS=OFF
    PASS  no-build-paths     build-docker/android-native/lib/arm64-v8a/libwf_dream.so    no absolute source path outside the toolchain's own
    PASS  no-foreign-shader  build-docker/android-native/lib/arm64-v8a/libwf_dream.so    no Metal shader source
    PASS  exports            build-docker/android-native/lib/armeabi-v7a/libwf_game.so   26 exported, all in the list, 2 required present
    PASS  no-self-tests      build-docker/android-native/lib/armeabi-v7a/libwf_game.so   built with WF_SELF_TESTS=OFF
    PASS  no-build-paths     build-docker/android-native/lib/armeabi-v7a/libwf_game.so   no absolute source path outside the toolchain's own
    PASS  no-foreign-shader  build-docker/android-native/lib/armeabi-v7a/libwf_game.so   no Metal shader source
    PASS  exports            build-docker/android-native/lib/armeabi-v7a/libwf_dream.so  13 exported, all in the list, 13 required present
    PASS  no-self-tests      build-docker/android-native/lib/armeabi-v7a/libwf_dream.so  built with WF_SELF_TESTS=OFF
    PASS  no-build-paths     build-docker/android-native/lib/armeabi-v7a/libwf_dream.so  no absolute source path outside the toolchain's own
    PASS  no-foreign-shader  build-docker/android-native/lib/armeabi-v7a/libwf_dream.so  no Metal shader source

    release gate: 24 checks, 24 PASS, 0 FAIL
    exit status 0
    ```

    **PASS**: 24 rows, all PASS, exit 0. The frame after 240 frames is `build-web/smoke-snowgoons-standalone.png` (the Snowgoons yard, viewed). The first full run failed `quiet-run` on two lines that were not on the allow-list (`ROOM-RENDER scope=…`, which `scripts/ios_sim_chapter.py` reads, and Chromium's autoplay notice); both were added with their reasons.

7. `scripts/release-gate.py output` on the browser log of the old build fails `quiet-run`.

    ```
    $ scripts/release-gate.py output build-docker/wasm-size/out/baseline/smoke-snowgoons-standalone.log
    FAIL  quiet-run  …ld-docker/wasm-size/out/baseline/smoke-snowgoons-standalone.log  1071 lines not on the allow-list (55 kinds): PixelMap::Load: this = NxNdN | PixelMap::Load: this = NxNdNc | PixelMap::Load: this = NxNdbNfN | PixelMap::Load: this = NxNdbcN | PixelMap::Load: this = NxNeN ...; 830 lines after frame 60: frame 63: delta too large: 0.4119873047

    release gate: 1 check, 0 PASS, 1 FAIL
    exit status 1
    ```

    **PASS**: the old build's log fails, on both rules.

8. `task release-gate` naming an APK that does not exist: that row is FAIL, exit 1.

    ```
    $ task release-gate -- --only apks android/app/build/outputs/apk/condo/release/worldfoundry-condo-release.apk   # not built in this worktree
    task: [release-gate] scripts/release-gate.sh --only apks android/app/build/outputs/apk/condo/release/worldfoundry-condo-release.apk
    FAIL  artifact  …/build/outputs/apk/condo/release/worldfoundry-condo-release.apk  missing: build it first

    release gate: 1 check, 0 PASS, 1 FAIL
    partial run (--only apks): not a release verdict
    task: Failed to run task "release-gate": exit status 1
    exit status 201
    ```

    **PASS**: a FAIL row, exit 1 (Task reports it as 201), and the line that says a partial run is not a verdict.

9. The Metal and GL shader sources are token-for-token what they were: the old and new sources, assembled and run through `cpp -P` with and without `-D__METAL_VERSION__`, are identical.

    ```
    $ python3 docs/plans/2026-12-29-release-gate/compare-shaders.py . OLD   # OLD holds `git show dad2a9ab2:` copies of the six shader files
    GLSL kVS   old   6787 bytes, new   6787 bytes; 32 of 32 define combinations preprocess to identical tokens (453 tokens with all five)
    GLSL kFS   old  22664 bytes, new  22305 bytes; 32 of 32 define combinations preprocess to identical tokens (1156 tokens with all five)
    Metal kMSL old  21499 bytes, new  21150 bytes; 32 of 32 define combinations preprocess to identical tokens (1252 tokens with all five)
    exit status 0
    ```

    **PASS**: for the GLSL vertex and fragment shaders and the Metal source, all 32 combinations of five feature defines preprocess to the same tokens before and after. The fragment shader source is 359 bytes shorter.

10. The desktop dev engine still builds in the container and `wf_game --memory-test` exits 0; the web engine's `--memory-test` path is absent (`no-self-tests` passes).

    ```
    $ scripts/in-linux-container.sh scripts/build-wf-game-container.sh --dev
    $ scripts/in-linux-container.sh bash -c 'cd /build/wf-game-dev/src/wfsource/source/game && /build/wf-game-dev/src/engine/wf_game --memory-test; echo "exit status $?"'
    -rwxr-xr-x 1 root root 250311008 Dec 29 08:54 /build/wf-game-dev/src/engine/wf_game
    rc=0
    audio: miniaudio v0.11.25 ready
    DEBUG = 1,
    DO_ASSERTIONS = 1, NO_ASSERT_EXPR = 0, USE_INLINE_DEFS = 1, WF_BIG_ENDIAN = 0
    argc = 2, argv: /build/wf-game-dev/src/engine/wf_game --memory-test 
    cbHalLmalloc = 64000000, cbHalScratchLmalloc = 180000
    wf_game v0.4.1, Built:Dec 29 2026,08:53:13 by kts
    --memory-test
    DMalloc of 28 not 8-byte aligned, rounding up
    memory pool-array test: this ABI's compiler array cookie = 8 bytes (8 = generic Itanium / x86_64, 16 = ARM C++ ABI / arm64)
    DMalloc of 402 not 8-byte aligned, rounding up
    DMalloc of 404 not 8-byte aligned, rounding up
    DMalloc of 406 not 8-byte aligned, rounding up
    memory pool-array test: 0 failure(s)
    exit status 0
    ```

    **PASS**: the dev engine (Debug, ASan, `SW_DBSTREAM=1`) builds; `--memory-test` reports 0 failures and exits 0. A 30-frame headless Snowgoons run of the same binary exits 0 and prints one `delta too large` line (the first frame, through `DBSTREAM1`) and none of the lines moved behind `DBSTREAM3`. For the web engine, `no-self-tests` passes in steps 3 and 6.

11. Sizes of the web engine before and after, from `scripts/wasm-size/measure.py`.

    ```
    $ python3 scripts/wasm-size/measure.py baseline after-gate; stat -c '%s %n' <libraries before and after>
    baseline                   wasm 2,414,728 gz  961,516 br  724,239 | js 142,452 gz 37,725 br 33,327 | all br  759,243
    after-gate                 wasm 2,390,632 gz  951,804 br  718,095 | js 142,805 gz 37,814 br 33,373 | all br  753,145
    4205256 2026-12-26/27 APK: condo/lib/arm64-v8a/libwf_game.so
    3399400 2026-12-26/27 APK: condo/lib/armeabi-v7a/libwf_game.so
    4724816 2026-12-26/27 APK: clocks/lib/arm64-v8a/libwf_dream.so
    3755776 2026-12-26/27 APK: clocks/lib/armeabi-v7a/libwf_dream.so
    3250624 this change: lib/arm64-v8a/libwf_dream.so
    3332624 this change: lib/arm64-v8a/libwf_game.so
    2684864 this change: lib/armeabi-v7a/libwf_dream.so
    2762704 this change: lib/armeabi-v7a/libwf_game.so
    ```

    **PASS**: the web engine is 24,096 bytes smaller (1.0%); arm64 `libwf_game.so` 872,632 smaller (21%) and `libwf_dream.so` 1,474,192 smaller (31%); ARMv7 636,696 (19%) and 1,070,912 (29%).

### Checklist

- [x] **Steps recorded.** All 11 above, with raw output.
- [x] **Tests.** `tests/test_release_gate.py` (new, 18 tests) and `tests/test_android_size_trim.py` (3 new tests, export list moved to `scripts/android_exports.py`): 26 passed, 3 skipped in the container (step 1). `tests/test_style_shader_compile.py`, `test_shader_varyings.py` and `test_metal_style_variants.py` under `xvfb-run` in the container: 13 passed, 1 skipped (Metal needs Apple's tools). The gate's tests are also a new local CI step, `release-gate` (`scripts/local-ci.sh`).
- [x] **Regression guard.** Each check fails on a planted defect in `tests/test_release_gate.py`, and on the real artifacts from before the change (steps 4, 5 and 7).
- [x] **Baseline failures.** None new. The 3 skips of `test_android_size_trim.py` in the container are older than this change (no `ffmpeg`, no NDK tools in the image).
- [x] **Generated files fresh.** n/a — nothing generated is committed. The linker version scripts are written at configure time into the build tree.
- [ ] **Real target.** The web engine ran in a browser (headless Chromium, step 6). The Android libraries did **not** run on a device: see Not verified.
- [x] **Before and after evidence.** Console output: `build-docker/wasm-size/out/baseline/smoke-snowgoons-standalone.log` (1,087 lines) against `build-web/smoke-snowgoons-standalone.log` (17 lines); sizes in step 11. Build output, not committed.
- [x] **Shared state restored.** The `wf-linux-test:local` image was rebuilt (it only gained layers). No device was touched: no job was queued.
- [x] **Docs.** `CLAUDE.md` (commands, container table), `web/README.md`, `docs/howto/wf-game-without-webassembly.md` (now `task build-web-host`), the [size report](../investigations/2026‑12‑29‑webassembly-engine-size.md) (section 6 and the shader claim), script headers, and the container registry in `~/python-tui-lib`.
- [x] **TODO.** The two items this settles are gone from Open, a Done line links here, and the follow-ups are one Open item.
- [x] **Commits.** `16e76af92` (the work) and `6a518b284` (plan index, deferrals) on `2026-new-level`, pushed from the worktree; `f83e36e` in `~/python-tui-lib` for the registry row. The main checkout could not be fast-forwarded: another session has left an exec bit on `wfsource/source/game/main.cc` there since 2026‑12‑26, and these commits touch that file.
- [x] **Cleanup.** The worktree `.worktrees/wasm-size` is kept until the device check below is done: it holds the NDK build and the two test APKs.

**Not verified:**

- **The Android libraries on a device.** Both now link with a version script, so the linker drops what the allow-list does not name: `libwf_dream.so` lost 31% of its size. The gate proves every JNI function the Java side calls is exported, on the built libraries of both ABIs, and the engine's own code was already hidden in both libraries; but no APK with these libraries has been launched. No device was free on 2026‑12‑29: cast2 was held for personal use, cast1 needed recovery, the tablet and the Pixel were offline. To check: `scripts/android-native-libs.sh`, then `scripts/apk-swap-native-libs.sh <current Clocks APK> build-docker/android-native <out.apk>`, then `task chromecast:profile DEVICE=… APP=clocks APK=<out.apk> LARGE_APK=<bytes>`, then install the full pack again and compare the installed hash.
- **The Metal shader source in a Metal compiler.** Step 9 shows the same tokens; `tests/test_metal_style_variants.py` needs a Mac.
- ~~**A Gradle-assembled APK from this change** (step 5 used libraries swapped into an existing APK). The first `task build-apk` or `task build-clocks-apk` after this commit runs the gate on its own output.~~ Done in step 14 of the follow-up below.
- **Speed.** No frame rate was measured for any of the changes. None of them touches per-frame code except the removed prints.

## Follow-up: the gate inside Gradle

Added 2026‑12‑29, after the work above was pushed. It settles the second line of Out of scope ("Running the gate from Gradle") and the third line of Not verified ("A Gradle-assembled APK from this change").

### Context

The gate ran on APKs only because nine Taskfile tasks called `release-gate.py binary` after their `./gradlew assemble…Release` line. `./gradlew assembleClocksRelease` typed in `android/`, a script that calls Gradle itself (`scripts/android-device-run.sh --build`), or a new APK task written without the extra line all produced a release APK that nothing had checked. That is the shape of the original defect: a check that exists and is not on the path the build takes.

### Approach

The gate moves to where the APK is made. [`android/build.gradle.kts`](../../android/build.gradle.kts), the root build file, registers one task `releaseGate<Variant>` for every variant of build type `release` in every application module, and ties it to the task that writes the APK:

- `package<Variant>` is **finalized by** the gate, so every route to an APK passes it: `assemble<Variant>`, `install<Variant>`, an aggregate `assembleRelease`, or `package<Variant>` named directly.
- The gate **depends on** `package<Variant>`, so when packaging fails it does not run on an APK left from an earlier build.
- `assemble<Variant>` and `install<Variant>` depend on the gate, so neither reports success, and nothing is installed, before the gate has passed.
- The gate declares no outputs: it runs on every invocation, also when the APK is up to date.
- No property or environment variable turns it off. Gradle's own `-x releaseGate<Variant>` remains; it has to be typed, and the test below fails if a task or script in the repository does.

It lives in the root build file, not in each module, so a module added later is covered without anyone remembering to. Debug variants and the app's `diagnostic` and `inputprobe` build types are not releases and are not gated.

The nine Taskfile lines are removed: one place checks an APK. `scripts/release-gate.sh --only apks` stays, for checking an APK file that came from somewhere else.

```mermaid
flowchart LR
    A["assemble‹Variant›"] -->|depends on| G["releaseGate‹Variant›<br/>release-gate.py binary APK"]
    I["install‹Variant›"] -->|depends on| G
    G -->|depends on| P["package‹Variant›<br/>writes the APK"]
    P -.->|finalized by| G
    AR["assembleRelease<br/>(aggregate)"] --> A
    T["task build-*-apk"] --> A
    H["./gradlew typed by hand"] --> A
    H --> P
    G -->|a check fails| F["BUILD FAILED"]
    G -->|all pass| S["BUILD SUCCESSFUL"]
```

### Mockup

What a failing build looks like in the terminal is in verification step 14 below: the gate's table, unchanged from the mockup above, followed by Gradle's `Execution failed for task ':screensaver:releaseGateCathedralRelease'`. The table is printed by the same script, so the design review above applies as it stands; the one new finding is that Gradle adds its own failure block after the table, which names the task and so tells the reader which variant failed when several were built.

### Verification (follow-up)

Gradle and the NDK still ran on the host when these steps were run (the exception that [the container build plan](2026-12-29-android-apk-container-build.md) removed later the same day; today the same commands go through `scripts/android-gradle.sh`, and host Gradle fails the gate). Each Gradle command below was run from `android/` with `ANDROID_HOME=/home/will/android-sdk-local JAVA_HOME=/usr/lib/jvm/java-21-openjdk-amd64 ./gradlew --offline --console=plain …`.

12. `./gradlew :screensaver:tasks :app:tasks --all`: a `releaseGate…` task for each of the 14 release variants (10 screensaver flavors, 4 game flavors) and for nothing else.

    ```text
    $ grep -c "^releaseGate" tasks.log
    14
    $ grep -o "^releaseGate[A-Za-z]*" tasks.log | tr "\n" " "
    releaseGateAdventRelease releaseGateAquariumRelease releaseGateCathedralRelease releaseGateChoirRelease releaseGateClocksRelease releaseGateCrabsRelease releaseGateLavaspikeRelease releaseGatePlantedRelease releaseGateSeahorseRelease releaseGateTidespikeRelease releaseGateCondoRelease releaseGateQbertRelease releaseGateSmbRelease releaseGateSnowgoonsRelease
    ```

    **PASS**: 14 tasks, every one ending in `Release`; none for a debug, diagnostic or inputprobe variant.

13. `--dry-run` of four routes for one flavor, and of the game module's aggregate tasks: the gate comes after `package…` and before `assemble…` or `install…` on every release route, and is absent from debug and inputprobe.

    ```text
    $ ./gradlew :screensaver:assembleCathedralRelease --dry-run | grep -n "packageCathedral\(Release\|Debug\) \|releaseGate\|assembleCathedral\|installCathedral"
    :screensaver:packageCathedralRelease SKIPPED
    :screensaver:releaseGateCathedralRelease SKIPPED
    :screensaver:assembleCathedralRelease SKIPPED
    $ ./gradlew :screensaver:packageCathedralRelease --dry-run | grep -n "packageCathedral\(Release\|Debug\) \|releaseGate\|assembleCathedral\|installCathedral"
    :screensaver:packageCathedralRelease SKIPPED
    :screensaver:releaseGateCathedralRelease SKIPPED
    $ ./gradlew :screensaver:installCathedralRelease --dry-run | grep -n "packageCathedral\(Release\|Debug\) \|releaseGate\|assembleCathedral\|installCathedral"
    :screensaver:packageCathedralRelease SKIPPED
    :screensaver:releaseGateCathedralRelease SKIPPED
    :screensaver:installCathedralRelease SKIPPED
    $ ./gradlew :screensaver:assembleCathedralDebug --dry-run | grep -n "packageCathedral\(Release\|Debug\) \|releaseGate\|assembleCathedral\|installCathedral"
    :screensaver:packageCathedralDebug SKIPPED
    :screensaver:assembleCathedralDebug SKIPPED
    $ ./gradlew :app:assembleRelease :app:assembleInputprobe --dry-run | grep "releaseGate\|:app:assemble"
    :app:releaseGateCondoRelease SKIPPED
    :app:assembleCondoRelease SKIPPED
    :app:releaseGateQbertRelease SKIPPED
    :app:assembleQbertRelease SKIPPED
    :app:releaseGateSmbRelease SKIPPED
    :app:assembleSmbRelease SKIPPED
    :app:releaseGateSnowgoonsRelease SKIPPED
    :app:assembleSnowgoonsRelease SKIPPED
    :app:assembleRelease SKIPPED
    :app:assembleCondoInputprobe SKIPPED
    :app:assembleQbertInputprobe SKIPPED
    :app:assembleSmbInputprobe SKIPPED
    :app:assembleSnowgoonsInputprobe SKIPPED
    :app:assembleInputprobe SKIPPED
    ```

    **PASS**: `package → releaseGate → assemble` and `package → releaseGate → install`; `packageCathedralRelease` alone still schedules the gate; the debug and inputprobe graphs have no gate task.

14. `./gradlew :screensaver:assembleCathedralRelease :app:assembleQbertRelease` from clean native trees: the first APKs assembled by Gradle with this change. The gate runs inside the build, on both ABIs of both libraries.

    ```text
    > Task :screensaver:packageCathedralRelease
    > Task :screensaver:releaseGateCathedralRelease
    PASS  exports            screensaver-cathedral-release.apk: lib/arm64-v8a/libwf_dream.so   13 exported, all in the list, 13 required present
    PASS  no-self-tests      screensaver-cathedral-release.apk: lib/arm64-v8a/libwf_dream.so   built with WF_SELF_TESTS=OFF
    PASS  no-build-paths     screensaver-cathedral-release.apk: lib/arm64-v8a/libwf_dream.so   no absolute source path outside the toolchain's own
    PASS  no-foreign-shader  screensaver-cathedral-release.apk: lib/arm64-v8a/libwf_dream.so   no Metal shader source
    PASS  exports            …reensaver-cathedral-release.apk: lib/armeabi-v7a/libwf_dream.so  13 exported, all in the list, 13 required present
    PASS  no-self-tests      …reensaver-cathedral-release.apk: lib/armeabi-v7a/libwf_dream.so  built with WF_SELF_TESTS=OFF
    PASS  no-build-paths     …reensaver-cathedral-release.apk: lib/armeabi-v7a/libwf_dream.so  no absolute source path outside the toolchain's own
    PASS  no-foreign-shader  …reensaver-cathedral-release.apk: lib/armeabi-v7a/libwf_dream.so  no Metal shader source
    release gate: 8 checks, 8 PASS, 0 FAIL
    > Task :screensaver:assembleCathedralRelease
    > Task :app:packageQbertRelease
    > Task :app:releaseGateQbertRelease
    PASS  exports            worldfoundry-qbert-release.apk: lib/arm64-v8a/libwf_game.so    26 exported, all in the list, 2 required present
    PASS  no-self-tests      worldfoundry-qbert-release.apk: lib/arm64-v8a/libwf_game.so    built with WF_SELF_TESTS=OFF
    PASS  no-build-paths     worldfoundry-qbert-release.apk: lib/arm64-v8a/libwf_game.so    no absolute source path outside the toolchain's own
    PASS  no-foreign-shader  worldfoundry-qbert-release.apk: lib/arm64-v8a/libwf_game.so    no Metal shader source
    PASS  exports            worldfoundry-qbert-release.apk: lib/armeabi-v7a/libwf_game.so  26 exported, all in the list, 2 required present
    PASS  no-self-tests      worldfoundry-qbert-release.apk: lib/armeabi-v7a/libwf_game.so  built with WF_SELF_TESTS=OFF
    PASS  no-build-paths     worldfoundry-qbert-release.apk: lib/armeabi-v7a/libwf_game.so  no absolute source path outside the toolchain's own
    PASS  no-foreign-shader  worldfoundry-qbert-release.apk: lib/armeabi-v7a/libwf_game.so  no Metal shader source
    release gate: 8 checks, 8 PASS, 0 FAIL
    > Task :app:assembleQbertRelease
    > Task :app:verifyQbertReleaseApkPageAlignment
    BUILD SUCCESSFUL in 33m 12s
    107 actionable tasks: 107 executed
    2026-12-29T11:16:44Z gradle exit 0
    ```

    **PASS**: 16 checks, 16 PASS, exit 0. `libwf_dream.so` exports 13 symbols and `libwf_game.so` 26, as the NDK build of step 3 did. (33 minutes because two other builds were running on the machine; the same build alone takes about 10.)

15. The same task again with everything up to date, then `:screensaver:packageCathedralRelease` named directly: the gate runs both times.

    ```text
    $ ./gradlew :screensaver:assembleCathedralRelease
    > Task :screensaver:packageCathedralRelease UP-TO-DATE
    > Task :screensaver:releaseGateCathedralRelease
    release gate: 8 checks, 8 PASS, 0 FAIL
    > Task :screensaver:assembleCathedralRelease
    BUILD SUCCESSFUL in 12s
    54 actionable tasks: 6 executed, 48 up-to-date
    $ ./gradlew :screensaver:packageCathedralRelease
    > Task :screensaver:packageCathedralRelease UP-TO-DATE
    > Task :screensaver:releaseGateCathedralRelease
    release gate: 8 checks, 8 PASS, 0 FAIL
    BUILD SUCCESSFUL in 14s
    47 actionable tasks: 5 executed, 42 up-to-date
    ```

    **PASS**: `packageCathedralRelease UP-TO-DATE` and the gate still executed; the direct package route is gated without `assemble`.

16. A build that fails before packaging (an `#error` planted in `android/screensaver/src/main/cpp/dream_host.cc`): the gate must not run on the APK the earlier build left.

    ```text
    $ ./gradlew :screensaver:assembleCathedralRelease
    C/C++: android/screensaver/src/main/cpp/dream_host.cc:900:2: error: planted compile error: packaging must fail and the 
    Execution failed for task ':screensaver:buildCMakeRelease[arm64-v8a][wf_dream]'.
      android/screensaver/src/main/cpp/dream_host.cc:900:2: error: planted compile error: packaging must fail and the gate 
    BUILD FAILED in 20s
    24 actionable tasks: 3 executed, 21 up-to-date
    $ grep -c releaseGate broken.log
    0
    ```

    **PASS**: the build failed in `buildCMakeRelease` and no gate task ran.

17. A defect planted in the screensaver library (a retained constant holding `/home/builder/checkout/wfsource/source/game/planted.cc`): Gradle must fail, and the APK must leave its path.

    ```text
    $ ./gradlew :screensaver:assembleCathedralRelease
    > Task :screensaver:releaseGateCathedralRelease FAILED
    PASS  exports            screensaver-cathedral-release.apk: lib/arm64-v8a/libwf_dream.so   13 exported, all in the list, 13 required present
    PASS  no-self-tests      screensaver-cathedral-release.apk: lib/arm64-v8a/libwf_dream.so   built with WF_SELF_TESTS=OFF
    FAIL  no-build-paths     screensaver-cathedral-release.apk: lib/arm64-v8a/libwf_dream.so   1 absolute source paths: /home/builder/checkout/wfsource/source/game/planted.cc
    PASS  no-foreign-shader  screensaver-cathedral-release.apk: lib/arm64-v8a/libwf_dream.so   no Metal shader source
    PASS  exports            …reensaver-cathedral-release.apk: lib/armeabi-v7a/libwf_dream.so  13 exported, all in the list, 13 required present
    PASS  no-self-tests      …reensaver-cathedral-release.apk: lib/armeabi-v7a/libwf_dream.so  built with WF_SELF_TESTS=OFF
    FAIL  no-build-paths     …reensaver-cathedral-release.apk: lib/armeabi-v7a/libwf_dream.so  1 absolute source paths: /home/builder/checkout/wfsource/source/game/planted.cc
    PASS  no-foreign-shader  …reensaver-cathedral-release.apk: lib/armeabi-v7a/libwf_dream.so  no Metal shader source
    release gate: 8 checks, 6 PASS, 2 FAIL
    release gate: set aside as android/screensaver/build/outputs/apk/cathedral/release/screensaver-cathedral-release.apk.failed-release-gate
    FAILURE: Build failed with an exception.
    * What went wrong:
    Execution failed for task ':screensaver:releaseGateCathedralRelease'.
    > Process 'command 'python3'' finished with non-zero exit value 1
    BUILD FAILED in 1m 45s
    54 actionable tasks: 6 executed, 48 up-to-date
    2026-12-29T11:34:12Z gradle exit 1
    $ ls android/screensaver/build/outputs/apk/cathedral/release/
    output-metadata.json
    screensaver-cathedral-release.apk.failed-release-gate
    ```

    **PASS**: `BUILD FAILED`, exit 1, `assembleCathedralRelease` never ran, and the APK is `…release.apk.failed-release-gate`.

    The first attempt at this step passed the gate, correctly: the constant was planted with `__attribute__((used))` only, and the linker's section garbage collection (`-Wl,--gc-sections`, which the NDK toolchain file adds by default) removed it, so the defect never reached the library (`grep -c planted.cc` on both rebuilt libraries: 0). With `retain` it stays, and the gate fails. Moving the failing APK aside (`--set-aside`) was added after the second attempt, which failed the build but left the defective APK at the path an install job takes.

18. The planted lines removed, the same task again: the APK is repackaged, passes, and the set-aside copy is gone.

    ```text
    $ ./gradlew :screensaver:assembleCathedralRelease
    > Task :screensaver:packageCathedralRelease
    > Task :screensaver:releaseGateCathedralRelease
    release gate: 8 checks, 8 PASS, 0 FAIL
    > Task :screensaver:assembleCathedralRelease
    BUILD SUCCESSFUL in 9m 54s
    54 actionable tasks: 11 executed, 43 up-to-date
    2026-12-29T11:44:49Z gradle exit 0
    $ ls android/screensaver/build/outputs/apk/cathedral/release/
    output-metadata.json
    screensaver-cathedral-release.apk
    $ git status --short android/
    (nothing: the planted source is restored)
    ```

    **PASS**.

19. `python3 -m pytest tests/test_release_gate.py tests/test_android_size_trim.py -q` in the container.

    ```text
    .....................s......ss                                           [100%]
    27 passed, 3 skipped in 17.35s
    ```

    **PASS**: 27 passed; the 3 skips are the older ones of `test_android_size_trim.py` (no `ffmpeg`, no NDK tools in the image). `test_release_gate.py` has 19 tests and none skips: one new (`--set-aside`), one rewritten (the wiring is pinned in `android/build.gradle.kts`, and no Taskfile task or script may exclude the gate task or run the gate a second time).

### Checklist (follow-up)

- [x] **Steps recorded.** 12 to 19 above, with raw output.
- [x] **Tests.** Step 19.
- [x] **Regression guard.** `test_every_release_build_runs_the_gate` fails when the Gradle wiring loses a line, gains an off switch, or a module is added that the rule does not reach; `test_set_aside_…` covers the renamed APK.
- [x] **Baseline failures.** None new.
- [x] **Generated files fresh.** n/a: nothing generated is committed.
- [x] **Real target.** Real Gradle builds of one screensaver APK and one game APK, both ABIs (step 14). Neither APK was installed on a device: this change adds a check to the build and does not alter what is built.
- [x] **Before and after evidence.** Before: the gate ran only from nine Taskfile lines. After: steps 13 to 15.
- [x] **Shared state restored.** The planted lines are out of `dream_host.cc` (step 18). No device was touched.
- [x] **Docs.** This section, the header of `scripts/release-gate.py`, the comment block in `android/build.gradle.kts`.
- [x] **TODO.** The follow-up item is in Done; one new sub-item (the screensaver asset check from Gradle).
- [x] **Commits.** `ce1a4d66e` (wiring, test) and the commit that adds this record and `--set-aside`.
- [x] **Cleanup.** Logs of the runs above are build output under `build-docker/gradle-gate/`, not committed.

**Not verified (follow-up):**

- **Every flavor.** Two of the 14 release variants were built. The rule is registered per variant by one block of code and step 12 lists all 14 tasks, but the other 12 APKs were not assembled here (most need level bundles this worktree does not have).
- **`install…Release` on a device.** Step 13 shows by dry run that the install task waits for the gate; nothing was installed.
- **`scripts/check-screensaver-apk-assets.py` is still only in the Taskfile tasks**, so `./gradlew` typed by hand skips that one. It is a content check (roster, loading pictures, timer markers), not part of this gate; it is now its own `TODO.md` item.

## Follow-up: the web editor and the JavaScript-only HOWTO in the container

Added 2026‑12‑29. It settles the fourth line of Out of scope. A tier‑2 agent did the work on branch `web-edit-container` (commits `b46af124d` and `62dcbea60` here); the builds below were then repeated in this worktree.

### What changed

- `task build-web-edit` runs `scripts/in-linux-container.sh scripts/build-web-edit-container.sh`: the image's Emscripten 6.0.0 and Rust 1.85.1, the yrs patch applied to the `wftools/y-crdt` submodule first (idempotent, with `git apply` on the patch file, which needs no repository), CMake tree in `build-docker/web-edit-tree`, the four files to serve in `build-web-edit/`. `scripts/web-edit/smoke.sh` loads the page in headless Chromium and waits for the editor's own ready state.
- [The JavaScript-only HOWTO](../howto/wf-game-without-webassembly.md) re-links from the container's Ninja tree (`build.py` takes the link line from `ninja -t commands`), and its check is `verify.sh` with `verify.js` in the Playwright container. It needs Rust 1.85.1 only (it used to ask for 1.97.1).
- Gone from the Taskfile: `build-web-host`, `setup-emsdk`, `emsdk-manager`, `dev-setup-web-edit`. `tests/forth_math_agreement.py --target wasm`, the one other user of the host SDK, runs in the image. No task, script or current document sources the host's `emsdk_env.sh`; `tests/test_web_edit_container.py` pins that.

### What the agent found broken first

The web editor did not build at all before this, on any route:

- `c50ef618f` (Release builds with `SW_DBSTREAM=0`) left uses of `cstats` and `cdebug` in `engine/wf_edit/oad_reader.cc` and `wftools/oaddump/oad.cc`: they no longer compiled. They are behind `DBSTREAM1` and `#if SW_DBSTREAM` now.
- `33968b58e` added the Rust property core with full LTO; in the editor's link, which holds two more Rust static libraries (yrs, levtree), that gave `wasm-ld: error: duplicate symbol: rust_eh_personality`. `scripts/build-runtime-property-core.py` has `--no-lto`, passed only when `WF_ENABLE_WEB_EDITOR` is on. The engine's own build is unchanged.

### Verification (web editor follow-up)

20. `task build-web-edit` from a tree with no editor build, in this worktree.

    ```text
    $ task build-web-edit
    2026-12-29T12:16:38Z build-web-edit: applied the yrs emscripten patch
    2026-12-29T12:16:39Z build-web-edit: native levtree
    2026-12-29T12:17:24Z build-web-edit: configure (emcc 6.0.0, rustc 1.85.1)
    2026-12-29T12:17:29Z build-web-edit: build
    2026-12-29T12:35:27Z build-web-edit: done: 4429432 bytes of wasm, 252759 of JavaScript in /src/build-web-edit
    $ ls -l build-web-edit/ | awk '{print $5, $9}'
    7158220 wf-edit.data
    1748 wf-edit.html
    252759 wf-edit.js
    4429432 wf-edit.wasm
    ```

    **PASS**: exit 0 after 18 minutes; the same byte counts the agent reported from its own worktree.

21. `scripts/web-edit/smoke.sh`: the editor page in headless Chromium.

    ```text
    $ scripts/web-edit/smoke.sh | tail -1
    {"ok":true,"bridgeActors":38,"outlinerActors":38,"pngBytes":280396,"exportedLevBytes":273173,"errors":[]}
    ```

    **PASS**: 38 actors in the engine bridge and 38 in the Outliner, an exported `.lev` of 273,173 bytes, no page errors. Screenshot `build-web-edit/wf-edit-smoke.png` looked at: the viewport draws the Snowgoons yard, cabin and snowman, and the Outliner lists the actors by class.

22. The HOWTO's steps 2 and 4 as written (`build.py` in the container, then `verify.sh`).

    ```text
    $ scripts/in-linux-container.sh python3 "$howto/build.py" "$work" | tail -3
    clang → /src/build-docker/wf-js.DfTaSFbE/clang.log
    link → /src/build-docker/wf-js.DfTaSFbE/link.log
    Identical level data. Serve /src/build-docker/wf-js.DfTaSFbE/site
    $ ls -l "$work/site" | awk '{print $5, $9}'
    6981120 wf_game.data
    11178 wf_game.html
    29539148 wf_game.js
    $ "$howto/verify.sh" "$work" | tail -3
    {"boot":"undefined","draws":210,"frames":15,"shim":true}
    Inspect standalone.png and standalone.log
    PASS — Snowgoons drew frames without requesting a .wasm file.
    ```

    **PASS**: the engine as 29.5 MB of JavaScript, level data identical to the WebAssembly build's, and frames drawn with `WebAssembly` undefined in the page.

23. `task build-web` on the combined tree (the agent's CMake change touches the Rust core's build line).

    ```text
    $ task build-web | grep "^PASS\|^FAIL\|release gate:"
    PASS  container-build    /src/build-web/wf_game.wasm  wf-linux-test:local (docker/Dockerfile.linux-test), emcc 6.0.0, rustc 1.85.1
    PASS  no-self-tests      /src/build-web/wf_game.wasm  built with WF_SELF_TESTS=OFF
    PASS  no-build-paths     /src/build-web/wf_game.wasm  no absolute source path outside the toolchain's own
    PASS  no-foreign-shader  /src/build-web/wf_game.wasm  no Metal shader source
    release gate: 4 checks, 4 PASS, 0 FAIL
    ```

    **PASS**.

24. `python3 -m pytest tests/test_release_gate.py tests/test_web_edit_container.py tests/test_android_size_trim.py -q` in the container.

    ```text
    .......................................s......ss                         [100%]
    45 passed, 3 skipped in 26.65s
    ```

    **PASS**: 19 gate tests, 18 new web-editor tests, none skipping; the 3 skips are the older ones of `test_android_size_trim.py`.

### Checklist (web editor follow-up)

- [x] **Steps recorded.** 20 to 24 above, with raw output from this worktree.
- [x] **Tests.** Step 24. The agent also ran `tests/forth_math_agreement.py --target pc --target wasm` in the image (0 ulp).
- [x] **Regression guard.** `tests/test_web_edit_container.py`: the task runs in the container, the four host-toolchain tasks stay gone, nothing current names the host's Emscripten, `build.py` refuses a link line it does not understand.
- [x] **Baseline failures.** None new. Of 14 other test files the agent ran, 26 cases fail with and without its change (no built levels in a sparse worktree).
- [x] **Generated files fresh.** n/a.
- [x] **Real target.** The editor and the JavaScript engine each ran a level in a browser (steps 21 and 22).
- [x] **Shared state restored.** No image rebuild (a comment changed in the Dockerfile). The `wftools/y-crdt` submodule shows as modified in a worktree that has built the editor: that is the applied patch, by design.
- [x] **Docs.** `CLAUDE.md`, `web/README.md`, the HOWTO, `docs/wf-edit-manual.md`, `docs/wf-edit-web-testing.md`, `engine/vendor/README.md`, the repository's `.claude/memory` note on the editor's toolchain.
- [x] **TODO.** The item is in Done; three new sub-items (native editor link, levtree dependency, the website player's data).
- [x] **Commits.** `b46af124d`, `62dcbea60`, and the commit that adds this record.
- [ ] **Cleanup.** The agent's worktree `.worktrees/web-edit-container` and branch are merged and can go. Two leftovers outside the repository's control wait for approval: see Not verified.

**Not verified (web editor follow-up):**

- **The native editor** (`task build-wf-edit`). It links the same Rust libraries; whether it has the duplicate-symbol problem was not checked.
- **Two peers.** Co-editing, the relay, audio and video in the web editor: the check loads one page.
- **The HOWTO's optional website-player check** fails, as it should: the bundle deployed on the website holds 7,003,648 bytes of level data and this tree builds 6,981,120. The HOWTO says so. It passed against a throwaway copy of the player with this build's data.
- **The HOWTO's step 3 by hand** (serve and click). Port 8080 is taken on this machine by the container engine's own process, so the HOWTO now serves on 8087.
- **Leftovers:** the host's Emscripten at `engine/vendor/emsdk-6.0.0` in the main checkout (971 MB; nothing current used it, a checkout of an older commit would) was deleted on 2026‑12‑30 with Will's approval. The Rust 1.97.1 toolchain in `~/.rustup` (977 MB) stays: it is the machine's default toolchain (since 2026‑08‑15) and `~/loom/store/rust-toolchain.toml` pins it, so it was never this work's leftover. Only its three extra targets (`wasm32-unknown-emscripten`, `aarch64-linux-android`, `armv7-linux-androideabi`, 354 MB together) came from World Foundry's host builds, and they are still installed.
