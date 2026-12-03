"""The yak texture sheet for Cloudgate Gompa: one 1024 x 512 sheet of painted fur, face, horn, hoof, cloth and brass.

Original procedural art (no scanned or borrowed material): the hair is painted strand by strand, each strand a thin wavy
curve with its own length, tone and taper, laid over the ones under it (which are darker, as hair in shadow is), at twice
the sheet's resolution and averaged down. The yak models in yaks.py map their faces into these regions with explicit UVs;
`REG` is the shared layout, in image space (u to the right, v DOWN from the top):

    body   (0   , 0  ) - (.5 , .5 )   flank fur hanging from the spine (v 0) toward the belly (v 1), darker below
    skirt  (.5  , 0  ) - (1  , .5 )   long locks, root (top) to tip (bottom); below v .6 the tips are ragged and the gaps
                                      between them are pure black, which the engine's alpha cutout makes holes
    face   (0   , .5 ) - (.5 , 1  )   the head, wrapped round (u: 0 under the jaw, .5 the top) and along (v: neck to nose);
                                      eyes, nostrils, mouth and muzzle are painted where yaks.face_marks() says they are
    horn   (.5  , .5 ) - (.75, .75)   grey-cream horn with growth rings and a dark tip (v grows toward the tip)
    hoof   (.75 , .5 ) - (1  , .75)   black cloven hoof, glossy
    cloth  (.5  , .75) - (.75, 1  )   woven blanket: red, blue and gold stripes
    misc   (.75 , .75) - (1  , 1  )   eight 64 px tiles: brass, rope, nostril, eye / ear, eyelid skin, two spare

Black (every channel below 8) is transparent in the engine (textile-rs maps it to the RGB555 zero texel, alpha 0), so
every painted texel is kept above that, and only the skirt's tip gaps are black.

`pixels()` returns a flat RGBA list for Blender (rows bottom to top); `array()` returns the image-space array.
"""
from pathlib import Path
import sys

import numpy as np

W, H = 1024, 512
SS = 2                      # supersampling: strands are drawn at twice the size and averaged down
V_OPAQUE = .6               # skirt rows above this are solid fur (yaks.V_OPAQUE)
FLOOR = 10                  # no painted channel below this (8 and under would turn into a hole)

REG = {'body': (0, 0, .5, .5), 'skirt': (.5, 0, 1, .5), 'face': (0, .5, .5, 1), 'horn': (.5, .5, .75, .75),
       'hoof': (.75, .5, 1, .75), 'cloth': (.5, .75, .75, 1), 'misc': (.75, .75, 1, 1)}

# A black yak's coat (the commonest domestic colour): near-black roots, brown-black mid lengths, and the outer coat
# bleached rusty brown at the tips by the sun at altitude; the muzzle and the rims of the eyes greyish.
ROOT = np.array((20, 15, 13.))
MID = np.array((54, 42, 35.))
TIP = np.array((128, 94, 66.))
SHEEN = np.array((128, 122, 120.))
MUZZLE = np.array((128, 112, 98.))


def _box(name):
    u0, v0, u1, v1 = REG[name]
    return int(u0 * W), int(v0 * H), int(u1 * W), int(v1 * H)


def _marks():
    here = Path(__file__).resolve().parent
    for p in (str(here), str(here.parent / 'clock_common')):
        if p not in sys.path:
            sys.path.insert(0, p)
    import yaks
    return yaks.face_marks()


