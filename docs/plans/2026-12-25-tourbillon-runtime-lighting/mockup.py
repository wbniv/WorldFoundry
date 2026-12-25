"""Write lighting.html (the runtime lighting steps) light.html (the lighting controls) and form.html (the settings form with depth and opacity), WebGL sketches on the tourbillon's three rings.

    python3 docs/plans/2026-12-25-tourbillon-runtime-lighting/mockup.py

The baked pictures are the shipped Codex maps. The flat pictures and the relief are derived here from the
same maps' cut-outs and colours, only for this sketch; Phase 1 paints the real ones in textures.py.
"""
import base64, io
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter

HERE = Path(__file__).resolve().parent
LEVEL = HERE.parents[2]/'wflevels/triple_axis_tourbillon'
import sys; sys.path[:0] = [str(LEVEL), str(HERE.parents[2]/'wflevels/clock_common')]
import joints, textures  # noqa: E402
PAINT = textures.build(radii=(joints.R_OUTER, joints.R_MIDDLE, joints.R_INNER), top=joints.TOP, arm_length=joints.ARM_LENGTH)

def uri(a):
    b = io.BytesIO(); Image.fromarray(a).save(b, 'PNG', optimize=True)
    return 'data:image/png;base64,'+base64.b64encode(b.getvalue()).decode()

def blur(a, r):
    pad = 12                                    # wrap along the ring, hold at the rims
    a = np.pad(np.pad(a, ((0, 0), (pad, pad)), 'wrap'), ((pad, pad), (0, 0)), 'edge')
    im = Image.fromarray((np.clip(a, 0, 1)*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r))
    return np.asarray(im, float)[pad:-pad, pad:-pad]/255

def maps(name):
    rgb = np.asarray(Image.open(LEVEL/f'{name}-source.png').convert('RGB'), float)
    solid = PAINT[name][..., 3] == 255
    h, w = solid.shape
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    ruby = blur(((r > 1.9*g) & (r > 60) & solid).astype(float), 1.2) > .5
    base = np.array((150, 152, 156) if name == 'bandmid' else (198, 150, 82), float)
    rng = np.random.default_rng(7)
    grain = rng.normal(size=(h, w)); grain = sum(np.roll(grain, s, 1) for s in range(-6, 7))/13
    flat = np.repeat(base[None, None], h, 0).repeat(w, 1)*(1+.10*grain[..., None])
    flat[ruby] = (150, 16, 44)
    # Height: the body is flat, falling away at the rims and at each opening; a ruby is a dome.
    y = (np.arange(h)+.5)/h
    rim = np.clip(np.minimum(y, 1-y)/.10, 0, 1)[:, None]
    body = blur(solid.astype(float), max(1, h/40))*rim
    dome = blur(ruby.astype(float), max(1, h/14))
    height = np.clip(.55*body+.45*dome, 0, 1)
    out = lambda c, a: np.dstack([np.clip(c, 0, 255).astype(np.uint8), a.astype(np.uint8)])
    mat = np.dstack([(height*255), ruby*255., np.zeros((h, w))])
    return uri(out(rgb, solid*255)), uri(out(flat, solid*255)), uri(np.clip(mat, 0, 255).astype(np.uint8))

NAMES = ('bandout', 'bandmid', 'bandin')
DATA = {n: maps(n) for n in NAMES}
RINGS = [(joints.R_OUTER, 'bandout'), (joints.R_MIDDLE, 'bandmid'), (joints.R_INNER, 'bandin')]
js = 'const MAPS={'+','.join(f'{n}:["{a}","{b}","{c}"]' for n, (a, b, c) in DATA.items())+'};\n'
js += 'const RINGS='+repr([[r, n] for r, n in RINGS])+f', HALF={joints.HALF}, THICK={joints.THICK};\n'
rings, lamps = (HERE/'rings.js').read_text(), (HERE/'lamps.js').read_text()
for page in ('lighting', 'light', 'form'):
    out = HERE/f'{page}.html'
    out.write_text((HERE/f'{page}.src.html').read_text().replace('/*DATA*/', js).replace('/*RINGS*/', rings).replace('/*LAMPS*/', lamps))
    print(out.name, out.stat().st_size)
