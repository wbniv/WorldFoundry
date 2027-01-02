# Reusable physics for World Foundry levels

**Proposal · 2 January 2027 · Engine changes require approval**

A designer should be able to place a crate, choose a dynamic box collider, then shoot it with a ball spawned from a template. The same compiled level should work on desktop, in the browser and on TV. Use [Block stack](2027-01-02-feature-studies.md#jolt-physics--block-stack) to prove this first. Keep Ragdoll Pile as a later stress test.

## What we can reuse

The [level tick](../../wfsource/source/game/level.cc) already calls JoltWorldStep. The [backend](../../wfsource/source/physics/jolt/jolt_backend.cc) already has gravity, static meshes, moving body collisions, fixed steps, pose caches, characters and vehicles. Keep the existing world and clock. Each level owns its registrations and releases them on unload.

The [header](../../wfsource/source/physics/jolt/jolt_backend.hp) describes JoltBodyCreate as dynamic. Its implementation creates a kinematic box. [Actor synchronization](../../wfsource/source/physics/jolt/physical.hpi) writes the actor pose and clears body velocity. Simply switching the body to dynamic would leave two systems controlling it. Correct the header when implementing the ownership rules.

Today the [study](../../wflevels/feature_studies/stack/stack.cpp) creates a second physics world. The [browser adapter](../release-2/play/stack.js) drives it and transfers thirteen poses. Opening the standalone IFF gives the starting layout. Keep this as a comparison until the standalone test passes, then remove the extra module, build step and pose transport.

## Who moves each actor?

| Authored behavior | Before the physics step | After the step |
|---|---|---|
| Static | Install geometry at load or spawn | Leave the authored pose alone |
| Kinematic | Supply the WF motion target over the step, including motion that can push a crate | WF retains control |
| Dynamic | Apply pending commands once | Copy the solved pose and velocities to WF, update spatial membership and render bounds |
| Character or vehicle | Preserve each existing controller's update path | Preserve its existing pose synchronization |

Keep existing actor defaults. Give dynamic actors one body and skip WF movement integration, character creation and duplicate collision response for them. Audit existing proxy creation so a visible actor cannot collide with its own proxy. Test player blocking and pushing separately before promising two-way character interaction.

## What a level author uses

1. **Author a body.** Add motion, collider, local offset, mass, friction and restitution to the actor definition through OAS, Blender and level compilation. Start with boxes and spheres and reuse static mesh support. Use full box dimensions or sphere radius in level units. Bake scale once, reject nonuniform sphere scale and diagnose invalid dimensions or dynamic mass during export. Keep the visual pivot distinct from the center of mass.
2. **Place or spawn it.** Use the same definition for placed actors and templates. Resolve the actor reference to a private body handle on creation. Remove its body on despawn, reset or unload. Reject stale commands after actor slot reuse. Report capacity failures with the actor name and roll back partial creation.
3. **Act on it.** Expose operations through the shared WF script interface so every language can use actor references. Start with setting velocity, applying an impulse at the center or a world point, and teleporting with explicit velocity preservation or clearing. Read position, orientation, linear and angular velocity and sleep state from the last completed step. Keep Jolt IDs and types private.
4. **Observe it.** Use existing mailboxes for state. Treat direct pose writes on dynamic actors as explicit teleports, coalescing component writes before stepping. Use queued commands for impulses so two equal hits both count. Retain commands across frames with zero steps and consume each exactly once across multiple substeps. Wake on impact. Follow [WF conventions](../../wfsource/source/physics/jolt/jolt_math.hp) for Z-up and turns, converting at the backend boundary.

For Block stack, place twelve instances of one box definition, give the visible floor a static collider and spawn a sphere with an initial velocity. The level script owns aim, launch speed, projectile replacement and reset. The page supplies aim and fire inputs. No stack dimensions, projectile count or targeting logic belong in the backend.

## Implementation and acceptance order

1. **Body lifecycle and ownership.** Extend the backend body creation descriptor and actor movement dispatch. Add pre-step command handling and post-step pose synchronization around the existing fixed step. Test falling, resting, spin from an off-center hit, offset pivots, a moving platform, pause, single-step, pool exhaustion and unload. Recheck existing character, vehicle and moving-platform levels.
2. **Artist and script interface.** Round-trip a placed body and a spawned template through Blender and IFF. Verify matching scale, orientation and placement. Exercise repeated impulses, teleport, destruction and slot reuse. Provide an actionable load error on a build lacking the required physics support.
3. **Move the study into the level.** Match the current 1 kg boxes, 2.5 kg ball and 0.55 friction. Verify a center hit, edge hit, miss, repeated shots and ten resets on desktop and web with the same IFF. Check that body counts return to baseline. Confirm held and released TV input on cast2. Remove the browser simulation once these pass.
4. **Prove reuse.** Build a second small scene with a moving platform carrying loose crates. Require no new backend code. Add ray queries and deferred contact events when a level needs them. Deliver events after stepping with validated actor references.
5. **Add joints when needed.** Start with a hinged door or pendulum. Define two body references, local joint frames and limits. Release constraints before bodies. Later let one actor own a reusable articulated asset with internal parts, collision groups, optional motors and pose bindings. Evaluate Jolt's native rig facilities behind that boundary. Keep rig conversion, pile layout and benchmark settings outside the public scripting interface. Measure capacity separately for the [deferred test](2027-01-02-feature-studies.md#ragdoll-pile).

The first approval would cover rigid bodies, actor synchronization, authoring fields and script commands for steps 1–3. Joint and rig work can be reviewed separately.