def strands(canvas, cover, rng, n, x0, y0, length, dx=0.0, wave=0.0, period=60.0, width=(1.0, 2.0), colour=None, taper=.75,
            dirs=None):
    """Draw n strands into canvas (h, w, 3, floats) at supersampled scale, later strands over earlier ones.

    x0, y0, length, dx (sideways drift over the length), wave (amplitude), width are arrays or scalars per strand, in
    supersampled pixels; colour(t, i) gives (n, k, 3) colours for the k samples t (0 root .. 1 tip) of strand i. With `dirs`
    (unit (dx, dy) per strand) the strand runs that way instead of down. x wraps (the regions tile round the models)."""
    h, w = cover.shape
    k = int(max(8, np.max(length) / 1.6))
    t = np.linspace(0, 1, k)[None, :]
    x0, y0, length = (np.broadcast_to(np.asarray(a, float), (n,))[:, None] for a in (x0, y0, length))
    dx, wave, period = (np.broadcast_to(np.asarray(a, float), (n,))[:, None] for a in (dx, wave, period))
    wd = rng.uniform(width[0], width[1], (n, 1)) * (1 - taper * t ** 2.2)
    phase = rng.uniform(0, 6.283, (n, 1))
    side = wave * np.sin(6.283 * t * length / period + phase) + dx * t * t
    if dirs is None:
        xs, ys = x0 + side, y0 + t * length
    else:
        ux, uy = dirs[:, 0:1], dirs[:, 1:2]
        xs = x0 + ux * t * length - uy * side
        ys = y0 + uy * t * length + ux * side
    col = colour(np.broadcast_to(t, (n, k)), np.arange(n))
    for off in np.arange(-1.5, 1.6, .5):
        keep = np.abs(off) <= wd / 2
        if not keep.any():
            continue
        xi = np.floor(xs + off).astype(int) % w
        yi = np.floor(ys).astype(int)
        ok = keep & (yi >= 0) & (yi < h)
        canvas[yi[ok], xi[ok]] = col[ok]
        cover[yi[ok], xi[ok]] = 1.0


