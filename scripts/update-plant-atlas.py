#!/usr/bin/env python3
"""Update the shared plant texture atlas from its authored source image."""
from pathlib import Path
import os

import PIL
import build_node

ROOT = Path(__file__).resolve().parent.parent
LEVEL = ROOT / "wflevels/aquarium_plants"


def main():
    os.environ["WF_BUILD_PILLOW_VERSION"] = PIL.__version__
    build_node.run(ROOT / "build-docker/build-nodes/plant-atlas.json",
                   [ROOT / "scripts/package-plant-textures.py", LEVEL / "leaf-surfaces-source.png"],
                   [LEVEL / "leaf_surfaces.tga", LEVEL / "leaf-surfaces-atlas.png"],
                   ["python3", str(ROOT / "scripts/package-plant-textures.py")],
                   ["WF_BUILD_PILLOW_VERSION"])


if __name__ == "__main__":
    main()
