# The Midnight Painters · A church spire beneath a Starry Night sky

**Desktop GL implementation · 20 December 2026**

Raise a tall, slender church spire above the clock face, echoing the vertical stroke in the village below Van Gogh’s swirling sky. Keep the same sweeping brushstrokes overhead from midnight through noon. Let their blues change with the hour. After dusk, reveal painted stars with rings of light. Give the crests of the largest strokes enough relief to catch a glancing light. Keep the clock easy to read.

![Vincent van Gogh, The Starry Night, F612](../investigations/van-gogh-reference/art/612.jpg)

*Vincent van Gogh, The Starry Night, F612. From the [village reference catalogue](../investigations/van-gogh-reference/index.html). Follow the long pale current across the centre, the tighter curl beside it and the quieter blue between the stars.*

## Give the clock tower the church silhouette

Look near the bottom centre of the painting, just right of the great foreground cypress. The church rises from a low cluster of gables. Its narrow, blue-grey point crosses the dark hill and reaches into a pale band of sky. That contrast makes it easy to find even at a distance. Use the same relationship between the clock, its two low wings and the painted sky.

![Current gabled clock house and proposed narrow church tower with a tall tapered spire, drawn to the same scale](2026-12-20-midnight-painters-sky/spire.svg)

*The first in-engine review used an 18.5 m tip. The broad clock house made the upper spire look short, so the revised elevation adds 6.5 m above the bend. Both drawings keep the dial and owl hatch at their current heights. The taller silhouette comes from the belfry and spire.*

| Part | Revised model |
|---|---|
| Church body | Keep the 6.5 × 4.6 m footprint and low side wings. Let steep slate roof planes fall away on both sides of a projecting central tower. |
| Clock tower | Give the 3 m dial a 3.9 m wide pale plaster face. Keep its centre at 4.33 m and the owl hatch at 6.55 m. Narrow the shoulders above the shutters to a 2.3 m square belfry. |
| Belfry | Set two narrow, dark arched openings beneath a thin eave at 8.5 m. Keep the openings quiet so the eye returns to the luminous clock. |
| Lower spire | Pull the slate roof sharply inward over the first 1.5 m. Narrow from 2.3 m at the eaves to 1.2 m at a height of 10 m. |
| Upper spire | From that bend, taper much more gradually for 15 m to the 25 m tip. Keep the silhouette strikingly slender, with enough width for a pale blue facet and an indigo shadow to read from the farm. |

Build the two slopes from a single continuous slate surface. Use a clipped square at the eaves, a smaller matching cross-section at the bend and one shared apex. Carry the cool edge highlight through the bend without adding a horizontal trim band.

Model the tower as part of the clock house in [scene.py](../../wflevels/midnight_painters/scene.py). Cut back the roof where it meets the shaft. Give the dial, hands, moving shutters and emerging owl clear space in front of the new plaster. Keep the roof and spire matte so their silhouette stays crisp against the raised sky paint. Preserve all four painter bays.

Keep the old ridge and new tip as separate dimensions in [layout_data.py](2026-12-19-midnight-painters/layout_data.py). Use the tip for camera clearance checks. Raising the existing house height alone would stretch the walls and roof together. Recheck the route, the interactive layout and the clock’s share of the screen.

## Compose the sky around the spire

Use the upper sweep in F612 to connect the café, tower and farmland views. Place the largest curl to the left of the spire in the held front shot. Carry a pale, thinner current behind the dark tip, with a quiet blue gap between the tip and the nearest star halo. Keep the lower sky subdued behind the dial. Let the real cypress silhouettes cut into the painted currents. Keep buildings, mountains and trees out of the panorama so the horizon works all the way around the camera.

Paint **one seamless, starless 360° master**. Use short, broken strokes that follow the direction of each current. Alternate dark ultramarine grooves with cobalt and pale blue ridges. Vary their widths and lengths. Carry a quieter current around the back of the dome so the farm view has its own composition. Check the wrap, zenith and the descending camera before finishing the fine strokes.

Paint the night lights separately. Give the brightest stars small warm cores, irregular concentric dashes and a broad blue halo. Vary the spacing and intensity. Place the brightest cluster clear of the dial and the owl. Keep every ring and trace of yellow starlight out of the master, including the relief map. A crescent, if included, belongs in this night layer too.

## Desktop GL result

| Noon | Hour show at 22:00 |
|---|---|
| ![25 m spire at midday](2026-12-20-midnight-painters-sky/midday.png) | ![25 m spire, owl, painters and stars](2026-12-20-midnight-painters-sky/hour.png) |

