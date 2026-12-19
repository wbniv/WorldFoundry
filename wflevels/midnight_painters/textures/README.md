# Painted maps for The Midnight Painters

Original AI-generated texture artwork for this project, 19 December 2026. The three source PNGs and their generation prompts are kept together. The build reads the PNGs directly in Blender. No museum reproduction is packed as a texture.

![Nine brush samples](atlas.png)

| [Atlas prompt](atlas.txt) | Left | Centre | Right |
|---|---|---|---|
| Top | F809 curled straw | F717 cypress flames | Pasture |
| Middle | Pale plaster | Auvers slate | Farmhouse tile |
| Bottom | F467 paving | Teal shutter boards | F464 yellow plaster |

The atlas is cooked at 1024 × 1024. Each UV patch leaves 3.5% of its cell unused at each edge. [Mesh.poly](../scene.py) unwraps a whole polygon before triangulation. The straw and cypress rings reverse the horizontal mapping on the return side. Road strips mirror at each repeat. The [Textile flags](../textile.flags) request three lower mip levels for the atlas. Check the cooked page after changing the image name.

## Dome and canvases

![Cloud study](day.png)

[Day prompt](day.txt) · The shared dome makes the 1024 × 256 day texture and a 512 × 256 twilight tint. Review the horizon in the lane and from the terrace.

![Star field](night.png)

[Night prompt](night.txt) · The separate 2048 × 512 night painting wraps around the dome. A rotation of the sky geometry frames the stars above the cypresses. The four canvases reuse adjacent sections of the same map. Their borders, hands, dial and moving star use a separate 512 × 512 palette for legibility.
