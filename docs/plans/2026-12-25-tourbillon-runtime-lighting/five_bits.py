"""Does relief stored at five bits a channel show steps? Lights metal.py's relief with a sharp highlight from
sixteen directions, once from the eight-bit slopes and once from five bits, and compares. Writes five-bits.png:
eight bits above, five bits below, a piece of the outer band at three screen pixels a texel.

    python3 docs/plans/2026-12-25-tourbillon-runtime-lighting/five_bits.py
"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(ROOT/'wflevels/clock_common'), str(ROOT/'wflevels/triple_axis_tourbillon')]
import joints, metal  # noqa: E402

RELIEF = metal.build(radii=(joints.R_OUTER, joints.R_MIDDLE, joints.R_INNER), top=joints.TOP, arm_length=joints.ARM_LENGTH)[1]
TURN = np.pi/8


def light(slope, angle, power=48):
    n = np.dstack([slope, np.ones(slope.shape[:2])])
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    h = np.array([np.cos(angle)*.42, np.sin(angle)*.42, 1])
    return np.clip(n @ (h/np.linalg.norm(h)), 0, 1)**power


def slopes(a, zoom, five):
    """Read bilinearly, as the GPU does, at `zoom` screen pixels a texel."""
    a = a[..., :2].astype(int)
    a = (a >> 3 << 3).astype(np.float32) if five else a.astype(np.float32)
    size = int(a.shape[1]*zoom), int(a.shape[0]*zoom)
    a = np.dstack([np.asarray(Image.fromarray(a[..., c]).resize(size, Image.BILINEAR)) for c in range(2)])
    return (a - (128 if five else metal.NEUTRAL))/metal.SCALE


print('highlight error from five bits, 0 to 255, over 16 light directions')
for name, zoom in (('bandout', .5), ('bandout', 1), ('bandout', 3), ('bearcap', 1), ('bearcap', 3), ('dialface', 1)):
    a, b = (slopes(RELIEF[name], zoom, five) for five in (False, True))
    error = 255*np.abs(np.array([light(a, k*TURN) - light(b, k*TURN) for k in range(16)]))
    print(f'{name:9s} {zoom:>3} px a texel   median {np.median(error):4.1f}   95% {np.percentile(error, 95):4.1f}   99.9% {np.percentile(error, 99.9):4.1f}')
piece = RELIEF['bandout'][:, :54]
rows = [np.hstack([light(slopes(piece, 3, five), k*TURN) for k in (2, 6, 10)]) for five in (False, True)]
Image.fromarray((255*np.vstack([np.pad(r, 4) for r in rows])).astype(np.uint8)).resize((990, 792)).save(HERE/'five-bits.png')
