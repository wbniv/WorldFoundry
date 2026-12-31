# Bamboo Tipper and Pond

The lantern shows the hour and the koi shows the minute. The bamboo tube tips on the minute. The maple grows on the opposite bank, outside the twelve clock stones. [Clock design and controls](../../docs/plans/2026-11-24-bamboo-tipper-pond.md)

**Pond → Japanese maple** hides the whole tree for a direct comparison. Growth continues while it is hidden. The pond draws up to four Garden meshes at once from the [Japanese maple study](../japanese_maple/README.md). The clock keeps its own drifting camera, lighting, water and controls.

- **Growth** starts at 120 seconds with seed 42. Set Initial age to zero to grow from a sapling. Growth speed changes the tree and breeze together. It leaves the time on the clock alone. Seed changes orientation and wind phase, and restarts at the selected age.
- **Tree** starts in Autumn with all layers visible and sway on. **Early leaves** controls the individual pairs, **Tip leaves** controls shoots at twig ends and **Leaf sprays** controls the extra fill. **Leaves** hides all three, as does Winter. **Leaf cards** switches between Square and Trimmed on the same moving tree. [Compare the layers and their geometry](../japanese_maple/README.md#isolate-the-foliage) or [compare six foliage settings by camera position on cast1](../../docs/diagnostics/2026-12-31-maple-foliage/index.html).
- **Time** changes the lighting preview. Dusk and Night also dim the prelit maple. **Display** includes the FPS counter and mipmapping. Mipmapping filters the surface textures, including moss, stones and water. The renderer leaves the cutout foliage alone. [Compare the two views and cast1 frame rates](../../docs/diagnostics/2026-12-31-maple/index.html).

## Build and check

Run from the repository root. Rebuild the runtime after changing the settings schema. The desktop check uses an isolated display and a frozen wall clock to compare the settings in one session. The second check runs across a real minute boundary in the simulated clock.

```sh
bash wflevels/bamboo_tipper_pond/build.sh
scripts/in-linux-container.sh scripts/build-wf-game-container.sh --out /build/bamboo-pond
scripts/in-linux-container.sh xvfb-run -a python3 wflevels/bamboo_tipper_pond/capture_pc.py 10:08:10 maple.png --test-maple
scripts/in-linux-container.sh xvfb-run -a python3 wflevels/bamboo_tipper_pond/rollover_pc.py
```

Set `WF_GAME` inside the container to use a different test executable. Captures go to `build-docker/bamboo-pond-captures/`.
