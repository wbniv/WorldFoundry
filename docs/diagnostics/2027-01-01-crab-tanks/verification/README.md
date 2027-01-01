# Crab Tanks · Blender and runtime comparison

The Fiddler is the third crab from the left. Its raised claw clears the rim even at full volume. The paired captures agree on the waterline, claw pose and base position. The [editable Blender scene](CrabTanks.blend) opens at full height. The updated floor now matches the game to within one channel step on average across every measured view.

| Ordinary native scene at rest | Ordinary native scene at full volume |
|---|---|
| [![All eight riders low](row-quiet.png)](row-quiet.png) | [![All eight riders high](row-full.png)](row-full.png) |

## Matched views

Open an image at full size to inspect the claw tip and the strip across the water. Each pair holds the same input in all eight bands. The comparison freezes the gesture phase at zero and disables bubbles and the ripple rotation. The camera moves 1.55 scene units to the right for the oblique views. This deliberately exceeds the ordinary drift and clips part of the far right rim. The two ordinary views above show the shipped framing.

| Input | Blender 5.0.1 · Cycles | World Foundry · desktop |
|---|---|---|
| quiet · front | [![Blender quiet front](blender/fiddler-quiet-front.png)](blender/fiddler-quiet-front.png) | [![Native quiet front](native/fiddler-quiet-front.png)](native/fiddler-quiet-front.png) |
| half · front | [![Blender half front](blender/fiddler-half-front.png)](blender/fiddler-half-front.png) | [![Native half front](native/fiddler-half-front.png)](native/fiddler-half-front.png) |
| full · front | [![Blender full front](blender/fiddler-full-front.png)](blender/fiddler-full-front.png) | [![Native full front](native/fiddler-full-front.png)](native/fiddler-full-front.png) |
| quiet · side | [![Blender quiet side](blender/fiddler-quiet-side.png)](blender/fiddler-quiet-side.png) | [![Native quiet side](native/fiddler-quiet-side.png)](native/fiddler-quiet-side.png) |
| half · side | [![Blender half side](blender/fiddler-half-side.png)](blender/fiddler-half-side.png) | [![Native half side](native/fiddler-half-side.png)](native/fiddler-half-side.png) |
| full · side | [![Blender full side](blender/fiddler-full-side.png)](blender/fiddler-full-side.png) | [![Native full side](native/fiddler-full-side.png)](native/fiddler-full-side.png) |

## Clearance and contact

| Band level | Surface Z | Fiddler highest vertex at phase zero | Clearance below the 4.50 rim |
|---|---:|---:|---:|
| Quiet | 1.20 | 1.52657 | 2.97343 |
| Half | 2.55 | 2.99986 | 1.50014 |
| Full | 3.90 | 4.43875 | 0.06125 |

All dimensions are in scene units. Sampling 32 evenly spaced phases at full volume reduced the minimum clearance to **0.05727**. This measures the evaluated Blender mesh. The [native readings](positions.txt) list the Fiddler root, cap, lip and Point multiplier in that order. The root stayed 0.06652 below the surface. Cap and lip coincided to the printed precision. The fill scaled from the fixed floor pivot. The oblique captures show the side walls meeting the cap at all three heights.

## Floor lighting

| Blender · Points off | Native · Points off | Native · floor reception off |
|---|---|---|
| [![Cycles baseline](blender/spill-off.png)](blender/spill-off.png) | [![Runtime baseline](native/spill-off.png)](native/spill-off.png) | [![Lights active with the receiver disabled](native/receiver-off.png)](native/receiver-off.png) |

Compare these with the full front pair above. All eight pools brighten when the Points are enabled. Disabling the floor’s **Receive local light** flag leaves the emissive strips visible. The bottom 115 rows then match the native Points-off frame pixel for pixel.

### Updated floor preview · 2 January 2027

| Before | Updated Blender | Native target |
|---|---|---|
| [![Diffuse floor](../../../plans/2027-01-02-crab-tanks-floor-lighting/before.png)](../../../plans/2027-01-02-crab-tanks-floor-lighting/before.png) | [![Updated floor](blender/fiddler-full-front.png)](blender/fiddler-full-front.png) | [![Native floor](native/fiddler-full-front.png)](native/fiddler-full-front.png) |

The [original plan and results](../../../plans/2027-01-02-crab-tanks-floor-lighting.md) compare absolute differences per 8-bit channel. The full front floor error dropped from 18.55 to 0.60. The eight patches directly below the sills dropped from 34.96 to 0.76. The [image checks](check.py) require both the aggregate patch score and every floor view to stay below two steps.

Open [CrabTanks.blend](CrabTanks.blend) in Blender 5.0.1 and use Rendered view. Select a Point such as `SpillFiddler` in the Outliner. Move it or edit Power, Color or Custom Distance to adjust the pool. Set Power to zero to remove a pool. Keep Custom Distance enabled and the lights unparented. The scene is a full-height snapshot. Regenerating it replaces local edits in the build directory.

The earlier diffuse material used the vertex paint and collected indirect light from the bright panels. The Floor actor exports its material base colour. The new [node builder](floor_light.py) uses that colour, the authored Ambient actor and eight native Point lights. It follows the [game’s secondary light calculation](../../../../wfsource/source/gfx/glpipeline/backend_modern.cc) with incidence, a soft denominator and a finite cutoff. Power in watts follows the [4π conversion](../../../howto/lighting.md). The material reproduces the game’s square-root display response for this floor under Blender Standard. It does not simulate screen-space bloom, blockers or the highlight shoulder at extreme lamp powers. Only the preview scene changes, after the game assets have been exported.

## Reproduce

Build the [level and debug bridge](../../../../wflevels/crab_tanks/README.md#reproduce-the-checks) first. From the repository root run the following commands.

```sh
d=docs/diagnostics/2027-01-01-crab-tanks/verification
bash "$d/reproduce.sh"
python3 "$d/check.py"
```

The diagnostic bundle, editable scene and new renders stay in `build/ctperf/proof`. The second command checks the archived images and readings with Pillow. It samples the same patch below each sill, checks the receiver control and verifies the waterline tolerances. The ordinary row images come from the level’s original native check.
