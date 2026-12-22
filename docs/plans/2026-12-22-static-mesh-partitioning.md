# Partition static terrain at build time

**Proposal · Blender exporter and level compiler first.** A designer makes one continuous surface. The exporter cuts the render geometry into regions, and the level compiler validates and packages them in one model. At runtime the renderer can skip local lighting on distant regions while the lantern still lights the snow around it.

**One actor keeps its transform, collision shape, visibility controls and scripts.** Cutting a surface into 16 regions adds no actors, ticks or mailboxes. The cuts stay fixed. Which regions receive light can change every frame.

![How one surface becomes one actor with multiple render ranges](assets/2026-12-22-terrain-pipeline.svg)

## 1 · What the Beech trial established

**Cast1 went from 12.39 to 14.45 FPS** in the fixed wide winter view at 1920 × 1080 with 100 houses and local lighting enabled. The [existing Beech implementation](../../wflevels/gnome_cuckoo_village/winter_ground.py) uses separate platform actors. The proposed single-actor implementation has yet to be measured.

| Layout | Presented FPS over three visits | Mean FPS | Scene draws |
|---|---|---:|---:|
| Original | 12.36 → 12.36 → 12.45 | 12.39 | 482 |
| Uniform 4 × 4 | 13.18 → 13.09 → 13.18 | 13.15 | 498 |
| Uniform 8 × 8 | 13.00 → 13.09 → 13.09 | 13.06 | 546 |
| Adaptive 4 × 4 | 14.45 → 14.45 → 14.45 | **14.45** | 498 |

![Uniform and adaptive grids at the same scale. Four small regions around the lantern replace three large regions requiring full lighting.](assets/2026-12-22-beech-partitions.svg)