The held shot now looks from (0, −20, 3.32) toward (0, 4, 10.05). The dial occupies approximately 10.6% of the frame height. Moving the last waypoint clear of a cypress kept the minimum sampled spline clearance at 3.19 m. The camera starts its next lap after the owl and painters finish.

The [generator](../../wflevels/midnight_painters/painted_sky.py) builds a 2048 × 512 periodic pigment field directly from curved ribbons and short directional strokes. A 1024 × 256 companion texture holds signed slopes in red and green and the independent night mask in blue. This packs the three inputs into two texture reads. The prelit alternative uses three aligned 1024 × 256 images. The original canvas art has its own 512 × 128 texture. The standalone level grew from 21,794,816 to 23,441,408 bytes including that alternative.

## Original village before the sky changes

| Current daytime view | Current nighttime show |
|---|---|
| ![Current daytime village](2026-12-19-midnight-painters/engine/day.png) | ![Current night sky and painters](2026-12-19-midnight-painters/engine/hour.png) |

The [generator](../../wflevels/midnight_painters/generate.py) uses a day panorama, a warm tint and a separate 2048 × 512 night painting. Only the night dome rotates by −0.19 turns. The [director](../../wflevels/midnight_painters/director.py) fades the day and warm domes over the opaque night image. Those different strokes overlap during twilight, and stars can appear while daylight is still fading.

Replace the three sky images with a single registered composition. Choose its orientation once and use identical UVs for pigment, relief and stars. Preserve the camera-centred mesh matte, current horizon and camera route. Keep the clock’s four joined canvases on a separate artwork source. Their animated shooting star is part of the hour show. The night-only rule applies to the sky overhead.

## Colour and star timing

Use the existing [Time of day](../../wflevels/clock_common/time_of_day.py) control and its effective seconds, `mc-look-sod`. Keep the dial and show on real clock time. These are starting colours for the middle blue between brushstrokes. Preserve the darker grooves and lighter ridges at every hour.

