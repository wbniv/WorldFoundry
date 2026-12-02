"""The yak texture sheet for Cloudgate Gompa: one 1024 x 512 sheet of painted fur, face, horn, hoof, cloth and brass.

Original procedural art (no scanned or borrowed material). The yak models in yaks.py map their faces into these
regions with explicit UVs; `REG` is the shared layout, in image space (u to the right, v DOWN from the top):

    body   (0   , 0  ) - (.5 , .5 )   dark shaggy flank fur, hanging strands
    skirt  (.5  , 0  ) - (1  , .5 )   long hanging fur: dark roots (top) to pale tips (bottom), one strip per tuft
    face   (0   , .5 ) - (.5 , 1  )   head fur: dark skull, rust brow, pale muzzle (v grows toward the nose)
    horn   (.5  , .5 ) - (.75, .75)   cream horn with growth rings and a dark tip (v grows toward the tip)
    hoof   (.75 , .5 ) - (1  , .75)   black cloven hoof, glossy
    cloth  (.5  , .75) - (.75, 1  )   woven blanket: red, blue and gold stripes
    misc   (.75 , .75) - (1  , 1  )   brass bell, tan rope, dark nostril, eye with a highlight

`pixels()` returns a flat RGBA list for Blender (rows bottom to top); `array()` returns the image-space array.
"""
import numpy as np

W, H = 1024, 512

REG = {'body': (0, 0, .5, .5), 'skirt': (.5, 0, 1, .5), 'face': (0, .5, .5, 1), 'horn': (.5, .5, .75, .75),
       'hoof': (.75, .5, 1, .75), 'cloth': (.5, .75, .75, 1), 'misc': (.75, .75, 1, 1)}


def _box(name):
    u0, v0, u1, v1 = REG[name]
    return int(u0 * W), int(v0 * H), int(u1 * W), int(v1 * H)


def _smooth1d(a, k):
    kernel = np.ones(k) / k
    return np.convolve(np.pad(a, (k, k), mode='wrap'), kernel, mode='same')[k:-k]


def _fur(rng, h, w, root, tip, mid=None, streak=.8, clump=14, wave=.0):
    """Hanging fur h x w x 3 (floats 0..255): per-column strands, clumps, and a root-to-tip colour ramp."""
    v = np.linspace(0, 1, h)[:, None]
    cols = rng.random(w)
    fine = _smooth1d(cols, 2)                                   # single strands, a pixel or two wide
    clumps = _smooth1d(rng.random(w), clump)                    # locks of strands
    clumps = (clumps - clumps.min()) / max(1e-6, np.ptp(clumps))
    drift = np.sin(v * rng.uniform(8, 16) + rng.random(w)[None, :] * 6.28) * wave
    strand = np.clip(.15 + .8 * fine[None, :] + .35 * clumps[None, :] + drift, 0, 1.3)
    break_up = (rng.random((h, w)) > .985 + .0)[:, :] * .25         # the odd fleck
    ramp = np.clip(v, 0, 1)
    root, tip = np.array(root, float), np.array(tip, float)
    base = root[None, None, :] * (1 - ramp[..., None]) + tip[None, None, :] * ramp[..., None]
    if mid is not None:
        m = np.array(mid, float)
        bump = np.exp(-((ramp - .55) ** 2) / .05)[..., None]
        base = base * (1 - .6 * bump) + m[None, None, :] * .6 * bump
    shade = (1 - streak) + streak * strand
    # sparse pale strands catching the light
    glint = (rng.random(w) > .93)[None, :] * (.35 * ramp)
    out = base * shade[..., None] * (.8 + .5 * clumps[None, :, None]) + 90 * (glint + break_up)[..., None]
    return out


