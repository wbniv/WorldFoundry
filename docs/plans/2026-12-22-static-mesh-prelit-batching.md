# Combine lit and prelit static triangles without sorting

**Proposed for later.** This change would affect the shared GL renderer and needs separate engine approval. No renderer code changed for this plan.

The original Færy Garden fell to **20.0 FPS over seconds 85–90** of the [292-second Cottage Walk lap](../investigations/2026-12-22-faery-garden-lap.html) at 800 × 450 on cast1. The full lap averaged 25.63 FPS. In the slow section, draw submission and face selection were nearly tied. Fewer draws address one of those costs. The revised garden reached its minimum of **24.8 FPS at 113–118 seconds**. The same route at night fell to **20.2 FPS at 215–220 seconds**. Check the second bench shot and the CPU-heavy departure at 225–230 seconds alongside both daytime minima.

## Which draws could combine?

The [front-view audit](../investigations/2026-12-22-faery-garden-cpu.html) attributed 59 of 142 static draws to twelve cottages. The first eleven each produced the following sequence. The last cottage skipped the first run. A **run** is a consecutive group of triangles with the same draw state.

| Position | Surface | Original draw | Proposed draw |
|---|---|---:|---:|
| 1 | Lit, untextured | 1 | 1 |
| 2 | Lit, textured | 2 | 2 |
| 3 | Lit, untextured | 3 | 3 |
| 4 | Prelit, untextured | 4 | 3 |
| 5 | Lit, untextured | 5 | 3 |

Sorting the three lit untextured runs together suggested **23 fewer draws** across the twelve cottages. Sorting can change the winner when surfaces have equal depth. Instead, let the vertex shader decide which triangles receive vertex lighting. The last three runs can then share a draw while retaining every triangle in its original position in the index stream. With no other state differences, eleven groups of three and one of two would total **35 draws**, a theoretical saving of 24. The moving camera sees different subsets. Neither count predicts the FPS gain.

Any level can benefit when adjacent opaque runs differ only in vertex lighting. A single-material rock, a texture transition and a translucent window see no benefit. No object names, mesh categories, material names or level-specific rules enter the decision.

## How much can export order alone change?

A [separate experiment](../diagnostics/faery-garden-lap-2026-12-22/README.md) reordered opaque faces in copies of the cottages, using a live switch to compare them with the original meshes. The procedure grouped by texture and lighting state. It kept the vertices, material assignments and transforms. It deliberately changed the order of the triangles. The production exporter and renderer retain their current behavior.

Across **292 matched desktop views per test**, the twelve-house garden saved 5–23 indexed triangle draws per view, averaging 16.4. The sixteen-house night garden saved 5–31, averaging 20.9. All 876 pairs matched in full-frame RGB and submitted index count. The five views at seconds 215–219 saved 13.4 draws on average with twelve houses, compared with 21.2 at 225–229. These are measurements of sorting on the reviewed assets. A count of draws the proposed shader can merge still needs the backend checks below.

**Defer this for Færy Garden.** In the [paired night test](../investigations/2026-12-22-faery-garden-lap.html), the slowest five seconds went from 20.2 to 20.0 FPS and the lap average went from 24.29 to 24.25 FPS. Cutting 14.8% of draws in this export did not improve playback. Revisit the order-preserving proposal when a moving scene shows a sustained submission bottleneck.

## First measure the eligible boundaries

1. In the [GL backend](../../wfsource/source/gfx/glpipeline/backend_modern.cc), record why each **actual** static flush happens. Count a candidate only when all checks except the prelit flag would have passed, including intervening state changes, page ownership and matrix slots. Track separate totals for untextured, textured and ineligible paths. Count only nonempty draws after culling.
2. For a baseline, use the revised garden, 12 houses, seed 121, both mesh switches on, visible FPS and hidden settings. Repeat the [lap protocol](../diagnostics/faery-garden-lap-2026-12-22/README.md). Compare the slowest rolling one-, five- and fifteen-second intervals, including both bench transitions and the return to the oak. Log the biggest frame spikes separately and check whether they repeat at the same points. Check an unrelated level with mixed lighting and one with few or no candidate boundaries.
3. Stop if candidates are scarce in the slow sections. Use the moving data to decide whether face selection would be a better next target. The front-view audit alone is insufficient.

