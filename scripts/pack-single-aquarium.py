#!/usr/bin/env python3
"""Pack the single Aquarium bundle only when its actual inputs change."""
import hashlib
from pathlib import Path
import sys

import build_node


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit("usage: pack-single-aquarium.py OUTPUT")
    output = Path(sys.argv[1])
    output.parent.mkdir(parents=True, exist_ok=True)
    packer = Path("wftools/cdpack-rs/target/release/cdpack")
    shell = Path("wfsource/source/game/shell.fth")
    font = Path("wfsource/source/game/ui-font.wfga")
    level = Path("wflevels/aquarium-standalone.iff")
    if output == Path("wflevels/aquarium-cd.iff"):
        state = Path("build-docker/build-nodes/aquarium-single-bundle.json")
    else:
        key = hashlib.sha256(str(output.resolve()).encode()).hexdigest()[:16]
        state = Path("build-docker/build-nodes") / f"aquarium-single-{key}.json"
    build_node.run(state, [Path(__file__), Path("scripts/build_node.py"), packer, font, shell, level], [output],
                   [str(packer), str(shell), str(level), "-o", str(output)], [])


if __name__ == "__main__":
    main()
