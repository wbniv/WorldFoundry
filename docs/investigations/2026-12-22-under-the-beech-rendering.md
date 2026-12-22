# Under the Beech · Cast1 and Cast2 at 1080p

**Cast1 went from 11.48 to 12.39 FPS with 100 houses and local lighting preserved.** The new **Rendering → Skip unreachable lights** option raised the rate by 0.91 FPS in this view. The later [adaptive ground comparison](#subdividing-the-winter-ground) reached 14.45 FPS with both controls on. The goal remains sustained 30 FPS at native 1920 × 1080.

[Compare the village and floor, second by second](../diagnostics/under-the-beech-cast1-2026-12-22/native/floor.html) · [Measurements](../diagnostics/under-the-beech-cast1-2026-12-22/native/visibility.json) · [Reproduction steps](../diagnostics/under-the-beech-cast1-2026-12-22/method.md#light-visibility)

## Keeping visible local lighting

Cast1 alternated the setting every 15 seconds in the same build. The wide winter view held 100 houses and noon lighting, three bloom levels, full resolution, FPS display and the final composite. Each arrow shows the next scored visit for that state. We scored the middle 11 seconds, after a 15-second warmup.

| View and setting | Presented FPS by visit | Mean FPS | Elapsed scanlines | Thread CPU scanlines |
|---|---|---:|---:|---:|
| Village off | 11.55 → 11.45 → 11.45 → 11.45 | 11.48 | 5,877 | 3,931 |
| Village on | 12.36 → 12.36 → 12.36 → 12.45 | 12.39 | 5,458 | 3,867 |
| Floor off | 18.18 → 18.18 → 18.18 → 18.18 | 18.18 | 3,714 | 328 |
| Floor on | 24.36 → 24.27 → 24.45 → 24.27 | 24.34 | 2,779 | 311 |

**The village saves 419 elapsed scanlines per frame, including a net saving of 64 CPU scanlines.** These are normalized equivalents at 60 Hz with 1,125 scanlines per refresh, independent of physical scanout. The 30 FPS budget is 2,250 scanlines. Game-thread CPU alone exceeds the budget by 1,617 scanlines in this profiled build. Scene rendering accounts for 3,463 of the 3,867 CPU scanlines. The CPU change includes the extra tests, program changes and savings during draw submission. It does not isolate the CPU cost of each box test.

**The floor alone gained 6.16 FPS**, saving 934 elapsed scanlines and 18 net CPU scanlines using unrounded values. No point light could reach the part of the floor inside the camera. In the village, the renderer kept all 482 scene draws. On average 439 used the simpler shader, covering 31,756 of 65,288 triangles after face rejection. A large visible surface still needs full lighting if one lamp could reach any part of its bounds. Draw count alone says little about the number of shaded pixels. The [Færy Garden mesh work](../plans/2026-12-22-static-mesh-culling-and-batching.md) addresses a separate CPU cost. Both of its switches stayed off for these runs.

**Memory.** Cast1 reports a 14,448-byte binary for the additional GL program and 19,028 bytes for the original. The new backend fields take 598 bytes before padding for light bounds, cached uniforms, flags and a program handle. Both programs stay cached once linked. The driver can allocate additional storage beyond the binary. Mesh storage remained constant during the village comparison at 3,020,224 CPU bytes, 10,167,024 vertex bytes and 17,664 index bytes. Separate control launches confirmed these counts. Android reported 1,791 KiB of swap PSS in the shorter village control and 38,860 KiB in the alternating run. That variation prevents a reliable estimate of the incremental resident memory from whole-process snapshots.

**Image check.** Eight desktop GL pairs matched byte for byte, including both lamp positions on the plane, four Beech views and the night garden with batching on and off. The blanket No local diagnostic changes 3,529 pixels in the wide village frame. The selective option preserves all of them. The [bounds test](../../wfsource/source/gfx/glpipeline/light_visibility.hp) uses the current camera and point lights. It keeps the full lighting program for uncertain bounds, mixed batches where any member could receive light and water with active reflections.

**What transfers from Færy Garden?** Its [four-way comparison and measurements](2026-12-22-faery-garden-performance.md#how-much-does-scene-resolution-matter) cut scene draws from 455 to 149. Cast1 rose from 15.45 to 23.14 FPS at 640 × 360, but stayed at 8.09 versus 8.00 FPS at native 1080p. Cast2 stayed at 2.45 FPS at native 4K. Those mesh controls are available through `mesh_rendering.inc`. Their effect on Beech CPU time remains unmeasured. Defer the four-way Beech test until we need to quantify CPU savings.

## The 43 remaining draws

**Turning off the remaining local lighting on Cast1 gained 3.09 FPS, from 12.45 to 15.55 FPS.** Turning it off only on the winter ground reached 14.68 FPS, a gain of 2.23. Differences use unrounded means from the same run. The control already skips unreachable lights. This diagnostic removes visible lighting, so it measures the opportunity at the cost of image quality.

[Open the Cast1 investigation with the FPS timeline, all 43 draws and lighting comparisons](2026-12-22-beech-light-coverage.html) · [Data](../diagnostics/under-the-beech-cast1-2026-12-22/spill/results.json) · [Method](../diagnostics/under-the-beech-cast1-2026-12-22/method.md#lamp-coverage)

In the desktop GL coverage check, 4,960 of the winter ground’s 1,490,649 depth-passing samples fell inside the projected lantern bounds. The box contained every changed pixel in two matched image comparisons. Only Cast1 supplied performance figures. The renderer can already reject local lighting separately for each tile.

## Subdividing the winter ground

**Cast1 rose from 12.45 to 14.48 FPS with the adaptive 4 × 4 layout.** Local lighting stayed on. The uniform 4 × 4 grid reached 13.15 FPS and the 8 × 8 grid reached 13.12. The adaptive version concentrates four small tiles near the lantern. It added 16 scene draws and 93 thread CPU scanlines while saving 755 elapsed scanlines per frame. These are normalized equivalents at 60 Hz and 1,125 scanlines per refresh, independent of physical scanout.

**With a shared origin, Cast1 reached 14.45 FPS on all three visits**, up from 12.39 with the original mesh (+2.06 FPS). The shared origin closed the gap at (1544, 466). Under the Beech now enables **Rendering → Adaptive winter ground** and **Skip unreachable lights** by default. Both are live. The experiment keeps all four variants resident. The ordinary village keeps only the original and adaptive layouts. The timings describe the wide winter benchmark. Performance along the moving route remains unmeasured.

| Shared origin · Cast1 | Presented FPS by visit | Mean FPS | Elapsed scanlines | Thread CPU scanlines |
|---|---|---:|---:|---:|
| Original | 12.36 → 12.36 → 12.45 | 12.39 | 5,435 | 3,937 |
| Uniform 4 × 4 | 13.18 → 13.09 → 13.18 | 13.15 | 5,135 | 3,964 |
| Uniform 8 × 8 | 13.00 → 13.09 → 13.09 | 13.06 | 5,154 | 4,196 |
| Adaptive 4 × 4 | 14.45 → 14.45 → 14.45 | 14.45 | 4,667 | 3,999 |

The adaptive layout saved 768 elapsed scanlines per frame with 62 additional thread CPU scanlines. These are normalized equivalents at 60 Hz and 1,125 scanlines per refresh, independent of physical scanout. At the target of 30 FPS, game-thread CPU still exceeds the 2,250-scanline budget.

Desktop checks compared ten pairs at 1080p, including the clock, lantern, burrow, no houses, woodland, the Tour and four Journey positions. The burrow and woodland matched exactly. Elsewhere every difference larger than one RGB step fell beside an existing image edge. These are fixed-frame comparisons. They cannot rule out flicker throughout a moving sequence.

[Shared-origin measurements](../diagnostics/under-the-beech-cast1-2026-12-22/ground/shared.json) · [Level controls](../../wflevels/gnome_cuckoo_village/README.md#adaptive-ground-on-gl)

[Compare layouts, visits and coverage maps](2026-12-22-beech-light-coverage.html#ground) · [Ground measurements](../diagnostics/under-the-beech-cast1-2026-12-22/ground/results.json) · [Method](../diagnostics/under-the-beech-cast1-2026-12-22/method.md#winter-ground-subdivision)

## Earlier baseline

The earlier GPU workload baseline was 11.50 FPS at 100 houses. Single-setting tests measured 11.59 FPS at the start and 11.49 on repeat. Turning off bloom raised the mean to 13.25 FPS. Turning off light range checks dropped it to 9.74 FPS. Keep those checks enabled. Neither test changes the scene resolution.

[Compare early and deferred clears](../diagnostics/under-the-beech-cast1-2026-12-22/native/pacing.html#clear) · [Explore all 38 settings](../diagnostics/under-the-beech-cast1-2026-12-22/native/frame.html) · [Recorded five-second windows](../diagnostics/under-the-beech-cast1-2026-12-22/native/switches.json)

## Why one floor costs 11.50 FPS

**The repeat on Cast1 went from 29.92 FPS empty to 18.33 FPS with the plane.** Compiling out the local light code brought it back to 24.75 FPS. It made no difference to the desktop image in this view because both lamps are out of reach. This diagnostic removes all local illumination, including visible light in other scenes.

[Compare frame rates and image checks](../diagnostics/under-the-beech-cast1-2026-12-22/native/floor.html) · [See all four diagnostic runs](../diagnostics/under-the-beech-cast1-2026-12-22/native/floor.json)

| Same shader cycle, 1920 × 1080 | FPS by visit in playback order | Mean FPS | Elapsed scanlines | Thread CPU scanlines |
|---|---|---:|---:|---:|
| Empty | 29.83 → 30.00 | 29.92 | 2,252 | 285 |
| Opaque snow plane | 18.33 → 18.33 | 18.33 | 3,661 | 338 |
| Skip local fragment lighting | 24.67 → 24.83 | 24.75 | 2,715 | 328 |
| Skip vertex lighting | 18.33 → 18.33 → 18.33 | 18.33 | 3,659 | 334 |
| Minimal fragment shader | 25.67 → 25.67 | 25.67 | 2,639 | 310 |
| Depth only | 29.83 → 29.67 | 29.75 | 2,266 | 298 |
| Rasterizer discard | 30.00 → 30.00 | 30.00 | 2,252 | 294 |

One extra draw adds **1,409 elapsed scanlines**, with only 52 more on the game thread. Removing local fragment work recovers 946 scanlines, about 67% of the increase. These are normalized equivalents at 60 Hz with 1,125 scanlines per refresh. They include synchronization and scheduling. We did not measure physical scanout or hardware GPU execution time.

The coverage experiment kept the same two triangles and moved the far edge. Reducing coverage from 54.4% to 28.0% raised 18.27 FPS to 21.36 FPS. Turning both lamps off instead gave 19.00 FPS. Disabling local light reception on the ground gave 18.41 FPS. The [full shader](../../wfsource/source/gfx/glpipeline/backend_modern.cc) reconstructs position and derives a surface normal before checking distance, then multiplies spill by the receiver flag. Giving it zero power or a zero receiver still leaves much of that work in place.

With bloom off the empty view averaged 30.00 FPS and the plane 24.91 FPS. With raw linear output the rates were 58.68 and 30.00 FPS. Direct output changes the picture. These runs have different presentation limits, so their FPS differences cannot be added together.

## The smallest scene and the cost of hidden actors

**Cast1 averaged 29.95 FPS with the meshes hidden, 18.45 FPS with just the plane, 18.09 FPS with one gnome and 14.00 FPS after adding the sky.** All stages keep the FPS overlay, lighting and presentation running. The plane submits two triangles and covers a large part of the screen. The worker adds 1,420 triangles and changes the rate by just 0.36 FPS on either device.

[Inspect the four renderings, object records, scripts and FPS visits](2026-12-22-gnome-benchmark.html) · [Minimal run](../diagnostics/under-the-beech-cast1-2026-12-22/native/bench.json) · [Idle run](../diagnostics/under-the-beech-cast1-2026-12-22/native/idle.json)

| Scene | Cast1 FPS · 15 objects | Cast1 FPS · 4,014 | Cast2 FPS · 15 objects | Cast2 FPS · 4,014 |
|---|---:|---:|---:|---:|
| Empty | 29.95 | 29.95 | 33.77 | 33.59 |
| Plane | 18.45 | 18.36 | 21.00 | 21.03 |
| Plane and worker | 18.09 | 18.00 | 20.64 | 20.55 |
| Plane, worker and sky | 14.00 | 13.68 | 15.45 | 15.36 |

The extra 3,999 hidden actors kept the visible draw counts identical. With the sky visible, CPU update time grew from 37 to 1,485 scanlines on Cast1 and from 34 to 1,230 scanlines on Cast2. These are normalized equivalents at 60 Hz and 1,125 scanlines per refresh, independent of physical scanout. Cast1 spent about 64% of a 30 FPS frame budget on the increase alone. The timed runs used separate builds before and after sharing, with 15 seconds of warmup and 135 seconds of playback. Treat small FPS deltas cautiously.

On desktop GL, increasing the enabled count from one to 4,000 changed four draws to 4,003 and left vertex storage at 366,744 bytes. That includes the plane and sky. Each additional unchanged actor uses the same decoded mesh and the same static GL buffer. Actor state, update and draw work still scale with population.

## Which GPU work matters?

**Cast1 went from 11.50 to 15.75 FPS when local fragment lighting was skipped. Cast2 went from 12.79 to 17.58 FPS.** Disabling the vertex contribution alone had very little effect on this scene. All runs held 100 houses, the camera, noon lighting, three bloom levels and the 1920 × 1080 output fixed.

[Explore visits, draw counters and overdraw](../diagnostics/under-the-beech-cast1-2026-12-22/native/workload.html) · [Inspect the minimal gnome level](2026-12-22-gnome-benchmark.html) · [Reproduce the runs](../diagnostics/under-the-beech-cast1-2026-12-22/method.md)

| Diagnostic mode | Cast1 FPS | Cast2 FPS |
|---|---:|---:|
| Normal | 11.50 | 12.79 |
| Skip local fragment lighting | 15.75 | 17.58 |
| Skip vertex lighting | 11.67 | 12.78 |
| Skip both | 15.42 | 17.72 |
| Disable blending | 11.50 | 12.67 |
| Minimal shading | 18.83 | 20.75 |
| Depth only | 19.50 | 21.83 |
| Rasterizer discard | 26.92 | 29.92 |

Each visit lasted 10 seconds with the middle six scored. The last three modes progressively remove parts of the picture. Their rates describe this diagnostic path only. The normal scene submitted 483 draws with zero blended or material-texture draws, making the blend toggle a useful control. A separate six-map scene kept 878 draws, including 305 textured draws. Sampling on and off averaged 10.09 and 10.50 FPS on Cast1 and 11.00 and 11.59 FPS on Cast2, scoring the middle 11 seconds of each 15-second visit.

At the authored starting pose neither noon light reaches any of the 300 house, snow or icicle meshes. Even with all six lights, just three of these meshes at one site intersect. These are static placement counts. Moving lights, conservative bounds and mixed batches affect the actual number of draws eligible for the simpler shader. Grouping and deferred clears remain diagnostic.

## Clearing the window at composition

**Cast1 went from 11.50 to 11.45 FPS. Cast2 went from 12.68 to 12.91 FPS.** Keep the early clear in the normal renderer. Moving it eliminated almost all waiting during render setup, but both devices spent longer in eglSwapBuffers. Cast1 gained no throughput. Both clear timing and cottage grouping remain diagnostic.

| Device | Early FPS in playback order | Deferred FPS in playback order | First mode |
|---|---|---|---|
| Cast1 | 11.45 → 11.45 → 11.55 → 11.55 | 11.45 → 11.45 → 11.45 → 11.45 | Early |
| Cast2 | 12.73 → 12.73 → 12.64 → 12.64 | 12.91 → 12.91 → 12.91 → 12.91 | Deferred |

The foreground test alternated the timing every 15 seconds in one launch per device. We kept the middle 11 seconds of each complete visit after a 15-second warmup, with 135 seconds recorded per device. Both ran the same APK at 1920 × 1080 with the wide winter view at noon, three levels of bloom, 100 individual houses, 483 scene draws and 128,548 submitted faces. Both reported thermal status 0 at sampling. [Measurements and per-second FPS](../diagnostics/under-the-beech-cast1-2026-12-22/native/clear.json) · [Reproduction steps](../diagnostics/under-the-beech-cast1-2026-12-22/method.md#window-clear)

### Where the wait moved

These are **mean normalized scanlines per frame at 60 Hz and 1,125 scanlines per refresh**, independent of physical scanout. Off CPU means elapsed time less render-thread CPU. It includes scheduling and driver waits. These readings cannot identify GPU execution time or prove which resource the driver awaited.

| Per frame | Cast1 early | Cast1 deferred | Cast2 early | Cast2 deferred |
|---|---:|---:|---:|---:|
| Render setup off CPU, excluding clear | 0.2 | 0.4 | 0.3 | 0.0 |
| Window clear off CPU | 729.0 | 7.9 | 653.7 | 5.4 |
| Window bind off CPU | 0.7 | 0.8 | 0.6 | 0.8 |
| Composite draw off CPU | 0.4 | 0.3 | 0.2 | 0.2 |
| EGL swap off CPU | 950.3 | 1,772.5 | 745.4 | 1,490.9 |
| Whole frame off CPU | 1,928.4 | 1,983.0 | 1,626.3 | 1,647.9 |
| Whole frame CPU | 3,948.3 | 3,912.8 | 3,692.9 | 3,586.1 |
| Whole frame elapsed | 5,876.7 | 5,895.8 | 5,319.2 | 5,234.0 |

On Cast1 the usual glClear took 775 scanlines elapsed, of which 46 were thread CPU. That one call accounted for 729 of 729.2 off-CPU scanlines in render setup. With the same clear after the window bind, the wait fell by 721 scanlines and the swap wait rose by 822. Even the 95th percentile shifted. The clear fell from 1,244 to 22 off-CPU scanlines while EGL rose from 1,588 to 2,098.

Cast1 presented every five or six refreshes in both modes. Cast2 had 33 of 554 early gaps outside four or five refreshes, compared with zero of 564 deferred gaps. That smoother cadence is worth a repeat on Cast2 if pacing becomes the priority. A single alternating run cannot establish a lasting improvement.

The [GL regression](../../tests/frame_profile_flush_gl.cc) checks matching final pixels, stale depth removal and switching back to Early. The Chromecasts supplied timing and presentation data. Only desktop GL received a pixel comparison. The offscreen clear stays in both paths.

![Cast1 reference view with 100 homes and light snowfall](2026-12-22-under-the-beech/reference.png)

## Frame pacing on Cast1 and Cast2

With 100 individual cottages and normal bloom, **Cast1 averaged 11.50 FPS and Cast2 averaged 12.73 FPS**. Grouping cottages brought them to **11.45 and 12.91 FPS** respectively. Cast1 remains the acceptance device. Neither device reached 30 FPS.

[Compare the timelines and CPU breakdowns](../diagnostics/under-the-beech-cast1-2026-12-22/native/pacing.html) · [Visit data](../diagnostics/under-the-beech-cast1-2026-12-22/native/pacing.json) · [Build and measurement procedure](../diagnostics/under-the-beech-cast1-2026-12-22/method.md#frame-pacing)

| Path | Layout | Cast1 FPS by visit | Cast2 FPS by visit |
|---|---|---|---|
| Normal bloom | 100 individual | 11.55 → 11.55 → 11.45 → 11.45 | 12.73 → 12.73 → 12.73 → 12.73 |
| Normal bloom | 100 grouped | 11.45 → 11.45 | 12.91 → 12.91 |
| Normal bloom | Zero houses | 12.45 → 12.45 | 14.09 → 14.18 |
| Direct output | 100 individual | 14.91 → 15.00 → 15.00 → 14.91 | 16.09 → 16.00 → 16.09 → 16.27 |
| Direct output | 100 grouped | 15.00 → 14.91 | 16.55 → 16.55 |
| Direct output | Zero houses | 15.00 → 14.91 | 20.00 → 20.00 |

The two devices ran the same APK with the updated lighting registration. Cast1 output 1080p at 59.94 Hz and Cast2 output 4K at 60 Hz. Both used a **1920 × 1080 app surface and viewport** for every scored visit. Cast2 switched down from a 4K app surface during warmup. The analyzer checks that the final viewport and lighting allocation were active before the first measured presentation. Direct output draws into the viewport without a separate lighting allocation.

### Where the CPU savings went

Each row is a mean per frame with normal bloom. Timings are normalized scanlines at 60 Hz and 1,125 scanlines per refresh, independent of physical scanout. Off-CPU time is elapsed wall time less thread CPU. It can include descheduling, driver waits and waiting for a buffer. PageFlip includes the EGL swap.

| Device and layout | Scene CPU | All frame CPU | Render setup off CPU | EGL swap off CPU | Wall total |
|---|---:|---:|---:|---:|---:|
| Cast1 individual | 3,505 | 3,921 | 719 | 1,009 | 5,880 |
| Cast1 grouped | 2,486 | 2,957 | 705 | 2,043 | 5,914 |
| Cast2 individual | 3,403 | 3,693 | 639 | 773 | 5,292 |
| Cast2 grouped | 2,657 | 3,024 | 711 | 1,308 | 5,206 |

- On Cast1, reducing 483 scene draws to 181 saved 1,019 scanlines of scene CPU. Off-CPU time inside eglSwapBuffers grew by 1,034 scanlines. The thread reached the swap sooner and spent most of the savings there.
- On Cast2 the same change saved 746 scanlines of scene CPU. The swap spent 536 more scanlines off CPU. Both devices also spent substantial time off CPU in render setup, which covers [RenderBegin and the window clear](../../wfsource/source/gfx/gl/display.cc).
- The grouped path needs more work to reach the 2,250-scanline CPU budget even with no waits. With zero houses and normal bloom, Cast1 already spent only 2,043 scanlines on CPU but averaged 12.45 FPS. The evidence points to both CPU and graphics pipeline constraints.

### Cadence with direct output

Cast1 stayed at **14.95 FPS** across all three layouts. At 100 individual cottages, the EGL swap accounted for just 35 off-CPU scanlines while render setup accounted for 668. At zero houses, render setup reached 1,520 off-CPU scanlines and EGL reached 1,042. Profiling only eglSwapBuffers would miss a substantial part of the wait.

The averages hide a difference. With individual houses, 572 of 654 gaps between presented frames were four refreshes. With grouped cottages all 327 measured gaps were four refreshes. This is a useful pacing result in direct mode. Normal bloom still produced five- and six-refresh gaps on Cast1. Cast2 reached 16.11 FPS with individual cottages, 16.55 grouped and 20.00 with zero. Its individual direct presentation gaps varied from one to nine refreshes. This diagnostic output changes the image and cannot count toward acceptance.

All four profiles showed thermal status 0 at sampling. The final 1080p viewport was active more than 23 seconds before the first scored presentation on both devices. The 135-second runs include at least two complete visits for every layout. The setting order stays fixed, so this comparison cannot rule out time-dependent effects.

### What to investigate next

Keep the grouping prototype for CPU headroom. It retains the same 128,548 submitted faces, separate emission materials, snow caps and icicles. The test loads both arrangements and only groups the 100-house case. A shipping implementation would need to preserve intermediate house counts, check the camera tour for visual changes and quantify memory use. The small FPS differences here do not justify shipping the prototype.

Prioritize work that reduces scene submission and GPU load together. At 30 FPS the budget is 2,250 normalized scanlines per frame. Even with the window and EGL waits removed, Cast1 spends over 3,900 scanlines on the render thread with individual cottages. Compare existing scene features one at a time at full resolution, recording thread CPU and presentation cadence alongside FPS. Start with the winter layers so we can estimate the spring flower budget.

## Fullscreen passes at native resolution

**100 houses averaged 11.64 → 13.27 → 13.23 → 15.00 FPS** as the renderer dropped bloom, emission writes and finally the offscreen color pass with its composite. Each row below gives consecutive visits in one launch. The renderer kept the scene shader and the live lights throughout.

[Compare the two house counts](../diagnostics/under-the-beech-cast1-2026-12-22/native/frame.html#fullscreen) · [Presentation windows and refresh gaps](../diagnostics/under-the-beech-cast1-2026-12-22/native/passes.json) · [Reproduction steps](../diagnostics/under-the-beech-cast1-2026-12-22/method.md#fullscreen-passes)

| Path | 100 houses, FPS by visit | 0 houses, FPS by visit | Render CPU scanlines, 100 / 0 |
|---|---:|---:|---:|
| Normal bloom | 11.64 → 11.64 | 12.64 → 12.64 | 3,504 / 1,524 |
| Bloom off | 13.27 → 13.27 | 15.45 → 15.45 | 3,329 / 1,411 |
| Also skip emission writes | 13.18 → 13.27 | 15.55 → 15.45 | 3,328 / 1,414 |
| Direct to screen | 15.00 → 15.00 | 15.00 → 14.91 | 3,142 / 1,364 |

The CPU figures use normalized scanlines at 60 Hz and 1,125 scanlines per refresh, independent of physical scanout. A 30 FPS budget is 2,250 scanlines. **Even direct output with 100 houses exceeded that budget on render CPU alone.** The normal path also missed 30 FPS with no houses and render CPU under budget. Both submission work and time outside that CPU scope need attention.

- **Bloom** cost about 1.64 FPS with 100 houses and 2.82 FPS at zero, calculated before rounding. This includes the blur chain and reading its textures during composition.
- **Emission writes** changed the means by less than 0.05 FPS in either direction. Keep the emission output. Removing it leaves the shader's light calculations in place.
- **Direct output** gained 1.77 FPS at 100 houses but lost 0.55 FPS at zero relative to color only. This changes the render target and removes the final tone curve. The image can look darker. The comparison cannot isolate the cost of that shader alone.

### Presentation cadence

Cast1 reported 59.94 Hz. With direct output, all 327 measured gaps at zero houses and 302 of 328 at 100 houses lasted about four refreshes. With 100 houses and bloom off, 98 gaps lasted three refreshes and 105 lasted six. That uneven cadence disappears in the average. The [Android swap path](../../wfsource/source/gfx/gl/android_window.cc) calls eglSwapBuffers without an explicit 15 FPS limit. Other views exceeded 15 FPS on the same device.

The two-device pacing comparison above follows up on the presentation and submission costs.

### Scope of the measurement

One foreground APK ran four 75-second tests in the order shown with 15 seconds of warmup each. Houses alternated every 15 seconds and each visit used the middle 11 seconds. Cast1 reported thermal status 0 for each test. Scene submissions stayed at 483 draws and 128,548 faces with 100 houses, or 67 draws and 77,276 faces with zero. The two visits share a launch, so small shifts can reflect run order. The lighter frame profiler collected these results without detailed CPU or GPU probes.

The APK was frozen on `b06fa6237` with the profiling changes before the lighting merge `3930c546d`. That merge changed lamp power and settings registration. The GL passes are unchanged. The new registration validates the view range, so only profiled Beech levels can supply the extended 0–5 descriptor. All four updated scenes loaded in desktop GL. The table records the pre-merge Cast1 runs.

## One change per foreground launch

Cast1 ran the same release code at 1920 × 1080 for both scene and output. The camera stayed wide with winter at noon, 100 active house sites, moderate snow accumulation and three bloom levels. Each variant changed one byte in the reference level. We warmed up for 15 seconds, then counted SurfaceView presentations for one minute. Every run had continuous samples and a thermal status snapshot of 0.

| Changed setting | Mean FPS | Slowest 5 s | FPS change | Scene draws | Render CPU scanlines |
|---|---:|---:|---:|---:|---:|
| Reference | 11.59 | 11.4 | — | 483 | 3,428 |
| Bloom off | 13.25 | 13.0 | +1.66 | 483 | 3,258 |
| One bloom level | 12.09 | 11.8 | +0.50 | 483 | 3,415 |
| Snowfall off | 11.42 | 11.4 | −0.17 | 477 | 3,386 |
| Icicles off | 11.64 | 11.6 | +0.05 | 383 | 3,055 |
| Mipmapping off, original art | 11.44 | 11.4 | −0.15 | 483 | 3,460 |
| Light range checks off | 9.74 | 9.6 | −1.85 | 483 | 3,614 |
| Reference again | 11.49 | 11.4 | −0.10 | 483 | 3,487 |

The small differences are inconclusive. Each variant ran once between the references. The [reproduction procedure](../diagnostics/under-the-beech-cast1-2026-12-22/method.md) explains the separate launches and how to inspect the evidence.

## Inside the CPU budget

The earlier [house sweep](../diagnostics/under-the-beech-cast1-2026-12-22/native/README.md) measured 11.50 FPS at 100 houses. Rendering accounted for **93.6% of measured main-thread CPU work**, or 3,478 scanlines. Actor updates and physics used 141, the director used 83 and the remaining update work used 15. All timings are normalized equivalents at 60 Hz and 1,125 scanlines per refresh, independent of physical scanout. The 30 FPS allowance is 2,250 scanlines.

Removing icicles saved 100 draws and 8,400 submitted faces together. Render CPU fell by about 374 scanlines while FPS stayed close to the reference. Removing snowfall saved six draws and 8,976 submitted faces. Neither result establishes the cost of a single draw or the full winter budget.

### Inside the 93.6% on Cast1

The fixed winter view with 100 houses averaged **11.07 FPS** with detailed probes enabled. Successive five-second windows were 11.0 → 11.0 → 11.0 → 11.0 → 11.2 → 11.0 → 11.2 → 11.2 → 10.8 → 11.2 → 11.0 → 11.2 FPS. The earlier lighter profiler measured 11.59 and 11.49 FPS in the same view. Keep those as the performance reference.

[Compare the render sections by house count and bloom setting](../diagnostics/under-the-beech-cast1-2026-12-22/native/frame.html#render-costs) · [Measurement method](../diagnostics/under-the-beech-cast1-2026-12-22/method.md#render-timers)

**Draw submission and static face tests accounted for 51.1% of sampled render CPU.** The scene averaged 483 draws and 128,548 submitted faces. Draw time includes CPU work in the GL driver. Bloom needs little CPU to submit even when the filter affects presentation rate.

| Render section | Scanlines per detailed frame | Share of render CPU |
|---|---:|---:|
| Scene draw calls | 1,646.4 | 33.7% |
| Static face tests | 852.2 | 17.4% |
| Batch state | 587.4 | 12.0% |
| Index uploads | 387.2 | 7.9% |
| Streamed geometry | 302.9 | 6.2% |
| Static mesh setup | 300.8 | 6.1% |
| Static index preparation | 269.7 | 5.5% |
| Transforms | 155.4 | 3.2% |
| Actor dispatch | 142.3 | 2.9% |
| Bloom submission | 102.3 | 2.1% |
| Traversal and remaining viewport work | 84.9 | 1.7% |
| Vertex uploads | 29.1 | 0.6% |
| Composite and resolve | 20.5 | 0.4% |
| Lighting setup | 10.8 | 0.2% |

**Measurement cost matters.** Across complete windows, 334 control frames averaged 3,520 render CPU scanlines, 111 GPU probe frames averaged 3,649 and 112 CPU detail frames averaged 4,892. The detailed frames cost 39% more render CPU than controls. Each section boundary reads the thread clock, so frequently entered sections attract more overhead. The table ranks measured work. Applying its percentages directly to the original 3,478 scanlines would imply unwarranted precision.

**GPU timing caveat.** Cast1 returned 111 valid elapsed queries for each pass. The mean intervals were 4,121 scanlines for scene rendering, 4,290 for bloom and 45 for composition. Together they exceed the average presentation interval of 6,095 scanlines. The probes sample different frames from the CPU breakdown and can disturb scheduling. These figures cannot establish independent savings per pass. Use the bloom switch to judge throughput. Neither adding the GPU intervals to CPU time nor subtracting CPU from wall time gives a frame breakdown.

**Bloom off reached 12.78 FPS**, up 1.71 FPS (15.4%). The five-second windows were 12.8 → 12.6 → 12.8 → 12.6 → 12.6 → 13.0 → 12.8 → 12.8 → 12.8 → 12.8 → 12.8 → 12.8 FPS. In 142 GPU samples, blur fell to zero while the composite interval jumped from 45 to 3,470 scanlines. The scene interval stayed near 4,042 scanlines. The large change in which pass gets charged makes per-pass attribution unreliable. The earlier 11.59 → 13.25 FPS comparison with lighter instrumentation supports the observed gain.

### What changes as houses appear?

The same running build cycled through all four settings every minute. Each visit lasted 15 seconds. The middle 11 seconds supply the presentation rates. The CPU columns use complete profiler windows away from transitions. All four timing columns use normalized scanlines at 60 Hz and 1,125 scanlines per refresh. Draw calls and static face tests are parts of the detailed total.

| Houses | FPS by visit | Mean FPS | Scene draws | Control CPU | Detailed CPU | Draw calls | Face tests |
|---:|---|---:|---:|---:|---:|---:|---:|
| 0 | 12.55 → 12.55 | 12.55 | 67 | 1,511 | 1,768 | 459 | 375 |
| 25 | 11.64 → 11.64 | 11.64 | 183 | 2,132 | 2,736 | 815 | 541 |
| 50 | 11.45 → 11.55 | 11.50 | 283 | 2,625 | 3,488 | 1,093 | 652 |
| 100 | 11.09 → 11.09 | 11.09 | 483 | 3,479 | 4,834 | 1,616 | 839 |

At zero houses the renderer still spent 1,511 control CPU scanlines. Going from 100 to zero saved 1,968 control CPU scanlines but gained only 1.45 FPS. Reducing submission work is worthwhile for CPU headroom. The small change in throughput also calls for testing full-screen work with the houses hidden.

## Why bloom and lighting behave differently

Bloom off skips three filters. The final composite still covers 2,073,600 pixels. At three levels the [GL shader](../../wfsource/source/gfx/glpipeline/scene_lighting.inc) issues about 11 million texture lookups per frame across blur and composition, compared with about 2.1 million with bloom off. Actual memory traffic depends on filtering and caching.

The light range setting skips shading work for distant pixels. It operates independently of the parked offscreen mesh rejection proposal. Even hiding every house gained just 1.05 FPS in the earlier wide view.

## Do real mipmaps improve frame rate?

**Cast1 averaged 9.98 FPS with mipmapping and 9.91 FPS without it on the same textures.** The original solid-colour scene reached 11.515 FPS. The mipmapped version was about 13% slower than the original. Keep the original appearance as the default while investigating the extra draws.

[Compare full-resolution Cast1 screenshots and FPS over time](../diagnostics/under-the-beech-cast1-2026-12-22/native/frame.html#textures) · [Raw results](../diagnostics/under-the-beech-cast1-2026-12-22/native/mips.json)

| Launch order | Mean FPS | Slowest 5 s | Scene draws | Render CPU scanlines |
|---|---:|---:|---:|---:|
| Original solid colours | 11.515 | 11.4 | 483 | 3,461 |
| Textures, mipmapping off | 9.951 | 9.8 | 878 | 4,995 |
| Textures, mipmapping on | 10.009 | 9.8 | 878 | 5,034 |
| Textures, mipmapping on again | 9.954 | 9.6 | 878 | 5,098 |
| Textures, mipmapping off again | 9.868 | 9.2 | 878 | 5,141 |

The original Mipmapping switch defaults to on. Both original texture directories contained zero entries. For this second experiment the [Blender generator](../../wflevels/gnome_cuckoo_village/generate.py) created six opaque 256 × 256 maps covering bark, distant trunks, cottage timber, doors, ground snow and roof frost. The two textured binaries contain the same four atlas sizes. Only the filtering byte changes. We repeated the comparison in reverse order with the same camera, lighting, warmup and measurement interval.

![First mip level of the permanent texture atlas, showing snow, near and distant bark, roof frost, timber and green door boards](2026-12-22-under-the-beech/atlas.mip1.png)

[1024 × 1024 base atlas](2026-12-22-under-the-beech/atlas.png) · [512](2026-12-22-under-the-beech/atlas.mip1.png) · [256](2026-12-22-under-the-beech/atlas.mip2.png) · [128](2026-12-22-under-the-beech/atlas.mip3.png)

Every run rendered 384 actors and submitted 128,548 faces. Static draws rose from 477 to 872. All six other scene draws remained. The [static renderer](../../wfsource/source/gfx/glpipeline/static_mesh.cc) groups consecutive faces by material. The [GL backend](../../wfsource/source/gfx/glpipeline/backend_modern.cc) flushes pending work when a material changes its texture or mip eligibility. The 100 homes mix textured door and timber sections with solid and emissive parts. This explains why texture placement can add draws even with filtering off. The measurements do not isolate the cost of each extra draw.

**Next experiment.** Group opaque cottage surfaces together on a shared texture, keeping luminous windows separate. Compare the new draw count, render CPU and FPS against this trial before changing the release. Preserve geometry for that test. A later test could replace small modeled details with texture detail to measure savings from fewer faces.

## Tree density

Forest life affects animal motion and breath. Tree selects a camera. Neither sets tree count. A future live tree-count control should keep the central clock tree, preserve deterministic locations, and gate trunks, winter branches and summer foliage together. Measure at zero, quarter, half and full density with the same 100 houses and camera.

[Performance plan and spring flower budget](../plans/2026-12-22-under-the-beech-performance.md)
