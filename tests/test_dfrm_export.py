"""DFRM v1 export round trip, and the reference maths against the tail-rig mockup.

The exporter (wftools/wf_blender/export_level.py, ``wf_dfrm_rig``) gathers
bones, weights and sampled actions from Blender and hands them to
dfrm_chunk.build_chunk; these tests build the same inputs for a synthetic
35-ring tail without Blender. Clip frames go through the exporter's own path:
a joint rotation matrix (what Blender's matrix_basis gives) -> decompose ->
int16 centidegrees. docs/plans/2026-10-16-saltwater-seahorses.md, E1 and E6.
"""
from __future__ import annotations

import json
import hashlib
import ast
import math
import random
import re
import shutil
import struct
import subprocess
import sys
import types
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'wftools' / 'wf_blender'))
sys.path.insert(0, str(ROOT / 'wflevels' / 'aquarium_tanks'))
import dfrm_chunk as dc  # noqa: E402
import dfrm_ref  # noqa: E402

N = 35
CHAIN = [f'tail_{i:02d}' for i in range(N)]
XF = ['head', 'eye_l', 'eye_r']


def synthetic_tail():
    """35 bones hanging down -Z from the origin, ventral +X; 8 vertices per ring.

    Each ring vertex is weighted 0.7 to its own bone and 0.3 to a neighbour, so
    the binding must pick the max-weight bone. Head vertices blend 'head' with
    tail_34; one vertex has no rig group and one has no group at all.
    """
    d, v = (0.0, 0.0, -1.0), (1.0, 0.0, 0.0)
    lengths = [dfrm_ref.LEN[i] * dfrm_ref.MM for i in range(N)]
    chain, positions, weights, expected = [], [], [], []
    z = 0.0
    for i in range(N):
        head, tail = (0.0, 0.0, z), (0.0, 0.0, z - lengths[i])
        chain.append({'head': head, 'tail': tail, 'z_axis': v, 'limits': dfrm_ref.LIM(i)})
        half = dfrm_ref.WID[i] / 2 * dfrm_ref.MM
        for end in (0.0, 1.15 * lengths[i]):
            for sx, sy in ((1, 1), (-1, 1), (-1, -1), (1, -1)):
                positions.append((sx * half, sy * half, z - end))
                other = CHAIN[i + 1] if i + 1 < N else CHAIN[i - 1]
                weights.append({CHAIN[i]: 0.7, other: 0.3})
                expected.append((dc.ON_SAMPLE, i))
        z -= lengths[i]
    for w in (0.8, 0.5):
        positions.append((0.05, 0.0, 0.6 + w))
        weights.append({'head': w, CHAIN[-1]: 0.1})
        expected.append((dc.ON_TRANSFORM, 0))
    positions.append((0.2, 0.0, 0.3)); weights.append({'pectoral': 1.0}); expected.append((dc.NONE, 0))
    positions.append((0.2, 0.1, 0.3)); weights.append({}); expected.append((dc.NONE, 0))
    transforms = [{'pivot': (0.0, 0.0, 0.6), 'axis': (0.0, 1.0, 0.0), 'lo': -30.0, 'hi': 30.0},
                  {'pivot': (0.03, 0.02, 0.7), 'axis': (0.0, 0.0, 1.0), 'lo': -40.0, 'hi': 40.0},
                  {'pivot': (0.03, -0.02, 0.7), 'axis': (0.0, 0.0, 1.0), 'lo': -40.0, 'hi': 40.0}]
    return chain, positions, weights, expected, transforms


