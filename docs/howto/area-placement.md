# How to distribute models inside an area

**To edit Crabs, open [placement.blend](../../wflevels/crabs/placement.blend), save your changes, rebuild and select Runtime.** The build reads Blender by default. The game starts in **Authored**, which displays a previously exported arrangement. Switch to **Runtime** to see the effect of moving a volume.

In **Wireframe → Color → Object**, mint outlines mark Include areas and
vermilion outlines mark Exclude areas in both Crabs and [Færy Garden](../../wflevels/faery_garden/planting.blend).
The build reads `placement_operation` on either ActBox class. After changing
that property, [refresh the wire colours](blender-volume-colours.md#set-up-a-new-scene)
before saving. These editor colours are independent of the in-game scatter preview.

## Choose an authoring workflow

| Goal | Source to edit | When homes are chosen |
|---|---|---|
| Move Crabs areas by eye | [Blender ActBox volumes](../../wflevels/crabs/placement.blend) | The director samples the exported bounds in Runtime mode. |
| Generate the same kinds of areas from code | [Scripted patch definitions](../../wflevels/crabs/placement.py) with `CRABS_PLACEMENT=scripted` | The same director samples the scripted bounds in Runtime mode. |
| Bake hand-reviewed arrangements, including irregular polygons | [Python scatter helper](../../wflevels/scatter.py) and the level generator | At export. Crabs uses these sites for Authored and Pooled. |

Each build selects one source for runtime bounds. The three exported layouts are available with either source. A seed reproduces an arrangement only with the same sampler, bounds, footprints and gap.

## Edit the shoreline in Blender

![Crabs from above with three placement rectangles, a circular rock exclusion, a rectangular path exclusion and all 24 accepted group footprints](crabs-placement.svg)

This map uses the five volumes in the saved Blender scene and the homes returned by the exported director. The disks cover whole groups at their home positions. Moving crabs can walk beyond those disks.

1. Open the Blender file above. Leave the locked shoreline reference in place. Select a wireframe volume under **Shells**, **Mud** or **Forest** in the Outliner.
2. For a first edit, select **Shells · Include · Rectangle**, press **G**, **X**, enter **0.25** and confirm. This moves the shell area 25 cm east. Use **Save As** inside `wflevels/crabs/` to try an alternate layout.
3. Under **Object Properties → Custom Properties**, check the three values below. Duplicate a tagged volume with **Shift+D** to add an area. Change the properties on the duplicate. Renaming or moving it between collections leaves its role unchanged.
4. Rebuild from the repository root. For the example below, save your copy as `shore-test.blend`.

```sh
CRABS_PLACEMENT="$PWD/wflevels/crabs/shore-test.blend" task crabs
```

5. Hold **A / OK** to open Crab Settings. Under **Placement**, choose **Runtime**, **Fixed**, **Seed 1**, **Minimum gap 6 cm**. Under **Shoreline**, enable **Scatter preview**. Close settings to see the yellow inclusion and red exclusion boundaries in Wide view.
6. With the supplied starting layout, that edit moves all 14 shell pairs east by 25 cm. The burrows and red crab homes stay still. Compare homes at the same animation time. Return to the saved source with `task crabs` and select Runtime again.

| Custom property | Exact values | Meaning |
|---|---|---|
| `placement_family` | `shells`, `mud`, `forest` | Which groups use this area. Each family needs an Include. |
| `placement_operation` | `Include`, `Exclude` | A group must fit completely inside one Include and clear every Exclude in its family. |
| `placement_shape` | `Rectangle`, `Circle` | Either shape works for either operation. A circle needs equal world X and Y dimensions. |

The Crabs exporter accepts meshes carrying the **ActBox** or **ActBoxOR** schema. The three custom properties belong to this level. Its generator reads the tagged meshes before building the game scene. They contribute bounds and preview geometry only. Ordinary activation boxes in other scenes retain their trigger behaviour.

Keep the volume crossing **Z = 0** and inside the room. The exporter rounds the world centre and half extents to centimetres, including object and parent transforms. Rectangles stay aligned to world X and Y. Rotating a box changes its enclosing bounds. A circle takes its radius from half the width. Use exclusions to protect paths and rocks. Leave space between families because the Crabs sampler checks neighbours within each family independently.

## Test without editing the Blender file

```sh
CRABS_PLACEMENT=scripted task crabs
task test-crabs
python3 wflevels/crabs/check.py --placement runtime
python3 wflevels/crabs/check.py --placement pooled
```

The source override applies to that command. `task test-crabs` rebuilds the default Blender layout. The two subsequent checks use that packed level. In the [scripted source](../../wflevels/crabs/placement.py), rectangle values are centre X, centre Y, **half** width and **half** depth in centimetres. Circle values are centre X, centre Y and radius. For example, `(510, 124, 290, 72)` describes a 5.80 × 1.44 m rectangle centred at (5.10, 1.24) m.

### Playback choices

| Placement | Homes and scenery | Useful comparison |
|---|---|---|
| Authored · default | Layout 1, 2 or 3 with combined decorations | Original scene |
| Pooled | Same three layouts with individual actors | Cost of splitting the decoration mesh |
| Runtime | Fresh positions from the chosen bounds | Seed, gap and population behaviour |

In Pooled and Runtime, lower the population and restore it. Existing homes stay put. Under Runtime, change the seed or gap with preview enabled to resample now. During playback the director holds the current homes until re-entry. Runtime preview draws boundaries. The exported guides also show accepted and rejected samples.

For a shortfall, inspect director mailboxes 285 (requested seed), 288 (active mode), 289–291 (accepted capacities) and 492–494 (attempts). Read the triples in shell, mud, forest order. The director tries up to 64 candidates per tick and 1,500 per family. Check spacing, available area and the footprint before increasing the budget.

### Reuse in another level

Use [the Crabs exporter](../../wflevels/crabs/generate.py) as a worked example. Define the families, pool capacities, footprint radii and actor bindings for the new level. Read tagged volumes before generating actors, feed the same bounds to preview and placement, and register the Blender file and scripts as build dependencies. Keep the camera safe when a family is empty. [The Crabs level guide](../../wflevels/crabs/README.md#placement) covers the controls and profiler.

## Offline polygon placement

Use [the Python helper](../../wflevels/scatter.py) to generate fixed layouts. Supply the boundary, reserved space and a seed. The helper returns centre points and headings. Your level decides which mesh to use at each point and how it attaches to the ground.

![A seeded planting patch with accepted footprints, headings, rejected samples and a reserved rock](area-placement.svg)

The circles are the actual footprints returned for the example below. The red crosses show a sample of unsuccessful attempts. The right-hand strip is reserved by the support check.

### 1 · Make a patch and run the test

Run this from the repository root with Python 3. The helper uses the standard library. Coordinates are in metres in a common local plane.

```sh
PYTHONPATH=wflevels python3 - <<'PY'
from math import dist
from scatter import contains, scatter

patch = [(0, 0), (9, 0.5), (10, 4), (6, 5.5), (1, 5)]
holes = [(3, 2.5, 0.85)]
radius, gap = 0.45, 0.25

def supported(x, y, radius):
    return x + radius <= 8.4

def sample(n):
    return scatter("west-bank.bells", 1, patch, n, radius, gap,
                   holes=holes, support=supported, attempts=1500)

sites, rejected = sample(12)
print(f"{len(sites)} of 12 placed, {len(rejected)} rejected examples")
assert len(sites) == 12
assert sample(12) == (sites, rejected)
assert sample(6)[0] == sites[:6]
for i, site in enumerate(sites):
    p = site.x, site.y
    assert contains(patch, *p, radius) and supported(*p, radius)
    assert all(dist(p, (x, y)) >= radius + r for x, y, r in holes)
    assert all(dist(p, (s.x, s.y)) >= 2 * radius + gap for s in sites[:i])
    print(i, round(site.x, 3), round(site.y, 3), round(site.heading, 3))
PY
```

The sample requests 12 sites. A successful run prints 12 rows. The assertions check the boundary, reserved space, spacing, repeatability and what happens when the count is reduced.

### 2 · Choose inputs

| Input | How to choose it |
|---|---|
| `patch` | A stable name for the random stream, such as `west-bank.bells`. Use a distinct name for each area and family. |
| `seed` | The layout number. The helper seeds a local Python random generator from `f"{seed}:{patch}"`. Keep the name and seed fixed to reproduce a layout. |
| `poly` | A simple boundary of at least three ordered XY pairs. The last edge closes automatically. Concave boundaries work. Avoid self-intersections and zero-area outlines. |
| `count` | Requested number of groups. Each accepted point represents a whole group, such as one stem and its nine bells. |
| `radius` | Radius of a circle centred on the placement pivot that covers the whole group at maximum scale, including sway. Offset pivots need extra clearance. |
| `gap` | Minimum free space between two accepted footprints in this call. Defaults to zero. |
| `holes` | Reusable sequence of reserved circles as `(x, y, radius)`. Include the desired extra margin in each radius. |
| `support` | Optional deterministic function of `(x, y, radius)`. Return true only where the whole footprint is safe. Use it for wet or dry ground, slope, ledge width or a protected route. |
| `attempts` | Total candidate budget per call, default 1,500. Use a nonnegative integer. |

The helper samples XY uniformly in the polygon’s bounding box. It checks the polygon interior and distance to every edge, then holes, existing sites and support. An accepted site has a random heading in radians from 0 to one full turn. Assign Z, orientation, scale and colour in the generator. For an arch or tilted bank, sample in a local plane and check support again after projecting onto the surface.

### 3 · Keep groups apart

Two accepted centres in the same call are at least `2 * radius + gap` apart. At the polygon edge the centre needs only `radius` of clearance. A hole excludes centres closer than `radius + hole_radius`. The gap does not automatically extend to holes, patch edges or other calls.

To plant smaller flowers among the stems above, continue the Python example before its closing `PY` line.

```python
reserved = holes + [(s.x, s.y, radius + gap) for s in sites]
buds, misses = scatter("west-bank.buds", 1, patch, 20, 0.18, gap,
                       holes=reserved, support=supported)
print(f"{len(buds)} of 20 buds fit")
```

Place large or critical groups first. Carry their circles across overlapping areas as well. Add any extra margin around the rock separately. To keep different layouts comparable, isolate random choices for model selection, palette and animation from the placement stream.

### 4 · Expose the choices in the level

- **Layout** selects a saved seed. Generate the site lists offline. Use the existing actor and visibility mechanisms for the selected layout.
- **Count** selects a prefix of the accepted sites. Reserve maximum footprints for the other families first if changing one count should leave the rest still.
- **Scatter preview** displays the boundary, holes, accepted sites, headings and a sample of misses. Default this diagnostic overlay off.
- **Spacing** can select additional precomputed layouts. Changing spacing changes the accepted sequence. Keep this separate from the count slider.

For the exported layouts, see [Crabs shoreline patches](../../wflevels/crabs/shore.py), [the three exported layouts](../../wflevels/crabs/generate.py), [settings](../../wfsource/source/oas/crabsettings.oas) and [interactive placement study](../plans/2026-12-21-crabs/scatter.html). Crabs uses separate geometry for the visible dressing and the diagnostic guide. Its director selects the matching set.

The [Færy Garden proposal](../plans/2026-12-21-faery-garden-review/index.html#scatter) adds independent flower counts and three gap choices. [Its generator](../plans/2026-12-21-faery-garden-review/planting.py) feeds the same helper. Keep fixed hour positions outside random placement.

### 5 · Verify and diagnose

| Symptom | Check |
|---|---|
| Fewer sites than requested | Compare `len(sites)` with `count`. Show the shortfall. A finite sampling budget can miss a valid solution. Try a roomier polygon or a larger attempt budget and retest all seeds. |
| Exactly 20 misses | The helper stores at most 20 rejected XY samples. This is a diagnostic sample. It cannot tell you the rejection rate. |
| A flower clips a rock or path | Measure radius from the real pivot. Include the largest scale, bending and animation, and test the full support disk. |
| A new patch moves an old one | Check for changed names, boundaries, seed, exclusions or impure support functions. Keep critical groups first. |
| An actor is hidden or disappears | Check the layout selection, visibility mailbox, model origin, world Z and room bounds. The placement helper only chooses planar points. |

Verify the lowest and highest counts, every seed, the empty result, animated clearances and a real camera pass. For a performance comparison, hold seed, camera and all other settings constant and record FPS over matching windows.
