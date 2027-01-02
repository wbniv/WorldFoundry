# Japanese maple · Grow the trunk and branches at runtime

**Shared mesh proposal · 2 January 2027** · [Japanese Maple](../../wflevels/japanese_maple/README.md) · [Bamboo Tipper and Pond](../../wflevels/bamboo_tipper_pond/README.md) · [Current A3 poster](../reference/japanese-maple-poster/japanese-maple-a3.pdf)

**Generate one tree when the player chooses a seed.** Grow it from the same rooted skeleton at every age. A player who finds a good tree in the measuring scene should be able to take its seed and settings to the pond and recognise the low fork, the sweep of the leader and the gaps in the crown.

![Current winter views of the two prepared trees, seeds 42 and 43](../diagnostics/2027-01-02-maple-density/forks.jpg)

*Current desktop captures. The tour turns with the tree. Today the seed selects one of two baked forms and one of 256 orientation and wind phases. For the new comparison, lock the camera and heading so only the shape changes.*

## What happens to frame rate?

**Aim to keep the pond near 30 FPS along the banks and 36–39 FPS near the tipper.** That is what the prepared tree did on cast1. With the same geometry, materials, draw count and screen coverage, I expect similar performance once generation finishes. The main new risk is a visible pause on entry or a seed change. A wider or denser crown can also slow every frame. **Runtime generation has no device measurements yet.**

![Cast1 frame rates for the prepared maple across the moving pond route, followed by the entire run](../diagnostics/2027-01-02-maple-density/fps.png)

*Measured with prepared meshes. The traces overlap along both banks. The brief rise is the tipper approach. [See the six-lap run, camera settings and screenshots](../diagnostics/2027-01-02-maple-density/README.md).*

| Workload | Measured reference | Prediction and what to verify |
|---|---|---|
| Mature pond, 100% shoots | 30.80 FPS matched mean, 29.9 FPS lowest paired five seconds | Reuse the skeleton, indices and pose buffers. Confirm zero generation calls and zero mesh allocations during an unedited lap. Wind still displaces vertices. |
| Same pond, 75% shoots | 30.76 FPS, same low. Long frames fell from 42 to 24 over two matched laps. | Keep 100% by default. Offer 75% for fewer spikes. Check generated crowns for gaps and repeat the measurement across seeds. |
| Standalone Garden tour | [Earlier 145-second run](../diagnostics/2026-12-31-maple/README.md) averaged 25.61 FPS, falling to 19.8 over five seconds. | Expect close canopy views to remain expensive. Compare overlapping leaf coverage, visible triangles and draw calls at the same camera poses. |
| Entry, reseed or form edit | Prepared trees already exist when selected. | Skeleton construction, pose generation and first upload move onto the device. Record time to the first complete tree, peak allocation and the worst frame through the swap. Smaller bundles could offset some load time. |
| Repeated slider changes | No equivalent structural edits today. | Keep a single pending recipe. Build only the latest value after input settles. Continue drawing the old tree, advance its clock and publish at the current age. Cancel obsolete work before upload. |

### Bound the cost before tuning

- **Start at Garden scale.** Seed 42 currently has 11 main boughs × 4 segments × 2 lateral forks × 5 terminal twigs = 440 twigs. Each carries one tip and one fill card. At 100% that gives 880 cards, 7,001 active vertices and four visible tree actors. Use these counts as the first comparison budget. For other seeds, distribute the same maximum among uneven branches. Log requested and actual counts when a limit applies.
- **Skip unnecessary sorting.** The [offline shoot selection](../../wflevels/japanese_maple/tree.py) checks 120 directions and then compares each card centre with every other centre. Two layers of 440 cards take 387,200 distance checks in the second step alone. At 100% keep all cards and skip ordering. Compute the order once on demand for a reduced density, reuse it across card shapes and discard it when the skeleton changes. Doubling the count would quadruple this step.
- **Size the peak.** A straightforward cache of six XYZ poses and a wind vector at 32 bits per component takes 84 bytes per vertex. At 7,001 vertices that is about 0.56 MiB for Garden, or 1.12 MiB during a two-tree swap. The 55,370-vertex reference Full tree would take 4.44 MiB for these arrays alone. Add active vertices, material data, indices, staging and render primitives separately. The [pond](../../wflevels/bamboo_tipper_pond/bamboo_tipper_pond-standalone.iff.txt) and [study](../../wflevels/japanese_maple/japanese_maple-standalone.iff.txt) reserve 24,000,000 and 41,000,000 room bytes respectively. These pools already serve the scene. Measure actual free space and the separate heap used by generation.
- **Protect frame delivery.** At 59.94 Hz and 1,125 scanlines per refresh, a two-refresh frame costs 2,250 normalized scanlines. A third refresh takes it to 3,375 and a sustained run at that cadence delivers about 20 FPS. These are normalized equivalents, not measured physical scanout. FPS alone cannot tell us how much work fits before the next presentation. Measure construction, upload and swap separately. If a rebuild misses a refresh, first spread construction across frames and retest the final upload independently.

