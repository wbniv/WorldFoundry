"""Exercise the actual shared Rust validator and C++ instance editor."""
from oad_fixture import compile_actor
import json
from pathlib import Path
import subprocess
import pytest
ROOT=Path(__file__).resolve().parents[1]
@pytest.fixture(scope='session')
def tools():
    subprocess.run(['cargo','build','--release','--offline','--manifest-path',str(ROOT/'wftools/wf_attr_edit/Cargo.toml')],check=True)
def test_normalized_schema_reports_original_oad_indices(tools):
    oad = ROOT/'wfsource/source/oas/plantedtanksettings.oad'
    schema = json.loads(subprocess.check_output([ROOT/'wftools/wf_attr_edit/target/release/catalog',oad]))
    raw = oad.read_bytes()
    for field in schema['fields']:
        offset = 80 + field['index'] * 1491
        name = raw[offset + 1:offset + 65].split(b'\0', 1)[0].decode()
        assert field['key'] == name
    assert next(f['index'] for f in schema['fields'] if f['key'] == 'Hold seconds') > 0

def test_real_core_edit_isolation_and_readback(tools,tmp_path):
    actor = compile_actor(tmp_path, "plantedtanksettings")
    binary = tmp_path / "check"
    subprocess.run(['c++','-std=c++17','-I'+str(ROOT/'engine'),str(ROOT/'tests/object_property_core_test.cpp'),str(ROOT/'engine/runtime_properties.cpp'),str(ROOT/'engine/runtime_property_form.cpp'),str(ROOT/'engine/runtime_property_host.cpp'),str(ROOT/'engine/runtime_oad_adapter.cpp'),str(ROOT/'wftools/wf_attr_edit/target/release/libwf_attr_edit.a'),'-ldl','-lpthread','-lm','-o',str(binary)],check=True)
    # The second argument feeds the slider-steps cases (docs/plans/2026-12-03-slider-up-down-steps.md).
    subprocess.run([binary,actor,ROOT/'wfsource/source/oas/fieldtypes.oad'],check=True)

def test_colour_text_and_notes_ui(tools,tmp_path):
    exe=tmp_path/'controls'
    subprocess.run(['c++','-std=c++17','-I'+str(ROOT/'wfsource/source'),str(ROOT/'tests/runtime_property_controls_test.cpp'),str(ROOT/'wfsource/source/game/runtime_property_ui.cc'),str(ROOT/'wfsource/source/game/runtime_settings_ui.cc'),str(ROOT/'wfsource/source/game/runtime_property_touch.cc'),str(ROOT/'wfsource/source/game/ui_font.cc'),str(ROOT/'wfsource/source/game/bitmap_text.cc'),str(ROOT/'engine/runtime_properties.cpp'),str(ROOT/'engine/runtime_property_form.cpp'),str(ROOT/'engine/runtime_property_host.cpp'),str(ROOT/'wftools/wf_attr_edit/target/release/libwf_attr_edit.a'),'-ldl','-lpthread','-lm','-o',str(exe)],check=True)
    subprocess.run([exe,tmp_path],check=True)
