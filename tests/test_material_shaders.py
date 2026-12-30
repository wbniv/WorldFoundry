"""Blender-independent tests for the registry and C++ MSHD decoder."""
import importlib.util
from pathlib import Path
import struct
import subprocess

import pytest

ROOT = Path(__file__).resolve().parents[1]
GFX = ROOT / 'wfsource/source/gfx'
spec = importlib.util.spec_from_file_location('material_shaders', ROOT/'wftools/wf_blender/material_shaders.py')
sh = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sh)


def chunk(code, payload):
    return struct.pack('<4sI', sh.fourcc(code), len(payload)) + payload + bytes(-len(payload) % 4)


def paint(strength):
    return ({'wf_shader':'IMPA','wf_relief':'ridge.tga','wf_STRN':strength}, 2,'base.tga',1)


def read(data, count):
    mats = [dict(flags=2,tex='base.tga') for _ in range(count)]
    sh.decode(data, mats, 'panel')
    return [m.get('shader') for m in mats]


@pytest.fixture(scope='module')
def decoder(tmp_path_factory):
    folder = tmp_path_factory.mktemp('shader')
    src = folder/'decode.cc'
    src.write_text(r"""
#include "shader_slots.h"
#include <iostream>
#include <iterator>
int main(int argc, char** argv) {
    std::vector<unsigned char> bytes(std::istreambuf_iterator<char>(std::cin), {});
    std::vector<wfshader::Slot> slots;
    unsigned tag=0;
    if (!wfshader::decode(bytes.data(),bytes.size(),std::stoul(argv[1]),slots,tag)) return 1;
    for (const auto& s:slots)
        std::cout << s.code << ' ' << s.strength << ' ' << s.gloss << ' ' << s.roughness << ' ' << s.relief << (s.code == wfshader::METL ? std::string(s.other[0]) + ' ' + s.other[1] + ' ' + s.other[2] + ' '
            + std::to_string(s.group) : "") << '\n';
}
""")
    exe = folder/'decode'
    subprocess.run(['c++','-std=c++17','-I',GFX,src,'-o',exe],check=True)
    return lambda data,n: subprocess.run([exe,str(n)],input=data,capture_output=True)


def test_unsupported_backend_reports_each_active_shader_once(tmp_path):
    # Use the headless renderer's ordinary triangle counters and inherited
    # material binding. Interleave resets and repeated draws across frames.
    src = tmp_path / 'fallback.cc'
    src.write_text(r"""
#include <gfx/renderer_backend.hp>
RendererBackend* HeadlessBackendInstance();
int main() {
    auto& renderer = *HeadlessBackendInstance();
    wfshader::Binding paint;
    paint.code = wfshader::IMPA;
    renderer.SetMaterialShader({});
    renderer.SetMaterialShader(paint); // zero relief is deliberately disabled
    std::fprintf(stderr, "begin active draws\n");
    for (int frame = 0; frame < 3; ++frame) {
        for (unsigned code : {wfshader::IMPA, wfshader::SKYI, wfshader::WCOL, wfshader::WLIN, wfshader::METL, wfshader::IMPA}) {
            paint.code = code;
            paint.strength = 1.f;
            renderer.SetMaterialShader(paint);
            renderer.DrawTriangle({}, {}, {}, 0, 0, 1, nullptr);
            renderer.SetMaterialShader({});
        }
        renderer.EndFrame();
    }
}
""")
    exe = tmp_path / 'fallback'
    subprocess.run(['c++', '-std=c++17', '-DWF_TARGET_MACOS', '-I', GFX.parent,
                    src, ROOT/'engine/stubs/renderer_stub.cc', '-o', exe], check=True)
    result = subprocess.run([exe], check=True, capture_output=True, text=True)
    assert result.stderr.splitlines() == [
        'begin active draws',
        'IMPA unavailable for this backend, using STND',
        'SKYI unavailable for this backend, using STND',
        'WCOL unavailable for this backend, using STND',
        'WLIN unavailable for this backend, using STND',
        'METL unavailable for this backend, using STND',
    ]
    assert result.stdout.count('DrawTriangle=6 ') == 3