def authored_clips():
    """Known joint angles, and the frames the exporter derives from their matrices."""
    rng = random.Random(7)
    truth, clips = {}, []
    for name, loop, count in (('curl', False, 12), ('sway', True, 30)):
        rows, frames = [], []
        for k in range(count):
            row = []
            for i in range(N):
                ven, dor, lat, tw = dfrm_ref.LIM(i)
                row += [rng.uniform(-dor, ven), rng.uniform(-lat, lat), rng.uniform(-tw, tw)]
            row += [rng.uniform(-30, 30), rng.uniform(-40, 40), rng.uniform(-40, 40)]
            rows.append(row)
            frame = []
            for i in range(N):
                frame += dc.decompose(dc.compose(*row[3 * i:3 * i + 3]))
            frame += [dc.angle_about_x(dc.rx(math.radians(a))) for a in row[3 * N:]]
            frames.append(frame)
        truth[name] = rows
        clips.append({'name': name, 'loop': loop, 'frames': frames})
    return truth, clips


@pytest.fixture(scope='module')
def exported():
    chain, positions, weights, expected, transforms = synthetic_tail()
    bindings = dc.bind_vertices(weights, CHAIN, XF)
    truth, clips = authored_clips()
    payload = dc.build_chunk(chain, positions, bindings, transforms, clips)
    return {'payload': payload, 'decoded': dc.decode(payload), 'positions': positions, 'expected': expected,
            'truth': truth, 'chain': chain}


def test_v2_curves_round_trip_and_independent_clip():
    chains = []
    positions = []
    bindings = []
    for c in range(3):
        chain = []
        for i in range(2):
            chain.append({'head': (c * 3, 0, -i), 'tail': (c * 3, 0, -i - 1),
                          'z_axis': (1, 0, 0), 'limits': (90, 90, 90, 90)})
            positions.append((c * 3 + .25, 0, -i))
            bindings.append((dc.ON_SAMPLE, 2 * c + i, 1.0))
        chains.append(chain)
    row = [0.0] * 18
    row[6] = 60.0  # first joint of the second curve only
    clips = [{'name': 'bend', 'frames': [row]}]
    chunk = dc.build_chunk_curves(chains, positions, bindings, clips=clips, knots=(0, 1))
    decoded = dc.decode(chunk)
    assert decoded['version'] == 2
    assert [(c['first'], c['count']) for c in decoded['curves']] == [(0, 2), (2, 2), (4, 2)]
    assert [i[1] for i in decoded['influences']] == list(range(6))
    assert decoded['frames'][0] == row
    rig = dfrm_ref.Rig(decoded, positions, [])
    block = [0.0] * 52
    for c in range(3):
        block[40 + 4 * c] = 1.0
    baseline = dfrm_ref.evaluate(rig, block, 3.0)
    block[45], block[46] = 1.0, 2.0
    posed = dfrm_ref.evaluate(rig, block, 3.0)
    assert posed['positions'][:2] == baseline['positions'][:2]
    assert posed['positions'][4:] == baseline['positions'][4:]
    assert posed['positions'][2:4] != baseline['positions'][2:4]
    block[45] = 0.0
    block[44] = .02
    small = dfrm_ref.evaluate(rig, block, 3.0)
    root = decoded['curves'][1]['root']
    for before, after in zip(baseline['positions'][2:4], small['positions'][2:4]):
        assert max(abs(after[k] - (root[k] + .02 * (before[k] - root[k]))) for k in range(3)) < 1e-12
    assert small['positions'][:2] == baseline['positions'][:2]
    assert small['positions'][4:] == baseline['positions'][4:]
    block[44] = 0.01
    assert dfrm_ref.evaluate(rig, block, 3.0)['status'] == 3


def test_single_curve_entry_point_is_identical(exported):
    chain, positions, weights, _, transforms = synthetic_tail()
    bindings = dc.bind_vertices(weights, CHAIN, XF)
    _, clips = authored_clips()
    assert dc.build_chunk_curves([chain], positions, bindings, transforms, clips) == exported['payload']
    # Generated from the pre-v2 writer at the worktree's parent commit.
    assert hashlib.sha256(exported['payload']).hexdigest() == '4f53bb3b9d7fd08c07de5bfc8dba5618641dd724cf5d307252353c7ae4c3e089'


@pytest.mark.parametrize('raw', ['not-json', '[]', '[[]]', '[["a"]]',
                                 '[["a", "a"]]', '[["a", "missing"]]',
                                 '[["a", "head"]]'])
