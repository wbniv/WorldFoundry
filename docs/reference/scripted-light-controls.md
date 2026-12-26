# Scripted light controls

A moving lantern usually has two actor indices. The **mesh actor** controls what the viewer sees inside the cage. The **Point actor** controls where the light lands. A shared model can have a different emission scale on every instance. See [Lighting a World Foundry scene](../howto/lighting.md) for Blender setup and visual comparisons.

## Mailboxes

Use the named `INDEXOF_` constants from [mailbox.inc](../../wfsource/source/mailbox/mailbox.inc). All lighting entries below support reads and writes. These are engine-defined **system mailboxes** with two scopes.

- **Local system** — Each light or mesh actor has its own values. A director supplies the target actor index to `read-actor-mailbox` or `write-actor-mailbox`. An actor can access its own controls with `read-mailbox` or `write-mailbox`.
- **Global system** — The level owns one `SCENE_EMISSION` value. Use `read-mailbox` or `write-mailbox` without an actor index.

Neither requires allocating user mailboxes. See [mailbox scope rules](../level-building.md#mailbox-scope-rules) for the four stack signatures and an optional user signal.

| Target | Name | ID | Behaviour |
|---|---|---|---|
| Any Light | `LIGHT_RED`, `LIGHT_GREEN`, `LIGHT_BLUE` | 3048–3050 | Each channel starts at its authored value, clamps to 0–1 and rounds to an 8-bit channel. |
| Point | `POINT_POWER` | 3052 | Base intensity from 0 to 1024. Blender energy conversion happens once at export. A write changes the base even while the lamp is off. |
| Point | `POINT_POWER_SCALE` | 3057 | Multiplier from 0 to 16, initially 1 unless authored otherwise. Effective power equals base × scale. |
| Point | `POINT_RANGE` | 3055 | Cutoff from 0.01 to 1024 world units. |
| Point | `POINT_SHADOW` | 3056 | Boolean, initially on. Requires a primary source with a blocker. Turning it off leaves the primary slot reserved. |
| Lamp | `POINT_POWER`, `POINT_POWER_SCALE` | 3052, 3057 | As for a Point, but the power goes to 1,000,000, for a lamp far away. |
| Lamp | `POINT_RANGE` | 3055 | Its reach, 0 to 1024. 0 makes it a sun. |
| Lamp | `POINT_SHADOW` | 3056 | Whether the room's Blockers stop its light. |
| Lamp | `LAMP_CONE` | 3059 | Degrees across its beam, 0 to 180. 0 shines all round. |
| Lamp | `LAMP_LENGTH` | 3060 | Length of a strip along its own Y, 0 to 1024. 0 is a point. |
| Mesh | `EMISSION_SCALE` | 3053 | Multiplier from 0 to 16, normally 1. Affects this actor’s emitting material slots. |
| Mesh | `RECEIVE_LOCAL_LIGHT` | 3054 | Boolean, normally on. Controls local spill and the primary water reflection on this instance. |
| Scene | `SCENE_EMISSION` | 1939 | Global multiplier from 0 to 16, initially 1. Combines with the **Emission** percentage and actor scale. Point power is independent. |

A Lamp is a light with a place ([how to use one](../howto/lighting.md#lamps-in-a-place)). For position use `X_POS`, `Y_POS` and `Z_POS` (3009–3011) on an unattached Point. For a parented Point, move the parent. Its transform carries the exported offset. Directional lights use the actor’s `ROTATION_A`, `ROTATION_B` and `ROTATION_C` (3012–3014), measured in revolutions. Ambient has no orientation.

## Two points with the same mailbox ID

Suppose `wick` and `fire` push the actor indices of the lantern Point and the hearth Point. Both use local system ID 3052. Read the lantern’s intensity, halve it and write the result to the hearth. The lantern keeps its original power.

```forth
INDEXOF_POINT_POWER wick read-actor-mailbox
0.5 * INDEXOF_POINT_POWER fire write-actor-mailbox
```

The same operation on `SCENE_EMISSION` affects every emitter in the level. It leaves both point powers unchanged.

```forth
INDEXOF_SCENE_EMISSION read-mailbox
0.5 * INDEXOF_SCENE_EMISSION write-mailbox
```

Run this global example once. Repeating it every frame would keep halving the value.

## zForth examples

In these snippets `sun`, `wick`, `lantern` and `dial` are words that push actor indices. A generator can substitute its exported numeric indices directly. The write order is value, mailbox, actor. The read order is mailbox, actor.

```forth
0.8 INDEXOF_LIGHT_RED sun write-actor-mailbox
0.6 INDEXOF_LIGHT_GREEN sun write-actor-mailbox
0.4 INDEXOF_LIGHT_BLUE sun write-actor-mailbox
0.125 INDEXOF_ROTATION_B sun write-actor-mailbox
```

Keep the dial legible, light the nearby boards and make the visible wick glow.

```forth
0 INDEXOF_RECEIVE_LOCAL_LIGHT dial write-actor-mailbox
3 INDEXOF_POINT_RANGE wick write-actor-mailbox
1 INDEXOF_POINT_POWER_SCALE wick write-actor-mailbox
1 INDEXOF_EMISSION_SCALE lantern write-actor-mailbox
```

Extinguish this lantern while the other instances remain lit.

```forth
0 INDEXOF_EMISSION_SCALE lantern write-actor-mailbox
0 INDEXOF_POINT_POWER_SCALE wick write-actor-mailbox
```

Restore both scales to 1 to relight at the current base. For flicker, write a fresh multiplier each tick. Mesh emission and reception retain their last values across room eviction and rebind, including writes made before the first bind.

For a scene-wide test, halve all emission, then restore the default in a later frame.

```forth
0.5 INDEXOF_SCENE_EMISSION write-mailbox
```

```forth
1 INDEXOF_SCENE_EMISSION write-mailbox
```

A director that writes every frame will replace a one-off edit on its next tick. For repeatable comparisons, feed live settings into those writes. See [Færy Garden](../../wflevels/faery_garden/director.py) for fixture selection and [Under the Beech](../plans/2026-12-22-gnome-cuckoo-village/preview.py) for separate emission and light switches.

## Related material control

`MATERIAL_OPACITY` (3051) writes mesh material 0 opacity from 0 to 1 in 8-bit steps. It is write-only and has no effect on actors without a 3D mesh. Use the lighting controls above to extinguish a flame while keeping its opaque cage visible. When changing transparency, check depth sorting and overdraw.

Implementation references include [Light](../../wfsource/source/game/light.cc), [Actor](../../wfsource/source/game/actor.cc) and [Level](../../wfsource/source/game/level.cc).