## Which controls belong in level settings?

Add **Tree form** to the [shared maple settings](../../wfsource/source/oas/maple.inc) so a recipe transfers between scenes. Start with three sliders. These give a visible change even in Winter while keeping the number of branches constant. The [trunk study](2026-12-31-japanese-maple-trunk.md) supplies the first trial ranges. Validate the extremes against the bank, player, rulers and camera before shipping them.

| First release | Default | Proposed range and step | What changes |
|---|---:|---|---|
| First fork height | 99 cm | 75–150 cm, 1 cm | Move the first large junction and both low limbs along the stem. Keep the root fixed. |
| Trunk bend | 100% | 0–125%, 5% | Scale the side-to-side and depth offsets above the flare. Zero gives a straight leader. |
| Crown spread | 100% | 80–120%, 5% | Change lateral reach while holding leaf size constant. A bigger screen footprint can increase rendering cost even at the same vertex count. |

Use integer fields with units in the labels. Values in percent scale the seed’s recipe. **Reset form** restores the defaults for the current seed. Preserve age, camera mode and season during edits. Show the effective seed and allow a player to reuse it. Keep **Random seed on entry** as an entry option. In the comparison build, make the new controls available when **Tree source → Generated** is selected.

| Second pass, each tested independently | Default | Proposed choices | Cost and reason |
|---|---:|---|---|
| Root flare | 100% | 75–125%, 5% | Broaden the stem base without lengthening roots. Rebuild the lower rings. |
| Root spread | 100% | 75–125%, 5% | Change root reach independently. Check dry support and intersections. |
| Branch angle | 0° | −20° to +20°, 5° | Tilt boughs down or up relative to the seeded angle. Check clearance and overlap. |
| Crown asymmetry | 100% | 0–150%, 10% | Scale the seeded difference between the long and short sides while retaining the same maximum reach. |
| Twigs per fork | Auto | Auto, 3, 4, 5 | Auto follows the seed. With 88 forks the fixed choices produce 264, 352 or 440 twigs. This changes wood and foliage together. |
| Sway strength | 100% | 25–150%, 25% | Scale the existing wind weight without rebuilding the tree. The existing Sway switch turns motion off. Check maximum displacement at joints. |

**Keep the existing Growth and Tree controls.** Sapling end, Branching end and Canopy end already retime growth. Shoot density selects a fraction of the cards on existing twigs. For example, four twigs per fork on 88 forks gives 704 cards across both layers. Selecting 75% leaves 528 cards and all 352 twigs. Keep branch count, taper, internode length, bud survival and recursion limits in the generator until there is a distinct, useful visual effect for each.

**Comparison build only.** Add live **Tree source** (Prepared / Generated) and **Heading** (From seed / Fixed) controls. Show a read-only overlay with the effective seed, node count, active vertices, card count, draw calls, generation count, peak bytes and FPS. Use the existing visibility, leaf, sway and detail switches. If testing alternative update strategies, give each an independent live switch. Keep pool sizes and work scheduling out of the player’s form.

## What the player sees

Keep the pond at 120 seconds in Autumn. Keep the study at zero with its player, rulers and Growth tour. Start with the existing seed 42 and use its low fork as the reference. Bake no extra tree for each new seed.

```text
 GROWTH                     TREE FORM                     TREE
 Seed             42        First fork        99 cm       Wood             On
 Random on entry  Off       Trunk bend        100 %       Leaves           On
 Initial age      0 s       Root flare        100 %       Shoot density   100 %
 Growth speed      1×       Branch angle      +0°         Leaf cards    Square
 Sapling end     10 s       Twigs per fork    Auto        Leaf colour   Autumn
 Branching end   30 s       Crown spread      100 %       Sway             On
 Canopy end      60 s       Asymmetry         100 %
```

