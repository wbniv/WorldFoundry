# Cloudgate Gompa loading screen

## Generalize to every level (2026-12-07)

Will wants loading-screen capability for every World Foundry level, with Gompa first. Selecting concept art for every Aquarium and 3D Clocks level is later work.

Associate optional artwork and presentation metadata with each level's stable identifier, so a bundle containing many levels can show the appropriate screen for each. Standalone levels should use the same metadata. The host must access the artwork before the engine initializes the level, independently of ordinary PERM assets. The exact IFF layout and standalone distribution require design and verification; a host catalog and separately packaged image can prove the first implementation without deciding that layout prematurely. A missing image falls back to an ordinary indeterminate loading state. Progress is generic; artwork and style are per level, with waving flags for Gompa.

```mermaid
flowchart LR
    A[Selected level ID] --> B[Loading-screen catalog]
    B --> C[Optional per-level artwork]
    B --> D[Start load generation]
    D --> E[Measured or unknown progress]
    C --> F[Platform loading UI]
    E --> F
    E --> G[First complete frame presented]
    G --> H[Dismiss matching screen]
    F --> H
```

The former `/tmp/wf-gompa-mipmap-production` worktree and its uncommitted engine bridge are no longer present (the worktree's last version of this plan is kept as [worktree-plan-2026-12-07.md](2026-12-06-gompa-loading-screen/worktree-plan-2026-12-07.md)). The main checkout retains an earlier Android view and host stubs, but lacks the engine callbacks; those stubs alone are not a functional loading screen. Reimplement the previously approved generic start, progress, cancellation and first-presented-frame bridge against mainline, add tests, and ensure the complete implementation and build inputs are tracked and committed before temporary worktree cleanup. Preserve unrelated local edits. Android is the first complete host; other backends need their own presentation integration and checks.

The previous cast1 test showed that a single animation timer reduced overlay draw callbacks to about 15 FPS, with approximately 0.25 seconds of observed startup overhead relative to the mean of two no-art runs; run-to-run variation was substantial. Recreate that change, verify actual visibility, progress, first presentation and cancellation, and repeat the matched test. Do not represent an asset count as overall progress.

**Recovery progress:** the engine start, permanent-asset progress, cancellation and Android successful-swap notifications and JNI forwarding have been reintroduced in the main checkout. The Android view selects optional `loading/<level-id>.png` assets by level ID and shows a neutral screen when absent; Gompa uses its existing artwork and flag treatment. A lifecycle unit test and loading-state tests pass, and the Clocks release APK builds. These changes are not yet committed. Cross-platform presentation, durable asset packaging and the remaining device checks are open.

**Cast1 recovery check:** J‑a5c60381462a reported artwork drawing, asset progress from 0/13 through 13/13, successful presentation and a completed-indicator draw at 15.3 view draws per second. The idle capture shows the loaded scene. J‑f672db0951ca recorded only after the scene had loaded, so it does not verify the loading artwork's actual visibility. Failure, cancellation, rotation, fallback art and touch devices still require device checks. The full Clocks APK was queued for installation after the isolated test. Recoverable host startup errors now have an exit path; an engine process abort cannot display an in-process error.

**Fallback check:** J‑0a872dd7b969 loaded Minute Machine with no `loading/minute_machine.png`; the host drew the fallback, reported 0/5 through 5/5 and received the successful presentation callback. This confirms that path did not crash in this run, not its visual appearance. Both device checks restored the full Clocks APK. Commit `1e08e3ec8` retains the recovery implementation; visual acceptance, lifecycle failure/cancellation and touch-device checks remain open.

**Levels with art (2026‑12‑11):** Cloudgate Gompa (`gompa-loading.png`, waving flags) and Yule Lads' Cove (`loading/iceland_cuckoo_village.png`, plain bar; [its plan's "Loading screen"](2026-12-02-icelandic-cuckoo-village.md#loading-screen-20261211)). The pairs are the `clocksLoadingArt` list in `android/screensaver/build.gradle.kts`, and the HOWTO's [Loading screens](../howto/combine-levels-chooser-and-screensaver-launch.md#loading-screens) table mirrors it. Every other Clocks level shows the neutral screen.

**Load time and what the count covers (2026‑12‑11).** The `0/N` to `N/N` count covers only the permanent-asset loop. On Android most of a late level's load came *before* it: the APKs held `cd.iff` deflated, and every backward `AAsset` seek re-inflated the bundle from byte 0. Gompa (L16 of the 19-level pack, J‑80cb83f4a1ae) spent 0.96&nbsp;s in its level header and 9.67&nbsp;s before `assets=0/7`, and the replay model predicted both. Bundles are now stored (A1, `androidResources.noCompress += ".iff"`; [the Yule Lads' Cove plan's Load time](2026-12-02-icelandic-cuckoo-village.md#load-time-20261211) and the [level guide](../level-building.md#load-time-on-android-bundle-compression-and-level-position)). After A1 the uncounted phase is expected to be a fraction of a second, so the flags will move only briefly before the first frame. **Settled 2026‑12‑12:** of the 8.25&nbsp;s that the 2026‑12‑07 one-level Gompa build spent *inside* its 0/13 to 13/13 count ([investigation](../investigations/2026-12-07-gompa-startup-performance.md)), about 1.8&nbsp;s was mip-restore rewinds in the then-deflated bundle. The remaining about 5.5&nbsp;s is the two large texture pages being converted and uploaded, whatever the storage or read path. The measurements are cast1 probes of that day's level on the old and the A2 engine, deflated and stored, in [the Yule Lads' Cove plan's A2 section](2026-12-02-icelandic-cuckoo-village.md). A2 (2026‑12‑12) reads PERM with one forward read and uploads the mip levels from memory.

**Other platforms, proposed:** retain the shared loading-generation contract and add the equivalent render-completion notifications to the desktop GL swap and Apple Metal presentation paths. GLX's swap call does not itself prove physical scanout, and Metal submission and completion are distinct; label and test each backend's actual guarantee. Each host still needs a UI that can present while the engine loads, plus cancellation, failure, orientation and context-loss tests. The currently approved recovery only restored the prior Android engine changes; these additional backend engine changes require explicit permission under `AGENTS.md` before implementation.

**Apple/desktop follow-up, 2026-12-07:** Will approved the desktop GL and Apple Metal presentation-path changes and requested Mac and iOS verification on CodeMagic. The new GLX notification denotes swap submission; Metal reports successful completion of a drawable command, not physical scanout. The Linux build and lifecycle unit test pass. The CodeMagic iPhone/iPad simulator and Mac workflows now check the lifecycle state machine and, when a real drawable is available, the first-frame event; their results remain pending.

CodeMagic builds for commit `d78179992` were accepted: iOS simulator `6b16bb92d584ae4aa9d2c539` and Mac `6b16bb9332e853ebfa14d8de`. They were waiting/queued before the first build-machine step at the last check. Acceptance does not establish that they built or that an overlay is visible.

The notification does not itself create a loading screen on those platforms. Will confirmed that the existing request authorized the native-host changes as well. The iOS host now marshals loading generations to a UIKit overlay on its main thread; the macOS host uses a Core Animation overlay and flushes layer transactions while the engine loads on the main thread, without pumping input events. Both use an optional per-level stable-ID manifest and separately bundled images; a one-entry manifest also supports standalone levels. These implementations are not yet validated on Apple devices. Add UI, progress, cancellation, background/resume, and first-frame tests; a successful Metal command alone does not verify visible artwork.

The first iOS CodeMagic build failed at CMake configuration because the runner's current Xcode supports Simulator deployment targets starting at iOS 15 while the workflow selected 13. The Simulator workflow now selects 15 and the target honors the configured deployment target; the default device target remains 13. Re-run CodeMagic and report its result rather than treating the earlier accepted job as a pass.

The host overlays and the Simulator target correction are committed and pushed as `c9c786c59`. Updated CodeMagic jobs are Mac `6b16c987b75ad411c31fabfa` and iOS `6b16c988cb1ed71b99d68375`; both were still waiting or queued before provisioning at the last check. CI packages a per-level Gompa artwork fixture and enables a bounded capture-only loading hold; normal launches do not incur that hold. The CI screenshots, overlay logs and first-frame traces must be inspected before claiming either platform passes.

**Apple results, 2026‑12‑16: the loading picture shows on the Mac, the iPhone and the iPad.** Two causes had kept it off, neither in the overlay code:

- **Mac: the picture list was never packed into the app.** CMake's Ninja and Makefile generators treat `*.manifest` as a Windows manifest and skip it, so `loading-ui: shown` said `art=no`. [`cmake/loading-assets.cmake`](../../cmake/loading-assets.cmake) marks the files so that every generator copies them; [`tests/test_apple_loading_assets.py`](../../tests/test_apple_loading_assets.py) fails without it. Build [56](https://codemagic.io/app/6aafa6886ab3f21cf431a6cb/build/6b227c7ef480bc923a7894f5) says `art=yes`, and [6b2281c9](https://codemagic.io/app/6aafa6886ab3f21cf431a6cb/build/6b2281c9f43b99ef37bf880a) passes every step ([screenshot](../diagnostics/apple-loading-2026-12-16/mac-loading-screen.png)).
- **iOS: the app stopped at launch, before any picture.** Codemagic's image moved to Xcode 27.2, and UIKit stops an app built with the iOS 27 SDK whose app delegate owns the window. The window now belongs to a scene (see [the iOS plan](2026-04-21-ios-port-codemagic.md)). The step had hidden this since 2026‑12‑07: it returned at the first missing log line, before it saved the crash report.

iOS build [6b228bdb](https://codemagic.io/app/6aafa6886ab3f21cf431a6cb/build/6b228bdbe67e14b052cf5059) (commit `5ffea4498`, 17.0&nbsp;min) is `IOS IPHONE: OK` and `IOS IPAD: OK`: `loading-ui: shown … art=yes`, then `presented`, then `removed` on both ([loading picture and game, iPhone then iPad](../diagnostics/apple-loading-2026-12-16/ios-loading-and-game.png)). All of this is on simulators and Codemagic's Mac; no real iPhone or iPad has run it.

The previous `task build-clocks-apk` font failure came from `scripts/clock_dependencies.py` making an external font path relative to the repository root. Absolute external dependency paths are now retained, the dependency tests pass, and the bundle progressed past the prior failure. A separate missing Gradle lint dependency on the artwork-copy task was corrected; release packaging succeeded.

**Implementation in progress · 2026-12-06**

Show the existing yak caravan concept art as soon as Cloudgate Gompa is selected and keep it visible until the first complete level frame is presented. Show a progress bar over the image while the level loads. The layout should be legible on cast1 and comfortable on the Pixel and tablet.

The artwork is the bridge view from the original concept, with the yak caravan in the foreground. Its wide composition leaves room for a dark translucent panel along the lower edge. The selected bar is the waving prayer flags, option 01.

![Yak caravan concept art, looking toward the monastery](2026-12-02-himalayan-monastery-cuckoo-village/bridge-view.png)

## Animated studies

[Open the animated mockups](2026-12-06-gompa-loading-screen/animated-mockups.html) to compare prayer flags, prayer wheels, snow peaks, ten wind ribbons and a rising cloud sea. Drag the progress slider or play the simulated load. The prayer wheels spin continuously even while the progress value is held still. The flag cloth also flutters independently of progress.

**Snow peaks (10)** uses a stationary mountain outline as its track. Snow covers more of the outline from left to right as loading advances. The original thumbnail made that relationship unclear; the animated study shows the revealed section against the unfilled ridge.

**Wind ribbon (20)** has ten studies, from a single red streamer to five parallel colours, a woven band, a white scarf, paired streamers and a fringed banner. They differ in shape, colour, width and motion.

**Rising cloud sea (31)** progressively covers the scene from the bottom upward. Progress is the sum of the composited cloud opacity across the image, divided by the image area: 0% leaves every pixel clear, 50% has the same total opacity as covering half the scene completely, and 100% covers the whole scene completely. Overlapping translucent layers contribute their resulting opacity rather than being counted twice. Multiple drifting alpha layers create a soft, irregular moving edge, and continue moving when progress is paused. The mockup calibrates the cloud height against the accumulated opacity so the slider represents coverage rather than a simple height.

## Thirty progress bar variations

Each mockup shows the same artwork and a bar at approximately 60%. The captions explain what advances. These are design studies.

![Thirty loading bar concepts shown over the yak caravan artwork](2026-12-06-gompa-loading-screen/progress-variations.svg)

1. **Prayer flags** — colours brighten along a hanging cord.
2. **Yak caravan** — a yak moves along a mountain trail.
3. **Bridge planks** — the bridge fills plank by plank.
4. **Prayer wheels** — brass drums light in sequence.
5. **Mountain ridge** — sunlight travels along the peaks.
6. **Stone stair** — steps appear up the mountainside.
7. **Woven sash** — dyed threads fill a textile band.
8. **Cloud clearing** — pale clouds clear along the track.
9. **Bell and cord** — a brass bell moves along its cord.
10. **Snow peaks** — snow highlights travel along the ridge.
11. **Temple roof** — gold roof tiles illuminate in sequence.
12. **Carved timber** — carved blocks brighten on a wooden beam.
13. **Mani stones** — stones fill a path.
14. **Yak hoofprints** — pairs of tracks appear in the snow.
15. **Butter lamps** — small lamps kindle in a row.
16. **Waterfall** — water flows through a stepped channel.
17. **River stones** — turquoise current advances past stones.
18. **Pack bundles** — caravan bundles accumulate.
19. **Mala beads** — amber beads fill from left to right.
20. **Wind ribbon** — a cloth ribbon unfurls.
21. **Chorten path** — small chortens appear along the route.
22. **Window lights** — monastery windows light one by one.
23. **Gold brocade** — gold diamonds advance across red cloth.
24. **Sunrise horizon** — a sun advances over the peaks.
25. **Rope bridge** — the woven bridge rope brightens.
26. **Woodblock border** — coloured blocks fill a carved frame.
27. **Mountain contours** — a contour line crosses the ridge.
28. **Yak bells** — small brass bells light along a strap.
29. **Footpath cairns** — stone cairns appear along the path.
30. **Cloud and moon** — a moon travels through a clearing sky.

## Display and progress

- Show the image and the chosen bar before starting the native level load. Keep the monastery and foreground yak visible in landscape. On portrait devices, use a crop that keeps both visible, or letterbox the original when necessary.
- Report measured progress from actual loading work, including asset reads, texture uploads and remaining level initialization. Audit the loader to choose a consistent denominator and prevent backwards movement. Where a stage cannot provide a meaningful fraction, show its name with an animated activity state until measurable work resumes. Do not advance the indicator on a timer.
- Signal the first successful **level-frame presentation**, not merely surface creation or an arbitrary buffer swap. Remove the artwork after that signal on the UI thread. If startup fails, replace the indicator with an error and a way to return. Respect Dream dismissal, Back and touch input during loading.
- Provide a still image and a quiet, low-motion bar. The indicators may animate gently, but their position must follow actual progress. The final 100% state must not delay the first frame.

## Implementation

**Selection, 2026-12-06.** Will chose **01, waving prayer flags**. Keep the flag tops attached to the cord while the cloth waves continuously, including when progress does not change. Fill the flags according to measured load progress. The other animations are design studies and are not part of this implementation.

The Android view is prepared in `android/screensaver/src/main/java/org/worldfoundry/screensaver/GompaLoadingView.java`, and the Clocks asset build copies the existing concept artwork. The view accepts a fraction or an unknown-progress state. It waves the flags while progress is held still, fills completed flags in colour and shows a numeric percentage when known. `TankPlayer` has level-aware handlers for showing, updating and removing the overlay, including cleanup on stop. `LoadingProgress` retains the highest measured fraction across unknown phases; `LoadingGeneration` rejects stale, duplicate, cancelled and finished generations, and posted callbacks are also guarded by a player lifecycle epoch. `task test-screensaver-loading-state` exercises both helpers. Android Java compilation and the Clocks asset merge passed; a repeat asset merge was up to date. These host changes and this plan are currently **uncommitted in the main checkout**. Native loading events are not connected to the handlers, so the overlay does not appear in a running screensaver.

**Worktree and history check:** the registered worktrees, the newer `gompa-mipmap-production` branch and locally available branch history were searched for the loading-progress and first-frame bridge. No implementation was found there as of this check. `dream_host.cc` has a `rotationLoaded` callback, but it records successful rotation selection; it does not report load progress or first presentation. `TankPlayer.nativeRun` is currently static and does not pass the player instance needed by its prepared callbacks. The newer mipmapping engine work is already on `origin/2026-new-level`; integrate against that current engine rather than copying older main-checkout files over it. The main checkout also contains unrelated local changes, and another agent is working on the separate level sweep; do not overwrite or duplicate those changes.

### Loading lifecycle and threading

The diagrams below describe the **proposed implementation**, not hooks that already exist.

```mermaid
flowchart TD
    A["Level selected<br/>pinned, chooser, or rotation"] --> B["Assign load generation<br/>and identify level"]
    B --> C{"Gompa?"}
    C -- Yes --> D["Show yak artwork<br/>and waving flags"]
    C -- No --> E["Clear any previous<br/>Gompa overlay"]
    D --> F["Load and initialize level"]
    E --> F
    F --> G{"Work total<br/>known?"}
    G -- Yes --> H["Report measured<br/>completed / total"]
    G -- No --> I["Show indeterminate<br/>loading state"]
    H --> J["Level ready to draw"]
    I --> J
    J --> K{"Complete level frame<br/>successfully presented?"}
    K -- No --> K
    K -- Yes --> L["Remove matching overlay"]
    F -. "Failure / cancel / stop" .-> M["Invalidate generation<br/>and clean up or show error"]
```

```mermaid
sequenceDiagram
    participant UI as Android UI thread
    participant Host as Android host / JNI
    participant Game as Engine / level loader
    participant GL as Renderer / EGL
    UI->>Host: Start player or select next level
    Host->>Game: Start load with selected level
    Game->>Host: Started(generation, level)
    Host-->>UI: Post artwork for matching level
    loop Actual loading work
        Game->>Host: Progress(generation, phase, completed, total?)
        Host-->>UI: Post current measured or unknown state
    end
    Game->>Host: Ready(generation)
    Game->>GL: Render complete level frame
    GL->>Host: Successful presentation(generation)
    Host-->>UI: Remove matching overlay
    Note over UI,GL: Cancel, stop or replacement invalidates the generation;
    Note over UI,GL: queued events from older generations are ignored.
```

```mermaid
flowchart LR
    subgraph Engine["Platform-neutral engine events"]
        S["Selection + generation"] --> P["Measured loading phases"]
        P --> R["Ready to draw"]
    end
    subgraph Rendering["Platform presentation"]
        R --> D["Complete level draw"]
        D --> Swap["Successful presentation"]
    end
    subgraph Android["Android implementation"]
        JNI["Host / JNI bridge"] --> View["UI-thread loading overlay"]
    end
    S --> JNI
    P --> JNI
    Swap --> JNI
    Other["Desktop / Apple host hooks<br/>implementation and checks tracked separately"] -.-> S
    Other -.-> Swap
```

The progress indicator distinguishes a measurable overall fraction from a phase whose total is unknown:

```mermaid
stateDiagram-v2
    [*] --> Unknown: load starts / total unavailable
    Unknown --> Measured: meaningful completed and total available
    Measured --> Measured: actual completed work increases
    Measured --> Unknown: next phase has no reliable total
    Unknown --> Ready: initialization complete
    Measured --> Ready: initialization complete
    Ready --> Presented: first complete level frame presented
    Unknown --> Cancelled: stop / replacement / cancellation
    Measured --> Cancelled: stop / replacement / cancellation
    Ready --> Cancelled: stop / replacement / cancellation
    Unknown --> Failed: load error
    Measured --> Failed: load error
    Ready --> Failed: presentation or initialization failure
    Presented --> [*]: remove matching overlay
    Cancelled --> [*]: invalidate and clean up
    Failed --> [*]: show error and allow exit
```

```text
selected level (pinned / chooser / rotation)
     │
     ├─ new monotonically unique load generation + level identity
     ├─ Android main thread shows Gompa artwork and unknown-progress flags
     ├─ engine worker reports real work, or an unknown-total phase
     ├─ level initialization completes → generation is ready to draw
     ├─ successful swap of that generation's complete level frame
     └─ Android main thread removes only that generation's overlay

stop / dismissal / failure / replaced level ──► invalidate generation
late events from an invalid generation ───────► ignore
```

- The engine-facing event contract should carry the **load generation**, selected level identity, phase, completed and total units when the total is known, and distinct ready, presented, cancelled and failed outcomes. A generation is valid only for its own load; it must remain unique across stop/restart and rotation. Register and clear the observer with a lifetime that cannot leave dangling JNI references or invoke a Java object after its player has stopped.
- `loadingStarted`, `loadingProgress` and `loadingFinished` currently post to the UI thread; wire a real native callback bridge and test ordering when the start, progress and finish posts race with cancellation or the next load. A started event for a non-Gompa level must clear a prior Gompa overlay without showing Gompa artwork. Pinned Gompa should show art before the blocking native load, including library/surface setup where feasible; rotation must wait until the next identity is known.
- Report progress only from **actual** work whose denominator and units are defined. Read bytes or completed assets may be reported where the total is known; texture uploads and actor initialization must not be silently counted as completed until they happen. If phases cannot share an honest overall denominator, use an indeterminate state or explicitly labeled phase progress instead of treating phase-local fractions as overall progress. UI monotonic clamping is a safeguard against regressions, not a substitute for a valid denominator. Do not report 100% until all measured work is finished; remove the view promptly on the first presented frame.
- A successful `eglSwapBuffers` is a candidate only after the matching generation is ready and has actually rendered its first complete level frame. An old frame, chooser, EGL setup swap, failed swap, context-loss recovery or surface recreation must not dismiss the new overlay. The player must be able to stop or handle Back/touch while loading; failure should show a useful error and an exit path rather than leaving the art indefinitely.
- Keep the observer and event definitions platform-neutral. Android may implement the first UI and bridge, but explicitly document which desktop and Apple backends provide presentation and progress events and which remain unimplemented; do not imply cross-platform completion from Android tests.

### Verification gates

1. Unit-test progress monotonicity, unknown totals, malformed values, generation replacement, cancellation, failure and late or out-of-order events. Test the engine hook with fake observers and successful versus failed/irrelevant swaps. Confirm no events refer to a destroyed player.
2. Rebuild the level and Clocks APK from the current sources with actual artwork dependencies. Confirm an unchanged second build skips the art copy and dependent bundle rebuild. Record source and APK hashes.
3. On cast1 use a coordinator-owned session for cold and warm pinned starts, rotations into and out of Gompa, cancellation, failure and surface recreation. Capture real loading animation and measure time to artwork, time to first level frame, presented FPS during the transition, and memory; use actual event logs to verify progress and ordering. Restore the prior app and device state.
4. Repeat the relevant interaction and orientation checks on Pixel and tablet: portrait and landscape layout, touch, Back and Dream dismissal. Record inaccessible or unavailable devices separately; a desktop or cast1 pass does not prove touch behavior.
5. Update the Clocks HOWTO, per-level loading-art mapping and dependency guidance; preserve the artwork source and provenance. Record unsupported platforms, open results and raw evidence without claiming the feature complete before the above checks pass.

### Work remaining

- Connect `TankPlayer`'s overlay handlers to native loading events. Show Gompa's overlay before loading starts for a pinned launch and when a random rotation selects Gompa. Verify touch, Back and Dream dismissal, and reject callbacks from a cancelled or previous level.
- Add engine loading and first-frame events and forward them through the Android host. Use actual completed and total units when known. Show an indeterminate loading state while totals are unknown; never invent progress from elapsed time. Signal completion only after the selected level's first successful presented frame.
- Rebuild the Clocks bundle and APK with the artwork and updated engine. Verify pinned launch, random rotation in both directions, a cancelled load, surface recreation and an error path. Test cast1, Pixel and tablet in landscape and portrait. Record the first-artwork time, first-frame time and presented FPS during the transition, and inspect the actual animation.
- Update the Clocks HOWTO and build dependency documentation with the art source, loader events and per-level mapping. Confirm a no-change build skips the asset copy and bundle rebuild.

The proposed engine hooks are:

1. In `game.cc`, announce each selected level and a fresh load generation immediately before constructing its `Level`, including rotations. Mark that generation ready after construction completes. Notify failure or cancellation and invalidate the generation on exit.
2. In `level.cc` and `asset/assets.cc`, report completed and total work at real loading boundaries. Start with counts or bytes that the loader actually knows. Send an unknown-total state for work without a reliable denominator. Dispatch progress at a bounded rate and keep callbacks independent of Android.
3. In `gfx/gl/android_window.cc`, notify the host after the first successful `eglSwapBuffers` for a ready generation. Keep the loading overlay up if the swap fails or the surface is recreated. Other backends provide the equivalent presentation signal.
4. In `android/screensaver/src/main/cpp/dream_host.cc`, bridge those callbacks to `TankPlayer`. The Java player creates the overlay for Gompa, posts progress to the UI thread and removes it on the matching first-frame event. Ignore late events from prior generations. Rotation selection must identify the next level before displaying artwork.

These hooks change World Foundry engine code. The repository's engine-change permission rule requires Will's explicit approval before implementing them.

1. **Measure the black interval.** Record timestamps for the host request, first artwork display, surface creation, EGL initialization, level selection, asset load and first presented level frame. Capture cast1 and a touch device. Identify work that occurs before the host can show its overlay, including native library initialization.
2. **Prepare the art.** Add an appropriately sized copy of the bridge concept to the Clocks assets with source and build dependencies. Make landscape and portrait layouts that preserve the yak and monastery. Measure compressed package size, decoded memory and GPU use separately from cast1's 64 MB engine arena. Reuse the existing art.
3. **Show the overlay.** In the Android screensaver host, add a view above the TankPlayer surface for Gompa. Show it before the player thread calls nativeRun. Keep UI updates on the main thread. Handle surface recreation, stop, errors, settings preview, Dream startup and random rotation without leaving a stale overlay or showing Gompa art for another clock. Add a per-level loading-art mapping so other clocks can adopt it later.
4. **Expose progress from the engine.** Define a small lifecycle contract with a load identity, phase, completed and total units when known, failure and first-frame-presented events. Instrument Level and AssetManager at their actual work boundaries, including permanent and room assets. JNI should forward throttled snapshots without blocking the render thread. Reset the identity for each rotation and ignore late events from a previous load. A successful eglSwapBuffers in android_window.cc is a candidate presentation hook; verify that the swap contains the first fully initialized level frame before dismissing the overlay.
5. **Other platforms.** Keep loading events independent of Android UI. Provide a platform hook for desktop and Apple hosts, with the same first-frame and progress semantics. Implement the Android Clocks path first and record desktop and Apple implementation and verification separately.
6. **Verify.** On cast1 measure time to artwork, time to first level frame and visual continuity for cold and warm starts. Check random rotation into and out of Gompa, cancellation, failure and surface loss. On Pixel and tablet check portrait and landscape, touch dismissal and preview. Capture a video showing real bar updates and transition. Confirm no new black frame and compare load duration and memory with the current build.

The existing host creates the render thread and invokes nativeRun from TankPlayer, while engine level construction has a placeholder comment for a loading screen. Progress and first-frame signaling need engine and host changes. The repository's engine-change permission rule applies before those changes are made.