def test_multicurve_bone_list_rejects_invalid_input(raw):
    with pytest.raises(ValueError, match='wf_dfrm_curves'):
        dc.parse_curve_names(raw, {'a', 'head'})


def test_blender_collector_gathers_multicurve_bindings():
    """Exercise the actual collector with a small armature-like fixture."""
    path = ROOT / 'wftools/wf_blender/export_level.py'
    module = ast.parse(path.read_text())
    function = next(n for n in module.body if isinstance(n, ast.FunctionDef) and n.name == '_collect_dfrm_rig')
    code = compile(ast.Module(body=[function], type_ignores=[]), str(path), 'exec')
    ns = {'_dfrm_module': lambda: dc, '_dfrm_limits': lambda p, n: (90, 90, 90, 90)}
    exec(code, ns)

    class Identity:
        col = [(1, 0, 0), (0, 1, 0), (1, 0, 0)]
        def inverted(self): return self
        def to_3x3(self): return self
        def __matmul__(self, other): return other

    names = [['a0', 'a1'], ['b0', 'b1']]
    flat = sum(names, [])
    bones = {}
    class Bone(types.SimpleNamespace):
        def __contains__(self, key): return False
    for i, name in enumerate(flat):
        x, z = i // 2, -(i % 2)
        bones[name] = Bone(head_local=(x, 0, z), tail_local=(x, 0, z - 1), matrix_local=Identity())
    arm = types.SimpleNamespace(matrix_world=Identity(), data=types.SimpleNamespace(bones=bones),
                                pose=types.SimpleNamespace(bones={n: {} for n in flat}), animation_data=None)
    class Obj(dict): pass
    obj = Obj(wf_dfrm_curves=json.dumps(names))
    obj.modifiers = [types.SimpleNamespace(type='ARMATURE', object=arm)]
    obj.parent = None
    obj.matrix_world = Identity()
    obj.vertex_groups = [types.SimpleNamespace(index=i, name=n) for i, n in enumerate(flat)]
    obj.data = types.SimpleNamespace(vertices=[types.SimpleNamespace(groups=[types.SimpleNamespace(group=i, weight=1)])
                                               for i in range(4)])
    rig = ns['_collect_dfrm_rig'](obj)
    assert [len(c) for c in rig['chains']] == [2, 2]
    assert [(k, i) for k, i, _ in rig['bindings']] == [(dc.ON_SAMPLE, i) for i in range(4)]
    positions = [(0.1, 0, 0), (0.1, 0, -1), (1.1, 0, 0), (1.1, 0, -1)]
    chunk = dc.build_chunk_curves(rig['chains'], positions, rig['bindings'], rig['transforms'], rig['clips'])
    assert dc.decode(chunk)['version'] == 2


def test_angles_round_trip_within_a_hundredth_of_a_degree(exported):
    dec = exported['decoded']
    worst = 0.0
    for clip, name in zip(dec['clips'], ('curl', 'sway')):
        assert clip['hash'] == dc.fnv1a(name) and clip['fps'] == dc.FPS
        for k, row in enumerate(exported['truth'][name]):
            got = dec['frames'][clip['first'] + k]
            worst = max(worst, max(abs(a - b) for a, b in zip(got, row)))
    assert worst < 0.01, worst
    assert [c['loop'] for c in dec['clips']] == [False, True]
    assert [c['frames'] for c in dec['clips']] == [12, 30]


def test_influence_count_equals_vertex_count_and_binds_max_weight(exported):
    dec = exported['decoded']
    assert len(dec['influences']) == len(exported['positions'])
    assert [(k, i) for k, i, *_ in dec['influences']] == exported['expected']
    head = [inf for inf in dec['influences'] if inf[0] == dc.ON_TRANSFORM]
    assert [round(inf[2], 4) for inf in head] == [0.8, 0.5]


