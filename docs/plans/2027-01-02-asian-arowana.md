# Asian Arowana · jade and gold

**2 January 2027** · [Tank](../../wflevels/aquarium_arowana/README.md) · [Original movement study](2026-10-02-asian-arowana.md)

Make the fish recognizable from across the room. In close-up, show individual scale rims, the hinge of the gill cover and fine branching rays. Keep the open tank and give the fish a quiet, deeper background.

![Before · the current release card shows the blunt head, tiled scales and separated fins](2027-01-02-asian-arowana/before.webp)

## Shape first

The [original model](../../wflevels/aquarium_tanks/arowana.py) overlaps two ellipsoids, then lays little polygon fans over the flanks. Its room texture directory is empty. In the side view the dorsal and anal fins appear to float above and below the tail.

1. Loft one continuous skin through the narrow tail stalk, broad shoulder and tapered jaw. Lift the lower lip past the mouth slit and anchor both barbels there. Sculpt a cheek plate, nostrils and inset amber eyes with dark pupils and small highlights on both sides.
2. Start each fin inside the body. Fan the caudal rays from a narrow base into a rounded, lightly scalloped trailing edge. Sweep the long pectorals back and out. Keep the dorsal behind the midpoint and the anal fin longer.
3. Preserve the 65 cm snout-to-tail length, ten rig parts, common pivot, burst, steering, screensaver route and turn clearance. Preserve the V coordinate as the flex weight on fins. Give the body its own UV layout since it has zero local fin amplitude.

## Use the texture page

The [Aquarium player](../../wflevels/aquarium-wf_args.txt) has 1,024 × 1,024 room slots. Pack the following maps together, leaving space for alignment and adjusting after checking the packed rectangles. Give the invisible player a plain collision hull so permanent memory does not duplicate the skin.

| Map | Target pixels | Paint |
|---|---|---|
| Body | 1,024 × 512 | Stagger large overlapping scales along the curved flank. Vary each centre slightly, with a jade back, blue-green pockets, warm gold rims, a lateral line and a pearl belly. Fade into the cheek. |
| Fins | 512 × 256 | Copper and vermilion membranes, radiating ribs, thin branches, a darker edge and a pale rim. Follow the moving mesh from root to tip. |
| Water | 512 × 256 | A smooth falloff into deeper blue with soft refracted shafts. Keep the fish the brightest subject. |

Generate the pigment deterministically from the same section coordinates as the mesh. Link real images to Blender materials. Check the exported orientation with the dorsal colour and belly visible together. Keep fine detail legible after texture packing and at the smaller release-card size.

## Lighting and renderers

Try the shipping lit Standard material with smooth corner normals and diffuse Phong on the body. Check it while the tail bends and the animal turns. Compare it with face lighting on the same mesh. Keep colour variation and the shape of each scale in the base map so they survive on the simpler path. Use a soft overhead key and an underwater fill. Aim the close camera to include the full tail and barbels.

**Optional renderer proposal.** If moving highlights need more depth, test the existing [METL relief and GGX path](../howto/shaders.md#metal) with a small scale mask before adding a shader. A dedicated iridescent scale material would need pigment, tangent-space slope, a gloss mask and a grazing-angle tint. Reconstruct the tangent frame after deformation, attenuate highlights at distance and fall back to the base map. Compare moving close-ups and turns on desktop, WebGL and both TV targets. Any new engine work needs separate approval.

## Acceptance

- Rebuild the standalone and screensaver variant. Check the real atlas, both profiles, head-on and turning views, fin attachment and the barbels at the edge of the frame.
- Run the rig, deformation, movement and tank dependency tests. Inspect the packed level in World Foundry. Keep a full-size engine capture without FPS for the gallery, record all inputs in the image inventory and verify the thumbnail.
- Share the new model and textures with the screensaver. Leave deployment and performance claims for a separate moving-camera device run.
