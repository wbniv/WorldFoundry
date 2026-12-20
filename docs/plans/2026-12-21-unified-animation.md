# Unified mesh animation in World Foundry

**21 December 2026 · First CPU milestone implemented and tested on Linux desktop GL.** An actor can combine morph targets, weighted joint rotations and procedural displacement in one pose. Each stage receives the positions produced by the preceding stage. The evaluator skips absent stages.

[![A spotted ray lifting its wings in the desktop engine](2026-12-21-unified-animation/ray.png)](2026-12-21-unified-animation/ray.mp4)

**[Watch the three-second swim cycle](2026-12-21-unified-animation/ray.mp4)** · [Blender source and director](../../tests/fixtures/pose_ray/generate.py) · [Build script](../../tests/fixtures/pose_ray/build.sh)

Look at the leading edge, then the wing tips and finally the tail. A shape key changes the wing camber. Each tip bends a little later than the inner wing. A travelling wave ripples the trailing edge and moves the tail sideways. The tail is bound to the root, so its side-to-side movement isolates the procedural contribution. The movie follows the simulation clock. Its playback speed is independent of rendering performance.

## Decision

Use one animation subsystem with a single owner for each mesh's output. The [October investigation](../investigations/2026-10-16-mesh-deformers-vs-joint-rigs.md) asked which representation to choose. The choice belongs to the author of each motion. One animal can use all three.

| Author's intent | Input | Effect on the same mesh |
|---|---|---|
| Change the silhouette or surface colour | Blender shape keys and optional corner colours | Add weighted deltas in the bind pose. A raised fold will follow its wing. |
| Move articulated parts | Armature, bind axes, vertex groups and local rotations | Build joint transforms in parent order and blend up to four influences per vertex. One full weight gives a rigid part. |
| Propagate motion over a surface | A displacement vector and phase delay per point, with a shared phase and amplitude | Apply a wave in model space after skinning. A vertical displacement stays vertical relative to the model even when the wing rolls. |

The first implementation has a fixed order. Skipping a stage connects its input directly to the next stage. A later requirement for motion in a moving joint's frame would need an explicit choice of space. Simply swapping two operations changes the result.

```mermaid
flowchart LR
    R[Immutable bind vertices] --> M[Optional shape and shade]
    M --> S[Optional weighted joints]
    S --> W[Optional travelling wave]
    W --> P[Publish positions and colours]
    P --> N[Update face normals once]
    B[Local joint turns] --> T[Resolve parents]
    T --> S
    C[Phase and amplitude] --> W
```

**One submission per actor.** The [actor](../../wfsource/source/renderassets/rendacto.cc) checks the request before taking writable vertices. The [composite deformer](../../wfsource/source/renderassets/mesh_deformer.cc) owns the existing deformer slot. The [CPU evaluator](../../wfsource/source/renderassets/pose_deform.cc) starts from immutable rest data on every changed pose, so rewinding or repeating a pose cannot accumulate movement. It precomputes delay sines and cosines at load time and uses one sine and cosine pair for the wave each frame. Scratch arrays are allocated at bind time.

Only the complete result is published. Repeating the last accepted channel values skips the update. Changed vertex colours trigger a primitive refresh. Face normals use the final triangles, with the existing rule for degenerate faces. Copies share immutable pose data and have private vertices, faces and primitives. A copy made mid-stroke can return to the original rest pose.

**Existing content.** The five species deformers, the rooted curves and clips in `DFRM`, and the standalone `MRPH` path retain their existing callers. A standalone shape or tint uses kind 7. Use kind 8 for joints, waves or combinations that include either. A `POSE` mesh owns its optional `MRPH` stage. Calling kind 7 and then kind 8 on it would give two writers for the same vertices, so the first call is refused. This milestone provides one procedural operator. It does not convert every existing deformer into a stage.

## Build and run the reference

From the repository root, use a configured desktop build, Blender with the repository's built `wf_core` module and the usual release builds of `iffcomp`, `levcomp` and `textile`.

```bash
cmake --build build-wf-game --target wf_game pose_deform_test deformer_golden_test dfrm_strand_test
tests/fixtures/pose_ray/build.sh
build-wf-game/pose_deform_test --ray build/pose-example/pose_ray/ray.iff
engine/wf_game -L"$PWD/build/pose-example/pose_ray-standalone.iff" -width=960 -height=540
```

The build script takes an optional output directory. It generates the Blender scene in memory, exports the mesh and level, and packs a standalone level. The camera is fixed. The script writes the result of each submission to mailbox 727. The reference has one animated actor, 2,016 exported vertices and 3,996 triangles on the ray, plus a static seabed. No texture maps are required.

## Author a mesh in Blender