def test_offsets_put_every_ring_vertex_back_at_rest(exported):
    dec = exported['decoded']
    cv = dec['curves'][0]
    joints = [cv['root']]
    for s in dec['samples']:
        joints.append([joints[-1][k] + cv['d'][k] * s['length'] for k in range(3)])
    s_axis = dc._cross(cv['v'], cv['d'])
    for p, (kind, i, a, b, c) in zip(exported['positions'], dec['influences']):
        if kind == dc.ON_SAMPLE:
            q = [joints[i][k] + a * cv['d'][k] + b * cv['v'][k] + c * s_axis[k] for k in range(3)]
            assert max(abs(x - y) for x, y in zip(p, q)) < 5e-5


def test_header_tables_and_limits(exported):
    dec, payload = exported['decoded'], exported['payload']
    assert dec['version'] == 1 and dec['flags'] == 0
    cv = dec['curves'][0]
    assert cv['count'] == N and cv['knots'] == [0, 6, 12, 18, 24, 30, 34]
    stride = 3 * N + 3
    assert len(payload) == 32 + 52 + 16 * N + 28 * 3 + 16 * len(exported['positions']) + 16 * 2 + \
        (2 * stride * 42 + 3) // 4 * 4
    for i, s in enumerate(dec['samples']):
        assert s['limits'] == [round(x, 2) for x in dfrm_ref.LIM(i)]
        assert abs(s['length'] - dfrm_ref.LEN[i] * dfrm_ref.MM) < 2e-5
        assert abs(s['half_width'] - dfrm_ref.WID[i] / 2 * dfrm_ref.MM) < 2e-5   # widest bound vertex


def test_decompose_inverts_the_engine_joint_rotation():
    rng = random.Random(3)
    for _ in range(2000):
        f, lat, t = rng.uniform(-80, 80), rng.uniform(-80, 80), rng.uniform(-80, 80)
        assert max(abs(a - b) for a, b in zip(dc.decompose(dc.compose(f, lat, t)), (f, lat, t))) < 1e-9


def test_joint_rotation_matches_the_engine_fk_convention():
    """compose() applied to the bone axes equals dfrm_ref's rot() sequence (the engine's FK)."""
    f, lat, t = 23.0, -11.0, 7.0
    m = dc.compose(f, lat, t)
    d, v, s = [0, 1, 0], [0, 0, 1], [-1, 0, 0]          # bone Y, Z, -X
    d, v = dfrm_ref.rot(d, v, math.radians(f))
    d, s = dfrm_ref.rot(d, s, math.radians(lat))
    v, s = dfrm_ref.rot(v, s, math.radians(t))
    col = lambda j: [m[0][j], m[1][j], m[2][j]]          # noqa: E731
    for got, want in ((col(1), d), (col(2), v), ([-x for x in col(0)], s)):
        assert max(abs(a - b) for a, b in zip(got, want)) < 1e-12


def test_bent_bind_pose_is_rejected():
    chain, positions, weights, _expected, transforms = synthetic_tail()
    chain[10] = dict(chain[10], z_axis=(0.9, 0.1, 0.0))
    with pytest.raises(ValueError, match='bind pose must be straight'):
        dc.build_chunk(chain, positions, dc.bind_vertices(weights, CHAIN, XF), transforms)


def test_angle_outside_int16_centidegrees_is_rejected():
    chain, positions, weights, _expected, transforms = synthetic_tail()
    frame = [400.0] + [0.0] * (3 * N + 2)
    with pytest.raises(ValueError, match='centidegrees'):
        dc.build_chunk(chain, positions, dc.bind_vertices(weights, CHAIN, XF), transforms,
                       [{'name': 'bad', 'loop': False, 'frames': [frame]}])


MOCKUP = ROOT / 'docs' / 'plans' / '2026-10-16-saltwater-seahorses' / 'tail-rig.html'


