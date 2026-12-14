# Measured loading progress for Clocks

**Status:** implementation in progress, 2026-12-14. Will explicitly authorized the engine work after reviewing this plan. The staged engine/host path builds and has two coordinated cast1 Yule Lads’ Cove traces and one tablet trace; see the [implementation evidence](../diagnostics/clocks-loading-progress-2026-12-14/README.md). Visual recording and broader roster timing remain open.

## Problem and evidence

The [cast2 Yule Lads’ Cove trace](../diagnostics/clocks-yule-loading-2026-12-14.md) took 849 ms from `loading: start` to the first presented frame. The engine reported the ten permanent assets complete at 272 ms, then sent `0/0` and offered no progress for the remaining 577 ms. The [recording](../diagnostics/clocks-title-review-2026-12-14/README.md) shows the current UI jumping from `Loading assets 10%` to an unfilled `Preparing scene…` animation. Will finds this inadequate.

The missing work is identifiable in source. [`AssetSlot`](../../wfsource/source/asset/assslot.cc) counts permanent assets and then emits `0/0`. [`Level::Level`](../../wfsource/source/game/level.cc) subsequently constructs actors, applies settings, initializes rooms, resets actors, and finishes startup. [`WFGame::LoadLevel`](../../wfsource/source/game/game.cc) may prewarm a render program before declaring the level ready. [`loading_events.h`](../../wfsource/source/game/loading_events.h) reports the first successfully swapped frame, but carries no stages between the asset count and that frame. The [Android bridge](../../android/screensaver/src/main/cpp/dream_host.cc) collapses the event to a float; [`LoadingProgress`](../../android/screensaver/src/main/java/org/worldfoundry/screensaver/LoadingProgress.java) treats `0/0` as unknown.

The stored IFF bundle has already removed the old multi-second decompression delay. This plan addresses the remaining load and first-frame interval, not bundle compression.

### Measured gap

```mermaid
gantt
    title Yule Lads' Cove on cast2: 849 ms from load start to first frame
    dateFormat X
    axisFormat %L ms
    section Current events
    Asset count reported (10/10) :a, 0, 272
    No measured progress        :b, 272, 577
    section Proposed coverage
    Level data and assets       :c, 0, 272
    Actors, rooms, reset, render: d, 272, 577
```

The second pair of bars shows **where events are needed**, not measured durations for the individual proposed stages. Those durations must be collected before assigning progress weights.

## Intended result

Keep one visible progress indicator throughout loading. Its fill advances on **completed engine work** during asset loading and scene construction. A short final segment ends only after the first successful frame swap. Show the current stage beside the indicator, for example “Loading assets,” “Building scene,” and “Starting display.” Do not present the asset fraction as whole-level percentage or fill to 100% before presentation. If the measured work is too brief to read, the animation may move independently of the fill.

The indicator represents completed work, not a promise of seconds remaining. Stage weights should reflect measured load-time shares on representative devices and levels; they must be recalibrated after tracing all 19 Clocks entries. Avoid a made-up steadily advancing timer and avoid a numeric overall percentage until the measurements support one.

## Engine changes proposed

| Location | Change | Why |
|---|---|---|
| `wfsource/source/game/loading_events.h` | Replace the ambiguous asset-only progress callback with a stage identifier plus `done` and `total`, scoped to the existing generation. Define stages for level data, permanent assets, actor construction, room/reset startup, render prewarm, and first presentation. Preserve cancellation and successful-swap semantics. | The host can distinguish completed work from unknown work and discard events from a replaced level. This is an unreleased API; update callers cleanly rather than adding a legacy shim. |
| `wfsource/source/game/level.cc` | Emit stage boundaries after level data is parsed and before/after permanent assets. Count the authored actor construction loop (including its total) and emit bounded updates as actors finish. Mark room initialization and reset completion separately; include the one-time startup script in the latter stage. | Most of Yule Lads’ Cove’s presently unreported interval occurs after permanent assets. Actor count supplies genuine intermediate progress; stage boundaries expose any long non-actor work. |
| `wfsource/source/asset/assslot.cc` and `wfsource/source/asset/assets.cc` | Keep the existing completed/total asset count, tagged as permanent assets. Replace the final `0/0` event with an explicit stage completion. Instrument the whole-PERM read if profiling shows a material gap before the first asset event. | `0/0` currently erases the bar. A named completion can lead directly into actor construction. |
| `wfsource/source/game/game.cc` and `level.cc` first-frame render path | Report prewarm and first-frame boundaries, and advance within the render actor pass. Complete only on the existing successful first-frame swap. A failed swap, cancellation, or next load must never complete the old generation. | The first cast1 trace found another 277 ms between scene-ready and presentation; that interval needs measured progress too. |
| macOS and iOS host hook initializers | Adapt their current `WFLoadingHooks` users to the new event signature. | Keep the engine event contract buildable on every backend it already serves. |

Emit events on the engine thread as today. Throttle actor updates by changed visible progress or about one display frame so a level with many actors does not flood JNI or slow loading. Keep stage IDs stable and small; no asset or actor names need to cross the bridge.

### Event path

