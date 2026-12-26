"""The new rows in the real settings form over the running clock (linux-test container, under xvfb-run).

Walks down the Lighting sheet, changes each new row and photographs it: build-docker/ui/new-*.png. A lamp program is linked
only once a row asks for one, and the picture changes with every row.
"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / '2026-12-25-tourbillon-runtime-lighting/phase3-checks'))
from form import end, frames, out, session, settled  # noqa: E402
from s9 import A, DOWN, LEFT, press  # noqa: E402

p, c = session('new', '10:08:27.0', ['Lighting=1', 'Metal=2', 'Rings=6', 'Camera drift=1', 'Time of day=2'])
read = lambda n: np.asarray(Image.open(out / f'new-{n}.png').convert('RGB')).astype(int)
linked = lambda: (out / 'new.log').read_text().count('Lamp program linked')
try:
    frames(c, 10); settled(c, 'new-top')
    for _ in range(7): press(c, DOWN)
    settled(c, 'new-distance'); print('Distance reached; lamp programs linked:', linked()); assert linked() == 0
    press(c, A)
    for _ in range(18): press(c, LEFT)
    press(c, A); settled(c, 'new-near'); print('Distance changed:', linked())
    press(c, DOWN); press(c, A)
    for _ in range(12): press(c, LEFT)
    press(c, A); settled(c, 'new-spread'); print('Spread changed:', linked())
    press(c, DOWN); press(c, A); press(c, DOWN); press(c, A); settled(c, 'new-strip'); print('Lamp shape changed:', linked())
    press(c, DOWN); press(c, A); settled(c, 'new-shadows'); print('Ring shadows changed:', linked())
finally:
    end(p, c)
steps = ['distance', 'near', 'spread', 'strip', 'shadows']
for a, b in zip(steps, steps[1:]):
    d = abs(read(a) - read(b)).max(-1); print(f'{a} to {b}: {(d[:, :300] > 8).sum() + (d[:, 1000:] > 8).sum()} pixels of the clock beside the form changed')
