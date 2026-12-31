"""Exercise Advent's level and bundle nodes without building the real assets."""
import os
from pathlib import Path
import shutil
import subprocess


ROOT = Path(__file__).resolve().parents[1]


def test_advent_rebuilds_only_the_affected_bundle(tmp_path):
    def write(name, value, executable=False):
        path = tmp_path / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(value)
        if executable:
            path.chmod(0o755)
        return path

    scripts = tmp_path / "scripts"
    scripts.mkdir()
    for name in ("advent-levels.sh", "build_node.py", "schema_access.py", "level_artifacts.py", "level_schema_inputs.py"):
        shutil.copy(ROOT / "scripts" / name, scripts / name)
    write("scripts/level-build.sh", "wf_level_build_tools() { :; }\n")
    for script in ("level_manifest.py", "pack-game-bundle.py"):
        shutil.copy(ROOT / "scripts" / script, tmp_path / "scripts" / script)
    shutil.copy(ROOT / "wflevels/advent.manifest", write("wflevels/advent.manifest", ""))
    write("scripts/advent_dependencies.py", '''import sys
mode = sys.argv[2]
name = "advent_24_buildings" + ("_screensaver" if mode == "dream" else "")
if sys.argv[1] == "inputs":
    print("wflevels/" + name + "/source.txt")
else:
    for p in ("wflevels/" + name + ".iff", "wflevels/" + name + "-standalone.iff", "wflevels/" + name + "/" + name + ".lev"):
        print(p)
''')
    write("bin/cargo", '#!/bin/sh\n[ "$1" = --version ] && echo "cargo fake"\nexit 0\n', True)
    write("bin/blender", '#!/bin/sh\necho "Blender fake"\n', True)
    write("wfsource/source/game/shell.fth", "dream shell")
    write("wfsource/source/game/shell-menu.fth", "menu shell")
    write("wfsource/source/game/ui-font.wfga", "font")
    write("wfsource/source/oas/.fixture", "")
    write("wflevels/advent-menu.manifest", "level advent_24_buildings-standalone.iff | Calendar\n")
    for name in ("advent_24_buildings", "advent_24_buildings_screensaver"):
        write(f"wflevels/{name}/source.txt", name)
        write(f"wflevels/{name}/build.sh", f'''#!/bin/sh
set -e
cp wflevels/{name}/source.txt wflevels/{name}.iff
cp wflevels/{name}.iff wflevels/{name}-standalone.iff
printf '{{ \'OBJ\' {{ \'STR\' {{ \'NAME\' "Class Name" }} {{ \'DATA\' "player" }} }} }}' > wflevels/{name}/{name}.lev
printf 'FILE_HEADER({name},1)\\nROOM_ENTRY(mesh.iff,1)\\n' > wflevels/{name}/asset.inc
cp wflevels/{name}.iff wflevels/{name}/mesh.iff
printf x >> build-docker/{name}-count
''')
    write("wftools/cdpack-rs/target/release/cdpack", '''#!/usr/bin/env python3
import pathlib, sys
out = pathlib.Path(sys.argv[sys.argv.index("-o") + 1])
kind = "menu" if "--manifest" in sys.argv else "dream"
source = pathlib.Path("wflevels/advent_24_buildings" + ("_screensaver" if kind == "dream" else "") + "-standalone.iff")
out.write_bytes(source.read_bytes() + pathlib.Path(sys.argv[1]).read_bytes())
count = pathlib.Path("build-docker/" + kind + "-pack-count")
count.write_text((count.read_text() if count.exists() else "") + "x")
''', True)
    env = {k: v for k, v in os.environ.items() if not k.startswith("ADVENT_")}
    env.update(WF_IN_CONTAINER="1", PATH=f"{tmp_path}/bin:{os.environ['PATH']}")

    def update(*args):
        subprocess.run(["bash", "scripts/advent-levels.sh", "update", *args], cwd=tmp_path, env=env, check=True)

    update("app")
    assert (tmp_path / "wflevels/advent_24_buildings-standalone.iff").is_file()
    assert not (tmp_path / "wflevels/advent_24_buildings_screensaver-standalone.iff").exists()
    assert not (tmp_path / "build-docker/menu-pack-count").exists()
    update()
    update()
    counts = lambda name: (tmp_path / f"build-docker/{name}-count").read_text()
    assert counts("advent_24_buildings") == counts("advent_24_buildings_screensaver") == "x"
    assert counts("dream-pack") == counts("menu-pack") == "x"
    args = tmp_path / "android/screensaver/build/advent-assets/wf_args.txt"
    args_mtime = args.stat().st_mtime_ns
    write("wflevels/advent_24_buildings_screensaver/source.txt", "changed dream")
    update()
    assert counts("advent_24_buildings") == "x"
    assert counts("advent_24_buildings_screensaver") == "xx"
    assert counts("dream-pack") == "xx" and counts("menu-pack") == "x"
    write("wflevels/advent_24_buildings/source.txt", "changed app")
    update()
    assert counts("advent_24_buildings") == "xx"
    assert counts("dream-pack") == "xx" and counts("menu-pack") == "xx"
    assert args.stat().st_mtime_ns == args_mtime