```mermaid
flowchart LR
    A["Level load<br/>data, assets, actors, rooms/reset"] -->|stage, done, total| B["Engine loading events<br/>generation scoped"]
    B --> C["Android native bridge<br/>JNI"]
    C --> D["TankPlayer<br/>UI thread + generation check"]
    D --> E["LoadingProgress<br/>stage weights + monotonic fill"]
    E --> F["Title overlay<br/>bar or themed indicator + stage label"]
    G["First successful frame swap"] -->|complete generation| B
    H["Cancel / next level / failed swap"] -->|cancel or hold| B
```

## Android host and indicator

Change [`dream_host.cc`](../../android/screensaver/src/main/cpp/dream_host.cc) to forward `generation, stage, done, total` to [`TankPlayer`](../../android/screensaver/src/main/java/org/worldfoundry/screensaver/TankPlayer.java). Keep its existing UI-thread posting, lifecycle epoch, and generation checks. Replace the float-only [`LoadingProgress`](../../android/screensaver/src/main/java/org/worldfoundry/screensaver/LoadingProgress.java) state with monotonic stage progress. [`GompaLoadingView`](../../android/screensaver/src/main/java/org/worldfoundry/screensaver/GompaLoadingView.java) should apply the same state to the plain bar and styled flags/halo, with stage text and no misleading “Loading assets 100%” at the start of scene construction.

Choose stage weights from measured time shares across the roster, with per-level weights only if the measured variation makes one common set visibly inaccurate. Counted stages interpolate within their own range; completion-only stages advance at their boundary. Reserve the final range for first presentation. If a stage has zero items, complete it immediately. A stalled or failed load keeps its last measured fill and displays a failure state; it does not creep toward completion.

## Verification and acceptance

1. Add engine event tests for ordered stages, actor counts, zero-item stages, cancellation, replacement generations, and failed/successful first-frame swaps. Cover the actual level-load path, not only a synthetic event helper.
2. Add Android state tests for monotonic fill, out-of-order posts, lifecycle stop, rotation, missing totals, and styled indicators. Build both native ABIs and the other engine host backends touched by the hook change.
3. Trace at least Yule Lads’ Cove and one light level on cast2 or another owned device, then all 19 Clocks entries. Record timestamps at each stage and the first presented frame; compare cold and warm runs. Set weights from these measurements and retain the trace as diagnostic evidence.
4. Record the loading overlays on a device. Confirm that Yule’s indicator advances after the asset stage, its stage label matches the engine event, it never shows 100% before the first frame, and it clears only after a successful presentation. Check a rotation or cancellation and at least one other styled indicator.
5. Measure launch-to-first-frame time before and after. Instrumentation and UI posting must not materially lengthen loading; investigate any regression above ordinary run variation.

### Implementation check, 2026-12-14

| Check | Result |
|---|---|
| Engine event and Android loading-state tests | **Pass:** `task test-loading-events` and `task test-screensaver-loading-state`. The cast1 log proves that the real Yule level-load path emits the ordered stages. Dedicated actor-count, zero-actor, and interrupted-load integration cases remain to be added. |
| Android package | **Pass:** `assembleClocksRelease` built `arm64-v8a` and `armeabi-v7a`; the bundle, 19-level roster, and 21 artwork/catalog entries passed the APK verifier. The tested final APK is SHA-256 `4ecace37f18e16e70eee4d89b8e245d0254a7949c5766eaacb34d0d5a89730e4`. |
| Yule Lads’ Cove on cast1 | **Pass for event delivery and presentation:** jobs J‑821eba32a808 and J‑e3d10ce6a590 completed, rendered the level, and restored device state. [Stage timing](../diagnostics/clocks-loading-progress-2026-12-14/README.md) shows that first-frame work is a major part of the wait, so the implementation added measured render-pass progress instead of stopping at scene-ready. |
| Yule Lads’ Cove on tablet | **Pass for event delivery and presentation:** J‑c436ac1b12be completed with the final APK, rendered Yule, and restored tablet test settings. Its [273 ms load trace](../diagnostics/clocks-loading-progress-2026-12-14/README.md) shows the same ordered stages. |
| Visual bar recording and roster timing | **Open:** all three `check` screenshots were taken after loading. Tablet J‑eb1cd1a74229 and phone J‑1bbf1abfeaa9 recordings began after Yule was visible; the phone relaunch was delivered to its running activity, so neither shows bar motion. A second phone recording, J‑4ccc44e585ea, launched with a `LEVEL` extra, which bypasses the chooser; it cannot trigger another level load by touching the scene. A normal chooser recording, J‑6eb9f92124bf, was cancelled before grant because coordinator maintenance paused grants. Record a level change through the normal chooser, then measure a light level and the rest of the roster to assess stage weights. Cast2 remains in personal use. |
| Load-time regression and Apple hosts | **Open:** the two cast1 runs used different intermediate/final APKs and were not a controlled timing pair. The macOS and iOS hook callers were updated for the new stage signature, but their native builds have not run in this Linux workspace. |

## Authorization

Will replied “implement” after reviewing the plan on 2026-12-14, authorizing its engine and host changes. The implementation touches `loading_events.h`, `level.cc`, `assslot.cc`, `game.cc`, the Android bridge and view, and the affected Apple host hook users. The existing whole-PERM read in `assets.cc` did not need a code change.
