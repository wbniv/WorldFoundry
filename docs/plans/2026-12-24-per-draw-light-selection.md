# Select only the lights that can reach each draw

24 December 2026 · Shared GL renderer · Opt-in prototype

**Give each mesh a bit for every secondary light that might reach it.** Combine those bits across the meshes already grouped into a draw. Upload the selected lights in their original order and run the existing shader over that shorter list. Keep every mesh transform, material, triangle, light intensity and draw order unchanged.

![Mesh A can see fixtures 1 and 4, mesh B can see 4 and 6. The draw needs 1, 4 and 6 once each.](2026-12-24-per-draw-light-selection/batch.svg)

In this example fixture 4 contributes at most once per fragment. A point on A may still be tested against fixture 6. That test is harmless because the shader retains its exact range and attenuation calculations. No extra draw call is needed.

## Decision after both run orders

**Leave filtering off by default.** It improved the lap average by 1.57 FPS and 0.85 FPS in the two comparisons. The 170-second shot stayed at 20 FPS. The worst 15 seconds held at 19.93 FPS in every run. See [the four laps, CPU breakdown and GPU measurements](2026-12-24-faery-garden-light-filter-validation.html).

## First cast1 pair · 24 December

**The full lap improved from 22.53 to 24.10 FPS (+7%). The slowest 15 seconds stayed at 19.93 FPS.** Keep the switch off by default. This is one pair of moving night laps in Færy Garden. Both used the same APK, an 800 × 450 scene, 1920 × 1080 output, specialized vertex lighting and unreachable-light skipping. Only **Rendering → Filter lights per draw** changed.

![Presented FPS, whole-frame GPU and main-thread CPU over 292 seconds, with five matched stretches shaded](../diagnostics/faery-garden-lap-2026-12-22/fixtures.svg)

| Moving lap | FPS off → on | GPU scanlines off → on | Main-thread CPU scanlines off → on |
|---|---:|---:|---:|
| 120–125 s | 20.0 → 20.0 | 3,042 → 2,606 | 2,267 → 2,265 |
| 170–175 s | **20.0 → 20.0** | **2,829 → 2,455** | 2,025 → 2,028 |
| 215–220 s | 19.6 → 20.0 | 3,347 → 3,047 | 2,353 → 2,318 |
| 225–230 s | 21.4 → 22.8 | 2,367 → 2,226 | 2,780 → 2,743 |
| 255–260 s | **20.2 → 23.2** | 2,549 → 2,288 | **2,414 → 2,413** |
| Complete lap | **22.53 → 24.10** | 2,388 → 2,171 | 2,324 → 2,288 |

Scanlines are normalized equivalents at 60 Hz and 1,125 scanlines per refresh, independent of physical scanout. The 30 FPS budget is **2,250 scanlines per processor**. FPS counts presentations over the stated intervals. CPU uses complete frames in each interval. GPU uses the nearest five-second engine window and sample-weighted means across the 57 complete windows.

- **At 170 seconds** the GPU saved 13%, but still exceeded budget. The frame rate held at 20 FPS.
- **At 255 seconds** the main thread spent less time waiting in the display swap. Its own CPU work barely changed. All 113 complete frames with filtering on exceeded the CPU budget.
- **The worst five seconds** improved from 19.2 to 19.8 FPS. The original low at 217–222 seconds reached 20.0 FPS. The new minima began at 97 and 130–134 seconds. Gaps of five or more refreshes fell from 159 to 125. Both runs had a longest gap of six refreshes.

[Filter off · J‑dc4dc50f96ce](../diagnostics/faery-garden-lap-2026-12-22/repeat-fixtures-off.json) · [Filter on · J‑e5f0cbdf0f0a](../diagnostics/faery-garden-lap-2026-12-22/repeat-fixtures-on.json) · [Moving lap report](../investigations/2026-12-22-faery-garden-lap.html)

## Desktop image and light-list checks

The prototype is available under **Rendering → Filter lights per draw** in Færy Garden. It defaults off. Both desktop replays used specialized vertex lighting and unreachable-light skipping. All 292 sampled images matched pixel for pixel, with identical indexed draws, index counts and use of the simpler shader. Short paired replays also matched for the seven other combinations of static batching, shader specialization and unreachable-light skipping.

| Moving camera | Lights per static draw, off → on | Lights weighted by passing samples, off → on | Light count updates per view, off → on |
|---|---:|---:|---:|
| Whole route | 7.99 → 2.15 | 7.98 → 5.01 | 3 → 31.9 |
| GPU-heavy stretch, 170–175 s | 8.00 → 2.37 | 8.00 → 4.64 | 3 → 23.8 |
| CPU-heavy stretch, 255–260 s | 8.00 → 2.12 | 8.00 → 4.64 | 3 → 32.6 |

