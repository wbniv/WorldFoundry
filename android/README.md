# WorldFoundry — Android build

This directory is the Android Gradle project that packages `libwf_game.so`
(built from the repo-root `CMakeLists.txt`) into an APK.

## One-time setup

```
task dev-setup            # NDK + JDK + adb (from repo root)
task android-sdk-install  # cmdline-tools + platforms;android-34 + build-tools;34.0.0 + Gradle 8.7
```

`android-sdk-install` is idempotent — re-runs skip already-installed pieces.
Needs sudo to write under `/usr/lib/android-sdk/` and `/opt/`. It also writes
`android/local.properties` pointing Gradle at the SDK.

After it finishes, add the env-var lines it prints to `~/.bashrc` /
`~/.zshrc` so Gradle + adb are always on PATH.

## Screensaver loading artwork

The Clocks, Aquarium and standalone Crabs builds and APK verifier use Python 3.10+ and Pillow with JPEG
support. `task dev-setup` installs `python3-pil` on Ubuntu. On existing workstations
run `sudo apt-get install python3-pil` if needed. Check the active Python environment
with `python3 scripts/screensaver_loading_art.py --version` from the repository root.
Use the same Pillow and JPEG library versions for building and checking the APK.
The shared Gradle task tracks both versions, the source mappings, PNGs and encoder.
It generates full-size JPEG 90 artwork with 4:4:4 sampling under the build directory.
Android decodes the JPEGs with the existing bitmap loader.

## Build + install

```
task build-apk        # → android/app/build/outputs/apk/<app>/release/worldfoundry-<app>-release.apk
task build-apk-debug  # → android/app/build/outputs/apk/<app>/debug/worldfoundry-<app>-debug.apk
task install-apk      # APP=snowgoons|condo|smb|qbert: install + start the release APK (scripts/android-device-run.sh)
adb logcat -s wf_game # stream engine logs
```

Without sudo, the SDK + NDK in `~/android-sdk-local` also build it (`task build-apk` stops at its `android-sdk-install` step, which wants `sudo`):
`cd android && ANDROID_HOME=~/android-sdk-local ./gradlew :app:assembleCondoRelease` (or `SmbRelease`, `QbertRelease`; the `snowgoons` release also needs the gitignored
soundfont, `task soundfont`, or `-x lintVitalAnalyzeSnowgoonsRelease -x lintVitalReportSnowgoonsRelease -x lintVitalSnowgoonsRelease`; the other flavors ship no soundfont and need neither).

**One app per game.** Gradle product flavors (`android/app/build.gradle.kts`) build the same
`libwf_game.so` and Java glue into separate apps that install side by side
(`docs/plans/2026-09-30-aquarium-chromecast.md`; one game per app since `docs/plans/2026-10-01-split-cd-iff-one-app-per-game.md`):

| Flavor (`<app>`) | applicationId | Label / banner | `assets/cd.iff` |
|---|---|---|---|
| `snowgoons` | `org.worldfoundry.wf_game` | Snowgoons (`src/snowgoons/res`) | `wflevels/snowgoons-cd.iff` (task `build-cd-iff-snowgoons`), plus `level0.mid` + soundfont |
| `condo` | `org.worldfoundry.wf_game.condo` | WF Condo (`src/condo/res`) | `wflevels/condo-cd.iff` (task `build-cd-iff-condo`), plus `wf_args.txt` (the engine flags the level needs) |
| `smb` | `org.worldfoundry.wf_game.smb` | WF SMB (`src/smb/res`; placeholder name) | `wflevels/smb-menu-cd.iff` (task `build-cd-iff-smb-menu`): a world select (D-pad, OK starts, Back held 1 s returns), then W1‑1 to W1‑4, which chain ([plan](../docs/plans/2026-10-01-level-menu-selector.md)) |
| `qbert` | `org.worldfoundry.wf_game.qbert` | WF Q\*bert (`src/qbert/res`; placeholder name) | `wflevels/qbert-cd.iff` (task `build-cd-iff-qbert`) |

The Aquarium is no longer a flavor here: its standalone app `org.worldfoundry.wf_game.aquarium` was retired on 2026‑11‑22 ([One Aquarium APK](../docs/plans/2026-11-22-one-aquarium-apk.md)); the one Aquarium app is built by `android/screensaver` (see its README). Each flavor's `cd.iff` is a symlink in `android/app/src/<app>/assets/`; the AAssetAccessor reads
it directly from the APK at runtime. Every app's banner and icons come from
`scripts/gen-android-icons.py`, using the [approved badge standard](../docs/reference/android-brand-badge.md). The desktop's multi-level `wfsource/source/game/cd.iff` (task `build-cd-iff`: SMB, snowgoons, Q\*bert,
Astra Marble Madness) ships in no app; Astra Marble Madness has no app.

