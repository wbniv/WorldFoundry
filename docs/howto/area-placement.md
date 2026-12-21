# How to distribute models inside an area

Use [the area placement helper](../../wflevels/scatter.py) to place a group of models on a polygonal patch. The level generator supplies the boundary, reserved space and a seed. The helper returns centre points and headings. Your level decides which mesh to use at each point and how it attaches to the ground.

![A seeded planting patch with accepted footprints, headings, rejected samples and a reserved rock](area-placement.svg)

The circles are the actual footprints returned for the example below. The red crosses show a sample of unsuccessful attempts. The right-hand strip is reserved by the support check.

## 1 · Make a patch and run the test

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

## 2 · Choose inputs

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

## 3 · Keep groups apart

Two accepted centres in the same call are at least `2 * radius + gap` apart. At the polygon edge the centre needs only `radius` of clearance. A hole excludes centres closer than `radius + hole_radius`. The gap does not automatically extend to holes, patch edges or other calls.

To plant smaller flowers among the stems above, continue the Python example before its closing `PY` line.

```python
reserved = holes + [(s.x, s.y, radius + gap) for s in sites]
buds, misses = scatter("west-bank.buds", 1, patch, 20, 0.18, gap,
                       holes=reserved, support=supported)
print(f"{len(buds)} of 20 buds fit")
```

Place large or critical groups first. Carry their circles across overlapping areas as well. Add any extra margin around the rock separately. To keep different layouts comparable, isolate random choices for model selection, palette and animation from the placement stream.

## 4 · Expose the choices in the level

- **Layout** selects a saved seed. Generate the site lists offline. Use the existing actor and visibility mechanisms for the selected layout.
- **Count** selects a prefix of the accepted sites. Reserve maximum footprints for the other families first if changing one count should leave the rest still.
- **Scatter preview** displays the boundary, holes, accepted sites, headings and a sample of misses. Default this diagnostic overlay off.
- **Spacing** can select additional precomputed layouts. Changing spacing changes the accepted sequence. Keep this separate from the count slider.

For the live example, see [Crabs shoreline patches](../../wflevels/crabs/shore.py), [the three exported layouts](../../wflevels/crabs/generate.py), [settings](../../wfsource/source/oas/crabsettings.oas) and [interactive placement study](../plans/2026-12-21-crabs/scatter.html). Crabs uses separate geometry for the visible dressing and the diagnostic guide. Its director selects the matching set.

The [Færy Garden proposal](../plans/2026-12-21-faery-garden-review/index.html#scatter) adds independent flower counts and three gap choices. [Its generator](../plans/2026-12-21-faery-garden-review/planting.py) feeds the same helper. Keep fixed hour positions outside random placement.

## 5 · Verify and diagnose

| Symptom | Check |
|---|---|
| Fewer sites than requested | Compare `len(sites)` with `count`. Show the shortfall. A finite sampling budget can miss a valid solution. Try a roomier polygon or a larger attempt budget and retest all seeds. |
| Exactly 20 misses | The helper stores at most 20 rejected XY samples. This is a diagnostic sample. It cannot tell you the rejection rate. |
| A flower clips a rock or path | Measure radius from the real pivot. Include the largest scale, bending and animation, and test the full support disk. |
| A new patch moves an old one | Check for changed names, boundaries, seed, exclusions or impure support functions. Keep critical groups first. |
| An actor is hidden or disappears | Check the layout selection, visibility mailbox, model origin, world Z and room bounds. The placement helper only chooses planar points. |

Verify the lowest and highest counts, every seed, the empty result, animated clearances and a real camera pass. For a performance comparison, hold seed, camera and all other settings constant and record FPS over matching windows.
