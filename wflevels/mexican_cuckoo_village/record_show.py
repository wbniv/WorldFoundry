"""Record Marigold Plaza's show from the desktop engine: the promenade (:00) or a solo (:15, :30, :45), as a clip.

The engine's wall clock runs at half speed while this grabs its window every 1/15 s, so the clip plays at 30 frames a
second in real time even on a software renderer. Raw frames go to OUT/show-MM.rgb; the host's ffmpeg encodes them.

    scripts/in-linux-container.sh xvfb-run -a -s "-screen 0 1280x720x24" \\
        python3 wflevels/mexican_cuckoo_village/record_show.py /build/mcv-p3 MINUTE
    bash wflevels/mexican_cuckoo_village/encode_show.sh build-docker/mcv-p3 OUT.mp4
"""
import os
from pathlib import Path
import subprocess
import sys
import time

from PIL import ImageGrab

import capture as C

RATE, GRABS = 0.5, 15
CROP = (160, 220, 1120, 720)                   # the hatch, the dial and the square: 960 x 500


def main():
    out, minute = Path(sys.argv[1]), int(sys.argv[2])
    length = C.L.HOLD_HOUR if minute == 0 else C.L.HOLD_QUARTER
    lead = 4.0                                 # clock seconds for the engine to load
    env = dict(os.environ, WF_REST_PORT='0', WF_WALL_CLOCK=f'2026-12-12T{9 if minute == 0 else 10:02}:{(minute - 1) % 60:02}:{60 - lead:06.3f}@{RATE}')
    cmd = ['/build/wf-game/src/engine/wf_game',
           '-L' + str(C.ROOT / f'wflevels/{C.L.LEVEL}-standalone.iff'), '-rate30', '-width=1280', '-height=720', '--no-fps', '--vram-width=8192',
           '--vram-height=8192', '--vram-slot-width=1024', '--vram-slot-height=1024', '--vram-perm-width=8192', '--vram-perm-height=8192']
    with (out / f'show-{minute:02}.log').open('w') as log:
        proc = subprocess.Popen(cmd, cwd=C.ROOT / 'wfsource/source/game', env=env, stdout=log, stderr=subprocess.STDOUT)
        start = time.monotonic()
        try:
            with (out / f'show-{minute:02}.rgb').open('wb') as raw:
                first = start + lead / RATE
                for k in range(int(length / RATE * GRABS)):
                    time.sleep(max(0.0, first + k / GRABS - time.monotonic()))          # the clip's own frame rate
                    if proc.poll() is not None:
                        raise RuntimeError('the engine stopped')
                    raw.write(ImageGrab.grab(CROP, xdisplay=os.environ['DISPLAY']).convert('RGB').tobytes())
                late = time.monotonic() - first - length / RATE
        finally:
            if proc.poll() is None:
                proc.terminate()
            proc.wait(timeout=15)
    if late > .25:
        raise RuntimeError(f'finished {late:.2f} s late: the clip would jump; record fewer at once')
    print(f'show-{minute:02}: {length:.0f} s, finished {late:+.2f} s late')


if __name__ == '__main__':
    if '-h' in sys.argv[1:] or '--help' in sys.argv[1:] or len(sys.argv) != 3:
        sys.exit(__doc__)
    main()
