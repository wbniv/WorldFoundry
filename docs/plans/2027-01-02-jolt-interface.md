# Reusable physics for World Foundry levels

**Revised 2 January 2027 to include Ragdoll Pile · Engine changes for steps A, B and C approved by Will on 2 January 2027**

A designer should be able to place a crate, choose a dynamic box collider, then shoot it with a ball spawned from a template. The same compiled level should work on desktop, in the browser and on TV. Use [Block stack](2027-01-02-feature-studies.md#jolt-physics--block-stack) to prove this first. Ragdoll Pile then stress-tests it; see [the recommended scope](#recommended-scope--ragdoll-pile-as-the-second-user).

## Recommended scope · Ragdoll Pile as the second user

Will asked on 2 January to consider building this interface first, or as part of [Ragdoll Pile](2027-01-02-feature-studies.md#ragdoll-pile). **The plan is to build it as part of the pile, in three steps that each leave something working.** The pile then needs no second physics world and no browser-only module, and the same IFF runs on desktop, web and TV.

```mermaid
flowchart LR
  A["Step A: rigid bodies<br/>box and ball actors"] --> B["Block stack moves<br/>into its level"]
  A --> C["Step B: ragdoll actors<br/>rig stored with the mesh"]
  C --> D["One figure, spawn and remove"]
  D --> E["Step C: Ragdoll Pile<br/>10 live, 160 in slow motion"]
```

| Step | What changes in the engine | Proof before moving on |
|---|---|---|
| **A. Rigid bodies** | New Mobility choices **Rigid box** and **Rigid ball**. Jolt moves the actor and WF copies the result. Scripts act on it through the position, rotation and speed mailboxes that already exist, so no new command is needed. | The block stack runs from its IFF alone on desktop and web. Its separate module is deleted. |
| **B. Ragdoll actors** | New Mobility choice **Ragdoll**. The mesh file carries the joints, limits and colliders. The existing POSE skinning draws the solved joints directly, without mailboxes. | One figure falls on a slope. A second is spawned, the first removed, and body counts return to where they started. |
| **C. The pile** | Body and contact limits come from the level instead of a fixed 1,024. Physics may use three cores on TV and desktop. Other levels keep today’s limits. | 10 figures at full speed on cast1. 160 in slow motion on the web. Ten replays without a leak. |

**No level format change.** Movable actors already carry Mobility, Mass, Surface Friction and Vertical Elasticity. New Mobility values reuse them, so existing levels stay valid and need no rebuild. A rigid box takes its size from the actor’s box and a ball takes its radius from it. Add explicit collider fields only when a level needs a collider that differs from its visible shape.

**The alternative** is a browser-only module for the pile, like the one behind Block stack. It needs no engine change but runs only on the gallery page. The engine exposes about 1,900 shared mailboxes, and 160 figures need 11,520 values per update, so limbs would refresh only every few frames.

## What cast1 can carry

cast1 is the baseline for every profiling decision (Will, 2 January). [The timing app](../../wftools/jolt_assets/device_bench/build.sh) ran Jolt alone, without drawing, in three launches that agreed within about a millisecond, except for 100 boxes. It drops the human figures onto the Terrain2 ground with their motors on. The engine runs 60 physics steps per second, so each step has 16.7 ms, shared with everything else in the frame.

Average step during the busiest second, median of three launches:

| Falling together | cast1, one core (today’s engine) | cast1, three cores |
|---|---:|---:|
| 10 boxes | 0.7 ms | |
| 100 boxes | 7.7 ms | |
| 300 boxes | 16.9 ms | |
| 1 figure | 1.8 ms | |
| 3 figures | 5.3 ms | |
| 5 figures | 9.2 ms | 4.0 ms |
| 10 figures | 19.9 ms | 8.0 ms |
| 20 figures | 50.0 ms | 18.7 ms |
| 40 figures | | 43.2 ms |

The 20-figure run on one core and the 40-figure run stopped at the nine-second limit, after 205 to 274 of 480 steps. Blank cells were not tested.

For comparison, one core of the development PC, which was busy with other work during these runs:

| Figures | Browser build with SIMD | Desktop |
|---|---:|---:|
| 20 | 18 ms | |
| 40 | 47 ms | 41 ms |
| 160 | 236 ms | 290 ms |

- **Rigid bodies fit everywhere.** Block stack costs under 1 ms on cast1.
- **160 figures at full speed is out of reach** on one core of any machine measured here. WebAssembly is not the cause.
- **Three cores make physics about 2.5 times faster on cast1.** The engine used one before step C.
- **SIMD makes the browser build about 1.6 times faster.** The web engine was built without it before step C.

## What we can reuse

The [level tick](../../wfsource/source/game/level.cc) already calls JoltWorldStep. The [backend](../../wfsource/source/physics/jolt/jolt_backend.cc) already has gravity, static meshes, moving body collisions, fixed steps, pose caches, characters and vehicles. Keep the existing world and clock. Each level owns its registrations and releases them on unload.

The [header](../../wfsource/source/physics/jolt/jolt_backend.hp) describes JoltBodyCreate as dynamic. Its implementation creates a kinematic box. [Actor synchronization](../../wfsource/source/physics/jolt/physical.hpi) writes the actor pose and clears body velocity. Simply switching the body to dynamic would leave two systems controlling it. Correct the header when implementing the ownership rules.

Today the [study](../../wflevels/feature_studies/stack/stack.cpp) creates a second physics world. The [browser adapter](../release-2/play/stack.js) drives it and transfers ten poses. Opening the standalone IFF gives the starting layout. Keep this as a comparison until the standalone test passes, then remove the extra module, build step and pose transport.

## Who moves each actor?

| Authored behavior | Before the physics step | After the step |
|---|---|---|
| Static | Install geometry at load or spawn | Leave the authored pose alone |
| Kinematic | Supply the WF motion target over the step, including motion that can push a crate | WF retains control |
| Dynamic | Apply pending commands once | Copy the solved pose and velocities to WF, update spatial membership and render bounds |
| Character or vehicle | Preserve each existing controller's update path | Preserve its existing pose synchronization |

Keep existing actor defaults. Give dynamic actors one body and skip WF movement integration, character creation and duplicate collision response for them. Audit existing proxy creation so a visible actor cannot collide with its own proxy. Test player blocking and pushing separately before promising two-way character interaction.

## What a level author uses

1. **Author a body.** Choose **Rigid box**, **Rigid ball** or **Ragdoll** under Mobility. The existing Mass, Surface Friction and Vertical Elasticity fields set the rest. A box uses the actor’s box and a ball takes its radius from it, in level units. Ground uses the existing static mesh support. Bake scale once, reject nonuniform ball scale and diagnose a zero size or zero mass during export. Keep the visual pivot distinct from the center of mass.
2. **Place or spawn it.** Use the same definition for placed actors and templates. Resolve the actor reference to a private body handle on creation. Remove its body on despawn, reset or unload. Reject stale commands after actor slot reuse. Report capacity failures with the actor name and roll back partial creation.
3. **Act on it.** Expose operations through the shared WF script interface so every language can use actor references. Start with setting velocity, applying an impulse at the center or a world point, and teleporting with explicit velocity preservation or clearing. Read position, orientation, linear and angular velocity and sleep state from the last completed step. Keep Jolt IDs and types private.
4. **Observe it.** Use existing mailboxes for state. Treat direct pose writes on dynamic actors as explicit teleports, coalescing component writes before stepping. Use queued commands for impulses so two equal hits both count. Retain commands across frames with zero steps and consume each exactly once across multiple substeps. Wake on impact. Follow [WF conventions](../../wfsource/source/physics/jolt/jolt_math.hp) for Z-up and turns, converting at the backend boundary.

For Block stack, place nine instances of one box definition, give the visible floor a static collider and spawn a sphere with an initial velocity. The level script owns aim, launch speed, projectile replacement and reset. The page supplies aim and fire inputs. No stack dimensions, projectile count or targeting logic belong in the backend.

## Implementation and acceptance order

### Step A · Rigid bodies

1. **Body lifecycle and ownership.** Add the two rigid Mobility values. Extend the backend’s body creation with motion type, shape, mass, friction, elasticity and the authored rotation, which the current box path ignores. Keep an actor’s WF movement and character code away from a rigid body. Queue script commands before the fixed step and copy poses back after it. Test falling, resting, spin from an off-center hit, offset pivots, a moving platform, pause, single-step, pool exhaustion and unload. Recheck existing character, vehicle and moving-platform levels.
2. **Artist and script interface.** Round-trip a placed body and a spawned template through Blender and IFF. Verify matching scale, orientation and placement. Exercise repeated impulses, teleport, destruction and slot reuse. Provide an actionable load error on a build lacking the required physics support.
3. **Move Block stack into its level.** Match the current 1 kg cubes, 4 kg ball and 0.55 friction. Verify a low hit, high hit, miss, repeated shots and ten resets on desktop and web with the same IFF. Check that body counts return to baseline. Then remove the browser simulation.

**Step A results, 2 January 2027: done on desktop and web.**

| Check | Result |
|---|---|
| [Rigid-body tests](../../tests/test_rigid_bodies.py) (`task test-rigid-bodies`): rest, offset pivot, bounce, friction, off-center spin, moving lift, authored tilt, turned ramp, teleport and wake, static mesh, template spawn and removal, a second load, a full physics world | 12 of 12 pass in Release. The first 11 also pass with assertions and the address sanitizer |
| Crate without mass | The exporter refuses it by name. The engine also stops if one reaches it |
| Existing levels, old engine against new at frame 200: SMB 1-1 and 1-2, Snowgoons, Moon Site 01, Baseline, and Thai Reef at frame 60 with a fixed seed | Same pixels, except for the frame-rate digits in Baseline and Thai Reef, which also differ between two runs of the old engine |
| Block stack from its IFF alone on desktop | Low hit, high hit, miss and ten resets pass |
| Block stack in the gallery | Taps on two rows, Fire, aim and Reset pass. The separate simulation module is deleted |
| Web engine | 12 KB larger, all four release checks pass |

What changed from the plan: no script command was needed, because the position, rotation and speed mailboxes already say everything. The physics clock now starts from zero on each level load, so a level runs alike every time. Not done: pause and single-step were not tested separately, and the player still walks through rigid bodies. Block stack has not run on a TV yet (item 9).

### Step B · Ragdoll actors

4. **Carry the rig in the mesh file.** Store joints, limits, collider shapes, masses and motor settings in a new mesh chunk beside the existing POSE skeleton, written by the [asset converter](../../wftools/jolt_assets/README.md) and the exporter. Share it between every actor that uses the mesh. Name the poses in the same chunk. Check that an engine without this support skips the chunk cleanly.
5. **One actor owns one figure.** Create its bodies, joints and collision group together, and release joints before bodies. The actor’s position follows the pelvis. Feed solved joint rotations straight into the POSE evaluator. Teleporting moves the whole figure. Run the [reuse test](2027-01-02-feature-studies.md#reusing-a-ragdoll-in-another-level) with the human rig and a smaller one.

**Step B results, 2 January 2027: done on desktop.**

| Check | Result |
|---|---|
| [Ragdoll tests](../../tests/test_ragdoll.py) (`task test-ragdoll`), with Jolt's 23-part human and a four-part doll: falling, a held pose and letting go, throwing, sliding down a ramp, moving and turning as one piece, two figures from one template with the first removed, a second load, a pose that does not exist | All pass, also with assertions and the address sanitizer |
| 120 figures spawned and removed one after another, twice. The world holds 44 | Nothing is left behind |
| Bad rigs, and a Ragdoll without a rig | The exporter refuses them. The engine stops and names the actor |
| The same bend from joint turns and from solved joints ([unit test](../../tests/pose_deform.cc)) | Same vertices |
| Jolt's four sample poses after conversion | Every bone within 0.003 mm of the source |
| Existing levels with bending characters, old engine against new, one frame with the clock frozen | Walden Ducks: 13 to 47 pixels differ, and 39 or 47 between two runs of the same engine. Gnome Cuckoo Village: 43 pixels when both runs drew the same random view |
| Existing mesh tests, `static_model_sharing` and `deformer_golden` | Pass, run against the main checkout’s level meshes |
| Web engine | Builds and passes its four release checks. Not yet run in a browser with a ragdoll |
| A reader without this support | The mesh loader has no code for the new chunk and skips it, as every ragdoll mesh shows |

Differences from the plan:

- **Poses have numbers, not names.** The level script picks one through the existing `KEYFRAME` mailbox, which did nothing before. Nothing read the names.
- **Joint and shape data are stored in our own layout,** not Jolt's binary format, so a Jolt update cannot break shipped levels and an artist can write a rig by hand.
- **A ragdoll owns its mesh memory.** Room memory is freed only as a whole, so the fifth spawned figure stopped the test level. Other spawned actors still leave their mesh behind.

### Step C · Ragdoll Pile

6. **Let the level size the physics world.** Size the body, pair, contact and temporary memory limits from what the level declares. Levels that declare nothing keep 1,024 bodies and 10 MB. Report a shortage with the actor’s name. Run Jolt on three cores where threads exist, and check that existing levels behave the same. Try SIMD in the web build and record its effect on size and browser support.
7. **Build the pile.** Follow [the study’s build steps](2027-01-02-feature-studies.md#build-the-study) with the number of figures as a live setting. Start at 10. At 160 the physics runs slower than real time, so the level shows it in slow motion instead of skipping steps.

**Step C results, 2 January 2027: done on desktop, web and cast1.**

[The pile](../../wflevels/feature_studies/README.md#ragdoll-pile) drops 1 to 160 figures onto the yard from Jolt’s Terrain2. cast1, with drawing at 1080p, 10 figures, three launches of 30 s:

| cast1, 10 figures | Launch 1 | Launch 2 | Launch 3 |
|---|---:|---:|---:|
| Physics per frame, first 5 s (the fall) | 11.4 ms | 10.7 ms | 11.1 ms |
| Same, slowest 5% of frames | 18.1 ms | 15.5 ms | 16.2 ms |
| All CPU work per frame, first 5 s | 27.1 ms | 26.2 ms | 26.7 ms |
| All CPU work per frame, at rest | 13.8 ms | 13.8 ms | 13.8 ms |
| Frames in the first 5 s | 122 | 127 | 126 |
| FPS over 30 s | 44.0 | 43.8 | 44.1 |
| Memory | 80 MB | 80 MB | 80 MB |

- **The fall runs at full speed at about 25 FPS,** with two physics steps per frame. Jolt’s step takes about 5.5 ms, within the 16.7 ms it has. At rest the level runs at about 44 FPS. The GPU takes 4 ms per frame, so drawing the yard on the CPU (13 ms) is what keeps it below 60.
- **160 figures need more contact room than Jolt’s own benchmark setting.** With 16 pairs and 4 contacts per body, contacts were dropped. A crowd now gets 32 and 8, and the full drop on desktop reported no shortage. The report names the world’s size, not an actor, because Jolt does not say which pair it dropped.
- **The web engine needed a bigger stack.** With Emscripten’s 64 KB, the pile crashed about 20 to 40 frames into the drop. It now has 8 MB, like the web editor. The gallery check drops the pile, so it would catch this again.
- **Slow motion follows the wall clock, so fixed-rate runs skip it.** At first a slow debug build changed the result of a `-rate60` run, and the repeat-load test caught it. With `-rateN` the engine now always takes every step.
- **SIMD is on in the web build.** The engine grows from 2.45 to 2.70 MB but downloads smaller, 0.91 instead of 0.98 MB with gzip. It needs Chrome 91, Firefox 89 or Safari 16.4.
- **Ten replays leave nothing behind.** In the browser, memory (220 MB), draw calls and triangles stayed level across ten drops.
- **Not measured:** browser timings in the engine with and without SIMD, because the PC was busy with other work. Jolt alone ran about 1.6 times faster, as above.

### Later

8. **Prove reuse.** Build a second small scene with a moving platform carrying loose crates. Require no new backend code. Add ray queries, deferred contact events, hinges and explicit collider fields when a level needs them.
    **Result, 2 January 2027.** [Loose cargo](../../wflevels/feature_studies/README.md#loose-cargo) needed no new engine feature: a script moves an ordinary platform, and six **Rigid box** crates ride on it. It did expose a fault in the platform code. At real frame times the crates crept along the tray and fell off within seconds, although a run at a fixed 60 FPS held them. There were three causes, all fixed:

    | Cause | Fix |
    |---|---|
    | A frame’s travel was squeezed into whole physics steps, so the tray’s speed jumped from frame to frame | Each step takes the tray to where it was at that moment of physics time |
    | Scripts move actors after the physics step, so each step paired one frame’s travel with the next frame’s length | The step uses the length of the frame the travel belongs to |
    | A position written by a script reached the platform’s body a frame late. A rotation did not | Both go to the body at once |

    After a stall longer than five steps, physics also drops the lost time instead of rushing through it. `-rateN` runs still take every step. The [rigid-body tests](../../tests/test_rigid_bodies.py) now include a lift at 61, 73 and 100 FPS, and the gallery check rides the tray up and back at the browser’s own frame rate. A fixed-rate test cannot show the second cause, because all its frames are the same length.

    Eight existing levels drew the same picture at frame 200 with the old and the new engine: `baseline`, `moon_site01`, `qbert_practice`, `snowgoons` and `smb_w1_1` to `smb_w1_4`. Only the frame-rate digits in `baseline` differed.

    **On cast1:** 59.2 FPS over 60 s (`J‑2a97c7c39ef9`), with physics at about 0.4 ms per frame. In a 50-second recording with scripted remote keys (`J‑a618d856cf78`), the tray rode, was driven up the track and took two extra crates, and no crate fell off. This was a test build. The installed TV apps have the old platform code and do not need the fix: a platform gets a physics body only in a level with a **Rigid box**, **Rigid ball** or **Ragdoll** actor, and none of the released levels has one (checked 2027‑01‑03 for Clocks, Aquarium, Seahorse, Crabs, Crab Tanks, Crab Choir, Signal Cathedral and Advent). They get it with their next build.
9. **TV.** Confirm Block stack on cast2 with held and released remote input.

    **Result, 2 January 2027: PASS** (`J‑f66f5fb82505`, then `J‑01f8bc0b0670` with the corrected blocks). Each scripted remote key was held for 120 ms and released. Two presses of Right raised the ball two steps, one OK fired one shot, Down rebuilt the stack, and a second shot hit the fallen blocks. Every hold acted once. A hold of several seconds was not tried. Over the two runs physics averaged 0.3 to 1.4 ms of processor time per frame, and the log has no fatal lines. It drew 150 frames every 5 s, or 30 FPS, with the screen being recorded at the same time. The speed without recording was not measured. The test copy ran inside the Clocks app, and the full Clocks pack was put back afterwards (`J‑3e687a3a74d9`, `fd54f0d74d38…`).

    The 4K screen showed dents in the corners of every block. The script left out bmesh’s `affect` option, which bevels the corners only. The edges are now rounded, and the gallery picture was retaken.

Will approved the engine changes in steps A, B and C on 2 January 2027. Each step is tested and committed before the next one starts.
