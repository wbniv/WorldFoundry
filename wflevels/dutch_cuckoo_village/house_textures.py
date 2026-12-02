"""Tulpenkade's house walls and roofs: ten tileable textures painted by Codex (gpt-6.1-terra), packed four by four
into houses-atlas.png (256 px tiles) and mapped at a constant real-world size, so a brick is the same size on a
narrow gable and a wide one (Will, 2026-12-02: "the house walls and roofs could use texture improvement. give more
space and have codex make a variety new and upgraded textures").

    python3 house_textures.py SOURCE_DIR     rebuild houses-atlas.png from Codex's 1024 px PNGs
"""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
TEXTURES = [('w_red', 'wall-brick-red'), ('w_rose', 'wall-brick-rose'), ('w_umber', 'wall-brick-umber'),
            ('w_yellow', 'wall-brick-yellow'), ('w_dark', 'wall-brick-dark'), ('w_cream', 'wall-plaster-cream'),
            ('r_orange', 'roof-pantile-orange'), ('r_black', 'roof-pantile-black'), ('r_slate', 'roof-slate-blue'),
            ('r_grey', 'roof-slate-grey')]
KEYS = [k for k, _ in TEXTURES]
WALLS = KEYS[:6]
ROOFS = KEYS[6:]
GRID, TILE = 4, 256
METRES = 2.0                 # the real size one tile covers on a wall or roof
ATLAS = HERE / 'houses-atlas.png'


def uv(key, u, v):
    """Atlas coordinates (Blender's convention, v up from the bottom) of (u, v) in 0..1 across the key's tile."""
    i = KEYS.index(key)
    col, row_from_bottom = i % GRID, GRID - 1 - i // GRID
    return (col + .02 + .96 * u) / GRID, (row_from_bottom + .02 + .96 * v) / GRID


def build_atlas(source):
    from PIL import Image
    atlas = Image.new('RGB', (GRID * TILE, GRID * TILE), (128, 120, 110))
    for i, (_, name) in enumerate(TEXTURES):
        tile = Image.open(Path(source) / (name + '.png')).convert('RGB').resize((TILE, TILE), Image.LANCZOS)
        atlas.paste(tile, ((i % GRID) * TILE, (i // GRID) * TILE))
    atlas.save(ATLAS, optimize=True)
    print(f'{ATLAS.name}: {len(TEXTURES)} textures')


if __name__ == '__main__':
    build_atlas(sys.argv[1])
