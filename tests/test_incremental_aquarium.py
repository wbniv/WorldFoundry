"""Exercise Aquarium's build graph without touching the checkout's assets."""
import os
from pathlib import Path
import shutil
import subprocess


ROOT = Path(__file__).resolve().parents[1]
TANKS = ("aquarium_blue_shrimp", "aquarium_betta", "aquarium_jellyfish", "aquarium_lionfish",
         "aquarium_plants", "aquarium_arowana", "aquarium_tiger_barbs", "aquarium_thai_reef",
         "aquarium_thai_reef_anime", "aquarium_sea_stars", "aquarium_discus")


def test_aquarium_update_skips_and_rebuilds_only_affected_tank(tmp_path):
    def write(name, data):
        path = tmp_path / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(data)
        return path
    for name in ("aquarium-levels.sh", "build_node.py", "schema_access.py", "tank_dependencies.py", "level_schema_inputs.py", "level_artifacts.py"):
        dest = tmp_path / "scripts" / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(ROOT / "scripts" / name, dest)
    write("scripts/level-build.sh", "wf_level_build_tools() { :; }\n")
    write("scripts/update-plant-atlas.py", "pass\n")
    for script in ("level_manifest.py", "pack-game-bundle.py"):
        shutil.copy(ROOT / "scripts" / script, tmp_path / "scripts" / script)
    shutil.copy(ROOT / "wflevels/aquarium.manifest", write("wflevels/aquarium.manifest", ""))
    # The real card attaches to a real level; here each tank's picture only has to be a build input.
    write("scripts/aquarium_about.py", "from pathlib import Path\nCARDS = dict.fromkeys(" + repr(("aquarium", *TANKS)) + ")\n"
          "def inputs(tank, root):\n    return [root / 'cards' / (tank + '.png')]\n")
    for tank in ("aquarium", *TANKS):
        write(f"cards/{tank}.png", "picture")
    write("wflevels/aquarium-menu.manifest", "".join(f"level {n}-standalone.iff | {n}\n" for n in ("aquarium", *TANKS)))
    write("wfsource/source/game/shell-menu.fth", "menu")
    write("wfsource/source/game/shell.fth", "shell")
    write("wfsource/source/game/ui-font.wfga", "font")
    write("wfsource/source/oas/.fixture", "")
    write("wflevels/aquarium/aquarium_swim.fth", "clownfish")
    blender = write("bin/blender", """#!/bin/sh
if [ "$1" = --version ]; then echo fake; exit; fi
cp wflevels/aquarium/aquarium_swim.fth wflevels/aquarium/aquarium.lev
""")
    cargo = write("bin/cargo", "#!/bin/sh\n[ \"$1\" = --version ] && echo 'cargo fake'\nexit 0\n")
    for path in (blender, cargo):
        path.chmod(0o755)
    write("wftools/wf_blender/build_level_binary.sh", """#!/bin/bash
cp wflevels/aquarium/aquarium.lev wflevels/aquarium.iff
cp wflevels/aquarium.iff wflevels/aquarium-standalone.iff
cp wflevels/aquarium.iff wflevels/aquarium/mesh.iff
cp wflevels/aquarium.iff wflevels/aquarium/aquarium.lvl
printf 'FILE_HEADER(aquarium,1)\nROOM_ENTRY(mesh.iff,1)\n' > wflevels/aquarium/asset.inc
printf x >> build-docker/aquarium-count
""")
    for tank in TANKS:
        asset = "leaf_surfaces.tga" if tank == "aquarium_plants" else "art.png"
        write(f"wflevels/{tank}/{asset}", tank)
        write(f"wflevels/{tank}/build.sh", f"""#!/bin/bash
set -e
cp wflevels/{tank}/{asset} wflevels/{tank}.iff
cp wflevels/{tank}.iff wflevels/{tank}-standalone.iff
cp wflevels/{tank}.iff wflevels/{tank}/{tank}.lev
cp wflevels/{tank}.iff wflevels/{tank}/mesh.iff
cp wflevels/{tank}.iff wflevels/{tank}/{tank}.lvl
printf 'FILE_HEADER({tank},1)\\nROOM_ENTRY(mesh.iff,1)\\n' > wflevels/{tank}/asset.inc
printf x >> build-docker/{tank}-count
""")
    write("wflevels/aquarium_blue_shrimp/blender_create_aquarium_blue_shrimp.py", "texture = 'art.png'\n")
    write("wflevels/aquarium_arowana/generate.py", "pass\n")
    write("wflevels/aquarium_thai_reef/generate.py", "pass\n")
    write("wflevels/aquarium_thai_reef/reef/__init__.py", "")
    write("wflevels/aquarium_sea_stars/generate.py", "import controller\n")
    write("wflevels/aquarium_sea_stars/report_budget.py", "pass\n")
    write("wflevels/aquarium_sea_stars/controller.py", "script = 'sea_stars_screensaver.fth'\n")
    write("wflevels/aquarium_sea_stars/sea_stars_screensaver.fth", "first")
    packer = write("wftools/cdpack-rs/target/release/cdpack", """#!/bin/bash
set -e
while [ "$1" != -o ]; do shift; done
printf 'bundle' > "$2"
printf x >> build-docker/pack-count
""")
    packer.chmod(0o755)
    pillow = write("fake-python/PIL/__init__.py", "__version__ = 'test-1'\n")
    env = dict(os.environ, WF_IN_CONTAINER="1", PATH=f"{tmp_path}/bin:{os.environ['PATH']}",
               PYTHONPATH=str(tmp_path / "fake-python"), PYTHONDONTWRITEBYTECODE="1")
    def update(*args):
        subprocess.run(["bash", "scripts/aquarium-levels.sh", "update", *args], cwd=tmp_path, env=env, check=True)
    update()
    update()
    for name in ("aquarium", *TANKS):
        assert (tmp_path / f"build-docker/{name}-count").read_text() == "x"
    assert (tmp_path / "build-docker/pack-count").read_text() == "xx"
    write("wflevels/aquarium_blue_shrimp/screensaver_player.fth", "dream-only change")
    update()
    assert (tmp_path / "build-docker/aquarium_blue_shrimp-count").read_text() == "x"
    assert (tmp_path / "build-docker/pack-count").read_text() == "xx"
    write("wflevels/aquarium_blue_shrimp/art.png", "new shrimp")
    update()
    assert (tmp_path / "build-docker/aquarium_blue_shrimp-count").read_text() == "xx"
    for name in ("aquarium", *(n for n in TANKS if n != "aquarium_blue_shrimp")):
        assert (tmp_path / f"build-docker/{name}-count").read_text() == "x"
    assert (tmp_path / "build-docker/pack-count").read_text() == "xxx"
    write("wflevels/aquarium_plants/leaf_surfaces.tga", "new plant")
    update("aquarium_plants")
    assert (tmp_path / "build-docker/aquarium_plants-count").read_text() == "xx"
    assert (tmp_path / "build-docker/pack-count").read_text() == "xxx"
    assert (tmp_path / "build-docker/aquarium_blue_shrimp-count").read_text() == "xx"
    write("wflevels/aquarium_sea_stars/sea_stars_screensaver.fth", "new controller")
    update("aquarium_sea_stars")
    assert (tmp_path / "build-docker/aquarium_sea_stars-count").read_text() == "xx"
    write("wflevels/discus_asset/unused.png", "unrelated")
    update("aquarium_discus")
    assert (tmp_path / "build-docker/aquarium_discus-count").read_text() == "x"
    write("wflevels/discus_asset/wild-brown.png", "new master texture")
    update("aquarium_discus")
    assert (tmp_path / "build-docker/aquarium_discus-count").read_text() == "xx"
    write("wflevels/aquarium_blue_shrimp/aquarium_blue_shrimp.lev", "damaged export")
    update("aquarium_blue_shrimp")
    assert (tmp_path / "build-docker/aquarium_blue_shrimp-count").read_text() == "xxx"
    write("wflevels/aquarium_blue_shrimp/mesh.iff", "damaged mesh")
    update("aquarium_blue_shrimp")
    assert (tmp_path / "build-docker/aquarium_blue_shrimp-count").read_text() == "xxxx"
    write("cards/aquarium.png", "new picture")
    write("cards/aquarium_betta.png", "new picture")
    update()
    for tank in ("aquarium", "aquarium_betta"):
        assert (tmp_path / f"build-docker/{tank}-count").read_text() == "xx"
    before = {name: (tmp_path / f"build-docker/{name}-count").read_text() for name in ("aquarium", *TANKS)}
    pillow.write_text("__version__ = 'test-2'\n")
    update()
    for name, old in before.items():   # Pillow cuts every tank's About card
        assert (tmp_path / f"build-docker/{name}-count").read_text() == old + "x"