*Settings sketch. Growth and Tree already exist. Tree form is proposed. The sketch includes the second-pass controls. Start with fork height, bend and spread. Auto uses the seeded value.*

| Change | Work to do | State to keep |
|---|---|---|
| Enter or change Seed | Generate a fresh skeleton using both seed bytes. Random entry samples once and exposes the effective seed for replay. | Start at Initial age, as today. Keep season and view. |
| Edit Tree form | Combine slider edits and build the latest shape. Show the complete previous tree until the replacement is ready. | Keep current age, heading, wind phase and camera mode. |
| Change detail or shoot density | Derive geometry or a smaller card set from the same attachment points. | Keep every fork, the current pose and the pond clock. |
| Pause, seek or retime growth | Evaluate the six poses at the new authored age. | Keep the skeleton and the current seed. Retiming does not reset playback age. |
| Change season, lighting or visibility | Update tint and visible layers. Skip hidden geometry work. | The hidden tree still ages. Winter reveals bare branches. |

## Build a tree once

![A single skeleton feeds both materials. Playback drives the pose independently of generation.](2027-01-02-runtime-japanese-maple/build.svg)

```text
 seed + form settings
         │
         ├── roots and stem ── ordered sockets ── boughs ── forks ── twigs
         │                         │                                 │
         │                         └── six growth poses ──────────────┤
         │                                                           ├── early pairs
         └── independent leaf variations ────────────────────────────┴── shoots
                                      │
                           validated local geometry
                                      │
                    Garden in both levels · Full in the study
                                      │
 playback age ── stage times ── pose age ── blend + wind ── visible tree
                                   └────── study camera
 wall clock ────────────────────────────── pond camera, tipper, lantern and koi
```

1. **Make the seed reproducible.** Specify an integer generator, byte order, rounding and a version for the recipe. Derive separate streams for the trunk, each branch by its parent path, blade shape, shading and wind. Never use the current eight-bit orientation value as the structural seed. Changing leaf density must leave the bare tree unchanged. Test 0, 42, 43, 298 and 65535, plus two seeds that collide under the old phase calculation.
2. **Shape the leader.** Start from the [existing sweep](../../wflevels/japanese_maple/trunk.py). Keep the base fixed, perturb smooth bends above the flare, taper the leader and thicken old forks. Preserve the eight surface roots. Use a transported cross-section frame so bark ridges follow the bend. Keep seed 42 as an explicit reference recipe with the familiar trunk. Compare its measured profile before accepting the port.
3. **Grow branches from sockets.** Give each node a stable ID, parent, attachment fraction, local direction, length, radius and birth age. Use paired lateral buds, vary which bud extends, and bias the main limbs outwards into flattened layers. Vary the number of surviving forks as well as their direction. Bound depth, node count, reach and minimum radius. Stop at a terminal shoot if a candidate exceeds the budget. Record the rejection reason.
4. **Keep joints closed.** Sample the same graph at authored ages 0, 10, 30, 60, 90 and 120. An unborn branch collapses onto its moving socket. Reuse the parent endpoint for the child base in all poses and apply matching wind offsets at the joint. Keep vertex order fixed within a generated tree. Different seeds may change topology.
5. **Attach foliage last.** Retain individual early pairs and separate tip and fill layers. Reuse the [current silhouette selection](../../wflevels/japanese_maple/tree.py) at 100%, 75% and 50% of each generated set. Round consistently for odd counts. Keep the same shoot IDs for Square and Trimmed. Full and Garden share the same skeleton.
6. **Fit both scenes.** Generate in tree-local metres. Check the common allowed envelope across the growth poses and maximum wind. Apply the pond placement only after generation. If a candidate exceeds the safe envelope, shorten or reject that branch deterministically in both scenes. Keep roots on the bank and the clock markers, lamp, koi and tipper readable. Track actual bounds for the study’s close-ups.

## One interface for generated meshes

**Recommendation · start with two producers.** Use the maple and Planted Tank to define the smallest shared operation. A level supplies indexed triangles to a group of material-bearing actors. The engine validates and publishes the group, keeps its storage alive and releases it when the scene ends. Each level decides how to grow or animate its vertices.

![Maple and Planted Tank share mesh publication. Authored animation reaches the same actors through the existing deformer.](2027-01-02-runtime-japanese-maple/shared.svg)

