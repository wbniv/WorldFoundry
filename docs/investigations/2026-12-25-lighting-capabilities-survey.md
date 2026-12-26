# Lighting: World Foundry beside Unreal, Unity, Godot, PlayCanvas, Bevy and Filament

**Researched 2026‑12‑25.** Asked by Will: "we should probably do a survey of unreal, godot, unity, other? and compare lighting capabilities and try to achieve at least parity". This feeds the [tourbillon lighting study](../plans/2026-12-25-tourbillon-runtime-lighting.md#phase-3-control-of-the-lighting) and a later lighting roadmap. It extends section 05 of the [engine comparison](2026-12-20-engine-comparison.md#05--rendering-animation-and-world-scale). No engine code changed for the survey itself.

**Update, 2026‑12‑26: numbers 1 to 3 of the [order of work](#order-of-work) are built and merged,** all off by default: [lamps](../howto/lighting.md#lamps-in-a-place) with a place, reach, cone and strip shape for ordinary, impasto and metal materials, and soft shadows calculated from up to four rings, discs, spheres or capsules. The metal highlights are in too. **Still open:** scene lighting and mirrors draw a lamp as a sun, and so does Apple Metal; the point lights described below are unchanged; and the cost on cast1 is not measured. The [engine lighting plan](../plans/2026-12-25-engine-lighting.md) has the results. The rest of this page describes the engine as it was on 2026‑12‑25.

## Short answer

**World Foundry is behind the *low-end* path of every engine here, not just their desktop paths.** It has the pieces of a small lighting system: sun lights, ambient, point lights, one box shadow, baked light, glow and fog, most of them live. Two things hold it back. The pieces sit in separate drawing paths that cannot be combined, and ordinary surfaces have no highlight at all.

**Five gaps matter most:**

1. **Lamps that every material can use.** Point lights work only inside the optional scene lighting pass, which excludes the new metal shader, impasto and planar reflections. They also cannot light a surface that is otherwise dark. There are no spot lights.
2. **Highlights and relief on ordinary materials.** All six other engines have both on their low-end path. Ours exist only in impasto and, soon, metal.
3. **Shadows from things that move.** Ours is one hard box from one lamp.
4. **Something for shiny surfaces to reflect.** The others use a blurred picture of the surroundings. We have flat mirrors only.
5. **One set of colour rules.** The ordinary path adds and multiplies light in display colours; the scene pass uses an approximation of linear light. The same lamp cannot look the same in both.

**Do first:** give the three directional light slots an optional position, reach, cone and size, in the ordinary and metal shaders. That is the soonest help for the clock's lamp controls, and needs no extra drawing pass. Next, let the rings cast shadows by calculation: each is a flat washer, so the shader can work out exactly where it blocks a lamp.

**Do not chase:** ray tracing, dynamic global illumination, screen-space reflections, volumetric fog, clustered or deferred rendering, IES files, or physical units throughout.

**What parity should mean:** *an author can get what the other engines' low-end paths offer, on a [Chromecast HD](https://support.google.com/chromecast/answer/3046409?hl=en) in OpenGL ES 3, at 30 fps or better.* Matching desktop [Lumen or HDRP ray tracing](#what-only-the-desktop-paths-have) is not sensible: [Unreal's own mobile renderers](https://dev.epicgames.com/documentation/unreal-engine/rendering-features-reference) do not have Lumen, and [HDRP does not run on Android, iOS or the web](https://docs.unity.com/en-us/engine/6000.7/manual/render-pipelines/choose-a-render-pipeline/feature-comparison).

## What World Foundry has

Read from the code at commit `9e3e7291b`. **GL** means desktop OpenGL, OpenGL ES 3 and WebGL 2, which share one backend. "Live" means a running level can change it.

### The two paths

```mermaid
flowchart TD
    L["Up to 3 directional lights<br/>and 1 ambient, per room"] --> O
    L --> S
    P["1 primary and 8 other<br/>point lights"] --> S
    subgraph O["Ordinary path · display colours"]
        O1["Standard, Phong, cel,<br/>watercolour, hemisphere fill"]
        O2["Impasto, painted sky"]
        O3["Metal (in progress)"]
        O4["Planar reflections (GL)"]
    end
    subgraph S["Scene lighting pass · near-linear colours"]
        S1["Point lights, box shadow"]
        S2["Emission and bloom"]
        S3["Baked light, exposure"]
        S4["Lantern streak on water"]
    end
    O -.->|"with the pass on, impasto,<br/>metal and mirrors drop out"| S
```

### Lights

| Capability | Limits | Live | GL / Metal | Levels that use it |
|---|---|---|---|---|
| **Directional** · [`camera.hp:106`](../../wfsource/source/gfx/camera.hp#L106), [`level.cc:1942`](../../wfsource/source/game/level.cc#L1942) | 3 per room. Colour stops at 1 and is stored in 8 bits | Colour, direction | Both | Nearly all, most with one. The condo has 2 |
| **Ambient** · [`level.cc:1969`](../../wfsource/source/game/level.cc#L1969) | 1 per room, one flat colour | Colour | Both | All those checked |
| **Point** · [`light.oas:40`](../../wfsource/source/oas/light.oas#L40), [`level.cc:1792`](../../wfsource/source/game/level.cc#L1792) | 1 primary and 8 others at once; extras are dropped in actor order with one warning. Fixed falloff. Matte light only | Power, range, colour, position | Both | Færy Garden (17 placed), Under the Beech (6) |
| **Box shadow** · [`level.cc:1844`](../../wfsource/source/game/level.cc#L1844) | Primary light only, one actor's upright bounding box, hard edge | On, off, box position | Both | Færy Garden |
| **Hemisphere fill** · [`backend_modern.cc:182`](../../wfsource/source/gfx/glpipeline/backend_modern.cc#L182) | Two tints fixed in the shader; untextured standard surfaces; levels with `MondriaanSettings` only | Strength | Both | Pier Boogie |
| **Receive local light** · [`light.oas`](../../wfsource/source/oas/light.oas), [`mailbox.inc:306`](../../wfsource/source/mailbox/mailbox.inc#L306) | Per object: all point lights or none | Yes | Both | The two point-light levels |

Spot, area, tube, strip and textured lights, shadow maps of any kind, colour temperature and physical units: **none found**.

**Two limits that a lamp control would expose:**

- **A point light cannot light a dark surface.** Its light is multiplied by the surface colour *after* directional and ambient light, baked light and distance fog ([`backend_modern.cc:482`](../../wfsource/source/gfx/glpipeline/backend_modern.cc#L482), [`backend_metal.mm:522`](../../wfsource/source/gfx/metal/backend_metal.mm#L522)). Turn the room light to zero and the lamp goes out too. It escapes notice today because both levels keep some ambient light.
- **Point light is flat on each triangle.** It takes the surface direction from the triangle ([`backend_modern.cc:449`](../../wfsource/source/gfx/glpipeline/backend_modern.cc#L449)), ignoring smooth normals and relief, even when Phong is on.

### Surfaces

| Capability | Limits | Live | GL / Metal | Levels that use it |
|---|---|---|---|---|
| **Per-pixel matte ("Phong")** · [`backend_modern.cc:398`](../../wfsource/source/gfx/glpipeline/backend_modern.cc#L398) | Smooth matte light. Despite the name, no highlight | Per object | Both | Baseline, Sea Stars, Walden Pond |
| **Cel bands** · [`cel.inc`](../../wfsource/source/gfx/cel.inc) | Directional light only | Yes | Both | Thai Reef (anime), Sea Stars |
| **Impasto** · [`backend_modern.cc:325`](../../wfsource/source/gfx/glpipeline/backend_modern.cc#L325) | Relief map and a paint glint from the directional lights: **the only highlight in the engine today**. Not in the scene pass | Relief strength | Both | The Midnight Painters |
| **Metal (`METL`)** | **In progress** on branch `tourbillon-lighting`: Blinn–Phong, GGX and brushed highlights from the 3 directional lights. As built, not in the scene pass or reflections | Yes | GL; Metal not checked | Triple-axis Tourbillon, study only |
| **Painted sky** · [`backend_modern.cc:304`](../../wfsource/source/gfx/glpipeline/backend_modern.cc#L304) | Sky backdrops only | Yes | Both | The Midnight Painters |
| **Watercolour** · [`watercolor.inc`](../../wfsource/source/gfx/watercolor.inc) | A look, not a light; works in both paths | Yes | Both | Under the Beech, Walden Pond |

General normal maps, metallic and roughness materials, clear coat: **none found**.

### Baked light, glow, reflections and air

| Capability | Limits | Live | GL / Metal | Levels that use it |
|---|---|---|---|---|
| **Lightmaps** · [`backend_modern.cc:477`](../../wfsource/source/gfx/glpipeline/backend_modern.cc#L477), [`lightmaps.py`](../../wflevels/faery_garden/lightmaps.py) | Second UV set, scene pass only, baker written for one level | On, off | Both | Færy Garden |
| **Light baked into vertex colours or textures** | Fixed; does not move with the object's turn | No | Both | Many, among them Thai Reef, the condo and the shipped tourbillon |
| **Emission and bloom** · [`scenelighting.inc`](../../wfsource/source/oas/scenelighting.inc), [`scene_lighting.inc`](../../wfsource/source/gfx/glpipeline/scene_lighting.inc) | Emission 0–16, 1–4 blur levels. A glowing surface lights nothing else | All settings | Both | Færy Garden, Under the Beech |
| **Exposure** · [`scene_lighting.inc:138`](../../wfsource/source/gfx/glpipeline/scene_lighting.inc#L138) | 0–200%, one fixed highlight curve, scene pass only | Yes | Both | Færy Garden, Under the Beech |
| **Planar reflection** · [`backend_modern.cc:789`](../../wfsource/source/gfx/glpipeline/backend_modern.cc#L789) | One plane per room, solid objects only, no roughness blur; refused in the scene pass | Yes | **GL only** | Walden Pond |
| **Lantern streak on water** · [`backend_modern.cc:473`](../../wfsource/source/gfx/glpipeline/backend_modern.cc#L473) | Primary light, level water, **always amber** whatever the lamp's colour | On, off | Both | Færy Garden |
| **Distance fog** · [`mailbox.inc:183`](../../wfsource/source/mailbox/mailbox.inc#L183) | Linear. Colour fixed | Near and far | Both | Advent 24 Buildings moves it |
| **Underwater absorption and caustics** · [`underwater.inc`](../../wfsource/source/gfx/underwater.inc) | A moving light pattern projected from above: our nearest thing to a textured light | Yes | Both | Aquarium tanks |

Environment pictures, reflection or light probes, screen-space ambient occlusion, volumetric light, automatic exposure, a choice of tone curve: **none found**.

**Scene-pass precision.** On GL, a scene drawn below output size uses 8 bits a channel instead of 16-bit floats ([`scene_lighting.inc:186`](../../wfsource/source/gfx/glpipeline/scene_lighting.inc#L186)). Both Chromecasts do this by default, at 800 × 450. Anything brighter than white is cut off before exposure and bloom see it. Metal always uses floats.

## The other engines on low-end devices

This is the comparison that matters for us. Each column is that engine's path for weak hardware. "Not found" means the pages I read do not say.

- **Unreal** 5.9, Mobile Forward, on OpenGL ES 3.2.
- **Unity** 6.7 (6000.7), URP, the Universal Render Pipeline, in its Forward path.
- **Godot** 4.8, Compatibility renderer, on OpenGL.
- **PlayCanvas**, current manual, on WebGL 2. The manual carries no version number.
- **Bevy** 0.20.1. Its reference states WebGL 2 limits only for some features, so "yes" may still hide one.
- **[Filament](https://github.com/google/filament)** 1.82, my sixth choice. It is the closest match to our problem: a small physically based renderer that [runs on OpenGL ES 3, WebGL 2 and Metal](https://github.com/google/filament) and names [mobile OpenGL ES 3 as its main target](https://google.github.io/filament/Filament.md.html). It is a renderer, not a game engine.

### Lights and shadows

| | World Foundry | Unreal mobile | Unity URP | Godot Compatibility | PlayCanvas | Bevy | Filament |
|---|---|---|---|---|---|---|---|
| **Types that change live** | Directional, ambient, point | [Directional, sky, point, spot](https://dev.epicgames.com/documentation/unreal-engine/rendering-features-reference). Rectangle only baked | [Directional, point, spot](https://docs.unity.com/en-us/engine/6000.7/manual/render-pipelines/choose-a-render-pipeline/feature-comparison). Area only baked | [Directional, omni, spot, area](https://docs.godotengine.org/en/stable/tutorials/3d/lights_and_shadows.html) | [Directional, omni, spot; each can be a point, rectangle, disc or sphere](https://developer.playcanvas.com/user-manual/graphics/lighting/lights/) | [Directional, point, spot, rectangle, ambient](https://docs.rs/bevy/latest/bevy/light/index.html) | [Directional, point, spot](https://github.com/google/filament/blob/main/filament/include/filament/LightManager.h). Area is [marked to do](https://google.github.io/filament/Filament.md.html) |
| **How many** | 3 directional; 9 point | [1 directional](https://dev.epicgames.com/documentation/unreal-engine/rendering-features-reference). Movable point lights: [a project setting](https://dev.epicgames.com/documentation/unreal-engine/performance-guidelines-for-mobile-devices-in-unreal-engine) | [1 directional and up to 8 others per object; 32 per camera on mobile](https://docs.unity.com/en-us/engine/6000.7/manual/render-pipelines/choose-a-render-pipeline/feature-comparison) | [8 omni and 8 spot per mesh, can be raised](https://docs.godotengine.org/en/stable/tutorials/rendering/renderers.html) | [Many; a set number per grid cell](https://developer.playcanvas.com/user-manual/graphics/lighting/clustered-lighting/) | [256 on WebGL 2](https://github.com/bevyengine/bevy/blob/v0.20.1/examples/README.md) | [1 directional by default, 4 more optional; hundreds of others if they do not overlap](https://github.com/google/filament/blob/main/filament/include/filament/LightManager.h) |
| **Cone, reach, falloff** | Reach only; fixed falloff | [Inverse square, reach, cone](https://dev.epicgames.com/documentation/unreal-engine/using-physical-lighting-units-in-unreal-engine) | [Inner and outer cone; inverse square or quadratic](https://docs.unity.com/en-us/engine/6000.7/manual/render-pipelines/choose-a-render-pipeline/feature-comparison) | [Adjustable per light](https://docs.godotengine.org/en/stable/tutorials/3d/lights_and_shadows.html) | [Inner and outer cone; linear or inverse square](https://developer.playcanvas.com/user-manual/editor/scenes/components/light/) | [Inner and outer cone, reach](https://docs.rs/bevy/latest/bevy/light/struct.SpotLight.html) | [Inverse square, reach, two cones](https://github.com/google/filament/blob/main/filament/include/filament/LightManager.h) |
| **Size of the lamp** | No | [Source angle only for baked sun](https://dev.epicgames.com/documentation/unreal-engine/rendering-features-reference) | Not found | [Yes, widens the highlight](https://docs.godotengine.org/en/stable/classes/class_light3d.html) | [Yes, by shape](https://developer.playcanvas.com/user-manual/graphics/lighting/lights/) | [Radius widens the highlight](https://docs.rs/bevy/latest/bevy/light/struct.PointLight.html) | [1 cm sphere assumed](https://google.github.io/filament/Filament.md.html) |
| **Units, colour temperature** | Neither | [Lux, candela, lumens](https://dev.epicgames.com/documentation/unreal-engine/using-physical-lighting-units-in-unreal-engine) | [Temperature yes](https://docs.unity.com/en-us/engine/6000.7/manual/lighting-overview/lighting/light-component); [units HDRP only](https://docs.unity.com/en-us/engine/6000.7/manual/render-pipelines/choose-a-render-pipeline/feature-comparison) | [Both, optional](https://docs.godotengine.org/en/stable/tutorials/3d/physical_light_and_camera_units.html) | [Units optional](https://developer.playcanvas.com/user-manual/graphics/cameras/tone-mapping/); temperature not found | [Lux and lumens](https://docs.rs/bevy/latest/bevy/light/struct.PointLight.html); temperature not found | [Lux, lumens, candela](https://github.com/google/filament/blob/main/filament/include/filament/LightManager.h); [temperature described](https://google.github.io/filament/Filament.md.html) |
| **Light with a pattern** | No (caustics only) | [Light functions, with set-up; IES](https://dev.epicgames.com/documentation/unreal-engine/rendering-features-reference) | [Colour cookies; IES HDRP only](https://docs.unity.com/en-us/engine/6000.7/manual/render-pipelines/choose-a-render-pipeline/feature-comparison) | [Not in Compatibility](https://docs.godotengine.org/en/stable/tutorials/rendering/renderers.html) | [Cookies on omni and spot](https://developer.playcanvas.com/user-manual/editor/scenes/components/light/) | [Textures on all three types](https://docs.rs/bevy/latest/bevy/light/index.html) | Cookies not found; [IES in the design document](https://google.github.io/filament/Filament.md.html) |
| **Sun shadows** | No | [Cascades](https://dev.epicgames.com/documentation/unreal-engine/rendering-features-reference) | [1–4 cascades, one light at a time](https://docs.unity.com/en-us/engine/6000.7/manual/render-pipelines/choose-a-render-pipeline/feature-comparison) | [2 or 4 splits](https://docs.godotengine.org/en/stable/tutorials/3d/lights_and_shadows.html) | [1–4 cascades](https://developer.playcanvas.com/user-manual/graphics/lighting/shadows/) | [Cascades](https://docs.rs/bevy/latest/bevy/light/struct.DirectionalLight.html) | [Cascades](https://github.com/google/filament) |
| **Spot and point shadows** | One box | [Yes, with set-up](https://dev.epicgames.com/documentation/unreal-engine/rendering-features-reference) | [Yes](https://docs.unity.com/en-us/engine/6000.7/manual/render-pipelines/choose-a-render-pipeline/feature-comparison) | [Yes; each shadowed light is drawn again](https://docs.godotengine.org/en/stable/tutorials/rendering/renderers.html) | [Yes](https://developer.playcanvas.com/user-manual/graphics/lighting/shadows/) | [Yes](https://docs.rs/bevy/latest/bevy/light/struct.SpotLight.html); the page advises one or two lights at most | [Yes](https://github.com/google/filament) |
| **Soft and contact shadows** | No | [Contact, forward only; capsule, with set-up](https://dev.epicgames.com/documentation/unreal-engine/rendering-features-reference) | [Soft filter](https://docs.unity.com/en-us/engine/6000.7/manual/lighting-overview/lighting/light-component); [contact is HDRP only](https://docs.unity.com/en-us/engine/6000.7/manual/render-pipelines/choose-a-render-pipeline/feature-comparison) | [Contact and size-dependent softness not in Compatibility](https://docs.godotengine.org/en/stable/tutorials/rendering/renderers.html) | [Several filters; size-dependent for the sun, with a fallback on weak devices](https://developer.playcanvas.com/user-manual/graphics/lighting/shadows/) | [Contact; size-dependent is experimental](https://docs.rs/bevy/latest/bevy/light/struct.PointLight.html) | [Several, and contact](https://github.com/google/filament) |
| **Rectangle-light shadows** | No | [No](https://dev.epicgames.com/documentation/unreal-engine/rendering-features-reference) | [No](https://docs.unity.com/en-us/engine/6000.7/manual/render-pipelines/choose-a-render-pipeline/feature-comparison) | [No](https://docs.godotengine.org/en/stable/classes/class_arealight3d.html) | Not found | [No](https://docs.rs/bevy/latest/bevy/light/struct.RectLight.html) | No area lights |
| **Which lamp lights what** | All or none, per object | [3 channels](https://dev.epicgames.com/documentation/unreal-engine/using-lighting-channels-in-unreal-engine) | [32 layers](https://docs.unity.com/en-us/engine/6000.7/manual/render-pipelines/choose-a-render-pipeline/feature-comparison) | [Cull mask](https://docs.godotengine.org/en/stable/tutorials/3d/lights_and_shadows.html) | [Layers](https://developer.playcanvas.com/user-manual/editor/scenes/components/light/) | Not found for lights | [8 channels](https://github.com/google/filament/blob/main/filament/include/filament/LightManager.h) |

### Materials and reflections

| | World Foundry | Unreal mobile | Unity URP | Godot Compatibility | PlayCanvas | Bevy | Filament |
|---|---|---|---|---|---|---|---|
| **Highlights** | Impasto; metal in progress | [GGX](https://dev.epicgames.com/documentation/unreal-engine/rendering-features-reference) | [Yes, with a switch](https://docs.unity.com/en-us/engine/6000.7/manual/materials-and-shaders/built-in/shaders-in-universalrp/reference/lit-shader) | [GGX or toon](https://docs.godotengine.org/en/stable/tutorials/3d/standard_material_3d.html) | [GGX](https://developer.playcanvas.com/user-manual/graphics/physical-rendering/physical-materials/) | [Standard material](https://docs.rs/bevy/latest/bevy/pbr/struct.StandardMaterial.html) | [Cook–Torrance](https://github.com/google/filament) |
| **Normal maps** | Impasto; metal planned | [Yes](https://dev.epicgames.com/documentation/unreal-engine/rendering-features-reference) | [Yes](https://docs.unity.com/en-us/engine/6000.7/manual/materials-and-shaders/built-in/shaders-in-universalrp/reference/lit-shader) | [Yes](https://docs.godotengine.org/en/stable/tutorials/3d/standard_material_3d.html) | [Yes](https://developer.playcanvas.com/user-manual/graphics/physical-rendering/physical-materials/) | [Standard material](https://docs.rs/bevy/latest/bevy/pbr/struct.StandardMaterial.html) | [Yes](https://github.com/google/filament) |
| **Brushed (anisotropic)** | In progress | [No](https://dev.epicgames.com/documentation/unreal-engine/rendering-features-reference) | [No, HDRP only](https://docs.unity.com/en-us/engine/6000.7/manual/render-pipelines/choose-a-render-pipeline/feature-comparison) | [Yes](https://docs.godotengine.org/en/stable/tutorials/3d/standard_material_3d.html) | [Yes](https://developer.playcanvas.com/user-manual/graphics/physical-rendering/physical-materials/) | [Yes](https://docs.rs/bevy/latest/bevy/pbr/struct.StandardMaterial.html) | [Yes, "slightly more expensive"](https://google.github.io/filament/Materials.md.html) |
| **Clear coat** | No | [Yes](https://dev.epicgames.com/documentation/unreal-engine/rendering-features-reference) | [Yes](https://docs.unity.com/en-us/engine/6000.7/manual/render-pipelines/choose-a-render-pipeline/feature-comparison) | [Yes](https://docs.godotengine.org/en/stable/tutorials/3d/standard_material_3d.html) | [Yes](https://developer.playcanvas.com/user-manual/graphics/physical-rendering/physical-materials/) | [Yes](https://docs.rs/bevy/latest/bevy/pbr/struct.StandardMaterial.html) | [Yes](https://github.com/google/filament) |
| **Picture of the surroundings** | No | [Captures and cubemaps](https://dev.epicgames.com/documentation/unreal-engine/rendering-features-reference) | [Probes, baked or live, blending two](https://docs.unity.com/en-us/engine/6000.7/manual/render-pipelines/choose-a-render-pipeline/feature-comparison) | [2 probes per mesh](https://docs.godotengine.org/en/stable/tutorials/rendering/renderers.html) | [Cubemap for scene or material](https://developer.playcanvas.com/user-manual/graphics/physical-rendering/environment-lighting/) | [Environment map or probe](https://docs.rs/bevy/latest/bevy/light/struct.LightProbe.html) | [One distant environment; nearby probes "might be too expensive" on mobile](https://google.github.io/filament/Filament.md.html) |
| **Flat mirrors** | One, GL only | [Yes](https://dev.epicgames.com/documentation/unreal-engine/rendering-features-reference) | [No](https://docs.unity.com/en-us/engine/6000.7/manual/render-pipelines/choose-a-render-pipeline/feature-comparison) | Not found | [Yes, blurred by roughness](https://developer.playcanvas.com/user-manual/graphics/physical-rendering/environment-lighting/) | Not found | [Described](https://google.github.io/filament/Filament.md.html) |
| **Screen-space reflections** | No | [With set-up](https://dev.epicgames.com/documentation/unreal-engine/rendering-features-reference) | [Yes, not on WebGL](https://docs.unity.com/en-us/engine/6000.7/manual/render-pipelines/choose-a-render-pipeline/feature-comparison) | [No](https://docs.godotengine.org/en/stable/tutorials/rendering/renderers.html) | Not found | [Not on WebGL 2](https://docs.rs/bevy/latest/bevy/pbr/struct.ScreenSpaceReflections.html) | [Yes](https://github.com/google/filament) |

### Indirect light, air and the final picture

| | World Foundry | Unreal mobile | Unity URP | Godot Compatibility | PlayCanvas | Bevy | Filament |
|---|---|---|---|---|---|---|---|
| **Lightmaps** | One level's baker | [Yes](https://dev.epicgames.com/documentation/unreal-engine/rendering-features-reference) | [Yes](https://docs.unity.com/en-us/engine/6000.7/manual/render-pipelines/choose-a-render-pipeline/feature-comparison) | [Shows them; baking needs a stronger GPU](https://docs.godotengine.org/en/stable/tutorials/rendering/renderers.html) | [Yes, can rebake while running](https://developer.playcanvas.com/user-manual/graphics/lighting/runtime-lightmaps/) | [Shows them](https://docs.rs/bevy/latest/bevy/pbr/struct.Lightmap.html) | [Marked to do](https://google.github.io/filament/Filament.md.html) |
| **Baked light on moving things** | No | [Baked indirect light: yes](https://dev.epicgames.com/documentation/unreal-engine/rendering-features-reference); method not read | [Probe volumes, with a low-end option](https://docs.unity.com/en-us/engine/6000.7/manual/render-pipelines/choose-a-render-pipeline/feature-comparison) | [Probes in the lightmap](https://docs.godotengine.org/en/stable/tutorials/3d/global_illumination/using_lightmap_gi.html) | [Probe volumes, bake on another device if needed](https://developer.playcanvas.com/user-manual/graphics/lighting/probe-volumes/) | [Irradiance volumes, baked in Blender](https://docs.rs/bevy/latest/bevy/pbr/irradiance_volume/index.html) | [Distant environment only](https://google.github.io/filament/Filament.md.html) |
| **Live bounced light** | No | [No](https://dev.epicgames.com/documentation/unreal-engine/rendering-features-reference) | [Only with compute shaders](https://docs.unity.com/en-us/engine/6000.7/manual/render-pipelines/choose-a-render-pipeline/feature-comparison) | [No](https://docs.godotengine.org/en/stable/tutorials/3d/global_illumination/introduction_to_global_illumination.html) | Not found | Not found | Not found |
| **Ambient occlusion** | Baked by hand | [Yes](https://dev.epicgames.com/documentation/unreal-engine/rendering-features-reference) | [Yes](https://docs.unity.com/en-us/engine/6000.7/manual/render-pipelines/choose-a-render-pipeline/feature-comparison) | [Simplified](https://docs.godotengine.org/en/stable/tutorials/3d/environment_and_post_processing.html) | [Yes](https://developer.playcanvas.com/user-manual/graphics/posteffects/cameraframe/) | [Not on WebGL 2](https://docs.rs/bevy/latest/bevy/pbr/struct.ScreenSpaceAmbientOcclusion.html) | [Yes](https://github.com/google/filament) |
| **Fog** | Linear | [Height](https://dev.epicgames.com/documentation/unreal-engine/rendering-features-reference) | [Linear, exponential](https://docs.unity.com/en-us/engine/6000.7/manual/render-pipelines/choose-a-render-pipeline/feature-comparison) | [Depth and height](https://docs.godotengine.org/en/stable/tutorials/rendering/renderers.html) | [Height](https://developer.playcanvas.com/user-manual/graphics/posteffects/cameraframe/) | [Distance](https://docs.rs/bevy/latest/bevy/pbr/index.html) | [Height](https://github.com/google/filament/blob/main/filament/include/filament/Options.h) |
| **Light shafts, volumetric fog** | Modelled by hand | [Shafts; volumetric with set-up](https://dev.epicgames.com/documentation/unreal-engine/rendering-features-reference) | [HDRP only](https://docs.unity.com/en-us/engine/6000.7/manual/render-pipelines/choose-a-render-pipeline/feature-comparison) | [No](https://docs.godotengine.org/en/stable/tutorials/rendering/renderers.html) | [Yes](https://developer.playcanvas.com/user-manual/graphics/posteffects/cameraframe/) | [Web needs WebGPU](https://docs.rs/bevy/latest/bevy/light/struct.VolumetricFog.html) | Not found |
| **Bloom** | Yes | [Yes](https://dev.epicgames.com/documentation/unreal-engine/rendering-features-reference) | [Yes](https://docs.unity.com/en-us/engine/6000.7/manual/render-pipelines/choose-a-render-pipeline/feature-comparison) | [Yes, a simpler method](https://docs.godotengine.org/en/stable/tutorials/3d/environment_and_post_processing.html) | [Yes](https://developer.playcanvas.com/user-manual/graphics/posteffects/cameraframe/) | [Yes](https://docs.rs/bevy/latest/bevy/post_process/bloom/struct.Bloom.html) | [Yes](https://github.com/google/filament) |
| **Exposure** | By hand | [By hand or automatic](https://dev.epicgames.com/documentation/unreal-engine/rendering-features-reference) | [Fixed](https://docs.unity.com/en-us/engine/6000.7/manual/render-pipelines/choose-a-render-pipeline/feature-comparison) | [By hand](https://docs.godotengine.org/en/stable/tutorials/3d/environment_and_post_processing.html); [automatic Forward+ only](https://docs.godotengine.org/en/stable/classes/class_cameraattributes.html) | [Both](https://developer.playcanvas.com/user-manual/graphics/posteffects/cameraframe/) | [Automatic not on WebGL 2](https://docs.rs/bevy/latest/bevy/post_process/auto_exposure/struct.AutoExposure.html) | [Camera-style](https://github.com/google/filament) |
| **Tone curves** | One, fixed | [Film settings](https://dev.epicgames.com/documentation/unreal-engine/rendering-features-reference) | [Neutral, ACES, AgX](https://docs.unity.com/en-us/engine/6000.7/manual/render-pipelines/choose-a-render-pipeline/feature-comparison) | [Five](https://docs.godotengine.org/en/stable/tutorials/3d/environment_and_post_processing.html) | [Six](https://developer.playcanvas.com/user-manual/graphics/cameras/tone-mapping/) | [Several](https://docs.rs/bevy/latest/bevy/core_pipeline/tonemapping/enum.Tonemapping.html) | [Several](https://github.com/google/filament) |
| **Linear light** | Approximate, scene pass only | [Mobile HDR setting](https://dev.epicgames.com/documentation/unreal-engine/performance-guidelines-for-mobile-devices-in-unreal-engine); colour space not found | [Yes, on ES 3.0](https://docs.unity.com/en-us/engine/6000.7/manual/render-pipelines/choose-a-render-pipeline/feature-comparison) | [8-bit target](https://docs.godotengine.org/en/stable/tutorials/rendering/renderers.html); [shadowed lights blend in display colours](https://docs.godotengine.org/en/stable/tutorials/3d/lights_and_shadows.html) | [Throughout](https://developer.playcanvas.com/user-manual/graphics/linear-workflow/) | [Tone mapping expects it](https://docs.rs/bevy/latest/bevy/core_pipeline/tonemapping/enum.Tonemapping.html) | [Yes](https://github.com/google/filament) |

**What a running game can change.** In all six, light colour, strength, position and shape are ordinary properties, set from code: for example [Filament's "dynamically updates" calls](https://github.com/google/filament/blob/main/filament/include/filament/LightManager.h), [Godot's setters](https://docs.godotengine.org/en/stable/classes/class_light3d.html) and [PlayCanvas's light component](https://developer.playcanvas.com/user-manual/editor/scenes/components/light/). World Foundry matches this for what it has. The exceptions elsewhere are baked lights: [Unreal's Static lights cannot change, and its Stationary ones change only colour and brightness](https://dev.epicgames.com/documentation/unreal-engine/rectangular-area-lights-in-unreal-engine).

### Four things this shows

- **The low end is not that low.** Spot lights, highlights, normal maps, an environment picture and real shadow maps are in every one of the six.
- **The rest is patchy.** Live area lights are in three of the six, patterned lights in four at most. Missing those is not falling behind.
- **Brushed metal is where we are about to be ahead.** Neither Unreal's mobile path nor URP offers it.
- **We are ahead in odd places.** Three directional lights on one object is more than [Unreal mobile](https://dev.epicgames.com/documentation/unreal-engine/rendering-features-reference) or, by default, [Filament](https://github.com/google/filament/blob/main/filament/include/filament/LightManager.h) gives. Impasto, watercolour and caustics are ours.

### What only the desktop paths have

| Feature | Where | For us |
|---|---|---|
| Real-time ray tracing | [Unity HDRP](https://docs.unity3d.com/Packages/com.unity.render-pipelines.high-definition@17.3/manual/HDRP-Features.html) | No |
| Live bounced light: [Lumen](https://dev.epicgames.com/documentation/unreal-engine/rendering-features-reference), [SDFGI, VoxelGI, SSIL](https://docs.godotengine.org/en/stable/tutorials/3d/global_illumination/introduction_to_global_illumination.html) | Not in Unreal's or Godot's low-end paths | No |
| Clouds and scattering volumes | [HDRP](https://docs.unity.com/en-us/engine/6000.7/manual/render-pipelines/choose-a-render-pipeline/feature-comparison), [Godot Forward+](https://docs.godotengine.org/en/stable/tutorials/3d/volumetric_fog.html) | No |
| Live tube and rectangle lights with shadows | [HDRP](https://docs.unity.com/en-us/engine/6000.7/manual/render-pipelines/choose-a-render-pipeline/feature-comparison) | A cheap imitation, below |
| IES lamps in physical units | [HDRP](https://docs.unity3d.com/Packages/com.unity.render-pipelines.high-definition@17.3/manual/HDRP-Features.html) | No |
| 512 lights in a cluster | [Godot Forward+](https://docs.godotengine.org/en/stable/tutorials/rendering/renderers.html) | No |

## The gaps, ranked

Sizes: **S** is days, **M** a week or two, **L** more. These are judgements, not measurements. **None of the costs for unbuilt features has been measured.** The measured figures come from our own tests.

### What cast1 has already told us

30 fps leaves 2,250 GPU scanlines a frame, in the unit our profiles use.

| Measured on cast1 | Result |
|---|---|
| Tourbillon, [20–40 s close-up](../plans/2026-12-25-tourbillon-runtime-lighting.md#results-of-phases-0-and-1) | 30–31 fps: **no room to spare** |
| Eight porch lights in [Færy Garden](2026-12-22-faery-garden-lap.md), 800 × 450 | 20.00 fps on, 29.63 off; 2,856 against 1,865 scanlines |
| One large plane drawn with the full scene-lighting shader, [1080p](2026-12-22-under-the-beech-rendering.md) | 29.92 → 18.33 fps; 24.75 with the point-light code removed |
| Per-pixel matte light, [static mesh](../plans/2026-12-22-cel-and-watercolor.md) | 52.91 flat, 53.70 Phong, 54.17 flat: no visible cost |
| Drawing [Walden Pond](../plans/2026-12-22-walden-pond.md) again for its reflection | 29.92 fps with simple stand-ins, 19.98 with the real reflection at medium quality |

So: work per pixel is what costs, a few well-chosen lamps beat many, and anything that draws the scene twice is dear.

### Order of work

```mermaid
flowchart TD
    M["METL highlights<br/>(tourbillon Phase 2,<br/>in progress)"]
    A["1 · Lamps in every material<br/>position, reach, cone, size"]
    B["2 · Calculated shadows<br/>rings, discs, spheres"]
    C["3 · Strip lamp"]
    D["4 · Highlights and relief<br/>on ordinary materials"]
    E["5 · Light patterns"]
    F["6 · Shadow map<br/>for one lamp"]
    G["7 · Surroundings<br/>to reflect"]
    H["8 · One light list,<br/>one path"]
    I["9 · Linear colour<br/>and tone curves"]
    M --> A
    A --> B
    A --> C
    A --> E
    A --> F
    A --> H
    M --> D
    D --> G
    H --> I
    G -.->|"looks right only with"| I
    classDef now fill:#dff0d8,stroke:#3c763d,color:#111
    classDef next fill:#fcf3d0,stroke:#8a6d3b,color:#111
    class M,A,B,C now
    class D,E,F,G,H,I next
```

Green is do now, yellow do next.

### Do now

**1 · Lamps in every material** (M)

- **What:** each of the three directional slots can become a lamp with a position, reach, cone and size, and a strength above 1. Without one it stays a sun, as today. The ordinary, impasto and metal programs all read the same slots.
- **Gains:** near lamps, spots and soft highlights, all from one change. Moving a lamp closer or further finally does something.
- **Levels:** Triple-axis Tourbillon first. Moon Lantern, Lantern Bridge and Tide Harbour have lanterns but no point lights. Lighthouse has [a painted beam](../../wflevels/lighthouse/generate.py) that a spot would let fall on the sea.
- **Touches:** `light.oas`, `Light::Set`, the camera's light slots, `SetDirLight`, the shaders on GL and Metal, export, mailboxes.
- **Must be per pixel for the clock.** The three rings [share one centre](../../wflevels/triple_axis_tourbillon/generate.py), so a direction worked out once per object would be the same for all three and gain nothing. The metal shader already has the position of each pixel.
- **Fix with it:** a lamp must add its light to the bare surface colour, not multiply what is already lit. The scene pass's point lights need the same correction and the smooth normal; that changes how the two existing levels look, so keep it a separate step.
- **Cost:** needs measuring. Put it behind a live switch and compare presented fps in the clock's 20–40 s leg, three launches a build. cast1's GPU timer [does not cover that level's drawing](../plans/2026-12-25-tourbillon-runtime-lighting.md#results-of-phases-0-and-1).
- **Stand-in:** turning the directional lamps from the script, which Phase 3 already plans.
- **Rejected:** bringing metal into the scene pass instead. The clock would pay for an offscreen pass, 8-bit colour on the Chromecast and a shader we have measured as expensive.

**2 · Calculated shadows** (S to M)

- **What:** more blocker shapes beside today's box: ring, disc, sphere, capsule. The shader tests whether the line from the pixel to the lamp crosses one. The distance from the edge gives a soft border at no extra cost in samples.
- **Gains:** the clock's rings sweep real shadows across the dial and each other, sharp at any resolution, with no shadow map.
- **Levels:** Triple-axis Tourbillon; Minute Machine's marble; Shackleton Shift, which [uses contact patches instead of projected shadows](../../wflevels/shackleton_shift_cuckoo_village/README.md).
- **Precedent:** [Unreal keeps capsule shadows on mobile](https://dev.epicgames.com/documentation/unreal-engine/rendering-features-reference), and our box is already this technique.
- **Touches:** the `visibility()` test on GL and Metal, `light.oas`, the blocker list in `level.cc`. Depends on 1.
- **Case against:** only simple shapes. The rings' pins and the gears would cast nothing.
- **Cost:** needs measuring, one test per ring per shadowed lamp per pixel. Start with one lamp.

**3 · Strip lamp** (S)

- **What:** treat the lamp as a line instead of a point: aim the highlight at the nearest place on that line. Widen the highlight for the lamp's size, as [Godot](https://docs.godotengine.org/en/stable/classes/class_light3d.html) and [Bevy](https://docs.rs/bevy/latest/bevy/light/struct.PointLight.html) do.
- **Gains:** long smooth streaks in brass, as in watch photographs. This is also the "pure light" reflection that the clock's Phase 5 asks for, without a picture of a room.
- **Levels:** Triple-axis Tourbillon, Moon Lantern's gold rail.
- **Case against:** an imitation. Matte light and shadows stay those of a point. True area lights need [lookup tables](https://docs.rs/bevy/latest/bevy/pbr/index.html), and are [Godot's most expensive light](https://docs.godotengine.org/en/stable/tutorials/3d/lights_and_shadows.html).
- **Cost:** needs measuring; a little arithmetic in the metal shader. Depends on 1.

**Warmth** needs no engine work. A script can turn a temperature into red, green and blue; [Filament gives the formula](https://google.github.io/filament/Filament.md.html).

### Do next

**4 · Highlights and relief on ordinary materials** (M). Once Phase 2 has settled on a highlight, offer it on any material, with gloss and a relief map.

- **Levels:** the [Phong review](../plans/2026-12-22-phong-todo.md) already lists them: Minute Machine's marble and bell, Moon Lantern's rail, Lantern Bridge's red lanterns, Shackleton's visor.
- **Touches:** material registry, exporter, both backends, texture pages.
- **Case against:** each relief map takes texture room, and [sharp highlights on small parts sparkle](../plans/2026-12-25-tourbillon-runtime-lighting.md#details-that-could-go-wrong). Prelit surfaces gain nothing until repainted.
- **Stand-in:** highlight without a relief map.
- **Cost:** Phase 2 will measure most of it.

**5 · Light patterns** (S to M). Multiply a lamp by a pattern: window bars, leaves, gear teeth.

- **Levels:** Triple-axis Tourbillon; Walden Pond and Under the Beech for leaf shade; Cloudgate Gompa's windows.
- **Start with patterns made by arithmetic,** as our caustics are: no texture, and a slider can move them. Add a picture later. Of the six, [Godot's low-end path does without](https://docs.godotengine.org/en/stable/tutorials/rendering/renderers.html).
- **Cost:** needs measuring. A picture adds one texture read per pixel and one texture unit. Depends on 1 for cones, though a sun can carry a pattern alone.

**6 · Shadow map for one lamp** (L). Draw the scene's depth from the lamp, then compare. One spot or one sun, not several.

- **Levels:** Shackleton Shift, where hard sun shadows are the point; Walden Pond; the condo, where it is [already a TODO item](../../TODO.md); Minute Machine; Cuckoo Village.
- **Spot before point:** [a spot needs one map; an omni light needs six, or two with a cheaper method](https://docs.godotengine.org/en/stable/tutorials/3d/lights_and_shadows.html).
- **Case against:** it draws the casters again. The nearest measured case, Walden's reflection, cost a third of the frame rate, though a depth-only pass should be cheaper. Bias artefacts take tuning in every level. Thin gears need a fine map.
- **Stand-ins:** number 2; contact patches; a baked map redrawn only when something moves.
- **Cost:** measure in Shackleton Shift, map size against fps, with the map redrawn every frame and every second frame. Depends on 1 for the spot.

**7 · Surroundings to reflect** (M). One small blurred picture per level, read by highlights.

- **Levels:** The Corolla Gauge, Globe in a 24-hour Sun Ring, Minute Machine, Shackleton's visor, Lava lamp's glass.
- **One picture, not probes.** [Filament chose the same on mobile](https://google.github.io/filament/Filament.md.html), for cost. [PlayCanvas](https://developer.playcanvas.com/user-manual/graphics/physical-rendering/environment-lighting/) also takes a single sphere picture, which would save us cubemap support.
- **Not for the tourbillon:** Will has ruled out showing a room there, so number 3 serves it.
- **Case against:** the picture must match the level, and our skies change with the hour. Needs 4.
- **Cost:** needs measuring; one more texture read per pixel, and its own blur levels outside the shared texture page.

**8 · One light list, one path** (L). Every material program and the scene pass read the same lights and may be combined.

- **Gains:** glints that bloom, metal beside lanterns, reflections in the garden's water.
- **Levels:** Færy Garden, Under the Beech, The Midnight Painters.
- **Case against:** more shader variants to build and test on two backends. The clock does not need it.
- **Do it** when the first level wants metal and bloom together. Number 1 is its first step if the light record is designed for both.

**9 · Linear colour and tone curves** (M to L). Do the sums in linear light, then choose a curve.

- **Gains:** lamps add up believably, and Blender previews match better.
- **Per level, off by default.** Every painted level was tuned in display colours; a global switch would change them all.
- **Case against:** much checking for a subtle result in painted levels. Bright lamps need float targets, which the Chromecast scene pass avoids today; measure those first.
- **Even Godot compromises here:** [shadowed lights in Compatibility blend in display colours](https://docs.godotengine.org/en/stable/tutorials/3d/lights_and_shadows.html).

### Only if a level asks

| Gap | Would suit | Why wait |
|---|---|---|
| **More than eight point lights** | A night village with every window lit | Eight already cost Færy Garden a third of its frame rate. Choosing the nearest in the script works |
| **Which lamp lights what** (a mask) | A clock face kept out of a lantern's colour | "Receive local light" covers today's cases. Cheap to reserve bits for in number 1 |
| **Lightmap baker for every level** | The condo, interiors | Static only, needs a second UV set. The Færy Garden baker is the start |
| **Baked light on moving things** (probes) | A walker passing from sun to a dark room | Only Færy Garden has lightmaps |
| **Planar reflection on Metal** | Walden Pond on iOS | Only when that level ships there |
| **Several or blurred mirrors** | A polished floor beside a pond | One plane already costs a third on cast1 |
| **Adjustable hemisphere tints** | Outdoor levels with flat shadow sides | Small. Do it when a level wants warmer or cooler shade |
| **Height fog, light shafts** | Tide Harbour mist | Modelled shafts and layers do it now |
| **Automatic exposure** | A camera moving between dark and bright rooms | Clocks and tanks have designed cameras. URP, Godot Compatibility and Bevy on WebGL 2 lack it too |
| **Clear coat** | The Corolla Gauge's petals, lacquer | A second highlight. After number 4 |

### Do not do

| Feature | Why not |
|---|---|
| **Ray tracing, live bounced light** | Not on [Unreal's mobile paths](https://dev.epicgames.com/documentation/unreal-engine/rendering-features-reference) or [Godot's low-end one](https://docs.godotengine.org/en/stable/tutorials/3d/global_illumination/introduction_to_global_illumination.html). Our device class cannot run it |
| **Screen-space reflections** | [Not in Godot Compatibility](https://docs.godotengine.org/en/stable/tutorials/rendering/renderers.html), nor on [WebGL in URP](https://docs.unity.com/en-us/engine/6000.7/manual/render-pipelines/choose-a-render-pipeline/feature-comparison) or [Bevy](https://docs.rs/bevy/latest/bevy/pbr/struct.ScreenSpaceReflections.html). They miss whatever is off screen |
| **Screen-space ambient occlusion** | Needs a depth image and full-screen work in frames that have no room. Baked occlusion suits levels whose scenery stands still |
| **Volumetric fog** | [HDRP only](https://docs.unity.com/en-us/engine/6000.7/manual/render-pipelines/choose-a-render-pipeline/feature-comparison) in Unity, [Forward+ only](https://docs.godotengine.org/en/stable/tutorials/3d/volumetric_fog.html) in Godot |
| **Clustered or deferred rendering** | They solve many lights. We need better ones. [Unity calls Forward the choice for mobile and low-end](https://docs.unity.com/en-us/engine/6000.7/manual/render-pipelines/universal-render-pipeline/introduction/urp-concepts/rendering-paths/comparison), and [Unreal mobile defaults to it](https://dev.epicgames.com/documentation/unreal-engine/mobile-rendering-and-shading-modes-for-unreal-engine) |
| **IES files, physical units throughout** | They match real lamps in real rooms. Our lamps are stylised, and Godot, PlayCanvas and Unity leave units optional or to a desktop path |
| **Size-dependent soft shadows** | [PlayCanvas falls back on weak devices](https://developer.playcanvas.com/user-manual/graphics/lighting/shadows/); Bevy calls its own [noisy and "significantly more expensive"](https://docs.rs/bevy/latest/bevy/light/struct.PointLight.html) |

## For the clock's lamp controls

In the order they could arrive in [Phase 3](../plans/2026-12-25-tourbillon-runtime-lighting.md#phase-3-control-of-the-lighting):

| Viewer's control | Needs |
|---|---|
| Turn, Raise, Brightness, Warmth, Room light, Movement | Nothing new |
| Room light at zero with lamps still on | Nothing new while lamps are directional. **It would fail with today's point lights** |
| **Distance** | Number 1 |
| **Spread** (spot cone), **Softness** (lamp size) | Number 1 |
| **Ring shadows** on or off | Number 2 |
| **Lamp shape:** round or strip | Number 3 |
| **Pattern:** none, window, leaves | Number 5 |
| More than three lamps | Not advised: the close-up is already at 30 fps |

All of them show light only, never a lamp or a room, as Will asked.

## Method and limits

- **World Foundry:** read from source; no build or level was run for this survey. Level use comes from the light types and shader codes in committed `.lev` and generator files on `2026-new-level`, not from watching each level.
- **Metal:** read, not run. The metal shader is unfinished and was read in another worktree on 2026‑12‑25; it may change.
- **Other engines:** their own documentation or source headers, read on 2026‑12‑25. Every link in a table goes to the page I read. I tried none of these features and measured no other engine.
- **Versions:** "stable" and "latest" links move. They showed Godot 4.8, Unreal 5.9 and Bevy 0.20.1 on that day. Filament's links follow its main branch; 1.82.0 was the [latest release](https://github.com/google/filament/releases/tag/v1.82.0).
- **"With set-up"** is Unreal's own "Yes \*": supported, but may need prerequisites. I did not trace each one.
- **Filament's design document** describes intentions as well as features. Items cited to it alone may not be built.
- **Not covered:** Unity's Built-in pipeline, Unreal's desktop renderer beyond what the mobile table contrasts, and the consoles.
