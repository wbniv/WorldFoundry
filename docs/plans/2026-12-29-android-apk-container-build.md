# Build the Android APKs in a container

## Context

The project rule ([CLAUDE.md, "Containers"](../../CLAUDE.md)) is that builds, tests and engine runs happen in containers, never on the host. The web engine moved on 2026‑12‑29 ([release gate plan](2026-12-29-release-gate.md), finding 2). The Android APKs are the last exception. True today, on commit `ce1a4d66e`:

- Every APK task runs `./gradlew` on the host, with the host's JDK, SDK and NDK. The host's default Java is 25, which the Gradle 8.9 wrapper cannot run on, so `Taskfile.yml` searches for a Java 21 or 17 in a top-level `JAVA_HOME` variable.
- The SDK the tasks name (`/usr/lib/android-sdk`) has no NDK on this machine. The working SDK is a second one, `~/android-sdk-local`, which only `android/local.properties` points at. No script creates it, so the build is not reproducible from the repository.
- Gradle runs the release gate on every release APK (`releaseGate<Variant>` in [`android/build.gradle.kts`](../../android/build.gradle.kts)), but the gate's `container-build` check covers only the web engine. Nothing would notice an APK built on a host.

Outcome: one image holds the whole Android toolchain, one wrapper runs Gradle in it, every caller uses the wrapper, and the gate refuses a release APK that was not built there.

## Approach

1. **Image.** `docker/Dockerfile.android-build` (`wf-android-build:local`, `task android-build-image`, `WF_CONTAINER_IMAGE=android-build`) starts from `wf-linux-test:local` and adds the two Android Rust targets, the command-line tools at the Taskfile's version and SHA-256, and the pinned SDK packages: platform 34, build-tools 34.0.0, CMake 3.22.1, NDK 26.2.11394342. `platform-tools` is left out: no build step uses `adb`. JDK 21, Python 3 and Pillow are already in the base image. A test compares every version with the Gradle files and the Taskfile.
2. **Gradle home.** `GRADLE_USER_HOME=/gradle` in the Docker volume `wf-gradle-cache`. `task android-gradle-prime` fills it for the tasks that pass `--offline`. Two containers sharing one Gradle home cannot negotiate Gradle's file locks (it does that over the loopback network, which each container has its own of), so the wrapper takes a host lock and says when it waits.
3. **Signing.** Release APKs are signed with the debug keystore. The wrapper mounts the host's `~/.android/debug.keystore` read-only at `$ANDROID_USER_HOME/debug.keystore` and stops with a named message when it is missing.
4. **Wrapper.** `scripts/android-gradle.sh [GRADLE_ARGS…]` runs `./gradlew --console=plain` in the image. It removes a module's `.cxx` whose CMake cache was made outside the container and logs it. It mounts `docker/android-local.properties` over a host `android/local.properties`, which stays as it is. A host path under the repository in an argument (`-PwfClocksManifest=…`) becomes its `/src` path.
5. **Callers.** Every Taskfile task that ran `./gradlew`, `scripts/android-device-run.sh --build`, the three level scripts that build an APK, and `task build-cmake-android`. `scripts/android-native-libs.sh` re-runs itself in the same image. The APK content checker (`scripts/check-screensaver-apk-assets.py`) moves with them: it re-encodes the loading pictures and compares bytes, so it must use the Pillow that Gradle used.
6. **Stamp and gate.** A task `wfBuildStamp<Variant>` in the root `android/build.gradle.kts` generates `assets/wf-build-stamp.json` for each release variant; the gate's `container-build` check reads it from the APK. **A release APK built by host Gradle now fails the gate, by design.**
7. **Reproducibility** is measured (verification 7), not promised.

Critical files: `docker/Dockerfile.android-build`, `scripts/android-gradle.sh`, `scripts/in-linux-container.sh`, `scripts/android-native-libs.sh`, `android/build.gradle.kts`, `scripts/release-gate.py`, `tests/test_release_gate.py`, `Taskfile.yml`.

## Diagrams

From a command to an APK that may ship:

```mermaid
flowchart TD
    T["task build-*-apk"] --> W
    D["android-device-run.sh --build"] --> W
    H["typed by hand"] --> W["scripts/android-gradle.sh"]
    W -->|no debug.keystore on the host| E1["stops: named message"]
    W -->|"CMake cache from outside the container"| CX["removes that .cxx,<br/>logs one line"]
    W --> C["wf-android-build:local<br/>repo at /src, WF_BUILD_IMAGE set"]
    CX --> C
    V[("volume wf-gradle-cache<br/>/gradle")] --- C
    K["~/.android/debug.keystore<br/>read-only"] --- C
    C --> S["wfBuildStamp: container true"]
    S --> P["package APK<br/>android/MODULE/build/outputs/apk"]
    HG["./gradlew on a host"] --> S2["wfBuildStamp: container false"]
    S2 --> P
    P --> G{"releaseGate<br/>container-build"}
    G -->|true| OK["build succeeds"]
    G -->|"false, or no stamp"| BAD["build fails"]
```

What one wrapper run does, in order:

```mermaid
sequenceDiagram
    participant U as caller
    participant W as android-gradle.sh
    participant D as Docker
    participant G as Gradle
    U->>W: GRADLE_ARGS
    W->>W: keystore present?
    W->>W: take the lock on the volume
    W->>W: drop foreign .cxx
    W->>D: in-linux-container.sh (android-build)
    D->>D: build the image if missing
    D->>G: cd /src/android, ./gradlew --console=plain
    G->>G: stamp, native build, package, gate
    G-->>U: exit status and the gate's table
```

## Mockups

[![Terminal output of a passing build, of a build that fails the stamp check, and of a missing keystore](2026-12-29-android-apk-container-build/build-output.png)](2026-12-29-android-apk-container-build/build-output.html)

Three states: a build that passes, one whose APK was not built in the container, and a host without the keystore. [Open the mockup](2026-12-29-android-apk-container-build/build-output.html).

### Design review

By the [Alan Cooper design filter](../../../docs/howtos/alan-cooper-design-filter.md), scaled to one command.

- **Scope and baseline:** the terminal output of `scripts/android-gradle.sh` and the tasks that call it. Baseline: host Gradle, which needs an SDK, a JDK choice and `local.properties` set up by hand, and names none of them when one is wrong ("What went wrong: 25.0.5.1").
- **Primary profile and goal:** Will, or an agent working for him, who wants an installable APK from a checkout. Goal: type the task, get an APK that installs over the one on the device. Evidence: the workarounds in `Taskfile.yml`, `android/README.md` and the HOWTOs. Assumption: Docker works on the machine.
- **Scenarios:** (a) an ordinary build; (b) the first build in a tree that host Gradle used before; (c) someone runs `./gradlew assemble…Release` on the host from habit; (d) a new machine without a debug keystore; (e) two builds at once.
- **Findings:** setting up an SDK before the first build → an hour of work unrelated to the goal → the image is built on first use (blocks the goal). A new signing key made silently → the APK is refused by the device, long after the build → stop before building, name the file and the consequence (blocks the goal). A stale CMake cache → an error about a source directory → removed automatically, because it is regenerable, with one line (substantial friction). A second build that waits in silence → looks like a hang → one line says what it waits for (friction). A gate failure that says only "not in the container" → the reader must find the wrapper → the row names the command (friction).
- **Proposed framework:** the mockup above. No prompts and no new options; Gradle's own arguments pass through. Nothing to restore: outputs stay where they were.
- **Acceptance:** verification 2 to 5 show the states on real builds.
- **Disposition:** resolved as designed. Remaining: the first build downloads the SDK and the Gradle cache, several minutes, with only Docker's and Gradle's own progress lines.

## Out of scope

- Making two builds byte-identical, if verification 7 finds a difference.
- `codemagic.yaml`: another machine; it builds debug APKs only.
- The host tools that use an SDK without Gradle (`adb`, `apksigner` in `scripts/apk-swap-native-libs.sh`, `scripts/armv8_32bit_build.py`, `scripts/device_native_tests.py`): they stay on `~/android-sdk-local`.

## Verification

1. Build the image: `task android-build-image`, then print its digest and size and the tool versions inside it.

    ```text
    $ task android-build-image
    real    12m42.007s
    sha256:8910c0cec095e8f62f14f2eb6d1ebd8a9b96d5b7f612d3f9a8d4d2f7d1e32ee0 2378717805

    openjdk version "21.0.13.1" 2026-11-17
    cmake version 3.22.1-g37088a8
    /opt/android-sdk/build-tools:
    34.0.0

    /opt/android-sdk/platforms:
    android-34
    Pkg.Revision = 26.2.11394342
    rustc 1.85.1 (4eb161250 2025-03-15)
    aarch64-linux-android
    armv7-linux-androideabi
    manifest-rust-std-aarch64-linux-android
    manifest-rust-std-armv7-linux-androideabi
    Python 3.12.3
    10.2.0 8.0 2.1.5
    ls: cannot access '/opt/android-sdk/platform-tools': No such file or directory
    ```

    **PASS.** The digest is the image index; 2.4 GB compressed, 9.26 GB on disk as Docker counts it, of which 5.35 GB is not shared with `wf-linux-test:local`. `platform-tools` is absent on purpose.

