# Rigging a character with POSE

Use POSE when a moving part must carry another part with it, or a surface must bend across a joint. A single hinged door can stay a rigid actor. Keep travel, heading and collision on the actor. Give a performer one mesh and let the skeleton carry the limbs. Separate a prop if it changes hands.

## Prove the directions before animating

1. Draw a local frame on the neutral mesh. Write down forward, up, right, the pivot, and a point that should move. Use a visor or toe to verify front. Never infer it from the camera. Mark both sides by coordinate sign as well as anatomical name.
2. Find the hinge perpendicular to the intended plane. For a Shackleton boot, forward is −Y and up is +Z. A hanging leg points down −Z. Its forward swing axis is forward × up = −X. With aligned bind axes, send **−0.05 turns on X** at the hip. The ankle must move toward −Y and rise slightly, with unchanged X. A Y rotation moves the ankle sideways. A quarter turn is a useful unit test on a bare stick, beyond the intended walking range.
3. Verify the actual bind basis. Blender bone +Y runs from head to tail and roll sets the other axes. Either align the bind frames deliberately as in the crab generator or transform the desired hinge through the inverse bone rest basis. For an oblique axis, compose the rotation in the bind basis and decompose in the engine’s XYZ order. Multiplying Euler components by an axis vector is generally wrong.
4. Pulse one joint at a time in both directions. The pivot stays fixed. Descendants follow, siblings and the opposite side stay still. Inspect a profile, front and overhead view. Restore zero and confirm every vertex returns to rest.
5. Repeat after export at four actor headings. Compare world displacement with the same local displacement rotated **once** by actor heading. For the example above, the forward component must follow this table.

| Z heading in turns | 0 | +0.25 | 0.5 | −0.25 |
|---|---|---|---|---|
| Forward | −Y | +X | +Y | −X |

Keep these assertions in the level tests. Check the exported mesh as well as the authoring calculation. Two copies of the same mistaken sign can agree.

## Bind and export

Start with [Crabs bind()](../../wflevels/crabs/generate.py) and the [exporter](../../wftools/wf_blender/pose_chunk.py). Put mesh and armature in the same frame, apply scale, avoid shear and put each bone head at its hinge. In the aligned example each tail is 0.15 units along +Y from the head. Parent bones without moving the pivots.

- Set `obj["wf_pose"] = True` and point one Armature modifier at the rig. Use 1–30 bones. All bones consume channels, including helpers.
- Assign matching vertex groups with one to four finite positive influences per vertex. Give hard pieces one owner. Blend only the flexible seams. The exporter normalizes weights to a byte sum of 255.
- Explicitly set the owner when starting each part and each mirrored side. In Crabs, shell spines inherited the prior claw’s final finger. Pulse the finger and assert both shell edges remain fixed. Check ownership by part as well as totals.
- Save `[b.name for b in joint_order(arm)]` with the generated channel map. The exporter traverses parents first, sorting siblings by name. Regenerate the script when names or parenting change. Bound the full range of motion.

## Submit a complete pose

For a skin-only rig, reserve three free mailboxes per bone. For example, with 15 bones and a verified free range beginning at 700, initialize 700–744 to zero, then write the hip pulse at `700 + 3 * names.index(hip)`. Generate the following call using the actor index from the level’s exported actor map.

```forth
700 45 8 actor-index deform-block
```

Replace the symbolic actor index during generation. Consume the returned status and assert zero. Refill the entire block before each actor, once per tick. Send a neutral block on disable. Angles are local X, Y, Z in turns. A child inherits the parent rotation. Add body translation to the actor only.

With morph keys, prepend ten cells (six zero weights and four ones at rest). With a wave, append phase and amplitude, neutral amplitude zero. Omit absent stages entirely. See the [channel table](../plans/2026-12-21-unified-animation.md), [ray fixture](../../tests/fixtures/pose_ray/generate.py), [Crabs director](../../wflevels/crabs/director.py) and [Crabs tests](../../tests/test_crabs.py).

## Review in motion

Drive stride from distance travelled. Track a planted sole in world coordinates through an entire stance. Check turnarounds, rest, time jumps and independent actors. Film at least one complete return trip from a fixed camera and repeat with the normal tour. For cost comparisons use a live setting, identical camera and population, visible FPS and equal recorded measurement windows.
