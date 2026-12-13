#!/usr/bin/env python3
"""Colour and palette study of the Marigold Plaza concept painting (the plan's "visual target").

Reads ../concept-painting.png (a 224-colour indexed PNG) and measures it: weighted k-means in OKLab on the
palette entries and their pixel counts, three horizontal bands, a hue and value histogram, and contrast
ratios for the pairs the level needs (dial, hands, labels). Writes:

  palette-study.html   a self-contained 1440 x 900 page (render: task village:mockups does not cover this
                       subdirectory; run  bash docs/howto/cuckoo-clock-village/render_pngs.sh <this dir>)
  palette.json         every number on the page, so the level's generators can import the palette
  palette.gpl          the 12 measured colours as a GIMP and Blender palette

The rendered PNG can exceed the bundle's 512 KB limit: quantize it to 224 colours afterwards, as
build_mockups.shrink does.

Deterministic: the k-means starts from a fixed farthest-point seed, so the page rebuilds byte for byte.
usage: python3 build_palette_study.py        (-h shows this)
"""
import base64
import io
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
ART = HERE.parent / 'concept-painting.png'
K = 12            # swatches for the whole painting
K_BAND = 6        # swatches for each band
# the colours the plan already names (docs/plans/2026-12-12-mexican-cuckoo-village.md, "Models and texture maps")
PLAN = {'terracotta': '#a44834', 'oxblood': '#6f3228', 'cream': '#f1c397', 'coral': '#e18058', 'sand': '#d99b76',
        'violet': '#635a94', 'mauve': '#895d7e', 'plum': '#453943', 'marigold': '#f29a1d', 'magenta': '#c2337a',
        'turquoise': '#3aa0c8'}


def hex_rgb(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def rgb_hex(c):
    return '#%02x%02x%02x' % tuple(int(round(max(0, min(255, v)))) for v in c)


def to_lin(c):
    c = np.asarray(c, float) / 255.0
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def from_lin(c):
    c = np.clip(c, 0, 1)
    return 255.0 * np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)


def to_oklab(rgb):
    r, g, b = np.moveaxis(to_lin(rgb), -1, 0)
    l = 0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b
    m = 0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b
    s = 0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b
    l, m, s = np.cbrt(l), np.cbrt(m), np.cbrt(s)
    return np.stack([0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s,
                     1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s,
                     0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s], -1)


def from_oklab(lab):
    L, a, b = np.moveaxis(np.asarray(lab, float), -1, 0)
    l = (L + 0.3963377774 * a + 0.2158037573 * b) ** 3
    m = (L - 0.1055613458 * a - 0.0638541728 * b) ** 3
    s = (L - 0.0894841775 * a - 1.2914855480 * b) ** 3
    r = 4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s
    g = -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s
    bb = -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s
    return from_lin(np.stack([r, g, bb], -1))


def lch(lab):
    L, a, b = lab
    return float(L), float(math.hypot(a, b)), float(math.degrees(math.atan2(b, a)) % 360)