2. `scripts/android-gradle.sh :screensaver:assembleCathedralRelease` succeeds, its gate table shows `container-build` PASS, and the APK is at `android/screensaver/build/outputs/apk/cathedral/release/screensaver-cathedral-release.apk`.

    ```text
    > Task :screensaver:releaseGateCathedralRelease
    PASS  container-build    …outputs/apk/cathedral/release/screensaver-cathedral-release.apk  wf-android-build:local, ndk 26.2.11394342, jdk 21.0.13.1
    PASS  exports            screensaver-cathedral-release.apk: lib/arm64-v8a/libwf_dream.so   13 exported, all in the list, 13 required present
    PASS  no-self-tests      screensaver-cathedral-release.apk: lib/arm64-v8a/libwf_dream.so   built with WF_SELF_TESTS=OFF
    PASS  no-build-paths     screensaver-cathedral-release.apk: lib/arm64-v8a/libwf_dream.so   no absolute source path outside the toolchain's own
    PASS  no-foreign-shader  screensaver-cathedral-release.apk: lib/arm64-v8a/libwf_dream.so   no Metal shader source
    PASS  exports            …reensaver-cathedral-release.apk: lib/armeabi-v7a/libwf_dream.so  13 exported, all in the list, 13 required present
    PASS  no-self-tests      …reensaver-cathedral-release.apk: lib/armeabi-v7a/libwf_dream.so  built with WF_SELF_TESTS=OFF
    PASS  no-build-paths     …reensaver-cathedral-release.apk: lib/armeabi-v7a/libwf_dream.so  no absolute source path outside the toolchain's own
    PASS  no-foreign-shader  …reensaver-cathedral-release.apk: lib/armeabi-v7a/libwf_dream.so  no Metal shader source

    release gate: 9 checks, 9 PASS, 0 FAIL

    BUILD SUCCESSFUL in 22m 13s

    $ ls android/screensaver/build/outputs/apk/cathedral/release/screensaver-cathedral-release.apk
    android/screensaver/build/outputs/apk/cathedral/release/screensaver-cathedral-release.apk
    ```

    **PASS.** From clean, on a machine with a load average of 30 to 45. A second run with nothing changed took 42 s, and `check-screensaver-apk-assets.py cathedral` passed on the APK in the same image.

3. `scripts/android-gradle.sh :app:assembleQbertRelease` succeeds and its gate table shows `container-build` PASS.

    ```text
    > Task :app:releaseGateQbertRelease
    PASS  container-build    …/build/outputs/apk/qbert/release/worldfoundry-qbert-release.apk  wf-android-build:local, ndk 26.2.11394342, jdk 21.0.13.1
    PASS  exports            worldfoundry-qbert-release.apk: lib/arm64-v8a/libwf_game.so       26 exported, all in the list, 2 required present
    PASS  no-self-tests      worldfoundry-qbert-release.apk: lib/arm64-v8a/libwf_game.so       built with WF_SELF_TESTS=OFF
    PASS  no-build-paths     worldfoundry-qbert-release.apk: lib/arm64-v8a/libwf_game.so       no absolute source path outside the toolchain's own
    PASS  no-foreign-shader  worldfoundry-qbert-release.apk: lib/arm64-v8a/libwf_game.so       no Metal shader source
    PASS  exports            worldfoundry-qbert-release.apk: lib/armeabi-v7a/libwf_game.so     26 exported, all in the list, 2 required present
    PASS  no-self-tests      worldfoundry-qbert-release.apk: lib/armeabi-v7a/libwf_game.so     built with WF_SELF_TESTS=OFF
    PASS  no-build-paths     worldfoundry-qbert-release.apk: lib/armeabi-v7a/libwf_game.so     no absolute source path outside the toolchain's own
    PASS  no-foreign-shader  worldfoundry-qbert-release.apk: lib/armeabi-v7a/libwf_game.so     no Metal shader source

    release gate: 9 checks, 9 PASS, 0 FAIL

    BUILD SUCCESSFUL in 20m 56s
    ```

    **PASS.** `verifyQbertReleaseApkPageAlignment` passed too.

