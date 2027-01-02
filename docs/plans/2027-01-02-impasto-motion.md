# Impasto study · Turning tide

**Motion plan · 2 January 2027** · [Open the interactive WebGL mockup](2027-01-02-impasto-motion/study.html)

Let the eye follow a wave into the sun. In the first few seconds the camera glides closer, the water lifts and the red strokes curl around the centre. At the closest point, hold the camera almost still so the viewer can see the light travel over the paint.

![WebGL mockup of the approach, with high relief on orange and blue strokes](2027-01-02-impasto-motion/approach.png)

The mockup draws 600 overlapping strokes with a depth buffer. It approximates the arrangement and highlights. The stills below come from that sketch. Keep the release card on an engine capture until the level has the motion.

## Implementation

The [playable study](../../wflevels/impasto_study/README.md) uses the moving pieces described below. The web player runs two copies of the same IFF and clips the ordinary view at a draggable divider. Both copies follow the same phase. Camera, flow, light and relief can be switched independently in the player. The native settings sheet is still shared with Midnight Painters. A dedicated sheet and device performance comparisons remain open.

![Opening frame from the World Foundry engine](../release-2/captures/impasto_study.png)

## See the three kinds of movement

In the mockup, pause and scrub. Leave only **Paint flow** selected to watch the water and ring change shape. Leave only **Light sweep** on and the glints travel across still strokes. With just **Camera**, follow the changing frame against the edges of the sun.

![Mockups at 0, 5, 10 and 15 seconds](2027-01-02-impasto-motion/shots.png)

| Seconds | Camera centre on canvas | Half-height | What to watch |
|---|---|---|---|
| 0 / 20 | 0, 0 | 2.10 | Open wide and return to the same composition. |
| 5 | 0.73, 0.32 | 1.65 | The sun slides towards the centre as the wave rises. |
| 10 | 1.13, 0.53 | 1.04 | Fill the screen with the central dabs. Keep visible gaps between the red and cream strokes. |
| 15 | 0.18, −0.53 | 1.53 | Pull back along the lower band, then ease home. |

![Top-down diagram of the four camera footprints inside the canvas](2027-01-02-impasto-motion/path.svg)

## Runtime comparison · ordinary texture and impasto

![A single sun divided between ordinary textured shading on the left and raised paint on the right](2027-01-02-impasto-motion/compare.png)

Drag the divider all the way right for ordinary texturing, or all the way left for impasto. Try it across a single curved red stroke. Keep the sun angle, camera, flow and timing matched on both sides. In the mockup the edge shading approximates baked seams.

For the gallery, embed two live views of the same compiled **Impasto study**. Use the ordinary rendering path with **Surface relief** at 0 on the left and the authored relief at 100 on the right. Clip the top view at the slider position so the images stay registered. Zero keeps the baked contact shadows and the ordinary lighting on the canvas. It removes the raised normals and glints. See the [renderer check](../howto/shaders.md#check-impasto-in-the-shipping-renderer).

The existing desktop and TV controls can compare either endpoint in one running level. The browser comparison uses two WebAssembly instances. Check them with a fixed light, then with the wall-clock sweep running. When the camera and flow are implemented, pass the main view’s loop phase to the comparison view before each engine step.

## First change · move the camera

The [current director](../../wflevels/impasto_study/generate.py) selects one fixed shot. **Sweep light** already turns the sun over 20 seconds. The [600 strokes](../../wflevels/impasto_study/README.md) are baked into a pair of textures on a single 9.2 × 4.6 quad. An orbit that shows its edge would give away the flat surface.

1. Drive one continuous shot from elapsed level time. Move `cs_wide` and `LookAt` together in X and Y. Keep the current small Y offset so the viewing direction stays clear of the vertical singularity. For each segment interpolate the centre and half-height with `u²(3 − 2u)`. Keep the route periodic. Derive distance from half-height and the vertical field of view.
2. Keep **Camera motion**, **Paint flow**, **Sweep light** and **Surface relief** independently adjustable in live settings. Give this study its own settings sheet so village and clock controls disappear. With motion off, restore the authored framing. Keep manual sun bearing available. Take time from one continuous phase for the automatic modes.
3. Clamp the footprint to the painted area after accounting for the active aspect ratio. At 16∶9 the widest shot fits with margin. Test wider screens and portrait layouts. Choose a safe crop before exposing an unpainted edge.
4. Check a complete moving pass in the native and web players. This first milestone uses existing camera and light mailboxes. It can ship independently of the material experiment.

## Second change · make the paint move

Start with **two local movements**. Swing the inner ring up to 0.38 radians in either direction, tapering towards the blue sky. Raise and lower the water in two travelling crests per loop. Keep the centre of the sun and the outer canvas boundary fixed. Preserve the authored pigment, seams and shape of each dab as far as possible.

![Diagram of a shared coordinate feeding the pigment and relief samplers](2027-01-02-impasto-motion/pair.svg)

**First experiment, level only.** Keep the original bake and add a narrow layer of moving, individually modelled brushstrokes along the waterline. Use the generator’s seeded stroke positions. Keep a continuous painted underlayer to cover revealed gaps. Group strokes by wave phase, animate the groups with position and rotation mailboxes and give the ring a separate pivot. Verify that the highlights match the fixed IMPA surface, especially at the close shot. This approximates paint flow without rewriting textures.

**If the joins show, prototype a material option after engine approval.** The [GL path](../../wfsource/source/gfx/glpipeline/backend_modern.cc) maps pigment UVs into a separate relief rectangle. Add an optional, time-driven coordinate transform in local canvas space, with independent strength and clock inputs. Apply it before mapping into either atlas rectangle. Fade displacement at borders, rotate the decoded slopes with the local warp and keep gloss attached to the same stroke. Verify zero strength against the original program. Include the equivalent Metal path and shader tests in the proposal. Keep level-specific constants out of the renderer. No engine edit is part of this plan.

## Review and acceptance

- Compare the opening, both sides of the loop boundary and the three intermediate poses. Check for a backwards jump, exposed canvas edges, gaps, swimming highlights and clipped colour at the closest point.
- Lock light and camera. Verify the wave moves and the ring changes while the upper corners stay still. With flow off, the same pigment landmarks must stay fixed. At zero relief the bright ridges should disappear.
- Replay the same 20-second camera path with flow on and off. Record settings and FPS over time for the whole pass and the slowest repeatable stretch on desktop, WebGL and both shared TVs through the coordinator. Compare frame spikes around the closest view and direction changes.
- Preview the camera path in Blender. Flag any lighting differences between its pigment preview and the runtime. Refresh both gallery references from an FPS-free engine frame and update their dependencies, study README and launcher artwork together.
