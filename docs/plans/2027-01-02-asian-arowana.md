# Asian Arowana · jade and gold

**2 January 2027** · [Tank](../../wflevels/aquarium_arowana/README.md) · [Original movement study](2026-10-02-asian-arowana.md)

Make the fish recognizable from across the room. In close-up, show individual scale rims, the hinge of the gill cover and fine branching rays. Keep the open tank and give the fish a quiet, deeper background.

![World Foundry engine frame with the jade and gold skin, ray fins and overhead light](../release-2/media/aquarium_arowana.webp)

The new model uses one armature, 12 joints and three procedural textures. The engine returned zero for each sampled pose and the tail angle changed during the turn. The card above comes from the running WebGL level. The old card below used only flat material colours.

![Before · the previous release card shows the blunt head, tiled scales and separated fins](2027-01-02-asian-arowana/before.webp)

## Wireframes and joint placement

![Side and overhead projections of the actual mesh, plus the skeleton coloured by dominant bone](2027-01-02-asian-arowana/wireframe.svg)

The [wireframe generator](2027-01-02-asian-arowana/draw.py) reads the same sections, fins and pivots as Blender. The first view shows the skin and fin grids. The second separates the paired joints. In the third, each colour follows the dominant bone weight. The white links connect pivots, including the two barbels that coincide in profile.

Open the [editable Blender file](../../wflevels/aquarium_arowana/arowana.blend). Select **Arowana** in Pose Mode to inspect the hierarchy. Play frames 1–48 to preview the cruise stroke. The runtime adjusts its cadence with speed, banks through turns and spreads the pectorals while braking.

## Shape first

The original model used overlapping ellipsoids and polygon fans. The [replacement](../../wflevels/aquarium_tanks/arowana.py) has 9,436 triangles before export and one skinned actor.

1. Loft one continuous skin through the narrow tail stalk, broad shoulder and tapered jaw. Lift the lower lip past the mouth slit and anchor both barbels there. Sculpt a cheek plate, nostrils and inset amber eyes with dark pupils and small highlights on both sides.
2. Start each fin inside the body. Fan the caudal rays from a narrow base into a rounded, lightly scalloped trailing edge. Sweep the long pectorals back and out. Keep the dorsal behind the midpoint and the anal fin longer.
3. Preserve the 65 cm snout-to-tail length, ten anatomical regions, common pivot, burst, steering, screensaver route and turn clearance. Use V to follow each fin from its root to its tip. Give the body its own UV layout.

## Build a skeletal rig

Combine the ten regions into a single skinned actor. Keep the invisible player in charge of travel and collision. Follow the [POSE authoring guide](../howto/pose-rigging.md). Save the editable Blender armature and a loop of the swim cycle so the shoulder, tail stroke and paired fins can be checked from any angle.

| Bone chain | Pivot and weights | Motion |
|---|---|---|
| Head → spine → waist → peduncle → tail | Blend adjacent joints through the flank and median fins. The head carries the eye, cheek and upper lip. | Send a delayed sweep down the body. Increase amplitude with speed and bias it into the turn. |
| Left and right pectoral and pelvic fins | Put each hinge inside its socket and blend out from the root. | Scull out of phase. Spread the pectorals under braking. |
| Jaw → paired barbels | Pivot the lower lip at the mouth corner. Parent the barbels to the jaw. | A small breathing cycle lifts the jaw and carries both barbels with it. |

The [actor map](../../wflevels/aquarium_arowana/actor-map.json) records the parent-first joint order. Mailboxes 800–835 hold the 36 rotation channels. Mailbox 799 reports the result. Send one complete kind-8 pose block per tick. Check normalized weights, joint limits, envelope clearance through the stroke, a moving channel and a zero return status in the actual engine. Keep pure rotation in the bones and world travel on the actor.

## Use the texture page

The [Aquarium player](../../wflevels/aquarium-wf_args.txt) has 1,024 × 1,024 room slots. The three maps pack into one 1,024 × 768 atlas. The single-room packer puts it in permanent memory and shares its coordinates with the room. The invisible player uses a separate plain hull.

| Map | Packed source pixels | Paint |
|---|---|---|
| Body | 1,024 × 512 | Stagger large overlapping scales along the curved flank. Vary each centre slightly, with a jade back, blue-green pockets, warm gold rims, a lateral line and a pearl belly. Fade into the cheek. |
| Fins | 512 × 256 | Copper and vermilion membranes, radiating ribs, thin branches, a darker edge and a pale rim. Follow the moving mesh from root to tip. |
| Water | 512 × 256 | A smooth falloff into deeper blue with soft refracted shafts. Keep the fish the brightest subject. |

Generate the pigment deterministically from the same section coordinates as the mesh. Link real images to Blender materials. Check the exported orientation with the dorsal colour and belly visible together. Keep fine detail legible after texture packing and at the smaller release-card size.

## Lighting and renderers

Use the shipping lit Standard path with a smoothly sampled profile and baked scale highlights. The [mesh exporter](../../wftools/wf_blender/export_level.py) restricts custom Phong normals to rigid meshes. The skinned body needs its own test while the tail bends and the animal turns. Keep colour variation and the shape of each scale in the base map so they survive on the simpler path. Use a soft overhead key and an underwater fill. Aim the close camera to include the full tail and barbels.

**Optional renderer proposal.** If moving highlights need more depth, test the existing [METL relief and GGX path](../howto/shaders.md#metal) with a small scale mask before adding a shader. A dedicated iridescent scale material would need pigment, tangent-space slope, a gloss mask and a grazing-angle tint. Reconstruct the tangent frame after deformation, attenuate highlights at distance and fall back to the base map. Compare moving close-ups and turns on desktop, WebGL and both TV targets. Any new engine work needs separate approval.

## Acceptance

- Rebuild the standalone and screensaver variant. Check the real atlas, both profiles, head-on and turning views, fin attachment and the barbels at the edge of the frame.
- Run the rig, deformation, movement and tank dependency tests. Inspect the packed level in World Foundry. Keep a full-size engine capture without FPS for the gallery, record all inputs in the image inventory and verify the thumbnail.
- Share the new model and textures with the screensaver. Leave deployment and performance claims for a separate moving-camera device run.
