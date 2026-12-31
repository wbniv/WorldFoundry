from pathlib import Path
import shutil
import subprocess
import sys

import pytest


ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize("game,levels", [
    ("condo", ["condo_639_640"]),
    ("smb", ["smb_w1_1", "smb_w1_2", "smb_w1_3", "smb_w1_4"]),
    ("smb-menu", ["smb_w1_1", "smb_w1_2"]),
    ("snowgoons", ["snowgoons"]),
    ("qbert", ["qbert_practice"]),
])
def test_game_bundle_tracks_its_actual_inputs(tmp_path, game, levels):
    scripts = tmp_path / "scripts"
    scripts.mkdir()
    for name in ("build_node.py", "level_manifest.py", "pack-game-bundle.py"):
        shutil.copyfile(ROOT / "scripts" / name, scripts / name)
    packer = tmp_path / "wftools/cdpack-rs/target/release/cdpack"
    packer.parent.mkdir(parents=True)
    packer.write_text("#!/usr/bin/env python3\nfrom pathlib import Path\nimport sys\np=Path(sys.argv[-1]); p.write_text('packed'); c=Path('count'); c.write_text(str(int(c.read_text())+1) if c.exists() else '1')\n")
    packer.chmod(0o755)
    paths = ["wfsource/source/game/ui-font.wfga", "wfsource/source/game/" + ("shell-menu.fth" if game == "smb-menu" else "shell.fth")]
    paths += [f"wflevels/{name}-standalone.iff" for name in levels]
    for name in paths:
        path = tmp_path / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(name)
    manifest = tmp_path / "wflevels" / (("smb-menu" if game == "smb" else game) + ".manifest")
    if game == "smb-menu":
        manifest.write_text("title Game\nprompt Choose\n" +
            "".join(f"level {name}-standalone.iff | {name}\n" for name in levels))
    else:
        shutil.copyfile(ROOT / "wflevels" / manifest.name, manifest)
    def pack(output):
        subprocess.run([sys.executable, "scripts/pack-game-bundle.py", game, output], cwd=tmp_path, check=True)
    count = tmp_path / "count"
    pack("output/cd.iff")
    pack("output/cd.iff")
    assert count.read_text() == "1"
    (tmp_path / paths[-1]).write_text("changed level")
    pack("output/cd.iff")
    assert count.read_text() == "2"
    pack("other/cd.iff")
    pack("other/cd.iff")
    assert count.read_text() == "3"
    (tmp_path / paths[0]).write_text("changed font")
    pack("output/cd.iff")
    assert count.read_text() == "4"
    manifest.write_text(manifest.read_text() + "\n# changed manifest\n")
    pack("output/cd.iff")
    assert count.read_text() == "5"
    before = int(count.read_text())
    recipe = scripts / "pack-game-bundle.py"
    recipe.write_text(recipe.read_text() + "\n# changed recipe\n")
    pack("output/cd.iff")
    assert int(count.read_text()) == before + 1
