"""Exercise the real level and validate a complete frame-counter window per setting."""

import argparse
import os
from pathlib import Path
import re
import subprocess
import time

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "build-docker/beech-bench-sweep"
STAGES = {"05": 0, "15": 1, "25": 2, "35": 100, "45": 4000, "55": 3}


def collect(second):
    # Render offscreen. Stop after a window with the sky and worker baked.
    log = OUT / f"test-{second}.log"
    cmd = [
        ROOT / "engine/wf_game",
        f"-L{OUT}/beech_bench-standalone.iff",
        "-width=960",
        "-height=540",
        f"--capture-frame=3={OUT}/{second}.png",
        "--pacing-profile",
        "--vram-slot-width=2048",
        "--vram-slot-height=1024",
        "--vram-perm-width=2048",
        "--vram-perm-height=2048",
    ]
    env = dict(
        os.environ, WF_WALL_CLOCK=f"12:00:{second}@0", SDL_VIDEODRIVER="offscreen"
    )
    with (
        log.open("w") as out,
        subprocess.Popen(cmd, env=env, cwd=ROOT, stdout=out, stderr=out) as proc,
    ):
        try:
            for _ in range(180):
                time.sleep(0.5)
                if proc.poll() is not None:
                    raise RuntimeError(f"player stopped early, see {log}")
                if log.read_bytes().count(b"frame-count: static-gpu-vertex-bytes") >= 2:
                    break
            else:
                raise TimeoutError(log)
        finally:
            proc.terminate()
            try:
                proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                proc.kill()


def verify(second, count):
    text = (OUT / f"test-{second}.log").read_text(errors="replace")
    assert not re.search(r"zforth .*error|AssertMsg|out of memory", text), second
    # Maxima include the final batch and allow the first bake to be deferred.
    counters = {
        key: int(value)
        for key, value in re.findall(
            r"frame-count: (\S+) frames=\d+ mean=\S+ max=(\d+)", text
        )
    }
    expected = {
        "level-objects": 4014,
        "draws": 3 + count,
        "faces-submitted": 2948 + 1420 * count,
        "static-gpu-vertex-bytes": 247464 + (119280 if count else 0),
    }
    for k, v in expected.items():
        assert counters[k] == v, (count, k, counters[k], v)
    print(count, expected)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--logs-only", action="store_true")
    args = parser.parse_args()
    for sec, n in STAGES.items():
        if not args.logs_only:
            collect(sec)
        verify(sec, n)