def test_unsupported_backend_reports_a_lamp_once_and_keeps_its_sun(tmp_path):
    # Metal inherits this. A lamp's colour and direction have already gone through SetDirLight, so a sun is what is left.
    src = tmp_path / 'lamps.cc'
    src.write_text(r"""
#include <gfx/renderer_backend.hp>
RendererBackend* HeadlessBackendInstance();
int main() {
    auto& renderer = *HeadlessBackendInstance();
    RBLamps none, one; one.lamps = 1; none.blockers = 1;
    renderer.SetLamps(none);
    std::fprintf(stderr, "begin lamps\n");
    for (int frame = 0; frame < 3; ++frame) { renderer.SetLamps(one); renderer.SetLamps(none); }
}
""")
    exe = tmp_path / 'lamps'
    subprocess.run(['c++', '-std=c++17', '-DWF_TARGET_MACOS', '-I', GFX.parent,
                    src, ROOT/'engine/stubs/renderer_stub.cc', '-o', exe], check=True)
    result = subprocess.run([exe], check=True, capture_output=True, text=True)
    assert result.stderr.splitlines() == ['begin lamps', 'Lamp unavailable for this backend, treating it as a sun']
    assert 'SetLamps' not in (GFX/'metal/backend_metal.mm').read_text()


def test_registry_and_default_path(monkeypatch):
    assert (GFX/'shader_codes.h').read_text() == sh.descriptor_header()
    assert sh.encode([({},2,'base.tga',1)],chunk,'panel') == b''
    data = sh.encode([paint(.5)],chunk,'panel')
    monkeypatch.setitem(sh.SHADERS,'IMPA','Peinture')
    assert data == sh.encode([paint(.5)],chunk,'panel')
    for code in ['RLF', 'RLF\0', 'IMPA ', 'éABC']:
        with pytest.raises(ValueError):
            sh.fourcc(code)


def test_ordered_slots_and_reordered_inputs(decoder):
    data = sh.encode([({},2,'base.tga',1),paint(.25),paint(.75)],chunk,'panel')
    assert data[:4] == b'MSHD' and data.count(b'RLF ') == 2
    payload = data[8:]
    slots = read(payload,3)
    assert slots[0] is None and [s['wf_STRN'] for s in slots[1:]] == [.25,.75]
    reordered = b''.join(chunk(code,b''.join(chunk(k,v) for k,v in reversed(list(sh.chunks(body)))))
                         for code,body in sh.chunks(payload))
    assert read(reordered,3) == slots
    result = decoder(reordered,3)
    assert result.returncode == 0
    assert result.stdout == decoder(payload,3).stdout
    assert [int(row.split()[1]) for row in result.stdout.splitlines()[1:]] == [16384,49152]
    defaults = chunk('IMPA',chunk('RLF ',b'ridge.tga'.ljust(256,b'\0')))
    assert decoder(defaults,1).stdout.split()[1:] == [b'39322',b'19661',b'52429',b'ridge.tga']


def test_both_readers_reject_invalid_records(decoder):
    payload = sh.encode([paint(.5)],chunk,'panel')[8:]
    bad = [payload[:-1],payload[:7],payload+payload,payload.replace(b'IMPA',b'FAKE'),
           payload.replace(b'RLF ',b'RLF\0'),payload.replace(b'GLOS',b'STRN'),
           payload.replace(b'ridge.tga',b'\0'*9),chunk('IMPA',b''),
           payload[:-4]+struct.pack('<I',65537),chunk('STND',bytes(4))]
    for record in bad:
        with pytest.raises(ValueError,match='panel MSHD slot'):
            read(record,1)
        assert decoder(record,1).returncode == 1


@pytest.mark.parametrize('flags,opacity',[(0,1),(6,1),(66,1),(130,1),(18,1),(2,.7)])
def test_incompatible_materials(flags,opacity):
    with pytest.raises(ValueError,match='panel MSHD slot 0'):
        sh.encode([(paint(.5)[0],flags,'base.tga',opacity)],chunk,'panel')


def test_sky_requires_prelit_and_keeps_pigment_at_zero_relief(decoder):
    sky = {'wf_shader': 'SKYI', 'wf_relief': 'skymarks.tga', 'wf_STRN': 0}
    data = sh.encode([(sky, 6, 'blue.tga', 1)], chunk, 'dome')[8:]
    mat = dict(flags=6, tex='blue.tga')
    sh.decode(data, [mat], 'dome')
    assert mat['shader']['wf_shader'] == 'SKYI'
    assert mat['shader']['wf_STRN'] == 0
    assert decoder(data, 1).returncode == 0
    for flags, alpha in [(2, 1), (6, .6), (6 | 16, 1)]:
        with pytest.raises(ValueError):
            sh.encode([(sky, flags, 'blue.tga', alpha)], chunk, 'dome')


