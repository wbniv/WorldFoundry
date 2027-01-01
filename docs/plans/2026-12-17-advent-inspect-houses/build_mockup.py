"""Build inspect-houses.html: the planned camera and keys on the level's own models. Runs in the Blender container:

    task blend -- advent_24_buildings --no-open
    WF_CONTAINER_IMAGE=blender scripts/in-linux-container.sh bash -c 'cd /src && blender --background \\
        build-docker/blend/advent_24_buildings.blend --python docs/plans/2026-12-17-advent-inspect-houses/build_mockup.py'
"""
import base64
import gzip
import io
import json
import re
import sys
from pathlib import Path

import bpy
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / 'wflevels/advent_24_buildings'))
import layout as L  # noqa: E402

SKIP = re.compile(r'Star|Night|Tod|WinterSky|Smoke|SnowFlight|Flames|Candles|^Plain_|Focus|Lock|Card|Surprise|Windows|Lit|^Tree$|Room|Level|Forest')
TILE, COLS, ROWS = 128, 8, 5
tiles, verts, kinds = {}, [], []
for o in bpy.context.scene.objects:
    if o.type != 'MESH' or SKIP.search(o.name):
        continue
    m, me = o.matrix_world, o.data
    me.calc_loop_triangles()
    image = next((n.image for mt in me.materials if mt and mt.node_tree for n in mt.node_tree.nodes if n.type == 'TEX_IMAGE' and n.image), None)
    tile = 255
    if image:
        tile = tiles.setdefault(image.name, (len(tiles), image))[0]
    shade = me.color_attributes[0].data if me.color_attributes else None
    uv = me.uv_layers.active.data if image else None
    for t in me.loop_triangles:
        for li, vi in zip(t.loops, t.vertices):
            p = m @ me.vertices[vi].co
            if image:
                a, b = int(round(uv[li].uv[0] * 2048)), int(round(uv[li].uv[1] * 2048))
            else:
                r, g, bl = (int(round(min(1, c) * 255)) for c in (shade[li].color_srgb[:3] if shade else (.7, .7, .7)))
                a, b = (r << 7) | (g >> 1), bl
            verts += [int(round(p.x * 100)), int(round(p.y * 100)), int(round(p.z * 100)), max(-32768, min(32767, a)), max(-32768, min(32767, b))]
        kinds.append(tile)
assert len(tiles) <= COLS * ROWS, len(tiles)
atlas = np.zeros((ROWS * TILE, COLS * TILE, 4), np.float32)
atlas[..., 3] = 1
for k, image in tiles.values():
    copy = image.copy(); copy.scale(TILE, TILE)
    px = np.array(copy.pixels[:], np.float32).reshape(TILE, TILE, -1)
    if px.shape[2] == 3:
        px = np.dstack([px, np.ones((TILE, TILE, 1), np.float32)])
    atlas[(k // COLS) * TILE:(k // COLS + 1) * TILE, (k % COLS) * TILE:(k % COLS + 1) * TILE] = px
out = bpy.data.images.new('atlas', COLS * TILE, ROWS * TILE)
out.pixels = atlas.ravel()
out.filepath_raw, out.file_format = '/tmp/atlas.webp', 'WEBP'
out.save(quality=72)
mesh = np.array(verts, '<i2').reshape(-1, 5)
blob = gzip.compress(mesh.T.tobytes() + np.array(kinds, 'u1').tobytes(), 9)
shots = [[L.SHOTS[n][1][v][:3] for v in L.INSPECT_VIEWS] for n in range(1, 25)]
looks = [[[round(c, 2) for c in L.inspect_look(n, v)] for v in range(5)] for n in range(1, 25)]
page = (HERE / 'mockup-template.html').read_text()
for key, value in (('MESH', json.dumps(base64.b64encode(blob).decode())), ('ATLAS', json.dumps('data:image/webp;base64,' + base64.b64encode(Path('/tmp/atlas.webp').read_bytes()).decode())),
                   ('SHOTS', json.dumps(shots)), ('LOOKS', json.dumps(looks)), ('COUNT', str(len(kinds)))):
    page = page.replace(f'/*{key}*/0', value)
(HERE / 'inspect-houses.html').write_text(page)
print('MOCKUP', len(kinds), 'triangles', len(tiles), 'textures', len(page) // 1024, 'KB')
