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
    if name == "study_ragdoll_pile":
        wrapper = wrapper.replace("'OBJD' 1000000l", "'OBJD' 8000000l")
    (directory / (name + "-standalone.iff.txt")).write_text(wrapper)
    subprocess.run(
        ["bash", ROOT / "wftools/wf_blender/build_level_binary.sh", name],
        check=True,
        env=dict(os.environ, WF_LEVEL_DIR=str(directory), WF_LEVEL_OUT_DIR=str(OUT)),
    )
    if name == "study_cabinet":
        level = OUT / (name + "-standalone.iff")
        subprocess.run(
            [
                sys.executable,
                ROOT / "scripts/about_art.py",
                level,
                HERE / "ammonite.webp",
                level,
                "--name",
                "Cabinet of wonders",
                "--version",
                "2.0",
            ],
            check=True,
        )


if __name__ == "__main__":
    catalog = json.loads((ROOT / "docs/release-2/play/studies.json").read_text())
    names = sys.argv[1:] or list(catalog)
    for name in names:
        if name not in catalog or not (HERE / (name + ".py")).is_file():
            raise SystemExit(f"Unknown study {name}")
        build(name)
