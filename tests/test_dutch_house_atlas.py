from pathlib import Path
import runpy

import pytest

import level_modules


ROOT = Path(__file__).resolve().parents[1]
LEVEL = ROOT / "wflevels/dutch_cuckoo_village"


def test_preserved_sources_reproduce_the_shipped_atlas(tmp_path, monkeypatch):
    image = pytest.importorskip("PIL.Image")
    monkeypatch.syspath_prepend(str(LEVEL))               # build_atlas imports fry_signage when it runs
    module = runpy.run_path(str(LEVEL / "house_textures.py"))
    source = LEVEL / "textures"
    assert all((source / (name + ".png")).is_file() for _, name in module["TEXTURES"])
    generated = tmp_path / "houses-atlas.png"
    module["build_atlas"].__globals__["ATLAS"] = generated
    module["build_atlas"](source)
    with image.open(generated) as actual, image.open(LEVEL / "houses-atlas.png") as expected:
        assert actual.size == expected.size
        assert actual.convert("RGB").tobytes() == expected.convert("RGB").tobytes()


def test_every_roof_is_a_roof_texture_not_a_shop_sign():
    """The fry shop's signs share the atlas with the roofs; a house once got a menu board for its roof, drawn as
    lines (Will, 2026-12-17: "roofs on some buildings in dutch village are just lines instead of roof texture")."""
    textures, town = level_modules.load("dutch_cuckoo_village", "house_textures", "town")
    assert textures.ROOFS == ["r_orange", "r_black", "r_slate", "r_grey"]

    slopes = []
    plain = town.roof

    def roof(m, *args, **kwargs):
        first = len(m.faces)
        plain(m, *args, **kwargs)
        slopes.append((m.name, set(m.colors[first + 2:])))

    town.roof = roof
    town.build()
    assert len(slopes) > 20
    assert [s for s in slopes if not s[1] <= set(textures.ROOFS)] == []
