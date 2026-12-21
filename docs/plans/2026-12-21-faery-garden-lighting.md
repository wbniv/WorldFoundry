# Færy Garden · Light, shadow and glow

**Implementation plan · 21 December 2026**

**Phase 1** Playable garden · **Phase 2** World Foundry lighting · **Phase 3** Garden lighting and choreography

At dusk, the keeper carries a lantern under the bridge. Amber light moves across the stone. The flame disappears behind the pier and its halo goes with it. The cottage beyond still casts a warm, steady patch on its doorstep. We should be able to pause there and explain every patch of light.

| Phase | Deliverable | Ready to advance when |
|---|---|---|
| 1 · Establish the baseline | Preserve the shipped artwork, routes and clock settings from the [village design](2026-12-21-faery-garden.md). | Reproduce the desktop views and record Cast1 playback before changing the renderer. |
| 2 · Build the engine features | Two reusable lighting studies, an offline bake pipeline, live lights and a bloom pass. | The studies meet the visual tests below, with timings and fallback evidence on each platform. |
| 3 · Light the garden | Author materials and lightmaps, attach a light to the keeper, choreograph the porch and water, tune the clock. | Review the same flight in Still and Journey, then verify rotation on devices. |

**Implementation in progress** · Engine work authorized on 21 December. [Desktop captures, test procedure and limitations](../diagnostics/faery-garden-2026-12-21/README.md) · [Blender material setup](../howto/shaders.md#author-lighting-in-blender)

![Desktop night view with the lantern, cottage lights and water reflection](../diagnostics/faery-garden-2026-12-21/Lit.png)

**Independent UV2 is implemented in the Phase 2 worktree.** The Blender exporter preserves seams in both layers. The garden uses 1,622 padded charts on the grounds, stone bridge, old oak and bench. [See matching daylight frames](../diagnostics/faery-garden-2026-12-21/README.md#what-uv2-changes).

Desktop GL, Android GLES and WebGL 2 have rendered the garden with the Cycles diffuse bake, selective emission, moving light, a shadow volume and up to four levels of bloom. The Metal code awaits an Apple build. The garden provides the first integration test. The offline room and interactive sphere studies are available in the lighting review. In-engine room matching and full platform rollout remain separate acceptance steps.

## Migration to Light actors · 22 December 2026

![Rebuilt garden on desktop GL](../howto/lighting/garden.png)

The [generator](../../wflevels/faery_garden/generate.py) now exports `WickLight`, a bridge blocker and sixteen porch points. The [director](../../wflevels/faery_garden/director.py) updates the moving lamp, writes its shadow flag and selects up to eight nearby porches. It scales emission with the daylight envelope. The engine gathers actors for the view without reading garden-specific mailbox addresses. The bake, water and garden controls remain level content.

**Verified on desktop GL.** The rebuilt garden rendered in final and local-light views. Under the Beech uses the same path. The [seven room checks](../howto/lighting.md) exercise shared meshes and automatic pass selection. Repeat the bridge crossing, shadow and reflection checks, house-count changes, context recovery and sustained FPS windows on the migrated build. The earlier Android and WebGL results above cover the previous implementation. GLES, WebGL 2, Metal and fallback verification remain open for this revision.

## Phase 1 · The current garden

![Current evening view with the clock, cottages and stream](2026-12-21-faery-garden/NightArabic.png)

*Desktop capture from the playable level, commit 005480a48.* The windows already change with the evening, and the keeper takes a lower path at dusk. Look at the ground below a window and the stone inside the arch. Those are the first places to judge whether the light reaches the world.

Save matching daylight, dusk, midnight and noon captures. Lock the camera path, simulation tick, time of day, resident count and rendering resolution. Preserve an ordinary scene with no lighting opt-in as a regression test. The Cast1 installation was verified. Collect the playback baseline separately.

## Phase 2 · World Foundry lighting

### Reference A · Where does the light land?

![Godot room without global illumination](../investigations/2026-12-20-engine-comparison/gi_none.webp)

*First · Godot contributors, [room without global illumination](https://docs.godotengine.org/en/stable/_images/gi_none.webp).* Compare the wall beside the opening, the shaded face of the sphere and the space behind it.

![Godot room with direct and indirect light baked using LightmapGI](../investigations/2026-12-20-engine-comparison/gi_lightmap_gi_direct_and_indirect.webp)

*Second · Godot contributors, [direct and indirect light baked with LightmapGI](https://docs.godotengine.org/en/stable/_images/gi_lightmap_gi_direct_and_indirect.webp).* The opening warms the adjacent wall. Light falls away into the recess, and the sphere reads against the back wall. See the [comparison](https://docs.godotengine.org/en/stable/tutorials/3d/global_illumination/introduction_to_global_illumination.html) and [LightmapGI workflow](https://docs.godotengine.org/en/stable/tutorials/3d/global_illumination/using_lightmap_gi.html).

**Build a small matching study.** Use a matte room, side opening, warm adjoining surface, neutral sphere and deep recess. Freeze the view, exposure, materials and source. Capture direct light alone, indirect bake plus live direct light, then baked direct and indirect light. Disable bloom for all three. Use a static sphere for the reference pair and a separate moving sphere to test probe lighting.

**Pass condition.** Mark sample patches on the adjacent wall, floor, recess and far side of a solid partition. Save linear RGB readings alongside the captures. Bounce should warm the wall and reveal depth while the partition blocks the source. Compare against the offline reference at the same exposure. Inspect contact shadows, chart seams and leaks at multiple distances. Reject an across-the-board ambient lift.

### Reference B · How far does the glow spread?

![Bevy bloom study with coloured spheres, dark gaps and live controls](../investigations/2026-12-20-engine-comparison/bloom.png)

*Bevy contributors · [3D Bloom](https://bevy.org/examples/3d-rendering/bloom-3d/) · [published screenshot](https://github.com/bevyengine/bevy-website/blob/main/static/screenshots/3D%20Rendering/bloom_3d.png) · [example source](https://github.com/bevyengine/bevy/blob/main/examples/3d/bloom_3d.rs).* Watch the dark gaps as the spread changes. Keep the controls visible in review captures. Add a separate exposure control in World Foundry so brightness and spread can be judged independently.

**Build a second study.** Place warm, cool and white emissive spheres of different apparent sizes against charcoal. Include a bright unmarked surface, a narrow opaque bar, cutout foliage, translucent wings and a moving occluder. Keep a neutral grey card and the settings overlay in view.

| Artist control | What the comparison should reveal |
|---|---|
| Emission strength and exposure | Change one source or the whole scene independently. Keep the overlay constant. |
| Bloom intensity, threshold and soft knee | Show the onset of glow as a source brightens. Watch for abrupt popping. |
| Radius, low-frequency boost and curvature, high-pass frequency | Move energy between a tight fringe and a broad wash. Keep distinct colours visible. |
| Additive and energy-conserving composition | Compare core brightness, dark gaps and total brightness at the same exposure. |
| Selective emission or scene brightness | Match the general bloom study, then isolate authored emitters for the garden. |
| Resolution and pyramid depth | Check small lights in motion against the cost of each quality setting. |

**Pass condition.** Save a brightness profile across each sphere and the dark gap with bloom off, tight and wide. A broader setting should widen the fringe. Fully covering the source must remove its contribution on that frame. Partial coverage should reduce it smoothly. A visible fringe may overlap an edge. Check the bright unmarked surface stays clean in selective mode and compare UI pixels before and after.

### 2.1 · Frame and material contract

1. Trace the existing Morph tint, prelit surfaces and material bindings with one opaque, one cutout and one blended draw. Record which values reach the shader before clamping. Preserve existing material behaviour when the level opts out.
2. Extend the [material authoring workflow](../howto/shaders.md) in `wftools/wf_blender/material_shaders.py`. Propose stable FOURCCs `EMIS` for emission map, `ESTR` for source strength and `LMAP` for lightmap binding. Check for collisions before generating headers. Document linear units, defaults, UV channel, sampler ownership and missing-resource handling. Allow these inputs alongside STND and IMPA. Bloom belongs to the camera and needs no per-object shader ID.
3. Extend `gfx/renderer_backend.hp` with explicit scene begin and resolve boundaries. Trace world, menu and overlay callers first. In `gfx/glpipeline/backend_factory.cc`, snapshot all new bindings and per-draw intensities for deferred draws. Drain translucency before resolve. Keep UI, fades intended for the final image and FPS outside the bloom pass. Preserve the existing single presentation and never resolve an undrawn frame.
4. Prototype in `gfx/glpipeline/backend_modern.cc`. Allocate scene colour, depth and visible emission for opted-in views. Prefer renderable, filterable half-float colour after capability and framebuffer tests. Decode colour textures once, keep masks and lighting data linear, composite in linear space, then expose, tone-map and encode once. Match the original output with effects disabled.

**Frame order**

1. Clear the view and collect active lights.
2. Shade opaque surfaces and cutouts with baked and live light. Write visible emission with the same depth and alpha tests. Opaque non-emitters overwrite hidden emission with zero.
3. Draw sorted transparent surfaces with coverage-correct attenuation of underlying emission. Resolve multisampling before sampling the buffers.
4. Prefilter the chosen source, downsample progressively, blur and upsample with weighted levels. Combine with scene colour, apply exposure and tone mapping, then draw UI and present.
5. Reuse targets across frames. Release or recreate them on resize, context loss, backend restart and level rotation. Clear all source lists, bindings and history between views.

### 2.2 · Baked direct and indirect lighting

- Add an offline bake step to the level build. Start with a scripted Blender Cycles reference bake. Export static meshes, world transforms, cutout coverage, lights and emissive surfaces in consistent units. Exclude moving geometry. Generate a second, non-overlapping UV set with padded charts and mip-safe dilation. Keep base atlas UVs intact.
- Bake diffuse irradiance without receiver albedo. Support indirect-only and combined direct plus indirect outputs. Store a linear reference, then derive a documented runtime encoding. Record source hashes, bake parameters, resolution, atlas pages, byte cost and tool version. Rebuild stale bakes and flag invalid UVs or missing pages during packaging.
- Carry UV2 and page selection through the writer, loader, compact and streamed vertices and static meshes. Preserve seams when splitting vertices. Sample the lightmap once per receiver, apply albedo once and exclude baked direct sources from the live direct sum. Check texture-unit limits alongside palette and relief maps.
- Bake sparse irradiance probes for moving residents. Interpolate inside the valid volume, guard against samples across walls and define a fallback outside it. Use a probe debug view and move the sphere through the doorway. Its shading should change continuously without a baked ghost.
- For clocks, separate stationary contributions into daylight, night and switchable fixture groups. Blend weights in linear space. A baked shadow cannot track a moving sun. Reserve changing direct light for the live pass. Measure atlas cost before multiplying the number of states.

### 2.3 · Moving light and bloom

- Add a bounded point-light list with position, linear colour, intensity, range and a stable actor attachment. Cull by receiver bounds, cap active lights per quality setting and stabilize selection to prevent flicker. Update after animation so the light follows the prop on the same frame.
- Test a shadowed moving light against a solid pier. Prototype one local shadow map and compare a cheaper authored occlusion volume on constrained devices. Camera visibility controls bloom. Light-to-surface visibility controls spill. A hidden lantern can still illuminate a visible wall.
- Expose the study controls through live settings with resettable presets. Add views for direct, indirect, probes, emission, each blur level and final composite. Make local light, shadows, baked light, bloom and reflection independently switchable. Keep the base flame visible with all effects off.
- Compare reduced-resolution bloom against a depth-tested halo in the same moving study. Label the halo as a reduced quality mode. Reject it if it shines through stone or pops at leaves. If targets or shaders fail, draw ordinary materials, report the unsupported feature once and keep the clock running. Allocate no bloom targets for an ordinary level.

### 2.4 · Verification and rollout

| Order | Evidence required before advancing |
|---|---|
| Desktop GL | Both studies, reference captures, live settings, shader and asset round trips, fallback tests and resource accounting. Review before porting. |
| Android GLES | Both ARM builds. Verify Cast1 and Cast2 through coordinator sessions. Check playback, resume, surface recreation, rotation and saved settings separately from installation. |
| WebGL 2 | Test real browser GPU capabilities, float targets, filtering, precision, resize and forced context restoration. Exercise the reduced path. |
| Metal | After Android and web, implement equivalent render passes and bindings in `gfx/metal/backend_metal.mm`. Compile and capture on macOS and iOS. |

Record **FPS over time** with the counter visible. Repeat each fixed camera run three times after warm-up. Log device, resolution, build, settings, light count, target formats, peak render-target memory and bundle growth. Compare off, baked only, local only, bloom only and combined. Test the worst visible light count and repeated level changes. Choose defaults from the measured runs and document any platform that falls short of the reference.

## Phase 3 · Give the garden its lights

![Garden route, cottages, bridge, clock tree and stream](2026-12-21-faery-garden/layout.svg)

### 3.1 · Author the receivers and sources

Start in `wflevels/faery_garden/scene.py` and `materials.py`. Split glass, frame, flame and handle so the cage stays dark. Bake the tree roots, cottages, thresholds, bridge and banks. Exclude faeries, swinging props, moving water, petals and foliage that changes pose. Test the house-count setting with zero, a partial row and all eight houses. Disable each removed cottage’s contribution and check for leftover shadows. Keep optional houses out of the common bake.

| Source | Surface response | Glow direction |
|---|---|---|
| Keeper’s lantern | One moving amber light on palm, moss and arch | Strongest moving halo, dark cage silhouette |
| Cottage panes and porch | Grouped warm bakes on reveals and doorsteps, driven by actual lit state | Small, steady fringes with darkness between homes |
| Mushroom caps | Restrained colour under selected caps | Keep most caps unlit for contrast |
| Fireflies | Emission only, with individual pulses | Tiny points that survive motion without washing out the bank |
| Clock flowers | Follow the existing hour and quarter-hour cues | Brief petal light, clean dial and hands |
| Pond | Separate ripple-modulated streak using light position, water bounds and visibility | Keep the streak broken and dimmer than the lantern |

### 3.2 · Animate the lantern round

Extend `director.py` and the capture timeline together. Replace the porch’s time-only switch with a deterministic wick cue. Derive the resulting state on entry, seek, midnight rollover and resume. Respect Window lights, Residents, Flight and Daily activities. If the keeper is absent, use the scheduled porch state without spawning a floating lantern.

Start at **17:58:00** with the same camera and clock settings for every take. Continue through 18:00 to test the hour display.

| Elapsed | Action | Review cue |
|---|---|---|
| 0–10 s | Lift the lantern and leave the root door. | Fingers interrupt the flame. The light follows the swinging glass. |
| 10–20 s | Pass the leaves. | Partial coverage reduces the fringe without a flash. |
| 20–30 s | Fly behind the pier and under the arch. | Halo vanishes behind stone. Amber travels across the underside. |
| 30–40 s | Skim the pond and brake. | Ripples break the reflection. Check visibility from the water independently of the camera. |
| 40–50 s | Land and light the porch wick. | Two distinct lights briefly coexist. Leave the porch lit after departure. |
| 50–60 s | Rise to the clock ledge. | The carried light settles. Both hands remain readable. |

### 3.3 · Sign off the level

1. Capture **Still** for the full composition and **Journey** for hand contact, occlusion and the wick transfer. Match the six ten-second windows above for FPS comparisons. Repeat with bloom off, local light off, baked light off and reflection off individually. Preserve ordinary scene defaults outside the comparison.
2. Review day, dusk, midnight and the twelve-flower display with all residents and fireflies. Check Arabic numerals and plain dial, the narrowest gaps between cottages and the brightest wing crossing. Save matched before and after frames at the same exposure.
3. Regenerate the level, standalone bundle, loading art if affected and settings catalog. Verify the Færy Garden menu spelling, persisted controls, ordinary fallback and rotation into another clock. Freeze the release and verify installed hashes and actual playback separately.
4. Add the approved comparison frames, settings and per-platform FPS traces to the village design. Record intentional reductions in quality and any missing evidence before declaring parity.
