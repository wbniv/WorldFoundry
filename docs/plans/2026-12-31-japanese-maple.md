# Japanese maple on a measuring grid

**Goal** · Watch one *Acer palmatum* grow from a sapling into a spreading tree in World Foundry. Pause at any point and use the grid to judge how much the trunk, crown and individual shoots have grown.

[Leaf development study](../investigations/2026-12-31-japanese-maple-growth.md) · [Illustrated A3 guide](../reference/japanese-maple-poster/japanese-maple-a3.pdf) · [Planted Tank](2026-10-03-aquatic-plant-clumps-and-poster.md)

## Autumn growth tour

Start with **View → Camera view → Growth tour** and **Tree → Leaf colour → Autumn**. Both are the defaults. Follow the first fork, look down into two clusters of opening leaves, then pull back to see the crown against the rulers. The camera moves with growth age. Pause to examine a branch or change **Initial age** to revisit it.

![Growth tour from above with six numbered camera positions, ages and heights](2026-12-31-japanese-maple/tour.png)

| 1 · Entry | 2 · Low fork at 18 s |
|---|---|
| ![Small shoot at the grid origin](2026-12-31-japanese-maple/tour-entry.jpg) | ![First branching shoots](2026-12-31-japanese-maple/tour-18.jpg) |
| **3 · Back of the crown at 52 s** | **4 · Outer branch at 78 s** |
| ![Foliage seen from behind the tree](2026-12-31-japanese-maple/tour-52.jpg) | ![Red foliage on an outer branch](2026-12-31-japanese-maple/tour-78.jpg) |
| **5 · Above the canopy at 90 s** | **6 · Measuring view at 120 s** |
| ![The crown seen from above](2026-12-31-japanese-maple/tour-90.jpg) | ![Autumn maple framed by rulers](2026-12-31-japanese-maple/tour-120.jpg) |

*Desktop engine captures with seed 42. The diagram samples the [same camera path](../../wflevels/japanese_maple/tour.py) used for the Blender preview and the level script. The engine limits camera speed, so the view takes a moment to settle after a large jump in age.*

Choose **Full tree** for a fixed measuring view, **Orbit** to circle a paused tree or **Follow player** to walk. Selecting **Growth tour** again brings the camera to the current age. Switching views preserves growth and season.

## Fixed camera comparison

![The running level in autumn at 120 simulated seconds](2026-12-31-japanese-maple/autumn.png)

*Engine capture, seed 42. The player stands 1.8 metres tall. The upright ruler is four metres high, and the floor scale runs four metres each way from the centre. The numbers in the mockup below are annotations.*

The fixed comparison below uses summer foliage until the winter preview. The [standalone level](../../wflevels/japanese_maple/README.md) uses two branching structures. Seed selects a specimen, viewing angle and sway phase. Switch **Leaf sprays** off to see the individually modelled leaves. Winter hides both kinds. The season is a manual preview, independent of the growth clock.

| Entry | 30 seconds |
|---|---|
| ![Stem at the origin](2026-12-31-japanese-maple/entry.png) | ![Young forked tree](2026-12-31-japanese-maple/30.png) |
| **60 seconds** | **120 seconds** |
| ![Broadening crown](2026-12-31-japanese-maple/60.png) | ![Summer canopy](2026-12-31-japanese-maple/120.png) |
| **Individual leaves only** | **Winter** |
| ![Leaf pairs and exposed twigs](2026-12-31-japanese-maple/individual.png) | ![Bare winter branches](2026-12-31-japanese-maple/winter.png) |

The [desktop check](../../wflevels/japanese_maple/check.py) paused the clock and set the intermediate ages in the same running build. It checked changes to the speed, seed, foliage, visibility and camera through the property system. It also held and released forward input and reset the player. These captures show geometry and controls. The FPS readings on this virtual display are unsuitable for device performance comparisons.

## Design reference

![Framing mockup with a mature tree, Baseline player and two rulers](2026-12-31-japanese-maple/view.png)

*Framing mockup with the poster illustration at full growth. The measurement labels explain the view. The level draws the tree from geometry.*

## The first view

A bare grid reaches across the floor. At its origin a slender stem already carries a few leaves. The tour starts close to the stem. Switch to **Full tree** to include the player, both rulers and the space the crown will fill. A plain backdrop leaves clear gaps between branches. A movable Baseline player stands to one side for scale. A floor ruler shows spread and an upright ruler shows height. Both start visible. Keep the FPS counter available.

![A single forked tree at entry and at 10, 30, 60 and 120 seconds](2026-12-31-japanese-maple/growth.png)

| Time at normal speed | What to look for |
|---|---|
| Entry | The first shoot meets the grid at the origin. |
| 10 seconds | The leader extends and the first short shoots emerge. |
| 30 seconds | Lateral shoots spread away from the trunk. Leaf pairs open at different times. |
| 60 seconds | The crown has distinct layers. You can still see through it. |
| 120 seconds | A mature tree holds its shape. A light breeze moves the tips. |

These are playback targets for the first build. One grid unit represents a metre **in this level**. Aim for a garden tree about four units high. Check its silhouette from the side as well as the front.

## What to borrow

