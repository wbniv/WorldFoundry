# Wind Orchard

**Standalone desktop prototype · 20 December 2026.** Wind Orchard uses one folded paper rotor for 512 independent pinwheels. At the default count of 256, the median engine FPS with moving rotors was 23.36 → 27.58 → 23.54 for separate → grouped → separate posts. Grouping saved 178 draws. The frozen run was slower with grouping, so the default remains separate. No renderer changes were needed.

![Wind Orchard in Day lighting](2026-12-20-wind-orchard/day.png)

![Wind Orchard at Night](2026-12-20-wind-orchard/night.png)

Wind Orchard shares the mainline registry with [Shackleton Shift](../../wflevels/shackleton_shift_cuckoo_village/README.md), clock 22 in the bundle. See [how to run Wind Orchard](2026-12-20-wind-orchard/results.md#running-wind-orchard).

The [desktop measurements](2026-12-20-wind-orchard/results.md) cover all 21 previous clocks, the new exporter and live post switching. The [Gompa comparison](#the-same-body-with-six-masks) extends the investigation to models with different appearances.

![Cloudgate Gompa in World Foundry, with the clock tower above repeated houses and prayer flags](../plans/2026-12-15-gompa-village-climb/engine/still-24.png)

*World Foundry · Cloudgate Gompa · [PC engine capture](../plans/2026-12-15-gompa-village-climb.md). Look at the recurring houses, then at the unique cliff under them. Those two workloads deserve different treatment.*

## 01 · A clock in the wind

**A clock without a village.** Above a sea of blue-green slopes, tiny folded blades catch sunlight in ribbons of saffron, coral and ivory. At ground level one wheel fills the frame. As the camera rises, its neighbours reveal the outline of a clock. Twelve taller brass markers ring a quiet clearing. Two dark hands keep the time legible even when every wheel is still.

![Wind Orchard design diagram with a central clock, coloured pinwheels and a sample camera window](2026-12-20-wind-orchard/orchard.svg)

*Original plan view · a design study for the proposed level, 20 December 2026. The [browser study](2026-12-20-wind-orchard.html#orchard) lets you move the camera window, change density and vary cell size. Its numbers describe geometry and groups, never predicted FPS.*

**Give the motion a reason.** The short hand points at the hour sector. A travelling ripple follows the minute hand around the field. On the hour, the ripple reaches all twelve brass markers, then recedes. Wind changes blade phase, never clock accuracy. In the Journey view the camera crosses a ridge, slips along a deliberately empty lane and climbs to reveal the dial. At night, use high contrast on the hands and low-intensity tips on the blades. A future bloom experiment can use the same scene.

**Keep the prototype small.** Generate one folded, closed rotor mesh and one stationary post. Keep the posts separate for the baseline. Prepare a second version with stationary posts merged by cell. Use one opaque rotor material with vertex colour and a single neutral tint for the first comparison. Give the posts and rotors clearance at all phases. Use a deterministic list with well-spaced early entries so 64, 128, 256 and 512 placements preserve the original positions. Reserve an area for the dial and a camera lane. Keep hero markers, hands and camera as normal actors.

**Start offline.** Follow the [mesh reuse plan](../plans/2026-12-20-offline-mesh-reuse.md). First share source geometry and verify the packed assets. Then compare separate and merged posts with the rotors still moving. Merging the rotors themselves would lock their relative poses. Only a remaining measured bottleneck could justify further runtime work.

## 02 · Choosing a feature

These priorities reflect the scattered-object brief. The ranking changes if the goal becomes bringing light and depth to existing villages. Effort describes which systems would change, without assuming a delivery schedule.

| Rank | Feature and visual payoff | Existing foundation → missing step | Risk and useful first test |
|---:|---|---|---|
| 1 | **Reuse rotor geometry and merge stationary posts offline.** | Linked meshes and existing Mesh Name references → deterministic duplicate reporting and optional static merges. | Compare package size and visible work separately. Keep rotors independently animated. |
| 2 | **Measure the ordinary renderer.** | Use existing FPS, draw, triangle and upload counters. | Request additional instrumentation only if the measurements cannot explain the bottleneck. |
| 3 | **Scatter and density controls**. Fields feel arranged even at low counts. | Python placement → linked prototypes, stable seed, exclusion zones and inspection in Blender. | Tooling first. Test nested density presets and camera clearance without changing a backend. |
| 4 | **Contact shading and baked occlusion**. Buildings sit on the ground and eaves read at noon. | Vertex colour and fill → shared bake workflow, then a separate occlusion channel only if required. | Art first. Check seams, moving objects, day and night, texture budget and double darkening. |
| 5 | **Material animation**. Convey motion in water, signs and cloth without moving whole actors. | [Opacity currently writes slot 0](../../wfsource/source/game/actor.cc) → [UV offsets and indexed controls](../plans/2026-12-12-material-animation-mailboxes.md). | Medium. Verify atlas boundaries, mip seams, phase reset and batch breaks at the Gompa waterfall. |
| 6 | **Smooth surfaces and LOD**. Curved pottery and flowers survive close camera passes. | Mesh normals and scripted swaps → smooth normal authoring, footprint-based detail and hysteresis. | Medium. Use the [teapot ladder](../plans/2026-10-31-baseline-utah-teapots.md). Shading smooths the interior. Curved outlines need geometry or a different representation. |
| 7 | **Bloom and glow**. Bright objects bleed gently into the night sky. | Luminous artwork → downsample, blur and composite with controlled exposure. | High bandwidth risk. Compare inexpensive halos against a half-resolution pass with a readable dial. |
| 8 | **Reusable effects and artist tools**. Smoke, glow insects and spray can move between scenes. | Existing emitters, deformers and translucent compositor → lifetime curves, preview and budgets. | Sorting and overdraw can dominate. Begin with one reusable effect and test against the current one. |
| 9 | **Scene interchange and visual authoring**. Bring in a decorated scene with fewer manual steps. | [Blender round trip](../plans/2026-04-16-blender-level-roundtrip.md) → [glTF proposal](../plans/2026-07-05-gltf-import-export.md), reusable scene templates and parameter previews. | Broad scope. Start with transforms and materials on one prototype. Round-trip and compare before adding animation. |

**Why defer a general shader graph, virtualized geometry and real-time GI?** Each would create a large renderer or tooling commitment before we know which constraint the next landscape hits. If a day/night art trial shows that contact shading transforms more scenes than object density, move rank 4 to the front. If a fixed-view trace shows texture or fill pressure, prioritize sampling and overdraw over submission.

### Evidence that could overturn the recommendation

**19.98 → 29.74 → 19.97 presented FPS** on Cast1 in [Cloudgate Gompa’s terrace experiment](2026-12-12-gompa-30-fps-and-snow-summary.md). Three fixed-view runs used 20 seconds of warm-up and 30 seconds of measurement each, with atlas mipmaps off, on and off. Reducing terrace triangles alone did little. A different experiment cut waterfall draws from about 287 to 228 while two representative engine windows changed only from 18.87 to 19.97 FPS. These were earlier builds. They illustrate why draw counts alone make a poor success criterion.

**59.33 → 59.24 → 59.62 engine FPS** in [Pier Boogie’s fill experiment](../diagnostics/mondriaan-2026-12-20/fill/README.md#cast1--live-comparison). Cast1, Still, Day, 30 houses, 0% → 100% → 0% fill, six complete five-second windows per setting. The difference was smaller than baseline drift. That experiment measures fill strength. The [independent texture-removal comparison](../plans/2026-12-20-pier-boogie-zero-textures.md) is a separate question. Neither experiment measures instancing or compares engines.

## 03 · What the 21 clocks reveal

Source snapshot `c12e24bcc` · [Clocks roster](../../wflevels/clocks-menu.manifest) · 20 December 2026.

I counted reuse twice. The answer depends on where you look.

| Question | Result | Why it matters |
|---|---:|---|
| How many objects reference a model file? | **2,162** | Includes hidden variants, helpers with meshes and off-camera objects. |
| How many names are distinct within their own levels? | **2,033** | Only **3 of 21** levels already reuse names. An offline export audit can find repeated geometry under different names. |
| How many packed model payloads are distinct within those levels? | **1,554** | **15 of 21** levels contain byte-identical models under separate asset IDs. |
| How many copies beyond the first? | **479** | 23.6% of the 2,033 model records, totalling **1,889,584 bytes** before packaging effects. This is a lead for investigation, not an APK saving or draw count. |

![Bar chart of grouped references versus references used once for seven levels](2026-12-20-wind-orchard/mesh-reuse.svg)

![Stacked bars showing the duplicate binary model records within seven clocks](2026-12-20-wind-orchard/payloads.svg)

**The reversal is useful.** Cuckoo Village shares the same house file across 24 references. Its packed models contain no further exact duplicates. Pier Boogie has 144 names for 144 references, yet only 82 distinct model payloads. Lantern Bridge has 87 names and 67 unique payloads. That does not tell us which trees can share a draw. It tells us to examine the actual model and its material state.

![Metronome Forest day view with twelve columns of five metronomes](../plans/2026-11-24-metronome-forest/day-lamps-off.png)

*World Foundry · [Metronome Forest on PC](../plans/2026-11-24-metronome-forest.md). Sixty visible pendulums can show a phase wave even though only two pendulum variants need inspection.*

### A better first test than a new landscape

The [Metronome Forest generator](../../wflevels/metronome_forest/generate.py) creates a fresh Blender mesh for each actor. It builds **60 plain and 60 green pendulums** and selects one variant at each position according to the minute. The [exporter](../../wftools/wf_blender/export_level.py) reuses a mesh when objects share a Blender datablock. Creating fresh datablocks sidesteps that optimization. The binary audit finds two identical groups of 60, each internally equal. At minute 08 the script selects eight green and 52 plain. We should see 60 pendulums, never 120.

**The hidden cost comes before drawing.** The [exported director](../../wflevels/metronome_forest/metronome_forest.lev) contains **144 zero-amplitude fish deformation calls** across 120 pendulum variants and 24 case columns. The [zForth binding](../../engine/stubs/scripting_zforth.cc) passes both zeroes through. For valid actors, [RenderActor3D::Deform](../../wfsource/source/renderassets/rendacto.cc) requests [writable vertices](../../wfsource/source/gfx/rendobj3.hpi), setting `STATIC_DEFORMED`. The [fish code](../../wfsource/source/renderassets/mesh_deformer.cc) still writes positions and recomputes normals. The [static path](../../wfsource/source/gfx/glpipeline/static_mesh.cc) requires `STATIC_BAKEABLE`. That is a source finding. The 144 call sites do not measure execution cost or prove how many draws occur.

1. **Share source meshes first.** Keep the 120 actors, scripts, rotations, visibility and all deformation calls unchanged. Reuse one plain mesh and one green mesh. Compare packed models and reference images. Expect 118 fewer model records if both sets share one asset slot.
2. **Isolate zero-amplitude deformation separately.** Hold mesh reuse fixed. Compare fresh actors with and without the calls, checking positions, normals, lighting and static eligibility. Disabling calls on already modified actors does not restore the original static state.
3. **Measure ordinary rendering.** If it meets the target, stop. Consider an instanced comparison only if submission still limits independent motion. At minute 08, eight green and 52 plain pendulums must remain visible across every rendering variant.

**Reproduce the census.** Run `python3 docs/investigations/2026-12-20-wind-orchard/mesh_census.py c12e24bcc` in the checkout. [Script](2026-12-20-wind-orchard/mesh_census.py) · [21-row CSV](2026-12-20-wind-orchard/mesh_census.csv) · [level compiler lookup](../../wftools/levcomp-rs/src/lev_parser.rs) · [asset registration](../../wftools/levcomp-rs/src/lvl_writer.rs).

The script reads the first Mesh Name field per exported object, matching the compiler’s first-field lookup. It scans the committed standalones for bounded model assets with a vertex block, checks length fields, drops the outer asset ID and compares complete model bytes. For every clock the number of matched records equals the distinct source name count. This is a check on this exporter and roster, not a general binary parser. It misses geometric lookalikes with different vertex order, baked positions or materials. Counts restart per level. Reusing a file, reusing GPU storage and submitting one draw are three separate decisions.

## 04 · How other engines draw repeated objects

### Placement and variation

Unreal separates **where** to place things from **how** to draw them. Its [Procedural Content Generation framework](https://dev.epicgames.com/documentation/unreal-engine/procedural-content-generation-overview-for-unreal-engine) processes points with attributes such as density. A designer can reject a steep slope, thin the field beside a path and keep a manually placed centrepiece. Static Mesh Foliage and [ISM or HISM components](https://dev.epicgames.com/documentation/en-us/unreal-engine/instanced-static-mesh-component-in-unreal-engine) organize repeated meshes. Per-instance data can change a material without creating a material for every object.

**Trade-off.** HISM’s static hierarchy suits large stationary populations. Movement changes that calculation. Unreal’s [mobile rendering table](https://dev.epicgames.com/documentation/unreal-engine/rendering-features-reference) excludes Nanite and Lumen on the listed standard mobile paths. A desktop rock vista says little about a Chromecast. For a browser, distinguish [Pixel Streaming](https://dev.epicgames.com/documentation/unreal-engine/pixel-streaming-in-unreal-engine) from World Foundry’s local WebGL execution. Streaming adds a rendering host and a network dependency.

### Drawing in groups

![Unity instanced spheres demo and its statistics overlay](2026-12-20-wind-orchard/unity.jpg)

*Unity Technologies · [GPU instancing demo, archived 2019.4 manual](https://docs.unity3d.com/2019.4/Documentation/Manual/GPUInstancing.html). The historical screenshot illustrates the statistics overlay. The API assessment uses Unity 6.*

Unity gives both the artist and programmer a route to repeated geometry. Terrain details expose variation while [GPU instancing](https://docs.unity3d.com/6000.0/Documentation/Manual/GPUInstancing.html) and [RenderMeshInstanced](https://docs.unity3d.com/6000.0/Documentation/ScriptReference/Graphics.RenderMeshInstanced.html) give more explicit control. The latter culls and sorts a group by its bounds. A visible corner can keep a large group alive. The [Frame Debugger](https://docs.unity3d.com/6000.0/Documentation/Manual/FrameDebugger.html) complements the [Profiler](https://docs.unity3d.com/6000.0/Documentation/Manual/Profiler.html) by showing which events built an individual frame.

**Trade-off.** The [SRP Batcher](https://docs.unity3d.com/6000.0/Documentation/Manual/SRPBatcher.html) reduces state setup costs. Instancing reduces repeated submissions. These optimizations are distinct, and pipeline compatibility decides which path runs. Unity 6.0’s [URP GPU Resident Drawer](https://docs.unity3d.com/6000.0/Documentation/Manual/urp/gpu-resident-drawer.html) requires Forward+ and compute support and excludes OpenGL ES. Ordinary supported instancing is the more useful reference for this project.

**Useful diagnostic.** Have the build report list candidate groups, object names, materials, estimated runs and why each excluded object must remain independent. Compare these estimates with actual frame counters.

### A portable starting point

![Godot 3D editor showing a target surface populated with tree meshes](2026-12-20-wind-orchard/godot.png)

*Godot contributors · [Populate in MultiMeshInstance3D](https://docs.godotengine.org/en/stable/tutorials/3d/using_multi_mesh_instance.html). The artist chooses a source object, target surface, count and variation.*

[MultiMesh](https://docs.godotengine.org/en/stable/classes/class_multimesh.html) gives a mesh a collection of transforms, colours and custom data. The [fish tutorial](https://docs.godotengine.org/en/stable/tutorials/performance/vertex_animation/animating_thousands_of_fish.html) passes individual phases and speed into a shared vertex animation. That maps directly to a gust rolling across pinwheels. This explicit interface fits World Foundry’s generators and limited set of shader families.

**Trade-off.** Godot’s [automatic instancing](https://docs.godotengine.org/en/stable/tutorials/performance/optimizing_3d_performance.html) is specific to Forward+ in the cited documentation. The [web renderer](https://docs.godotengine.org/en/stable/tutorials/rendering/renderers.html) uses Compatibility. Explicit MultiMesh has [group visibility](https://docs.godotengine.org/en/stable/tutorials/performance/using_multimesh.html). Partition large fields by space and measure how many extra objects each visible cell draws.

**Useful distinction.** World Foundry already records the mesh and transform on each actor. Use those existing fields as the source of truth. Only consider a compiled group representation if later measurements justify a backend change.

[PlayCanvas hardware instancing](https://developer.playcanvas.com/user-manual/graphics/advanced-rendering/hardware-instancing/) exposes the buffer directly. A matrix is easy to inspect. Compact position and scale data become worthwhile only after measuring upload or memory pressure. Its [browser editor](https://playcanvas.com/products/editor) also makes real-time collaboration an everyday authoring workflow, an important competitor for `wf-edit`.

Bevy’s [automatic instancing example](https://bevy.org/examples/shaders/automatic-instancing/) uses shared mesh and material handles on ordinary entities. A tag supplies an index for per-instance variation. The artist or level script need not manage every draw. Its [Rust ECS](https://bevy.org/) separates simulation identity from rendering decisions.

## 05 · What can be done offline?

![Creator and exporter prepare shared assets and static scenery before any optional GPU work](2026-12-20-wind-orchard/paths.svg)

**Blender workflow.** Leave Mesh Name blank on real rotor geometry. The exporter writes one file per distinct exported model and fills in the references automatically. If one matching rotor is named `rotor.iff`, prefer that name. Repeated explicit names must agree byte for byte or fail before overwriting anything. Imported helper boxes remain excluded. The [export plan](../plans/2026-12-20-offline-mesh-reuse.md) covers conflicts and order-independent tests.

**Reusing `rotor.iff` is sufficient for asset reuse in one slot.** The [exporter](../../wftools/wf_blender/export_level.py) reuses linked meshes and independently created byte-identical exports. The [compiler](../../wftools/levcomp-rs/src/asset_registry.rs) looks up the lowercased filename and room slot. A hundred references in that slot can resolve to one packed model. The creator supplies placement and independent behaviour with existing actors.

[Actor binding](../../wfsource/source/game/actor.cc) still constructs an individual render object. The [mesh reader](../../wfsource/source/gfx/rendobj3.cc) allocates its own vertex and material arrays. On GL, changing the model-view matrix flushes pending geometry. Packed size, live geometry memory and draw count therefore need separate measurements.

| Step | Work done before launch | Player impact |
|---|---|---|
| Author | Link identical geometry and place each copy independently. | Existing actors and ordinary draws. |
| Export | Implemented exact duplicate detection with full byte and binding checks. Bake compatible fixed decorations in small cells. | Existing meshes. A static merge trades independent control and potentially memory for fewer submissions. |
| Compile | Preserve asset slot lifetimes and validate dependencies. Report candidate groups and exclusions offline. | No runtime duplicate search. |
| Only if justified | Prepare group membership, bounds and fixed transforms offline for an approved instancing experiment. | The renderer must still handle changing poses, view visibility, exceptional state and actual GPU submission. |

### The same body with six masks

**29.45 → 29.40 → 29.46 engine FPS** on cast1 at the same moment in Cloudgate Gompa’s hour show. Six dancers can reuse one body model while keeping six separately textured masks. The Split-only build saved 135,168 bytes and added six draws per frame. The FPS difference was smaller than the variation within each run. Shared (called Split in the captures) is now the default. Only Gompa keeps Original for live testing. [See the full level sweep](2026-12-21-level-mesh-sweep.md).

Across 22 clocks, 42 groups had the same vertex positions and faces but different appearances. Six groups differed only in material color. The dancers differed in mask UV coordinates, so a color override would have lost texture detail. The existing exporter handled the separated bodies without a new geometry format.

![Split dancers in the Journey camera](2026-12-20-material-overrides/journey.png)

[Investigation](2026-12-20-material-overrides.md) · [Cast1 settings and scenes](2026-12-20-material-overrides/cast1/scenes.jpg) · [18 FPS windows](2026-12-20-material-overrides/cast1/windows.csv)

### Conditional renderer experiment

The following notes apply only if ordinary rendering misses the target because of draw submission. They are outside the initial level work. A memory bottleneck alone would call for evaluating immutable geometry sharing separately.

**The obstacle is the index list.** Inspect [the backend contract](../../wfsource/source/gfx/renderer_backend.hp), [static mesh selection](../../wfsource/source/gfx/glpipeline/static_mesh.cc), [GL submission](../../wfsource/source/gfx/glpipeline/backend_modern.cc) and [Metal submission](../../wfsource/source/gfx/metal/backend_metal.mm). The shared GL path streams triangles or reuses baked vertices. For eligible baked runs the CPU can still test faces against the current view, upload surviving indices and call `glDrawElements`. The streamed path calls `glDrawArrays`. Metal submits its own triangle batches. The inspected interface has no corresponding instanced draw operation.

Rotate two identical pinwheels differently. A face can point towards the camera in one and away in the other. Reusing the first pinwheel’s surviving triangle list for the entire field would make pieces disappear. **Start with a complete shared index list and test hardware face culling against the ordinary reference.** Verify winding, coordinate conversion and double-sided behaviour. Keep mirrored scales, dynamic deformation, cutouts, transparency, mattes and unverified custom programs on their existing paths initially.

| Proposed change | Boundary and correctness condition |
|---|---|
| Compiler group identity | Prepare candidates offline by mesh, slot, texture page, shader, pass, lighting, palette, LOD and depth and cull state. Preserve ordering barriers. |
| Placement data | Begin with translation, rotation and positive uniform scale. Transform normals consistently. Keep tint optional and default to white. Use a stable ID independent of draw order. Validate bounds over the full spin. |
| Runtime visibility | Use prepared cell membership. Reject invisible cells, update moving poses and fall back to ordinary draws for changed or incompatible state. Respect backend limits. |
| GL, GLES and WebGL 2 | Use an instanced attribute stream and [indexed instanced draws](https://docs.gl/es3/glDrawElementsInstanced). Check available attributes and reset [divisors](https://developer.mozilla.org/en-US/docs/Web/API/WebGL2RenderingContext/vertexAttribDivisor) on ordinary draws. Rebuild buffers on context loss. [WebGL 2 call](https://developer.mozilla.org/en-US/docs/Web/API/WebGL2RenderingContext/drawElementsInstanced). |
| Metal | Provide a separate per-instance buffer and [instance count](https://developer.apple.com/documentation/metal/mtlrendercommandencoder/drawprimitives%28type%3Avertexstart%3Avertexcount%3Ainstancecount%3Abaseinstance%3A%29). Retain storage until in-flight frames finish. Check matrix convention and GPU capture independently. |
| Fallback and counters | Unsupported backends submit ordinary copies using the same placement list. Never silently lose an object. Extend [existing counters](../../wfsource/source/game/runtime_profile.hp) with submitted copies, groups, bytes updated, skipped cells and reasons for splits. Count real backend draws. |

### Where smaller groups pay off

![A fixed viewport over 450 objects, comparing one cell, a four by four grid and a twelve by twelve grid](2026-12-20-wind-orchard/cells.svg)

In this top-down model, 65 centres lie inside the orange window. One group sends all 450 objects. Six occupied visible cells send 158. Forty send 117. The last split saves 41 copies but adds 34 batches. The winner depends on mesh complexity and driver cost. The model uses points. Real cells must include the extent of blades and all their animation.

**A hand-checkable budget.** Assume 512 identical rotors, 48 triangles each, one opaque run, all visible, eight occupied cells and no capacity split. A separate draw per rotor means 512 rotor draws. One instanced draw per cell means eight. Both describe **24,576 triangles** before face tests. A 64-byte matrix per placement occupies 32 KiB. Rewriting all matrices at 60 updates per second moves 1.875 MiB/s before overhead. A second material or pass may multiply draws. Static merged geometry could also reach eight draws, at the expense of repeated vertices and independent transforms. These are arithmetic examples. The engine’s existing batching, culling and upload behaviour must be measured.

## 06 · A test that can reject the idea

| Phase | Hold fixed | Change live | Evidence to keep |
|---|---|---|---|
| Source reuse | Identical Metronome Forest actors, scripts and poses. | For offline comparison build distinct and linked source variants separately. | Actor references, packed IDs, bytes and matching views at 10:08:22, 10:59:59 and 11:00:00. |
| Static batching | Same moving rotors, camera and seed. | Separate → merged → separate stationary posts. | FPS windows, draws, triangles, uploads, cell visibility and visual parity. |
| Conditional instancing | Shared rigid prototypes and unchanged poses. | Ordinary → instanced → ordinary. Force fallback. | Visible faces, lighting, colour, pivots and restoration. |
| Conditional submission test | Wind Orchard, Still, Day, frozen phase. | Change drawing mode alone at each density. | Presented and engine FPS, draws, triangles, upload bytes and memory. |
| Conditional motion test | Same placement IDs, clock, amplitude and pose function. | CPU ordinary vs CPU instanced. Then CPU vs shader motion with submission fixed. | Phase and tip-position error, update CPU, bytes changed, illumination and motion through a full revolution. |
| Visibility | Fixed density and scene time, identical camera rail and start offset. | One group vs several cell sizes. | FPS by camera segment, cells touched, copies submitted, culling errors and any visible popping. |
| Product | Normal defaults, frame counter, both Still and Journey, Day, dusk and night. | Exercise live count, wind and draw mode, then restore. | Android Dream entry and wake, camera clearances, hardware WebGL 2 context recovery, desktop GL, macOS Metal and iOS Simulator. Record device and simulator separately. |

**Measurement rule.** Compare file size on separate clean builds. For runtime comparisons switch prepared variants in the same running build. Expose post grouping, count, cell size, wind, camera, time and FPS as live controls. Add instancing and motion controls only for approved experiments. Measure isolated memory on fresh loads since two resident variants distort the result. Reset pose and camera to the same anchor. Warm up for 20 seconds after each switch. Record six complete five-second FPS windows per leg, A → B → A, twice. Run Cast1 and Cast2 through the [coordinator](../device-coordinator.md) when available. Log resolution, refresh rate, clock, seed, feature values, thermal drift and capture method. Separate engine FPS from presented FPS. If reporting CPU time, normalize to scanlines at the recorded reference refresh and scanline count and label them as equivalents, not physical scanout.

**Proposed go/no-go.** Require the same visible objects, no new silhouette holes or material leaks, correct fallback and stable memory after repeated scene reloads. Aim for at least **30 presented FPS in every complete five-second Journey window** on each target TV at the selected default. For the instancing decision, require a repeatable gain beyond the two baselines’ drift or a higher density that still passes that floor. If both paths hit the refresh cap, compare sustainable density and render CPU before claiming any speedup. Reduce the default count if needed. If batching loses to a simpler alternative, retain the artwork and the cheaper path.

## 07 · The next decision

**Keep reuse offline.** The 21-clock comparison passed. The first Wind Orchard build uses the ordinary renderer with separate rotating actors and a switch for grouping stationary posts. A runtime cache or instanced drawing would need target-device evidence of a remaining bottleneck.