Gradle calls the repo-root CMake (via `externalNativeBuild`) for arm64-v8a **and armeabi-v7a** (the Chromecast HD is 32-bit only)
with `-DCMAKE_BUILD_TYPE=RelWithDebInfo` and packages the resulting
`libwf_game.so` under `lib/<abi>/` in the APK.

## Status

Phases 1–3 complete. Playable APK on arm64; port is closed pending launcher
icons + light polish.

- **Phase 3 step 1**: `libwf_game.so` builds ✅
- **Phase 3 step 2**: `android_main` + EGL context ✅
- **Phase 3 step 3**: Gradle project ✅
- **Phase 3 step 4**: touch + gamepad input (TV-mode detection) ✅
- **Phase 3 step 5**: `AAssetManager` asset accessor (reads `cd.iff` from APK) ✅
- **Phase 3 step 6**: audio (miniaudio + TinySoundFont, `level0.mid` + soundfont bundled) ✅
- **Phase 3 step 7**: on-device smoke test on arm64 phone ✅
- **Post-boot polish**: viewport/projection aspect, pause/resume EGL context
  preservation, zForth `if/else/then` director fix, on-screen touch HUD ✅

Adaptive-icon XML (`res/mipmap-anydpi-v26/`) is in place, not yet verified on a
device. Still open: the audio-assets-from-iff remediation
(`docs/plans/2026-04-18-audio-assets-from-iff.md`), which moves the audio files into
the bundled `cd.iff`. See `docs/investigations/2026-04-18-android-port-closure.md`.

See `docs/plans/2026-04-16-android-port.md` for the full plan.

## Playing on a Chromecast with Google TV

Plans: [the Chromecast plan](../docs/plans/2026-09-30-aquarium-chromecast.md) (Phase E, the phone), [the OK button](../docs/plans/2026-10-01-chromecast-ok-button.md).

- **The remote.** The D-pad walks and **OK is button A**. In the condo, A toggles the project-room glass doors and the balcony zip screen
  when you stand near them (there is no hop; B does nothing). Back hides the phone panel below. The remote has no other buttons the game can use.
- **The phone as a gamepad** (condo only; snowgoons starts no server). The app shows a panel on the TV with a QR code, a URL (for example `192.168.4.38:8765`) and a PIN.
  Join the **same Wi-Fi as the TV** (a guest network, the other band, mobile data or a VPN looks like a page that never loads), scan the QR, and the phone becomes the controller:
  condo = stick, doors/shade (A), teleport (C), orbit (hold D, then the stick), zoom in/out (E/F). Nothing is installed on the phone; the page is served by the TV app
  over the local network only, behind a fresh PIN each launch, and the TV releases every button if the phone stops sending for 1 s. The PIN changes every time the app starts.
  The QR carries the World Foundry logo in the middle (the planet picture by default; `qr_logo=full` or `qr_logo=none` in `src/<flavor>/assets/wf_args.txt` for the whole logo or a plain code), and it still scans: the code is ECC H and the logo covers under 10 % of it.
- **Logs.** `adb logcat -s wf_game` shows one line per remote key (`key code=23 …`), per accepted phone connection and per button change.
- **Not built yet:** tilt steering (needs an https page and a certificate) and game-driven vibration; both are parked in `TODO.md`.

## Activity lifecycle

The game's NativeActivity uses `singleTask`: opening its launcher tile again resumes the existing game thread. Home preserves the engine and EGL context. Back destroys the activity, signals the shared level/menu loops to stop, and exits the game process after engine teardown so reopening starts with fresh globals. See the [2026-10-02 lifecycle verification](../docs/plans/2026-10-02-android-wflogo-badge.md).

## Package names

Every new app uses `org.worldfoundry.game.{{name}}` as its `applicationId` (Will, 2026‑11‑22): `org.worldfoundry.game.aquarium`, `org.worldfoundry.game.clocks`. The name is the game, never the mechanism, so nothing is called "screensaver" even when it also runs as one. The Java code package (`namespace`) is a separate setting and keeps its name. The older `org.worldfoundry.wf_game.*` ids are renamed when each app is next rebuilt; the plan is [One Aquarium APK](../docs/plans/2026-11-22-one-aquarium-apk.md).
