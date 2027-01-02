# Japanese maple · Grow the trunk and branches at runtime

**Proposal · 2 January 2027** · [Japanese Maple](../../wflevels/japanese_maple/README.md) · [Bamboo Tipper and Pond](../../wflevels/bamboo_tipper_pond/README.md) · [Current A3 poster](../reference/japanese-maple-poster/japanese-maple-a3.pdf)

**Generate one tree when the player chooses a seed.** Grow it from the same rooted skeleton at every age. A player who finds a good tree in the measuring scene should be able to take its seed and settings to the pond and recognise the low fork, the sweep of the leader and the gaps in the crown.

![Current winter views of the two prepared trees, seeds 42 and 43](../diagnostics/2027-01-02-maple-density/forks.jpg)

*Current desktop captures. The tour turns with the tree. Today the seed selects one of two baked forms and one of 256 orientation and wind phases. For the new comparison, lock the camera and heading so only the shape changes.*

## What the player sees

Keep the pond at 120 seconds in Autumn. Keep the study at zero with its player, rulers and Growth tour. Start with the existing seed 42 and use its low fork as the reference. Bake no extra tree for each new seed.

```text
 GROWTH                     TREE FORM                     TREE
 Seed             42        First fork       0.99 m       Wood             On
 Random on entry  Off       Trunk bend        100 %       Leaves           On
 Initial age      0 s       Root flare        100 %       Shoot density   100 %
 Growth speed      1×       Branch angle      +0°         Leaf cards    Square
 Sapling end     10 s       Branch count      Auto        Leaf colour   Autumn
 Branching end   30 s       Crown spread      100 %       Sway             On
 Canopy end      60 s       Asymmetry          Auto
```

*Settings sketch. Growth and Tree already exist. Tree form is proposed. Start with fork height, bend and spread. Add the other controls individually after checking the extremes. Auto uses the seeded value.*

| Change | Work to do | State to keep |
|---|---|---|
| Enter or change Seed | Generate a fresh skeleton using both seed bytes. Random entry samples once and exposes the effective seed for replay. | Start at Initial age, as today. Keep season and view. |
| Edit Tree form | Combine slider edits and build the latest shape. Show the complete previous tree until the replacement is ready. | Keep current age, heading, wind phase and camera mode. |
| Change detail or shoot density | Derive geometry or a smaller card set from the same attachment points. | Keep every fork, the current pose and the pond clock. |
| Pause, seek or retime growth | Evaluate the six poses at the new authored age. | Keep the skeleton and the current seed. Retiming does not reset playback age. |
| Change season, lighting or visibility | Update tint and visible layers. Skip hidden geometry work. | The hidden tree still ages. Winter reveals bare branches. |

## Build a tree once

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

## Engine decision

**Engine work requires explicit approval.** First deliver a generator prototype, reference fixtures, Blender renders and the poster correction outside the engine. Before editing engine files, present the measured memory budget and the following proposed changes for approval.

| Existing path | Proposed change and proof |
|---|---|
| [Planted Tank generation](../../wfsource/source/game/plant_growth.h) and [runtime tests](../../tests/plant_runtime_harness.cc) | Follow its seeded generation and bounded geometry pattern. Put tree growth in a separate portable module. Verify the same parent graph, node order and quantized positions against Blender fixtures. |
| [zForth bindings](../../engine/stubs/scripting_zforth.cc) | Add a tree registration and update interface with explicit status, scoped to a level instance. Forth owns seed changes, settings and clocks. Native code owns the arrays. Leave the aquatic plant words intact. |
| [RenderActor3D](../../wfsource/source/renderassets/rendacto.cc) and [runtime geometry](../../wfsource/source/gfx/rendobj3.cc) | Prototype one bark carrier and one cutout carrier. The existing utility requires fewer than 32,000 vertices and faces per object, valid indices and material slot zero. It stores pointers. Keep buffers alive while bound and split at branch boundaries before either limit. Check normals, double-sided leaves, cutout alpha, tint and mipmapping on desktop GL and Android GLES. |
| [Mesh deformer](../../wfsource/source/renderassets/mesh_deformer.h) and [maple director](../../wflevels/japanese_maple/director.py) | Keep the existing six weights and tint inputs. Establish whether a generated pose source can feed the existing morph path. Otherwise blend the arrays in the tree actor. Replacing vertices alone does not supply authored morph targets. Never bind two deformers to one actor. |
| [Blender mesh authoring](../../wflevels/japanese_maple/maple_mesh.py) | Keep exportable material carriers, bounds and the settings owner. Give artists a rebuild action using the same seed and controls. Preview the selected specimen with native shape keys, unlit colours, cutout texture and retimed camera. Label any difference in preview lighting. |

