"""Exercise the real Python writers and C++ loader together, without Blender."""
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'wftools/wf_blender'))
import mrph_chunk
import pose_chunk as pose


def chunk(tag, data):
    assert len(data) % 4 == 0
    return struct.pack('<4sI', tag, len(data)) + data


def models():
    unit = 65536
    points = [(2, 0, 0), (2, 1, 0), (0, 0, 0)]
    mesh = chunk(b'VRTX', b''.join(struct.pack('<iiIiii', 0, 0, 0x804020, x*unit, y*unit, z*unit)
                                   for x, y, z in points))
    mesh += chunk(b'MATL', struct.pack('<iI256s', 1, 0xffffff, b''))
    mesh += chunk(b'FACE', struct.pack('<hhhh', 0, 1, 2, 0))
    morph = chunk(b'MRPH', mrph_chunk.encode(['lift'], [[(0, 0, 1), (0, 0, 0), (0, 0, 0)]],
                                            [[(0, 0, 0)]*3], 3))
    x, y, z = (unit, 0, 0), (0, unit, 0), (0, 0, unit)
    # The child's local X points along mesh Z. Its pivot is one unit off the root.
    joints = [(-1, 0, 0, 0, *x, *y, *z), (0, *x, *z, *x, *y)]
    skin = [pose.binding(row) for row in [[(1, 1)], [(0, 2), (1, 1)], [(0, 1)]]]
    wave = [(0, 0, unit//2, unit//4), (0, 0, 0, 0), (0, 0, 0, 0)]
    rows = [s + w for s, w in zip(skin, wave)]
    data = pose.encode(joints, True, rows, True)
    full = chunk(b'POSE', data)
    yield 'all', mesh + morph + full
    yield 'joint', mesh + chunk(b'POSE', pose.encode(joints, False, skin, False))
    yield 'wave', mesh + chunk(b'POSE', pose.encode([], True, wave, False))
    yield 'joint-wave', mesh + chunk(b'POSE', pose.encode(joints, True, rows, False))
    yield 'morph-joint', mesh + chunk(b'POSE', pose.encode(joints, False, skin, True)) + morph
    yield 'morph-wave', mesh + morph + chunk(b'POSE', pose.encode([], True, wave, True))
    yield 'missing', mesh + full
    yield 'duplicate', mesh + morph + full + full
    yield 'duplicate-morph', mesh + morph + morph + full
    yield 'bad-morph', mesh + chunk(b'MRPH', bytes(12)) + full
    yield 'conflict', mesh + morph + full + chunk(b'DFRM', bytes(16))
    yield 'truncated', mesh + morph + chunk(b'POSE', data[:-4])
    for name, offset, value in [('version', 0, 2), ('vertices', 4, 4), ('joint-count', 8, 31),
                                ('flags', 12, 7), ('parent', 16, 1), ('axis', 32, 0),
                                ('handedness', 64, -unit), ('index', 120, 2), ('weight', 124, 254)]:
        bad = bytearray(data)
        struct.pack_into('<i', bad, offset, value)
        yield name, mesh + morph + chunk(b'POSE', bad)


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as folder:
        paths = []
        for name, model in models():
            path = Path(folder) / name
            path.write_bytes(chunk(b'MODL', model))
            paths.append(path)
        subprocess.run([sys.argv[1], *paths], check=True)
