"""Check pairs of held Cottage Walk frames on desktop. This does not measure FPS."""

from hashlib import sha256
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

from PIL import Image
import numpy as np
from batch import schema, src, layout
from route import estimate, items, outside, timeline

root = Path.cwd()
d = Path(sys.argv[1]).resolve()
d.mkdir(parents=True, exist_ok=True)
target = d / "garden"
shutil.copytree(src, target, dirs_exist_ok=True)
lev = target / "faery_garden.lev"
original = lev.read_text()
field = schema(d)
setting = next(line for line in original.splitlines() if '"Show framerate"' in line)
original = original.replace(
    setting,
    setting
    + """
        { 'I32' { 'NAME' "Plant path" } { 'DATA' 0l } { 'STR' "Individual" } }""",
)


def capture(hour, minute, second, mode):
    stem = d / f"{hour:02}-{minute:02}-{second:02}-{mode}"
    env = dict(
        os.environ,
        SDL_VIDEODRIVER="offscreen",
        LIBGL_ALWAYS_SOFTWARE="1",
        WF_WALL_CLOCK=f"2026-12-22T{hour:02}:{minute:02}:{second:02}@0",
        WF_REST_PORT="0",
    )
    args = [
        root / "engine/wf_game",
        f"-L{d}/faery_garden-standalone.iff",
        "-rate20",
        "-width=1920",
        "-height=1080",
        "--no-fps",
        "--property=FaerySettings.Show framerate=0",
        "--property=FaerySettings.Scene resolution=3",
        f"--property=FaerySettings.Plant path={mode}",
        "--vram-width=4096",
        "--vram-height=2048",
        "--vram-slot-width=2048",
        "--vram-slot-height=1024",
        "--vram-perm-width=2048",
        "--vram-perm-height=2048",
        "--frame-step-smoke=46",
        f"--capture-frame=44={stem}.png",
    ]
    with stem.with_suffix(".log").open("w") as log:
        subprocess.run(
            args,
            cwd=root / "wfsource/source/game",
            env=env,
            check=True,
            stdout=log,
            stderr=subprocess.STDOUT,
            timeout=110,
        )
    log = stem.with_suffix(".log").read_text(errors="replace")
    assert (
        "Scene lighting 640x360, 3 levels" in log and "zforth compile error" not in log
    )
    assert ("SKIP" in log) == bool(mode)
    return np.asarray(Image.open(stem.with_suffix(".png")).convert("RGB"))


def check(hour, t):
    minute, second = divmod(15 * 60 + 8 + t, 60)
    camera = timeline.camera(minute, second, False, layout.WALK, bench_active=True)
    mask = outside(camera)
    count, faces = estimate(camera)
    gates = [item[1] for item, skip in zip(items, mask) if skip]
    # Only run on a single held pose and seed. One write per visibility gate.
    code = (
        f"10 {field} property@ if 1 = if 685 mc@ 0 = if 1 685 mc! "
        "83 0 sys 75 0 sys 73 0 sys 80 0 sys 10 0 sys "
        + " ".join(f"0 {gate} mc!" for gate in gates)
        + " then then else drop then "
    )
    lev.write_text(
        original.replace(
            "mc-density garden-tick mc-motion",
            "mc-density garden-tick " + code + "mc-motion",
        )
    )
    with (d / "build.log").open("w") as log:
        subprocess.run(
            ["bash", "wftools/wf_blender/build_level_binary.sh", "faery_garden"],
            env=dict(
                os.environ,
                WF_OAD_DIR=str(d / "oas"),
                WF_LEVEL_DIR=str(target),
                WF_LEVEL_OUT_DIR=str(d),
                WF_ROTATION_TIMER="1",
            ),
            check=True,
            stdout=log,
            stderr=subprocess.STDOUT,
        )
    a, b = [capture(hour, minute, second, m) for m in (0, 1)]
    assert a.shape == b.shape == (1080, 1920, 3) and a.std() > 10
    row = dict(
        time=f"{hour:02}:{minute:02}:{second:02}",
        lap_second=t,
        plants=count,
        faces=faces,
        rgb_hashes=[sha256(i.tobytes()).hexdigest() for i in (a, b)],
        changed=int((a != b).any(axis=2).sum()),
    )
    print(row, flush=True)
    return row


results = [
    check(hour, t)
    for hour, t in [(10, 160), (10, 93), (10, 48), (22, 120), (22, 216), (10, 103)]
]
Path(__file__).with_name("route-check.json").write_text(
    json.dumps(results, indent=2) + "\n"
)