def test_cel_body_leaves_other_slots_standard(decoder):
    body = {'wf_shader': 'CELB'}
    data = sh.encode([({}, 2, 'ink.tga', 1), (body, 2, 'fish.tga', 1)], chunk, 'fish')[8:]
    assert read(data, 2) == [None, body]
    assert decoder(data, 2).returncode == 0
    bad = chunk('CELB', chunk('STRN', bytes(4)))
    assert decoder(bad, 1).returncode != 0
    with pytest.raises(ValueError):
        read(bad, 1)


def test_watercolor_slots(decoder):
    wash, detail = {'wf_shader': 'WCOL'}, {'wf_shader': 'WLIN'}
    data = sh.encode([(wash, 0, '', 1), ({}, 0, '', 1),
                      (detail, 18, 'bird.tga', .5)], chunk, 'study')[8:]
    assert read(data, 3) == [wash, None, detail]
    assert decoder(data, 3).returncode == 0
    for tag in ('WCOL', 'WLIN'):
        bad = chunk(tag, chunk('STRN', bytes(4)))
        assert decoder(bad, 1).returncode != 0
        with pytest.raises(ValueError):
            read(bad, 1)


METAL = {'wf_shader': 'METL', 'wf_ALT1': 'code.tga', 'wf_ALT2': 'flat.tga', 'wf_relief': 'bumps.tga', 'wf_SHIN': .5, 'wf_GRUP': 3}


def test_metal_slots(decoder):
    plain = {'wf_shader': 'METL', 'wf_SHIN': 1.0, 'wf_GRUP': 0}
    slots = [(METAL, 18, 'gear.tga', 1), ({}, 2, 'base.tga', 1), ({'wf_shader': 'METL'}, 0, '', 1)]
    data = sh.encode(slots, chunk, 'gear')[8:]
    mats = [dict(flags=f, tex=t) for _, f, t, _ in slots]
    sh.decode(data, mats, 'gear')
    assert [m.get('shader') for m in mats] == [METAL, None, plain]
    rows = decoder(data, 3).stdout.decode().splitlines()
    assert rows[0].split()[1] == '32768' and rows[0].split()[4:] == ['code.tga', 'flat.tga', 'bumps.tga', '3']
    assert rows[2].split()[1] == '65536' and rows[2].split()[4:] == ['0']


def test_grain_directions_survive_the_file():
    import math
    axes = [(0, 0, 1), (0, 0, -1), (0, 1, 0), (0, -1, 0), (1, 0, 0), (-1, 0, 0)]
    turned = [(math.cos(a), 0, math.sin(a)) for a in [n * math.pi / 24 for n in range(48)]]
    for way in axes + turned + [(.6, -.48, -.64), (-.36, .48, -.8)]:
        pair = sh.encode_grain(way)
        assert any(pair) and all(0 <= c <= 65535 for c in pair)
        assert math.dist(sh.decode_grain(pair), way) < 1e-4, way
    assert sh.encode_grain((0, 0, 0)) == (0, 0) and sh.decode_grain((0, 0)) == (0, 0, 0)


def test_metal_rejects_what_it_cannot_draw(decoder):
    for flags, texture, opacity, extra in [
            (6, 'a.tga', 1, {}), (66, 'a.tga', 1, {}), (130, 'a.tga', 1, {}), (2, 'a.tga', .9, {}),
            (0, '', 1, {'wf_ALT1': 'b.tga'}), (0, '', 1, {'wf_relief': 'b.tga'}), (2, 'a.tga', 1, {'wf_GRUP': 4}),
            (2, 'a.tga', 1, {'wf_SHIN': 1.1})]:
        with pytest.raises(ValueError, match='gear MSHD slot 0'):
            sh.encode([({'wf_shader': 'METL', **extra}, flags, texture, opacity)], chunk, 'gear')
    good = sh.encode([(METAL, 2, 'gear.tga', 1)], chunk, 'gear')[8:]
    number = lambda code, value: chunk('METL', chunk(code, struct.pack('<I', value)))
    for bad in [good[:-4] + struct.pack('<I', 4), good.replace(b'ALT2', b'ALT1'), good.replace(b'bumps.tga', b'\0' * 9), good.replace(b'code.tga', b'\0' * 8),
                number('GRUP', 4), number('STRN', 65537), number('RLF ', 0)]:
        assert decoder(bad, 1).returncode == 1
        with pytest.raises(ValueError):
            read(bad, 1)


