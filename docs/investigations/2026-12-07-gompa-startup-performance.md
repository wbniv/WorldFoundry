# Cloudgate Gompa: startup and first presentation on cast1

2026-12-07 · Investigation in progress

> **Update 2026‑12‑11.** The "level construction to permanent phase" interval below is now explained: the APK held `cd.iff` deflated, and every backward `AAsset` seek re-inflates it from byte 0 ([Yule Lads' Cove plan, "Load time (2026‑12‑11)"](../plans/2026-12-02-icelandic-cuckoo-village.md#load-time-20261211)). Bundles are now stored in every flavor. **Settled 2026‑12‑12** by re-running this level on cast1: about 1.8&nbsp;s of the 8.25&nbsp;s inside the count was mip-restore rewinds (`RestoreTextureMip` seeking back in the deflated bundle). About 5.5&nbsp;s is converting and uploading the two large texture pages (the steps 2→3 and 3→4), whatever the storage. See the plan's A2 section.

The largest observed opportunity is in level and permanent-asset loading, not the final frame. The progress-screen animation also adds measurable startup cost: approximately 1.3 seconds in two single off/on/off comparisons. These measurements identify where to investigate; they do not yet identify which operations within those phases are responsible.

## What was measured

Cast1 ran a one-level Clocks test APK with the same packed Gompa level in each comparison. Job J‑2a4c821893b2 compared the actual build immediately before the progress-screen changes with the revised screen, then ran the old build again. The `cd.iff` payloads had identical SHA-256 hashes. The old build does not have the new presentation event, so the common endpoint is the logged view marker, which occurs before the frame is presented.

```mermaid
xychart-beta
    title "Launch to view marker on cast1 (seconds; lower is better)"
    x-axis ["Before 1", "Progress screen", "Before 2"]
    y-axis "Seconds" 0 --> 20
    bar [15.603, 16.745, 15.770]
```

The new build logged successful presentation at **17.069 seconds**, 0.324 seconds after its view marker. The pre-progress build has no equivalent presentation timestamp. Its two view-marker results average **15.69 seconds**; this comparison shows about **1.06 seconds** to the view marker from the combined host and engine changes. This is one sequence, not a statistical estimate. It covers a fresh process launch of the immediately preceding *mipmapped* build, not an older pre-mipmap build or a warm in-process rotation. The launcher log is not the instant the user presses Select, so the visible wait may differ.

An independent comparison using the same new build with and without its artwork gave **16.155 → 17.156 → 15.647 seconds** to successful presentation. The middle run was about **1.26 seconds** slower than the surrounding mean. The only non-signature APK entry removed was the artwork; missing artwork disables the overlay. This isolates the overlay path more closely than the comparison against the old engine, but is still one sequence. An earlier animation version showed a similar approximately 1.28-second difference.

**Single-timer follow-up:** Progress-triggered redraws could each schedule a further animation callback, multiplying the number of recurring redraw loops. A host-side change maintains one scheduled loop. Cast1 job J‑d6015b3edca8 measured **16.741 → 16.512 → 15.783 seconds** to presentation, no art → art → no art. The art run was about **0.25 seconds** above the surrounding mean in this single sequence; the baselines themselves differ by 0.96 seconds, so this is not a precise overhead estimate. The view reported **15.25 draw callbacks per second**, down from about 27–29 in previous runs, and logged the completed indicator. This is draw rate, not presented animation FPS. The prior APK was restored. Evidence: [2026-12-07-gompa-single-timer-ab](../diagnostics/2026-12-07-gompa-single-timer-ab/). Visual acceptance and repeat measurements remain open.

## Where the time goes

This is the progress-screen run from J‑2a4c821893b2. The spans are differences between existing log markers, not a profiler attribution. Some lines are emitted through different logging threads, so ordering and timestamps have limited precision.

```mermaid
gantt
    title One cast1 launch, relative to launcher log
    dateFormat X
    axisFormat %S s
    section Startup
    Host and engine initialization             :a, 0, 1.570
    Level construction to permanent phase      :b, after a, 5.888
    Permanent assets reported                 :c, after b, 8.250
    Remaining initialization and first frame   :d, after c, 1.361
```

| Interval | Observed duration | What it tells us |
|---|---:|---|
| Launcher log → `Level::Level` | 1.57 s | Host, engine and level-entry work; not a breakdown of those operations. |
| `Level::Level` → permanent-asset progress begins | 5.89 s | Work before asset processing is reported, including possible reads and setup. The trace cannot yet separate them. |
| Permanent-asset progress 0/13 → 13/13 | 8.25 s | Asset processing dominates this recorded phase; the count does not measure bytes or equal work per asset. |
| Last asset → first successful presentation | 1.36 s | Remaining initialization, rendering and swap. |
| Launcher log → first successful presentation | **17.07 s** | Entire measured interval for this run. |

```mermaid
flowchart LR
    A[Launch request] --> B[Host / engine startup]
    B --> C[Level setup and initial data access]
    C --> D[Permanent assets: read, prepare, upload]
    D --> E[Actors, scene and first render]
    E --> F[Successful frame presentation]
    B -. concurrent .-> G[Concept art and waving flags]
    G -. removed after F .-> F
```

The art first drew approximately 0.97 seconds after the launcher log in this run. It makes the wait more informative, but it does not shorten the underlying load. The `13/13` update was observed and the completed indicator drew after the level's first presentation. The revised view logged approximately **28.7 draw callbacks per second** in this run despite a requested 15 FPS animation interval. Draw callbacks are not presented FPS; other invalidations may contribute.

## How to speed it up

1. **Measure the large phases before changing the loader.** Add low-overhead trace markers and byte counts around bundle reads, decompression, parsing, texture conversion, GPU allocation and uploads, and first draw/swap. Record per-asset names, dimensions and bytes without logging every small operation. Compare old and new APKs, repeat cold launches and warm in-process rotations separately, and capture CPU and GPU evidence where the device tools allow. This separates storage, CPU and GPU waits instead of assuming which one dominates. New engine instrumentation or engine changes require explicit permission under `AGENTS.md`.
2. **Remove the progress screen's demonstrated overhead.** Investigate why the view draws around 27–29 FPS despite the requested 15 FPS, measure actual presented animation FPS and CPU/GPU cost, and test a static cached background with a separate small animated flag layer. Avoid repeatedly rebuilding or drawing full-screen artwork where possible; keep flags visibly waving. Compare off/on/off on cast1, with the same APK except the controlled screen toggle. The aim is to retain the artwork while approaching the no-art load time; this has not yet been demonstrated.
3. **Investigate the first 5.89-second level interval.** Identify the reads and allocations before the asset counter starts. The current loader stages the main atlas and other permanent assets together; verify whether reading, decompression, copying, initialization or a synchronization point dominates. Consider fewer redundant copies, appropriate sequential reads and overlapping independent I/O only after measuring. Preserve the IFF organization and validate memory peaks and cancellation.
4. **Investigate the 8.25-second asset interval.** Attribute time and bytes per texture and mip level, separating CPU conversion from upload and driver stalls. Evaluate precomputed device-ready formats, avoiding duplicate conversions and batching uploads where compatible with the renderer and 64 MB project texture budget. Mips are already precomputed; do not assume runtime mip generation is the issue. Test visual quality, cross-platform support, memory and context restoration before adopting a format or scheduling change.
5. **Explore earlier first presentation.** Determine which assets and actors are required for the opening camera view. If the renderer and level semantics allow it, present a complete, visually acceptable initial scene while nonessential assets finish in the background. This changes readiness and lifetime assumptions, so verify transitions, cancellation, settings and absence of pop-in. It is a design option, not an established safe optimization.
6. **Check startup and final-frame costs.** Profile font setup, audio, physics initialization and the remaining post-asset work; defer work only when it is genuinely unnecessary for the first usable frame. Their combined intervals are smaller than asset loading in this trace, so prioritize them based on measured benefit.

```mermaid
flowchart TD
    A[Repeatable cast1 baseline] --> B[Measure reads, conversion and uploads]
    A --> C[Profile and isolate loading overlay]
    B --> D{Dominant cost?}
    D -->|I/O or copies| E[Trial streamlined reads / staging]
    D -->|CPU conversion| F[Trial precomputed representation]
    D -->|GPU upload or wait| G[Trial upload scheduling / format]
    C --> H[Cache art and animate smaller layer]
    E --> I[Matched cast1 measurement]
    F --> I
    G --> I
    H --> I
    I --> J[Check visual quality, memory, cancellation and other platforms]
```

## Evidence and next measurements

- Raw coordinator evidence, committed 2026‑12‑12 from the removed worktree's archive: [before comparison, J‑2a4c821893b2](../diagnostics/2026-12-07-gompa-loading-before-comparison/), [art on/off, J‑24eb30b687e1](../diagnostics/2026-12-07-gompa-loading-ab/), [optimized art, J‑640b1a15a8f8](../diagnostics/2026-12-07-gompa-loading-optimized-ab/), [single timer, J‑d6015b3edca8](../diagnostics/2026-12-07-gompa-single-timer-ab/) and [one loading run, J‑a87916d61bf1](../diagnostics/2026-12-07-gompa-loading-cast1/). Each keeps its receipt, coordinator commands, per-run `summary.json`, `presents-ns.json`, `segments.json` and `logcat.txt` (the loading timings are logcat lines), 2.6 MB in all. Left out: the 4 MB engine-log tails, the idle screenshots, raw `samples.json` and installer dumps (125 MB); the jobs completed and restored the prior APK.
- [Loading-screen implementation plan](../plans/2026-12-06-gompa-loading-screen.md) in the production worktree contains the implementation and device-test status; it is not yet integrated into this checkout.
- Record cold versus warm launches, physical input to first art, first successful frame, transition continuity, animation presented FPS, CPU and GPU usage, memory peaks and thermal conditions. Repeat enough runs to show variation. Keep individual runs in machine-readable form and specify which build and level bundle were used.
- Separately compare a genuinely older pre-mipmap Gompa build if it can be identified, since the user recalls a faster load. Do not infer that historical time from the current baseline.
