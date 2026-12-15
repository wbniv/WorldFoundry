"""Exercise Seahorse and Planted dependency nodes in isolated trees."""
import os
from pathlib import Path
import shutil
import subprocess


ROOT = Path(__file__).resolve().parents[1]


def fixture(tmp_path):
    def write(name, text, executable=False):
        path = tmp_path / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
        if executable:
            path.chmod(0o755)
        return path
    for name in ("build_node.py", "schema_access.py", "update-seahorse-grid.py", "update-planted-level.sh", "tank_dependencies.py", "aquarium_about.py", "about_art.py", "level_schema_inputs.py"):
        dest = tmp_path / "scripts" / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(ROOT / "scripts" / name, dest)
    write("scripts/update-plant-atlas.py", "pass\n")
    write("bin/cargo", "#!/bin/sh\nexit 0\n", True)
    write("bin/blender", "#!/bin/sh\necho 'Blender fake'\n", True)
    write("wfsource/source/game/shell.fth", "shell")
    write("wfsource/source/game/ui-font.wfga", "font")
    write("wfsource/source/oas/.fixture", "")
    write("wftools/cdpack-rs/target/release/cdpack", """#!/usr/bin/env python3
import pathlib,sys
out=pathlib.Path(sys.argv[sys.argv.index('-o')+1]); out.write_bytes(b'UIFT'+pathlib.Path('wfsource/source/game/ui-font.wfga').read_bytes())
p=pathlib.Path('pack-count'); p.write_text((p.read_text() if p.exists() else '')+'x')
""", True)
    env = dict(os.environ, WF_IN_CONTAINER="1", PATH=f"{tmp_path}/bin:{os.environ['PATH']}")
    return write, env


def test_planted_font_only_repacks_bundle(tmp_path):
    write, env = fixture(tmp_path)
    write("wflevels/planted_tank_screensaver/leaf_surfaces.tga", "plants")
    write("wflevels/planted_tank_screensaver/build.sh", """#!/bin/sh
set -e
mkdir -p android/screensaver/src/planted/assets
cp wflevels/planted_tank_screensaver/leaf_surfaces.tga wflevels/planted_tank_screensaver.iff
cp wflevels/planted_tank_screensaver.iff wflevels/planted_tank_screensaver-standalone.iff
printf metadata > android/screensaver/src/planted/assets/planted-settings.json
printf x >> level-count
""")
    def run():
        subprocess.run(["bash", "scripts/update-planted-level.sh"], cwd=tmp_path, env=env, check=True)
    run()
    run()
    assert (tmp_path / "level-count").read_text() == "x"
    assert (tmp_path / "pack-count").read_text() == "x"
    write("wflevels/planted_tank_screensaver/unrelated.png", "unused")
    run()
    assert (tmp_path / "level-count").read_text() == "x"
    write("wfsource/source/game/ui-font.wfga", "new font")
    run()
    assert (tmp_path / "level-count").read_text() == "x"
    assert (tmp_path / "pack-count").read_text() == "xx"


def test_seahorse_level_tracks_its_planted_assets(tmp_path):
    write, env = fixture(tmp_path)
    names = ("sea_urchin.iff", "seahorse_f_fins.iff", "seahorse_m_body.iff", "seahorse_m_fins.iff", "seahorse_f_body.iff")
    for name in names:
        write(f"wflevels/aquarium_plants/{name}", "fish")
    write("wflevels/aquarium_plants/aquarium_plants.lev", "scene")
    write("scripts/build-seahorse-grid-level.py", """from pathlib import Path
data=Path('wflevels/aquarium_plants/seahorse_f_body.iff').read_bytes()
Path('wflevels/seahorse_grid.iff').write_bytes(data)
Path('wflevels/seahorse_grid-standalone.iff').write_bytes(data)
folder=Path('wflevels/seahorse_grid'); folder.mkdir(exist_ok=True)
folder.joinpath('asset.inc').write_text(''.join('ROOM_ENTRY('+n+',1)\\n' for n in ('sea_urchin.iff','seahorse_f_fins.iff','seahorse_m_body.iff','seahorse_m_fins.iff','seahorse_f_body.iff')))
p=Path('level-count'); p.write_text((p.read_text() if p.exists() else '')+'x')
""")
    def run():
        subprocess.run(["python3", "scripts/update-seahorse-grid.py"], cwd=tmp_path, env=env, check=True)
    run()
    run()
    assert (tmp_path / "level-count").read_text() == "x"
    assert (tmp_path / "pack-count").read_text() == "x"
    write("wflevels/aquarium_plants/leaf_surfaces.tga", "unrelated plant texture")
    run()
    assert (tmp_path / "level-count").read_text() == "x"
    write("wflevels/aquarium_plants/seahorse_f_body.iff", "new fish")
    run()
    assert (tmp_path / "level-count").read_text() == "xx"
    assert (tmp_path / "pack-count").read_text() == "xx"
