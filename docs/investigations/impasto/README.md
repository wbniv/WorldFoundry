# Impasto shader experiment

These captures document the original desktop GL prototype based on `2bac2cef1`. See the [feasibility study](../midnight-painters-rendering.md) and [cross-platform implementation](../../plans/2026-12-20-impasto-all-platforms.md). The [capture metadata](summary.json) records the original settings and camera errors.

[Compare the twelve engine captures](index.html). Drag the divider over a brushstroke, then switch the sun between 30° and 150°. The camera, level, time (10:08 AM) and other settings stay fixed in each pair. The divider compares relief 0 and 85. These are internal review frames with the desktop FPS overlay. They are not a performance benchmark.

## Try it live

Use the current level for a fixed view of the square and a 20-second oscillation from 25° to 155°.

```sh
WF_WALL_CLOCK=10:08:00@1 bash wflevels/midnight_painters/run.sh \
  '--property=MidnightPaintersSettings.Camera motion=1' \
  '--property=MidnightPaintersSettings.Surface relief=70' \
  '--property=MidnightPaintersSettings.Sun bearing=90' \
  '--property=MidnightPaintersSettings.Sweep light=1'
```

**Sun bearing** defaults to 58°. **Sweep light** defaults to off. Turn it on to swing 65° either side of the selected bearing. Turn it off to return to that bearing. The directional light affects the whole village. **Surface relief** and **Sky relief** remain independent.

## Verify the current level

Run the sweep check after building the desktop player and level. It watches the sun with the camera fixed on a haystack. The image check uses the archived prototype captures.

```sh
scripts/in-linux-container.sh xvfb-run -a -s "-screen 0 1280x720x24" \
  python3 docs/investigations/impasto/sweep.py
python3 docs/investigations/impasto/check.py
```

## Original prototype design

The generator takes the nine pigment swatches separately. Local contrast gives each stroke a plateau and colour changes build up a lip. A smoothed height gradient supplies the two signed slope channels. The third channel weights the gloss along ridges. The colour and sRGB-encoded relief halves share the same 2048 × 1024 image and three mip levels.

The modern GL backend links one extra program on demand for this level's opaque lit pigment batches. It reconstructs the brush axes from eye position and UV derivatives, perturbs the surface normal, adds the change in directional lighting and a soft highlight, then applies ordinary fog. A footprint of 1.5 to 8 texels per pixel fades the relief away. Sky, clock hands, dial, window glow and the painters' canvases use their existing materials.

This is a shading experiment. Silhouettes, cast shadows and occlusion still come from the underlying geometry. The outlying stack shows seams where the small attached locks use a different stroke scale. On the café, 85% makes the wall look quite glossy. Try 50–70% for everyday use.

The prototype assumes that impasto.tga is the only mipmapped material in this level. The packer pads its power-of-two input to a 4096 × 2048 page. The standalone build grows from 21,782,528 to 32,927,744 bytes, including About content. That cost remains with the slider at zero. A smaller packing layout and target-device measurements would be needed before adopting this for TV.

## Original results

All twelve camera poses matched within 0.1 mm. The image check subtracts each flat image from its raised partner, then compares those differences between bearings. This removes the ordinary change in illumination. With the bottom 45 rows omitted for the counter, 43.9% of the haystack close-up, 25.1% of the café view and 20.9% of the farm view changed by at least 8 levels in one RGB channel. Sampled sky and dial patches had zero change between relief settings.