1. Set the mesh object's custom property `wf_pose` to true. Supply at least a joint rig or a wave.
2. For shapes, add up to six `morph_*` keys relative to the basis. Their order defines the channel order. The existing [morph authoring rules](../level-building.md#morph-targets-and-the-surface-cap-the-lava-lamp) also cover shade layers and pure tint.
3. For joints, use one Armature modifier with linear vertex-group skinning. Match group names to bones and weight every vertex to one through four bones. Bones are visited depth first, with parents before children and siblings sorted by name. Use [joint_order](../../wftools/wf_blender/pose_chunk.py) when generating scripts. All bones consume channels. The transform from armature to mesh must be rigid or positively and uniformly scaled. Apply shear and nonuniform scale before export. Envelopes, preserve-volume skinning and modifier masks are unsupported.
4. For a wave, add a point-domain vector attribute `wf_wave_offset` in model units. An optional point-domain float `wf_wave_delay` gives the delay in turns. Zero offset anchors a vertex. A quarter-turn delay makes a point peak a quarter-cycle later.
5. Set a conservative actor bounding box covering the whole motion. The animated surface is visual. It does not drive collision shapes or resize the broad-phase bounds.

The [exporter](../../wftools/wf_blender/export_level.py) converts bind pivots and axes into mesh coordinates. It normalizes weights and distributes rounding remainders so the stored bytes sum to 255. More than four influences or an unweighted vertex is an authoring error. UV and colour seams duplicate the corresponding animation data. Two coincident points with different influences, wave data or shape deltas remain distinct when vertices are sorted and merged.

## Channel contract

Send `first-mailbox count 8 actor-index deform-block` once per pose. The return value is a `DeformStatus`. Omit all cells of each absent stage. Every supplied number must be finite.

| Stage, in order | Cells | Meaning | Neutral |
|---|---:|---|---|
| Morph | 10 | Six weights in [−1, 1], three tint multipliers in [0, 1], glow in [0, 8]. Unused weights are zero. | Six zeros followed by four ones |
| Skin | 3 per bone | Local X, Y, Z rotations in turns about the bind axes, applied in that order. Children inherit their parent's transform. | All zeros |
| Wave | 2 | Phase in turns and signed amplitude in [−1, 1]. | Amplitude zero |

The complete three-stage block has at most 102 cells, fitting the existing 104-cell script interface. A ray submission uses `700 27 8` followed by the ray's actor index and `deform-block`. Its channel assignments are shown below.

| Mailboxes | Assignment |
|---|---|
| 700–709 | Arch, five unused weights, RGB tint and glow |
| 710–712 | Root XYZ |
| 713–718 | Left wing and tip XYZ, driven on 714 and 717 |
| 719–724 | Mirrored right wing and tip XYZ, driven on 720 and 723 |
| 725–726 | Wave phase and amplitude |

A successful call returns 0. Missing metadata returns 1, another owner returns 2, non-finite input returns 4 and a bad count or range returns 5. A rejected submission leaves the last published pose intact. The existing stack word `deform` can carry at most eight cells.

## Model data

The example below shows the relevant chunks of the ray. The loader checks the vertex count and stage dependencies before accepting the complete rig.

```iff
MODL
├── VRTX  final bind vertices and colours
├── MATL  material slots
├── FACE  triangle indices
├── MRPH  optional shape and shade deltas
└── POSE  joint hierarchy, influences and wave data
```

[POSE v1](../../wfsource/source/renderassets/pose_deform.h) uses little-endian integers. Signed fixed-point fields use 16.16 precision. Each array is contiguous and follows the preceding field.

| Payload section | Size | Encoding |
|---|---:|---|
| Header | 16 bytes | Four 32-bit words containing version 1, vertex count 1–32,767, joint count 0–30 and flags. Bit 0 requires `MRPH`. Bit 1 enables the wave. |
| Joints | 52 bytes per joint | Signed parent index (−1 for roots), pivot XYZ and three right-handed orthonormal bind axes in column order. Only earlier parents are valid. |
| Bindings, when joints exist | 8 bytes per vertex | Four unsigned byte indices followed by four unsigned byte weights. Unused pairs are zero. |
| Wave, when enabled | 16 bytes per vertex | Displacement XYZ and delay, all fixed point. |

The ray's `POSE` payload is 48,660 bytes. Its separate `MRPH` payload is 40,348 bytes. These are model bytes, independent of texture allocation. Duplicate or invalid pose metadata, conflicting `LRIG` or `DFRM`, and missing or malformed required shapes discard the composite as a unit and leave the mesh at rest.

## Verification and remaining work

```bash
ctest --test-dir build-wf-game -R '^(pose_deform|deformer_golden|dfrm_strand)$' --output-on-failure
pytest -q tests/test_{pose_chunk,dfrm_export,mrph_chunk,fish_deform,swim_deform,lionfish_rig,lava_lamp}.py
```

- **Stage order.** The [fixture writer](../../tests/pose_model.py) and [actor test](../../tests/pose_deform.cc) exercise all six kind-8 combinations. A point at (2, 0, 0) rises by one unit, rotates about an offset child joint and then its parent, and finally rises another half unit in model space. The expected result is (1, 1, −0.5). The second vertex tests a two-to-one blend. The suite also checks malformed files, rejected calls, colour, repeated poses, exact return to rest, copied objects and face normals.
- **Export.** [Blender and Python tests](../../tests/test_pose_chunk.py) check influence rounding, limits, coordinate conversion, UV seams, differing bindings at identical positions and deterministic output. Independent builds of the ray produced identical model and standalone bytes.
- **Desktop evidence.** All three targeted CTests and 58 Python tests passed. The actual packed level played through zForth on Linux with software GL. The clip contains 90 frames from one fixed-step cycle. No device performance conclusion follows from it.
- **Next, verify portability.** Use the same authored ray on Android, WebGL 2 and Metal. Check the two wing extremes, neutral return, the tail and the status mailbox. The code publishes ordinary streamed vertices and uses existing renderer paths.
- **Then extend authoring.** Add named clip sampling, joint translations, blending and event markers when a consumer needs them. Evaluate exposing resolved joint frames for sockets and contact. A clip scrubber and pose inspector should identify missing bones before retargeting across characters.
- **Measure before migrating existing actors.** Compare a representative species with the current deformer and each proposed replacement in one running build. Use live level settings per independently tested feature, a fixed camera, identical residents, visible FPS and complete measurement windows. Preserve the current default. Record animation cost, streamed bytes and whole-frame FPS over time. The [separate GPU experiment](2026-10-16-gpu-skinning-chromecast-experiment.md) has its own adoption decision.
