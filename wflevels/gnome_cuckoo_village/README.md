# Under the Beech

The playable WF Clocks entry is `gnome_cuckoo_village`. The desktop level and the
[design study](../../docs/plans/2026-12-22-gnome-cuckoo-village.html) share
geometry, settings, the Blender exporter and the zForth director.

## Adaptive ground on GL

Two live controls in **Rendering** default to on for Under the Beech.

- **Adaptive winter ground** splits the snow into 16 meshes with a common
  origin. The four 10 × 10 m cells nearest the clock lantern cover much less
  ground than a uniform grid. Turn this off to restore the original single
  winter mesh. Woodland terrain and the separate burrow cutaway are unchanged.
- **Skip unreachable lights** selects the simpler GL program for meshes
  outside all active lamp bounds. Leave this on when comparing ground layouts.
  The separate **Lighting → Cull distant lights** switch checks each pixel
  in the full program.

The [Cast1 comparison](../../docs/investigations/2026-12-22-beech-light-coverage.html#ground)
uses 100 houses in the fixed wide view at 1920 × 1080. For live comparisons,
hold the camera, season, time of day and house count constant.

[The tile builder](winter_ground.py) expects the first four boxes in the
winter layer to be the ground slabs. It preserves the open section in front
of the first house, keeps the clock snow and other decorations in a separate
draw and uses the original mesh transform for all tiles. Keep the same origin
on both sides of each boundary to avoid single-pixel cracks. Mailbox 710
still selects winter. The director gates the original mesh through 790 and
the tiles and snow decorations through 791.

## Build and run

From the repository root with the desktop player built, run

```sh
bash scripts/clocks-levels.sh update gnome_cuckoo_village
bash wflevels/gnome_cuckoo_village/run.sh
```

To inspect the hour show, green door or maximum winter population, try

```sh
WF_WALL_CLOCK=2026-12-22T10:00:00@1 bash wflevels/gnome_cuckoo_village/run.sh
WF_WALL_CLOCK=2026-12-22T22:13:30@0 bash wflevels/gnome_cuckoo_village/run.sh
bash wflevels/gnome_cuckoo_village/run.sh --property=BeechSettings.Houses=100 --property=BeechSettings.Season=2 --property=BeechSettings.Snowfall=3
```

Journey starts at the current local quarter's position. It returns to the
clock at the quarter, plays a solo or procession and visits three of four
districts. At 12 minutes 30 seconds into the quarter the camera moves to the
cutaway, returning to the clock at 14 minutes 30 seconds. Houses 0 suppresses
this visit. Houses 1 keeps just the cutaway. The default is 96.
The last four sites add one home per route. Camera choices 1–3 hold the tree,
underground room or lantern. Choice 4 is the accelerated one-minute Tour.

## Lighting defaults

Reset and first launch use Full scene resolution, 45% bloom intensity and
34% bloom radius. Full uses the native scene size. On Cast1 the 30 FPS goal
applies at 1920 × 1080. Use Auto, Half or Third only for a separate comparison.

Keep these defaults in [BeechSettings](../../wfsource/source/oas/beechsettings.oas).
Blender and Android both inherit them from the generated descriptor. Overriding
them in the level generator alone makes Android show the wrong reset values.

## Authoring

Edit the plan's `geometry.js` for the scene or `layout_data.py` for placement.
After changing either, regenerate the shared sources and compressed input.

```sh
(cd docs/plans/2026-12-22-gnome-cuckoo-village && python3 layout_data.py && python3 build_review.py)
python3 wflevels/gnome_cuckoo_village/bake.py
bash scripts/clocks-levels.sh update gnome_cuckoo_village
```

The input contains the primitive transforms and joint owners. The Blender
build checks their source hashes before export. The container needs no Node
installation. The seven POSE actors use local +Y bone tails and local +Z up.
`rigs.py` maps rigid vertices to parent-first joints. `actor-map.json` records
the order. Cells 1100–1114 hold one complete pose at a time. Cells 1120–1126
return the three birds' and four workers' deformation status, zero on success.
The actor transform drives travel. The carrier's lamp and cap have separate
transforms. The bird counts visually. There is no recorded call.

The current art uses Standard materials, vertex geometry and emissive lighting.
The WATERCOLOR renderer is a separate proposal. Test long runs and camera
clearance on target devices before release.

### Optional mipmapped texture study

Set `WF_BEECH_TEXTURES=1` when running the Blender generator to create six opaque colour maps and UVs for snow, tree bark, cottage timber, doors and roof frost. The generated Textile flags request the mip chain. The normal build keeps the original solid colours. In a textured build, the existing **Mipmapping** setting selects filtering. Turning it off retains the same materials and images.

Use the [scratch build procedure](../../docs/diagnostics/under-the-beech-cast1-2026-12-22/method.md#mipmapped-texture-trial) to compare both states and the original without replacing the shipping assets.