def array():
    rng = np.random.default_rng(2612)
    img = np.zeros((H, W, 3))
    img[:] = (46, 36, 32)

    # body: dark brown-black with a warm bleached cast on top of each lock
    x0, y0, x1, y1 = _box('body')
    img[y0:y1, x0:x1] = _fur(rng, y1 - y0, x1 - x0, root=(24, 18, 16), tip=(78, 58, 44), mid=(52, 40, 34), clump=18)

    # skirt: long locks, black roots, ruddy middles, pale tips
    x0, y0, x1, y1 = _box('skirt')
    img[y0:y1, x0:x1] = _fur(rng, y1 - y0, x1 - x0, root=(26, 20, 18), tip=(150, 118, 88), mid=(70, 52, 40), clump=9, streak=.9, wave=.0)

    # face: black skull, rust brow, pale muzzle toward the nose (v grows toward the nose)
    x0, y0, x1, y1 = _box('face')
    h, w = y1 - y0, x1 - x0
    face = _fur(rng, h, w, root=(30, 22, 20), tip=(60, 46, 38), clump=6, streak=.8)
    v = np.linspace(0, 1, h)[:, None, None]
    muzzle = np.clip((v - .62) / .28, 0, 1)
    face = face * (1 - .8 * muzzle) + np.array((170, 140, 120))[None, None, :] * (.8 * muzzle) * (.7 + .3 * rng.random((h, w, 1)))
    brow = np.exp(-((v - .22) ** 2) / .004)
    face = face * (1 - .45 * brow) + np.array((120, 70, 40))[None, None, :] * .45 * brow
    img[y0:y1, x0:x1] = face

    # horn: cream with dark growth rings, a dark tip; u around the horn, v along it toward the tip
    x0, y0, x1, y1 = _box('horn')
    h, w = y1 - y0, x1 - x0
    v = np.linspace(0, 1, h)[:, None]
    u = np.linspace(0, 1, w)[None, :]
    horn = np.zeros((h, w, 3))
    horn[:] = (226, 214, 186)
    rings = (np.sin(v * 52) > .9) * .22
    veins = .03 * np.sin(u * 30 + v * 3) + .04 * rng.random((h, w))
    tipmix = np.clip((v - .78) / .2, 0, 1)
    horn = horn * (1 - rings[..., None] * .5 - veins[..., None])
    horn = horn * (1 - tipmix[..., None]) + np.array((38, 30, 26))[None, None, :] * tipmix[..., None]
    baseburn = np.clip((.12 - v) / .12, 0, 1)
    horn = horn * (1 - .4 * baseburn[..., None]) + np.array((120, 96, 64)) * .4 * baseburn[..., None]
    img[y0:y1, x0:x1] = horn

    # hoof: black, glossy highlight toward the top of the toe
    x0, y0, x1, y1 = _box('hoof')
    h, w = y1 - y0, x1 - x0
    v = np.linspace(0, 1, h)[:, None]
    hoof = np.zeros((h, w, 3))
    hoof[:] = (26, 24, 24)
    hoof += (np.exp(-((v - .3) ** 2) / .01) * 40)[..., None] * np.ones((1, w, 1))
    hoof += rng.random((h, w, 1)) * 10
    img[y0:y1, x0:x1] = hoof

    # cloth: woven stripes red / blue / gold / cream, with a visible weave
    x0, y0, x1, y1 = _box('cloth')
    h, w = y1 - y0, x1 - x0
    yy, xx = np.mgrid[0:h, 0:w]
    bands = [((176, 38, 34), 30), ((236, 218, 170), 4), ((48, 86, 160), 22), ((232, 176, 56), 8), ((176, 38, 34), 30),
             ((236, 218, 170), 4), ((48, 86, 160), 22), ((232, 176, 56), 8)]
    cloth = np.zeros((h, w, 3))
    pos, total = 0, sum(b for _, b in bands)
    for rgb, band in bands:
        a, b = int(pos / total * h), int((pos + band) / total * h)
        cloth[a:b + 1] = rgb
        pos += band
    weave = .88 + .12 * (((xx // 2) + (yy // 2)) % 2) + .05 * rng.random((h, w))
    img[y0:y1, x0:x1] = cloth * weave[..., None]

    # misc: four tiles: brass bell, rope, nostril, eye
    x0, y0, x1, y1 = _box('misc')
    h, w = y1 - y0, x1 - x0
    hh, hw = h // 2, w // 2
    yy, xx = np.mgrid[0:hh, 0:hw]
    brass = np.zeros((hh, hw, 3))
    brass[:] = (196, 148, 60)
    brass *= (.78 + .3 * np.sin(yy * .5)[..., None] + .08 * rng.random((hh, hw, 1)))
    brass += 60 * np.exp(-(((yy - hh * .3) ** 2 + (xx - hw * .35) ** 2) / 60))[..., None]
    img[y0:y0 + hh, x0:x0 + hw] = np.clip(brass, 0, 255)
    rope = np.zeros((hh, hw, 3))
    rope[:] = (178, 142, 96)
    rope *= (.7 + .3 * (np.sin((xx + yy) * .9) > 0))[..., None]
    img[y0:y0 + hh, x0 + hw:x1] = rope
    img[y0 + hh:y1, x0:x0 + hw] = (14, 10, 10)                         # nostril
    eye = np.zeros((hh, hw, 3))
    eye[:] = (22, 14, 10)
    eye += 18 * np.exp(-(((yy - hh * .5) ** 2 + (xx - hw * .5) ** 2) / 900))[..., None]
    eye += 230 * np.exp(-(((yy - hh * .3) ** 2 + (xx - hw * .62) ** 2) / 22))[..., None]   # the highlight
    img[y0 + hh:y1, x0 + hw:x1] = np.clip(eye, 0, 255)
    return np.clip(img, 0, 255)


def pixels():
    """Flat RGBA floats 0..1 for Blender, rows bottom to top."""
    a = array()[::-1] / 255.0
    rgba = np.concatenate([a, np.ones((H, W, 1))], axis=2)
    return rgba.reshape(-1).tolist()


if __name__ == '__main__':
    from PIL import Image
    import sys
    Image.fromarray(array().astype('uint8')).save(sys.argv[1] if len(sys.argv) > 1 else 'yak.png')
