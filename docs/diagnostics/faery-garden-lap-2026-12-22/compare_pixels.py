"""Quantify non-identical desktop views without weakening the RGB equality test.

Run from the repository root with the two full replay logs, the same GL binary
and a scratch path. Only accept pixels that reproduce the original RGB hashes.
"""
from hashlib import sha256
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

from PIL import Image, ImageChops

from analyze import END, START, section_output


def hashes(path):
    found = {}
    second = -1
    for line in path.read_text(errors="replace").splitlines():
        if line.startswith("LAP "):
            second = int(line.split()[1])
        if line.startswith("IMAGE ") and START <= second < END:
            assert second not in found
            found[second] = line.split()[1]
    assert list(found) == list(range(START, END))
    return found


def replay(seconds):
    # Include preceding simulation ticks to settle scene transforms after
    # each jump. Overlapping segments share the same warm-up frames.
    segments = []
    for second in seconds:
        first = second - 5
        if segments and first <= segments[-1][1] + 1:
            segments[-1] = (segments[-1][0], second)
        else:
            segments.append((first, second))
    expression = []
    frames = 0
    for start, end in segments:
        shift = start - frames
        frames += end - start + 1
        expression.append(f"dup {frames} < if {shift} + else")
    expression.append("310 + " + "then " * len(segments))
    level = work / "level"
    shutil.copytree(control / "level", level, dirs_exist_ok=True)
    lev = level / "faery_garden.lev"
    text = lev.read_text()
    key = "688 mc! 310 + dup 683 mc!"
    assert text.count(key) == 1
    lev.write_text(text.replace(key, "688 mc! " + " ".join(expression) + "dup 683 mc!"))
    with (work / "build.log").open("w") as log:
        subprocess.run(
            ["bash", "wftools/wf_blender/build_level_binary.sh", "faery_garden"],
            env=dict(os.environ, WF_LEVEL_DIR=str(level), WF_LEVEL_OUT_DIR=str(work),
                     WF_ROTATION_TIMER="1"), stdout=log, stderr=subprocess.STDOUT, check=True,
        )
    for mode in (0, 1):
        preload = [str(control / "probe.so"), os.getenv("LD_PRELOAD", "")]
        env = dict(os.environ, LIBGL_ALWAYS_SOFTWARE="1", LP_NUM_THREADS="2",
                   WF_REST_PORT="0", WF_WALL_CLOCK="2026-12-22T22:05:10@0",
                   LD_PRELOAD=":".join(filter(None, preload)), WF_CAPTURE_RGB_DIR=str(work))
        with (work / f"{mode}.log").open("w") as log:
            subprocess.run([
                engine, f"-L{work}/faery_garden-standalone.iff",
                "-width=1920", "-height=1080", "-rate20", "--static-mesh-bake-budget=0",
                "--vram-width=4096", "--vram-height=2048",
                "--vram-slot-width=2048", "--vram-slot-height=1024",
                "--vram-perm-width=2048", "--vram-perm-height=2048", "--scene-size=800x450",
                f"--frame-step-smoke={frames + 5}", f"--capture-frame=5={work}/{mode}.png",
                "--no-fps", "--property=FaerySettings.Show framerate=0",
                f"--property=FaerySettings.Split old oak={mode}",
            ], cwd="wfsource/source/game", env=env, stdout=log, stderr=subprocess.STDOUT, check=True)


def image(digest):
    raw = (work / f"{digest}.rgb").read_bytes()
    assert sha256(raw).hexdigest() == digest
    return Image.frombytes("RGB", (1920, 1080), raw, "raw", "RGB", 0, -1)


control, engine, work = (Path(p).resolve() for p in sys.argv[1:])
whole, split = [hashes(control / f"{mode}.log") for mode in (0, 1)]
changed = [t for t in whole if whole[t] != split[t]]
missing = [t for t in changed
           if any(not (work / f"{digest}.rgb").is_file() for digest in (whole[t], split[t]))]
if missing:
    replay(missing)
rows = []
for t in changed:
    diff = ImageChops.difference(image(whole[t]), image(split[t]))
    bounds = diff.getbbox()
    x, y, right, bottom = bounds
    red, green, blue = diff.crop(bounds).split()
    mask = ImageChops.lighter(red, ImageChops.lighter(green, blue))
    changed_pixels = sum(mask.histogram()[1:])
    rows.append(dict(second=t - START, changed_pixels=changed_pixels,
                     maximum_channel_difference=max(b for _, b in diff.getextrema()),
                     bounds=[x, y, right - 1, bottom - 1],
                     whole_sha256=whole[t], split_sha256=split[t]))
    print(t - START, changed_pixels, rows[-1]["maximum_channel_difference"])
section_output(control, "pixels", True).write_text(json.dumps(rows, indent=2) + "\n")