| Local time | Middle blue | Treatment | Stars |
|---|---|---|---|
| 00:00–05:00 | ${\color{#14265B}████}$ `#14265B` | Deep ultramarine, cool silver crests | Full |
| 05:30 | ${\color{#253E80}████}$ `#253E80` | First light along the ridge | Gone |
| 06:15 · Dawn | ${\color{#649AC6}████}$ `#649AC6` | Soft blue with a pale horizon | Off |
| 12:00 · Day | ${\color{#438FCA}████}$ `#438FCA` | Clear blue, broken ivory strokes | Off |
| 17:30 | ${\color{#386BAB}████}$ `#386BAB` | Cooler cobalt across the upper sweep | Off |
| 18:06 · Dusk | ${\color{#304986}████}$ `#304986` | Violet-blue with a narrow warm horizon | Off |
| 18:30 | ${\color{#20376E}████}$ `#20376E` | Last light gone | Begin at zero |
| 19:00–23:00 · Night | ${\color{#14265B}████}$ `#14265B` | Rich blue between luminous rings | Full |

Interpolate the palette smoothly in linear light through midnight. Use time directly so the blue can change during the long plateau in the [shared daylight curve](../howto/cuckoo-clock-village/day-night-and-sky/day_night.py). Preserve the existing sunlight and ambient curves on the village.

Fade stars in from 18:30 to 19:00 and out from 05:00 to 05:30. Multiply the entire star contribution, including halos and relief, by the same smooth weight. Use exactly zero from 05:30 through 18:30. Recompute from the selected time on every update so a jump from Night to Day clears the stars immediately. These proposed boundaries follow the village’s existing one-hour dawn and dusk transitions.

## Implementation sequence

1. **Block out the tower and frame the sky.** Test the proposed spire in plain geometry first. The 25 m tip rises beyond the current front frame. Tilt the aim upward first. If the foreground drops out, ease the camera back and recheck dial legibility at TV distance. Leave at least 5% of the frame above the point and keep the painters’ feet visible. Check the front hold and the transition into the Journey lap before locking the panorama.
2. **Review the painting in context.** Prepare a 4096 × 1024 working panorama and matching star layer. Preview them at the current 2048 × 512 night resolution. Compare noon, dusk and night at the front, café, cypress lane and farm. Verify that the curls stay in place when switching hours. Review the flat composition before adding relief.
3. **Bake directional relief.** Reuse the [pigment slope technique](../../wflevels/midnight_painters/relief.py) on the continuous panorama. Wrap horizontally and clamp vertically. Derive slopes from local stroke contrast, then mask them down in quiet blue areas. Keep the strongest relief on the long pale current and the lips of the two curls. Begin at 20% strength with broad, low-gloss highlights. Soften fine ridges near the pole and at distance.
4. **Add a sky material after engine approval.** The current [desktop GL implementation](../../wfsource/source/gfx/glpipeline/backend_modern.cc) excludes prelit and matte draws from `IMPA`. The [sky meshes](../../wflevels/clock_common/sky_dome.py) are both. Propose a dedicated `SKYI` FOURCC in the [material registry](../../wftools/wf_blender/material_shaders.py). Share slope decoding and filtering with `IMPA`. Keep normal world materials and other villages unchanged.
5. **Bind sky data explicitly.** Export the base pigment, linear slope map and painted star mask through the [material pipeline](2026-12-20-material-shaders.md). Extend validation, texture discovery and GL binding for this specific matte. Pass effective time and live controls through the director and renderer. Use a broad light direction in dome coordinates that changes slowly with the hour. Rotate it with the sky’s orientation. Keep highlights fixed to their strokes as the camera turns. Avoid camera-facing glints, world shadows and a second application of village lighting.
6. **Composite once.** Shade the blue pigment, add restrained relief, then blend in the warm painted stars. Preserve the matte’s depth behaviour. At zero relief the time palette and night lights still work. Keep a working prelit fallback made from the same starless master on platforms without the desktop shader. Gate its star overlay separately. Check the paintings on the four panels before retiring the old night texture.
7. **Check packing and cost.** Try 2048 × 512 pigment, 1024 × 256 slopes and a 1024 × 256 mask first. Inspect actual Textile page placement, mip borders and RGB555 banding. Check painted star cores at TV distance before lowering resolution. Compare both IFF sizes and allocated texture pages against [the selective village build](../../wflevels/midnight_painters/README.md) at `05aea915c`. Account for the canvas artwork separately.

The approved desktop GL scope covers the registry, exporter, loader, matte binding, time inputs and desktop GL program. Other renderer ports and shared changes to unrelated skies stay outside this milestone.

## Verification and review

**PASS · Desktop GL.** The 25 m tower run produced 23 matched camera captures and 33 samples during an accelerated hourly show and Journey lap. At noon the scene above the FPS overlay was pixel-identical with Night stars on and off. At 23:00 the star and relief controls changed the sky. Tests also covered the four time overrides, the local fade boundaries, midnight, camera clearance and the material decoder.

### Desktop performance sample

FPS over three successive 10-second intervals per setting, estimated from one debug bridge performance message every six frames. This run used the earlier 18.5 m framing at 1280 × 720 under Linux Xvfb, the Still camera, local time frozen at 23:08 and the default population. The same process ran all six windows. Each change used the live settings panel with a settling interval before sampling.

| Relief | Night stars | 0–10 s | 10–20 s | 20–30 s |
|---|---|---:|---:|---:|
| 0% | On | 17.4 | 19.8 | 15.6 |
| 20% | On | 13.2 | 12.6 | 10.2 |
| 0% | On | 18.0 | 20.4 | 19.7 |
| 0% | Off | 12.6 | 13.2 | 12.0 |
| 0% | On | 19.2 | 21.0 | 18.0 |
| 0% | Off | 11.4 | 10.8 | 15.0 |

The shader samples the same two maps at all settings. These windows measure changes to the visual inputs. They cannot isolate the cost of removing a texture read or establish performance on a TV. Device checks, resume testing and performance with the revised framing remain open.

### Review checklist

- **Tower silhouette.** Compare the current gable and proposed spire from the front, café, farm and ridge at noon and night. Check the point against the bright current, watch for flicker along the slate edges and verify that no star appears to sit on the tip during the held shot. Record one full hour show to check the shutters, owl and painters in motion.
- **Composition.** Capture the same pose at 05:00, 05:30, 06:15, noon, 17:30, 18:06, 18:30, 19:00, 23:00 and midnight. Build a time strip and a relief comparison using [capture.py](../../wflevels/midnight_painters/capture.py). Check one full Journey lap for seams, drifting highlights and stretched strokes.
- **Night isolation.** Test the second on either side of every fade boundary, midnight rollover, suspend and resume, and direct preset changes. With a fixed camera, daylight sky pixels must match exactly with the star layer enabled or disabled. Verify that warm halos appear gradually at night.
- **Clock show.** Check the owl, dial, painters and joined canvases at noon and night. The brightest star must stay clear of the hands and the clock’s own moving star.
- **Live comparison.** Provide independent live settings for the new sky, relief strength and stars. Leave normal scene defaults intact during testing. Hold camera, effective time and density fixed. Show FPS and record FPS over time for three 30-second windows with relief off, on and off again after warm-up. Repeat for the star layer at night. Record settings, hardware and frame captures together.
- **Release decision.** Review the five presets and the moving lap on desktop GL before enabling the new sky by default. Verify the fallback separately. Keep the existing sky available until the new version passes visual and timing checks.
