# Mesh reuse during level creation and export

**Integrated on `2026-new-level` · 20 December 2026.** See the [21-clock comparison and measurements](../investigations/2026-12-20-wind-orchard/results.md). Mesh reuse is an exporter operation. Wind Orchard adds a native settings actor after Shackleton and keeps the existing renderer. The measurement set predates the addition of Shackleton as clock 22. The table below records the starting point.

**Standard authoring workflow.** Leave Mesh Name blank for automatic reuse of byte-identical exports. Keep explicit references when names have external meaning. For different appearances, see the [material override audit](../investigations/2026-12-20-material-overrides.md) before introducing a new geometry format. Never discard material, UV, color or rig differences to make exports compare equal.

## Existing levels with distinct filenames

The [December 21 sweep](../investigations/2026-12-21-level-mesh-sweep.md) enables `SHARE_MODELS=1` in a level’s `mesh.flags` when nothing outside the level needs to look up a removed model name. This passes `--share-models` to levcomp. It compares whole exported model files within each room and PERM separately, keeps the first filename and assigns contiguous IDs. Explicit source names remain editable. Leave this off for assets referenced by external name or ID. Inspect debug tools for assumptions about the number of actors per filename.

For solid color variants, the [clock helper](../../wflevels/clock_common/model_colors.py) moves the varying slots into the first three positions and emits one-time writes through the director. Reserve cell 1812 in clocks using this helper. Recheck effective material values per actor and compare fixed captures after changes.

## What the current player does

Suppose 100 independently placed actors in one asset slot all use `tree.iff`. One filename is sufficient to pack that model once. Moving one tree does not require a new mesh. The loader can still allocate 100 sets of vertices, and a view containing all 100 actors can still require 100 draws for one opaque material run per actor. A hidden actor, an extra material or a different rendering path changes that count.

| Owner | Current behaviour | Proposed responsibility |
|---|---|---|
| Level creator | [Linked Blender data](../../wftools/wf_blender/export_level.py) lets the exporter reuse a mesh filename. | Choose the prototypes, pivots, transforms, independent actions and truly static scenery. |
| Exporter | Reuses the same mesh datablock. Separately created identical datablocks can acquire different names. | Find exact duplicate exports while building. Offer a report before rewriting any references. |
| Level compiler | [Asset registration](../../wftools/levcomp-rs/src/asset_registry.rs) uses the lowercased filename and room slot, including the permanent slot. | Retain slot lifetimes. Validate references, report duplicate payloads and prepare any future group membership offline. |
| Player | [Actor binding](../../wfsource/source/game/actor.cc) creates a render object per mesh actor. [Mesh loading](../../wfsource/source/gfx/rendobj3.cc) allocates vertex and material data. [SetModelView](../../wfsource/source/gfx/glpipeline/backend_modern.cc) flushes pending GL work. | Keep ordinary draws initially. Avoid runtime content hashing, duplicate searches or rediscovering static groups every frame. |

## 1. Reuse the source directly

- [x] Establish a baseline from a pinned checkout. Save object names, mesh references, packed bytes, material assignments and reference views. Use [Metronome Forest](2026-11-24-metronome-forest.md) for moving objects and a fixed group of decorative posts for static geometry.
- [ ] Define each interchangeable mesh once at its local origin. In Blender use linked duplicates. In a generator create several objects referencing the same mesh data. In hand-authored levels repeat the same Mesh Name. Keep scripts, collision, visibility and placement per object.
- [ ] Verify one packed ID per filename per slot. Confirm equal geometry and material bindings after export, including a clean rebuild. Never assign the same filename to different geometry to force sharing.

**Metronome control.** Keep all 120 pendulum actors and their existing deformation calls. Change only the source meshes to one plain and one green. The expected reduction is 118 packed model records if both variants stay in the same slot. Verify eight green and 52 plain at 10:08, one visible pendulum per position, independent rotations, transitions through 10:59:59 and 11:00:00, and the night lamps. Count static eligibility separately. Zero-amplitude deformation still requests writable geometry. A later rigid control must start fresh and hold mesh sharing constant.

## 2. Make blank Mesh Name mean automatic export and reuse

**Authoring rule.** A creator can model normally and leave Mesh Name blank. The exporter writes the mesh, finds identical exports and supplies the resolved filename in the generated level. Linked duplicates remain convenient but optional. An explicit name requests a stable filename and still receives content checks.

**Before this change.** [The Blender exporter](../../wftools/wf_blender/export_level.py) generates names for new meshes from the object name or shared-library datablock name. Its reuse cache keys on the Blender mesh datablock name. It does not compare the serialized bytes of independently authored copies. The importer stores an empty `wf_original_mesh_name` for actors without a mesh. Its bounding-box helper can have polygons. Preserve that distinction separately from the editable field.