The first prototype generates Garden only. Test generation, upload, publication and teardown separately. Build into bounded staging storage, validate every chunk, then swap all layers at one frame boundary. Discard stale requests. Keep the previous complete tree on failure and return a visible diagnostic. On first-load failure use a small known-good reference tree. Release staging memory and all scene-owned buffers on exit. Verify repeated entry, rapid edits and cancellation.

Measure peak memory **while old and new meshes coexist**, including the level read buffer, vertex arrays, pose deltas and renderer primitives. The study already needed simpler Full twigs on seed 43 to fit the room budget. Compare both packed and resident sizes against the current builds before promising savings. Prefer generating only the requested detail. Limit work per frame if regeneration stalls the pond.

At maturity, reuse identical pose inputs. Leave the joined wood and sway enabled as the baseline. The [mature trunk test](../investigations/2026-12-31-mature-maple.md) found little gain from freezing the wood. Evaluate a static lower trunk only if the generated version shows a repeatable cost.

## A3 poster revision

![Landscape A3 layout sketch with a central tree, two fork studies, seasonal blocks, leaf stages and a Forth panel](2027-01-02-runtime-japanese-maple/poster.svg)

*Layout study only. The silhouettes and colour blocks above are illustrative. The final print uses measured geometry, the original labelled swatches and real runtime captures.*

- Keep the **420 × 297 mm landscape** sheet, isolated autumn tree, narrower left column and roots dividing the bottom strip. Keep the actual-size 70 mm blade, 35 mm petiole, lobe and vein labels and seven leaf stages.
- Give the wider right column two bare forks at the same scale and heading. Mark the first fork height and crown spread from generated coordinates. Keep the four seasonal blocks with all twelve labelled sRGB samples. Preserve the existing botanical sources and a small FPS-free cast1 inset. Use a real generated-tree capture only after the device check.
- Use the bottom strip to connect the three named sliders to a branch weight. Print one readable example and put the longer implementation beside the [interactive timing sketch](../reference/japanese-maple-poster/timing.html). Keep raw mailbox addresses out of the art.

### The extra Forth

The current [poster generator](../reference/japanese-maple-poster/generate.py) looks for TREE_AGE in m-ramp. The director now reads **TREE_AGE** in m-age-ramp and **POSE_AGE** in m-ramp. The first is playback time. The second is the equivalent age on the original six-pose timeline. Add the missing symbolic name to [mailboxes.py](../reference/japanese-maple-poster/mailboxes.py) and extract both definitions from the newly built level. Avoid applying the custom schedule twice.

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

Show the actual seed-to-skeleton call in the companion once its interface exists. Both examples above passed the standalone zForth host at ages 0 through 120 for five schedules, including both slider extremes. Keep the printed Forth executable. Update [check.py](../reference/japanese-maple-poster/check.py) to run the extracted PDF code in the zForth host at every integer age, including the legal slider extremes. Check the page count, physical dimensions, type fit, source links, visible colour swatches and contrast on a rasterized proof. Print at 100% and measure both dimension marks.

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

**Ship when** distinct seeds produce repeatable structures, camera and clock behaviour survive changes, the memory peak fits both levels, and the slowest repeatable windows and spike counts stay within measured run-to-run variation. If they regress, keep the prepared source selected and report the failing window. Consider a second species only after the maple passes.