Both 4 × 4 layouts cost the same number of draws. Placing the cuts near the lantern reduced the number of depth-passing samples using the full lighting shader by about **96%** in the [desktop coverage replay](../investigations/2026-12-22-beech-light-coverage.html#ground). The maps omit the burrow opening. Counts include snow decorations. The FPS figures come from [Cast1 measurements with a shared origin](../diagnostics/under-the-beech-cast1-2026-12-22/ground/shared.json).

## 2 · Blender authoring and preview

Add **Render partitions** to static mesh properties. Start with opaque, rigid, standard-shader terrain. Leave external models, animated vertices, transparency and reflective water outside the first implementation.

| Proposed choice | What the designer does | What the exporter does |
|---|---|---|
| Off · default | Author the mesh as usual | Preserve the existing export byte for byte |
| Manual | Place local X and Y cuts in metres | Clip at those coordinates and omit empty cells |
| Uniform | Choose rows and columns | Divide the footprint evenly for comparisons |
| Adaptive | Choose lights or path guides and a maximum region count | Concentrate cuts near the selected lights within that budget |

Preview the grid over the original mesh without editing it. Highlight cells within lamp reach at the current frame. Show original and resulting triangle counts, occupied cells, material ranges, estimated extra bytes and potential draws. A cell containing two materials may need two draws.

**First milestone.** Reproduce Beech with manual cuts. The [current layout](../diagnostics/under-the-beech-cast1-2026-12-22/method.md#winter-ground-subdivision) spans 600 × 400 m. Convert its world X cuts of −4, 6 and 16 m and Y cuts of −13, −3 and 7 m into mesh space. Preserve the 25 × 13 m opening and the separate moving cutaway. Keep the snow decorations identical across comparisons. Generate a preview and statistics before changing the model format.

## 3 · Export the geometry once

Implement one cutter in the [Blender exporter](../../wftools/wf_blender/export_level.py). Call it in `_encode_mesh_iff` after temporary triangulation and before vertex quantization. This gives it access to face corners, both UV layers and baked colours. Reuse the same function for viewport preview and headless builds.

![Cutting a triangle into two regions with coincident edges](assets/2026-12-22-terrain-clipping.svg)

1. Clip each triangle against the cells it crosses. Give faces on a cut plane one owner. Preserve winding, exterior walls and holes. Never cap an internal cut.
2. Compute shared edge intersections consistently. Interpolate UVs, UV2 and colours per face corner so texture seams survive. Use one pivot for every cell. Independently centred tiles previously opened a visible gap at pixel (1544, 466).
3. Quantize once, remove collapsed triangles and verify coverage. Check reconstructed face normals, especially on slopes. Compute bounds from final packed positions.
4. For partitioned meshes, sort by material, then cell, then canonical triangle indices. Build the range table **after** sorting. Keep vertex sharing across cell boundaries wherever the attributes match.
5. Pass the complete model through `_plan_mesh_exports` and `_resolve_mesh_names`. Instances with identical bytes can share geometry. Different layouts must remain distinct even when they use the same Blender mesh.

**Adaptive placement follows the manual test.** For fixed lamps, try cuts at the limits of their influence. For moving lamps, sample the designer’s route and include their radius. Rank candidate cuts by the reduction in surface area requiring full lighting across those samples. Stop at the region budget or when no candidate helps. Compare that estimate against actual camera coverage. For scripted motion with no known route, flag the missing path and offer manual guides. Runtime light tests must remain correct even if the lamp leaves its guide.

## 4 · Validate and package in levcomp

Propose an optional `RANG` chunk after the ordinary faces. This example shows a single-material opaque model. All triangles remain in the normal face list, so drawing the whole model requires no second copy.

```iff
MODL  One static terrain model
├── VRTX  Shared vertex data
├── MATL  Surface material
├── FACE  Triangles ordered by material and cell
└── RANG  Proposed render ranges and local bounds
```

| Proposed data | Meaning |
|---|---|
| Header | Version and number of records |
| First face and face count | Contiguous interval in the final face list |
| Material index and cell ID | One material per interval. Multiple intervals can belong to one cell |
| Local minimum and maximum | Conservative X, Y and Z bounds in the same fixed-point units as the vertices |

The [build script](../../wftools/wf_blender/build_level_binary.sh) supplies model files to [levcomp](../../wftools/levcomp-rs/src/main.rs). Validate before model sharing and packaging. Reject duplicate tables, truncated records, arithmetic overflow, invalid indices, material mismatches, gaps, overlaps and bounds that exclude vertices. Report the model, range and offending value. Check the signed 16-bit face indices before serialization in the exporter as well.

Report vertex, face, range and byte deltas per model. Test identical and differently partitioned instances with model sharing on and off. Include a fixture with two materials crossing the same boundary so a face reorder cannot silently misassign lighting.

## 5 · Select ranges at runtime

**Engine approval is required before implementing this phase.** The exporter and compiler can prepare and verify the data independently. GL currently tests the bounds of an entire static mesh, so the new data alone cannot deliver the measured benefit.

| Code path | Required change |
|---|---|
| [Model loader](../../wfsource/source/gfx/rendobj3.cc) | Read the table and verify that material grouping preserves its face intervals. If the ordering changes, remap the intervals or use the complete mesh. |
| [Static mesh bake](../../wfsource/source/gfx/glpipeline/static_mesh.cc) | Map each interval to baked triangles within its material group. Keep one vertex allocation and retain existing backface tests. |
| [Visibility](../../wfsource/source/gfx/glpipeline/frustum.hp) and [light reach](../../wfsource/source/gfx/glpipeline/light_visibility.hp) | Keep the cheap whole-mesh rejection first. Test surviving regions with the current transform, camera and active lamps. Treat uncertain regions as visible and potentially lit. |
| [GL submission](../../wfsource/source/gfx/glpipeline/backend_modern.cc) | Classify each range before batching, including ranges that share a mesh slot. Keep full and simplified lighting in separate batches. Coalesce compatible opaque ranges when ordering permits. |

![Three frames showing one moving lamp and four offscreen regions](assets/2026-12-22-terrain-lighting.svg)

Illustrative frames with a fixed camera. The white dot is the lamp and the ring shows its reach. At a boundary both adjacent regions can require full lighting.

Today a single illuminated member promotes an entire GL batch to full lighting. Reusing that rule across the new regions would throw away the gain. Start with a flat list of bounds. Add a hierarchy only if region tests become a measured CPU cost.

Keep whole-model drawing available for unsupported backends, passes that cannot safely use the bounds, missing metadata and disabled selection. The actor still ticks when every region is offscreen. No changes to collision, gameplay visibility or scripts.

## 6 · Prove the gain on Cast1

Add a live **Ground comparison** setting in the profiling build. Keep the production defaults unchanged. Hold the camera, season, lamps, bloom, decorations, house count and resolution fixed. Keep **Skip unreachable lights**, frustum culling and static batching independently switchable.

| Live mode | What the comparison isolates |
|---|---|
| Original | Untouched geometry and one ground actor |
| Current Beech tiles | Existing multi-actor implementation as a reference |
| One actor · draw all | Cost of the clipped geometry with range selection disabled |
| One actor · select ranges | Benefit of independent selection on exactly the same clipped geometry |

1. **Check the images.** On desktop GL compare complete and selective draws, including a lamp crossing a cut, a lamp off its predicted route, grazing views, the prior gap, the burrow and season changes. Review continuous motion for cracks, flicker or light popping. Verify whole-model fallback and shared instances with different transforms.
2. **Repeat the [Cast1 protocol](../diagnostics/under-the-beech-cast1-2026-12-22/method.md#winter-ground-subdivision).** Show FPS in the foreground at 1920 × 1080. Warm up for 15 seconds. Cycle 15-second visits, score seconds 2 through 13 excluding the endpoint and collect at least three complete visits per mode. Start with the wide winter view, 100 houses, light rejection on, batching and frustum culling off. Repeat with each optimization and both together, then replay matched Journey segments.
3. **Report presented FPS over time first.** Record settings, windows, scene draws, ranges tested and rejected, full lighting draws, CPU cost, load cost and resident memory. Express timing as normalized scanlines at 60 Hz and 1,125 scanlines per refresh, independent of physical scanout. Check memory in single-layout builds too, since the comparison keeps several variants resident.
4. **Decide whether to replace the Beech tiles.** Require visual and gameplay parity, unchanged actor identity and tick count, a repeatable improvement over the original and no material regression against the current adaptive tiles across the route. If those checks fail, keep the existing Beech implementation and record why. Test a second level before recommending automatic placement by default.