### What changes if the engine stays as it is?

Blender can bake either generator’s output into the level. Players can switch among packaged specimens and retime the poses. Every additional stored form costs package and room space. The [portable maple generator](../../wflevels/japanese_maple/runtime_tree.h) can also run in the isolated [native probe](../../tests/maple_runtime_probe.cc). Neither route currently connects a new maple seed to a live render actor. A generated version trades stored variants for construction time, temporary storage and a publication step. Compare identical baked and live meshes before attributing an FPS difference to the interface.

### The proposed boundary

| Owner | Responsibility |
|---|---|
| Level code | Own the recipe, seed, simulation, clocks and per-instance cache. Implement a provider in level code. Register only providers packaged for the build through a generated list of factories. No level names, botanical settings or growth policies in the renderer. |
| [Forth bindings](../../engine/stubs/scripting_zforth.cc) | Offer generic group creation, actor binding, update and status. A level-local handle selects a provider instance. Bind stable part slots to authored actors. Pass an explicit table of named settings and mailbox inputs. Return ready, pending or error. Reject unknown providers, stale handles and duplicate actor ownership. |
| [Render actor](../../wfsource/source/renderassets/rendacto.cc) | Accept a group of local-space parts. Each active part supplies position, UV, colour, triangle indices, conservative bounds and an authored material carrier. Keep transforms, visibility and lighting on the actor. Keep native pointers out of scripts. |
| [Geometry binding](../../wfsource/source/gfx/rendobj3.cc) | Reuse SetRuntimeGeometry for changed connectivity. Preflight all parts before binding. Require 1–31,999 vertices and faces per active part, finite attributes, indices in range and material slot zero. Reject partial empties. A completely empty slot explicitly clears the previous binding. Check cutout, double-sidedness, tint and mipmapping on GL and GLES. |

**Update rules.** A new connectivity revision replaces affected parts together. A vertex revision updates positions, bounds and changed attributes without rebuilding indices. An unchanged revision does no mesh work. Appearance and visibility changes alone stay on the actor. Providers decide which inputs invalidate which revisions. The engine never needs to interpret a seed, a growth stage or a species. A hidden part must catch up before it reappears.

**Lifetime.** Keep one owner per scene instance. The provider fills bounded staging storage and hands ownership of complete buffers to the group. Keep the previous set until all readers release it. A failed or superseded replacement leaves the active group intact. On first-load failure the level chooses a fallback. Invalidate pending work and handles on teardown. Exercise two instances, cancellation, reverse seeks, repeated scene entry and rejected edits. Check that an error in the final part cannot publish the first part.

### Which levels should change?

| Level | Migration and acceptance test |
|---|---|
| Japanese Maple and Bamboo Tipper and Pond | Share one Garden provider and the existing maple settings. Keep six poses, anchored wind, stage remapping and density selection in the provider. A seed change replaces four parts together. A time scrub changes vertices only. Compare forks, sockets, colours and camera framing against a Blender preview using the same recipe. |
| Planted Tank in Aquarium Tanks | Adapt [plant growth](../../wfsource/source/game/plant_growth.h) to the same group API. Keep the eight spatial slots, birth filtering, staggered updates and sway. Compare freshwater and marine runs with the [existing harness](../../tests/plant_runtime_harness.cc). Replay seed changes, reset and reverse time. Ensure an empty cell removes prior geometry. After parity, migrate the Forth callers and remove plant-specific registration and actor binding in the same change. |
| Lava Lamp, Crab Tanks and Crab Choir | Keep authored morphs and poses on [the existing deformer](../../wfsource/source/renderassets/mesh_deformer.h). Their connectivity stays fixed. Regression-test the same weights, water heights and crab positions. Share settings conventions and diagnostics where useful. Avoid an extra mesh upload or a second deformer. |
| Bamboo clusters and other scattered props | Keep placement and instance counts in level scripts when only transforms vary. Revisit mesh publication if a level starts changing actual triangles. |

**Offline check completed.** [The shared test](../../tests/generated_mesh_contract.cc) checks four seeds across six maple poses and four aquarium ages in both water types. Freshwater seed 65535 exposed a genuinely empty spatial cell. The test accepts that case and rejects invalid indices, nonfinite UVs and oversized face lists. It exercises data from both generators in their own layouts. Publication, material fidelity and lifetime still need engine tests.

