"""Build standalone World Foundry studies in build/feature-studies."""

import json
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent / "feature_studies"
ROOT = HERE.parents[1]
OUT = ROOT / "build/feature-studies"


def build(name):
    directory = OUT / name
    directory.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [
            "blender",
            "-b",
            "-t",
            "2",
            "--factory-startup",
            "--python-exit-code",
            "1",
            "--python",
            HERE / "generate.py",
            "--",
            directory,
        ],
        check=True,
    )
    wrapper = (
        (ROOT / "tests/fixtures/pose_ray/pose_ray-standalone.iff.txt")
        .read_text()
        .replace("pose_ray", name)
    )
    (directory / (name + "-standalone.iff.txt")).write_text(wrapper)
    subprocess.run(
        ["bash", ROOT / "wftools/wf_blender/build_level_binary.sh", name],
        check=True,
        env=dict(os.environ, WF_LEVEL_DIR=str(directory), WF_LEVEL_OUT_DIR=str(OUT)),
    )


if __name__ == "__main__":
    catalog = json.loads((ROOT / "docs/release-2/play/studies.json").read_text())
    names = sys.argv[1:] or [key for key, study in catalog.items() if study["enabled"]]
    for name in names:
        if name not in catalog or not (HERE / (name + ".py")).is_file():
            raise SystemExit(f"Unknown study {name}")
        build(name)