4. `scripts/android-gradle.sh :app:assembleQbertDebug` succeeds, runs no `releaseGate` task, and the APK holds no `wf-build-stamp.json`.

    ```text
    > Task :app:verifyQbertDebugApkPageAlignment
    APK page alignment: PASS (/src/android/app/build/outputs/apk/qbert/debug/worldfoundry-qbert-debug.apk)

    BUILD SUCCESSFUL in 10m 20s
    39 actionable tasks: 24 executed, 15 up-to-date


    $ grep -c releaseGate LOG
    0
    $ unzip -l worldfoundry-qbert-debug.apk | grep -E "stamp|\.so|iff"
      7489632  1981-01-01 01:01   lib/arm64-v8a/libwf_game.so
      4733276  1981-01-01 01:01   lib/armeabi-v7a/libwf_game.so
      3145728  1981-01-01 01:01   assets/cd.iff
    ```

    **PASS.**

5. With `WF_BUILD_IMAGE` unset inside the container, `:screensaver:assembleCathedralRelease` fails on `container-build`. With `HOME` pointing at a directory without a keystore, `scripts/android-gradle.sh` stops before Docker with a message naming the file.

    ```text
    $ … in-linux-container.sh env -u WF_BUILD_IMAGE bash -c "cd /src/android && ./gradlew :screensaver:assembleCathedralRelease"
    > Task :screensaver:releaseGateCathedralRelease FAILED
    FAIL  container-build    …outputs/apk/cathedral/release/screensaver-cathedral-release.apk  built outside the container: use scripts/android-gradle.sh, or the APK's task
    PASS  exports            screensaver-cathedral-release.apk: lib/arm64-v8a/libwf_dream.so   13 exported, all in the list, 13 required present
    PASS  no-self-tests      screensaver-cathedral-release.apk: lib/arm64-v8a/libwf_dream.so   built with WF_SELF_TESTS=OFF
    PASS  no-build-paths     screensaver-cathedral-release.apk: lib/arm64-v8a/libwf_dream.so   no absolute source path outside the toolchain's own
    PASS  no-foreign-shader  screensaver-cathedral-release.apk: lib/arm64-v8a/libwf_dream.so   no Metal shader source
    PASS  exports            …reensaver-cathedral-release.apk: lib/armeabi-v7a/libwf_dream.so  13 exported, all in the list, 13 required present
    PASS  no-self-tests      …reensaver-cathedral-release.apk: lib/armeabi-v7a/libwf_dream.so  built with WF_SELF_TESTS=OFF
    PASS  no-build-paths     …reensaver-cathedral-release.apk: lib/armeabi-v7a/libwf_dream.so  no absolute source path outside the toolchain's own
    PASS  no-foreign-shader  …reensaver-cathedral-release.apk: lib/armeabi-v7a/libwf_dream.so  no Metal shader source

    release gate: 9 checks, 8 PASS, 1 FAIL

    BUILD FAILED in 38s

    $ HOME=/tmp/…/h scripts/android-gradle.sh :app:assembleQbertRelease
    2026-12-29T12:11:04Z android-gradle: FAIL no /tmp/…/h/.android/debug.keystore. A new key would sign an APK that cannot be installed over the apps already on the devices. Copy the keystore from the machine that built them.
    rc=1
    ```

    **PASS.** The build fails on the one check. This stands in for host Gradle, which was not run.

6. `apksigner verify --print-certs` prints the same certificate SHA-256 for a container-built release APK and a host-built one from the main checkout.

    ```text
    /l/A.apk
    Signer #1 certificate SHA-256 digest: 79f65b248ea21bbb89519566f035e63a4c6995b00e60079433357d611496c4cb
    /m/screensaver/build/outputs/apk/choir/release/screensaver-choir-release.apk
    Signer #1 certificate SHA-256 digest: 79f65b248ea21bbb89519566f035e63a4c6995b00e60079433357d611496c4cb
    /m/app/build/outputs/apk/qbert/release/worldfoundry-qbert-release.apk
    Signer #1 certificate SHA-256 digest: 79f65b248ea21bbb89519566f035e63a4c6995b00e60079433357d611496c4cb
    ```

    **PASS.** `/l/A.apk` is the container build; the other two were built on the host on 2026‑12‑21 and 2026‑10‑27.