### Approval and rollout

Engine edits require explicit approval. Start with group ownership, validation, generic bindings and the two providers above. Keep the current renderer backends, file format and authored deformation path. Stop for review if those need extensions. Test each producer against its current path with an independent live source setting in one diagnostic build. Hold camera route, seed, heading, time and materials fixed. Measure the unchanged-frame cost before migrating production levels. Remove comparison-only paths after parity. Defer Full until Garden fits the memory budget.

![Old and new arrays overlap during validation. Only a complete replacement takes ownership at the next frame boundary.](2027-01-02-runtime-japanese-maple/swap.svg)

Measure peak memory **while old and new meshes coexist**, including the level read buffer, vertex arrays, pose deltas and renderer primitives. The study already needed simpler Full twigs on seed 43 to fit the room budget. Compare both packed and resident sizes against the current builds before promising savings. Prefer generating only the requested detail. Limit work per frame if regeneration stalls the pond.

At maturity, reuse identical pose inputs. Leave the joined wood and sway enabled as the baseline. The [mature trunk test](../investigations/2026-12-31-mature-maple.md) found little gain from freezing the wood. Evaluate a static lower trunk only if the generated version shows a repeatable cost.

## A3 poster revision

![Landscape A3 layout sketch with a central tree, two fork studies, seasonal blocks, leaf stages and a Forth panel](2027-01-02-runtime-japanese-maple/poster.svg)

*Layout study only. The silhouettes and colour blocks above are illustrative. The final print uses measured geometry, the original labelled swatches and real runtime captures.*

- Keep the **420 × 297 mm landscape** sheet, isolated autumn tree, narrower left column and roots dividing the bottom strip. Keep the actual-size 70 mm blade, 35 mm petiole, lobe and vein labels and seven leaf stages.
- Give the wider right column two bare forks at the same scale and heading. Mark the first fork height and crown spread from generated coordinates. Keep the four seasonal blocks with all twelve labelled sRGB samples. Preserve the existing botanical sources and a small FPS-free cast1 inset. Use a real generated-tree capture only after the device check.
- Use the bottom strip to connect the three named sliders to a branch weight. Print one readable example and put the longer implementation beside the [interactive timing sketch](../reference/japanese-maple-poster/timing.html). Keep raw mailbox addresses out of the art.

### The extra Forth

The [poster generator](../reference/japanese-maple-poster/generate.py) now distinguishes **TREE_AGE** in m-age-ramp from **POSE_AGE** in m-ramp. The first is playback time. The second is the equivalent age on the original six-pose timeline. Apply the custom schedule once.

Use this equivalent direct calculation on paper. The three named cells contain slider endpoints in seconds. The first word consumes duration and start. The second accepts start and end in reading order.

```forth
: m-age-ramp
  TREE_AGE read-mailbox swap - swap /
  0 max 1 min ;
: stage-ramp
  over - swap m-age-ramp ;

T_SHOOTS @ T_BRANCHES @ stage-ramp
T_BRANCHES @ T_CROWN @ stage-ramp -
BRANCH_WEIGHT write-mailbox
```

| At playback age 45 s | Shoots | Branches | Crown | Pose age | Branch weight | Crown weight |
|---|---:|---:|---:|---:|---:|---:|
| Default | 10 s | 30 s | 60 s | 45 s | 1/2 | 1/2 |
| Later canopy | 10 s | 30 s | 75 s | 40 s | 2/3 | 1/3 |

For the web companion, put the equivalent director calculation alongside the print example. Here the times are **fixed authored ages**. Define the named constants from the exported poses. The word m-ramp reads POSE_AGE.

```forth
: m-ramp
  POSE_AGE read-mailbox swap - swap /
  0 max 1 min ;
: pose-ramp
  over - swap m-ramp ;

SHOOT_POSE BRANCH_POSE pose-ramp
BRANCH_POSE CROWN_POSE pose-ramp -
BRANCH_WEIGHT write-mailbox
```

Show the actual seed-to-skeleton call in the companion once its interface exists. Both examples above passed the standalone zForth host at ages 0 through 120 for five schedules, including both slider extremes. Keep the printed Forth executable. [check.py](../reference/japanese-maple-poster/check.py) runs the extracted PDF code in the zForth host at every integer age, including the legal slider extremes. Check the page count, physical dimensions, type fit, source links, visible colour swatches and contrast on a rasterized proof. Print at 100% and measure both dimension marks.

