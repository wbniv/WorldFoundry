"""scripts/level-census.py: every tracked .iff gets exactly one kind and the right level name."""
import importlib.util
from pathlib import Path

import pytest

SPEC = importlib.util.spec_from_file_location(
    "level_census", Path(__file__).resolve().parents[1] / "scripts" / "level-census.py")
census = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(census)


@pytest.mark.parametrize("path, kind, level", [
    ("wflevels/aquarium.iff", "level", "aquarium"),
    ("wflevels/aquarium-standalone.iff", "standalone", "aquarium"),
    ("wflevels/qbert_practice/qbert_practice-standalone.iff", "subfolder", "qbert_practice"),
    ("wflevels/snowgoons-blender/snowgoons-blender.iff", "subfolder", "snowgoons-blender"),
    ("wflevels/qbert_practice/coily_egg_mesh.iff", "piece", "qbert_practice"),
    ("wflevels/balcony_window/meshes/a.iff", "piece", "balcony_window"),
    ("wfsource/levels.src/cube/cube.iff", "fixture", None),
])
def test_kind_and_level(path, kind, level):
    assert census.kind_of(path) == kind
    assert census.level_of(path) == level


def test_every_kind_has_a_label():
    for path in ("wflevels/a.iff", "wflevels/a-standalone.iff", "wflevels/a/a.iff", "wflevels/a/b.iff", "x/y.iff"):
        assert census.kind_of(path) in census.KIND_LABEL