7. Build `:screensaver:assembleCathedralRelease` twice from clean and compare the SHA-256 of each `lib/<abi>/*.so`.

    ```text
    A lib/arm64-v8a/libwf_dream.so    d52284b733be3cafd8ea30d77d89d53097af7723421d219ff243c6440333bc1b
    B lib/arm64-v8a/libwf_dream.so    d52284b733be3cafd8ea30d77d89d53097af7723421d219ff243c6440333bc1b
    A lib/armeabi-v7a/libwf_dream.so  de60be39e1eefe41d6ff753208ffdd98d2a0481ce6a38e6adc26afe20776dc5c
    B lib/armeabi-v7a/libwf_dream.so  de60be39e1eefe41d6ff753208ffdd98d2a0481ce6a38e6adc26afe20776dc5c
    A APK 65d25a9f997320a428560eb20ea0086208fc89c25a1f1e22714c7ff36a90ba3a
    B APK 85e90357d22df5f707cbdc185a70a6987d9ad511189d8c81e52fb4c1b19ff1e0
    ```

    **PASS: the libraries are identical.** No native build output existed before either build: build A was the first in the tree (step 10), and `.cxx` and `build/{intermediates,outputs,tmp,generated}` were deleted before build B (step 2). The image and the Gradle cache were the same. The two APK files differ, though all 34 entries, the central directory and the v2 signature are the same: the only different bytes are the 189-byte block `0x504b4453` of the APK signing block, the dependency list that the Android plugin adds encrypted. Both builds ran at `/src` on one machine; a second machine was not tried.

8. `python3 -m pytest tests/test_release_gate.py tests/test_android_size_trim.py -v` in the linux-test container.

    ```text
    tests/test_release_gate.py::test_elf_reader_lists_the_defined_dynamic_symbols PASSED [  3%]
    tests/test_release_gate.py::test_exports_fails_on_a_leaked_symbol_and_on_a_missing_jni_function PASSED [  6%]
    tests/test_release_gate.py::test_exports_for_the_game_library_needs_its_entry_point PASSED [  9%]
    tests/test_release_gate.py::test_apk_and_directory_artifacts_are_opened PASSED [ 12%]
    tests/test_release_gate.py::test_container_build_needs_a_stamp_that_names_this_wasm PASSED [ 15%]
    tests/test_release_gate.py::test_container_build_needs_a_container_stamp_in_a_release_apk PASSED [ 18%]
    tests/test_release_gate.py::test_the_web_build_runs_in_the_container_with_the_pinned_toolchain PASSED [ 21%]
    tests/test_release_gate.py::test_every_android_build_runs_in_the_android_container PASSED [ 25%]
    tests/test_release_gate.py::test_the_android_wrapper_stops_without_the_signing_key PASSED [ 28%]
    tests/test_release_gate.py::test_no_self_tests_fails_when_pooltest_is_linked_in PASSED [ 31%]
    tests/test_release_gate.py::test_self_tests_are_off_in_shipping_builds_and_fail_loudly_when_asked_for PASSED [ 34%]
    tests/test_release_gate.py::test_quiet_run_allows_the_start_up_lines_and_nothing_else PASSED [ 37%]
    tests/test_release_gate.py::test_every_allowed_line_has_a_reason_and_the_frame_dump_is_gone PASSED [ 40%]
    tests/test_release_gate.py::test_the_smoke_log_carries_frame_numbers PASSED [ 43%]
    tests/test_release_gate.py::test_no_build_paths_fails_on_a_checkout_path_and_allows_the_toolchains PASSED [ 46%]
    tests/test_release_gate.py::test_the_builds_map_source_paths PASSED      [ 50%]
    tests/test_release_gate.py::test_no_foreign_shader_fails_on_metal_source PASSED [ 53%]
    tests/test_release_gate.py::test_shared_shader_files_leave_the_type_aliases_to_each_backend PASSED [ 56%]
    tests/test_release_gate.py::test_a_missing_artifact_is_a_failure_not_a_skip PASSED [ 59%]
    tests/test_release_gate.py::test_command_line_exit_codes_and_results_file PASSED [ 62%]
    tests/test_release_gate.py::test_every_release_build_runs_the_gate PASSED [ 65%]
    tests/test_android_size_trim.py::test_miniaudio_is_wav_only PASSED       [ 68%]
    tests/test_android_size_trim.py::test_sfx_decoder_init_names_the_wav_format PASSED [ 71%]
    tests/test_android_size_trim.py::test_wav_decoder_init_decodes_exactly_like_the_generic_init SKIPPED [ 75%]
    tests/test_android_size_trim.py::test_release_compile_options_trim_exceptions_and_visibility PASSED [ 78%]
    tests/test_android_size_trim.py::test_no_live_exception_code_in_android_sources PASSED [ 81%]
    tests/test_android_size_trim.py::test_source_exports_match_the_list PASSED [ 84%]
    tests/test_android_size_trim.py::test_android_link_hides_static_archives_by_name PASSED [ 87%]
    tests/test_android_size_trim.py::test_both_android_libraries_link_with_the_export_allow_list PASSED [ 90%]
    tests/test_android_size_trim.py::test_every_native_method_has_a_jni_function PASSED [ 93%]
    tests/test_android_size_trim.py::test_built_release_so_exports_exactly_the_list[arm64-v8a] SKIPPED [ 96%]
    tests/test_android_size_trim.py::test_built_release_so_exports_exactly_the_list[armeabi-v7a] SKIPPED [100%]

    =========================== short test summary info ============================
    SKIPPED [1] tests/test_android_size_trim.py:72: needs c++ and ffmpeg on PATH
    SKIPPED [2] tests/test_android_size_trim.py:228: llvm-nm / llvm-readelf not found (NDK or PATH)
    ======================== 29 passed, 3 skipped in 17.40s ========================
    ```

    **PASS.** The three skips are not new: this image has no `ffmpeg` and no NDK. In the android-build image the two NDK ones run and pass (31 passed, 1 skipped).

