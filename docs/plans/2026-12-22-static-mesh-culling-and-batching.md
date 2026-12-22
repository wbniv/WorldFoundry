# Static mesh culling and batching

**The [complete Cottage Walk lap](../investigations/2026-12-22-faery-garden-lap.html) averaged 25.63 FPS on cast1 at 800 × 450 with the original six residents.** Five-second windows ranged from 20.0 to 30.0 FPS. The earlier [short checks](../investigations/2026-12-22-faery-garden-cpu.html) covered different stretches of the walk. The goal remains sustained 30 FPS through the full route.

At a fixed viewpoint and a constant 640 × 360, turning on culling and batching raised performance from **15.45 to 23.00 FPS** with zero changed scene pixels. This comparison isolates the two renderer changes.

Both features are implemented on `2026-new-level`. To compare them in Færy Garden, open **Settings → Rendering**. Turn off both checkboxes for the reference view, then enable **Frustum culling** and **Static batching** independently. Both start enabled. For a stationary comparison select **Still** under **Camera motion**.

[Investigation](../investigations/2026-12-22-faery-garden-performance.html) · [Original comparisons](../diagnostics/faery-garden-performance-2026-12-22/index.html)

## Controls and scope

Implement on the integration branch `2026-new-level`. Engine changes approved on 22 December 2026. Start with the modern GL renderer used by desktop and Android TV. Other backends keep their existing draws. Levels opt in through reusable live settings. The renderer uses two independent switches. The presence of a batching control enables shared storage. No garden names, actor IDs, planting rules or camera presets enter the renderer.

| Live setting | Off | On |
| --- | --- | --- |
| Frustum culling | Submit each enabled mesh | Skip static meshes proven outside the current camera |
| Static batching | Draw each mesh separately | Combine compatible consecutive opaque mesh submissions |

Expose both switches in Færy Garden. Preserve its camera, seed, plants, residents, lighting, textures and animation. Keep the baseline selectable in the same build. Enable only paths that pass visual checks and help on the device.

## 1 · Cull whole static meshes

Build local bounds from the vertices supplied to the static renderer. Keep their lifetime tied to the mesh. For each instance, use the current model-view and projection matrices to evaluate the box against all six clip planes before per-face work. Reject only if the whole box is outside one plane. Keep intersections and ambiguous results. Exclude mattes, custom vertex shaders and geometry outside the covered bake. Leave simulation, animation, visibility mailboxes and lighting updates untouched.

Count rejected meshes and faces separately from back-face tests. Check every plane, boxes containing the camera, rotated and nonuniformly scaled objects, and motion across edges.

## 2 · Batch visible meshes in order

Keep each mesh in local space. Pack small compatible meshes into shared GPU vertex buffers. Use a per-mesh slot to select the original model-view and model-view-projection matrices in the vertex shader. Append the existing surviving indices in order. Preserve exact back-face decisions. Flush before incompatible state, buffer changes, a reused slot with a different transform, or a pass boundary.

Keep texture, shader, palette, lighting, opacity, cutout, modulation and mipmap state consistent. Stream deforming and translucent geometry through the existing paths. Bound the size of each batch, account for GPU memory, release empty buffers and discard stale handles on context loss. No per-frame CPU vertex transforms or offline scene merges.

## 3 · Verify on desktop and cast1

1. Exercise all four combinations on the same camera views. Compare RGB pixels with the FPS overlay excluded. Include day, night, close flowers, the bench, alternate seeds and a camera crossing a boundary. Check state changes and repeated instances.
2. Profile the four modes in one coordinated cast1 session with a 15-second warm-up, FPS shown and the settings panel hidden. Score the middle 11 seconds of each 15-second visit twice. Take screenshots after the timed visits. Hold the 640 × 360 scene, 1080p output, three bloom levels and mipmaps constant.
3. Check Cottage Walk separately. Report FPS over time, presentation intervals, draws, submitted faces, rejected meshes and index traffic. For timing use normalized scanlines at 60 Hz and 1,125 scanlines per refresh, independent of physical scanout. The 30 FPS budget is 2,250 scanlines.
4. Record remaining limits and any pixel difference. A faster fixed view alone cannot establish sustained 30 FPS on the walk. Preserve the reference build for comparison.

## Implementation on 22 December

The reusable [Rendering sheet](../../wfsource/source/oas/mesh_rendering.inc) provides both live checkboxes. Færy Garden enables both. Levels without the sheet continue to submit individual meshes. The comparison uses the same buffer layout in every mode so changing a checkbox does not rebuild the scene.

[Frustum testing](../../wfsource/source/gfx/glpipeline/frustum.hp) uses the most favorable corner of the local box for each clip plane. It keeps a small floating-point margin at the boundary. A mixed bake can have visible translucent faces outside the recorded opaque box, so only complete bakes qualify for rejection.

