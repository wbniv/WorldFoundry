#!/usr/bin/env python3
"""Pack a game's CD bundle when the packer, shell, font or levels change."""
import hashlib
from pathlib import Path
import sys

import build_node
import level_manifest


LEVELS = {
    "condo": ["condo_639_640"],
    "smb": ["smb_w1_1", "smb_w1_2", "smb_w1_3", "smb_w1_4"],
    "snowgoons": ["snowgoons"],
    "qbert": ["qbert_practice"],
}


def main() -> None:
    if len(sys.argv) != 3 or sys.argv[1] not in {*LEVELS, "smb-menu"}:
        raise SystemExit("usage: pack-game-bundle.py {condo,smb,smb-menu,snowgoons,qbert} OUTPUT")
    game, output = sys.argv[1], Path(sys.argv[2])
    output.parent.mkdir(parents=True, exist_ok=True)
    packer = Path("wftools/cdpack-rs/target/release/cdpack")
    shell = Path("wfsource/source/game/shell-menu.fth" if game == "smb-menu" else "wfsource/source/game/shell.fth")
    font = Path("wfsource/source/game/ui-font.wfga")
    manifest = Path("wflevels/smb-menu.manifest")
    levels = ([manifest.parent / entry.file for entry in level_manifest.read(manifest).entries]
              if game == "smb-menu" else [Path(f"wflevels/{name}-standalone.iff") for name in LEVELS[game]])
    args = ["--manifest", str(manifest)] if game == "smb-menu" else [str(level) for level in levels]
    key = hashlib.sha256(str(output.resolve()).encode()).hexdigest()[:16]
    state = Path("build-docker/build-nodes") / f"game-{game}-{key}.json"
    build_node.run(state, [Path(__file__), Path("scripts/build_node.py"), Path("scripts/level_manifest.py"),
                           packer, shell, font, *levels, *([manifest] if game == "smb-menu" else [])], [output],
                   [str(packer), str(shell), *args, "-o", str(output)], [])


if __name__ == "__main__":
    main()
