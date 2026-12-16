# Plan: iOS port (via Codemagic)

**Date:** 2026-04-21 (revises the 2026-04-16 doc — prior version parked the port as "blocked on lack of a Mac")
**Status:** Phase 2B3 verified (2026-04-22) — `hal/ios/backend_metal.mm` implements `RendererBackend` method-for-method vs `backend_modern.cc`; MSL vertex + fragment shaders inline, runtime-compiled via `[MTLDevice newLibraryWithSource:]`. `backend_factory.cc` picks Metal on iOS via `WF_TARGET_IOS` ifdef, pulled into CMake as a one-off since rest of `gfx/glpipeline/` is GL-only. Single BGRA8Unorm pipeline state, per-vertex float3 pos/color/normal + float2 uv. Build + link clean on Codemagic, sim-verify still shows cornflower blue (lazy init hasn't run — nothing drives the backend yet). Phase 2C next: wire MetalView's `CADisplayLink` tick → `SetCurrentEncoder(...)` → engine frame loop → `EndFrame` → present/commit; this will boot the engine main loop for the first time on iOS and likely surface init-order / missing-platform-service failures that need fixes. Phase 2D gets the first snowgoons triangle on-screen.
**Status update, Phase 2C‑B (2026‑10‑01, branch `ios-render`): DONE on the simulator.** The engine's frames reach the screen on iPhone 17 Pro and iPad Pro 13" (iOS 26.5).
- **Frames.** Before, the `CADisplayLink` callback cleared the layer to cornflower blue. The engine's triangles were dropped (no encoder), and on iOS the geometry itself was never produced, because CMake linked `engine/stubs/renderpoly3d_stubs.cc` in place of the eight `gfx/glpipeline/rend*.cc`. Build `6abd456f` showed `presented=600 triangles_last=0`.
- **Frames, fix.** `Display::RenderBegin`/`RenderEnd` (`hal/ios/display_ios.cc`) now run on the engine thread and call the iOS-only `wf_metal::BeginFrameToLayer`/`EndFrameToLayer`. That is a `WF_TARGET_IOS` block in `gfx/metal/backend_metal.mm`, with its own per-frame autorelease pool, because the engine pthread has no pool that drains. `PageFlip` waits on a semaphore that the display link signals, with a 100 ms fallback. The iOS CMake branch compiles `gfx/glpipeline` minus `backend_modern.cc`, as macOS does. macOS and Linux sources are unchanged.
- **Audio.** On the headless runner the simulator's `AURemoteIO::Initialize` RPC never returns, and AudioToolbox aborts the app after 10 s (`ma_engine_init` → `AudioUnitInitialize`). `hal/ios/audio.mm` now skips audio init under `TARGET_OS_SIMULATOR`, logs one line and runs silent (set `WF_IOS_SIM_AUDIO=1` to opt back in). Behaviour on a real device is unchanged, but untested.
- **Verdict.** A device is OK only when the app is alive at 20 s and the centre 40% × 40% crop has more than 50 colours. The old rule was "more than 1 colour anywhere", and the letterbox bars around a solid clear colour satisfied it.
- **Evidence.** Build `6abd4a709ee70f86b0ffeff6` (8.7 min): `IOS IPHONE: OK` (`centre_colours=306`) and `IOS IPAD: OK` (`273`). Both screenshots show the bundled level: brown platforms, the red and blue player, and textured crates on black. The app was alive at 20 s on both.
- **Aquarium.** Build `6abd4f31103ed7df74f88df3` (5.8 min) also passes `IOS AQUARIUM IPHONE: OK` (`1038`) and `IOS AQUARIUM IPAD: OK` (`891`). These are informational. The screenshots show the tank, the clownfish, the anemone on its rock, the sand and the stand.
- **Unverified.** A physical device, touch input, and audio on any iOS target. On the iPad the landscape app appears letterboxed inside a portrait screen, and orientation handling was not examined.

**Goal:** An arm64 IPA that runs snowgoons on a physical iPhone, installed via TestFlight (or ad-hoc), with Codemagic as the only Mac in the loop. Proof-of-viability, not a shipping product.

## Context

The original plan was shelved because Xcode + code signing + device provisioning all require macOS and this workstation is Linux-only. That blocker is now lifted: the user has a Codemagic individual plan (500 build-min/month) — cloud Mac mini runners with Xcode pre-installed, CMake support, and turnkey signing automation. Android precedent closed 2026-04-18 so the shared foundation — CMake build, `hal/android/`, `AssetAccessor`, modern VBO/shader `RendererBackend`, **Forth-only scripting** — is stable and ready to parallel. Mobile builds ship zForth as the sole scripting engine (Android's `if(ANDROID)` block in `CMakeLists.txt:26-35` disables Lua / JS / WAMR / Wren / Steam / REST API); iOS mirrors that policy. zForth is the in-level `{ Script }` engine per the `scripts-in-forth` convention anyway, so the other engines aren't load-bearing for snowgoons.

Two constraints change how the phases stage:

- **No Apple Developer Program account yet** — user will pay the $99/yr when there's something worth signing. Everything that doesn't need signing (Simulator builds, Metal backend work, touch shim) runs first. The $99 spend is gated to Phase 4.
- **No personal iPhone** — a collaborator has one. On-device verification goes through TestFlight (no per-device UDID wrangling) rather than ad-hoc install.

## Codemagic-specific implications vs. the original plan

- **No interactive Xcode / Instruments.** Runtime debug falls back to on-device log files (same pattern as Android's on-device `wf.log` — see commit history). GPU frame capture is deferred or handled out-of-band on the collaborator's Mac if available.
- **Build path is `git push` → `codemagic.yaml` → artifact.** The repo grows a `codemagic.yaml` at root describing the build workflow; no local Xcode invocation.
- **Codemagic M-series Mac minis run arm64 Simulator natively** — Simulator architecture matches device, so Metal shader behavior is a realistic preview.
- **Mind the Mac build minutes, but don't starve the bring-up.** Expect ~15–25 min for a clean CMake + Xcode build; 500 min/month ≈ 20–30 builds. It's a delicate balance: during Phases 0–2, expect to push per step — each Codemagic run is the only way to see what the Mac toolchain rejects, and skipping steps wastes more minutes than it saves. Once the pipeline is reliably green, batch commits before pushing.

## Correction to the original plan's graphics options

The 2026-04-16 doc proposed "GLES via MoltenVK" as a graphics option. MoltenVK is **Vulkan → Metal**, not GL → Metal — WF uses GLES 3.0, not Vulkan, so MoltenVK doesn't apply directly. The real options are:

- **Native Metal** (recommended) — write a `backend_metal.cc` alongside `wfsource/source/gfx/glpipeline/backend_modern.cc` implementing the `RendererBackend` interface (`wfsource/source/gfx/renderer_backend.hp:26-80`). WF's shader surface is tiny (per-vertex phong + fog, see embedded GLSL in `backend_modern.cc:58-116`). MSL port is tractable.
- **ANGLE (GL→Metal translation layer)** as fallback — Google's ANGLE ships an iOS Metal backend and could consume the existing GLSL ES shaders unchanged. Bigger runtime dependency, extra build complexity on Codemagic, but zero shader port work. Hold in reserve if Metal shader porting hits a wall.

Recommendation: native Metal. The fallback exists only if MSL translation becomes a time sink.

## Phases

### Phase 0 — Codemagic project bootstrap (no signing)

1. Add `codemagic.yaml` at repo root — Xcode workflow, M-series Mac mini runner, triggers on the `2026-ios` branch (new).
2. Workflow runs `cmake -G Xcode -DCMAKE_SYSTEM_NAME=iOS -DCMAKE_OSX_ARCHITECTURES=arm64 -DCMAKE_OSX_SYSROOT=iphonesimulator ...` and `xcodebuild -configuration Debug`. Initially *nothing compiles* — Phase 0 just proves the Mac runner reaches the CMake error.
3. Cut `2026-ios` branch from `2026-android` (master is badly out of date; 2026-android is where the Android port, textile-rs, levcomp-rs, and Blender round-trip work actually lives). Push; confirm Codemagic picks it up; watch the first build log.
4. **Verify:** Codemagic run lands on a CMake error mentioning the missing `hal/ios/` target (i.e. the pipeline works end-to-end even though the code doesn't).

### Phase 1 — iOS HAL skeleton + Simulator "hello, viewcontroller" (no signing)

1. Add `wfsource/source/hal/ios/` mirroring `wfsource/source/hal/android/`:
   - `asset_accessor_nsbundle.mm` — implements `AssetAccessor` (`wfsource/source/hal/asset_accessor.hp:41-60`) against `[NSBundle mainBundle]`. Android reference: `hal/android/asset_accessor_aasset.cc`.
   - `platform.mm` — malloc init, surface-size notification (parallel to `hal/android/platform.cc`).
   - `lifecycle.mm` — `HALNotifySuspend` / `HALNotifyResume` hooks driven from `UIViewController` callbacks (parallel to `hal/android/lifecycle.cc`).
   - `audio.mm` — `SoundDevice` + `MusicPlayer` init; miniaudio auto-detects CoreAudio (parallel to `hal/android/audio.cc`).
   - `input.mm` — stub; wired in Phase 3.
   - `native_app_entry.mm` — `UIApplicationMain` + root `UIViewController`, no Metal yet.
2. Extend root `CMakeLists.txt` — add `elseif(IOS)` branch parallel to the existing `if(ANDROID)` (lines 26–35, 51–57, 66–86, 372–379, 413–424). Mirror the Android scripting policy: **Forth-only** (Lua / JS / WAMR / Wren / Steam / REST API all off). Link `Foundation`, `UIKit`, `QuartzCore`, `Metal`, `MetalKit`.
3. Add `ios/` sibling of `android/` — thin Xcode wrapper: `Info.plist`, launch storyboard, `AppDelegate.swift` (or Obj-C — match whichever Apple template Codemagic's cmake iOS toolchain produces most cleanly). Bundle `cd.iff` + `level0.mid` + `florestan-subset.sf2` via Xcode copy-files phase (same assets as `android/app/src/main/assets/`).
4. **Verify:** Codemagic produces a `.app` that launches in iOS Simulator, comes up to a black `UIViewController`, doesn't crash on `HALGetAssetAccessor()`. Confirmed by log-to-file + build-artifact inspection; no visual verification needed yet.

### Phase 2 — Native Metal backend, snowgoons rendering in Simulator (no signing)

1. `wfsource/source/gfx/glpipeline/backend_metal.mm` — new backend implementing `RendererBackend` (vtable defined in `wfsource/source/gfx/renderer_backend.hp`). Match the shape of `backend_modern.cc` method-for-method.
2. Port the two embedded GLSL shaders (`backend_modern.cc:58-98` vertex, `100-116` fragment) to Metal Shading Language. Single `.metal` file; compile via Xcode build phase (Codemagic-native).
3. `CAMetalLayer` attached to the root `UIViewController`'s view. Drive frame submission from `CADisplayLink`.
4. Carve the windowing seam. `wfsource/source/gfx/gl/mesa.cc` is X11+GLX-coupled; iOS gets its own entry point in `hal/ios/` rather than ifdef'ing `mesa.cc`. Linux stays on `mesa.cc` unchanged. Interface: "HAL hands the renderer a drawable surface + dimensions."
5. Reuse the snowgoons level-load path as-is — it shouldn't know or care which backend is rendering.
6. **Verify:** Codemagic artifact runs in Simulator and renders snowgoons' first frame correctly. Golden-image comparison against the Android first-frame capture (same asset set, same scene), tolerance for Metal/GLES color-space differences. On-screen HUD disabled in this phase.

### Phase 3 — Touch input + full Simulator playthrough (no signing)

1. `hal/ios/input.mm` — `UITouch` events → hit-test the on-screen d-pad + A/B buttons → emit `EJ_BUTTONF_*` bitmask via `_HALSetJoystickButtons()`. Match the Android shim (`hal/android/input.cc`).
2. Enable the on-screen HUD that Android landed in `c20e56e` — same button layout, same TV-mode suppression conditional (default OFF on iOS; no TV mode).
3. Wire `viewWillDisappear` / `viewDidAppear` / `applicationWillResignActive` / `applicationDidBecomeActive` to `HALNotifySuspend` / `HALNotifyResume`. Events-during-suspend handling mirrors Android's `0b19119`.
4. **Verify:** Snowgoons plays in Simulator via touch: walk around, cameras cut, audio plays through CoreAudio. Send to background (Cmd-H in Simulator) and foreground again — game resumes without crashing. Demo-quality video artifact captured from Simulator for follow-up reference.

**Status (2026‑10‑01): implemented, CI‑unverified** (branch `worktree-agent-a13fd904ea2308381`, not pushed: the push was refused by the permission system).
- `hal/ios/touch_pad.{hp,cc}`: platform-independent layout, hit test, per-finger tracker and the touch-script parser. Unit-tested on Linux by `python3 -m pytest tests/test_ios_touch_pad.py`: 313 checks cover the arms and diagonals, A+B chords, drags, cancel, iPhone and iPad sizes and safe areas. The test also checks that the bits match `EJ_BUTTONF_*`.
- `hal/ios/input.mm`: `WFTouchHudView` is a UIKit overlay that draws the pad and receives the touches. The HAL bitmask is atomic, because the engine runs on its own thread.
- `native_app_entry.mm`: resign/disappear → suspend (`HALNotifySuspend`, release all touch bits, pause the display link); become-active/appear → resume. `HALPumpSuspendedEvents` stays a no-op on purpose (see `lifecycle.mm`).
- Deliberate differences from Android:
  - sizes are in points, clamped between 44 and 72 per cell, and placed inside the safe area;
  - the D‑pad corners give diagonals;
  - lifting a finger releases only that finger's button;
  - the HUD is a UIKit overlay rather than GL quads, and a held button is drawn brighter.
- Where the plan no longer matches the code: Android's hit test and HUD live in `native_app_entry.cc` and `android_window.cc`, not `input.cc`. The HUD therefore could not be a straight copy.
- Simulator verification (prepared, not run):
  - `simctl` has no tap command (assumed from its subcommand list). Instead, launch with `SIMCTL_CHILD_WF_TOUCH_SCRIPT='right@12+5,left@26+4'` (the `SIMCTL_CHILD_` pass-through is documented) or with `-WFTouchScript`. This plays the synthetic touches through `touch_pad` and the HAL, but it does **not** exercise UIKit touch delivery.
  - Assert the log lines `touch buttons 0x2000` / `0x4000`, `suspend (applicationWillResignActive)` / `resume (applicationDidBecomeActive)` around a trip out to Settings and back (`simctl launch … com.apple.Preferences`, then relaunch the app), and that the pid survives. Compare screenshots taken before and after the RIGHT hold.
  - `idb ui tap` (`brew install facebook/fb/idb-companion` + `pip install fb-idb`, coordinates in points per `hid.py`) is the option that would also exercise UIKit, at the cost of installing it on every run.

**Status update (2026‑11‑21, branch `feat/ios-touch-parity`): CI green on the simulator; real-device clauses not verified.** The touch controls are Android's (`hal/touch_controls.h`, plan: finding-your-way `docs/plans/2026-11-08-ios-touch-parity.md`). Codemagic `ios-simulator-chapter` build `6b01461c` (commit `70dfa1a3`, 14.3 min): `IOS IPHONE: OK`, `IOS IPAD: OK`, `TOUCH PARITY: MET`, `TOUCH PORTRAIT: MET`; the final build `6b014cd9` on `d6f6b7d7` is green with the same verdicts.
- **Touch moves the player: PASS (scripted and real taps).** The scripted walk (`WF_TOUCH_SCRIPT`, through the same pad code a finger uses) carries the player from the Temple compass to the Love portal on both devices (`love_frame_diff` 59.25 and 37.78). XCUITest real taps through UIKit now pass in all four cases (iPhone and iPad, landscape and portrait) in build `6b014cd9` (commit `d6f6b7d7`, 13.1 min). In the earlier build `6b01461c` the iPad landscape case failed: a 51 ms tap on C reached the app (`touch buttons 0x0004`) but ended between two engine frames, and the iOS HAL handed the engine only the current button state, so the card stayed open. The press latch (`a2b739fa`, `d6f6b7d7`; `hal/ios/press_latch.hp`, `hal/ios/input.mm`) now keeps a tap until the engine has read it; the iPad landscape tap was again short (65 ms) and the card closed (`ios-touch-ipad-app.log`: `touch buttons 0x0004`, `0x0000`, `touch reading off`).
- **HUD shows: PASS.** `ios-chapter-*-tour-*-full.png`; the XCUITest finds `wf.touch.A`…`D` and the stick.
- **Background and foreground without a crash: PASS.** A trip out to Settings and back gives `suspend (applicationWillResignActive)` and then `resume (applicationDidBecomeActive)`. The process is the same pid at the end, and the frame-rate check after resume reads `PASS … resume=True` on both devices.
- **Audio through CoreAudio: NOT VERIFIED.** The simulator guard in `hal/ios/audio.mm` is still needed. The new audio probe launches with `WF_IOS_SIM_AUDIO=1` and still aborts on both devices: `Initialize: RPC timeout. Apparently deadlocked. Aborting now.` That leaves a real device (Phase 5).
- **Fixed on the way.** `43d57146`: NSUserDefaults launch pairs no longer reach the engine. Before, `-WFTouchDiagnostics 1` became the starting level, so every XCUITest launch loaded level 1 and aborted. `5352441a`: the chapter run now waits for the simulator to settle, and reports a late screenshot as `TIMELINE LATE`. Build `6af19fcd` failed because its iPad simulator was too slow, which made the frame check compare a frame taken at the wrong moment. `70dfa1a3`: the HUD keeps its accessibility elements, so XCUITest can find them.

**Status update (2026‑12‑16): the window belongs to a scene.** Xcode 27.2 builds with the iOS 27 SDK, and UIKit then stops an app whose app delegate owns the window (`UIApplicationEvaluateRuntimeIssueForNoSceneLifecycleAdoption`): build [6b227827](https://codemagic.io/app/6aafa6886ab3f21cf431a6cb/build/6b2278276f8521433ba9bb6c) left four crash reports with it. `ios/Info.plist` now declares one scene, `WFSceneDelegate` in `native_app_entry.mm` makes the window, and one root view controller is reused if the scene reconnects. The log lines after a trip to Settings are now `suspend (sceneWillResignActive)` and `resume (sceneDidBecomeActive)`; the `applicationWillResignActive` names above are the old ones. The UI-test host app in `ios/uitests` has the same change; it has not been built since.

Build [6b228bdb](https://codemagic.io/app/6aafa6886ab3f21cf431a6cb/build/6b228bdbe67e14b052cf5059) (commit `5ffea4498`, 17.0&nbsp;min) is `IOS IPHONE: OK` and `IOS IPAD: OK`: the process is the same after a trip to Settings, and the frame rate restarts (`PASS FPS … resume=True` on both). The build before it, [6b228640](https://codemagic.io/app/6aafa6886ab3f21cf431a6cb/build/6b2286400e856c95cd0fbdc1), failed only the iPad's frame-rate check: Metal took 42&nbsp;s to start on that newly booted simulator (12&nbsp;s in the passing build), and the step left the app after a fixed 20&nbsp;s. The step now waits for the app's own log lines, with limits. Not verified: a real device, and the UI-test host app.

### Phase 4 — Apple Developer Program + signed IPA on Codemagic (**gated on $99 spend**)

This is the first phase that costs real money. Only start after Phase 3 is green and there's a working Simulator build worth pushing to hardware.

1. User enrolls in the Apple Developer Program ($99/yr individual). Enrollment typically takes 24–48h; can front-load paperwork while Phase 3 finishes.
2. Create a Development + Distribution signing certificate pair; create an App Store Connect app record + bundle ID (e.g. `com.worldfoundry.snowgoons`).
3. Upload certs + provisioning to Codemagic — their "automatic code signing" can manage this once the developer account is linked.
4. Extend `codemagic.yaml` with a release workflow: `-DCMAKE_OSX_SYSROOT=iphoneos` target, code-signing step, `xcodebuild -exportArchive` → signed `.ipa`.
5. **Verify:** Codemagic build artifacts include a signed arm64 `.ipa`. No TestFlight push yet — just confirm the file signs and validates with `codesign -v`.

### Phase 5 — On-device verification via collaborator's iPhone

1. TestFlight upload from Codemagic release workflow → App Store Connect processing → internal-tester invite to the collaborator's Apple ID.
2. Collaborator installs via TestFlight, runs snowgoons, reports back. Log file retrieval: bundle an on-device `wf.log` writer (parallel to the Android one) and have the collaborator AirDrop or email the log.
3. **MFi gamepad support** — `GCController` observers on `viewDidLoad`; map buttons/axes to `EJ_BUTTONF_*` via the same bitmask path as touch; OR into `_JoystickButtonsF`. Reason it lives here, not Phase 3: iOS Simulator's gamepad forwarding is flaky, so MFi can only be verified meaningfully on device. On-screen HUD auto-hides when a `GCController` is connected.
4. Lifecycle torture: lock/unlock, force-background 10×, phone calls interrupting. Confirm no Metal resource leaks, no crash on resume.
5. Second-level smoke test — pick any non-snowgoons level (`primitives.lev` / `whitestar.lev` are compiling per the `level-pipeline-proof` plan) to prove the load path isn't snowgoons-hardcoded.
6. Size matrix: IPA size (arm64) alongside APK and Linux binary — published in `docs/investigations/`.
7. **Verify:** Collaborator runs snowgoons on real hardware with both touch and (if they have one) an MFi controller; sends log + a short video. Lifecycle torture comes back clean.

## Critical files

| File | Change |
|------|--------|
| `codemagic.yaml` | **New** — at repo root. Two workflows: `ios-simulator-debug` (Phases 0–3) and `ios-device-release` (Phases 4–5). |
| `wfsource/source/hal/ios/` | **New** — 6 files mirroring `hal/android/` (see Phase 1 step 1). |
| `wfsource/source/gfx/glpipeline/backend_metal.mm` | **New** — Metal implementation of `RendererBackend`. |
| `wfsource/source/gfx/glpipeline/shaders.metal` | **New** — MSL port of `backend_modern.cc:58-116`. |
| `wfsource/source/gfx/renderer_backend.hp` | No change expected — interface is already backend-agnostic. |
| `wfsource/source/gfx/gl/mesa.cc` | No change (Linux-only); iOS gets its own surface source in `hal/ios/`. |
| `CMakeLists.txt` | **Extend** — add `elseif(IOS)` branch parallel to `if(ANDROID)` (lines 26–35, 51–57, 66–86, 372–379, 413–424). |
| `ios/` | **New** — Xcode project wrapper, `Info.plist`, launch storyboard, asset copy-files phase. Template cribbed from `android/` layout. |
| [docs/plans/2026-04-16-ios-port.md](2026-04-16-ios-port.md) | **Replace** — supersede with the Codemagic-era plan (this file). |
| `wf-status.md` | **Update** — flip the row from "Backlog — blocked on lack of a Mac" to "In progress — Codemagic-driven". |

## Reused from existing code

- `wfsource/source/hal/asset_accessor.hp` — `AssetAccessor` interface. NSBundle impl goes next to it in `hal/ios/`.
- `wfsource/source/hal/android/lifecycle.cc` — atomic `HALIsSuspended` pattern, copy-adapt.
- `wfsource/source/hal/android/audio.cc` — miniaudio init pattern (CoreAudio backend auto-detects).
- `wfsource/source/gfx/glpipeline/backend_modern.cc` — the shader source to port (GLSL → MSL) and the `RendererBackend` method shape to mirror.
- `android/app/src/main/java/...LogViewerActivity.java` — on-device log viewer pattern; iOS equivalent is a read-only `UITextView` over the same `wf.log` file.
- On-screen HUD layout from commit `c20e56e` — d-pad + A/B button hit-rects; straight copy.

## Open questions

- **Minimum iOS version.** Metal available since iOS 8; modern Metal features (argument buffers, etc.) need iOS 11+. Recommend iOS 13 floor — covers 95%+ of devices still in use and sidesteps deprecated API surface. Confirm when we have a collaborator device OS version.
- **Frame capture without desktop Xcode.** Codemagic doesn't help here. Options: (a) collaborator's Mac if they have one, (b) defer GPU profiling entirely for v1, (c) capture via `MTLCaptureManager` to a file on device for later analysis.
- **Audio on iOS.** miniaudio picks up CoreAudio automatically; engine-path audio (level music via `gMusicPlayer->play()` from C++) works. But **with Forth-only on mobile, there's no scripting path to trigger SFX** — the current audio API is Lua-closure-only (`scripting_lua.cc`), and Lua isn't built on iOS. snowgoons' music plays but script-triggered SFX are silent until the mailbox-wired-audio plan ([audio-mailbox-api](deferred/2026-04-17-audio-mailbox-api.md)) lands. Same limitation Android ships with today. **Correction (2026‑10‑01): the SFX half of this is stale.** `SfxLibrary` landed on 2026‑05‑16, and a script in any engine plays a sound by writing mailbox 3017 (`actor.cc:1694`), so Forth-only mobile can trigger SFX. The real gap is that a level cannot carry its own sound files, see [the SFX plan](2026-10-01-sfx-without-lua.md). Only music control is still Lua-only.

## Out of scope

- App Store public distribution (TestFlight is the ceiling for v1).
- iPad-specific UI (landscape-locked iPhone letterbox only; iPad just runs that).
- Haptics, gyro, camera, mic.
- Adaptive orientation / responsive layout.
- Standalone Vulkan backend.
- ANGLE-as-backup path — implement only if native Metal hits a real wall.
- Automated test coverage on iOS (parallel to Android — none yet).

## Verification matrix (how we know each phase is done)

| Phase | Verification artifact | Source of truth |
|------:|------------------------|------------------|
| 0 | Codemagic log shows CMake error about missing iOS HAL | Codemagic build run |
| 1 | `.app` launches in Simulator, no crash on `HALGetAssetAccessor` | Codemagic artifact + Simulator log |
| 2 | snowgoons first frame renders in Simulator | Golden-image diff vs. Android frame 1 |
| 3 | snowgoons plays end-to-end in Simulator with touch + audio — **logic PASS on Linux (576 checks); Simulator: touch, HUD, resume PASS (Finding Your Way chapter, build `6b01461c`); audio NOT verified (simulator CoreAudio still deadlocks)** | Codemagic `ios-simulator-chapter` artifacts; `tests/test_ios_touch_pad.py` |
| 4 | `codesign -v` on the release IPA passes | `.ipa` in Codemagic artifacts |
| 5 | Collaborator runs snowgoons on iPhone; `wf.log` returned; lifecycle torture clean | Video + log from collaborator |