[The GL backend](../../wfsource/source/gfx/glpipeline/backend_modern.cc) groups up to 16 meshes of the same vertex layout and size class in a buffer. Each slot holds a multiple of 64 triangles, up to 512. The vertex index selects a slot and its two original matrices. Larger meshes, separate UV streams and incompatible draws can still render individually. The shared allocation trades some unused vertex space for fewer draw calls. The renderer counts the allocated capacity and frees a page when the last mesh leaves it.

### Desktop verification

All four modes produced byte-identical 1920 × 1080 PNGs within each of five views. The still view used 10:08:33. Cottage Walk samples used 10:17:48, 22:18:44 and 10:16:51 with seed 121, plus 22:16:41 with seed 888. Mesa software GL captured frame 9 with a frozen clock and the FPS overlay hidden. In the still view, draw calls fell from 454 to 298 with culling and to 148 with both changes. Batching alone used 166.

[The GL regression](../../tests/frame_profile_flush_gl.cc) exercises all six planes, a rotated and scaled box touching a plane, invalid bounds, live toggles, multiple runs in one slot, repeated instances with different transforms, and cleanup across surface loss. [The settings test](../../tests/global_settings_test.cpp) checks independent edits and reset on the next level.

### Cast1 · fixed camera

**15.45 → 23.00 FPS, a 49% gain.** The comparison used one launch on Chromecast HD with the FPS counter on and the settings panel hidden. The scene stayed at 10:08:33 on Still, seed 121, 640 × 360 with 3 bloom levels, mipmapping on and 1920 × 1080 output at 59.94 Hz.

| Mode in time order | First FPS | Repeat FPS | Mean FPS | Draws | Submitted faces | Static index bytes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Both off | 15.27 | 15.64 | 15.45 | 455 | 132,161 | 464,112 |
| Culling | 20.27 | 20.27 | 20.27 | 299 | 94,381 | 339,072 |
| Batching | 20.09 | 20.00 | 20.05 | 167 | 132,161 | 464,112 |
| Both on | 22.91 | 23.09 | **23.00** | **149** | **94,381** | **339,072** |

Culling rejected 156 complete meshes and skipped 37,780 face tests. Batching then saved 150 more draws without changing submitted geometry. The two gains overlap because hidden meshes would otherwise have joined batches. Static buffers occupied 12,568,224 bytes in all four modes.

[Fixed-view evidence](../diagnostics/static-mesh-cast1-2026-12-22/engine.json) from J‑91e39e263faf includes timestamps, one-second counts, refresh intervals and per-mode counters. The test level adds a profiling-only live checkbox named `Mesh comparison`. With `--pacing-profile` active, the device second selects both off at 0, culling at 15, batching at 30 and both at 45. The Færy Garden director reads fixed time for all scene decisions. The normal level omits this checkbox. After 15 seconds of warm-up the first four scored windows began 7.42, 22.44, 37.43 and 52.40 seconds into measurement. Each covers seconds 2 through 13 of its visit and repeats a minute later. The [capture schedule](../diagnostics/static-mesh-cast1-2026-12-22/captures.json) begins at 140 seconds, after scoring ends.

The [combined capture](../diagnostics/static-mesh-cast1-2026-12-22/combined.png) matched the [previous reference](../diagnostics/faery-garden-performance-2026-12-22/original.png) and all four modes matched each other. [Pixel comparisons](../diagnostics/static-mesh-cast1-2026-12-22/pixels.json) include 2,070,608 RGB pixels and exclude only the 88 × 34 FPS counter area. The earlier offline grouping experiment changed 105 pixels.

With both enabled, 217 of 504 presentation intervals fit within two refreshes. The frame averaged 2,937 scanlines elapsed, including 2,706 scanlines of main-thread CPU work. Scene rendering alone used 2,172 CPU scanlines. These are normalized equivalents at 60 Hz and 1,125 scanlines per refresh, independent of physical scanout. Reaching 30 FPS in this view still requires saving about 687 elapsed scanlines per frame, including at least 456 on the main thread.

### Cast1 · Cottage Walk

**24.57 FPS over 75 seconds**, following a 15-second warm-up. The [moving run](../diagnostics/static-mesh-cast1-2026-12-22/motion.json) used J‑8cc1d8903f7d and the same APK as the fixed test, with the regular Færy Garden level, live clock, both optimizations on, FPS visible and panel hidden. The former Auto policy selected 640 × 360, with 3 bloom levels and mipmapping. The [earlier walk](../diagnostics/faery-garden-performance-2026-12-22/walk.json) used a different clock time and release build. Camera positions differ between runs.

| Time after warm-up | Successive five-second averages in FPS |
| --- | --- |
| 0–20 seconds | 28.0 · 27.4 · 26.8 · 23.2 |
| 20–40 seconds | 25.2 · 27.4 · 27.6 · 25.0 |
| 40–60 seconds | 24.4 · 22.6 · 22.2 · 23.0 |
| 60–70 seconds | 22.4 · 22.2 |

