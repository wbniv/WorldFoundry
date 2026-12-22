# Walden Pond · Mirror Cove

This desktop study tests the clock in a fixed sunset view. The dial tracks the device’s local time, including fractional minutes. The sky is held constant for material comparisons. It is separate from the rotation bundle.

## Build and compare

Use the engine and tools from this checkout. The new settings actor changes the generated object tables. See the [level build guide](../../docs/level-building.md) for prerequisites.

```sh
task build
bash wflevels/walden_pond/build.sh
WF_WALL_CLOCK=2026-06-21T07:35:00@0 wflevels/walden_pond/run.sh -width=960 -height=540
python3 wflevels/walden_pond/verify.py --out /tmp/walden-check
```

Omit the wall-clock override to run in real time. The verification script saves matched frames and logs. It turns off the FPS overlay for pixel comparisons. For hardware profiling leave Show framerate enabled.

| Live option | Effect |
|---|---|
| Smooth wood | At zero Wash select diffuse Phong or face lighting on both arcs. |
| Wash | Raise Watercolor from zero to 25%, then 100%. Positive Wash selects the WCOL versions of both arcs. Return to zero to restore the Smooth wood choice. Both pairs stay resident. |
| Granulation, Edge pigment, Paper tooth | For comparison use 30%, 20%, 0%. Reset uses the defaults in the [shared sheet](../../wfsource/source/oas/watercolor.inc). |
| Shore reflection | Hide the three inverted banks. The lower clock arc and marks remain. |
| Ripples | Toggle animated fragments of the sun path. The colour texture retains quiet water detail. |

## How the dial stays whole

[Blender generator](generate.py) · [Colour maps](maps.py) · [Clock plan](../../docs/plans/2026-12-22-walden-pond.md) · [Material authoring](../../docs/howto/shaders.md#camera-styles-and-watercolor)

The working dimensions use metres, with two engine units per metre for near-plane clearance. The eye is 0.65 m high and 3.35 m back. A slender 8.2 cm sapling follows a smooth semicircle spanning 2.4 m. The generator builds the upper wood as a curved tube and inverts the lower profile through the waterline, with a small lateral ripple. Grain follows the bend. Both profiles use the same source pattern, with a cooler tint below water. Corner normals provide continuous lighting across the UV seam.

For an opaque pond, place each virtual point P on its eye ray at E + s(P − E). A constant positive s preserves perspective. The lower arc uses 0.30, pale marks 0.27, hour wing 0.235, minute wing 0.25 and hub 0.22. Seven upper marks own both endpoints. Five lower marks complete the dial. The short hour wing rotates in front of the long minute wing. Both are seen edge-on. A curved wrist and fine dark tip match the original painting. Their centre lines bend in opposite directions, with the tips exactly on the time axes. The wing meshes use separate feather maps with a shared UV pattern. The shore copies use separate depths behind the dial.

This trick requires a fixed eye. Moving the camera without reprojection will separate the feet from the water. No extra reflection camera, shader or render target is involved. The [moving-view proposal](../../docs/plans/2026-12-22-walden-pond.md#selective-planar-reflections) remains future work.