@pytest.mark.skipif(shutil.which('node') is None, reason='node is not installed')
def test_reference_expansion_matches_the_mockup_javascript():
    """dfrm_ref's expansion and FK against tail-rig.html's own interp/expand/fk."""
    html = MOCKUP.read_text()
    js = html[html.index('const N = 35'):html.index('// ── Body silhouette')]
    js += '''
const out = {};
for (const k of %s) { const P = PRESETS[k];
  const st = {f: P.f, l: zero7(), t: zero7(), pitch: P.pitch, mode: P.wrap.mode, start: P.wrap.start, r: P.wrap.r, p: P.wrap.p};
  const A = expand(st, {}); const K = fk(A, P.pitch); out[k] = {F: A.F, L: A.L, T: A.T, P: K.P}; }
console.log(JSON.stringify(out));
''' % json.dumps(list(dfrm_ref.PRESETS))
    mock = json.loads(subprocess.run(['node', '-e', js], check=True, capture_output=True, text=True).stdout)
    for name, (_f, pitch, _wrap) in dfrm_ref.PRESETS.items():
        pos, faces, payload = dfrm_ref.strand(pitch=pitch)
        rig = dfrm_ref.Rig(dc.decode(payload), dfrm_ref.quantized(pos), faces)
        ref = dfrm_ref.evaluate(rig, dfrm_ref.preset_block(name), 0.0)
        for got, want in zip(ref['angles'], (mock[name]['F'], mock[name]['L'], mock[name]['T'])):
            assert max(abs(a - b) for a, b in zip(got, want)) < 0.05, name      # degrees; data is 16.16
        joints_mm = [[x / dfrm_ref.MM for x in j] for j in ref['joints']]
        assert max(abs(a - b) for j, m in zip(joints_mm, mock[name]['P']) for a, b in zip(j, m)) < 0.1, name


@pytest.mark.skipif(not shutil.which('blender'), reason='requires Blender')
def test_sampling_restores_seahorse_pose_and_bounds(tmp_path):
    """Mesh planning samples clips before BOX3 is read from the evaluated mesh."""
    probe = tmp_path / 'sample.py'
    probe.write_text("""
import sys
import types
import bpy
from pathlib import Path

root = Path(sys.argv[-1])
sys.path[:0] = [str(root / 'wflevels/aquarium_tanks'), str(root / 'wftools/wf_blender')]
# The rig collector needs no compiled schema editor.
sys.modules['wf_core'] = types.ModuleType('wf_core')
import seahorse
import export_level

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.fps = seahorse.FPS
source = seahorse.body('f')
mesh = bpy.data.meshes.new('body')
mesh.from_pydata(source.vertices, [], source.faces)
mesh.update()
body = bpy.data.objects.new('body', mesh)
scene.collection.objects.link(body)
seahorse.add_vertex_groups(body, source)
bpy.context.view_layer.update()
rig, actions = seahorse.armature(bpy, 'rig', body)
scene.frame_set(3, subframe=0.25)

def state():
    bpy.context.view_layer.update()
    ad = rig.animation_data
    return (scene.frame_current, scene.frame_subframe, ad.action, ad.use_nla,
            [tuple(b.rotation_quaternion) for b in rig.pose.bones],
            [tuple(corner) for corner in body.bound_box])

before = state()
clips = export_level._collect_dfrm_rig(body)['clips']
assert [clip['name'] for clip in clips] == sorted(actions)
assert state() == before, 'clip sampling changed the rest pose or bounds'

# Also preserve a manually posed rig if sampling stops partway through.
rig.pose.bones[0].rotation_quaternion = (0.8, 0.6, 0, 0)
posed = state()
assert posed[-1] != before[-1]
def interrupt(matrix):
    raise RuntimeError('interrupted sample')
export_level._dfrm_module().decompose = interrupt
try:
    export_level._collect_dfrm_rig(body)
except RuntimeError as exc:
    assert str(exc) == 'interrupted sample'
else:
    raise AssertionError('expected a sampling error')
assert state() == posed, 'failed export changed the authored pose or bounds'
""")
    subprocess.run(['blender', '-b', '--factory-startup', '-t', '2',
                    '--python-exit-code', '1', '-P', str(probe), '--', str(ROOT)], check=True)
