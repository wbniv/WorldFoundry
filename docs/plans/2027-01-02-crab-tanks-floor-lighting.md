# Crab Tanks · Match Blender floor lighting to the game

**2 January 2027** · [Existing paired captures](../diagnostics/2027-01-01-crab-tanks/verification/README.md) · [Lighting conventions](../howto/lighting.md)

Make the Blender preview useful for placing lights under the eight tanks. Preserve the shipped level, its Point settings, the camera, and the native reference captures.

## Implemented · 2 January 2027

[Open the editable Blender scene](../diagnostics/2027-01-01-crab-tanks/verification/CrabTanks.blend) · [Inspect all matched views and controls](../diagnostics/2027-01-01-crab-tanks/verification/README.md)

| Updated Blender | Native target |
|---|---|
| ![Matched preview](../diagnostics/2027-01-01-crab-tanks/verification/blender/fiddler-full-front.png) | ![Runtime](../diagnostics/2027-01-01-crab-tanks/verification/native/fiddler-full-front.png) |

| Region | Original | Updated |
|---|---:|---:|
| Points off | 20.00 | 0.57 |
| Front · quiet | 19.31 | 0.58 |
| Front · half | 17.73 | 0.59 |
| Front · full | 18.55 | 0.60 |
| Side · quiet | 20.47 | 0.59 |
| Side · half | 18.59 | 0.59 |
| Side · full | 18.56 | 0.59 |
| Eight pools · front, full | 34.96 | 0.76 |

The preview now uses the exported floor material and the game’s secondary light falloff. All eight Points respond to changes in position, power, cutoff and colour after reopening the file. The game remains the reference for bloom and extreme highlights.

## Start with the floor

| Blender before adjustment | Native target |
|---|---|
| ![Original Blender floor](2027-01-02-crab-tanks-floor-lighting/before.png) | ![World Foundry floor](../diagnostics/2027-01-01-crab-tanks/verification/native/fiddler-full-front.png) |

The largest mismatch occurs with the Points off. Correct the ambient floor first. Boosting the lights alone would leave the gaps dark and the centers too bright.

| Front view | Original mean absolute channel error |
|---|---:|
| Points off | 20.00 |
| Quiet | 19.31 |
| Half | 17.73 |
| Full | 18.55 |

These are absolute differences in 8-bit image channels, averaged over the bottom 115 rows of each 1280 × 720 pair. Compare the bottom 50 rows for the oblique camera, where the nearest tank extends farther down the frame. Also score the eight small patches below the sills so the unlit floor cannot hide a bad pool.

## Implementation order

1. **Separate ambient and spill.** Inspect how the runtime shades the floor and how the [preview](../diagnostics/2027-01-01-crab-tanks/verification/blender_views.py) reads vertex paint. With the Points off, match the floor and the bases without shifting exposure across the crabs or glass.
2. **Match the pools.** Preserve native Blender Point controls, the 4π power conversion, the 0.70 range and the three power scales. Use a floor material approximation for differences in falloff and colour handling. Keep the preview responsive to edits and independent of screenshot pixels.
3. **Compare both cameras.** Render quiet, half and full from the front and side, plus the front with Points off. Review the outer tanks, the gaps, the Fiddler footprint and the rim. Include a table of before and after errors and side-by-side screenshots.
4. **Guard the result.** Aim to halve the floor error at each setting and reduce the full-power error under the sills. Require all eight pools to brighten, retain the native receiver-off comparison and rerun the geometry checks. Document any remaining difference in bloom or highlights. Keep the original captures available for rollback and leave the game renderer unchanged.
