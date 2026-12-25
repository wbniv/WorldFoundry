# Painted textures made in code

How to give a model's surfaces painted textures, with open slots and gaps, without drawing anything by hand. The worked example is the [Triple-axis Tourbillon](../../wflevels/triple_axis_tourbillon/README.md): [`textures.py`](../../wflevels/triple_axis_tourbillon/textures.py) paints fourteen textures with numpy, [`joints.py`](../../wflevels/triple_axis_tourbillon/joints.py) builds the faces that carry them, and [`generate.py`](../../wflevels/triple_axis_tourbillon/generate.py) turns both into materials. The [plan](../plans/2026-12-24-tourbillon-textures.md) has before and after pictures.

For photographs and hand-made images on Blender assets, see [Textured Blender assets](../level-building.md#textured-blender-assets-atlas-and-runtime-checks). For cloth and banners, see [cloth and flags](cuckoo-clock-village/cloth-and-flags.md).

## The standard

| Rule | Why |
|---|---|
| **Give the texture a face big enough to show it.** | A texture on a tube three pixels wide is one colour. The tourbillon's rings were rails and ribs; they became flat bands, and its wheels became discs. That also took the scene from 59,798 triangles to 11,664, and cast1 from 18 to about 42 fps. |
| **Paint the light in.** | The engine has no highlights. Bevels, lips round openings, sunk panels and the shade under a raised ring are all paint. |
| **A hole is alpha 0, and nothing solid is black.** | Textile keeps one bit of alpha. Give the material `wf_alpha_cutout` and write an RGBA image; a texel is fully there or it is a hole. Keep solid texels at 9 or above in every channel. |
| **Size a cut-out texture to its size on screen.** | The renderer does not use mipmaps for cut-out materials, so a large texture drawn small shimmers. The tourbillon's small wheels use 64 × 64, its big wheel 256 × 256. |
| **A texture cannot repeat.** | Every texture is a rectangle in a shared atlas. To tile, cut the geometry into pieces that each show the whole tile (the bands' eight tiles, the base's leather walls). |
| **Keep corners one texel inside the texture.** | A corner at 0 or 1 blends with the atlas neighbour. |
| **Add a little grain.** | The atlas keeps five bits a channel, and a smooth gradient shows bands without it. |
| **Wind every face to look outward.** | Lighting uses the face's normal even on double-sided materials. `Mesh.facing()` in `joints.py` flips a face that looks the wrong way. |
| **Take the colours from the concept picture, lifted to daylight.** | The engine's lights darken them again; colours sampled from a lamp-lit picture come out too dark. |

## The recipe

1. **Paint.** One function a texture, returning `(rows, columns, 4)` `uint8`, top row first. Work in the part's own units so round things stay round: a ring's tile knows how many band widths long it is, the base's plate knows the base's size. Useful pieces in `textures.py`: `streaks()` (brushing), `rings()` (circular brushing), `tone()` (shade, middle, highlight of a palette), `aa()` (a soft edge one texel wide), `worn()` (darken toward cut edges), `finish()` (grain, the floor of 9, the holes).

2. **Look at the sheet.** `python3 textures.py sheet.png` writes every texture side by side with the holes in magenta. Fix the paint here, before any build.

3. **Carry texture corners on the faces.** `joints.Mesh` adds a list of `(u, v)` corners per face, `v` down from the top row, or `None` for a face of one flat colour. A face's colour key is either a flat colour or a texture's name.

4. **Make one material a texture.** White base colour, the image on Base Color, `wf_double_sided`, and `wf_alpha_cutout` for the ones with holes. Map `(u, v)` to `((1 + u·(w − 2)) / w, 1 − (1 + v·(h − 2)) / h)`. A face with no corners of its own takes the texture's middle texel.

5. **Give the atlas room.** Add up the texels and set `PERMPAGEX` and `PERMPAGEY` in the level's `textile.flags`. A level with one room keeps every texture in the permanent page.

6. **Check it.** [`tests/test_tourbillon_textures.py`](../../tests/test_tourbillon_textures.py) is the pattern: sizes are powers of two, the build is repeatable, only the cut-out textures have holes, every face stays inside its texture. Then capture it in the desktop engine by day and by night.

## Pitfalls

- **A jewel painted on a tile lands where the tile lands.** The bands' tiles end on the multiples of 45°, and the jewel is painted on the tile's ends, so the pins meet one at every pivot. Decide where the tile's seam goes from what must line up.
- **A round texture on a square has corners.** They are holes, but tests that measure the mesh still see them. The tourbillon uses polygons of 16 to 48 sides, the texture's edge on the circle through the corners.
- **The back of a double-sided face shows the picture mirrored.** Fine for a wheel; give a dial a back of its own.
- **Tubes and walls want a plain texture.** Map them to a small patch of plain brushed metal, or leave them a flat colour.
- **Not measured:** the cost of cut-out materials on cast1. They use the general shader, not the fast opaque one ([material choices](../level-building.md#textured-blender-assets-atlas-and-runtime-checks)).
