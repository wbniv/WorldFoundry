"""Exercise the real clock orchestration with small, isolated fake builders."""
import os
from pathlib import Path
import shutil
import subprocess


ROOT = Path(__file__).resolve().parents[1]


def test_clock_update_skips_unchanged_and_rebuilds_only_changed_level(tmp_path):
    for name in ("clocks-levels.sh", "clock_rotation.py", "build_node.py", "schema_access.py", "clock_dependencies.py", "clock_capabilities.py", "clock_about.py", "about_art.py", "level_schema_inputs.py", "level_artifacts.py"):
        dest = tmp_path / "scripts" / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(ROOT / "scripts" / name, dest)
    def write(name, data):
        path = tmp_path / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(data)
        return path
    write("scripts/level-build.sh", "wf_level_build_tools() { :; }\n")
    write("scripts/gen-settings-capabilities.py", "import pathlib,sys\np=pathlib.Path(sys.argv[sys.argv.index('--out')+1]); p.write_text('settings')\n")
    write("scripts/level_manifest.py", "class M: ids=('train_loops','bamboo_tipper_pond')\ndef read(_): return M()\n")
    write("wflevels/clocks-menu.manifest", "test manifest\n")
    write("wfsource/source/game/shell-menu.fth", "shell")
    write("wfsource/source/game/ui-font.wfga", "font")
    write("scripts/pack-clocks-bundle.py", """
from pathlib import Path
def link(path): pass
if __name__ == '__main__':
    Path('wflevels/clocks-cd.iff').write_bytes(Path('wflevels/train_loops-standalone.iff').read_bytes() + Path('wflevels/bamboo_tipper_pond-standalone.iff').read_bytes())
    with open('build-docker/bundle-count','a') as f: f.write('x')
""")
    for name in ("train_loops", "bamboo_tipper_pond"):
        write(f"wflevels/{name}/art.png", name)
        write(f"wflevels/{name}/generate.py", "TEXTURE = 'art.png'\n")
        write(f"wflevels/{name}/{name}.lev", f'{{ \'OBJ\' {{ \'STR\' {{ \'NAME\' "Class Name" }} {{ \'DATA\' "{name}" }} }} }}')
        write(f"wfsource/source/oas/{name}.oad", "schema")
        write("wfsource/source/oas/actor.oad", "actor")
        write(f"wflevels/{name}/build.sh", f"""#!/bin/bash
set -e
cat wflevels/{name}/art.png > wflevels/{name}.iff
cp wflevels/{name}.iff wflevels/{name}-standalone.iff
cp wflevels/{name}.iff wflevels/{name}/mesh.iff
printf 'FILE_HEADER({name},1)\\nROOM_ENTRY(mesh.iff,1)\\n' > wflevels/{name}/asset.inc
printf x >> build-docker/{name}-count
echo map > wflevels/{name}/actor-map.json
python3 scripts/gen-settings-capabilities.py --actor-map wflevels/{name}/actor-map.json \\
 --oad wfsource/source/oas/{name}.oad --inherited-oad wfsource/source/oas/actor.oad \\
 --out wflevels/{name}/settings-capabilities.json
""")
    write("docs/plans/2026-11-24-bamboo-tipper-pond/concept-mockup.png", "concept")
    write("wflevels/train_loops/about.py", "# Fake About art generator\n")
    for tool in ("cargo", "blender"):
        path = write(f"bin/{tool}", "#!/bin/sh\n[ \"$1\" = --version ] && echo 'fake 1'\nexit 0\n")
        path.chmod(0o755)
    env = dict(os.environ, WF_IN_CONTAINER="1", PATH=f"{tmp_path}/bin:{os.environ['PATH']}")
    def update(*args):
        subprocess.run(["bash", "scripts/clocks-levels.sh", "update", *args], cwd=tmp_path, env=env, check=True)
    update()
    update()
    names = ("train_loops", "bamboo_tipper_pond", "bundle")
    assert [(tmp_path / f"build-docker/{n}-count").read_text() for n in names] == ["x", "x", "x"]
    write("wflevels/train_loops/README.md", "An unrelated note")
    write("wfsource/source/oas/unrelated.ht", "not read by levcomp")
    update()
    assert [(tmp_path / f"build-docker/{n}-count").read_text() for n in names] == ["x", "x", "x"]
    write("wflevels/bamboo_tipper_pond/art.png", "changed")
    update()
    assert [(tmp_path / f"build-docker/{n}-count").read_text() for n in names] == ["x", "xx", "xx"]
    write("wflevels/train_loops/generate.py", "import uses_common\nTEXTURE = 'art.png'\n")
    write("wflevels/train_loops/uses_common.py", "import clockexpr\n")
    write("wflevels/clock_common/clockexpr.py", "# version one\n")
    update()
    write("wflevels/clock_common/clockexpr.py", "# version two\n")
    update()
    assert [(tmp_path / f"build-docker/{n}-count").read_text() for n in names] == ["xxx", "xx", "xx"]
    write("wfsource/source/oas/new_schema.oad", "schema")
    update()
    assert [(tmp_path / f"build-docker/{n}-count").read_text() for n in names] == ["xxx", "xx", "xx"]
    write("wfsource/source/oas/bamboo_tipper_pond.oad", "changed schema")
    update()
    assert [(tmp_path / f"build-docker/{n}-count").read_text() for n in names] == ["xxx", "xxx", "xx"]
    (tmp_path / "wflevels/train_loops/settings-capabilities.json").unlink()
    update()
    assert [(tmp_path / f"build-docker/{n}-count").read_text() for n in names] == ["xxx", "xxx", "xx"]
    assert (tmp_path / "wflevels/train_loops/settings-capabilities.json").read_text() == "settings"
    (tmp_path / "wflevels/bamboo_tipper_pond/actor-map.json").write_text("damaged")
    update()
    assert [(tmp_path / f"build-docker/{n}-count").read_text() for n in names] == ["xxx", "xxxx", "xx"]
    generator = tmp_path / "scripts/gen-settings-capabilities.py"
    generator.write_text(generator.read_text() + "# updated settings generator\n")
    update()
    assert [(tmp_path / f"build-docker/{n}-count").read_text() for n in names] == ["xxx", "xxxx", "xx"]
    write("wflevels/train_loops/art.png", "changed again")
    update("train_loops")
    assert [(tmp_path / f"build-docker/{n}-count").read_text() for n in names] == ["xxxx", "xxxx", "xx"]
