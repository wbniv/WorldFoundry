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
Residents ranges from zero to five and defaults to five. The collector and
gardener come first, followed by the baker, launderer and lantern keeper.
The keeper carries the light on the dusk round when all five are active.

Each cottage has a window gate. The eight nearest lit doorways ahead of the
camera receive spill light. The ninth distance controls the fade at the cutoff.
This uses camera direction and distance, without testing occlusion by scenery.
The director clears the power of every porch light before selection. It skips
ranking when Cottage spill is off or no visible window is lit. This handles
daylight, empty gardens and live changes without leaving stale light behind.
Count this as cleanup. The fully lit night walk still needs the selection.

Dial markers and Clock surround are independent. The defaults are four lavender
lotuses, eight yellow narcissi and the W23 Four Knots dahlia and peony ring.
The original dashes and wreath remain available. Hour flowers controls the
twelve animated counting flowers. Hour blooms controls decorative meadow plants.

## Fairy textures

[Costumes](costumes.py) draws a shared 512 × 1024 texture from the resident
colors in [layout.py](layout.py). The build packs `silk.tga` on the existing
2048 × 2048 page with three mip levels. Each resident has a row of wing,
skirt, bodice, hair and ornament panels. The lower strip holds faces, skin,
gold and pearl. UVs stay fixed through the six poses, including the cup handoff.

The wing membranes use 56% material opacity. Their painted veins and spots
share that opacity. The raised pearl rims stay solid. Blender flips V in the
preview shader to match the game's top-down texture coordinates. Its transparent
shader mix uses the same opacity as the exported material. Overlapping wings
can look slightly different because the game sorts translucent triangles.

Check Cottage Walk at 09:06:51 and 22:08:51 for the bench close-ups.

## Performance checks on cast1

**Use the moving Cottage Walk route.** The 24 December [night comparison](../../docs/diagnostics/faery-garden-lap-2026-12-22/fixtures.svg)
used the same APK at 800 × 450 with 1080p output on Chromecast HD.
Only **Rendering → Filter lights per draw** changed.

| Presented FPS | Off (default) | On |
|---|---:|---:|
| Complete 292-second lap | 22.53 | 24.10 |
| Slowest five seconds | 19.2 | 19.8 |
| Slowest 15 seconds | 19.93 | 19.93 |
| 170–175 s | 20.0 | 20.0 |
| 225–230 s | 21.4 | 22.8 |
| 255–260 s | 20.2 | 23.2 |

The filter saved GPU work at 170 seconds but the shot still ran at 20 FPS.
At 255 seconds the main thread spent less time waiting for the display swap.
All 292 [desktop image samples](../../docs/diagnostics/faery-garden-lap-2026-12-22/fixture-images.json)
matched, including a replay that switched the setting between every frame.
The [reverse pair](../../docs/plans/2026-12-24-faery-garden-light-filter-validation.md)
ran **on at 23.80 FPS**, then **off at 22.95 FPS**. At 255 seconds it reached
22.8 FPS on and 20.0 FPS off. The worst five seconds tied at 19.8 FPS. Every
lap held at 20 FPS at 170 seconds and 19.93 FPS over the slowest 15 seconds.
Keep filtering off by default.

### Testing the old oak

**Rendering → Split old oak** starts off. The live switch replaces the whole oak with separate branches, roots, and trunk with door. Keep **Split riverbanks** off and **Filter lights per draw** on for the oak comparison. The two geometry switches also work independently.

The exporter checks the original bake first. Both layouts reuse the same origin, triangle positions, winding, materials, texture coordinates and lightmap charts. Blender previews the whole oak. The test adds three actors and 90 KiB to each level binary. Separate meshes can change which surface wins a depth tie, so check the moving pictures whenever the export order changes.

At 800 × 450 on cast1 the whole oak averaged **24.13 FPS** and the split **24.06 FPS**. Both reached **19.8 FPS** at 140–145 seconds. Five of the 292 desktop views changed, so the split remains experimental.