![A small fraction of draws accounts for most of the views with long fixture lists](../diagnostics/faery-garden-lap-2026-12-22/fixture-counts.svg)

Only **6.3% of static draws account for 39.1% of passing samples** with seven or eight lights. The table counts static draws using the local-light program. Passing samples include overlapping surfaces. The values describe the lengths of actual GL uniform lists. Early shader exits, memory traffic and the cost of the extra uploads determine the frame-rate impact.

[Image digests](../diagnostics/faery-garden-lap-2026-12-22/fixture-images.json) · [Fixture counts](../diagnostics/faery-garden-lap-2026-12-22/fixture-counts.json) · [Reproduction instructions](../diagnostics/faery-garden-lap-2026-12-22/README.md)

## Why try this on cast1?

At 170–175 seconds of the moving Færy Garden night lap, all six powered passes measured **20.0 FPS**. Gating the eight porch lights off after selection averaged **29.63 FPS**. The [test](../diagnostics/faery-garden-lap-2026-12-22/spill.json) kept window glow, bloom and light ranking active. It measures the cost of the whole effect. A shorter light list can recover only the work attributable to irrelevant fixtures.

At 255–260 seconds, 98 of 99 frames already exceeded the main-thread budget. Splitting batches or issuing uniforms for every mesh could make that worse. A useful result needs to save GPU work at 170 seconds while protecting the CPU at 255 seconds and on the 225-second bench departure.

[Moving lap report](../investigations/2026-12-22-faery-garden-lap.html) · [CPU and GPU chart](../diagnostics/faery-garden-lap-2026-12-22/bottlenecks.svg) · [Reproduction guide](../diagnostics/faery-garden-lap-2026-12-22/README.md)

## Generic interface