def _down(a):
    """Average SS x SS blocks."""
    h, w = a.shape[:2]
    return a.reshape(h // SS, SS, w // SS, SS, *a.shape[2:]).mean(axis=(1, 3))


def _ramp(t, root, mid, tip, tip_from=.55):
    """Root to tip colour along a strand (n, k, 3)."""
    t = t[..., None]
    a = np.clip(t / tip_from, 0, 1)
    b = np.clip((t - tip_from) / (1 - tip_from), 0, 1)
    return np.where(t < tip_from, root * (1 - a) + mid * a, mid * (1 - b) + tip * b)


def _hair_colour(rng, n, tone=(.7, 1.25), bleach=(.0, 1.0), depth=None, sheen_at=None, root=ROOT):
    """A colour function for strands: each strand gets its own tone and amount of sun-bleach; deeper layers are darker."""
    tones = rng.uniform(*tone, n)
    bl = rng.uniform(*bleach, n) ** 1.5
    dep = np.ones(n) if depth is None else depth

    def f(t, i):
        tip = MID + (TIP - MID) * bl[i][:, None, None]
        c = _ramp(t, root, MID, tip) * (tones[i] * dep[i])[:, None, None]
        if sheen_at is not None:
            c = c + (SHEEN - c) * (.35 * np.exp(-((t - sheen_at[i][:, None]) / .08) ** 2))[..., None]
        return c
    return f


def body(rng):
    """Flank fur: layered strands hanging from the spine, darker toward the belly (the underside is in shadow)."""
    x0, y0, x1, y1 = _box('body')
    h, w = (y1 - y0) * SS, (x1 - x0) * SS
    canvas = np.zeros((h, w, 3))
    canvas[:] = ROOT * .9
    cover = np.zeros((h, w))
    layers = 4
    for layer in range(layers):
        n = 2600
        depth = np.full(n, .55 + .45 * layer / (layers - 1))
        length = rng.uniform(.18, .5, n) * h
        yy = rng.uniform(-.25 * h, h, n)
        sheen = rng.uniform(.25, .55, n)
        strands(canvas, cover, rng, n, rng.uniform(0, w, n), yy, length, dx=rng.normal(0, 6, n), wave=rng.uniform(1, 4, n),
                period=rng.uniform(70, 140, n), width=(1.2, 2.6), colour=_hair_colour(rng, n, depth=depth, sheen_at=sheen))
    img = _down(canvas)
    v = np.linspace(0, 1, img.shape[0])[:, None, None]
    img *= 1.2 - .55 * v ** 1.4                                  # the belly and lower legs in shadow
    return img


def skirt(rng):
    """Long locks root to tip: solid above V_OPAQUE, then ragged pointed tips with black (cut) gaps between them."""
    x0, y0, x1, y1 = _box('skirt')
    h, w = (y1 - y0) * SS, (x1 - x0) * SS
    canvas = np.zeros((h, w, 3))
    canvas[:] = MID * .55
    cover = np.zeros((h, w))
    # clumps of strands share an end, so the tips come to points in locks
    n_clumps = 110
    cx = rng.uniform(0, w, n_clumps)
    cend = rng.uniform(V_OPAQUE + .1, 1.0, n_clumps) * h
    cw = rng.uniform(9, 22, n_clumps)
    for layer in range(3):
        n = 3400
        c = rng.integers(0, n_clumps, n)
        off = rng.normal(0, 1, n) * cw[c]
        end = cend[c] * (1 - .1 * np.abs(off) / (2.5 * cw[c])) * rng.uniform(.95, 1.0, n) - layer * .02 * h   # pointed locks
        y_root = rng.uniform(-.1 * h, .05 * h, n)
        depth = np.full(n, .6 + .2 * layer)
        strands(canvas, cover, rng, n, cx[c] + off, y_root, end - y_root, dx=-off * .5, wave=rng.uniform(1, 5, n),
                period=rng.uniform(90, 200, n), width=(1.6, 3.2), taper=.8,
                colour=_hair_colour(rng, n, bleach=(.15, .9), depth=depth, sheen_at=rng.uniform(.2, .45, n), root=MID * .6))
    # (roots only a little darker than the hair: a lock's root edge lies on the coat, and a dark band there read as a row of tiles)
    solid = np.arange(h) < V_OPAQUE * h
    cover[solid] = 1.0
    img, cov = _down(canvas), _down(cover)
    img = np.maximum(img, FLOOR)
    img[cov < .5] = 0                                             # the gaps between the tips: holes in the engine
    return img


def _disc(img, cx, cy, rx, ry, colour, soft=1.5, mix=1.0):
    h, w = img.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    d = np.sqrt(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2)
    a = np.clip((1 - d) * max(rx, ry) / soft, 0, 1)[..., None] * mix
    img[:] = img * (1 - a) + np.asarray(colour, float) * a


def face(rng):
    """Short hair flowing from the poll toward the nose, curls on the forehead, a greyish muzzle with a dark nose pad,
    nostrils and mouth line, a pale rim round each eye, the jaw darker underneath."""
    marks = _marks()
    x0, y0, x1, y1 = _box('face')
    h, w = (y1 - y0) * SS, (x1 - x0) * SS
    canvas = np.zeros((h, w, 3))
    canvas[:] = ROOT
    cover = np.zeros((h, w))
    n = 9000
    xs, ys = rng.uniform(0, w, n), rng.uniform(-.05 * h, h, n)
    v = ys / h
    muzzle = np.clip((v - marks['muzzle_v'] + .1) / .16, 0, 1) ** 1.5
    tone_mix = muzzle

    def colour(t, i):
        base = _ramp(t, ROOT, MID, MID + (TIP - MID) * .5) * rng_t[i][:, None, None]
        return base * (1 - tone_mix[i][:, None, None]) + (MUZZLE * rng_t[i][:, None, None])[..., :] * tone_mix[i][:, None, None]
    rng_t = rng.uniform(.75, 1.3, n)
    strands(canvas, cover, rng, n, xs, ys, rng.uniform(8, 26, n) * SS, dx=rng.normal(0, 3, n), wave=rng.uniform(0, 2, n),
            period=30, width=(1.0, 2.0), colour=colour)
    # curls on the forehead and poll, between the horns and down to the brow
    # (a soft-edged patch: curls thin out away from its middle, so it reads as hair, not a pasted panel)
    nc = 3000
    cu = rng.normal(.5, .085, nc) * w
    cv = rng.normal((marks['poll_v'] + marks['brow_v']) / 2, .05, nc) * h
    ang = rng.uniform(0, 6.283, nc)
    radius = rng.uniform(3, 6, nc) * SS
    shade = rng.uniform(.55, 1.3, nc)
    turns = 9
    for j in range(turns):                    # each curl is a ring of short arcs, lit on one side and shadowed on the other
        a = ang + j * 6.283 / turns
        lit = (.62 + .38 * np.cos(a - 2.2)) * shade
        dirs = np.stack([np.cos(a + 1.57), np.sin(a + 1.57)], axis=1)
        strands(canvas, cover, rng, nc, cu + radius * np.cos(a), cv + radius * np.sin(a), radius * .8, width=(1.4, 2.6), taper=.3,
                dirs=dirs, colour=lambda t, i, lit=lit: _ramp(t, MID * .8, MID * 1.15, TIP * .75) * lit[i][:, None, None])
    img = _down(canvas)
    hh, ww = img.shape[:2]
    vv = np.linspace(0, 1, hh)[:, None, None]
    uu = np.linspace(0, 1, ww)[None, :, None]
    under = np.exp(-(np.minimum(uu, 1 - uu) / .1) ** 2) * (1 - np.clip((vv - .8) / .1, 0, 1))
    img *= 1 - .45 * under                                        # the jaw and throat underneath, in shadow
    # the nose pad: dark moist skin across the top front of the muzzle, mottled
    pad = np.clip((vv - marks['pad_v'] + .015) / .03, 0, 1) * np.exp(-((uu - .5) / .2) ** 2)
    skin = np.array((52, 46, 46.)) * (.85 + .3 * rng.random((hh, ww, 1)))
    img = img * (1 - pad) + skin * pad
    # pale hair rimming the eyes, then the eye socket shadow just round the eyeball
    for key in ('eye_r', 'eye_l'):
        u, v = marks[key]
        _disc(img, u * ww, v * hh, 26, 15, MUZZLE * .8, soft=10, mix=.55)
        _disc(img, u * ww, v * hh, 12, 8, ROOT * .8, soft=4, mix=.8)
    # flared nostrils: dark commas on the upper corners of the pad, with a pale wing round each
    for key, sgn in (('nostril_r', 1), ('nostril_l', -1)):
        u, v = marks[key]
        _disc(img, u * ww, v * hh, 16, 9, MUZZLE * 1.05, soft=5, mix=.6)
        _disc(img, u * ww + sgn * 2, v * hh, 10, 5, (16, 12, 12), soft=2.5)
    # the mouth line along each side of the muzzle, with a pale lip above it, and a pale chin
    for key in ('mouth_r', 'mouth_l'):
        u = marks[key] * ww
        for vy in range(int(marks['mouth_v0'] * hh), hh):
            uc = u
            _line = slice(max(0, int(uc - 2)), int(uc + 2))
            img[vy, _line] = img[vy, _line] * .3 + np.array((22, 18, 17.)) * .7
            hi = slice(int(uc + (5 if key == 'mouth_r' else -9)), int(uc + (9 if key == 'mouth_r' else -5)))
            img[vy, hi] = img[vy, hi] * .5 + MUZZLE * 1.2 * .5
    chin = np.exp(-(np.minimum(uu, 1 - uu) / .08) ** 2) * np.clip((vv - .86) / .06, 0, 1)
    img = img * (1 - .6 * chin) + MUZZLE * 1.1 * .6 * chin
    return img


def horn(rng):
    x0, y0, x1, y1 = _box('horn')
    h, w = y1 - y0, x1 - x0
    v = np.linspace(0, 1, h)[:, None]
    u = np.linspace(0, 1, w)[None, :]
    out = np.zeros((h, w, 3))
    out[:] = (178, 174, 166)
    fibre = np.convolve(rng.random(w), np.ones(5) / 5, mode='same')[None, :]        # fine lengthwise grain
    striation = .07 * (fibre - .5) + .025 * rng.random((h, w))
    rings = np.clip(np.sin(v * 64 + .4 * np.sin(u * 6.283)), 0, 1) ** 6 * .16 * (1 - v) ** 2     # growth rings near the base
    out *= (1 - striation - rings)[..., None]
    base = np.clip((.14 - v) / .14, 0, 1)
    out = out * (1 - .45 * base[..., None]) + np.array((96, 84, 70)) * .45 * base[..., None]
    grey = np.clip((v - .4) / .35, 0, 1)
    out = out * (1 - .55 * grey[..., None]) + np.array((104, 100, 98)) * .55 * grey[..., None]
    tip = np.clip((v - .8) / .18, 0, 1)
    out = out * (1 - tip[..., None]) + np.array((34, 30, 28)) * tip[..., None]
    return out


def hoof(rng):
    x0, y0, x1, y1 = _box('hoof')
    h, w = y1 - y0, x1 - x0
    v = np.linspace(0, 1, h)[:, None]
    out = np.zeros((h, w, 3))
    out[:] = (26, 24, 24)
    out += (np.exp(-((v - .3) ** 2) / .01) * 40)[..., None] * np.ones((1, w, 1))
    out += rng.random((h, w, 1)) * 10
    return out


def cloth(rng):
    x0, y0, x1, y1 = _box('cloth')
    h, w = y1 - y0, x1 - x0
    yy, xx = np.mgrid[0:h, 0:w]
    bands = [((176, 38, 34), 30), ((236, 218, 170), 4), ((48, 86, 160), 22), ((232, 176, 56), 8), ((176, 38, 34), 30),
             ((236, 218, 170), 4), ((48, 86, 160), 22), ((232, 176, 56), 8)]
    out = np.zeros((h, w, 3))
    pos, total = 0, sum(b for _, b in bands)
    for rgb, band in bands:
        a, b = int(pos / total * h), int((pos + band) / total * h)
        out[a:b + 1] = rgb
        pos += band
    weave = .88 + .12 * (((xx // 2) + (yy // 2)) % 2) + .05 * rng.random((h, w))
    return out * weave[..., None]


def misc(rng):
    """Eight 64 px tiles: brass bell, rope, nostril, eye (top row); ear, eyelid skin, two spare (bottom row)."""
    x0, y0, x1, y1 = _box('misc')
    h, w = y1 - y0, x1 - x0
    t = h // 2
    out = np.zeros((h, w, 3))
    yy, xx = np.mgrid[0:t, 0:t]
    brass = np.zeros((t, t, 3))
    brass[:] = (196, 148, 60)
    brass *= (.78 + .3 * np.sin(yy * .5)[..., None] + .08 * rng.random((t, t, 1)))
    brass += 60 * np.exp(-(((yy - t * .3) ** 2 + (xx - t * .35) ** 2) / 60))[..., None]
    rope = np.zeros((t, t, 3))
    rope[:] = (178, 142, 96)
    rope *= (.7 + .3 * (np.sin((xx + yy) * .9) > 0))[..., None]
    nostril = np.full((t, t, 3), 16.0)
    eye = np.zeros((t, t, 3))
    eye[:] = (24, 15, 11)
    r2 = (yy - t * .5) ** 2 + (xx - t * .5) ** 2
    eye += 30 * np.exp(-r2 / 260)[..., None] * np.array((1.0, .7, .45))          # a deep brown iris glow
    eye += 225 * np.exp(-(((yy - t * .33) ** 2 + (xx - t * .62) ** 2) / 10))[..., None]   # the highlight
    # ear: u round the ear, v base to tip: the back dark fur, the front paler skin, long pale hairs round the rim and tip
    v = np.linspace(0, 1, t)[:, None, None]
    u = np.linspace(0, 1, t)[None, :, None]
    front = (np.sin(u * 6.283) > 0)
    ear = np.where(front, np.array((92, 78, 72.)), MID * 1.05) * (.85 + .3 * rng.random((t, t, 1)))
    rim = np.exp(-(np.minimum(np.abs(u - .0), np.minimum(np.abs(u - .5), np.abs(u - 1.0))) / .07) ** 2)
    ear = ear * (1 - .7 * rim) + MUZZLE * 1.3 * .7 * rim
    ear = ear * (1 - .5 * np.clip((v - .7) / .3, 0, 1)) + MUZZLE * 1.2 * .5 * np.clip((v - .7) / .3, 0, 1)
    lid = np.full((t, t, 3), 34.0) * (.9 + .2 * rng.random((t, t, 1)))
    tiles = [brass, rope, nostril, eye, ear, lid, np.full((t, t, 3), 40.0), np.full((t, t, 3), 40.0)]
    for i, tile in enumerate(tiles):
        r, c = divmod(i, 4)
        out[r * t:(r + 1) * t, c * t:(c + 1) * t] = np.clip(tile, 0, 255)
    return out


def array():
    rng = np.random.default_rng(2612)
    img = np.zeros((H, W, 3))
    img[:] = (46, 36, 32)
    for name, paint in (('body', body), ('skirt', skirt), ('face', face), ('horn', horn), ('hoof', hoof), ('cloth', cloth),
                        ('misc', misc)):
        x0, y0, x1, y1 = _box(name)
        region = paint(rng)
        if name != 'skirt':
            region = np.maximum(region, FLOOR)
        img[y0:y1, x0:x1] = region
    return np.clip(img, 0, 255)


def pixels():
    """Flat RGBA floats 0..1 for Blender, rows bottom to top."""
    a = array()[::-1] / 255.0
    rgba = np.concatenate([a, np.ones((H, W, 1))], axis=2)
    return rgba.reshape(-1).tolist()


if __name__ == '__main__':
    from PIL import Image
    Image.fromarray(array().astype('uint8')).save(sys.argv[1] if len(sys.argv) > 1 else 'yak.png')