## Delivery and evidence

| Phase | Exit check |
|---|---|
| 1 · Reference and poster | Record the current skeleton, root positions, named clocks and camera poses. Rebuild the poster with the corrected Forth and current captures. Label the two prepared forms accurately until runtime generation ships. |
| 2 · Offline prototype | Compare a seed corpus in Blender. Require repeatable output, distinct fork counts and parent graphs, attached leaves, grounded roots, finite normals, bounded geometry and stable reverse seeks. Measure bytes and peak allocation. Present the engine proposal. |
| 3 · Approved runtime prototype | Add a live **Tree source** comparison in the same running build. Compare the prepared and generated Garden tree at a matched heading. Keep normal defaults. Check the moving camera and seed-change spikes before adding Full. Commit each verified phase separately. |
| 4 · Both scenes | Test Garden and Full in the study, Garden in the pond, live edits, random entry, night lighting and minute rollover. Replace the poster inset with a verified capture. Update level guides, settings catalogues, dependency tests and gallery media where the published view changes. |

### Screenshot checklist

- [ ] Capture seeds 42, 43 and a third generated seed at age 120 in Winter, sway off. Use the same front, side and overhead cameras in Blender and the runtime. Overlay socket positions and dimensions in the review copy.
- [ ] Capture the same tree at ages 0, 10, 30, 45, 60, 90 and 120. At 45 compare both schedules above. Seek backwards and compare against a fresh seek. Check branch joins and camera focus at each transition.
- [ ] Capture the pond at 10:08:10 and 22:08:10, then the slowest bank view and the tipper approach at all three densities. Include one hidden-tree frame and one restored frame. Verify the same clock hands, light, roots and canopy outline.
- [ ] Save the settings screen, the Blender comparison, the complete PDF proof and its two Forth panels at reading size. Keep FPS in diagnostic evidence and remove it for the poster and gallery.

### Cast1 decision

Use the [coordinator](../device-coordinator.md) and one frozen diagnostic APK. Show FPS, keep mipmapping on and change one live setting per comparison. Match seed 42, age 120, 1×, Autumn, Square cards, all layers, 100% density, sway and the same four-second wind phase. Replay the same 60-second pond drift twice per source in reversed order. Separately replay the full 120-second growth tour from age zero and a scripted sequence of seed changes during motion.

The [latest pond baseline](../diagnostics/2027-01-02-maple-density/README.md) averaged **30.80 FPS** at full density with a **29.9 FPS** paired five-second low. Re-measure the prepared tree in the comparison build. Report FPS over time, full runs including switches, worst rolling five seconds, spikes and their camera positions. Revisit pond seconds 10–15 and 37–42 and tour ages 50–55 and 76–81. Report frame costs as normalized scanlines with the measured refresh and reference scanline count.

### Isolate the expensive cases

1. **Separate the renderer from the generator.** With heading fixed, send the same seed 42 reference geometry through both sources first. Match the vertex counts, cutouts and material flags. Then change only the seed. Include a compact tree, a spreading tree and the highest-overlap seed found in the offline sweep.
2. **Test geometry and coverage independently.** At 100% shoot density, compare 3, 4 and 5 twigs per fork on the same branch graph. Return to 5 and test the three shoot densities. Restore 100% and vary only spread through 80%, 100% and 120%. Record the projected crown area and the slowest camera position for every run.
3. **Measure edits during motion.** Start a seed change at pond second 10, drag Trunk bend through its range at second 37, then restore seed 42 and defaults on the next lap. Replay the same inputs with the prepared source for the seed switch and a no-edit lap for the sliders. Log input, build start, ready, upload and first complete frame. Report each edit window plus the untrimmed run, including failed or discarded builds. Repeat until memory stabilizes and check that no stale tree appears.
4. **Check the release package separately.** Compare cold entry and peak memory with the comparison build and a generated-only build that retains the small fallback. An APK carrying both full sources cannot establish the final savings. Repeat the moving route after removing the comparison assets.

**Ship when** distinct seeds produce repeatable structures, camera and clock behaviour survive changes, the memory peak fits both levels, and the slowest repeatable windows and spike counts stay within measured run-to-run variation. If they regress, keep the prepared source selected and report the failing window. Consider a second species only after the maple passes.
