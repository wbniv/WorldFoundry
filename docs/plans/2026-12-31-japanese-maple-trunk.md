# Japanese maple trunk and growth controls

**Keep the new low fork and broad, twisting base as the default.** Add a **Tree form** selector first so a player can compare the silhouette at the same age. Pair it with controls for growth rhythm, stopping age and replay. Give artists precise control of bend, flare and taper when building the shapes.

[Autumn camera tour](2026-12-31-japanese-maple.md) · [Leaf development](../investigations/2026-12-31-japanese-maple-growth.md) · [Level controls](../../wflevels/japanese_maple/README.md)

## What changed in the level

| Previous trunk | New trunk |
|---|---|
| ![Previous front view with a straight base and angular fork](2026-12-31-japanese-maple-trunk/old-trunk-front.png) | ![New front view with a wide flare and a low sweeping fork](2026-12-31-japanese-maple-trunk/new-trunk-front.png) |
| **Side** | **Side** |
| ![Former straight stem in profile](2026-12-31-japanese-maple-trunk/old-trunk-side.png) | ![Curving profile of the new lower stem](2026-12-31-japanese-maple-trunk/new-trunk-side.png) |
| **Rear quarter** | **Rear quarter** |
| ![Straight root spokes from the rear](2026-12-31-japanese-maple-trunk/old-trunk-rear.png) | ![Thickening around the fork and spreading roots](2026-12-31-japanese-maple-trunk/new-trunk-rear.png) |
| **Autumn** | **Autumn** |
| ![Original autumn tree on the measuring grid](2026-12-31-japanese-maple-trunk/old-120.png) | ![New silhouette under the autumn crown](2026-12-31-japanese-maple-trunk/new-120.png) |

*Matched desktop engine captures at seed 42 and 120 seconds. The first three pairs use Winter to expose the wood. Both runs used the same close-up camera positions. The last pair shows the normal end of the growth tour. These stills are for judging shape.*

The first large bough now leaves the stem at **0.99 m**, down from **1.38 m**. The trunk leans one way, sweeps across the centre of the tree and turns back in depth. Eight unequal roots emerge from the flare, bend sideways and disappear below the grid. The lower branches rise in an arch, keeping the outer crown near its previous height.

The [trunk generator](../../wflevels/japanese_maple/trunk.py) interpolates 17 points into 65 rings of 18 vertices. A moving local frame carries the ridges through each bend. The first ring sits just under the grid. The [branch generator](../../wflevels/japanese_maple/tree.py) attaches shoots at the moving centre of each selected ring. Two sections of each of the three low boughs share an edge loop. The boughs and roots still overlap the main stem at their bases, so a close view can reveal a change in shading there.

### Growth measurements

These are measurements of this authored tree. Age is simulation time. Width is the X extent of the lowest trunk ring in local coordinates, excluding the projecting roots. The leader reaches its final height before the base finishes thickening. The upper shoots extend above the leader.

| Age | Leader height | Base width |
|---:|---:|---:|
| 0 s | 0.435 m | 0.046 m |
| 10 s | 1.17 m | 0.175 m |
| 30 s | 2.64 m | 0.320 m |
| 60 s | 3.75 m | 0.497 m |
| 90 s | 3.75 m | 0.655 m |
| 120 s | 3.75 m | 0.809 m |

## Why this shape

