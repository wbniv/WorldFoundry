#!/usr/bin/env python3
"""Reconsider the papel picado colours against the measured palette.

Reads the shipped strip (wflevels/mexican_cuckoo_village/textures/src/papel-picado-strip.png: eight banners, one per
design, 300 px each) and palette.json (palette_study.py), and writes in this directory:

  flag-colours.json   the strip's present colours, the proposed bank, contrast numbers against the sky and wall tones
  flag-colours.html   a 1440 x 900 page: the present strip and the proposed one on the painting's own sky and wall tones
  (the recoloured strip, a PREVIEW, is embedded in the page; it is not written to the level)

The recolour keeps each banner's cut-outs and its light-and-dark detail: every pixel keeps its offset from the banner's
median lightness (OKLab) and takes the target colour's hue and chroma. Black stays black (the engine's transparent key).
Deterministic.   python3 flag_colours.py
"""
import base64
import io
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3] / 'docs/howto/cuckoo-clock-village/palette-study'))
import palette_study as P  # noqa: E402

STRIP = HERE.parents[3] / 'wflevels/mexican_cuckoo_village/textures/src/papel-picado-strip.png'
N = 8
# The proposed bank, in the strip's design order. Every colour is a measured swatch, or a measured swatch at a lighter
# value where its own value would melt into the sky and walls it hangs in front of (violet, coral, mauve: contrast
# about 2.0 against them); the tint keeps the swatch's hue and chroma and lifts OKLab lightness to the given value.
BANK = [('marigold', None), ('magenta', None), ('cream', None), ('dusk blue', None),
        ('violet', 0.74), ('sand', None), ('coral', 0.78), ('marigold', 0.84)]


def swatch(pal, name):
    return next(e['rgb'] for e in pal if e['name'] == name)


def target(pal, name, light):
    rgb = np.array(swatch(pal, name), float)
    if light is None:
        return rgb
    L, a, b = P.to_oklab(rgb)
    return P.from_oklab(np.array([light, a, b]))


def contrast_stats(rgb, backs):
    c = [P.contrast(rgb, P.hex_rgb(b)) for b in backs]
    return round(min(c), 2), round(sum(c) / len(c), 2)


def recolour(cell, tgt):
    """cell: H x W x 3 uint8; black stays black; lightness detail kept; hue and chroma from the target."""
    mask = cell.reshape(-1, 3).max(axis=1) > 12
    lab = P.to_oklab(cell.reshape(-1, 3).astype(float))
    med = float(np.median(lab[mask, 0]))
    tl = P.to_oklab(tgt)
    out = lab.copy()
    out[:, 0] = np.clip(lab[:, 0] - med + tl[0], 0.05, 0.98)
    out[:, 1] = tl[1]
    out[:, 2] = tl[2]
    rgb = np.clip(P.from_oklab(out), 8, 255)
    rgb[~mask] = 0
    return np.round(rgb).astype(np.uint8).reshape(cell.shape)


def uri(im, w=None):
    if w:
        im = im.resize((w, int(im.height * w / im.width)), Image.LANCZOS)
    buf = io.BytesIO()
    im.quantize(colors=48, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).save(buf, 'PNG', optimize=True)
    return 'data:image/png;base64,' + base64.b64encode(buf.getvalue()).decode()


def on_back(strip, back_hex, width):
    """The strip composited on a flat backdrop (black is the hole: the backdrop shows through)."""
    a = np.asarray(strip.convert('RGB'))
    hole = a.max(axis=2) <= 12
    bg = np.empty_like(a)
    bg[:] = P.hex_rgb(back_hex)
    out = np.where(hole[..., None], bg, a)
    return Image.fromarray(out)


