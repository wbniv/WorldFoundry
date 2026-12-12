> **Archived copy, 2026‑12‑12.** This is the plan as it stood in the `/tmp/wf-gompa-mipmap-production` worktree
> when the 2026‑12‑07 cleanup removed it (kept in `.worktree-preservation/gompa-mipmap-production.tar.gz`). The
> [current plan](../2026-12-06-gompa-loading-screen.md) was rewritten from it on mainline. 13 lines below appear in
> no mainline version: Will's cast1 feedback (the first indicator stopped near 50% and the start felt longer), the
> first matched timing (16.144, 17.540 and 16.367 s to presentation), the worktree history check, and the record
> that Will approved the loading-event engine changes on 2026‑12‑07. The engine bridge it describes was
> reimplemented on mainline in `1e08e3ec8`. Its relative links point at files beside the original plan.

# Cloudgate Gompa loading screen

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

The Android view is in `android/screensaver/src/main/java/org/worldfoundry/screensaver/GompaLoadingView.java`, and the Clocks asset build copies the existing concept artwork. The view accepts a fraction or an unknown-progress state. It waves the flags while progress is held still, fills flags according to measured progress and labels the percentage **Loading assets**. `TankPlayer` shows it early for a pinned Gompa launch and receives generation-checked events from the Android native bridge for selected levels and rotations. `LoadingProgress` retains the highest measured fraction across unknown phases; `LoadingGeneration` rejects stale, duplicate, cancelled and finished generations, and posted callbacks are also guarded by a player lifecycle epoch. `task test-screensaver-loading-state` exercises both helpers.

The approved engine implementation is in the `gompa-mipmap-production` worktree. `loading_events.h` owns the platform-neutral lifecycle; `game.cc` starts a generation, marks it ready, marks a complete level draw and cancels unfinished loads. Permanent asset processing reports actual completed and total asset counts; reading and remaining initialization remain indeterminate. Android signals presentation only after the matching complete draw and a successful EGL swap, then forwards it to `TankPlayer`. Known startup failures display an exit message; an engine process abort cannot be recovered by this overlay. Other platforms have not yet wired presentation events or loading UI. `task test-loading-events` passes the lifecycle checks, the isolated Android release APK builds, and an unchanged rebuild leaves the art copy, asset merge and package up to date. The desktop Gompa pause regression also passes. Cast1 job J‑a87916d61bf1 showed the artwork, reported real asset progress and removed it after a successful level frame; the device was restored. Rotation, failure, cancellation and touch-device acceptance are **not yet verified**. These changes are uncommitted.

**Cast1 feedback and follow-up:** Will observed that the first live indicator ended around 50% and that the level seemed to take much longer to start with the title screen. The first trace confirms that updates stopped at 7/13 assets because the throttle suppressed the final samples; it recorded 17.4 seconds from the launcher log to the first view, versus 15.9 seconds in an earlier unpaired run. Those two different runs do not establish the cost of the overlay. The final asset count is now always sent, and the presented event fills the indicator for one UI frame. A revised version requests invalidation of the flag region at a target 15 draws per second while loading; Android may redraw more than the requested region, so measure its actual cost and UI draw FPS and verify the animation is still acceptable. Cast1 job J‑24eb30b687e1 compares the original overlay against otherwise identical APKs with the artwork omitted, in off/on/off order. J‑640b1a15a8f8 queues the same comparison for the revised version. Keep the loading screen's cost and any remaining delay explicit.

The first matched comparison measured launcher log to first successfully presented level frame: 16.144 seconds without artwork, 17.540 seconds with the original animation, and 16.367 seconds without artwork. The artwork run was about 1.28 seconds slower than the mean of the surrounding runs (about 7.9%); this is one sequence, not a statistical estimate. The only non-signature APK entry changed for the comparison was the omitted artwork. After the loading screen had gone, the measured level ran at 29.14, 29.47 and 29.97 FPS respectively; these are scene measurements after warmup, not animation FPS. Evidence: `docs/diagnostics/2026-12-07-gompa-loading-ab/`.

The revised animation comparison J‑640b1a15a8f8 measured 16.155, 17.156 and 15.647 seconds to presentation in off/on/off order: still about 1.26 seconds of overhead relative to the surrounding mean. Its view logged 27.1 draw callbacks per second despite the intended 15 FPS target, and the final asset count and completed indicator were observed. Evidence: `docs/diagnostics/2026-12-07-gompa-loading-optimized-ab/`. The redraw optimization therefore needs further work.

Actual pre-progress APK comparison J‑2a4c821893b2: the packed level bytes have the same SHA-256 in both builds. The shared launcher-to-view log marker measured 15.603 seconds before, 16.745 seconds with the revised progress screen, and 15.770 seconds before again. In the new build, actual successful presentation occurred at 17.069 seconds, 0.324 seconds after the view marker; the old APK has no equivalent presentation event. These are individual runs of the immediately preceding mipmapped build, and do not establish the time for an older pre-mipmap build, warm in-process rotation, or a different launch path. Evidence: `docs/diagnostics/2026-12-07-gompa-loading-before-comparison/`.

