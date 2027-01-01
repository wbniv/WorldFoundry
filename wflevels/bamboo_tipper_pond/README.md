# Bamboo Tipper and Pond

The lantern shows the hour and the koi shows the minute. The bamboo tube tips on the minute. The maple grows on the opposite bank, outside the twelve clock stones. [Clock design and controls](../../docs/plans/2026-11-24-bamboo-tipper-pond.md)

**Pond → Japanese maple** hides the whole tree for a direct comparison. Growth continues while it is hidden. The pond draws up to four Garden meshes at once from the [Japanese maple study](../japanese_maple/README.md). The clock keeps its own drifting camera, lighting, water and controls.

- **Growth** starts at 120 seconds with seed 42. Set Initial age to zero to grow from a sapling. Growth speed changes the tree and breeze together. It leaves the time on the clock alone. Try seeds 42 and 43 to change the trunk, branches, orientation and wind phase. Seed restarts growth at the selected age. [Adjust the three stage endpoints](../japanese_maple/README.md#retiming-the-tour) to change the growth rhythm.
- **Tree** starts in Autumn with all layers visible and sway on. **Early leaves** controls the individual pairs, **Tip leaves** controls shoots at twig ends and **Leaf sprays** controls the extra fill. **Leaves** hides all three, as does Winter. **Shoot density** keeps 100%, 75% or 50% of each textured layer. [Compare the three densities on cast1](../../docs/diagnostics/2027-01-02-maple-density/README.md). **Leaf cards** switches between Square and Trimmed on the same moving tree. [Compare the layers and their geometry](../japanese_maple/README.md#isolate-the-foliage) or [compare six foliage settings by camera position on cast1](../../docs/diagnostics/2026-12-31-maple-foliage/index.html).
- **Time** changes the lighting preview. Dusk and Night also dim the prelit maple. **Display** includes the FPS counter and mipmapping. Mipmapping filters the surface textures, including moss, stones and water. The renderer leaves the cutout foliage alone. [Compare the two views and cast1 frame rates](../../docs/diagnostics/2026-12-31-maple/index.html).

## Compare seasons at the pond

Pause **Growth speed** and set **Initial age** to 120. Switch **Tree → Leaf colour** to compare the same crown in each season. Winter exposes the branching above the lantern.

![Spring and summer above autumn and winter, with the maple on the left bank](../../docs/diagnostics/2027-01-02-pond-maple/seasons.jpg)

These desktop captures use seed 42 and a clock frozen at 10:08:10. The FPS counters reflect the desktop test environment. The live check also advances the hidden tree, pauses it and shows it again at the same age. It checks that the lantern and koi still mark the same time.

## Garden controls

[Compare the garden views, noon alignment and moving-camera FPS traces](../../docs/diagnostics/2026-12-31-pond-sky/index.html).

| Pond setting | Default | Effect |
|---|---|---|
| Sky dome | On | Surrounds the camera with misty ridges. The raised bank and shrubs stay rooted as the camera moves. Off restores the flat backdrop and square lawn. |
| Rim lantern | On | Marks twelve on the dry bank. Its panes glow at dusk and night. Off brings back the brass sun on the inner stone. |
| Bamboo clusters | 5 | Adds whole groups on alternating banks, from 0 to 8. Zero clears the bank. |
| Stalks per cluster | 3 | Adds 1–6 stalks per group. Changing density preserves the other stalks. |
| Bamboo row | Off | Overrides both counts with the original 15-stalk row for comparison. The working tipper is independent. |

| [Tipper approach](../../docs/diagnostics/2026-12-31-pond-sky/tipper.jpg) | [Night](../../docs/diagnostics/2026-12-31-pond-sky/night.jpg) |
|---|---|
| ![Hills behind the bamboo and the rim lantern](../../docs/diagnostics/2026-12-31-pond-sky/tipper.jpg) | ![Amber glass above the plain twelve stone](../../docs/diagnostics/2026-12-31-pond-sky/night.jpg) |

The normal build uses device time. The diagnostic APK freezes the displayed hour and minute at 18:13 and keeps the seconds running so each pass has the same hands, tipper motion and light.

The fixed planting seed is 42. [Planting](planting.py) uses the shared scatter helper for the centres and again for shoots. [Landscape](landscape.py) concentrates latitude bands and texture detail near the horizon. Each look uses one 960-triangle mesh matte. The 1024 × 1024 permanent page includes three 1024 × 256 panoramas. The standalone level with its About card grew from 7.0 to 12.7 MiB.

Blender saves the daylight preview with optional actors hidden. Enabling them and updating the view layer before export refreshes their world matrices. Keeping them disabled during export can leave their translations at the origin. The export test checks the glass against the pedestal and verifies all 48 roots.

## Embankment

The original bank followed the square moss tiles. The revised bank samples 80 evenly spaced angles, with separate curves for the foot and crest. The crest varies from 11.5 to 14.4 m from the pond centre. All 48 bamboo positions stay on flat ground. The earlier FPS traces above cover the original bank.

![Original bank on the left and revised bank on the right, from overhead and beside the tipper](../../docs/diagnostics/2026-12-31-pond-sky/bank.jpg)

Left to right, the original and revised levels at 10:08:11. The top row uses a diagnostic camera 29 m above the pond. The bottom row uses the Slow camera’s 30-second pose.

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