def main():
    d = json.loads((HERE / 'palette.json').read_text())
    pal = d['palette']
    bands = list(d['bands'].values())
    sky = [e['hex'] for e in bands[0]]
    walls = [e['hex'] for e in bands[1]]
    src = np.asarray(Image.open(STRIP).convert('RGB'))
    H, W, _ = src.shape
    cw = W // N
    old, new, rows = [], [], []
    out = src.copy()
    for i, (name, light) in enumerate(BANK):
        cell = src[:, i * cw:(i + 1) * cw]
        mask = cell.reshape(-1, 3).max(axis=1) > 12
        med = np.median(cell.reshape(-1, 3)[mask], axis=0)
        tgt = target(pal, name, light)
        out[:, i * cw:(i + 1) * cw] = recolour(cell, tgt)
        oh, nh = P.rgb_hex(med), P.rgb_hex(tgt)
        rows.append({'design': i + 1, 'present': oh, 'proposed': nh, 'from': name + ('' if light is None else ' at L %.2f' % light),
                     'present_vs_sky_walls': [float(v) for v in contrast_stats(med, sky + walls)],
                     'proposed_vs_sky_walls': [float(v) for v in contrast_stats(tgt, sky + walls)]})
        old.append(oh)
        new.append(nh)
    new_strip = Image.fromarray(out)
    pres = Image.fromarray(src)
    (HERE / 'flag-colours.json').write_text(json.dumps({
        'strip': 'wflevels/mexican_cuckoo_village/textures/src/papel-picado-strip.png', 'banners': rows,
        'backdrops': {'sky': sky, 'walls': walls},
        'mean_contrast': {'present': round(float(np.mean([r['present_vs_sky_walls'][1] for r in rows])), 2),
                          'proposed': round(float(np.mean([r['proposed_vs_sky_walls'][1] for r in rows])), 2)},
        'note': 'preview only; the strip in the level is unchanged until the recolour is applied and cooked'}, indent=1) + '\n')
    css = '''*{box-sizing:border-box}body{margin:0;width:1440px;height:900px;overflow:hidden;background:#1d1820;color:#efe6da;
font:13px/1.35 system-ui,sans-serif}h1{margin:0;font-size:22px;font-weight:600}h2{margin:14px 0 4px;font-size:13px;letter-spacing:.06em;
text-transform:uppercase;color:#c9b8a6}small{color:#a89b8c}.sw{display:inline-block;width:150px;margin-right:6px}
.sw i{display:block;height:22px;border-radius:3px}table{border-collapse:collapse;font-size:12px}td,th{padding:2px 8px;text-align:left;border-bottom:1px solid #3a3340}
img{display:block;border-radius:4px}'''
    o = ['<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Marigold Plaza: papel picado colours</title><style>%s</style></head><body>' % css]
    o.append('<div style="padding:16px 30px"><h1>Papel picado colours, reconsidered against the measured palette</h1>'
             '<small>Top rows: the shipped strip (Codex\'s colours). Bottom rows: the proposed bank, every colour a measured swatch '
             '(violet, coral and one marigold lifted in value so they read on the sky and walls). The same cut-outs, seen on the painting\'s own sky and wall tones. A preview: the level is unchanged.</small>')
    backs = [('on the dusk sky (violet-magenta, band 1)', '#7059c2'), ('on a terracotta wall (band 2)', '#a74f40')]
    for label, strip, key in (('PRESENT (shipped strip, Codex\'s colours)', pres, 'present'), ('PROPOSED (measured bank)', new_strip, 'proposed')):
        o.append('<h2>%s</h2><div style="height:24px">' % label)
        for r in rows:
            o.append('<span style="display:inline-block;width:131px;margin-right:6px;font:11px ui-monospace,monospace;white-space:nowrap">'
                     '<i style="display:inline-block;width:34px;height:14px;background:%s;vertical-align:middle;margin-right:4px"></i>%s</span>'
                     % (r[key], r[key]))
        o.append('</div>')
        for bl, bh in backs:
            o.append('<small>%s</small><img src="%s" width="1100" height="151">' % (bl, uri(on_back(strip, bh, 1100), 1100)))
    mean = json.loads((HERE / 'flag-colours.json').read_text())['mean_contrast'] if (HERE / 'flag-colours.json').exists() else {}
    o.append('<div style="position:absolute;left:1160px;top:92px;width:250px;font-size:12px"><b>Contrast against the painting\'s sky and wall tones</b> (mean over the twelve tones; 1 is invisible, 4.5 is easy)<table>')
    for r in rows:
        o.append('<tr><td>%d</td><td>%.1f</td><td>&rarr;</td><td><b>%.1f</b></td></tr>' % (r['design'], r['present_vs_sky_walls'][1], r['proposed_vs_sky_walls'][1]))
    o.append('</table><p><small>Present: %.2f mean. Proposed: %.2f. Lime and yellow, absent from the painting, are gone; turquoise becomes the painting\'s pale dusk blue.</small></p></div></div></body></html>' % (
        np.mean([r['present_vs_sky_walls'][1] for r in rows]), np.mean([r['proposed_vs_sky_walls'][1] for r in rows])))
    (HERE / 'flag-colours.html').write_text(''.join(o))
    print('flag-colours.html, flag-colours.json written')
    for r in rows:
        print(r['design'], r['present'], '->', r['proposed'], r['from'], tuple(map(float, r['present_vs_sky_walls'])), tuple(map(float, r['proposed_vs_sky_walls'])))


if __name__ == '__main__':
    raise SystemExit(main())
