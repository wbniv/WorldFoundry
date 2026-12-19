# Painting The Midnight Painters in motion

*Renderer feasibility study · 19 December 2026 · [Level](../../wflevels/midnight_painters/README.md) · [Artist catalogue](van-gogh-reference/index.html) · [Concept](van-gogh-clock-concept.md)*

## Recommendation

Ship the art through ordinary UV maps and shaped meshes for now. The first experiment worth doing in the engine is an **optional material that changes the light on raised paint**. Limit it to the near wheat, plaster and cypresses. Keep the sky, performers’ canvases, luminous windows and clock on their present paths. A new backend would duplicate texture management, batching, platform support and capture for an effect that belongs in the material shader. No backend or shader changes are part of this level build.

The practical test is a slow walk past one stack. A curl of straw should follow its flank as the viewer moves, catch light across the crest and merge into the stubble at its foot. If a painted map and a shaped edge already achieve that at normal viewing distance, stop there.

![The farm, harvest and distant village](../plans/2026-12-19-midnight-painters/engine/Farm.png)

## What to preserve from the paintings

| Study | Visual decision | Failure to look for |
|---|---|---|
| [F809](van-gogh-reference/art/809.jpg) and [F563](van-gogh-reference/art/563.jpg) | Slump the shoulder to one side. Let broad ochre locks break the edge. Keep groups of gold against a broad cool shadow. | Identical domes, regular radial spokes or a hard seam where straw meets soil. The current field still needs stronger grounding shadows. |
| [Wheat Field with Cypresses at The Met](https://www.metmuseum.org/art/collection/search/436535) | Set rising, twisting dark strokes against the lateral movement of the field and the cloud. The museum describes how the paint itself suggests wind and heat. | A single direction or frequency of strokes applied to the whole landscape. |
| [F467](van-gogh-reference/art/467.jpg) and [F799](van-gogh-reference/art/799.jpg) | Let the yellow canopy, cool slate and pale gables form simple masses. Keep the clock free of texture noise. | At dusk the café disappears or the minute marks merge with a roof edge. |
| [F612](van-gogh-reference/art/612.jpg) | Place the stars and vortices deliberately. The four panels share one piece of the night sky. | Sky sliding over the roofs, crawling at the seam or dissolving the owl into its halo. |

## What the literature changes

| Approach | Useful result | Decision for this village |
|---|---|---|
| [Hertzmann, curved brush strokes at several sizes](https://mrl.cs.nyu.edu/publications/painterly98/) | Lay in broad shapes first and spend small curved strokes where detail still matters. The image gradient gives a local orientation. | Useful for offline map authoring. A blank wall produces little directional information, so give the artist control of the flow. Rebuilding from each camera frame risks changing the stroke layout. |
| [Meier, Painterly Rendering for Animation](https://disneyanimation.com/publications/painterly-rendering-for-animation/) | Surface attachment addresses the instability of independently painted frames. | Store stroke locations in mesh space. World coordinates work for the fields but slide across a moving canvas. Avoid per-frame random seeds. |
| [Praun et al., Real-Time Hatching](https://gfx.cs.princeton.edu/pubs/Praun_2001_RH/index.php) | Related tone maps can preserve strokes across levels of detail and lighting changes. Direction fields align patches to surfaces. | A promising second experiment if ordinary mips lose all the curls. Author a coarse version with fewer, wider strokes that continue the same flow. Conventional filtered mip levels in this build only average the pigment. |
| [Imhof et al., Fin Textures](https://studios.disneyresearch.com/2015/11/16/fin-textures-for-real-time-painterly-aesthetics/) | Sparse strokes can extend beyond a mesh, giving silhouettes a painted edge. | Use a few opaque tapered shapes on wheat and branches first. The level already does this. Reserve additional cards for a close view where the contour matters. Stacked transparency incurs overdraw on mobile, as described in [Android’s material guidance](https://developer.android.com/games/optimize/materials). |
| [Kyprianidis, multi-scale anisotropic Kuwahara](https://www.kyprianidis.com/p/npar2011/jkyprian-npar2011.pdf) | Directional neighbourhoods simplify colour regions while following structure at several scales. | A useful offline comparison. The filter cannot infer the two deliberately composed sky vortices. It would need a protected path for hands, numerals, menus and small faces. Check for changing edge direction on a moving roofline. |
| [Interactive painterly stylization, Adobe Research](https://research.adobe.com/publication/interactive-painterly-stylization-of-images-videos-and-3d-animations/) | Textured point strokes can move with optical flow. | Requires persistent state and a solution for newly visible surfaces. A camera cut, time jump, newly enabled tree or return from suspension would have to reset or re-seed that state. No comparable device timing is available. |
| [StyLit, illumination-guided example transfer](https://research.adobe.com/publication/stylit-illumination-guided-example-based-stylization-of-3d-renderings/) | Lighting information helps distinguish similar colours under different illumination. | Worth testing offline for paired examples of plaster in sunlight and lamplight. The current renderer does not expose the separate light-transport inputs used by this method. |

## Engine audit

1. [Camera setup](../../wfsource/source/game/camera.cc) feeds [RBStyleShading](../../wfsource/source/gfx/renderer_backend.hp) through [RenderCamera](../../wfsource/source/gfx/camera.cc). The record carries absorption, caustics and toon bands. Brightness quantisation by itself gives no brush direction. The [reef style work](../plans/2026-11-02-gulf-of-thailand-reef-tank.md) is the precedent for keeping the default path intact.
2. [Modern GL](../../wfsource/source/gfx/glpipeline/backend_modern.cc) compiles style variants, combines sampled albedo with lighting, then applies fog. Changing whether style is active can rebuild programs. A comparison switch must change strength within an already loaded variant to keep shader compilation out of a timed run. Check the no-palette and opaque variants. [Metal](../../wfsource/source/gfx/metal/backend_metal.mm) consumes the same style record. The [backend wrapper](../../wfsource/source/gfx/glpipeline/backend_factory.cc) also forwards state. A GL-only prototype needs an explicit fallback before wider use.
3. [Display](../../wfsource/source/gfx/gl/display.cc) has a Linux designer-capture framebuffer. It uses renderbuffers and a blit. A screen-space filter needs a sampleable colour texture, a defined point before UI composition, sizing on surface changes and recovery after context loss. Reusing the capture code alone would leave Android uncovered.
4. [The shared dome](../howto/cuckoo-clock-village/day-night-and-sky/sky_dome.py) and [day/night code](../howto/cuckoo-clock-village/day-night-and-sky/day_night.py) already handle the sky layers. The village supplies separate day and night paintings. The [Gompa mip study](../howto/cuckoo-clock-village.md#minified-surfaces-terraces-hillsides-ground) and [Dutch house mapping](../../wflevels/dutch_cuckoo_village/generate.py) informed the map choice. Confirm that Textile emits mip assets for the actual image used by the surface.

## Smallest proposed engine experiment

Request approval for one opt-in GL material trial on the desktop before changing the renderer. The change would touch the material export and runtime binding, the style record and modern GL shader, with corresponding Metal support scoped separately. No impact on existing material layouts should be assumed until the exporter and batching keys are checked.

* Bake a tangent-space pair of signed slopes from deliberately authored paint relief. Colour alone confuses a dark blue stroke with a valley. Keep the diffuse painting unchanged. Store relief separately with the same UV layout, mirrored seams and gutters. A single 1024 × 1024 two-channel eight-bit map costs 2 MiB before mips if that format is available. Confirm supported formats on each backend.
* For marked opaque materials, reconstruct the local tangent frame from position and UV derivatives. Guard zero-area UVs, mirrored charts and grazing angles. Evaluate a bounded light modulation from the slope and the local light direction. Preserve the original lighting at zero strength. Fade relief as the projected stroke becomes smaller than a pixel. Test on a rotating prop to catch highlights stuck to the screen.
* Keep material selection explicit. Fog state cannot separate a clock face from adjacent plaster. Preserve batching by grouping relief materials and including the companion texture binding in the batch key. Never apply the effect to palette lookups, sky mattes, glass, dial, hands, captions or menus.
* A second iteration could use the same UVs to crossfade coherent coarse and fine paint at distance. Measure this independently. Avoid a history buffer until a visible defect justifies one.

## Cost and validation

A 1920 × 1080 RGBA8 target occupies 7.91 MiB. One full-screen read and write represents 15.82 MiB of logical colour traffic per frame, about 475 MiB/s at 30 FPS before additional taps, depth, intermediate tensors or history. At half width and height those numbers fall to a quarter. These estimates describe logical traffic. Actual bandwidth needs measurement. Cache reuse, compression and tile stores can change external traffic substantially. [Arm’s mobile graphics guide](https://developer.arm.com/cfs-file/__key/communityserver-blogs-components-weblogfiles/00-00-00-20-66/siggraph2015_2D00_MovingMobileGraphics.pdf#page=10) explains the importance of keeping data local to a tile.

The current cook makes a 2048 × 1024 permanent page plus a 2048 × 2048 mip page and three progressively smaller levels. That exceeds the original single-page art target. The raw source atlas occupies only 1024 × 1024. Check padding and page allocation before adding relief. File sizes do not establish GPU residency. Desktop captures verify composition and camera positions. Device speed remains unmeasured.

| Proposed run | Constants | Inspect |
|---|---|---|
| Baseline mip comparison | Same build, Still at 10:08, 12 houses, 64 cypresses, full harvest, local lighting. Switch Mipmapping off/on/off. | Roof sparkle, haloing across UV gutters, field detail and presented FPS over time. |
| Relief experiment after approval | Same camera and defaults, mips on. Live paint strength zero/on/zero. Repeat with a held farm camera and a dusk café. | Relief visible at normal TV distance, no change to the dial or UI, no shader rebuild during the sample. |
| Motion and stress | Replay identical Journey timestamps at both strengths, then repeat with 24 houses and 96 cypresses. Include the lift, a time jump and a restart. | Stroke attachment on a moving panel, silhouette popping at the ridge, seams, stutter and memory growth. |

Use a coordinator-owned session on each target, show FPS, allow 10 seconds to settle per change, then record 30 seconds per window and retain the frame series, device, build, settings and captures. Compare sustained performance after warm-up with the baseline. Reject a technique that compromises dial readability or produces distracting motion. No device measurements or engine prototype are claimed here.