9. `scripts/release-gate.sh --only android` builds both libraries in the image and passes.

    ```text
    2026-12-29T12:31:43Z release-gate: android: building both libraries for both ABIs (log: /home/will/WorldFoundry-wbniv/.worktrees/android-container-build/build-docker/release-gate/android-build.log)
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

    release gate: 17 checks, 17 PASS, 0 FAIL
    partial run (--only android): not a release verdict
    ```

    **PASS.** 13 minutes.

10. A `.cxx` and a `local.properties` from the host do not break the build: put a `CMakeCache.txt` with a host `CMAKE_HOME_DIRECTORY` in `android/screensaver/.cxx` and a host `sdk.dir` in `android/local.properties`, build, and check that the log names the removed directory and that `local.properties` is unchanged.

    ```text
    2026-12-29T11:21:26Z android-gradle: removed android/screensaver/.cxx (its CMake cache was made in /home/will/WorldFoundry-wbniv, not in the container)
    …
    > Task :screensaver:releaseGateCathedralRelease
    PASS  container-build    …outputs/apk/cathedral/release/screensaver-cathedral-release.apk  wf-android-build:local, ndk 26.2.11394342, jdk 21.0.13.1
    PASS  exports            screensaver-cathedral-release.apk: lib/arm64-v8a/libwf_dream.so   13 exported, all in the list, 13 required present
    PASS  no-self-tests      screensaver-cathedral-release.apk: lib/arm64-v8a/libwf_dream.so   built with WF_SELF_TESTS=OFF
    PASS  no-build-paths     screensaver-cathedral-release.apk: lib/arm64-v8a/libwf_dream.so   no absolute source path outside the toolchain's own
    PASS  no-foreign-shader  screensaver-cathedral-release.apk: lib/arm64-v8a/libwf_dream.so   no Metal shader source
    PASS  exports            …reensaver-cathedral-release.apk: lib/armeabi-v7a/libwf_dream.so  13 exported, all in the list, 13 required present
    PASS  no-self-tests      …reensaver-cathedral-release.apk: lib/armeabi-v7a/libwf_dream.so  built with WF_SELF_TESTS=OFF
    PASS  no-build-paths     …reensaver-cathedral-release.apk: lib/armeabi-v7a/libwf_dream.so  no absolute source path outside the toolchain's own
    PASS  no-foreign-shader  …reensaver-cathedral-release.apk: lib/armeabi-v7a/libwf_dream.so  no Metal shader source

    release gate: 9 checks, 9 PASS, 0 FAIL

    BUILD SUCCESSFUL in 24m 51s

    $ sha256sum -c lp.before
    android/local.properties: OK
    ```

    **PASS.** This build ran with `--offline`, on a cache that only `task android-gradle-prime` had filled (336 s, 907.5 MB).


### Checklist

