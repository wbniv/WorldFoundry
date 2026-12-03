import importlib.util
from pathlib import Path
import sys

import pytest


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
spec = importlib.util.spec_from_file_location("dream_builder", ROOT / "scripts/build-aquarium-screensaver-levels.py")
builder = importlib.util.module_from_spec(spec)
spec.loader.exec_module(builder)


def test_dream_tracks_only_referenced_meshes_and_textures(tmp_path, monkeypatch):
    monkeypatch.setattr(builder, "LEVELS", tmp_path)
    source = tmp_path / "aquarium_betta"
    source.mkdir()
    (source / "asset.inc").write_text("ROOM_ENTRY(fish.iff,1)\n")
    (source / "fish.iff").write_bytes(b"image=fish.tga")
    (source / "fish.tga").write_bytes(b"texture")
    (source / "unused.png").write_bytes(b"unused")
    paths = set(builder.dream_source_assets("aquarium_betta"))
    assert {source / "fish.iff", source / "fish.tga", source / "asset.inc"} <= paths
    assert source / "unused.png" not in paths
    target = tmp_path / "aquarium_betta_screensaver"
    target.mkdir()
    (target / "asset.inc").write_text("ROOM_ENTRY(other.iff,1)\n")
    with pytest.raises(ValueError, match="mesh dependencies differ"):
        builder.check_dream_assets("aquarium_betta")
