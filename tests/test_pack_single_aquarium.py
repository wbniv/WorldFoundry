from pathlib import Path
import shutil
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[1]


def test_single_bundle_shares_state_and_tracks_inputs(tmp_path):
    for name in ("build_node.py", "pack-game-bundle.py", "level_manifest.py"):
        (tmp_path / "scripts").mkdir(exist_ok=True)
        shutil.copyfile(ROOT / "scripts" / name, tmp_path / "scripts" / name)
    packer = tmp_path / "wftools/cdpack-rs/target/release/cdpack"
    packer.parent.mkdir(parents=True)
    packer.write_text("#!/usr/bin/env python3\nimport pathlib, sys\np=pathlib.Path(sys.argv[-1]); p.write_text('packed')\nc=pathlib.Path('count'); c.write_text(str(int(c.read_text())+1) if c.exists() else '1')\n")
    packer.chmod(0o755)
    for name in ("wfsource/source/game/ui-font.wfga", "wfsource/source/game/shell.fth", "wflevels/aquarium-standalone.iff"):
        path = tmp_path / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(name)
    default = "wflevels/aquarium-cd.iff"
    inputs = ["wftools/cdpack-rs/target/release/cdpack", "wfsource/source/game/ui-font.wfga", "wfsource/source/game/shell.fth", "wflevels/aquarium-standalone.iff"]
    shutil.copy(ROOT / "wflevels/aquarium.manifest", tmp_path / "wflevels")
    def pack(output):
        subprocess.run([sys.executable, "scripts/pack-game-bundle.py", "aquarium", output], cwd=tmp_path, check=True)
    pack(default)
    count = tmp_path / "count"
    pack(default)
    assert count.read_text() == "1"
    (tmp_path / inputs[1]).write_text("changed font")
    pack(default)
    pack(default)
    assert count.read_text() == "2"
    pack("custom/cd.iff")
    pack("custom/cd.iff")
    pack(default)
    assert count.read_text() == "3"
