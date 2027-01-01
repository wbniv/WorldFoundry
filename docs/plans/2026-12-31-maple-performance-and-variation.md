# Japanese maple performance and variation

**Aim for 30 FPS through the entire pond drift.** On cast1, Bamboo Tipper and Pond holds about 30 FPS for most of the minute and rises to about 40 near the tipper. The standalone growth tour spends much of the canopy pass at 20 FPS. These baseline runs predate the [sky and bamboo update](../diagnostics/2026-12-31-pond-sky/README.md).

![Cast1 FPS by second with mipmapping enabled. The pond stays near 30 except for a faster stretch. The growing tree drops to about 20 FPS from approximately 48 to 106 seconds.](2026-12-31-maple-performance-and-variation/traces.png)

*The shaded spans mark camera positions to replay. The two plots cover different durations. [Explore the measured traces and texture comparison](../diagnostics/2026-12-31-maple/index.html) or [read the test notes](../diagnostics/2026-12-31-maple/README.md).*

**Keep mipmapping on.** With matching camera positions the pond averaged 32.13 FPS on and 32.14 off. Both had a low of 29.9 FPS over five seconds. We get smoother distant surfaces at essentially the same measured speed. The [renderer](../../wfsource/source/gfx/glpipeline/backend_modern.cc) applies this filtering to the opaque pond textures and the study's grid. Leaf cutouts follow a separate path.

| [Bamboo Tipper and Pond](../../wflevels/bamboo_tipper_pond/README.md) | [Japanese maple study](../../wflevels/japanese_maple/README.md) |
|---|---|
| ![Autumn maple on the bank opposite the bamboo tipper](../diagnostics/2026-12-31-maple/bamboo_tipper_pond-1.png) | ![Close view of the textured shoots and autumn crown over the grid](../diagnostics/2026-12-31-maple/japanese_maple-1.png) |
| Keep the lantern, koi, stones and bamboo readable throughout the drift. | Keep the outline of each shoot clear as the camera passes through the crown. |

*Desktop reference frames with mipmapping on. The counters in these images belong to the desktop runs. All performance figures here come from cast1.*

## Status · 2 January 2027

The pond uses the Garden maple and shares the study’s Growth and Tree controls. The [four-season comparison](../diagnostics/2027-01-02-pond-maple/seasons.jpg) shows the mature tree. The [desktop check](../../wflevels/bamboo_tipper_pond/check_maple.py) verified that it keeps growing while hidden and that changing its age leaves both clock hands in place.

- **Keep the wood joined.** In the [cast1 wind comparison](../investigations/2026-12-31-mature-maple.html), the lowest five seconds measured 29.9 FPS with sway and 29.8 FPS without it. The split below remains a design sketch.
- **Keep Square cards and all three foliage layers.** The [foliage comparison](../investigations/2026-12-31-maple-foliage.html) found the same 29.9 FPS low with Square and Trimmed. Both levels now expose **Early leaves**, **Tip leaves**, **Leaf sprays** and **Leaf cards**.
- **Next experiment.** Compare fewer shoots at the same crown size on the moving pond route. Check for gaps against the sky. Branching variants and adjustable stage times remain proposals.

## Baseline measurements

The earlier 145 s growth tours averaged **9.16 FPS with Full** and **25.61 with Garden**. Garden cut the active tree from 55,370 vertices in 34 actors to 7,001 in four. It retains the twisting stem, eight roots and early leaf pairs. It uses tapered faces for the finest twigs and textured cards for outer shoots. Full remains available for inspection in the study. The pond loads Garden only.

Those ordinary runs preceded the mip images. Their lowest five seconds were 9.0 and 19.8 FPS respectively. The ordinary pond run averaged **31.78 FPS over 135 s**, with a low of **29.8**. The growth script caps each simulation step, so two ordinary runs can reach a fork at different wall times. Use the synchronized passes above for matching camera positions.

Keep the current defaults through the experiments. The pond starts mature at 120 s, with Slow drift, autumn leaves, sprays, sway, seed 42 and growth speed 1×. Pausing growth also stops the breeze. The study starts at age zero with the Growth tour, player, grid and rulers. A gentler breeze is a candidate to preview after the cost tests.

## 1 · Original wind experiment and proposed split

The [director](../../wflevels/japanese_maple/director.py) sends the same five growth weights and one wind weight to every visible tree mesh. At 120 s only the wind weight keeps moving under steady lighting. Roots, trunk, boughs and twigs all belong to `GardenWood`. A small change at a twig can therefore cause the whole wood mesh to be evaluated, its face normals recomputed and its primitives refreshed.