See [how to expose the live setting](../level-building.md#enable-per-draw-light-selection) in another level and [how the three rendering controls interact](../howto/lighting.md#choose-which-lights-a-draw-needs).

The renderer receives the same scene lighting and geometry from any level. The first implementation targets the existing GL and GLES scene programs. Other backends keep their current behavior. No level names, actor names, cottage logic or author-maintained light assignments enter the renderer.

| Input | Existing source | Use |
|---|---|---|
| Frame lighting | [RBLighting](../../wfsource/source/gfx/renderer_backend.hp) | One separate primary light and up to eight secondary fixtures. Each fixture pairs world position and power with tint and squared range. |
| Camera | [CaptureTextView](../../wfsource/source/gfx/glpipeline/backend_modern.cc) | View and projection for the current scene. Rebuild visibility after a camera change. |
| Draw geometry | Static mesh bounds and current model-view matrix | Find a conservative box for each submitted instance. Keep its existing page transform slot. |
| Material | Current shader binding and reflection state | Respect local-light reception, transparency, primary reflections and shader specialization. |
| Control | [Shared Rendering settings](../../wfsource/source/oas/light_visibility.inc) | Add a live **Filter lights per draw** checkbox, initially off. A level can expose it through its settings schema. No new mesh or file format is needed. |

The output is an eight-bit fixture mask plus a separate flag for primary-light reach. Bit i refers to **slot i in this frame's input array**. Rebuild from the current frame, because lights move, fade, change order or leave the active list. Preserve the previous output with filtering off. With filtering on, use the same visibility capture even when **Skip unreachable lights** is off. That existing switch still governs whether an entirely unlit draw may use the simpler program.

## Implementation sequence

### 1. Measure which draws can benefit

Extend [the existing visibility code](../../wfsource/source/gfx/glpipeline/light_visibility.hp) to retain each light's source index when it builds eye-space boxes. The renderer compacts the visible boxes. The third visible box could belong to fixture 7. Keep that mapping explicit.

Use the current conservative camera conversion, margins, frustum tests and model-view bounds. Replace the first-hit return with a union of all overlapping fixture bits. Keep tangent boxes. A false positive costs a range test. A false negative removes visible light.

Keep the original shader inputs unchanged for the control run. Record the distribution of candidate counts before and after batching, the number of mask changes per program and the CPU overhead of computing masks. On desktop, extend the [coverage probe](../diagnostics/faery-garden-lap-2026-12-22/coverage.c) to weight candidate counts by passing samples. A large floor may cover most pixels and still need all eight lights even when many small props need none. If this happens, stop before adding uniform traffic.

### 2. Preserve batches and transforms

In [the GL submission path](../../wfsource/source/gfx/glpipeline/backend_modern.cc), keep the existing batch compatibility checks. Process the new receiver **after** any required flush, before its transform slot is marked occupied.

1. Start an empty batch with zero fixture bits and primary reach clear.
2. For each distinct submitted mesh instance, transform its bounds once and OR its candidate bits into the batch. OR primary reach separately. Reuse a page slot only under the existing identical-transform rule.
3. Stop testing additional fixtures once all active bits are set. Continue checking the primary if its result still matters.
4. At flush, use the union for the entire draw. Reset the union for the next batch. Never add the mask to the batch key, reorder transparent geometry or bake transforms into shared vertices.

For streamed or deformed geometry without reliable bounds, retain the full input list. Use the same conservative fallback for an invalid camera, non-finite values or incomplete bounds. In a mixed batch an unknown member forces the full set. A known empty list and an unknown list have different meanings.

### 3. Reuse the existing fragment shader

Keep the frame's primary light, blocker and reflection uniforms intact. Only the arrays for secondary lights change. For each selected bit, copy its position and power together with its matching tint and squared range to the next dense slot. Iterate in ascending source order to preserve floating-point accumulation. Set `u_count` to the number copied. The first prototype may keep the original frame-wide fixture bounds, which enclose every subset. Keep the fragment's exact distance, facing and attenuation tests.

| Draw state | Submission |
|---|---|
| No secondary fixtures, primary still needed | Upload count zero. Retain primary illumination, shadows and any water reflection. |
| No local contribution possible | Use the existing local-light-free shader when permitted. Keep its existing fallback on link failure. |
| Some fixtures reach the batch | Upload only the selected pairs and count. |
| All fixtures required or uncertainty | Restore the original full list, including after a shortened draw. |

Use fixed-size scratch arrays. Cache the last uploaded mask **per linked program** for the current lighting pass. Seed the cache with whatever was actually uploaded. Invalidate it at frame or camera changes, new light data, relinks and context loss. The same mask on a later frame may refer to different positions or powers. A switch between general, interpolated and transform-page programs must restore the correct state. Avoid allocations, shader variants per mask and new GPU synchronization.

**Water needs special care.** The primary reflection has no finite radius cutoff. Keep it whenever the material requires it, including on a draw whose secondary mask is empty. Preserve the current behavior of materials that reject local light, debug workload modes and any custom shader outside the standard lighting path.

### 4. Validate before enabling

| Test | Required evidence |
|---|---|
| Bounds and masks | Extend [visibility tests](../../tests/test_light_visibility.py) for sparse indices, slot 7, tangent and excluded lights, moving lights, nonuniform scale, mirrored transforms, invalid matrices and degenerate bounds. Compare against visible points known to lie inside each sphere. |
| Batch behavior | Two disjoint receivers, shared fixtures, repeated slots, changed transforms, an empty batch after a flush, and a large receiver spanning every fixture. Require identical draw counts, submitted indices and transforms. |
| Uniform state | Alternate full, sparse, empty and full again. Move lights without changing their mask. Switch programs, toggle the live property and recreate the context. Check each upload against the reference list. |
| Visual parity | Compare all 292 desktop RGB samples and inspect moving cast1 footage for light popping, water reflections, transparent wings and contact at range boundaries. Investigate any differing pixels. |
| Portability | Verify an independent scene with a single lantern and another with multiple fixtures. A level without the checkbox or usable bounds must continue to render correctly. |

## Decision on cast1

Use one frozen APK with both live settings exposed. Keep the original 800 × 450 scene, 1080p output, lighting, material order, seed, animation and FPS display. Keep specialized vertex lighting and unreachable-light skipping on in both runs. Change only **Filter lights per draw**. Run full 292-second moving night laps in both orders. Use separate pacing and detailed-render captures.

- Lead with rolling five-second FPS, full-lap FPS, the worst 15 seconds and long presentation gaps. Compare the same intervals at 120, 170, 215, 225 and 255 seconds in every run.
- Compare whole-frame GPU cost and the scene, bloom and composite samples separately. Check draw submission, face selection, index construction and director CPU. Express cost in normalized scanlines at 60 Hz and 1,125 scanlines per refresh. The 30 FPS budget is 2,250 scanlines per processor.
- **Enable only after a repeatable gain** in the GPU-heavy shot, no repeatable regression in CPU-heavy stretches, unchanged geometry and verified visual parity. Keep other levels opt-in until measured.

If masks save little on large surfaces, first identify which meshes keep the full list. Evaluate spatial partitioning separately, accounting for any extra draws. If uniform updates dominate instead, compare a small index list into the original frame arrays against dense uploads. Neither follow-up belongs in the first experiment.

The [validation record](2026-12-24-faery-garden-light-filter-validation.html) covers both pacing orders, detailed profiles and desktop live switching. Verify a single-lantern scene and a second multi-light level independently before extending this experiment.
