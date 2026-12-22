# Færy Garden

Build the rotating screensaver and standalone level from the repository root.

```sh
bash wflevels/faery_garden/build.sh
pytest -q tests/test_faery_garden.py tests/test_crabs.py
```

The default build includes the WF Clocks rotation timer. Use `WF_ROTATION_TIMER=0`
only for standalone testing. Rebuild with defaults before packing or committing.

Cottage Walk starts at the oak, tours the west lane, returns past the clock and
waterfall, and visits the east lane. Journey keeps the original pond tour.
Still holds the front view. The moving cameras return to the clock for the
hour and quarter-hour shows. Houses defaults to 12 and ranges from 0 to 16.
Each cottage has a window gate. The eight nearest lit doorways ahead of the
camera receive spill light. The ninth distance controls the fade at the cutoff.
This uses camera direction and distance, without testing occlusion by scenery.

Dial markers and Clock surround are independent. The defaults are four lavender
lotuses, eight yellow narcissi and the W23 Four Knots dahlia and peony ring.
The original dashes and wreath remain available. Hour flowers controls the
twelve animated counting flowers. Hour blooms controls decorative meadow plants.

## Planting

| Live count | Default | Maximum | Unit | Palette |
|---|---:|---:|---|---|
| Hour blooms | 48 | 96 | Single bloom | Apricot |
| Bellflowers | 24 | 48 | Nine bells per stalk | Berry |
| Bank trios | 144 | 288 | Three flowers | Orchard |
| Water lilies | 18 | 27 | Pad with two flower layers | Apricot |
| Oak clusters | 91 | 130 | Five blossoms | Bluebell |
| Bridge roses | 24 | 32 | Single rail bloom | Meadow |

Each family has twelve live palettes. Petals use the first material slot.
Changing a palette leaves stems, centres, placement and counts unchanged.

Edit [planting.blend](planting.blend) using the [area placement guide](../../docs/howto/area-placement.md).
Mint wires mark Include areas and vermilion wires mark Exclude areas.
Use the families `banks` and `pond`. Either ActBox class works. The build reads
the Include and Exclude rectangles and circles, then removes the authoring
scene before exporting the game. Set `FAERY_PLACEMENT=scripted` for the
definitions in [planting.py](planting.py), or supply a Blender file path
accessible to the build.

The shared scatter helper reserves disjoint spaces for all ground and pond
plants, clipped to the banks in layout.py. Each Include gets an equal share of
its family's pool. If an area is too small the build reports the shortfall.
At runtime Garden seed selects the starting site, offset and heading in each
pool. Plant gap limits the offsets for minimum clearances of 10, 25 or 55 cm.
Counts reveal a stable prefix. Oak clusters and roses follow the crown and
rail geometry and stay fixed when the ground seed changes.

For desktop review with a locally built player, run

```sh
python3 wflevels/faery_garden/capture.py /tmp/faery day Lit West Oak Falls East noon NightArabic --engine "$PWD/engine/wf_game"
```
