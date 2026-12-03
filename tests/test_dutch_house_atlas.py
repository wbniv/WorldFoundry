from pathlib import Path
import runpy

import pytest


ROOT = Path(__file__).resolve().parents[1]
LEVEL = ROOT / "wflevels/dutch_cuckoo_village"


def test_preserved_sources_reproduce_the_shipped_atlas(tmp_path):
    image = pytest.importorskip("PIL.Image")
    module = runpy.run_path(str(LEVEL / "house_textures.py"))
    source = LEVEL / "textures"
    assert all((source / (name + ".png")).is_file() for _, name in module["TEXTURES"])
    generated = tmp_path / "houses-atlas.png"
    module["build_atlas"].__globals__["ATLAS"] = generated
    module["build_atlas"](source)
    with image.open(generated) as actual, image.open(LEVEL / "houses-atlas.png") as expected:
        assert actual.size == expected.size
        assert actual.convert("RGB").tobytes() == expected.convert("RGB").tobytes()
