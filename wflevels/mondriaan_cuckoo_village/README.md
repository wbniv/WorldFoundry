# Pier Boogie

[Implementation plan](../../docs/plans/2026-12-19-mondriaan-cuckoo-village.md) · [Current lighting gallery](../../docs/diagnostics/mondriaan-2026-12-20/fill/index.html) · [Original desktop gallery](../../docs/diagnostics/mondriaan-2026-12-20/index.html) · [Artwork](textures/PROVENANCE.md)

Choose **Pier Boogie** in 3D Clocks, entry 20 of 21. The saved ID is `mondriaan_cuckoo_village`. The [deployment report](../../docs/diagnostics/mondriaan-2026-12-20/deployment.md) distinguishes the corrected build from the original performance baseline.

Run the standalone from the repository root with a desktop engine built from `5e363709e` or later to include hemisphere fill.

```sh
scripts/in-linux-container.sh scripts/build-wf-game-container.sh
WF_ROTATION_TIMER=1 bash wflevels/mondriaan_cuckoo_village/build.sh
wflevels/mondriaan_cuckoo_village/run.sh
```

For the full parade at noon with all 50 workshops, run

```sh
WF_WALL_CLOCK=2026-12-20T11:59:58@1 wflevels/mondriaan_cuckoo_village/run.sh --property=MondriaanSettings.Houses=50
```

The default uses the local clock and 30 workshops. The live Numerals field selects None (0), Roman (1) or Arabic (2). The four signal keepers return to their bays by second 24. The oystercatcher counts visually, including with Parade off. No sound is included.

## Live lighting

**Hemisphere fill** ranges from 0% (original lighting) to 100% and defaults to 50%. It cools upward surfaces and gives downward surfaces a warmer, darker tint. Select Still and Day to compare the undersides of the piers with the roofs. The prelit dial, sky, and window lights retain their authored colours. [Compare five scenes](../../docs/diagnostics/mondriaan-2026-12-20/fill/index.html) · [Capture commands](../../docs/diagnostics/mondriaan-2026-12-20/fill/README.md)

## Build inputs and verification

The [review layout](../../docs/plans/2026-12-19-mondriaan-cuckoo-village/layout.json) supplies sites, marks, camera keyframes and dial centre. Rebuild it by running layout_data.py from the plan directory after editing the layout. The level build uses the existing clock conventions for Blender export, the Hermite camera, zForth helpers and the engine capture bridge from Midnight Painters.

- layout.py and timeline.py define the route and show. director.py emits the script with time_of_day and day_night. The VM test compares keeper poses, calendar dates, clock jumps and live changes.
- scene.py uses dial_numerals and the layout. generate.py assigns solid palette materials, builds three prelit sky layers with sky_dome and exports the level and actor map. The single sea surface carries twenty independently drawn strokes in one moving mesh.
- The [21-clock release](../../docs/plans/2026-12-20-pier-boogie-zero-textures.md) uses zero scene textures. The original 20-clock APK retained the paint atlas, its three mip levels and the textured sky. The standalone wrapper supplies the RAM allocation. about.py embeds the original daytime concept and its card. The settings schema and actor map supply the Android capabilities file. Pier Boogie occupies slot 20 in the [3D Clocks roster](../clocks-menu.manifest).

```sh
task linux-container -- python3 -m pytest -q tests/test_mondriaan_cuckoo_village.py
scripts/in-linux-container.sh xvfb-run -a -s "-screen 0 1280x720x24" python3 wflevels/mondriaan_cuckoo_village/capture.py /build/pier
```

The generator runs [the shared coplanar face check](../../docs/howto/cuckoo-clock-village/smoke-and-translucency.md#6-coplanar-faces-and-stacked-layers) before exporting the opaque scenery. When it flags a joint, trim the faces to a shared edge or recess one part. Review the tower grid, pier rails and plaza sills from both sides on a moving camera. The static check covers one pose and cannot detect flicker between animation frames.

Mailbox 690 offers inspection views. Use 0 for normal operation, 1 for front, 2 for overhead, 3 for west, and 4 or 5 for frontal numeral comparisons. These views leave the settings intact.