**Worktree and history check:** before implementation, the registered worktrees, the newer `gompa-mipmap-production` branch and locally available branch history were searched for an existing loading-progress and first-frame bridge; none was found. The existing `rotationLoaded` callback records successful rotation selection; it does not report load progress or first presentation. The current work is based on the newer mipmapping engine already on `origin/2026-new-level`. The main checkout also contains unrelated local changes, and another agent is working on the separate level sweep; do not overwrite or duplicate those changes.

### Loading lifecycle and threading

The diagrams describe the target lifecycle. Android has the first implementation; the device and platform checks below remain open.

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

- Verify the connected `TankPlayer` handlers on devices: pinned launch and random rotation, touch, Back and Dream dismissal, and callbacks from a cancelled or previous level.
- Verify Android's engine loading and first-frame events against real behavior, including unknown totals, failed swaps and context recreation. Desktop and Apple presentation hooks and UI remain separate work.
- Rebuild the Clocks bundle and APK with the artwork and updated engine. Verify pinned launch, random rotation in both directions, a cancelled load, surface recreation and an error path. Test cast1, Pixel and tablet in landscape and portrait. Record the first-artwork time, first-frame time and presented FPS during the transition, and inspect the actual animation.
- Update the Clocks HOWTO and build dependency documentation with the art source, loader events and per-level mapping. Confirm a no-change build skips the asset copy and bundle rebuild.

The implemented Android engine hooks are:

1. In `game.cc`, announce each selected level and a fresh load generation immediately before constructing its `Level`, including rotations. Mark that generation ready after construction completes. Notify failure or cancellation and invalidate the generation on exit.
2. In `level.cc` and `asset/assets.cc`, report completed and total work at real loading boundaries. Start with counts or bytes that the loader actually knows. Send an unknown-total state for work without a reliable denominator. Dispatch progress at a bounded rate and keep callbacks independent of Android.
3. In `gfx/gl/android_window.cc`, notify the host after the first successful `eglSwapBuffers` for a ready generation. Keep the loading overlay up if the swap fails or the surface is recreated. Other backends provide the equivalent presentation signal.
4. In `android/screensaver/src/main/cpp/dream_host.cc`, bridge those callbacks to `TankPlayer`. The Java player creates the overlay for Gompa, posts progress to the UI thread and removes it on the matching first-frame event. Ignore late events from prior generations. Rotation selection must identify the next level before displaying artwork.

Will explicitly approved the loading-event engine changes on 2026-12-07. Other unrelated engine changes still require separate permission.

1. **Measure the black interval.** Record timestamps for the host request, first artwork display, surface creation, EGL initialization, level selection, asset load and first presented level frame. Capture cast1 and a touch device. Identify work that occurs before the host can show its overlay, including native library initialization.
2. **Prepare the art.** Add an appropriately sized copy of the bridge concept to the Clocks assets with source and build dependencies. Make landscape and portrait layouts that preserve the yak and monastery. Measure compressed package size, decoded memory and GPU use separately from cast1's 64 MB engine arena. Reuse the existing art.
3. **Show the overlay.** In the Android screensaver host, add a view above the TankPlayer surface for Gompa. Show it before the player thread calls nativeRun. Keep UI updates on the main thread. Handle surface recreation, stop, errors, settings preview, Dream startup and random rotation without leaving a stale overlay or showing Gompa art for another clock. Add a per-level loading-art mapping so other clocks can adopt it later.
4. **Expose progress from the engine.** Define a small lifecycle contract with a load identity, phase, completed and total units when known, failure and first-frame-presented events. Instrument Level and AssetManager at their actual work boundaries, including permanent and room assets. JNI should forward throttled snapshots without blocking the render thread. Reset the identity for each rotation and ignore late events from a previous load. A successful eglSwapBuffers in android_window.cc is a candidate presentation hook; verify that the swap contains the first fully initialized level frame before dismissing the overlay.
5. **Other platforms.** Keep loading events independent of Android UI. Provide a platform hook for desktop and Apple hosts, with the same first-frame and progress semantics. Implement the Android Clocks path first and record desktop and Apple implementation and verification separately.
6. **Verify.** On cast1 measure time to artwork, time to first level frame and visual continuity for cold and warm starts. Check random rotation into and out of Gompa, cancellation, failure and surface loss. On Pixel and tablet check portrait and landscape, touch dismissal and preview. Capture a video showing real bar updates and transition. Confirm no new black frame and compare load duration and memory with the current build.

The host creates the render thread and invokes nativeRun from TankPlayer. The Android loading-event path is implemented as described above; the acceptance and cross-platform work remains open.
