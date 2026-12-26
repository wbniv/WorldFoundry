import importlib.util
from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("level_artifacts", ROOT / "scripts/level_artifacts.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


def test_generated_asset_list_tracks_mesh_and_texture(tmp_path):
    level = tmp_path / "tank.lev"
    level.write_text("level")
    (tmp_path / "asset.inc").write_text("FILE_HEADER(tank,1)\nROOM_ENTRY(fish.iff,1)\n")
    (tmp_path / "fish.iff").write_bytes(b"texture=fish.tga")
    found = set(module.artifacts(level, strict=True))
    assert {level, tmp_path / "asset.inc", tmp_path / "fish.iff", tmp_path / "fish.tga"} <= found
    (tmp_path / "asset.inc").write_text("FILE_HEADER(tank,1)\nROOM_ENTRY(../other.iff,1)\n")
    with pytest.raises(ValueError, match="invalid generated asset list"):
        module.artifacts(level, strict=True)


def test_mesh_library_is_resolved_from_the_level_directory(tmp_path):
    directory = tmp_path / "smb_w1_1"
    directory.mkdir()
    (directory / "mesh.flags").write_text("MESH_DIR=../smb\nMESH_REF_PREFIX=../smb/\n")
    (directory / "asset.inc").write_text("FILE_HEADER(smb_w1_1,1)\nROOM_ENTRY(player.iff,1)\n")
    found = module.artifacts(directory / "smb_w1_1.lev", strict=True)
    assert tmp_path / "smb" / "player.iff" in found
    assert directory / "player.iff" not in found
