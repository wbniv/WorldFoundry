# Asian Arowana

Steer a 65 cm Asian arowana through an open 4 × 3 × 1.2 m tank. The world scale is ×10. The jade back, gold scales and copper fin rays are visible in the [engine capture and wireframe study](../../docs/plans/2027-01-02-asian-arowana.md).

## Controls

Use the directions to steer. Press OK for a short burst. Hold Up and press OK to switch between Side and Depth, then release before steering again. Holding OK cannot stack bursts. Desktop depth keys also work in this default remote profile. Build with `TANK_PROFILE=touch` for A to switch mode and B to burst, or `TANK_PROFILE=keyboard` for keyboard input.

In live settings, compare **Turn width** in open water and **Body bend** as the tail follows through. **Start height** sets the initial depth below the surface. Standalone play starts in **Manual**.

## Demo mode

The [gallery tank](https://preview.worldfoundry.org/v2/play/?demo=aquarium_arowana) starts swimming automatically. The camera follows the fish and widens at each end. Steer, change depth mode or burst to take over. Release the controls to coast to a stop. Choose **Demo** to resume from that position. In standalone play, select **Demo → Automatic** in live settings.

The [demo controller](../aquarium_tanks/arowana_motion.fth) requests a reversal 80 cm either side of centre. It uses the same steering, braking and tail motion as manual play. Mailbox 787 carries the live switch, 788 holds the last synchronized value and 789 records the direction of the current pass. The separate screensaver driver keeps its pauses at the ends.

## Inspect the fish

Open [arowana.blend](arowana.blend), select **Arowana** in Pose Mode and play frames 1–48. The preview loops a steady cruise at 30 fps. Clear the preview range (Alt+P in the timeline) and play frames 60–180 to inspect a reversal sampled from the zForth controller. Rebuild with `TANK_SAVE_RIG=1` to refresh both clips. In the game, the controller varies the stroke with speed, bends the spine into turns and opens the pectorals under braking. The jaw and both barbels move as the fish breathes.

- [Geometry and rig](../aquarium_tanks/arowana.py) join ten anatomical regions into one weighted mesh with 9,436 source triangles and 12 joints. The invisible Player handles travel and collision. The [actor map](actor-map.json) gives the joint order. Each tick sends the rotations in mailboxes 800–835 as one POSE block and stores the result in mailbox 799.
- [Pigment](pigment.py) generates three images for the flank, fins and water. Blender packs the originals and reflects the vertical texture coordinate in the material to match the runtime atlas. World Foundry lights the body with Standard shading and uses prelit fins and water. The Blender preview uses its own material lighting.
- [Tank settings](config.py) define the spawn, dimensions and cameras. The [movement controller](../aquarium_tanks/arowana_motion.fth) keeps forward motion aligned with the fish. It slows for tight turns and reserves room for the animated tail and barbels at the walls.

## Build and verify

Run these from the repository root. The first command also regenerates the editable Blender file. Omit `TANK_SAVE_RIG=1` for a routine level build.

```sh
WF_LEVEL_BUILD_HOST=1 TANK_SAVE_RIG=1 bash wflevels/aquarium_arowana/build.sh
python3 scripts/build-aquarium-screensaver-levels.py aquarium_arowana
python3 -m pytest -q tests/test_arowana_motion.py tests/test_aquarium_arowana.py tests/test_tank_dependencies.py
bash wflevels/aquarium_arowana/run.sh
```

The screensaver uses the same model and substitutes an automatic input driver. The [original motion study](../../docs/plans/2026-10-02-asian-arowana.md) documents the earlier device tests. See the [matched TV runs](../../docs/plans/2027-01-02-arowana-swimming.md#tv-steering-check--2-january-2027) for the new rig.