- [x] **Steps recorded.** Every numbered step above has its raw output and a PASS/FAIL. **Done:** all ten, all PASS.
- [x] **Tests.** Added or updated, then run where the project runs them (its container, its CI). Record the command and the counts. **Done:** three new ones and two extended in `tests/test_release_gate.py`; step 8: 29 passed, 3 skipped. `tests/test_screensaver_release_build.py` and `tests/test_clocks_screensaver_catalog.py` pass too.
- [x] **Regression guard.** A fixed bug gets a test that fails before the fix and passes after. **n/a:** for a fixed bug; the planted defects (no stamp, `container: false`, a broken stamp, a missing keystore) each fail their check.
- [x] **Baseline failures.** Name any failure that already existed before the change, so nobody takes it for a new one. **Done:** `tests/test_game_apps_android.py` and `tests/test_phone_controller_android.py` have the same 10 failures in the sparse worktree of `ce1a4d66e`; `test_aquarium_android.py`, `test_condo_android.py`, `test_aquarium_menu.py` and `test_loading_art.py` cannot run in a sparse worktree (level files missing).
- [x] **Generated files fresh.** Run the generator's `--check` or rebuild from a clean tree. Any drift is recorded and its cause is either explained or filed. **n/a:** no tracked generated file.
- [ ] **Real target.** The change ran where it ships (device, browser, deployed host), not only in a simulation. Record the job or run IDs.
- [x] **Before and after evidence.** Anything visible has saved captures from both sides, with their paths. **Done:** the gate tables above; the mockup shows the intended output.
- [x] **Shared state restored.** Anything changed for the test (settings, selections, a device's mode, test data) is put back and confirmed by reading it back. **Done:** `android/local.properties` unchanged (step 10); no device was touched.
- [x] **Docs.** Every document that describes the changed behaviour is updated in the same change: HOWTO, README, CLAUDE.md, script headers. **Done:** CLAUDE.md, `android/README.md`, `android/screensaver/README.md`, three HOWTOs, `docs/porting-status.md`, five level READMEs, script headers.
- [x] **TODO.** The item is moved to Done, or marked `[verify T<n>]`, and links this plan. Related items it settles are updated. **Done** by the coordinating session: see Integration check.
- [x] **Commits.** Only your own files are staged (`git diff --cached` checked). List the commits and push. **Done:** on `2026-new-level` as `7763a9b13`, `5b071626d`, `0dce4044e`, `8f049b460`, plus the commit that adds the Integration check.
- [x] **Cleanup.** Worktrees, branches, scratch files and test builds are removed, or kept with a reason. **Done:** the agent's worktree and branch are removed after the merge; the image and the Gradle volume stay, by design.

**Not verified:**

- **No device ran a container-built APK** (installs were out of bounds for this work). The certificate match says it installs over the existing apps; a device run would prove it.
- **The Clocks, Aquarium, Seahorse, Planted, Advent and Tide spike tasks were not run end to end:** their levels are not in this sparse worktree. They call the same wrapper; one Clocks build in a full checkout would check the loading pictures and the asset checker in the container.
- **A full package over a tree that host Gradle built** was checked in parts only: the `.cxx` removal (step 10), and resources, Java and dex of the Crabs flavor over a copy of the main checkout’s host-built intermediates and `android/.gradle` (passed).
- ~~**Host Gradle failing the gate** was reproduced by unsetting `WF_BUILD_IMAGE` in the container, not by a host build.~~ Run for real in Integration check, steps 11 and 12.
- **Reproducibility** was measured on one machine and one image. ~~One checkout path~~: a second worktree gave the same library hashes (Integration check, step 13).
- Unticked above: the real target (no device), the TODO entry and the push (the coordinating session does both), and the cleanup of the worktree (after the merge).

Also run: `task build-cmake-android` (316 s, passed), a second wrapper during a build (it waited and said so), and `-PwfClocksManifest=` with a host path (translated; the packed roster was the named file).

## Integration check

Added 2026‑12‑29 by the coordinating session, after the four commits were brought onto `2026-new-level` (over the gate's `--set-aside` option and the web editor's move into the container, both of which landed after this work branched). Run in a second worktree, `.worktrees/wasm-size`, whose `android/` trees host Gradle had built earlier the same day.

11. The gate on an APK that host Gradle built before the stamp existed (`worldfoundry-qbert-release.apk`, built at 11:16 UTC by the run recorded in [the release-gate plan](2026-12-29-release-gate.md), step 14).

    ```text
    $ python3 scripts/release-gate.py binary android/app/build/outputs/apk/qbert/release/worldfoundry-qbert-release.apk | grep "^FAIL\|release gate:"; echo "exit ${PIPESTATUS[0]}"
    FAIL  container-build    …/build/outputs/apk/qbert/release/worldfoundry-qbert-release.apk  no assets/wf-build-stamp.json: build it with scripts/android-gradle.sh, or the APK's task
    release gate: 9 checks, 8 PASS, 1 FAIL
    exit 1
    ```

    **PASS**: a real host-built APK fails `container-build` and nothing else.

12. Host Gradle itself, once, to see it refused: `ANDROID_HOME=… JAVA_HOME=… ./gradlew --offline :screensaver:assembleCathedralRelease` from `android/`. This is the case the Not verified list below says was only simulated.

    ```text
    > Task :screensaver:wfBuildStampCathedralRelease
    FAIL  container-build    …outputs/apk/cathedral/release/screensaver-cathedral-release.apk  built outside the container: use scripts/android-gradle.sh, or the APK's task
    release gate: 9 checks, 8 PASS, 1 FAIL
    release gate: set aside as android/screensaver/build/outputs/apk/cathedral/release/screensaver-cathedral-release.apk.failed-release-gate
    FAILURE: Build failed with an exception.
    Execution failed for task ':screensaver:releaseGateCathedralRelease'.
    BUILD FAILED in 4m 9s
    $ ls android/screensaver/build/outputs/apk/cathedral/release/
    output-metadata.json
    screensaver-cathedral-release.apk.failed-release-gate
    ```

    **PASS**: the stamp says `container: false`, the gate fails the build, and the APK leaves its path.

13. `scripts/android-gradle.sh :screensaver:assembleCathedralRelease` in the same worktree, over those host-built trees.

    ```text
    2026-12-29T13:14:03Z android-gradle: removed android/app/.cxx (its CMake cache was made in /home/will/WorldFoundry-wbniv/.worktrees/wasm-size, not in the container)
    2026-12-29T13:14:03Z android-gradle: removed android/screensaver/.cxx (its CMake cache was made in /home/will/WorldFoundry-wbniv/.worktrees/wasm-size, not in the container)
    > Task :screensaver:wfBuildStampCathedralRelease
    > Task :screensaver:releaseGateCathedralRelease
    PASS  container-build    …outputs/apk/cathedral/release/screensaver-cathedral-release.apk  wf-android-build:local, ndk 26.2.11394342, jdk 21.0.13.1
    release gate: 9 checks, 9 PASS, 0 FAIL
    > Task :screensaver:assembleCathedralRelease
    BUILD SUCCESSFUL in 10m 27s
    55 actionable tasks: 53 executed, 2 up-to-date
    $ unzip -p …/screensaver-cathedral-release.apk assets/wf-build-stamp.json
    { "container": true, "image": "wf-android-build:local", "ndk": "26.2.11394342", "jdk": "21.0.13.1" }
    $ sha256sum lib/*/libwf_dream.so
    d52284b733be3cafd8ea30d77d89d53097af7723421d219ff243c6440333bc1b  lib/arm64-v8a/libwf_dream.so
    de60be39e1eefe41d6ff753208ffdd98d2a0481ce6a38e6adc26afe20776dc5c  lib/armeabi-v7a/libwf_dream.so
    $ apksigner verify --print-certs …/screensaver-cathedral-release.apk | grep SHA-256
    Signer #1 certificate SHA-256 digest: 79f65b248ea21bbb89519566f035e63a4c6995b00e60079433357d611496c4cb
    $ ls android/screensaver/build/outputs/apk/cathedral/release/
    output-metadata.json
    screensaver-cathedral-release.apk
    ```

    **PASS**: both host `.cxx` trees were removed with a line each, the build took 10 min 27 s, the gate passes 9 of 9, and the copy step 12 set aside is gone. The two libraries have the **same SHA‑256 as in step 7**, which was built in another worktree at another path: the native code does not depend on where the checkout stands. The certificate is the one of step 6.

14. `python3 -m pytest tests/test_release_gate.py tests/test_web_edit_container.py tests/test_android_size_trim.py -q` in the linux-test container, on the combined tree.

    ```text
    ..........................................s......ss                      [100%]
    48 passed, 3 skipped in 20.18s
    ```

    **PASS**.

After this check: the `TODO.md` entry is in Done with four follow-ups, the plan index has its row, the container registry in `~/python-tui-lib` lists the image and the volume (`8f73554` there), and the commits are pushed. Still not verified: a device run, and the level-bearing packs (Clocks first), both in `TODO.md`.