The overall figure includes the remaining partial window. Of 1,842 presentation intervals, 1,062 fit within two refreshes. Complete workload samples averaged 121 draws, 70,370 submitted faces, 239 rejected meshes, 84 meshes combined into earlier draws and 236,682 static index bytes per frame.

### Complete lap · Cottage Walk at 800 × 450

The [full lap](../investigations/2026-12-22-faery-garden-lap.html) reached its lowest five-second average just before the first bench cut. In the corresponding detailed sample the CPU spent 737 normalized scanlines submitting draws and 738 selecting faces, at 60 Hz and 1,125 scanlines per refresh. These are timing equivalents independent of physical scanout.

At 640 × 360, two [counter windows](../diagnostics/faery-garden-cpu-2026-12-22/motion.json) delivered 25.80 and 21.99 FPS with 123.1 and 121.6 draws per frame. Exact face tests rose from 53,672 to 80,030 and static index traffic rose from 197,633 to 303,496 bytes. Draw count alone misses the extra work. No upload in the sampled desktop walk repeated both the index data and the matrices. Skip caching that depends on the camera staying still.

The [follow-up plan](2026-12-22-static-mesh-prelit-batching.html) measures which draw boundaries depend only on lighting. Test each candidate with a live switch at matched camera times. Check the moving image at occlusion boundaries, the bench cut and clock return. Use Still for repeatable pixel comparisons.

## Resolution study · native 1080p and 4K

The previous 49% FPS improvement at a fixed camera came from the mesh changes. The scene stayed at 640 × 360 on both sides, with 1920 × 1080 presentation. How much does that lower scene resolution help independently?

| Device | Scene resolution setting | Expected scene buffer | Expected app surface and TV output |
| --- | --- | --- | --- |
| cast1 · Chromecast HD | Third | 640 × 360 | 1920 × 1080 |
| cast1 · Chromecast HD | Full | 1920 × 1080 | 1920 × 1080 |
| cast2 · Chromecast 4K | Half | 1920 × 1080 | 3840 × 2160 |
| cast2 · Chromecast 4K | Full | 3840 × 2160 | 3840 × 2160 |

**Only cast2 qualifies for native 4K.** Verify the actual scene lighting allocation, full app surface and active physical display mode separately. Reject a lower-resolution buffer, fallback or capped surface as evidence of native 4K. Compare Full with Half on cast2 to hold the device and output constant. Comparing the two devices at Full would mix hardware and resolution effects.

Use the same native libraries and a single APK per device. Launch two copies of the fixed scene that differ only in the initial value of the live Scene resolution field. Use Still at 10:08:33, seed 121, mipmapping, three bloom levels, all residents and plants, FPS visible and panel hidden. Warm up for 15 seconds and measure 140 seconds per launch. Cycle the four mesh modes every 15 seconds as above. Score the middle 11 seconds of two complete visits per mode. Check matching draw counts and submitted faces for each pair. Report FPS over time, the cost of switching to Full and the gain from the mesh changes at each resolution.

Full also changes how the renderer allocates and composites the scene. The comparison measures the complete resolution setting, including those effects. A fixed camera isolates rendering cost. A separate measured lap is needed for claims about sustained performance while moving.

### Measured resolution results

**Cast1 delivered 23.14 FPS at 640 × 360 and 8.00 FPS at native 1080p** with both mesh optimizations enabled. Third delivered 2.89 times the FPS at the same 1080p output. **Cast2 delivered 8.36 FPS with a 1080p scene and 2.45 FPS at native 4K** on a 4K display. The 4K result was 71% lower.

[Full investigation and measurements](../investigations/2026-12-22-faery-garden-performance.html)

## Intermediate resolution follow-up

**800 × 450 is now the [shared Auto default](./2026-12-22-chromecast-auto-resolution.html) for Chromecast HD and 4K.** It kept square samples on a 16:9 display and delivered 22.05 FPS on cast1 and 23.18 FPS on cast2. The 640 × 540 grid was within 0.14 FPS on both devices and favors vertical detail. Reducing cast1 from 640 × 360 to 320 × 240 removed two thirds of the scene pixels and gained just 0.41 FPS. Neither device reached 30 FPS in any scored second.

The same 149 draws and 94,381 submitted faces remained at every size in Still. In the [CPU follow-up](../investigations/2026-12-22-faery-garden-cpu.html), every complete Still frame exceeded the 30 FPS CPU budget even at 320 × 240. Keep Auto at 800 × 450 for the route tests. Full, Half and Third still override Auto.

[Compare the six sizes](../diagnostics/faery-garden-gpu-2026-12-22/index.html) · [GPU measurements and CLI instructions](../investigations/2026-12-22-faery-garden-performance.html)
