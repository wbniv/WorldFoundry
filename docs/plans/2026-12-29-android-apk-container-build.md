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
2. `scripts/android-gradle.sh :screensaver:assembleCathedralRelease` succeeds, its gate table shows `container-build` PASS, and the APK is at `android/screensaver/build/outputs/apk/cathedral/release/screensaver-cathedral-release.apk`.
3. `scripts/android-gradle.sh :app:assembleQbertRelease` succeeds and its gate table shows `container-build` PASS.
4. `scripts/android-gradle.sh :app:assembleQbertDebug` succeeds, runs no `releaseGate` task, and the APK holds no `wf-build-stamp.json`.
5. With `WF_BUILD_IMAGE` unset inside the container, `:screensaver:assembleCathedralRelease` fails on `container-build`. With `HOME` pointing at a directory without a keystore, `scripts/android-gradle.sh` stops before Docker with a message naming the file.
6. `apksigner verify --print-certs` prints the same certificate SHA-256 for a container-built release APK and a host-built one from the main checkout.
7. Build `:screensaver:assembleCathedralRelease` twice from clean and compare the SHA-256 of each `lib/<abi>/*.so`.
8. `python3 -m pytest tests/test_release_gate.py tests/test_android_size_trim.py -v` in the linux-test container.
9. `scripts/release-gate.sh --only android` builds both libraries in the image and passes.
10. A `.cxx` and a `local.properties` from the host do not break the build: put a `CMakeCache.txt` with a host `CMAKE_HOME_DIRECTORY` in `android/screensaver/.cxx` and a host `sdk.dir` in `android/local.properties`, build, and check that the log names the removed directory and that `local.properties` is unchanged.

### Checklist

- [ ] **Steps recorded.** Every numbered step above has its raw output and a PASS/FAIL.
- [ ] **Tests.** Added or updated, then run where the project runs them (its container, its CI). Record the command and the counts.
- [ ] **Regression guard.** A fixed bug gets a test that fails before the fix and passes after.
- [ ] **Baseline failures.** Name any failure that already existed before the change, so nobody takes it for a new one.
- [ ] **Generated files fresh.** Run the generator's `--check` or rebuild from a clean tree. Any drift is recorded and its cause is either explained or filed.
- [ ] **Real target.** The change ran where it ships (device, browser, deployed host), not only in a simulation. Record the job or run IDs.
- [ ] **Before and after evidence.** Anything visible has saved captures from both sides, with their paths.
- [ ] **Shared state restored.** Anything changed for the test (settings, selections, a device's mode, test data) is put back and confirmed by reading it back.
- [ ] **Docs.** Every document that describes the changed behaviour is updated in the same change: HOWTO, README, CLAUDE.md, script headers.
- [ ] **TODO.** The item is moved to Done, or marked `[verify T<n>]`, and links this plan. Related items it settles are updated.
- [ ] **Commits.** Only your own files are staged (`git diff --cached` checked). List the commits and push.
- [ ] **Cleanup.** Worktrees, branches, scratch files and test builds are removed, or kept with a reason.

**Not verified:** nothing is built yet.
