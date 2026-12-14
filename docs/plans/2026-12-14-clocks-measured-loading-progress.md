# Measured loading progress for Clocks

**Status:** proposed, 2026-12-14. This document requests engine changes; it authorizes none by itself.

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
| `wfsource/source/game/game.cc` and the render backends | Report scene-ready and any program prewarm boundary; complete only on the existing successful first-frame swap. A failed swap, cancellation, or next load must never complete the old generation. | The bar must agree with what the viewer can actually see. |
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

## Decision needed before implementation

This plan proposes changes to World Foundry engine code in `loading_events.h`, `level.cc`, `assslot.cc`, `assets.cc` if needed, `game.cc`, and the affected host backends. The repository's engine-change rule requires Will’s explicit permission before those edits. Android host changes can be implemented with the same work once that engine contract is approved.
