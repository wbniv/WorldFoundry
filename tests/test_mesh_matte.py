"""Matte Type Mesh: a matte that draws a mesh round the camera, behind the world.

docs/plans/2026-12-16-mesh-mattes.md, step 3. The compositor's matte pass is exercised in
tests/test_translucent_queue.py; this file covers the exporter, the class definition and the
level's ordering rule.
"""
from __future__ import annotations

import ast
import os
import re
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SRC = REPO / "wfsource" / "source"
EXPORT_LEVEL = REPO / "wftools" / "wf_blender" / "export_level.py"


def _is_mesh_matte():
    """export_level.is_mesh_matte, loaded without bpy."""
    tree = ast.parse(EXPORT_LEVEL.read_text())
    fn = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "is_mesh_matte")
    scope = {"os": os, "SCHEMA_PATH_KEY": "wf_schema_path"}
    exec(compile(ast.Module(body=[fn], type_ignores=[]), str(EXPORT_LEVEL), "exec"), scope)
    return scope["is_mesh_matte"]


def _meshless():
    """export_level.meshless_mesh_matte_names (with is_mesh_matte), loaded without bpy."""
    tree = ast.parse(EXPORT_LEVEL.read_text())
    fns = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in ("is_mesh_matte", "meshless_mesh_matte_names")]
    scope = {"os": os, "SCHEMA_PATH_KEY": "wf_schema_path"}
    exec(compile(ast.Module(body=fns, type_ignores=[]), str(EXPORT_LEVEL), "exec"), scope)
    return scope["meshless_mesh_matte_names"]


class _Named(dict):
    def __init__(self, name, schema, polygons, **fields):
        super().__init__(wf_schema_path=f"//{schema}.oad", **fields)
        self.name = name
        self.data = type("Mesh", (), {"polygons": polygons})() if polygons is not None else None


def test_exporter_refuses_a_mesh_matte_with_no_faces():
    names = _meshless()([
        _Named("Sky", "matte", [1, 2], **{"wf_Matte Type": "Mesh"}),
        _Named("Empty", "matte", [], **{"wf_Matte Type": "Mesh"}),
        _Named("Bare", "matte", None, **{"wf_Matte Type": "Mesh"}),
        _Named("Colour", "matte", None, **{"wf_Matte Type": "Color"}),
    ])
    assert names == ["Empty", "Bare"]
    src = EXPORT_LEVEL.read_text()
    assert re.search(r"meshless = meshless_mesh_matte_names\(objects\)\s*\n\s*if meshless:\s*\n\s*return False, \(\"Export refused", src)


def _obj(schema, **fields):
    return {"wf_schema_path": f"//../../wfsource/source/oas/{schema}.oad", **fields}


def test_exporter_recognises_mesh_mattes_only():
    is_mesh_matte = _is_mesh_matte()
    assert is_mesh_matte(_obj("matte", **{"wf_Matte Type": "Mesh"}))
    assert is_mesh_matte(_obj("matte", **{"wf_Matte Type": 3}))
    assert not is_mesh_matte(_obj("matte", **{"wf_Matte Type": "Color"}))
    assert not is_mesh_matte(_obj("matte"))
    assert not is_mesh_matte(_obj("platform", **{"wf_Matte Type": "Mesh"}))


def test_exporter_writes_model_type_matte_for_a_mesh_matte():
    src = EXPORT_LEVEL.read_text()
    assert "if has_mesh and model_type == 1 and is_mesh_matte(obj):\n            model_type = 5" in src
    assert '{1: "Mesh", 5: "Matte"}' in src


def test_mesh_matte_fields_show_for_matte_type_mesh():
    mesh_inc = (SRC / "oas" / "mesh.inc").read_text()
    assert 'TYPEENTRYINT32(Matte Type,,0,3,1,"None|Color|Image|Mesh"' in mesh_inc
    assert re.search(r'TYPEENTRYFIXED32\(Distance,.*"ModelType == 5 && \(MatteType==2 \|\| MatteType==3\)"\)', mesh_inc)
    actor_inc = (SRC / "oas" / "actor.inc").read_text()
    assert re.search(r'TYPEENTRYFILENAME\(Mesh Name,.*\(ModelType==5 && MatteType==3\)', actor_inc)


def test_the_mesh_page_layout_does_not_move():
    """Matte Type stays one int32 with the same neighbours, so no built level needs rebuilding."""
    ht = (SRC / "oas" / "mesh.ht").read_text()
    fields = re.findall(r"^\s*(?:int32|fixed32|uint32|char|packedAssetID|int16|int8)\s+(\w+)", ht, re.M)
    at = fields.index("MatteType")
    assert fields[at - 2:at + 4] == ["AnimationMailbox", "VisibilityMailbox", "MatteType", "BackgroundColor",
                                     "DebugBackgroundColor", "Distance"]


def test_mattes_draw_farthest_first_and_equal_distances_keep_level_order():
    body = re.search(r"Level::AddMeshMatte\(Actor\* matte\)\s*\{(.*?)\n\}", (SRC / "game" / "level.cc").read_text(), re.S).group(1)
    # Insert after every matte at least as far: descending Distance, stable for ties.
    assert "GetDistance() >= distance" in body and "_meshMattes.insert(at, matte)" in body


def test_mesh_mattes_are_drawn_once_after_the_solid_world_and_skipped_in_the_rooms():
    src = (SRC / "game" / "level.cc").read_text()
    scene = re.search(r"Level::RenderScene\(\)\s*\{(.*?)\n\}", src, re.S).group(1)
    begin = scene.index("_camera->RenderBegin();")
    # After the first room's solid faces, so the GPU skips the covered sky; before RenderEnd draws the translucent ones.
    assert scene.index("ListIter(ROOM_OBJECT_LIST_RENDER)", begin) < scene.index("RenderMeshMattes();", begin) < scene.index("_camera->RenderEnd();", begin)
    assert "actor->isVisible() && !IsMeshMatte(actor)" in scene
    passes = re.search(r"Level::RenderMeshMattes\(\)\s*\{(.*?)\n\}", src, re.S).group(1)
    assert "backend.SetMattePass(true)" in passes and "backend.SetMattePass(false)" in passes
    assert "attributes.SetPosition(eye)" in passes and "attributes.SetPosition(authored)" in passes


def test_mattes_land_only_where_nothing_solid_was_drawn():
    """Drawn after the world, a matte with no depth test would cover all of it: both backends pin it to the far depth."""
    gl = re.search(r"void SetMattePass\(bool on\) override\s*\{(.*?)\n    \}", (SRC / "gfx/glpipeline/backend_modern.cc").read_text(), re.S).group(1)
    assert "on ? 1.0f : 0.0f" in gl and "glDepthFunc(on ? GL_LEQUAL : GL_LESS)" in gl and "GL_DEPTH_TEST" not in gl
    mm = (SRC / "gfx/metal/backend_metal.mm").read_text()
    metal = re.search(r"void SetMattePass\(bool on\) override\s*\{(.*?)\n    \}", mm, re.S).group(1)
    assert "if (on) vp.znear = 1.0;" in metal and "setViewport:vp" in metal and "_mattePass ? _matteDepth" in mm


def test_sky_domes_are_mesh_mattes():
    src = (REPO / "wflevels" / "clock_common" / "sky_dome.py").read_text()
    assert "oas/matte.oad" in src and "obj['wf_Matte Type'] = 'Mesh'" in src
    assert "obj['wf_Distance'] = round(radius*scale, 3)" in src
    assert "mesh = _dome(prefix.lower(), radius, 0, height, horizon_v)" in src