## Implementation after approval

### Carry one triangle flag through the bake

The [loader](../../wfsource/source/gfx/rendobj3.cc) already groups faces by material in first-use order. Keep that order. [Static recording](../../wfsource/source/gfx/glpipeline/static_mesh.cc) stores the lighting flag in `RecordedFace::prelit` and each material group. Carry it into the corresponding [RBStaticTriangle](../../wfsource/source/gfx/renderer_backend.hp) before compaction, initialize every producer, and include it in recording validation. Check material invalidation and rebaking if the flag changes. Keep group metadata for fallback draws.

The [compact vertex](../../wfsource/source/gfx/glpipeline/compact_vertex.hp) has 28 bytes. Its fourth color byte currently identifies the divisor used to restore the source RGB. Opacity is supplied separately. Use four codes without changing the vertex stride, attribute count or RGB precision.

| Source RGB divisor | Lit | Prelit | Existing normalized alpha test |
|---:|---:|---:|---|
| 256 | 0 | 1 | Below 0.5 |
| 255 | 255 | 254 | Above 0.5 |

Write the same code to all three corners. In the built-in compact vertex shader, recover the byte with high precision using `floor(a_color.a * 255.0 + 0.5)`. Codes 1 and 254 select prelit. Keep the original RGB expression. Where the current program computes vertex lighting, use the existing calculation for lit vertices when global lighting is on and a factor of one for prelit vertices. Keep fog, UV2, lightmaps, local lights, emission, shadows and postprocessing unchanged.

### Relax one condition in the batch key

- Start with **opaque, untextured, compact static geometry** using the built-in STND program. Support a dedicated buffer within one mesh and the existing shared-page path. Require matching programs and passes, full opacity, no cutout, and all normal state and capacity checks.
- Track whether the open batch uses the packed lighting mode. Flush when that mode changes. Only in that mode may adjacent runs differ in prelit state. Supply the global lighting uniform with the existing workload overrides. The last triangle's lighting flag must never determine lighting for the whole batch.
- Keep palette values, modulation, texture binding, blending, depth state, matrix identity and page limits as barriers wherever the current backend requires them. Retain the original transforms and projection for each slot. A repeated slot with a different transform still flushes.
- Keep the current path for streamed and noncompact geometry, textures in the first iteration, translucent or cutout draws, custom shaders, style effects, IMPA, matte or shadow passes and other backends. IMPA uses the prelit flag in program selection. Removing that check globally would change its behavior.
- Add an independent live rendering setting for the experiment, initially off. Switching modes must flush pending work. Ensure previously baked buffers, shader reloads and context recreation select a compatible decoder. The off path must preserve the original uniform and draw boundaries. Measure any packing or shader overhead even when there is nothing to combine.

## Acceptance and rollback

| Check | Required evidence |
|---|---|
| Encoding | Round-trip both RGB divisors and both lighting states. Check exact corner colors, normal decoding, 28-byte stride, UV2 offsets, and the existing unpackable fallback. |
| Draw safety | Extend the [GL regression](../../tests/frame_profile_flush_gl.cc) with lit → prelit → lit, the reverse order, an intervening texture, culled runs, changed palettes, repeated slots and unequal transforms. Compare emitted triangle order, counts and matrices. |
| Image fidelity | With the FPS overlay excluded, match pixels on the same backend at morning, dusk, the lantern round, close doorways, equal-depth faces and the bench. Test global lighting off, lightmaps, fog, local lights and toggling back during play. |
| Performance | Compare off → on → off on cast1 using the same build and advancing clock. Lead with five-second FPS and intervals longer than two refreshes. Check draw counts and submission CPU alongside face selection, index construction, transfers and director work. Repeat on cast2 and the unrelated levels. |
| Decision | Require a repeatable gain in the worst moving sections, identical images and no meaningful regression in the full lap, frame spikes or controls. Check both the original worst interval and the new minimum anywhere on the route. Otherwise leave the option off and remove the experimental path if its costs outweigh its benefit. |

Use normalized scanlines at 60 Hz and 1,125 scanlines per refresh for CPU comparisons. The 30 FPS budget is 2,250 scanlines. These units express measured time independently of physical scanout.
