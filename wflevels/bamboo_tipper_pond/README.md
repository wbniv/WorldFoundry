# Bamboo Tipper and Pond

The lantern shows the hour and the koi shows the minute. The bamboo tube tips on the minute. The maple grows on the opposite bank, outside the twelve clock stones. [Clock design and controls](../../docs/plans/2026-11-24-bamboo-tipper-pond.md)

**Pond → Japanese maple** hides the whole tree for a direct comparison. Growth continues while it is hidden. The pond draws up to four Garden meshes at once from the [Japanese maple study](../japanese_maple/README.md). The clock keeps its own drifting camera, lighting, water and controls.

- **Growth** starts at 120 seconds with seed 42. Set Initial age to zero to grow from a sapling. Growth speed changes the tree and breeze together. It leaves the time on the clock alone. Seed changes orientation and wind phase, and restarts at the selected age.
- **Tree** starts in Autumn with all layers visible and sway on. **Early leaves** controls the individual pairs, **Tip leaves** controls shoots at twig ends and **Leaf sprays** controls the extra fill. **Leaves** hides all three, as does Winter. **Leaf cards** switches between Square and Trimmed on the same moving tree. [Compare the layers and their geometry](../japanese_maple/README.md#isolate-the-foliage) or [compare six foliage settings by camera position on cast1](../../docs/diagnostics/2026-12-31-maple-foliage/index.html).
- **Time** changes the lighting preview. Dusk and Night also dim the prelit maple. **Display** includes the FPS counter and mipmapping. Mipmapping filters the surface textures, including moss, stones and water. The renderer leaves the cutout foliage alone. [Compare the two views and cast1 frame rates](../../docs/diagnostics/2026-12-31-maple/index.html).

## Floating lantern

Choose **Time → Time of day → Night** and toggle **Pond → Lantern light**. The lantern keeps its place on the clock. Its paper remains readable with the switch off. With the switch on, the [Lamp](../../docs/howto/lighting.md#lamps-in-a-place) travels with the hour marker and lights the ripple crests, nearby stones and water.

[Drag between the two views and inspect the cast1 FPS traces](../../docs/diagnostics/2026-12-31-pond-lantern/index.html). The lit pond averaged 29.29 FPS at 1080p. The slowest five seconds averaged 24.6 FPS at 11–16 seconds, compared with 30.0 FPS in the same window with the lamp off.

| [Night with the lamp off](../../docs/diagnostics/2026-12-31-pond-lantern/off.png) | [Night with the lamp on](../../docs/diagnostics/2026-12-31-pond-lantern/on.png) |
|---|---|
| ![Unlit pond at 18:13:14](../../docs/diagnostics/2026-12-31-pond-lantern/off.png) | ![Warm pool of light and illuminated ripples at 18:13:14](../../docs/diagnostics/2026-12-31-pond-lantern/on.png) |

The switch starts on. **Local** uses Night from 18:00 until 06:00 and the original daylight otherwise. **Dusk** uses 45% power, **Night** full power, and **Dawn** and **Day** turn off the lamp. These previews leave the time and the camera path alone. The desktop captures above use the same frozen clock. Their FPS counters reflect the desktop test environment.

The runtime attaches the source to `FloatingLantern`, 0.35 m above its base, with 3.2 m of reach. The raised ripple edges catch direct light. The pool has no mirror pass or shadow blockers. In Blender, `Lantern preview` is a native Point attached to the same frame. It previews full power with Blender's own falloff. The runtime limits brightness near the paper and controls power by time of day. The local Lamp effect uses the modern GL and GLES renderer. The Apple Metal backend treats a Lamp as directional.

## Build and check

Run from the repository root. Rebuild the runtime after changing the settings schema. The desktop check uses an isolated display and a frozen wall clock to compare the settings in one session. The second check runs across a real minute boundary in the simulated clock.

```sh
bash wflevels/bamboo_tipper_pond/build.sh
scripts/in-linux-container.sh scripts/build-wf-game-container.sh --out /build/bamboo-pond
scripts/in-linux-container.sh xvfb-run -a python3 wflevels/bamboo_tipper_pond/capture_pc.py 10:08:10 maple.png --test-maple
scripts/in-linux-container.sh xvfb-run -a python3 wflevels/bamboo_tipper_pond/rollover_pc.py
```

Set `WF_GAME` inside the container to use a different test executable. Captures go to `build-docker/bamboo-pond-captures/`.