The [morph deformer](../../wfsource/source/renderassets/mesh_deformer.cc) already skips that work when **all** inputs match the previous frame. Test whether we can use this shortcut before proposing a new cache.

![Proposed split with fixed joints between the mature lower trunk and moving limbs. The settings mockup shows Crown only and a gentle strength.](2026-12-31-maple-performance-and-variation/wind.png)

*Proposed controls. Sway already exists. Wind motion changes which parts move. Sway strength changes the excursion. Keep strength at its current value when comparing motion modes.*

| Test in the same running build | What it answers |
|---|---|
| **Pond → Japanese maple** on / off | How much does the entire tree cost along the bank? Leave the clock, water, ripples, lighting and camera alone. |
| **Tree → Sway** on / off at 120 s | Is the cost of moving the tree visible in the slow stretches or in frame spikes? Repeat with Leaves off to isolate moving wood. |
| **Wood layout** joined / split, both with whole-tree wind | What does one extra actor cost? Require the same projected silhouette, wind and lighting. |
| **Wind motion** Whole tree / Crown only, both split | Does holding the lower wind input at zero recover more than the split costs? Compare the winner to the original joined tree too. |

The first two tests showed no repeatable benefit from disabling sway. Revisit the split only if a new profile implicates the wood. If the moving wood matters, implement the split in [tree.py](../../wflevels/japanese_maple/tree.py) and [maple_mesh.py](../../wflevels/japanese_maple/maple_mesh.py).

- Put roots and lower stem in one group. Keep flexible boughs and fine twigs together. Match positions and wind offsets at both copies of each joint in all six growth poses. For Crown only, start wind displacement at zero at the joint and increase it smoothly toward the tips. Give each leaf base the displacement of its twig.
- Preserve growth on both sides of the joint. At maturity the lower group should receive identical inputs on consecutive frames while light is steady. A seek, seed change, new lighting or return from hiding must show the correct pose immediately. Keep the wind phase continuous while switching modes.
- Compare the join from both sides in Winter, then with autumn foliage at both extremes of sway. Reject cracks, floating leaves, shading seams and a visible snap at maturity. Keep the simpler joined tree if the added group cancels the saving.

## 2 · Reduce work where the camera sees it

Run each comparison independently. Add one live setting per new experiment through the [shared settings](../../wfsource/source/oas/maple.inc) or the relevant level's View page. Keep test-only layouts out of the normal clock package.

| Priority and live control | First experiment | Evidence to keep the change |
|---|---|---|
| **Leaf sprays** and **Leaf cards** | Toggle the extra fill layer while keeping the tip cards visible. If that helps, trim empty card margins with matching UVs. Test thinning overlapping interior sprays separately with **Spray density**. | Faster passes at 50–55 s and 76–81 s. Check the outer silhouette, gaps, leaf size and shimmer in motion. Turning sprays off alone cannot distinguish pixel cost from vertex cost. |
| **Tree detail** · Garden / Distant / Auto | For larger gardens, try a lighter distant crown before duplicating Full. Measure projected crown height along the route. Switch down below a small size and back up above a larger one to avoid flicker. Keep manual levels for direct comparison. | A repeatable gain at distance with no visible jump. Match trunk, anchors, age, tint and breeze. Skip hidden meshes and report the extra packed and resident memory. Keep Garden if the pond never crosses a useful threshold. |
| **Growth groups** · All / As needed | During early growth, skip grouped shoots only while every face is collapsed. Derive the first visible interval from adjacent poses, since interpolation can reveal a twig before its nominal birth time. Restore the right groups after a backward seek. | Faster early tour with no missing first leaves or sudden branch arrivals. Drop the grouping if extra actors slow the mature pond. |

Use camera data already available to the level for automatic detail. If the active view cannot supply the needed information, test forced detail levels first. Describe the missing camera input and obtain approval before changing engine code.

## 3 · Grow genuinely different trees

Today **Seed** chooses one of 256 orientations and wind phases, then restarts at Initial age. [The generator](../../wflevels/japanese_maple/tree.py) always uses 42. To tell a new tree from a rotated copy, compare bare forks from the same angle with wind off.

