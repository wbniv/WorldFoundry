"""The colour matte: a level's frames clear to its Color matte's Background Color.

Mesh mattes plan, Verification 1 and 5 (docs/plans/2026-12-16-mesh-mattes.md). Until 2026-12-16 the
engine never read `Background Color`, so every level cleared to black. Pure text and
function tests: no Blender, no build, no display. The pixels themselves are checked by
docs/plans/2026-12-16-mesh-mattes/capture_backgrounds.py on the desktop engine.
"""
from __future__ import annotations

import ast
import os
import re
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SRC = REPO / "wfsource" / "source"
EXPORT_LEVEL = REPO / "wftools" / "wf_blender" / "export_level.py"


def _color_matte_names():
    """export_level.color_matte_names, loaded without bpy."""
    tree = ast.parse(EXPORT_LEVEL.read_text())
    fn = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "color_matte_names")
    scope = {"os": os, "SCHEMA_PATH_KEY": "wf_schema_path"}
    exec(compile(ast.Module(body=[fn], type_ignores=[]), str(EXPORT_LEVEL), "exec"), scope)
    return scope["color_matte_names"]


class _Obj(dict):
    def __init__(self, name, schema, **fields):
        super().__init__(wf_schema_path=f"//../../wfsource/source/oas/{schema}.oas", **fields)
        self.name = name


def test_exporter_finds_color_mattes_only():
    names = _color_matte_names()([
        _Obj("Sky", "matte", **{"wf_Matte Type": "Color"}),
        _Obj("Clouds", "matte", **{"wf_Matte Type": "Image"}),
        _Obj("Plain", "matte"),
        _Obj("Box", "platform", **{"wf_Matte Type": "Color"}),
        _Obj("Old", "matte", **{"wf_Matte Type": 1}),
    ])
    assert names == ["Sky", "Old"]


def test_exporter_refuses_a_second_color_matte():
    src = EXPORT_LEVEL.read_text()
    assert "colour_mattes = color_matte_names(objects)" in src
    assert re.search(r"if len\(colour_mattes\) > 1:\s*\n\s*return False, \(\"Export refused", src)


def test_matte_type_enum_matches_mesh_inc():
    labels = re.search(r'TYPEENTRYINT32\(Matte Type,[^"]*"([^"]+)"', (SRC / "oas" / "mesh.inc").read_text()).group(1)
    enum = re.search(r"enum\s*\{\s*(MATTE_TYPE_NONE=0,[^}]*)\}", (SRC / "game" / "actor.hp").read_text()).group(1)
    names = [e.strip() for e in enum.split(",") if e.strip()]
    assert [n.split("=")[0] for n in names] == ["MATTE_TYPE_" + l.upper() for l in labels.split("|")]


def test_display_scales_every_channel_by_255():
    body = re.search(r"Display::SetBackgroundColor\(const Color& color\)\s*\{(.*?)\n\}", (SRC / "gfx" / "display.hpi").read_text(), re.S).group(1)
    for ch in ("Red", "Green", "Blue"):
        assert f"color.{ch}() / 255.0" in body, ch


def test_level_load_applies_the_colour_on_gl_and_metal():
    game = (SRC / "game" / "game.cc").read_text()
    assert "_display->SetBackgroundColor( bg );" in game
    assert "RendererBackendGet().SetClearColor(" in game
    matte = (SRC / "game" / "matte.cc").read_text()
    assert "MatteType == MATTE_TYPE_COLOR" in matte and "theLevel->SetBackgroundColor" in matte
    metal = (SRC / "gfx" / "metal" / "backend_metal.mm").read_text()
    assert "MTLClearColorMake(0.0, 0.0, 0.0, 1.0);" not in metal.split("static MTLClearColor sClearColor")[1]
    assert metal.count("clearColor  = sClearColor;") == 3