[Cast1 measurements](../../docs/investigations/2026-12-22-faery-garden-lap.md#old-oak) · [Reproduction and image checks](../../docs/diagnostics/faery-garden-lap-2026-12-22/README.md#split-old-oak)

### Testing smaller riverbanks

**Rendering → Split riverbanks** switches between the original Garden mesh and six separately bounded bank sections with one continuous water surface. It starts off. Turn on **Filter lights per draw** in both runs to measure the effect of shorter porch-light lists. The two switches are independent.

The [generator](scene.py) records each triangle's source face as it builds the original river. Bake only that layout. After verifying the bake, the exporter copies the triangles, texture coordinates and baked charts into sections with the same origin. Blender hides the alternate layout for preview. The director selects one layout per update. Each side has three sections, separated at y = −5 m and 14 m. The split adds seven actors and 40 KiB to each level binary while both layouts are available.

[Riverbank plan and cast1 results](../../docs/plans/2026-12-24-faery-garden-riverbanks.md) · [Measurement procedure](../../docs/diagnostics/faery-garden-lap-2026-12-22/README.md#split-riverbanks)

### Earlier comparisons

At 800 × 450 on Chromecast HD,
the slowest five seconds improved from 20.0 to 24.8 FPS. The original
garden averaged 25.63 FPS and the revised garden averaged 28.61 FPS
over the same 292 seconds in daylight. At night the revised garden
dropped to 20.2 FPS at the second bench shot and averaged 24.29 FPS.
On a newer build the [night lighting comparison](../../docs/diagnostics/faery-garden-lap-2026-12-22/visibility.svg)
measured 15.2 FPS at worst with Skip unreachable lights off and 18.2 FPS
with it on. The reverse pair reproduced the gain. [Library replays](../../docs/diagnostics/faery-garden-lap-2026-12-22/repeat.svg)
narrowed the regression to the shader merge. With [textured fairies](../../docs/diagnostics/faery-garden-lap-2026-12-22/bench.mp4)
and light skipping on, the slowest five seconds reached 15.2 FPS and the
night lap averaged 22.11 FPS. A separate wing comparison measured 15.6 FPS
at worst with opaque wings and 15.4 FPS with translucent wings.
The [specialized vertex shader comparison](../../docs/diagnostics/faery-garden-lap-2026-12-22/interpolated.svg)
raised the second bench bottleneck from 15.0 to 20.0 FPS and the full lap
from 21.81 to 22.78 FPS. That pair reached a five-second minimum of 19.8 FPS.
The goal is 30 FPS throughout the lap.
Use Still for fixed-camera comparisons.

The paired cast1 test cut draw calls by 14.8% using reordered cottage
materials. The slowest five seconds went from 20.2 to 20.0 FPS, so the
production assets retain their original order. The [night GPU chart](../../docs/diagnostics/faery-garden-lap-2026-12-22/night-gpu.svg)
shows the scene and bloom peaks at the bench. The [earlier lighting switch tests](../../docs/diagnostics/faery-garden-2026-12-21/cast1-lighting.md)
used a frozen Journey view at 640 × 360.

[Complete lap report](../../docs/investigations/2026-12-22-faery-garden-lap.md) · [Compare the gardens](../../docs/diagnostics/faery-garden-lap-2026-12-22/index.html)

### Repeat the night comparison

Score 22:05:16–22:10:08 on the level clock. The [diagnostic procedure](../../docs/diagnostics/faery-garden-lap-2026-12-22/README.md#per-draw-light-lists)
starts at 22:04:26 to allow 50 seconds for the scene to settle.
Keep the clock advancing from the same start time, Garden seed at 121 and
the FPS counter visible. A lap takes about five minutes. Compare five-second
FPS at the same camera positions, including the bench cutaway, with the
settings panel hidden. Under **Rendering**, Frustum culling and Static batching
are independent live switches. Both default on. **Skip unreachable lights**
also defaults on. When enabled, meshes outside every local light’s range use a
simpler shader. **Specialize vertex lighting** defaults on and selects a
dedicated GL shader for surfaces that use interpolated lighting. Switch it
off to compare the general shader. **Filter lights per draw** is an independent
experiment, disabled by default. It shortens the list of secondary lights for
static geometry while preserving batches and the primary light. See the
[per-draw light test](../../docs/plans/2026-12-24-per-draw-light-selection.md).
Keep cottage spill and bloom on when comparing this setting.

[Moving-camera measurements](../../docs/investigations/2026-12-22-faery-garden-cpu.md) · [Renderer comparisons](../../docs/investigations/2026-12-22-faery-garden-performance.md) · [Chromecast Auto resolution](../../docs/plans/2026-12-22-chromecast-auto-resolution.md)

## Camera trigger

Journey and Cottage Walk cut to the collector and gardener at the bench
during seconds 46–58 of their two-minute trip. Set Residents to at least two
and enable Flight and Daily activities. Still holds the clock.

The amber `BenchArrival` ActBox in [planting.blend](planting.blend) watches
`Faery0` and writes global user mailbox 691. The generator reads its bounds
and trigger fields before replacing the authoring scene. Keep the trigger
in custom Blender layouts. Scripted planting still reads the trigger from
the supplied file. The [wireframe HOWTO](../../docs/howto/blender-volume-colours.md)
shows the shot, field values and planting areas.

After building, run the desktop checks from the repository root.

```sh
python3 wflevels/faery_garden/capture.py /tmp/faery-bench BenchAway Bench45 Bench46 Bench51 Bench56 Bench58 BenchJourney handoff --engine "$PWD/engine/wf_game"
```

`BenchAway` checks that the mailbox is clear. At 09:06:45 and 09:06:58
the collector is present but the tour owns the view. The middle samples
check the camera push. `BenchJourney` covers the pond tour and `handoff`
checks the fixed front override.

## Planting

| Live count | Default | Maximum | Unit | Palette |
|---|---:|---:|---|---|
| Hour blooms | 24 | 96 | Single bloom | Apricot |
| Bellflowers | 24 | 48 | Nine bells per stalk | Berry |
| Bank trios | 72 | 288 | Three flowers | Orchard |
| Water lilies | 9 | 27 | Pad with two flower layers | Apricot |
| Oak clusters | 0 | 130 | Five blossoms | Bluebell |
| River bellflowers | 12 | 14 | Short stalk with nine bells | Bluebell |

Each family has twelve live palettes. Petals use the first material slot.
Changing a palette leaves stems, centres, placement and counts unchanged.

Edit [planting.blend](planting.blend) using the [area placement guide](../../docs/howto/area-placement.md).
Mint wires mark Include areas and vermilion wires mark Exclude areas.
Use the families `banks` and `pond`. Either ActBox class works. The build reads
the Include and Exclude rectangles and circles as passive planting areas.
Only the separate bench sensor exports as an active trigger. Set `FAERY_PLACEMENT=scripted` for the
definitions in [planting.py](planting.py), or supply a Blender file path
accessible to the build.

The shared scatter helper reserves disjoint spaces for all ground and pond
plants, clipped to the banks in layout.py. Each Include gets an equal share of
its family's pool. If an area is too small the build reports the shortfall.
At runtime Garden seed selects the starting site, offset and heading in each
pool. Plant gap limits the offsets for minimum clearances of 10, 25 or 55 cm.
Counts reveal a stable prefix. The oak canopy starts without flowers.
Raising Oak clusters restores blossoms on the crown. They stay fixed
when the ground seed changes. The bridge rails remain bare.

River bellflowers use separate shoreline patches in planting.py. They grow at
48% of the meadow stalk height. The scatter pass reserves all existing plants
first, then checks the bank edges, authored exclusions, bridge approaches and
low camera path. The river patches extend beyond the meadow Include areas.
Set River bellflowers to zero to leave only the original meadow bells.

For desktop review with a locally built player, run

```sh
python3 wflevels/faery_garden/capture.py /tmp/faery day Lit West Oak Falls East noon NightArabic --engine "$PWD/engine/wf_game"
```