1. **Build two specimens first.** Keep 42 as the reference. Generate a second branching pattern offline from a recorded seed. Use reproducible random sequences for structure, foliage and shading so changing a leaf tint cannot move a fork. Compare two builds of each seed and check the geometry and attachment points.
2. **Offer a live Specimen selector.** Pack only the prepared choices that fit the memory budget. Keep the existing Seed behaviour explicit. Changing Specimen keeps age, season and camera position. Each specimen needs matching vertex order across its own six poses, plus corresponding branch anchors across detail levels. Different specimens can have different forks.
3. **Expose form before fine adjustments.** Start with Gnarled and Spreading, then try Upright and Weeping. Give the generator controls for bend, taper, flare, first fork height, crown spread, asymmetry, density and leaf size. Preview them in Blender and check the entire pond drift for roots in water or branches covering clock markers. Avoid packing every combination.

This first version selects prepared trees. Arbitrary new branching at runtime would require a separate design and memory measurements. See the [trunk studies and dimensions](2026-12-31-japanese-maple-trunk.md) and the [interactive timing and form sketch](../reference/japanese-maple-poster/timing.html). The sketch reshapes one set of forks.

## 4 · Let the player set the pace

Keep the six authored poses. Expose the first three stage endpoints as live seconds and derive the durations between them. Require `0 < T_SHOOTS < T_BRANCHES < T_CROWN < 90 < 120` and constrain each slider to leave at least one second for its neighbours.

| Stage | Start | Shoots | Branches | Crown | Thickening | Mature |
|---|---:|---:|---:|---:|---:|---:|
| Current age in seconds | 0 | 10 | 30 | 60 | 90 | 120 |
| Example late crown | 0 | 10 | 30 | 75 | 90 | 120 |

The proposed zForth below uses the poster's names. A ramp goes from zero to one between its endpoints. At age 45 s the branch pose contributes half with the current timing and two thirds with the late crown.

```forth
: stage-ramp over - swap m-ramp ;
T_SHOOTS @ T_BRANCHES @ stage-ramp
T_BRANCHES @ T_CROWN @ stage-ramp -
BRANCH_WEIGHT write-mailbox
```

Compute all weights from the same schedule. Use the corresponding authored age for [tour framing](../../wflevels/japanese_maple/tour.py) and shoot visibility. Keep the pond clock and its camera independent. Test pause, seek, replay and changes at each endpoint. Verify that pose contributions including the mature remainder sum to one.

Keep manual **Leaf colour** and instant Winter. Later, test an optional **Season cycle** with gradual colour changes across the crown. Try **Leaf fall** separately with a bounded group of falling sprays. Measure the busiest autumn transition before increasing the count.

## How to decide what ships

1. **Check the geometry and settings.** Extend [the mesh checks](../../wflevels/japanese_maple/check_garden.py) for the split and intermediates. Exercise the [pond integration](../../wflevels/bamboo_tipper_pond/check_maple.py), [live controls](../../wflevels/bamboo_tipper_pond/capture_pc.py) and [minute rollover](../../wflevels/bamboo_tipper_pond/rollover_pc.py). Compare Blender and runtime at matching poses. Use stills to judge shape and joins.
2. **Replay the same motion.** Adapt the [diagnostic replay](../diagnostics/2026-12-31-maple/replay.py) to hold mipmapping on and switch only the feature under test. Read it back. Show FPS, use seed 42, 1×, autumn and the same four-second wind phase. Repeat the 10:08 clock minute with Slow drift and the 120 s tour from zero. Use wall time to match camera positions.
3. **Measure on cast1.** Freeze a release APK for each scene and use the [coordinator](../device-coordinator.md). Start with the earlier three-second warmup, no recording and a 248 s sample. Compare 240 aligned seconds, excluding two seconds on each side of switches from paired results only. Repeat in reverse order. Keep each job's settings, timestamps and full run, including switches. Reject samples with gaps.
4. **Report FPS over time.** Show the full mean, lowest rolling five seconds, individual laps and paired windows. Revisit pond seconds **10–15** and **37–42**, and tour ages **50–55** and **76–81**. Find any new slow stretches. Report the location and frequency of spikes as well as the worst frame. Both earlier matched runs peaked at **3,375 scanlines**, normalized from presentation intervals at 59.94 Hz with 1,125 scanlines per refresh. Physical scanout was not measured.
5. **Decide on repeatable results.** Protect the pond's roughly 30 FPS floor and improve the tour's 20 FPS stretches toward 30. Require gains larger than repeat-to-repeat variation in the affected windows or fewer spikes, with no new recurring slowdown or visible defect. If results are tied, prefer fewer actors and less memory. Recheck the winner with ordinary scripts and the real minute rollover.

Use the joined tree with all layers enabled as the reference for the next density comparison. New engine work needs a separate proposal and explicit approval.