def test_emission_and_lightmap_slots(decoder):
    lamp = {'wf_shader': 'EMIS', 'wf_ESTR': 4.25}
    bake = {'wf_shader': 'LMAP', 'wf_lightmap': 'irradiance.tga'}
    data = sh.encode([(lamp, 4, '', 1), (bake, 2, 'base.tga', 1)], chunk, 'study')[8:]
    assert read(data, 2)[0] == lamp
    assert read(data, 2)[1]['wf_lightmap'] == 'irradiance.tga'
    for incompatible in (4, 16, 32, 64, 128):
        with pytest.raises(ValueError, match='LMAP requires'):
            sh.encode([(bake, 2 | incompatible, 'base.tga', 1)], chunk, 'study')
    result = decoder(data, 2)
    assert result.returncode == 0 and b'irradiance.tga' in result.stdout
    for bad in (b'', chunk('ESTR', struct.pack('<I', 16 * 65536 + 1)),
                chunk('ESTR', bytes(4)) * 2, chunk('XXXX', bytes(4))):
        record = chunk('EMIS', bad)
        assert decoder(record, 1).returncode != 0
        with pytest.raises(ValueError):
            read(record, 1)


def test_blender_uv2_seam_and_round_trip(tmp_path):
    import shutil

    if not shutil.which("blender"):
        pytest.skip("Requires Blender")
    check = tmp_path / "seam.py"
    check.write_text(r"""
import bpy
import sys
from pathlib import Path
sys.path.insert(0, str(Path(sys.argv[-1]) / 'wftools/wf_blender'))
# Only the operator code uses the schema extension. Mesh I/O is pure Python.
import types
sys.modules['wf_core'] = types.ModuleType('wf_core')
import export_level as wf

mesh = bpy.data.meshes.new('panel')
mesh.from_pydata([(0,0,0),(1,0,0),(1,1,0),(0,1,0)], [], [(0,1,2),(0,2,3)])
mesh.update()
obj = bpy.data.objects.new('panel', mesh)
mat = bpy.data.materials.new('stone')
mat.use_nodes = True
nodes = mat.node_tree.nodes
tex = nodes.new('ShaderNodeTexImage')
tex.image = bpy.data.images.new('stone.tga',16,16)
tex.image.filepath = '/tmp/stone.tga'
mat.node_tree.links.new(tex.outputs['Color'], nodes.get('Principled BSDF').inputs['Base Color'])
mat['wf_shader'] = 'LMAP'
mat['wf_lightmap'] = 'test.tga'
mesh.materials.append(mat)
uv = mesh.uv_layers.new(name='Base')
for loop in mesh.loops:
    uv.data[loop.index].uv = mesh.vertices[loop.vertex_index].co.xy
try:
    wf._encode_mesh_iff(obj, 'missing.iff')
except ValueError as exc:
    assert 'second UV' in str(exc), exc
else:
    raise AssertionError('missing UV2 accepted')
light = mesh.uv_layers.new(name='Bounced')
mesh.uv_layers.active_index = 1
for value,loop in zip(((.1,.1),(.4,.1),(.4,.4),(.6,.6),(.9,.9),(.6,.9)),light.data,strict=True):
    loop.uv=value
dest = Path(__file__).with_suffix('.iff')
dest.write_bytes(wf._encode_mesh_iff(obj,str(dest)))
verts,faces,uvs,_,mats = wf._load_mesh_iff(str(dest))
assert len(verts)==6 and len(faces)==2
assert mats[0]['shader']['wf_lightmap']=='test.tga'
assert len(set(uvs))==4 and len(set(mats[0]['uv2']))==6
light.data[3].uv = (1.25, .5)
try:
    wf._encode_mesh_iff(obj,'range.iff')
except ValueError as exc:
    assert 'UV2 outside' in str(exc), exc
else:
    raise AssertionError('UV2 outside atlas accepted')
""")
    subprocess.run(['blender', '-b', '--factory-startup', '-t', '2', '--python-exit-code', '1',
                    '-P', check, '--', ROOT], cwd=tmp_path, check=True, timeout=120)
