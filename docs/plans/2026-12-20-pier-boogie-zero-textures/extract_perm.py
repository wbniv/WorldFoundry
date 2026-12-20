"""Export the reference PERM pages from the cooked Pier Boogie standalone.

Run from the repository root with Python, Pillow and NumPy. Pass an alternate
standalone as the first argument to inspect a different textured baseline.
"""
from pathlib import Path
from struct import unpack_from
import base64
import hashlib
import io
import json
import re
import subprocess
import sys

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
from audit_face_hand import chunks  # noqa: E402


def export(level=None):
    reference = '5c733a456:wflevels/mondriaan_cuckoo_village-standalone.iff'
    data = level.read_bytes() if level else subprocess.check_output(
        ['git', 'show', reference], cwd=ROOT)
    print(level.name if level else reference, hashlib.sha256(data).hexdigest())
    base = data.index(b'LVAS')
    end = base + 8 + unpack_from('<I', data, base + 4)[0]
    perm, = [(a, b) for tag, _, a, b in chunks(data, base + 8, end) if tag == b'PERM']
    print('PERM payload bytes', perm[1] - perm[0])
    assets = {unpack_from('<I', data, a)[0]: data[a+4:b]
              for tag, _, a, b in chunks(data, *perm) if tag == b'ASS\0'}
    table = assets[0x05ffffff]
    assert table.startswith(b'rmuv')
    for i in range(unpack_from('<I', table, 8)[0]):
        name, x, y, w, h = unpack_from('<34s4H', table, 12 + i*48)
        print(name.rstrip(b'\0').decode(), x, y, w, h)

    # Textile's native 16-bit payload has red in the high five colour bits.
    # Preserve its raw row order to match RMUV and the game's texture coordinates.
    names = {0x01ffffff: 'Perm', 0x01fffd00: 'Perm.miptex1'}
    for mip in range(1, 4):
        names[0x01fffd00 + mip] = f'Perm.miptex1.mip{mip}'
    images = {}
    total = 0
    for key, name in names.items():
        tga = assets[key]
        width, height, bits = unpack_from('<HHB', tga, 12)
        assert tga[:3] == b'\x00\x00\x02' and bits == 16
        pixels = np.frombuffer(tga, '<u2', offset=18).reshape(height, width)
        rgb = np.stack([(pixels >> shift) & 31 for shift in (10, 5, 0)], axis=-1)
        rgb = ((rgb * 255 + 15) // 31).astype('uint8')
        image = Image.fromarray(rgb)
        image.save(HERE / (name + '.png'))
        # The Markdown renderer sandboxes the viewer without filesystem access.
        # Use lossless WebP to keep its srcdoc below the 512 KiB embedding cap.
        stream = io.BytesIO()
        image.save(stream, 'WEBP', lossless=True, method=5)
        images[name + '.png'] = 'data:image/webp;base64,' + base64.b64encode(stream.getvalue()).decode()
        print(name, width, height, len(tga), 'bytes, nonzero texels', np.count_nonzero(pixels))
        total += len(tga)
    print('Five TGA assets, including headers', total)
    viewer = HERE / 'atlas.html'
    html, replacements = re.subn(r'^const images=.*;$', 'const images=' + json.dumps(images) + ';',
                                 viewer.read_text(), flags=re.MULTILINE)
    assert replacements == 1 and len(html.encode()) < 512 * 1024
    viewer.write_text(html)


if __name__ == '__main__':
    export(Path(sys.argv[1]) if len(sys.argv) > 1 else None)
