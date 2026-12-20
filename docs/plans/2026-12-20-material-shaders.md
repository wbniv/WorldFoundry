# Material shaders in World Foundry

**20 December 2026 · Desktop GL, Android GLES, WebGL 2 and Metal playback verified**

An artist should be able to put thick, glossy paint on a haystack, a thinner coat on the café, and an ordinary luminous dial on the tower. All three should share one camera, one sky and the same moving sun. Changing the haystack's roughness should leave the other two surfaces alone.

**First milestone** — Export two materials on one mesh from Blender, draw both correctly on desktop GL, and change one shader while the level keeps running. The second milestone brings that contract to the other supported backends and validates it on TV. The [shader HOWTO](../howto/shaders.md) covers the tools available today.

## Desktop verification

**PASS · Linux desktop GL, 20 December 2026.** The [reproduction steps](../howto/shaders.md#verify-material-shaders-on-desktop-gl) exercise Blender export and import, Textile packing, model loading and live GL rendering. The six panel interiors matched exactly between static and streamed draws. Reloading `IMPA` changed only the four active slots. Invalid GLSL, missing uniforms, incorrect uniform types and an unknown FOURCC left the working shader intact. Reset reproduced the original panel pixels.

After the synthetic test, [Midnight Painters](../../wflevels/midnight_painters/README.md#selective-impasto) gained nine material assignments. The standalone build grew by 12 KiB. Five fixed-camera views showed relief changes against a zero-strength control.

## Cross-platform verification

Mainline `417049bbd` includes the shared implementation from `43e332800` and the macOS launch fixes from `d4276698f`. [Platform results](../diagnostics/midnight-painters-2026-12-20/deployment.md) cover Cast1, Pixel 8 Pro, Chrome with SwiftShader, macOS and iOS Simulator. Both Metal programs rendered on Apple builds. The desktop reload test remains specific to GL.

The 136-test regression run included registry and default material encoding, slot order, malformed record rejection by both readers, incompatible material rejection and WebGL context recovery. The unsupported renderer check passed below. Cast2 playback, hardware WebGL and physical iOS comparisons remain open. See the [platform checklist](2026-12-20-impasto-all-platforms.md).

### Unsupported renderer verification · 20 December 2026

The Linux release build used `d4d79ef06` with the fallback fix applied locally. The tested Git blobs were `eebea9603` for the renderer header and `7f0b4d509` for the static mesh recorder. A test renderer used GL for rasterization and delegated shader binding to the shared default. A second run exercised GL's own unsupported unlit pass. Each reference forced STND under matching lighting. The six-panel fixture had four active IMPA slots, one ordinary slot and one zero-strength slot. Mailbox 578 was set to 1 to enable surface relief on the older fixture.

| Renderer path | Streamed bindings | Static bindings | IMPA warnings per run |
|---|---:|---:|---:|
| Shared fallback | 48 | 64 | 1 |
| GL unlit pass | 60 | 64 | 1 |

All 72 panel interiors (120 × 240 pixels each, six panels across three frames in each of four runs) matched the ordinary material exactly. The supported GL reload and reset test emitted no fallback warnings. The [headless regression](../../tests/test_material_shaders.py) also verified one report each for IMPA and SKYI across three frames.

Local evidence is in `build-docker/shader-test/fallback/`. The `default` and `unlit` captures use `-0` for streamed and `-1` for static geometry. Compare `default-1-frame0.png` with `default-reference-1-frame0.png` for example. The per-run logs and `result.log` record the binding and warning counts.

## What the experiment established

The [rendering study](../investigations/midnight-painters-rendering.md) led to the separate `midnight-impasto` desktop trial. Its review page is `docs/investigations/impasto/index.html` in that worktree. Twelve captures cover three cameras, two sun bearings and two relief settings. At a fixed camera the live sun reached 25.0° and 154.96°. The highlights follow the painted strokes. The close camera also shows UV seams on the attached straw pieces. The café looks overly glossy at the 85% demonstration setting.

The experiment recognizes the village's mipmapped pigment page, assumes a 1024-texel offset and checks for a 4096 × 2048 page. Packing two 1024² images together increased the standalone level from 21,782,528 to 32,927,744 bytes. Setting strength to zero leaves that allocation in place. Other levels use mipmaps for unrelated reasons. **Replace this convention with explicit material data before sharing the effect.**

## Design boundaries

| Concept | Owner | Responsibility |
|---|---|---|
| Shader | Engine registry and backend implementations | Stable FOURCCs for the shader and its inputs, supported passes, required capabilities and GPU code |
| Material | Blender material slot and exported model | A shader selection, texture references and parameter values |
| Rendering style | Camera and environment | Scene-wide absorption, fog, toon bands and caustics, with consistent composition rules |
| Live controls | Level settings and director | Independent switches, numeric overrides and sun movement for a running level |

Keep backend selection independent of art direction. Use the existing GL and Metal renderers. Ship validated FOURCCs and values in level assets. Keep executable shader source in the engine build and developer reload channel. A level can select several shaders without loading a new renderer.

## 1 · Define the registry and reference scene

Create a small engine-owned manifest and generate the Blender menu, export validation and C++ descriptors from it. Use a **FOURCC** as the canonical shader identifier in Blender, model IFF, runtime bindings, program caches and the debug bridge. Keep the descriptive name as a UI label. Renaming or translating a label leaves the asset bytes unchanged.

| Shader FOURCC | Display name | Scope |
|---|---|---|
| `STND` | Standard | Default material handling |
| `IMPA` | Impasto | First new shader, shared by thin and heavy paint |
| `UNLT` | Unlit | Proposed name for existing unlit behaviour |
| `EMIS` | Emissive | Proposed name for existing luminous materials |
| `TOON` | Toon | Candidate for per-material bands, independent of camera style |
| `WATR` | Water | Candidate for animated surfaces |
| `GLAS` | Stained glass | Candidate for coloured transmission |
| `WCOL` | Watercolour | Candidate for pigment pooling |
| `WOOD` | Woodcut | Candidate for directional hatching |
| `CLAY` | Clay | Candidate for broad rough highlights |

Implement `STND` and `IMPA` first. Keep ordinary unlit and emissive flags working through `STND`. Expose only implemented entries in the Blender picker. The debug interface should list supported FOURCCs, labels, active variants and fallback reasons.

### Input FOURCCs for IMPA

| Input FOURCC | Display name | Type and initial choice |
|---|---|---|
| `DIFF` | Base colour | Required texture, inherited from this slot's existing material texture and UVs |
| `'RLF '` | Relief | Required texture with signed tangent slopes and a ridge mask |
| `STRN` | Strength | 0–1, initially 0.60 on pilot materials. Zero bypasses relief. |
| `GLOS` | Gloss | 0–1, initially 0.30. Scales reflected light. |
| `RGHN` | Roughness | 0–1, initially 0.80. Broadens the highlight as it rises. |

Store exactly four ASCII bytes in reading order. In `'RLF '` the quotes are illustrative and the last byte is a space (`52 4C 46 20` in hex). Preserve that space in JSON and IFF. Validate the four bytes before calling the exporter's chunk writer, which otherwise truncates long tags and zero-pads short ones. Use explicit byte packing in C++ to avoid host-dependent multi-character literals.

Require unique shader codes across the registry and unique input codes within each descriptor. Reuse an input code across shaders only with matching semantics and type. Reject collisions, inconsistent defaults and unsupported combinations during the build.

Make one fixture with adjacent painted and plain faces sharing a base map, two identical paint slots, a different roughness, mirrored and degenerate UVs, a rotating object, a palette surface, a transparent pane and an unlit clock face. Capture the ordinary path before changes. Keep normal level defaults unchanged during evaluation.

**Exit test** — Both authoring and runtime tests read the same descriptors. Changing a material value or label preserves the shader FOURCC.

## 2 · Follow the material from Blender to the GPU

### Authoring and export

Add a World Foundry shader selector to the Blender material panel. Show only inputs defined by the selected descriptor. Provide the same assignments to Python level generators. Present strength, gloss and roughness as percentages, convert once on export and show a warning for a missing map or incompatible pass. Mark a Blender preview as approximate until verified in the engine.

Extend [export_level.py](../../wftools/wf_blender/export_level.py) and its model import path. Preserve the current 264-byte material record. Use an optional sibling chunk, following the per-slot precedent of `OPAC`. The following diagram shows the relevant subset of a model.

```iff
MODL
├── VRTX  mesh vertices
├── MATL  existing material slots
├── OPAC  optional per-slot opacity
├── MSHD  shader assignments and inputs
└── FACE  triangles referencing material slots
```

Use the shader FOURCC itself as the tag of each slot chunk inside `MSHD`. Keep slot chunks in `MATL` order, including repeated tags. A two-slot example follows. The first surface uses ordinary shading and the second uses impasto.

```iff
MSHD
├── STND  slot 0, empty payload
└── IMPA  slot 1
    ├── 'RLF '  relief texture reference
    ├── STRN  strength
    ├── GLOS  gloss
    └── RGHN  roughness
```

- Omit `MSHD` when every slot uses `STND`. Otherwise require exactly one shader chunk per slot. Read children sequentially so repeated shader tags survive.
- Use the [existing chunk writer](../../wftools/wf_blender/export_level.py) at both levels. Each chunk has four tag bytes, a little-endian 32-bit payload length excluding its own header and padding, then the payload and zero padding to four-byte alignment. The parent length includes the complete padded children.
- Resolve `DIFF` from `MATL` once. Store the relief texture reference in the four-byte `'RLF '` tag's payload using the material texture filename convention. Encode each scalar as a little-endian 16.16 value. Write inputs in descriptor order for reproducibility and read them by FOURCC. Omitted optional inputs take their manifest defaults.
- Reject unknown shader or input codes, duplicate inputs within a slot, invalid lengths, missing required references and out-of-range values. Report model, slot and quoted FOURCC. Hardware lacking a known shader uses its declared fallback.

**Byte-level tests** — Round-trip two consecutive `IMPA` slots with different strengths, reorder their inputs and verify identical resolved bindings. Check the exact bytes for `'RLF '`, reject a terminating NUL in place of the space, and verify that changing the display label leaves the model unchanged.

### Textures and packaging

Teach resource discovery, Textile and the level packager to collect companion maps, deduplicate identical assets and preserve their page references through standalone and bundled builds. Inspect [the mip pipeline](2026-12-06-production-mipmapping.md) and [Textile](../../wftools/textile-rs/src/mipmap.rs). Verify both the final model and the packaged textures.

- Keep colour and relief independently addressable. Use the same local UVs and a separate atlas transform for each binding. Include gutters, wrap mode and V orientation in tests.
- Start with an ordinary supported texture format. Define the exact encode, filter and decode rules for numerical channels. A flat slope must remain neutral through every mip. Compare a compact two-channel slope texture plus derived gloss against a stored mask before choosing the shipping layout.
- Support an authored height map and a deterministic bake from colour. Prefer authored height for dark pigment and broad strokes. Back up the choice with a known ridge, a flat patch and a mirrored chart.
- Report file size, decoded texture bytes including mips, peak upload memory and sampler use separately. Compare with the current 11,145,216-byte package increase.

**Exit test** — Round-trip the fixture through Blender, model IFF and the level build. Reorder slots, share textures, remove one map and feed truncated data. Inspect the correct per-face assignment after reload. A plain model should produce no extra material chunk.

## 3 · Bind and batch by material

Read the records in [the model loader](../../wfsource/source/gfx/rendobj3.cc). Resolve a material to an immutable binding containing the shader FOURCC, program features, texture handles, transforms and parameter block. Share identical bindings. Keep scene state and light values separate.

| Integration point | Required change |
|---|---|
| [Renderer interface](../../wfsource/source/gfx/renderer_backend.hp) | Accept a resolved material binding and expose capabilities. Keep level names out of the API. |
| [Backend wrapper](../../wfsource/source/gfx/glpipeline/backend_factory.cc) | Capture the binding in recorded state, retain resources until replay and drain before incompatible changes. |
| [Streaming draws](../../wfsource/source/gfx/glpipeline/rendobj3.cc) and [static meshes](../../wfsource/source/gfx/glpipeline/static_mesh.cc) | Pass the same binding per material run. Include it in batch equality and static cache invalidation. |
| [Camera](../../wfsource/source/game/camera.cc) | Keep global style state independent. Specify how each surface shader participates in lighting, style and fog. |

Group compatible opaque draws within the existing ordering rules. Preserve transparent ordering, depth state and cutouts. Program cache keys include backend, shader FOURCC, pass, compile-time features and style variant. Batch keys additionally include actual bindings and parameter values. Moving the sun or adjusting gloss updates uniforms. Neither should trigger compilation.

**Exit test** — Alternate painted, ordinary and painted draws in both geometry paths. Identical adjacent bindings batch together. Different maps or parameter blocks split correctly. Verify no leakage after a level switch, context recreation or resource eviction.

## 4 · Implement impasto and migrate the trial

In [modern GL](../../wfsource/source/gfx/glpipeline/backend_modern.cc), factor shared vertex decoding, palette handling, fog and opacity out of effect-specific code. Retain the current fast ordinary variants. Build only the combinations referenced by a level and prewarm the ones needed for its first visible frame.

1. Transform position and normal into eye space, including compact vertex decoding. Derive the tangent frame from position and UV derivatives. Preserve mirrored chart orientation and use ordinary lighting for degenerate gradients.
2. Decode slopes and perturb the normal. Recompute the directional contribution relative to the original normal. Preserve ambient light. Use the ridge mask, gloss and roughness to bound the highlight.
3. Fade relief as the projected stroke becomes subpixel. Apply camera fog once. Test toon bands and caustics explicitly. If a combination is unsupported, omit the effect and report why.
4. Assign the effect explicitly to wheat, selected plaster and cypresses. Leave sky mattes, luminous windows, dial, hands, paintings, UI and transparent surfaces on their existing paths.
5. Retain live relief, bearing and sweep controls. Add independent gloss and roughness overrides for comparisons. Remove the trial's village-specific renderer setter, mipmap selector and hard-coded page assumptions once the fixture passes.

**Exit test** — Zero strength matches the standard reference. At equal bearings, excluded regions remain unchanged. At 30° and 150°, compare raised-minus-flat images to isolate the contribution of relief. Check a moving camera, a rotating prop, the café at dusk and the full 20-second sweep.

## 5 · Reload one shader by FOURCC

Extend [the debug bridge](../../engine/stubs/debug_server.cc) and [client](../../tests/debug_bridge_client.py) with a scoped developer command. Preserve the existing whole-program diagnostic for [its callers](../../tests/test_phase_b.py). A scoped request identifies the shader FOURCC (for example `"shader": "IMPA"`), target backend, source pair and request ID.

Resolve all active variants of the selected FOURCC. Compile and link candidates, validate required inputs and collect backend diagnostics. Swap the complete set at a frame boundary only if every candidate succeeds. Refresh uniform locations, invalidate stale variants, and retain the replacement source for later variants in that session. Release the superseded programs after queued draws finish. Provide a reset-to-built-in action and clear session overrides on shutdown.

**Exit test** — Reload impasto while the dial and ordinary plaster retain their programs. Break one variant deliberately. The previous image must survive, and the response must identify shader, stage, variant and compiler message. Test reset, late variant creation and an unsupported backend.

## 6 · Verify platforms and decide whether to ship

| Target | Evidence required |
|---|---|
| Desktop GL 3.3 | Golden fixture, reload by FOURCC, context recreation and the twelve village comparisons |
| Android GLES 3 and WebGL 2 | Compile and draw GLSL ES 300 variants, check precision and sampler limits, test resource restoration |
| [Metal](../../wfsource/source/gfx/metal/backend_metal.mm) | Equivalent MSL math, texture encoding, pipeline cache and matched camera captures. Report reload capability independently. |
| Unsupported renderer | Ordinary base material, clear diagnostic once per affected shader, no missing surfaces |

Build and freeze the APK locally. Use the [shared device coordinator](../device-coordinator.md) for cast1 and cast2. Record job evidence, build revision, camera, resolution, time of day, settings, texture memory, draw calls and program links. Use [the village measurement guide](../howto/cuckoo-clock-village/measuring-on-cast1.md).

**Lead with FPS over time.** Show the counter. Prewarm the variants, settle for 10 seconds and record 30 seconds each at relief 0%, 60% and 0% again in one running build. Repeat at the café and farm. Hold the sun fixed. Measure the sweep separately. Record cold start separately too. If reporting timing, use normalized scanline equivalents, state reference refresh and scanline count, and distinguish them from physical scanout.

Agree on the target frame rate and texture budget before enabling a shipping default. Retain the ordinary default if the effect exceeds either budget or loses legibility at TV distance. A zero-strength setting still carries the cost of packaged maps. Also measure a build without those assets.

## Follow-on materials

Only add another registry entry when its inputs or lighting model differ. Use the same fixture, authoring interface, fallback checks and platform matrix for each new implementation.

| Art direction | First implementation question |
|---|---|
| Directional cypress strokes | Can authored orientation and anisotropic highlights follow the foliage without shimmer? |
| Animated oil sky | Can a separate matte shader move the paint slowly while preserving the horizon and day/night transitions? |
| Water and reflections | Which inputs require a new render pass, and can a cheaper animated surface meet the goal? |
| Stained glass | Which effects belong to the glass material and which require transmitted light in the scene? |
| Watercolour, woodcuts and clay | Test pigment pooling, directional hatching and broad rough highlights independently before adding controls. |

For another artist-led village, begin with the [village HOWTO](../howto/cuckoo-clock-village.md) and a catalog of the artist's work. Identify which visible features require geometry, texture, lighting or animation. Use the smallest combination that reproduces those features.

**Next decision** — Review the desktop result before authorizing another backend. Review the village captures before tuning further.