- **Silhouette.** The [Arnold Arboretum’s photographs](https://arboretum.harvard.edu/stories/twisted-trees-in-the-arboretum/) include a twisting Japanese maple. [UF/IFAS describes ‘Dissectum’](https://ask.ifas.ufl.edu/publication/ST026/pdf) as a low, spreading form with substantial grey stems. Use that specimen type for visual direction. [Japanese maples vary widely in habit](https://ask.ifas.ufl.edu/publication/FP009), and this garden tree keeps one main trunk.
- **Forks.** [Iowa State Extension](https://yardandgarden.extension.iastate.edu/faq/where-should-pruning-cut-be-made-when-removing-branch) distinguishes a swollen branch collar from the ridge where bark meets. Build up the shoulder locally and let it taper into the limb. Keep the effect strongest on the lower boughs.
- **Root flare.** [Bonsai Tonight’s Japanese maple examples](https://bonsaitonight.com/2016/08/09/what-to-look-for-in-surface-roots/) show how the surface roots contribute to the initial taper. Borrow that visual connection. The model dimensions above are artistic choices for a garden tree.
- **Surface.** [Bloomenthal’s *Modeling the Mighty Maple*](https://www.bloomenthal.com/JBloom/pdf/SIG85-ModelingMightyMaple.pdf) describes sweeping cross-sections over curved axes. Here Catmull–Rom interpolation keeps the centres on the specified attachment points. The noncircular rings give the twist a silhouette from several sides.
- **Future thickness model.** [Pałubicki and colleagues, section 4.5](https://algorithmicbotany.org/papers/selforg.sig2009.small.pdf#page=6), accumulate branch diameters from the tips toward the trunk. Try this when changing branch density. For two children use `d_parent^n = d_1^n + d_2^n`, with `n` between 2 and 3. Compare against the current hand-shaped taper, retaining the flare as a separate adjustment.

## Proposed level settings

![Settings mockup separating playback from generated tree form](2026-12-31-japanese-maple-trunk/settings.png)

*Design mockup. The settings below are proposals. The level already exposes growth speed, starting age, seed, seasonal foliage, visibility, sway and camera mode. The [live growth controls](../../wflevels/japanese_maple/README.md#retiming-the-tour) now include three stage endpoints. Try seeds 42 and 43 for different trunks and branches.*

### First choices for the player

| Control | Proposed range and default | Behaviour |
|---|---|---|
| **Tree form** | Upright · **Gnarled** · Spreading | Swap prepared trunks at the current age. Keep the outer attachment positions identical in the first set. Preview in Winter with the camera fixed. |
| **Growth rhythm** | **Steady** · Early flush · Late flush | Redistribute time between the same poses. Drive wood, foliage and camera with one age. Use the current age as the starting point when switching. |
| **Stop at age** | 0–120 s, **120 s** | Hold an interesting stage automatically. Lowering the limit below the current age seeks back to it. Raising it resumes growth unless paused. |
| **Repeat growth** | **Off** · On | Hold for five seconds at the stopping age, then replay from Initial age with the same seed. Hold still when the start equals or exceeds the limit. |
| **Sway strength** | 0–100%, **100%** | Scale the existing wind pose. Keep the Sway checkbox as the master switch. |
| **Sway period** | 2–10 s, **4 s** | Change the time for a cycle without jumping its phase. Preserve the current behaviour when paused. |

Start with a single **Tree form** choice in the level. The individual shape controls below belong in the generator until their effects can be combined reliably. A change to fork height moves everything attached above that junction.

### Shape controls for generating presets

| Parameter | First trial range | What to compare |
|---|---|---|
| Trunk bend | 0–125%, default 100% | Scale horizontal offsets between fixed connections. Check the view from the side for a flat profile. |
| First fork height | 0.75–1.50 m, default 0.99 m | Move the junction and recompute the two low boughs. Check that their tips still meet the intended crown. |
| Root flare | 75–125%, default 100% | Change the base radius and fade the effect up the first half metre. |
| Root spread | 75–125%, default 100% | Change reach separately from base width. Keep each end below the surface and clear of ruler ticks. |
| Trunk taper | 80–120% of the current radius profile | Keep the tip slender and check for pinching inside sharp bends. Test the branch diameter model above. |
| Crown spread | 80–120%, default 100% | Scale lateral reach while leaving metre marks, player and blade sizes unchanged. Check the camera and bounds. |
| Branch density | 3–5 shoots per small fork, default 5 | Regenerate twigs and attached foliage together. Measure geometry and frame rate along the same route. |
| Leaf opening time | 16–48 s, default 32 s | Vary the expansion interval on each pair. Keep stalks on the same nodes and mature blade width independent of duration. |

## Implementation order

1. **Expose timing first.** Add live fields through [MapleSettings](../../wfsource/source/oas/maplesettings.oas) and read them in the [director](../../wflevels/japanese_maple/director.py). Pause, seek and change rhythm at 18, 52 and 90 seconds. Confirm that returning to the tour shows the same branch.
2. **Build the first form switch.** Export alternate trunk meshes using the same branch attachment points at every sampled age. Vary intermediate bends, taper and roots. Use one visibility mailbox per form and deform only the selected form. Keep Wood as the master switch. Compare the angular profile, the ground contact and the cost of packaging the extra geometry.
3. **Move the fork only with its dependants.** To change the fork height or crown architecture, generate matching wood, leaf and spray positions together. Where necessary, author a matching camera path. Offer each complete set as a preset, with the current form selected by default.
4. **Check the limits.** The existing [morph path](../level-building.md) supports six targets per mesh. Five encode the earlier ages and the sixth carries wind. A free bend slider would need another source of deformation or a revised allocation. Measure the quality of fewer age samples before spending a slot. Any new engine capability requires a separate proposal.
5. **Verify in motion.** Record seed, form, season, playback rate and camera. Compare FPS over the full route and the slowest repeatable stretch. Repeat the same moving route with sprays and sway switched separately. Use fixed shots to inspect the fork and roots.

## Reproduce the comparison

Run [the Blender geometry check](../../wflevels/japanese_maple/check_trunk.py) to measure width and verify root contact, attachment order and branch continuity. Run [the desktop check](../../wflevels/japanese_maple/check.py) with the same settings for each level file. Its optional `MAPLE_LEVEL` and `MAPLE_OUT` variables select the binary and output directory inside the container.

```sh
blender --background --factory-startup --python-exit-code 1 --python wflevels/japanese_maple/check_trunk.py
bash wflevels/japanese_maple/build.sh
scripts/in-linux-container.sh xvfb-run -a -s '-screen 0 1600x900x24' python3 wflevels/japanese_maple/check.py
```

The comparison uses the autumn tour from `b5a856b36` and the revised trunk from `5ac9e7366`. The desktop test drives the settings through the property interface. The form pictured above is a mockup of future controls.
