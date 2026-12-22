# Phong, cel shading and Watercolor in World Foundry

**22 December 2026 · Design for review** · No renderer or level changes approved here.

| First use | What the viewer should see | First decision |
|---|---|---|
| [Phong and cel shading in Baseline](#baseline) | Three rows of eight Utah teapots under the same light. | How much shape can we recover from the same triangles? |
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

## Why the lighting can disappear

**This is a limitation of the current combination.** The [village camera](../../wflevels/gnome_cuckoo_village/gnome_cuckoo_village.lev) has absorption, caustics and toon bands set to zero. It uses the ordinary renderer with scene lighting today. Watercolor is still a proposal.

1. [Level::RenderScene](../../wfsource/source/game/level.cc) gathers point lights and requests an offscreen scene before the first room starts drawing. Per-room ambient and directional lights travel separately.
2. [Modern GL](../../wfsource/source/gfx/glpipeline/backend_modern.cc) returns early from `BeginLighting` when `_styleActive` is set. [Metal](../../wfsource/source/gfx/metal/backend_metal.mm) has the equivalent guard. Today's [active predicate](../../wfsource/source/gfx/renderer_backend.hp) covers water absorption, caustics and toon bands. Adding Watercolor to that predicate alone would create the same conflict.
3. The textured wick can remain visible under ordinary lighting. The special contribution from `EMIS`, local spill and its blocker, `LMAP` sampling, `WATR` reflections, bloom and exposure resolve depend on the skipped path. An actor can keep animating its light power with no visible pool. Existing vertex colours baked into geometry are separate from `LMAP`.
4. There is a timing issue too. [RenderCamera::RenderBegin](../../wfsource/source/gfx/camera.cc) submits style **after** the lighting decision. The backend can still hold the preceding view’s style when it chooses the targets. Check the first frame of a switch as well as steady state. This is a source-level risk, not an observed Watercolor failure.

**Removing the early return alone is insufficient.** GL selects a separate `WF_SCENE` program while the offscreen targets are active. Metal selects its scene pipelines. Both are built separately from the style variants. Letting both requests through without a matching program could simply lose the style instead.

### Proposed order if C or D wins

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

Trial A keeps the existing path. Trial B needs no extra lighting targets. Trials C and D can share the existing scene targets.

- **Select once per view.** Supply the current style and lighting request before `BeginLighting`. Keep per-room view matrices and light updates at draw time. Drain recorded draws before a mode change. Key the program and attachments together. Explicitly clear disabled state on camera and level switches.
- **Keep the wash on surfaces.** In the lit variant, work on diffuse colour in the existing linear scene calculation after the bake and local contribution. Use model UVs for pigment on moving actors. Protect dial marks, feather cutouts and emissive cores. Keep the unwashed emission source for bloom. A whole-screen filter alone cannot distinguish a paper highlight from a lamp.
- **Resolve once.** Reuse the [existing composite](../../wfsource/source/gfx/glpipeline/scene_lighting.inc) for glow, exposure and display conversion. Apply subtle paper grain once at a stable display scale, outside emission and lighting debug views. Leave UI untouched. No additional full-screen target in the first trial.
- **Keep authorship intact.** Blender owns light placement, base power, range and receiver choices. The actor mailboxes still control the moving lights and source emission. View controls select rendering. Use no village-name checks or new global addresses for individual lamps.
- **Fail visibly and safely.** On an unsupported combined variant, retain the working Standard lighting path, report the fallback once and clear stale state. Keep the deliberate ordinary-light trial distinct from fallback. Zero wash must restore the matched reference for that lighting configuration.

<a id="baseline"></a>

## Baseline · One row per shader

Duplicate the [existing eight Utah teapots](2026-10-31-baseline-utah-teapots.md) for each shader. Leave the original row where it stands. [Phong Phase 1](2026-12-22-phong.html#phase1) updates the playable Baseline level with **16 pots in two rows**, Flat and Phong. The later cel shader adds the third row for 24 pots. Read down a column to compare shading and across a row to compare tessellation.

![The original row and its face-count boards in the engine](2026-10-31-baseline-utah-teapots/in-engine-spawn.png)

**Proposed front view after cel shading** · Each cell gives the triangle count of one pot. The image above shows the original row only.

| Row, top to bottom | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Cel | 52 | 240 | 552 | 992 | 2,256 | 4,032 | 9,120 | 16,256 |
| Phong | 52 | 240 | 552 | 992 | 2,256 | 4,032 | 9,120 | 16,256 |
| Original flat shading | 52 | 240 | 552 | 992 | 2,256 | 4,032 | 9,120 | 16,256 |

- Extend [add_teapots](../../wflevels/baseline/generate.py) to repeat the row from [baseline.json](../../wflevels/baseline/baseline.json). Keep X spacing, Y position, scale, orientation, ceramic colour, face counts and lighting identical. Offset copies vertically, starting at 2.2 units per row. Check the spawn view and adjust spacing for clear silhouettes. Label each row once and keep the eight existing column labels. Keep the pots visual-only.
- Give each instance its own shading choice over shared geometry. The existing [instance binding](../../wfsource/source/gfx/rendobj3.hp) can vary emission and light reception. A shading override would be new. Resolve the camera default and the instance choice once per draw. Include the choice in batching so adjacent rows can differ in the same frame. Do not switch the camera shader between rows.
- Add a complete row for each additional surface shader under test. Watercolor can join when the wash can be isolated per draw. Compare camera-wide paper and bloom on the whole view separately so they cannot affect only one row by accident.
- Preserve the reviewed Blender scene and existing actor references. Extend [verification](../../wflevels/baseline/verify.py) and the [ladder tests](../../tests/test_baseline_teapots.py) to check row labels, placement, shader assignments, all eight counts and unchanged geometry per column. Provide independent live visibility for each row. Keep the comparison view together and use a matched single-row view for measurements.

### What Phong and cel shading share

A **normal** is the direction a surface faces. At present [mesh loading](../../wfsource/source/gfx/rendobj3.cc) computes one normal per triangle. The [lit texture path](../../wfsource/source/gfx/glpipeline/rendgtl.cc) sends that direction once. Both [GL](../../wfsource/source/gfx/glpipeline/backend_modern.cc) and [Metal](../../wfsource/source/gfx/metal/backend_metal.mm) copy it to all three corners. Interpolating three identical directions gives the same direction everywhere. A fragment shader alone cannot make the shadow sweep smoothly across the cheek.

| Mode | What varies across a triangle? | What to look for |
|---|---|---|
| Original | One face direction for lighting | Visible facets on the body |
| Phong shading | Interpolate the corner normals, normalize at each pixel and evaluate the light there | A smooth turn from light to shade across the belly |
| Cel shading | Use the same interpolated direction, then map the direct light to a few tones | A crisp moving boundary that can cross a triangle’s interior |

**No dedicated Gouraud row.** The current vertex lighting stage could evaluate smooth corner normals and interpolate the resulting colours. That could suit diffuse background objects if profiling shows a benefit. Phong and cel share the more useful per-pixel calculation for this comparison. Phong shading describes where lighting is evaluated. A glossy Phong, Blinn–Phong or GGX reflection is a separate choice. Start with diffuse light only.

**Proposed shared work.** Keep geometric face normals for culling. Carry optional shading normals through Blender export, the model reader, static and streamed draws, replay and both graphics backends. For the [32 teapot patches](../../wflevels/baseline/teapot.py), derive normals from the two Bézier tangents. Match outward winding, use a limiting normal at a collapsed pole, smooth continuous joins and preserve the lip and lid boundaries. Split corners only at a genuine discontinuity. Use the inverse-transpose for nonuniform scales. Transform normals with animated surfaces and normalize again after interpolation. Preserve face lighting when shading normals are absent.

A rounded lighting transition cannot round the silhouette. Compare the edge of the spout separately from the highlight on the body. Keep tessellation experiments separate so the first three rows use the same triangles.

<a id="reef"></a>

## Thai Reef Anime · What shipped

The [original reef plan](2026-11-02-gulf-of-thailand-reef-tank.md) led to a real shader change in commit `b03f5cb58`. Its S3 effect is a camera option in the shared shader. Four parts of the picture come from different places.

| Existing contribution | What remains when Toon Bands is zero? |
|---|---|
| [Atlas](../../wflevels/aquarium_thai_reef/reef/atlas.py) | The anime palette, markings and deliberately simplified texture tones. |
| [Cycles bake](../../wflevels/aquarium_thai_reef/reef/bake.py) | Three authored illumination levels at mesh corners on prelit static pieces. Interpolation can soften them across a face. |
| [Outline geometry](../../wflevels/aquarium_thai_reef/generate.py) | Expanded reversed faces sampling a dark atlas texel on selected animals, rocks and corals. No screen-space outline pass. |
| Camera lighting | The [anime build](../../wflevels/aquarium_thai_reef_anime/build.sh) requests three bands with absorption and caustics off. Setting bands to zero returns lit surfaces to smooth lighting. |

| Current · Toon Bands 3 | Same anime assets · Toon Bands 0 |
|---|---|
| [![Yellow boxfish over the arch with toon bands](2026-12-22-cel-and-watercolor/reef-three.png)](2026-12-22-cel-and-watercolor/reef-three.png) | [![Same view with smooth lighting](2026-12-22-cel-and-watercolor/reef-off.png)](2026-12-22-cel-and-watercolor/reef-off.png) |

**Look at the fish and then the arch.** On desktop GL, 789,478 of 921,600 pixels changed. The entire top 220 rows of background changed. All 3,234 pixels in a 98 × 33 patch of the arch at (582, 346) stayed identical. The largest channel difference in the 65 × 48 boxfish area at (666, 265) was 51 out of 255. Coordinates start at the upper left. The background and floor occupy most of the frame, so the count says little about the quality of the fish shading.

**Capture method.** Use the [style fixture](../../tests/fixtures/renderer/style-scene.json) common arguments, Layout Random, seed 7, frame 20, 1280 × 720 and `--property=ReefSettings.Show framerate=0`. Use temporary copies of the same cooked anime tank. Change only the camera’s `ToonBands` integer from 3 to 0, then restore the original. The two 3-band captures matched pixel for pixel. These are existing shader captures. This comparison isolates the existing bands. The proposed cel shader has no render yet.

### Why three bands can look like two

Today the vertex shader adds ambient and directional lighting. The fragment shader takes the brightest channel of that interpolated lighting, rounds it to a band and rescales the light before applying the texture. With three bands, the first transition is at 0.5. The [authored ambient light](../../wflevels/aquarium_thai_reef/generate.py) <span aria-hidden="true" style="display:inline-block;width:3em;height:1em;background:#6e7a8f;border:1px solid #0005"></span> has a blue component of 0.56. Even after [byte conversion](../../wfsource/source/game/light.cc) and [normalization](../../wfsource/source/gfx/camera.cc), that already exceeds the first threshold. Adding sunlight cannot reach the darkest step. The prelit arch instead supplies its own tones.

### Proposed replacement

**The signature shot is a turn.** Follow the yellow boxfish as it turns above the arch. A single shadow should travel across the belly while the spots, eye and ink silhouette stay fixed to the animal. A headband humbug crossing behind it tests whether a dark stripe stays distinct from the shadow. Keep the water and sand quiet. The first trial uses deliberate pools of light and dark on the fish, with no full-frame posterization.

Start with the [shared Phong normals](#baseline). The [boxfish generator](../../wflevels/aquarium_thai_reef/reef/fishes.py) builds five rings of sixteen points, then adds separate spots, eyes, fins and snout. Smooth over the body rings, including genuine joins split for texture coordinates. Keep the markings, fins and reversed outline shell out of the body normal average. Preserve the boxfish’s squared profile. Review the existing outlines at close range before adjusting their width.

1. **Keep the camera control and enable participation per draw.** Reuse `ToonBands` for scenes that want cel shading. Define zero as off, one as a single flat diffuse tone and 2–16 as the available ramp sizes. Keep the realistic tank at zero. Give the anime entry a live comparison control without changing its sibling’s settings or creating another tank.
2. **Band the direction of light.** Pass transformed normals for lit surfaces and normalize after interpolation. Start with one sun. For three tones, use the clamped dot product of surface normal and direction toward the sun. Try thresholds at 0.25 and 0.75 with a narrow pixel-width transition using `fwidth`. Compute derivatives before alpha discard and guard zero-length normals and zero-width transitions. Map the result to shadow, half light and full light. Add continuous ambient fill separately so a bright room cannot erase a step. For multiple suns, apply the ramp to each active directional contribution and sum their tinted results. Their sum can produce additional tones.
3. **Protect the artwork.** Keep spots, stripes, atlas alpha, prelit scenery and existing silhouette shells. Test the fish flank with smooth normals and the real deformation. A flat triangle with identical corner normals still has a flat normal everywhere. Inspect exported normals before adding polygons. Keep fog after shading and leave overlays unstyled.
4. **Review the scenery separately.** Start the shell, sand and back wall on ordinary shading through the same per-draw selection as the teapot rows. Compare against the existing banded background. Use the fish turn as the acceptance shot. Only revisit the static bake if it clashes with the moving actors. Measure outline cost independently before considering a replacement.

### Implementation and review order after approval

1. Freeze these references. Reuse the [implemented Baseline normals and Phong row](../../wflevels/baseline/README.md#flat-and-phong-teapots) and add the cel row. Compare cel against Phong to isolate the ramp cost, keeping the normal stream fixed. Exercise the ramp on a rotating pot, an unlit patch and a three-tone prelit patch. Then check the real fish in close and wide views, both Aquarium entries and the screensaver build. Verify the realistic sibling and unrelated style-off fixtures are unchanged.
2. Try the Watercolor wash on the [village test scene](2026-12-22-gnome-cuckoo-village.html#watercolor-renderer) with ordinary lighting. Compare A and B first. Prototype C and D only if the picture needs more. Use one shared view selection mechanism wherever both lighting and illustration are requested.
3. Verify desktop GL, Android GLES, WebGL 2 and Metal. Cover static and streamed draws, indexed and direct textures, cutouts, animation, context restoration and switching straight from the reef to the village and back. Inspect the first frame, the next frame and a steady pan. For C and D inspect local light, emission, filtered bloom and final colour individually.
4. For performance comparisons expose each independent feature on a live level setting. Hold camera, seed, time, population and resolution fixed. Show FPS and record complete off → on → off windows. Restore the chosen defaults. The paired stills above establish appearance only.

[Shader HOWTO](../howto/shaders.md) · [Lighting HOWTO](../howto/lighting.md) · [Existing style tests](../../tests/test_style_shader_compile.py) · [Metal checks](../../tests/test_metal_style_variants.py)
