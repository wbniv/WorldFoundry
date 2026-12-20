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
        std::cout << s.code << ' ' << s.strength << ' ' << s.gloss << ' ' << s.roughness << ' ' << s.relief << '\n';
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
        for (unsigned code : {wfshader::IMPA, wfshader::SKYI, wfshader::IMPA}) {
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
    ]
    assert result.stdout.count('DrawTriangle=3 ') == 3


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