def luminance(rgb):
    r, g, b = to_lin(rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(c1, c2):
    a, b = luminance(c1), luminance(c2)
    hi, lo = max(a, b), min(a, b)
    return (hi + 0.05) / (lo + 0.05)


def kmeans(points, weights, k, iters=60):
    """Weighted k-means; fixed farthest-point start (deterministic)."""
    start = [int(np.argmax(weights))]
    for _ in range(k - 1):
        d = np.min([np.linalg.norm(points - points[i], axis=1) for i in start], axis=0)
        start.append(int(np.argmax(d * np.sqrt(weights))))
    centres = points[start].copy()
    for _ in range(iters):
        d = np.linalg.norm(points[:, None, :] - centres[None, :, :], axis=2)
        label = np.argmin(d, axis=1)
        new = centres.copy()
        for j in range(k):
            m = label == j
            if m.any():
                new[j] = np.average(points[m], axis=0, weights=weights[m])
        if np.allclose(new, centres, atol=1e-7):
            break
        centres = new
    d = np.linalg.norm(points[:, None, :] - centres[None, :, :], axis=2)
    label = np.argmin(d, axis=1)
    cover = np.array([weights[label == j].sum() for j in range(k)]) / weights.sum()
    order = np.argsort(-cover)
    return centres[order], cover[order]


def palette_of(im_rgb, mask, k):
    """Cluster the pixels of im_rgb (H x W x 3) selected by mask (H x W bool)."""
    px = im_rgb[mask]
    uniq, counts = np.unique(px.reshape(-1, 3), axis=0, return_counts=True)
    centres, cover = kmeans(to_oklab(uniq), counts.astype(float), k)
    rgb = from_oklab(centres)
    return [{'hex': rgb_hex(c), 'rgb': [int(round(v)) for v in c], 'cover': float(w), 'lch': lch(centres[i])}
            for i, (c, w) in enumerate(zip(rgb, cover))]


def word_hue(h, c):
    if c < 0.03:
        return 'grey'
    if 15 <= h < 75 and c < 0.09:
        return 'brown'
    for lim, name in ((20, 'rose'), (45, 'coral'), (70, 'orange'), (95, 'gold'), (130, 'olive'), (165, 'green'),
                      (200, 'teal'), (235, 'blue'), (275, 'indigo'), (315, 'violet'), (345, 'magenta'), (361, 'rose')):
        if h < lim:
            return name
    return 'rose'


def word_light(L):
    return 'deep' if L < 0.32 else 'dark' if L < 0.48 else 'mid' if L < 0.66 else 'light' if L < 0.84 else 'pale'


def name_of(entry):
    """The plan's own colour name when the swatch is within 0.06 OKLab of one, else a hue and value word pair."""
    lab = to_oklab(np.array(entry['rgb'], float))
    best, bd = None, 9.0
    for n, h in PLAN.items():
        d = float(np.linalg.norm(lab - to_oklab(np.array(hex_rgb(h), float))))
        if d < bd:
            best, bd = n, d
    if bd < 0.06:
        return best, bd
    L, c, h = entry['lch']
    return '%s %s' % (word_light(L), word_hue(h, c)), bd


def ramp(hex_from, hex_to, n):
    a, b = to_oklab(np.array(hex_rgb(hex_from), float)), to_oklab(np.array(hex_rgb(hex_to), float))
    return [rgb_hex(from_oklab(a + (b - a) * t)) for t in np.linspace(0, 1, n)]


def grade(hexes, mode):
    """Illustrative day and night grades of the painting's dusk colours. NOT in the art: a proposal to look at."""
    out = []
    for h in hexes:
        L, a, b = to_oklab(np.array(hex_rgb(h), float))
        if mode == 'night':
            L, a, b = L * 0.62, a * 0.88, b * 0.88 - 0.025          # darker, slightly cooler
        elif mode == 'day':
            L, a, b = min(0.97, L * 0.82 + 0.17), a * 0.9, b * 0.9 + 0.012   # lighter, slightly warmer
        out.append(rgb_hex(from_oklab(np.array([L, a, b]))))
    return out


def main():
    if len(sys.argv) > 1:
        print(__doc__)
        return 0
    im = Image.open(ART).convert('RGB')
    arr = np.asarray(im)
    H, W, _ = arr.shape
    full = np.ones((H, W), bool)
    whole = palette_of(arr, full, K)
    bands = {}
    for name, (y0, y1) in (('upper third: sky, towers, strings', (0, H // 3)),
                           ('middle third: facades, arches, performers', (H // 3, 2 * H // 3)),
                           ('lower third: square, fountain, candles', (2 * H // 3, H))):
        m = np.zeros((H, W), bool)
        m[y0:y1] = True
        bands[name] = palette_of(arr, m, K_BAND)
    for e in whole:
        e['name'], e['plan_distance'] = name_of(e)
        e['plan_distance'] = round(float(e['plan_distance']), 4)
    # hue histogram (24 bins), weighted by coverage and chroma; value histogram (8 bins)
    uniq, counts = np.unique(arr.reshape(-1, 3), axis=0, return_counts=True)
    lab = to_oklab(uniq)
    hue = np.degrees(np.arctan2(lab[:, 2], lab[:, 1])) % 360
    chroma = np.hypot(lab[:, 1], lab[:, 2])
    hbins = np.zeros(24)
    hrgb = np.zeros((24, 3))
    for i in range(len(uniq)):
        b = int(hue[i] // 15) % 24
        w = counts[i] * chroma[i]
        hbins[b] += w
        hrgb[b] += uniq[i] * w
    hrgb = hrgb / np.maximum(hbins[:, None], 1e-9)
    hbins = hbins / hbins.sum()
    vbins = np.histogram(lab[:, 0], bins=8, range=(0, 1), weights=counts)[0].astype(float)
    vbins = vbins / vbins.sum()
    # mean lightness and chroma
    mean_L = float(np.average(lab[:, 0], weights=counts))
    mean_C = float(np.average(chroma, weights=counts))
    # contrast table for what the level has to read
    cream, plum, gold, ox = '#f1c397', '#453943', '#f29a1d', '#6f3228'
    deep = min(whole, key=lambda e: e['lch'][0])['hex']
    pairs = [('dial ink (plum) on dial cream', plum, cream, 'the Roman and Arabic numerals'),
             ('hands (oxblood) on dial cream', ox, cream, 'the hour and minute hands'),
             ('candle gold on the deepest dusk tone', gold, deep, 'lit windows and candles at night'),
             ('cream on the deepest dusk tone', cream, deep, 'the lit dial face at night'),
             ('violet on cream', '#635a94', cream, 'papel picado cut-outs on cream plaster'),
             ('marigold on violet', '#f29a1d', '#635a94', 'marigold mounds against the dusk sky'),
             ('turquoise on terracotta', '#3aa0c8', '#a44834', 'door and shutter accents on plaster')]
    table = [{'pair': n, 'fg': f, 'bg': b, 'use': u,
              'ratio': round(float(contrast(hex_rgb(f), hex_rgb(b))), 2)} for n, f, b, u in pairs]
    # ramps for the three hero families
    ramps = {'terracotta to oxblood (plaster and tile)': ramp('#e18058', '#6f3228', 6),
             'cream to plum (light and shadow on plaster)': ramp('#f1c397', '#453943', 6),
             'violet to plum (the dusk sky and its depth)': ramp('#8f86c0', '#2f2733', 6),
             'marigold to oxblood (flowers, flames, glow)': ramp('#f6c24a', '#8a3a12', 6)}
    base = [e['hex'] for e in whole]
    grades = {'dusk (the painting, as measured)': base, 'night (illustrative grade)': grade(base, 'night'),
              'day (illustrative grade)': grade(base, 'day')}
    data = {'source': 'concept-painting.png', 'size': [W, H], 'k': K, 'mean_oklab_lightness': round(mean_L, 3),
            'mean_oklab_chroma': round(mean_C, 3), 'palette': whole,
            'bands': bands, 'hue_bins_15deg': [round(float(v), 4) for v in hbins],
            'value_bins': [round(float(v), 4) for v in vbins], 'contrast': table,
            'ramps': ramps, 'grades': grades,
            'note': 'grades are proposals computed in OKLab (night: L x 0.62, chroma x 0.88, b - 0.025; day: L x 0.82 + 0.17, '
                    'chroma x 0.9, b + 0.012), not colours measured from art'}
    (HERE / 'palette.json').write_text(json.dumps(data, indent=1, sort_keys=True) + '\n')
    gpl = ['GIMP Palette', 'Name: Marigold Plaza (measured from the concept painting)', 'Columns: 4', '#']
    for e in whole:
        gpl.append('%3d %3d %3d\t%s %s (%.1f%%)' % (*e['rgb'], e['name'], e['hex'], 100 * e['cover']))
    (HERE / 'palette.gpl').write_text('\n'.join(gpl) + '\n')
    (HERE / 'palette-study.html').write_text(page(data, im))
    print('palette-study.html, palette.json, palette.gpl written; mean OKLab L %.2f, chroma %.3f' % (mean_L, mean_C))
    return 0


def txt_on(hexc):
    return '#17141a' if luminance(hex_rgb(hexc)) > 0.35 else '#f6efe6'


def swatch(e, big=True):
    w = 'width:%dpx' % (104 if big else 74)
    h = 52 if big else 34
    label = ''
    if big:
        label = ('<div class="n">%s</div><div class="s">%s<br>%.1f %%<br>L %.2f C %.2f h %d</div>'
                 % (e.get('name', ''), e['hex'], 100 * e['cover'], e['lch'][0], e['lch'][1], e['lch'][2]))
    else:
        label = '<div class="s">%s<br>%.0f %%</div>' % (e['hex'], 100 * e['cover'])
    return ('<div class="sw" style="%s"><div class="c" style="background:%s;height:%dpx;color:%s"></div>%s</div>'
            % (w, e['hex'], h, txt_on(e['hex']), label))


def page(d, im):
    buf = io.BytesIO()
    im.resize((576, 324), Image.LANCZOS).quantize(colors=96, method=Image.Quantize.MEDIANCUT,
                                                  dither=Image.Dither.NONE).save(buf, 'PNG', optimize=True)
    thumb = 'data:image/png;base64,' + base64.b64encode(buf.getvalue()).decode()
    css = '''*{box-sizing:border-box}body{margin:0;width:1440px;height:900px;overflow:hidden;background:#1d1820;color:#efe6da;
font:13px/1.35 system-ui,sans-serif}h1{margin:0;font-size:22px;font-weight:600}h2{margin:0 0 6px;font-size:13px;letter-spacing:.06em;
text-transform:uppercase;color:#c9b8a6}.p{position:absolute}.sw{display:inline-block;vertical-align:top;margin:0 8px 8px 0}
.c{border-radius:6px;border:1px solid #0006}.n{font-weight:600;margin-top:3px}.s{font:11px/1.3 ui-monospace,monospace;color:#bda;color:#b9ad9f}
.row{white-space:nowrap}table{border-collapse:collapse;font-size:12px}td,th{padding:3px 8px;text-align:left;border-bottom:1px solid #3a3340}
.bar{display:inline-block;vertical-align:bottom;width:19px;margin-right:2px;border-radius:2px 2px 0 0}small{color:#a89b8c}'''
    o = ['<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Marigold Plaza: colour and palette study</title><style>%s</style></head><body>' % css]
    o.append('<div class="p" style="left:30px;top:18px"><h1>Marigold Plaza: colour and palette study</h1>'
             '<small>Measured from the concept painting (the visual target), %d &times; %d, weighted k-means in OKLab. '
             'Illustrative grades are proposals, not art.</small></div>' % tuple(d['size']))
    o.append('<div class="p" style="left:30px;top:70px"><img src="%s" width="576" height="324" style="border-radius:8px;display:block"></div>' % thumb)
    o.append('<div class="p" style="left:30px;top:404px;width:576px"><h2>Value (OKLab lightness, 8 steps, dark to light)</h2><div style="height:70px">')
    vmax = max(d['value_bins'])
    for i, v in enumerate(d['value_bins']):
        g = int(255 * (i + 0.5) / 8)
        o.append('<span class="bar" style="width:66px;height:%dpx;background:rgb(%d,%d,%d)"></span>' % (max(2, 66 * v / vmax), g, g, g))
    o.append('</div><small>mean lightness %.2f, mean chroma %.3f: a saturated, mid-dark picture whose light comes from small '
             'warm areas.</small></div>' % (d['mean_oklab_lightness'], d['mean_oklab_chroma']))
    o.append('<div class="p" style="left:30px;top:540px;width:576px"><h2>Hue weight (24 bins of 15&deg;, by coverage &times; chroma)</h2><div style="height:100px">')
    hb = d['hue_bins_15deg']
    hmax = max(hb)
    # bar colours: the bin's mean colour from the data is not stored; recompute a representative hue colour
    for i, v in enumerate(hb):
        c = rgb_hex(from_oklab(np.array([0.68, 0.12 * math.cos(math.radians(i * 15 + 7.5)), 0.12 * math.sin(math.radians(i * 15 + 7.5))])))
        o.append('<span class="bar" style="height:%dpx;background:%s"></span>' % (max(2, 96 * v / hmax), c))
    o.append('</div><small>0&deg; rose, 45&deg; coral, 80&deg; gold, 150&deg; green, 200&deg; teal, 260&deg; indigo, 300&deg; violet, 340&deg; magenta</small></div>')
    o.append('<div class="p" style="left:30px;top:690px;width:576px"><h2>What the level has to read (WCAG contrast)</h2><table>')
    for t in d['contrast']:
        ok = 'ok' if t['ratio'] >= 4.5 else 'low' if t['ratio'] >= 3 else 'weak'
        o.append('<tr><td><span style="display:inline-block;width:26px;height:14px;background:%s;border:1px solid #fff4;vertical-align:middle"></span> '
                 '<span style="display:inline-block;width:12px;height:14px;background:%s;vertical-align:middle"></span></td><td>%s</td><td><b>%.2f</b> %s</td><td><small>%s</small></td></tr>'
                 % (t['bg'], t['fg'], t['pair'], t['ratio'], ok, t['use']))
    o.append('</table></div>')
    # right column
    o.append('<div class="p" style="left:640px;top:62px;width:780px"><h2>The painting in 12 colours (by coverage)</h2><div class="row" style="white-space:normal">')
    for e in d['palette']:
        o.append(swatch(e))
    o.append('</div>')
    o.append('<h2 style="margin-top:6px">By band (six colours each)</h2>')
    for name, pal in d['bands'].items():
        o.append('<div style="margin-bottom:0"><small>%s</small><div class="row">' % name)
        for e in pal:
            o.append(swatch(e, False))
        o.append('</div></div>')
    o.append('<h2 style="margin-top:6px">Ramps for the hero families (OKLab steps)</h2>')
    for name, r in d['ramps'].items():
        o.append('<div class="row"><span style="display:inline-block;width:250px"><small>%s</small></span>' % name)
        for c in r:
            o.append('<span style="display:inline-block;width:52px;height:16px;background:%s;vertical-align:middle"></span>' % c)
        o.append('</div>')
    o.append('<h2 style="margin-top:6px">The same 12 colours graded (day and night are proposals)</h2>')
    for name, hs in d['grades'].items():
        o.append('<div class="row"><span style="display:inline-block;width:250px"><small>%s</small></span>' % name)
        for c in hs:
            o.append('<span style="display:inline-block;width:43px;height:18px;background:%s;vertical-align:middle"></span>' % c)
        o.append('</div>')
    o.append('<small>Pure black is the engine&rsquo;s transparent key: no swatch is black; the deepest measured tone is used for shadow.</small></div>')
    o.append('</body></html>')
    return ''.join(o)


if __name__ == '__main__':
    raise SystemExit(main())
