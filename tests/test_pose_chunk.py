"""CPU pose authoring, including the final Blender vertex remap."""
import math
import shutil
import struct
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
ADDON = ROOT / 'wftools/wf_blender'
sys.path.insert(0, str(ADDON))
import pose_chunk as pose
from mrph_chunk import find_chunk


def test_four_way_rounding_is_normalized_and_stable():
    influences = [(i, .35) for i in range(4)]
    assert pose.binding(reversed(influences)) == (0, 1, 2, 3, 64, 64, 64, 63)
    assert pose.binding([(6, .001), (4, 0)]) == (6, 0, 0, 0, 255, 0, 0, 0)
    for n in range(1, 5):
        for k in range(1, 73):
            raw = [(i, (1 + math.sin(k*i)) / 2) for i in range(n)]
            row = pose.binding(raw)
            assert sum(row[4:]) == 255
            assert row == pose.binding(reversed(raw))
            for i, weight in raw:
                assert abs(row[i+4] - 255*weight/sum(w for _, w in raw)) < 1


@pytest.mark.parametrize('bad', [[], [(0, 0)], [(1, -1)], [(0, float('nan'))], [(0, float('inf'))],
                                 [(30, 1)], [(-1, 1)], [(i, 1) for i in range(5)]])
def test_refuse_bad_influences(bad):
    with pytest.raises(ValueError):
        pose.binding(bad)


def test_channel_limit_and_sizes():
    joint = (-1, 0, 0, 0, 65536, 0, 0, 0, 65536, 0, 0, 0, 65536)
    row = pose.binding([(29, 1)]) + (0, -65536, 1, 32768)
    data = pose.encode([joint]*30, True, [row], True)
    assert struct.unpack_from('<4I', data) == (1, 1, 30, 3)
    assert len(data) == 16 + 52*30 + 24
    for args in [([joint]*31, True, [row]), ([], False, [()]), ([joint], True, [row]),
                 ([], True, []), ([], True, [(0,)*4]*32768), ([joint], True, [(0,)*4])]:
        with pytest.raises(ValueError):
            pose.encode(*args, False)
    for value in (math.nan, math.inf, -32769, 32768):
        with pytest.raises(ValueError):
            pose.fixed(value)


@pytest.mark.skipif(not shutil.which('blender') or not (ADDON / 'wf_core.so').exists(),
                    reason='needs Blender and the built wf_core add-on')
def test_seams_and_coincident_bindings(tmp_path):
    result = subprocess.run(['blender', '-b', '--factory-startup', '-t', '2', '--python-exit-code', '1',
                             '--python', str(ROOT/'tests/fixtures/pose_ray/seams.py'), '--', str(tmp_path)],
                            capture_output=True, text=True, timeout=150)
    assert result.returncode == 0, result.stdout + result.stderr
    model = (tmp_path/'seams.iff').read_bytes()
    vertices = list(struct.iter_unpack('<iiIiii', find_chunk(model, b'VRTX')))
    data = find_chunk(model, b'POSE')
    assert struct.unpack_from('<4I', data) == (1, len(vertices), 5, 2)
    start = 16 + 52*5
    records = []
    for i, (u, v, colour, x, y, z) in enumerate(vertices):
        if x == y == z == 0:
            joint = data[start + 8*i]
            wave = struct.unpack_from('<i', data, start + 8*len(vertices) + 16*i)[0]
            records.append((u, joint, wave))
    # Identical positions, in order: root, distinct offset, another joint and a UV seam.
    assert sorted(records) == [(0, 0, 0), (0, 0, 65536), (0, 1, 0), (32768, 0, 0)]
