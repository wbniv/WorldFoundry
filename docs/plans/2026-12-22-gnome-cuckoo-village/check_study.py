"""Check 960 × 540 desktop captures from build_preview.sh --study."""
from pathlib import Path
import os
import subprocess
import sys
import time
from PIL import Image

out = Path(sys.argv[1]).resolve()
levels = Path(__file__).resolve().parents[3] / 'build-docker/beech'
root = levels.parents[1]


def capture(name):
    out.mkdir(exist_ok=True, parents=True)
    image = out / (name + '.png')
    log = out / (name + '.log')
    args = [root / "engine/wf_game", f"-L{levels}/{name}-standalone.iff",
            "-width=960", "-height=540", "--debug-port", "17954",
            "--vram-width=4096", "--vram-height=2048", "--vram-slot-width=2048",
            "--vram-slot-height=1024", "--vram-perm-width=2048", "--vram-perm-height=2048",
            f"--capture-frame=10={image}"]
    env = dict(os.environ, WF_REST_PORT="0", WF_WALL_CLOCK="10:08:02@0",
               LD_LIBRARY_PATH=f"{root}/engine/libs:{os.getenv('LD_LIBRARY_PATH', '')}")
    with log.open('w') as stream, subprocess.Popen(
        args, cwd=root / "wfsource/source/game", env=env, stdout=stream, stderr=stream
    ) as game:
        try:
            deadline = time.monotonic() + 30
            while "capture frame 10" not in log.read_text(errors='replace'):
                if game.poll() is not None or time.monotonic() > deadline:
                    raise RuntimeError(f"Capture failed, see {log}")
                time.sleep(.1)
        finally:
            if game.poll() is None:
                game.terminate()


samples = {}
for variant in ('lit', 'move', 'blue', 'both', 'reject', 'emission', 'plain'):
    name = 'study_' + variant
    if '--capture' in sys.argv:
        capture(name)
    scene = (levels / name / (name + '.lev')).read_text()
    assert scene.count('"left.iff"') == 2, name
    log = (out / (name + '.log')).read_text()
    assert ('Scene lighting 960x540' in log) == (variant != 'plain'), name
    with Image.open(out / (name + '.png')) as image:
        assert image.size == (960, 540)
        samples[variant] = [image.getpixel((x, 270))[:3] for x in (383, 434, 527, 575)]

left, warm, far, right = samples['lit']
assert warm[0] > far[0] + 25
assert samples['move'][2][0] > samples['move'][1][0] + 25
blue = samples['blue'][1]
assert blue[2] > blue[0] + 25
assert left[1] > right[1] + 50
assert samples['both'][3][1] > right[1] + 50
assert abs(samples['both'][0][1] - left[1]) < 5
for variant in ('reject', 'emission'):
    lamp, wall, _, _ = samples[variant]
    assert max(wall) - min(wall) < 5
    assert lamp[1] > right[1] + 50
print("Seven lighting comparisons passed")