| Author input | Proposed exporter result |
|---|---|
| Blank, genuine renderable geometry | Export to memory or staging. Reuse an exact match in scope or write one deterministic generated filename. Emit the resolved name for every actor. |
| Blank plus one explicitly named identical mesh | Prefer the explicit name for the whole group, even if encountered last. |
| Same explicit filename, identical export | Write once, reference it from every actor. Check case variants using compiler normalization. |
| Same explicit filename, different export | Fail before replacing any output. Identify both objects, the normalized path and the first differing export property or byte. Never silently rename an explicit request. |
| Different explicit filenames, identical export | Report the duplicate. Preserve both names because they may be independent external contracts. Let the creator clear one to opt into reuse. If several explicit matches exist, resolve blank copies to the first stable normalized name in scope. |
| No render mesh or imported helper | Keep meshless actors meshless. Never export a proxy cube. Preserve an intentional external reference without replacing its file with a helper. Diagnose missing required assets. |

**Resolve in two passes.** First collect actual renderable exports and reserve explicit paths. Compare every candidate, including linked datablocks with differing per-object export settings. Check filename conflicts across the entire output directory, including a shared mesh library. Then assign automatic names, disambiguate generated-name collisions deterministically, write each accepted file once and emit a single authoritative Mesh Name field per mesh actor. Do not let schema defaults override the resolved name. Leave authored blanks blank in Blender. Keep per-object transforms outside the comparison unless they change exported bytes.

**Example.** With three identical trees, two blank names and one `oak.iff`, all three actors should reference `oak.iff`. A fourth tree with different UVs and a blank name gets a separate generated file. Giving the fourth tree the same explicit `oak.iff` must produce a diagnostic. Reorder the objects and repeat the test with identical results.

### Export checks

- [ ] First produce a read-only report grouped by level and asset slot. Include object, source name, candidate canonical name, number of copies, bytes and exclusion reason. The [historical census](../investigations/2026-12-20-wind-orchard/mesh_census.csv) compares complete model bytes within levels. It does not resolve slot lifetimes or external identity dependencies.
- [x] Compare the actual exported representation. Use immutable byte keys for hashed lookup and full equality. Include materials, texture bindings, UVs, winding, normals, animation and deformation data. Recheck after packing. Leave ambiguous references unchanged.
- [x] Select a deterministic canonical name and rewrite generated references only when safe. Preserve source files, explicit external names and actor identity. Report case collisions and reject different data targeting the same normalized name. Avoid moving a room asset into permanent memory merely to collapse duplicates.
- [ ] Test linked versus independent duplicates, a one-byte material change, different rooms, case variants, scripted references and two successive clean exports. Verify that the second pass makes no further changes.

## 3. Merge static decorations only when it helps

- [ ] Have the generator or exporter bake eligible transforms into ordinary meshes by room, spatial cell and compatible material run. Preserve UVs, transform normals correctly and verify winding and bounds. Exclude mirrored transforms until tested.
- [ ] Preserve separate actors for independent animation, switches, picking, collision, LOD, mutable materials and script references. Exclude order-sensitive transparency. Keep objects whose independence cannot be proved. Check actor indices and generated references after any merge.
- [ ] Compare unmerged and cell-merged stationary posts with an unchanged moving scene. Sweep cell size. A merged mesh can duplicate vertices, increase package size and keep off-screen geometry visible. One mesh may still have several material draws.

## 4. Decide whether any runtime change is warranted

| Observed constraint | Next decision |
|---|---|
| Packed size only | Stop after source reuse or exporter deduplication if sufficient. |
| Too many stationary draws | Prefer measured offline merges where independence can be discarded. |
| High resident geometry memory with independent actors | Consider a separate immutable geometry cache keyed by packed asset and lifetime. Keep mutable state private. Verify deformation isolation and unloading. |
| Submission overhead still limits independent rigid objects | Consider compiler-prepared groups and GPU instancing. Precompute membership, static transforms, compatible state and conservative bounds. No new author-facing placement format is assumed. |
| Sampling, overdraw, simulation or animation dominates | Address the measured bottleneck. A smaller draw count alone is insufficient evidence. |

For the last two engine proposals, obtain explicit approval before modifying the runtime. Specify how the compiler communicates any new data, how unsupported backends use ordinary draws, and how to handle visibility, changing poses, state overrides and invalidation. A camera-dependent list of surviving triangles from one actor cannot be reused blindly for another orientation.

## Evidence and decision

Compare packed outputs from separate deterministic builds for storage. For runtime comparisons use live level settings in one build, fixed camera and time, then repeat the same moving route. Keep the normal defaults. For alternative baked assets, include both variants in the test build and switch visibility as a group. Do not attribute the combined build’s memory footprint to either variant. Measure isolated allocations from clean loads separately. If a live switch is infeasible, record the limitation before proposing engine changes.

Show FPS and record presented and engine FPS in six complete five-second windows per leg after 20 seconds of warm-up, baseline → candidate → baseline. Record settings, hardware, resolution, refresh, draws, submitted triangles, uploads, resident memory and matching images. Accept gains only beyond baseline drift and with behaviour and image parity. Record regressions as well as wins. The [Wind Orchard study](../investigations/2026-12-20-wind-orchard.md) applies this method to a proposed moving landscape.
