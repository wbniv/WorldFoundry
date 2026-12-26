"""The settings form that stands among the rings while the clock runs (wfprops::Host::live, FormPlace, FormLayers).

Plan docs/plans/2026-12-25-tourbillon-runtime-lighting.md, "The form: depth and opacity". What it looks like, and that the
level goes on, needs the engine: phase3-checks/ beside that plan.
"""
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]
GAME = ROOT / 'wfsource/source/game'


def test_live_changes_locks_layers_and_depth(tmp_path):
    subprocess.run(['cargo', 'build', '--release', '--offline', '--manifest-path', ROOT / 'wftools/wf_attr_edit/Cargo.toml'], check=True)
    exe = tmp_path / 'standing_form'
    subprocess.run(['c++', '-std=c++17', '-O1', '-I', ROOT / 'wfsource/source', '-I', ROOT / 'engine', ROOT / 'tests/standing_form_test.cpp',
                    *(GAME / name for name in ('runtime_property_ui.cc', 'runtime_settings_ui.cc', 'runtime_property_touch.cc', 'ui_font.cc', 'bitmap_text.cc')),
                    *(ROOT / 'engine' / name for name in ('runtime_properties.cpp', 'runtime_property_form.cpp', 'runtime_property_host.cpp')),
                    ROOT / 'wftools/wf_attr_edit/target/release/libwf_attr_edit.a', '-ldl', '-lpthread', '-lm', '-o', exe], check=True)
    assert subprocess.run([exe, GAME / 'ui-font.wfga'], check=True, capture_output=True, text=True).stdout == 'ok\n'


def test_a_backdrop_has_no_discard():
    """With one, the GPU cannot skip covered points: Showcase behind the open form fell to 20 fps in cast1's close-up."""
    source = (ROOT / "wfsource/source/gfx/glpipeline/backend_modern.cc").read_text()
    plain = source.split('const char* plain="', 1)[1].split('";', 1)[0]
    assert "discard" not in plain and "texture(" not in plain
    assert "drawProgram=writeDepth?_backdropProgram:_glyphProgram" in source
