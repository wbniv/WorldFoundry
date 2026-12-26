"""The arrow keys with the form closed: they turn and raise the lamp, show the dial, and write the same rows as the sliders.

In the linux-test container: xvfb-run -a python3 steer.py. The engine runs at a fixed 20 Hz, so a key held for 15 frames is
0.75 s, or 45 degrees at 60 a second.
"""
import sys
import numpy as np
from PIL import Image
from form import end, frames, out, session, shot
RIGHT, UP, A = 1 << 13, 1 << 11, 1
load = lambda name: np.asarray(Image.open(out / f'{name}.png').convert('RGB')).astype(int)
diff = lambda a, b, part=(slice(None), slice(None)): int((np.abs(load(a) - load(b)).max(-1)[part] > 8).sum())
DIAL, CLOCK = (slice(35, 135), slice(45, 140)), (slice(140, 720), slice(140, 1280))
bad = []


def check(ok, text):
    print('ok  ' if ok else 'FAIL', text); ok or bad.append(text)


for name, extra in (('steer', []), ('steer-timed', ['Movement=3'])):
    p, c = session(name, '10:08:27.0', ['Time of day=2', 'Camera drift=1', 'Lighting=1', *extra], extra=())
    try:
        frames(c, 14); shot(c, f'{name}-0')
        c.inject_input('joystick1_raw', RIGHT, duration_frames=15); frames(c, 4)
        c.inject_input('joystick1_raw', UP, duration_frames=5); frames(c, 2); shot(c, f'{name}-1')
        frames(c, 12); shot(c, f'{name}-2')
        c.inject_input('joystick1_raw', A, duration_frames=30); frames(c, 10); shot(c, f'{name}-3')
    finally:
        end(p, c)
check(diff('steer-0', 'steer-1', CLOCK) > 5000, f'the lamp moved: {diff("steer-0", "steer-1", CLOCK)} pixels of the clock change')
check(diff('steer-1', 'steer-2', DIAL) > 1000, f'the dial shows while steering and is gone two seconds later: {diff("steer-1", "steer-2", DIAL)} pixels')
check(diff('steer-0', 'steer-2', DIAL) == 0, 'nothing is left where the dial was')
check(diff('steer-1', 'steer-2', CLOCK) == 0, 'the lamp stays where it was put')
check(diff('steer-timed-0', 'steer-timed-1', CLOCK) == 0, 'while the minute hand aims the lamp the arrows do not')
check(diff('steer-timed-0', 'steer-timed-1', DIAL) > 1000, 'but the dial shows where it is')
print('FAIL' if bad else 'PASS'); sys.exit(bool(bad))