Use [Baseline’s grid](../../wflevels/baseline/README.md) and [coordinate system](../../wflevels/baseline/docs/coordinates-and-scale.md) in a new standalone level called `japanese_maple`. Keep the floor at Z = 0, one unit between minor lines and ten between major lines. Leave Baseline and its diagnostics intact. Keep the player and walk controls. Centre the floor ruler on the tree. Add a vertical scale with matching ticks, clear of the crown. Omit loose coordinate labels, test models and obstacle fixtures. Do not add soil, pots, sky art or scenery.

Use [Planted Tank’s controls](../../wfsource/source/oas/plantedtanksettings.oas) for growth and replay. Its native generator knows aquatic shoots and water types. The maple can use the existing Blender exporter, shape keys, [mesh deformation](../level-building.md) and a zForth director. The only new native type is an ordinary level settings holder.

## Controls

The [pond](../../wflevels/bamboo_tipper_pond/README.md) shares Growth and Tree but starts at 120 seconds. The measuring scene starts at zero. [Compare the cast1 runs and current defaults](2026-12-31-maple-performance-and-variation.md).

![Mockup of the Growth page in the standard settings form](2026-12-31-japanese-maple/settings.png)

*Form mockup. Growth controls time and variation. Tree controls wood, foliage, colour and sway. View controls the camera and measuring aids.*

| Setting | Default | Behaviour |
|---|---|---|
| Growth speed | 1× | Paused, ¼×, ½×, 1×, 2×, 4× and 8×. Changing rate preserves age. |
| Initial age | 0 seconds | Set the starting point through 120 seconds for repeatable checks. |
| Seed | 42 | Try 43 for a different trunk and branching pattern. Each change restarts growth at the selected age. |
| Sapling end, Branching end, Canopy end | 10, 30, 60 seconds | [Retime the growth tour](../../wflevels/japanese_maple/README.md#retiming-the-tour) while preserving playback age. |
| Shoot density | 100% | Select 75% or 50% to reduce the number of textured Garden shoots. |
| Random seed on entry | Off | Opt into a different variation on entry like Planted Tank. |
| Grid, player, rulers, wood, leaves | On | Switch each layer independently without disturbing the clock. |
| Tree detail | Garden | The pond uses Garden too. The measuring scene also offers Full for inspecting individual leaves and twigs. |
| Early leaves, Tip leaves, Leaf sprays | On | Toggle individual pairs, tip shoots and extra fill independently on Garden. |
| Leaf cards | Square | Choose Trimmed to cut transparent corners from Garden shoots. |
| Sway | On | Keep the base anchored. Pause freezes motion too. |
| Leaf colour | Autumn | Preview spring, summer and autumn on the same tree. Winter exposes the woody silhouette. |
| Camera view | Growth tour | Choose Full tree for measurements, Follow player for walking or Orbit to keep circling. |
| Display and About | Standard | FPS, mipmapping and the level card. |

Use the standard settings form. Hold Space on desktop. Let the director read the exported field indices by name. A camera or visibility change must leave age and seed alone.

## How to grow it

![Four stages of leaf opening above the same point on a twig](2026-12-31-japanese-maple/shoot.png)

*Follow the dot at the base of the stalk. It moves with the parent twig. Blade widths are measured flat. The foreshortened blades show how folds hide some of that width.*

1. **Build the skeleton.** Start with an asymmetric trunk and a small number of low forks. Sweep tapered rings along curved branches. Each child starts on its parent. Distribute terminal twigs in flattened groups with open space between them. See the [crown algorithm notes](../reference/japanese-maple-poster/README.md).
2. **Give each shoot a birth time.** Evaluate the position of a child from its parent at the same age. At every sampled pose, collapse unopened shoots onto their attachment and grow the distal portion last. Blend between adjacent poses using the existing morph path. Keep wood and foliage synchronized, including during wind.
3. **Keep the same lobes.** Put opposing pairs on young shoots. The [leaf study](../investigations/2026-12-31-japanese-maple-growth.md) follows a seven-lobed example through flat widths of 7, 21, 42 and 70 mm. Open the blade around its veins and extend the stalk from its fixed node. Use a spread of final widths within 50–100 mm. New leaves drive later canopy growth once older ones reach full size.
4. **Bound the work.** Generate a finite set of mesh groups offline. Reuse the same topology and blend weights during playback. Split groups before exporter or renderer limits. Start with a small set of repeatable variations. Reserve arbitrary new branch topology, full seasonal shedding and airborne leaves for later work.

## Delivery checks

- [x] Register the maple settings holder at the end of the object registry. Verify the generated schema, defaults and header tests.
- [x] Generate the standalone Blender scene, pack the level locally and run it in the desktop engine. Check the empty grid by hiding wood, foliage, player and rulers. Check both rulers against the grid. Walk, release, turn and reset the player.
- [x] Compare entry, early, middle and mature views with the same seed. Verify a stable base, continuous forks, visible leaf expansion and a clear frame around the crown.
- [x] Exercise pause, resume, seed changes, first and last ages, live layer toggles, seasonal preview and camera changes. Save desktop evidence with the settings used.
- [ ] Before making performance claims, show FPS over the same moving orbit. Record seed, settings and windows. Compare full runs and the slowest repeatable stretch with each feature switched independently.

### If the first build falls short

Inspect the shape interpolation before changing any renderer. Increase the number of shoot groups or spend a pose on the interval with the most visible sliding. If arbitrary trees at runtime become necessary, first document the measured limits of the baked poses and discuss any proposed engine change separately.
