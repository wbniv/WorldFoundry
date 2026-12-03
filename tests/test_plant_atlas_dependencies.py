from pathlib import Path
import shutil
import subprocess

import pytest


ROOT = Path(__file__).resolve().parents[1]


def test_source_image_updates_the_shared_plant_atlas(tmp_path):
    image = pytest.importorskip("PIL.Image")
    for name in ("build_node.py", "package-plant-textures.py", "update-plant-atlas.py"):
        target = tmp_path / "scripts" / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(ROOT / "scripts" / name, target)
    source = tmp_path / "wflevels/aquarium_plants/leaf-surfaces-source.png"
    source.parent.mkdir(parents=True)
    image.new("RGB", (300, 200), (30, 100, 40)).save(source)
    def run():
        return subprocess.run(["python3", "scripts/update-plant-atlas.py"], cwd=tmp_path,
                              capture_output=True, text=True, check=True).stdout
    assert "building: plant-atlas" in run()
    atlas = source.parent / "leaf_surfaces.tga"
    old = atlas.read_bytes()
    assert "up to date: plant-atlas" in run()
    image.new("RGB", (300, 200), (120, 30, 20)).save(source)
    assert "building: plant-atlas" in run()
    assert atlas.read_bytes() != old
