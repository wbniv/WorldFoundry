# World Foundry shaders · Phong, cel shading, Watercolor and underwater lighting

**23 December 2026 · Merged into `2026-new-level`**

| Feature | Implemented | Remaining work |
|---|---|---|
| [Impasto](2026-12-20-impasto-all-platforms.md) | The Midnight Painters uses `IMPA` for lit paint and `SKYI` for its prelit panorama. The Painted sky setting switches between Prelit and Impasto. | [Platform checks](../diagnostics/midnight-painters-2026-12-20/deployment.md) track remaining device coverage. |
| [Watercolor](../howto/shaders/watercolor/index.html) | Under the Beech has wash and fine-line materials, live wash controls and local lighting. | Review the village lighting choices below. |
| [Diffuse Phong](2026-12-22-phong.html#cast1) | Baseline has three grounded rows of eight pots. Cast1 release measurements cover both mesh paths. | Test closer views and other platforms. [Phase 2](2026-12-22-phong-todo.md) covers level adoption. |
| [Cel shading](#reef) | The Anime boxfish body, Sea Stars rocks and third Baseline row use per-pixel light bands. | Compare Cel directly with Phong on close turns of the fish. |
| [Underwater lighting](#underwater) | Sea Stars and both Thai reefs share absorption and caustic controls. The same water calculation runs with Flat, diffuse Phong or Cel and scene lighting. [Engine captures](2026-12-22-underwater-lighting.html#captures) show the presets. | Check close views and Fine quality, then verify Metal and hardware WebGL. |

**Merge `5e07c7ca9` includes Watercolor, Phong, Cel and underwater lighting.** The [21 Cast1 launches](../diagnostics/2026-12-22-cast1-shaders/README.md) used the frozen release runtime at `f2e880605`. They predate the merge with static-model sharing, batching and local light rejection. Normal mapping is a separate experiment. Gouraud stays deferred. Glossy reflections are outside this diffuse comparison.

| First use | What the viewer should see | First decision |
|---|---|---|
| [Phong and cel shading in Baseline](#baseline) | Three rows of eight Utah teapots under the same light. | How much shape can we recover from the same triangles? |
| [Underwater lighting in Aquarium](#underwater) | Depth colour and moving light coexist with each fish’s shading. | Can we switch either effect independently across all three shading modes? |
| [Watercolor in Under the Beech](#watercolor) | A lantern passes a green door. The wood grain stays on the door and the clock stays legible. | Does the picture need a halo, a wash of warm light or just the painted wick? |
| [Cel shading in Thai Reef Anime](#reef) | A broad shadow travels across the turning boxfish. Its spots stay put. | Can the lighting describe the fish’s shape without making the sand and background jump between tones? |

Keep the reef and village lighting choices independent. A camera can request an illustration style. The level still owns its lights. Start with the simplest lighting that suits each picture.

<a id="watercolor"></a>

## Watercolor · Try the light before choosing the technique

These are existing **Standard** desktop captures from [Under the Beech](2026-12-22-gnome-cuckoo-village.html#watercolor-renderer). The right column isolates the contribution of the existing controls. Neither column previews Watercolor or a renderer failure.

| Current illumination | Corresponding light and emission turned down |
|---|---|
| ![Lantern lights the carrier and boards](2026-12-22-gnome-cuckoo-village/checks/lantern-on.png) | ![The wick remains painted but the pool is gone](2026-12-22-gnome-cuckoo-village/checks/lantern-off.png) |
| ![Fire warms the interior](2026-12-22-gnome-cuckoo-village/checks/hearth-on.png) | ![The same room without the warm contribution](2026-12-22-gnome-cuckoo-village/checks/hearth-off.png) |

**Leave the current village default alone.** After approval, first compare these two shots with and without the wash. Use the same lantern position, fire phase, exposure, clock reading and camera. Then watch the carrier pass behind a root and the flames move beside the small dial. Check daylight snow for stained highlights.

| Trial | Treatment | What would earn its place? |
|---|---|---|
| A · Standard | Existing lights, emission and bloom. Save the reference before changing any controls. | Keep this look if the new treatments lose depth, readability or warmth. |
| B · Watercolor with ordinary light | Ambient and directional shading, painted wick and animated flame shapes. Explicitly select the basic path for this trial. | The flat wash and paper highlights make the source readable even in deep shade. Stop here if this works. |
| C · Watercolor with a warm wash | Try the existing point light with bloom off first. If the falloff looks synthetic, soften the transition into warm pigment on receiving surfaces. Preserve the blocker and the lantern’s attachment. | Light follows the hand across the boards and gives the room depth while the ink edges stay crisp. |
| D · Watercolor with glow | Restore the visible emissive core, then compare emission-only bloom off and on. Use the existing composite. | A restrained halo helps locate the wick at TV distance without bleaching the paper, fingers or dial. |

Judge exterior and interior separately. A painted pool outside and a luminous hearth inside are compatible. Try the current light actors and receiver flags before designing a different light model. Avoid baking a moving lantern into the floor. Zeroing two actors, turning bloom off and bypassing the entire lighting pass are three different experiments.

<a id="composition"></a>

## How Watercolor works with lighting

Under the Beech starts with the wash at 0%. Use the [shader HOWTO](../howto/shaders.md) to switch it on. The [paired captures](../howto/shaders/watercolor/index.html) show the difference. The earlier Standard captures above isolate lighting controls.

[Level](../../wfsource/source/game/level.cc) supplies the camera style before choosing the lighting targets. The [Watercolor shader](../../wfsource/source/gfx/watercolor.inc) works on selected surfaces after local illumination. It leaves alpha and the separate bloom source intact. The dial stays on Standard and the lantern wick keeps its emission.

Underwater lighting and per-material cel bands can run alongside scene lighting. Keep water off for the village comparisons.

### Watercolor rendering order

```mermaid
flowchart TD
  V[Current camera and live controls] --> P[Choose the path before binding targets]
  P --> B[Ordinary light and wash]
  B --> D[Direct display conversion]
  D --> U[HUD and About]
  P --> L[Scene lighting with local spill and optional bake]
  L --> W[Watercolor on participating surfaces]
  L --> E[Separate visible emission source]
  W --> C[Scene colour with protected luminous cores]
  E --> C
  E --> H[Optional emission bloom]
  C --> R[Resolve once with exposure and display conversion]
  H --> R
  R --> U
```

Blender owns light placement, base power, range and receiver choices. Actor mailboxes control moving lights and source emission. Keep the bloom source unwashed and resolve exposure once. On an unsupported combination, report the fallback and retain working Standard lighting. Verify that zero wash restores the reference for that lighting configuration.

Compare A through D at the same camera position. Switch between rooms and inspect the first frame as well as a steady pan. Check the lantern blocker, moving spill, luminous wick and dial separately. Keep the HUD and About artwork outside the wash.

<a id="baseline"></a>

## Baseline · One row per shader

The [original eight teapots](2026-10-31-baseline-utah-teapots.md) share meshes across **24 pots in three rows**. Flat, Phong and Cel stand on the grid at y = 10, 17 and 24 respectively. Read down a column for shading and across a row for tessellation. Use the live row switches to isolate one shader in the front row.

Before the camera and row layout changed, [Cast1 at spawn](2026-12-22-phong.html#cast1-original) measured **52.91 → 53.70 → 54.17 FPS** for static Flat → Phong → Flat. Phong was essentially free at that coverage. Streaming measured **30.69 → 30.03 → 30.63 FPS** with 5.43% more main-thread CPU time. Neither path showed a GPU increase.

The [grounded Cast1 comparison](../diagnostics/2026-12-22-cast1-shaders/README.md) held eight front-row actors in the same Day view at 1920 × 1080. Each path ran three times. Read the five windows from left to right.

| Mesh path | Flat | Phong | Flat | Cel | Flat |
|---|---:|---:|---:|---:|---:|
| Static FPS | 29.97 | 29.97 | 29.97 | 29.96 | 29.97 |
| Streamed FPS | 28.82 | 28.54 | 28.80 | 28.73 | 28.87 |

At spawn, neither shader increased measured static CPU or GPU time. Streaming added 5.42% main-thread CPU time for Phong and 5.10% for Cel against their neighbouring Flat controls. GPU time did not increase. The older camera covered a different part of the scene, so the change in absolute FPS cannot be attributed to shading.

The merged renderer keeps packed normals on shared model loads and lets each actor choose its own shading. The [sharing test](../../tests/static_model_sharing.cc) switches the second actor to Phong and checks that the first stays Flat.

![Cel, Phong and Flat on the floor from back to front](2026-12-22-cel-and-watercolor/baseline-three-rows.png)

[Original single-row capture](2026-10-31-baseline-utah-teapots/in-engine-spawn.png) · [Grounded Cast1 view](../diagnostics/2026-12-22-cast1-shaders/grounded.png)

Each number is the triangle count for one pot.

| Row, back to front | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Cel | 52 | 240 | 552 | 992 | 2,256 | 4,032 | 9,120 | 16,256 |
| Phong | 52 | 240 | 552 | 992 | 2,256 | 4,032 | 9,120 | 16,256 |
| Original flat shading | 52 | 240 | 552 | 992 | 2,256 | 4,032 | 9,120 | 16,256 |

The [generator](../../wflevels/baseline/generate.py) adds the row to the reviewed scene. [Verification](../../wflevels/baseline/verify.py) and the [ladder tests](../../tests/test_baseline_teapots.py) check the comparison. Keep future experiments on separate rows.
- Preserve the reviewed Blender scene and existing actor references. Extend [verification](../../wflevels/baseline/verify.py) and the [ladder tests](../../tests/test_baseline_teapots.py) to check row labels, placement, shader assignments, all eight counts and unchanged geometry per column. Provide independent live visibility for each row. Keep the comparison view together and use a matched single-row view for measurements.

<a id="what-phong-and-cel-shading-share"></a>

### What Phong and cel shading share

A **normal** is the direction a surface faces. On the Flat path [mesh loading](../../wfsource/source/gfx/rendobj3.cc) computes one normal per triangle. The [lit texture path](../../wfsource/source/gfx/glpipeline/rendgtl.cc) sends that direction once. Both [GL](../../wfsource/source/gfx/glpipeline/backend_modern.cc) and [Metal](../../wfsource/source/gfx/metal/backend_metal.mm) copy it to all three corners. Interpolating three identical directions gives the same direction everywhere. A fragment shader alone cannot make the shadow sweep smoothly across the cheek.

![Face normals jump at a shared edge. Smooth corner normals turn across the same two triangles.](2026-12-22-cel-and-watercolor/normals.svg)

Both proposed shaders interpolate the corner normals and normalize the result at each pixel. The angle between that direction and the light determines how much direct light reaches the surface.

![The same light response displayed continuously for Phong and in three steps for cel shading.](2026-12-22-cel-and-watercolor/light-response.svg)

The dashed vertical line marks the same edge in both strips. Follow the two dots down to the cel strip. Both colour changes fall inside a single triangle. As the light moves, those boundaries can slide across the triangle. This diagram uses an illustrative palette and ideal steps. The proposed shader softens each edge over roughly one pixel.

| Mode | What varies across a triangle? | What to look for |
|---|---|---|
| Original | One face direction for lighting | Visible facets on the body |
| Phong shading | Interpolate the corner normals, normalize at each pixel and evaluate the light there | A smooth turn from light to shade across the belly |
| Cel shading | Use the same interpolated direction, then map the direct light to a few tones | A crisp moving boundary that can cross a triangle’s interior |

**No dedicated Gouraud row.** The current vertex lighting stage could evaluate smooth corner normals and interpolate the resulting colours. That could suit diffuse background objects if profiling shows a benefit. Phong and cel share the more useful per-pixel calculation for this comparison. Phong shading describes where lighting is evaluated. A glossy Phong, Blinn–Phong or GGX reflection is a separate choice. Start with diffuse light only.

**Implemented for rigid meshes.** The [32 teapot patches](../../wflevels/baseline/teapot.py) provide analytic corner normals. The exporter packs the optional `NORM` stream. Both mesh paths can use it for per-pixel diffuse lighting while culling still uses geometric faces. Models without normals retain face lighting.

**Before extending Cel to bending surfaces**, make the shading normals follow deformation. The boxfish trial shades its rigid body while the fins move separately. Preserve hard boundaries and test nonuniform scale. Normalize after interpolation and apply the cel ramp to the lighting term before combining it with the painted markings.

A rounded lighting transition cannot round the silhouette. Compare the edge of the spout separately from the highlight on the body. Keep tessellation experiments separate so the first three rows use the same triangles.

<a id="reef"></a>

## Thai Reef Anime · Material comparison

The [boxfish body](../../wflevels/aquarium_thai_reef/generate.py) uses a dedicated `CELB` slot. The generator smooths the five body rings across texture seams, excluding the reversed shell, fins, eyes and markings. As the fish turns, the light boundary moves across the body. The realistic sibling has no Cel slots.

| Cel bands 0 · Continuous | Cel bands 3 · Stepped |
|---|---|
| ![Smooth body](2026-12-22-cel-and-watercolor/boxfish-smooth.png) | ![Banded body](2026-12-22-cel-and-watercolor/boxfish-cel.png) |

Desktop GL, 960 × 540, layout 1, seed 7, frame 20, FPS hidden. Changing only Cel bands changed **517 pixels** within a 33 × 19 rectangle on the fish. The rest of the frame matched exactly. This checks material selection. A closer turn is still needed to judge the effect in motion.

The [shared ramp](../../wfsource/source/gfx/cel.inc) rounds each sun’s diffuse response to the nearest tone with a pixel-width transition. Three tones put the thresholds at 0.25 and 0.75. Ambient light stays continuous. See the [authoring instructions](../howto/shaders.md#cel-shading).

### Historical reference · Camera-wide bands

The [original reef plan](2026-11-02-gulf-of-thailand-reef-tank.md) led to a real shader change in commit `b03f5cb58`. Its S3 effect is a camera option in the shared shader. Four parts of the picture come from different places.

| Existing contribution | What remains when Toon Bands is zero? |
|---|---|
| [Atlas](../../wflevels/aquarium_thai_reef/reef/atlas.py) | The anime palette, markings and deliberately simplified texture tones. |
| [Cycles bake](../../wflevels/aquarium_thai_reef/reef/bake.py) | Three authored illumination levels at mesh corners on prelit static pieces. Interpolation can soften them across a face. |
| [Outline geometry](../../wflevels/aquarium_thai_reef/generate.py) | Expanded reversed faces sampling a dark atlas texel on selected animals, rocks and corals. No screen-space outline pass. |
| Camera lighting | The [anime build](../../wflevels/aquarium_thai_reef_anime/build.sh) requests three bands with absorption and caustics off. Setting bands to zero returns lit surfaces to smooth lighting. |

| Earlier camera · Toon Bands 3 | Same anime assets · Toon Bands 0 |
|---|---|
| [![Yellow boxfish over the arch with toon bands](2026-12-22-cel-and-watercolor/reef-three.png)](2026-12-22-cel-and-watercolor/reef-three.png) | [![Same view with smooth lighting](2026-12-22-cel-and-watercolor/reef-off.png)](2026-12-22-cel-and-watercolor/reef-off.png) |

**Look at the fish and then the arch.** On desktop GL, 789,478 of 921,600 pixels changed. The entire top 220 rows of background changed. All 3,234 pixels in a 98 × 33 patch of the arch at (582, 346) stayed identical. The largest channel difference in the 65 × 48 boxfish area at (666, 265) was 51 out of 255. Coordinates start at the upper left. The background and floor occupy most of the frame, so the count says little about the quality of the fish shading.

**Historical capture method.** On the pre-Cel build, use the [style fixture](../../tests/fixtures/renderer/style-scene.json) common arguments, Layout Random, seed 7, frame 20, 1280 × 720 and `--property=ReefSettings.Show framerate=0`. Use temporary copies of the same cooked anime tank. Change only the camera’s `ToonBands` integer from 3 to 0, then restore the original. The two 3-band captures matched pixel for pixel. These are existing shader captures. This comparison isolates the existing bands. The proposed cel shader has no render yet.

### Why three bands can look like two

In the original camera-wide implementation the vertex shader adds ambient and directional lighting. The fragment shader takes the brightest channel of that interpolated lighting, rounds it to a band and rescales the light before applying the texture. With three bands, the first transition is at 0.5. The [authored ambient light](../../wflevels/aquarium_thai_reef/generate.py) <span aria-hidden="true" style="display:inline-block;width:3em;height:1em;background:#6e7a8f;border:1px solid #0005"></span> has a blue component of 0.56. Even after [byte conversion](../../wfsource/source/game/light.cc) and [normalization](../../wfsource/source/gfx/camera.cc), that already exceeds the first threshold. Adding sunlight cannot reach the darkest step. The prelit arch instead supplies its own tones.

<a id="underwater"></a>

### Reusable underwater lighting

See the [underwater lighting plan](2026-12-22-underwater-lighting.html) for the camera audit, distance study, backend changes and measurement protocol.

On Cast1 the Sea Stars wide view measured **21.06 → 21.23 → 20.42 → 19.70 → 20.45 FPS** for Clear → Fog → Absorption → Both → Caustics. Each condition used three separate launches with Flat rocks. Both effects together cost 1.36 FPS relative to Clear. The [water results](../diagnostics/2026-12-22-cast1-shaders/README.md#sea-stars) include CPU, GPU and coverage. Even Clear fell short of 30 FPS, so check main-thread work before reducing water quality.

Caustics can enter before or after the Cel ramp. Absorption then attenuates the shaded colour. In normal play, zero absorption restores linear fog. For a clear control, enable Diagnostic override and turn all three effects off.

Test Phong and cel with both effects off, absorption alone, caustics alone and both on. Use live switches with a fixed camera, population and time. Check the realistic and anime reefs separately, including switching back to a dry level.

### Remaining implementation and review order

<details>
<summary>Original underwater proposal and review sequence</summary>



## Original design · Underwater lighting

**Move absorption and caustics out of the camera’s illustration style.** A fish can have smooth Phong lighting, a cel ramp or ordinary flat shading while swimming through the same water. The sun draws the moving pattern on the sand. The water between the camera and the fish changes its apparent colour with distance.

At the time of the proposal the [camera](../../wfsource/source/oas/camera.oas) groups both effects with Toon Bands in [RBStyleShading](../../wfsource/source/gfx/renderer_backend.hp). [Modern GL](../../wfsource/source/gfx/glpipeline/backend_modern.cc) and [Metal](../../wfsource/source/gfx/metal/backend_metal.mm) compile them together under `WF_STYLE`. Use the current captures as visual references. Choose one implementation and migrate affected cameras, settings and cooked assets together. No legacy shader branch or compatibility toggle is required. Select defaults for each tank by reviewing colour, motion and legibility at TV distance.

```mermaid
flowchart TD
  A[Camera and live controls] --> B[Underwater settings for this view]
  N[Geometry and normals] --> S[Flat, Phong or cel diffuse lighting]
  N --> C[World-space caustics on upward surfaces]
  B --> C
  S --> M[Add caustics after the diffuse ramp]
  C --> M
  M --> T[Apply material colour and texture]
  T --> F[Distance absorption or ordinary fog]
  B --> F
  F --> D[Display the scene, then draw the HUD]
```

### Ownership and integration

- **Camera and Blender.** Keep `WaterAbsorbR/G/B`, `CausticStrength` and `CausticScale` as authored camera fields. Group them under Underwater lighting in the inspector. Keep `ToonBands` with surface shading. The first version covers a submerged view. Crossing a waterline would require measuring the submerged part of each sightline.
- **Level controls.** Provide independent live Absorption and Caustics switches through a shared settings group. Replace the camera-specific caching in [SeaStarsSettings](../../wfsource/source/game/seastarssettings.cc) with a shared implementation. Replace the Sea Stars checkbox with the shared control and restore the current camera’s authored values on re-enable. Keep the authored values immutable. An off-by-default effect needs an explicit nonzero trial preset for testing.
- **Renderer.** Pass a separate underwater settings block with the current view transform and level time before choosing programs and lighting targets. Capture it for queued draws and replay. Flush on changes and reset on every view transition. Water alone must neither activate the style guard nor require bloom targets. Keep local lights and emission available when requested. Share the forward shader calculations across GL, GLES and WebGL 2 and match them in Metal.
- **Material participation.** Apply absorption to submerged world geometry, including prelit scenery. Permit a surface to decline the moving light pattern while retaining depth colour. Keep the HUD, About art and fog-disabled mattes clear. Default prelit surfaces to absorption only so baked highlights stay readable. Allow explicit caustic receivers. The `WATR` reflection material, modelled light shafts and [Crabs’ moving meshes](../../wflevels/crabs/generate.py) remain independent.

### Keep the two effects separable

1. **Caustics illuminate the surface.** Start with the four-wave pattern in world coordinates, weighted by the upward-facing normal. Remove the extra green-channel camera-distance multiplier. The final transmission already accounts for the path to the viewer. Add it after the cel ramp so it cannot push a fish between shadow bands. Allow caustics with absorption off. Apply ordinary fog once in that case. Use level time so pause freezes the pattern.
2. **Absorption colours the view.** Start with per-vertex transmission `T_c = exp(-k_c × d)` for each channel at eye distance `d`. Interpolate the factors and blend shaded colour toward the fog colour once. When all coefficients are zero, use ordinary linear fog. If the pattern needs to fade with depth, measure from the water surface to the receiver, independently of camera distance. Avoid an additional fog pass.
3. **Check mixed lighting.** For a view using local scene lights, apply the water path to the lit result before bloom and display conversion. Attenuate visible emission consistently with its bloom source. Check the colour space against the ordinary path. Preserve the original direct path for tanks without scene lighting.

### Proposed tank defaults and acceptance

These are starting points for review. Judge the anime fish at both ends of the tank. The aim is to separate the distant reef from the foreground while keeping the yellow flank and dark stripes distinct.

| Scene | Proposed absorption | Proposed caustics | What to check |
|---|---|---|---|
| [Sea Stars](../../wflevels/aquarium_sea_stars/generate.py) | On | On, strength 0.22 and scale 5 | Toggle moving light without removing depth colour. Pause, resume and re-enable. |
| [Thai Reef](../../wflevels/aquarium_thai_reef/generate.py) | On | Off | Tune the distance tint against the reference. Move the camera and verify the pattern stays attached to the world when enabled for review. |
| [Thai Reef Anime](#reef) | On at 25% of the realistic reef coefficients | Off | Compare against zero absorption during a turn. Keep caustics optional to avoid competing with ink and shadow shapes. Verify that moving light leaves the cel boundaries stable. |
| [Baseline](#baseline) | Off | Off | Use a temporary submerged camera preset across all three rows. Compare the same column and switch back to dry lighting. |

Use Sea Stars’ settings as a common stress test across tanks. On the same geometry, cross **flat, Phong and cel** with **dry, absorption only, caustics only and both**. Check all 12 combinations, including a frame immediately after each switch. Hold the camera and time fixed for matched captures. Then pan, turn the fish and switch from Sea Stars to a dry level. Verify the dry reference is restored. If underwater shading is unavailable, retain the selected surface shader and ordinary fog and report the fallback once.

## Implementation and review order after approval

1. Freeze the current dry and submerged captures. Separate underwater lighting from style selection and verify the original Sea Stars and realistic reef views before changing surface lighting.
2. Build the shared normals and Phong row, then add the cel row. Exercise the ramp on a rotating pot, an unlit patch and a three-tone prelit patch. Then check the real fish in close and wide views, both Aquarium entries and the screensaver build. Review the realistic sibling against its chosen lighting targets and verify unrelated style-off fixtures are unchanged.
3. Run the underwater comparison across all three rows and the reef fish. Verify independent controls and transitions.
4. Try the Watercolor wash on the [village test scene](2026-12-22-gnome-cuckoo-village.html#watercolor-renderer) with ordinary lighting. Compare A and B first. Prototype C and D only if the picture needs more. Use one shared view selection mechanism wherever both lighting and illustration are requested.
5. Verify desktop GL, Android GLES, WebGL 2 and Metal. Cover static and streamed draws, indexed and direct textures, cutouts, animation, context restoration and switching straight from the reef to the village and back. Inspect the first frame, the next frame and a steady pan. For C and D inspect local light, emission, filtered bloom and final colour individually.
6. For performance comparisons expose each independent feature on a live level setting. Hold camera, seed, time, population and resolution fixed. Show FPS and record complete off → on → off windows. Restore the chosen defaults. The paired stills above establish appearance only.

</details>

1. Compare cel against Phong to isolate the ramp cost, keeping the normal stream fixed. Exercise the ramp on a rotating pot, an unlit patch and a three-tone prelit patch. Then check the real fish in close and wide views, both Aquarium entries and the screensaver build. Verify the realistic sibling and unrelated style-off fixtures are unchanged.
2. Test the underwater combinations above. Separately review the implemented village wash against A through D. Choose the lighting treatment from the matched views.

3. Verify desktop GL, Android GLES, WebGL 2 and Metal. Cover static and streamed draws, indexed and direct textures, cutouts, animation, context restoration and switching straight from the reef to the village and back. Inspect the first frame, the next frame and a steady pan. For C and D inspect local light, emission, filtered bloom and final colour individually.
4. For performance comparisons expose each independent feature on a live level setting. Hold camera, seed, time, population and resolution fixed. Show FPS and record complete off → on → off windows. Restore the chosen defaults. The paired stills above establish appearance only.

[Shader HOWTO](../howto/shaders.md) · [Lighting HOWTO](../howto/lighting.md) · [Existing style tests](../../tests/test_style_shader_compile.py) · [Metal checks](../../tests/test_metal_style_variants.py)
