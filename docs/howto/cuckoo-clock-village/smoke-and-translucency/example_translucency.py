"""The worked example for smoke-and-translucency.md: four small diagrams drawn from the module's own numbers.

    scripts/in-linux-container.sh bash -c 'cd /src/docs/howto/cuckoo-clock-village/smoke-and-translucency && python3 example_translucency.py'

Writes example-translucency.png (a chimney whose stack top shares the cap's plane, found by the coplanar check, beside
the fix; one Gompa smoke puff over its 9 s cycle; how stacked translucent layers add up; a cloud sea in section) and
example-translucency.json (the numbers behind them).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[3] / 'wflevels' / 'clock_common'))
import translucency as TR  # noqa: E402
import zfight as Z  # noqa: E402
from clock_mesh import Mesh  # noqa: E402

INK, GREY = (30, 30, 30), (120, 120, 120)


def chimneys():
    old, new = Mesh('old'), Mesh('new')
    for m, stack_top in ((old, 3.0), (new, 2.96)):
        m.box((-.18, -.18, 2.0), (.18, .18, stack_top), 'basalt')
        m.box((-.22, -.22, 2.92), (.22, .22, 3.0), 'dark')
    return old, new


def main():
    img = Image.new('RGB', (1440, 900), (246, 244, 238))
    d = ImageDraw.Draw(img)
    old, new = chimneys()
    found_old, found_new = Z.coplanar_overlaps(old), Z.coplanar_overlaps(new)

    # 1. chimney elevations
    d.text((40, 30), 'Coplanar faces: stack top in the cap top plane (left) flickers; stack ends inside the cap (right)', fill=INK)
    S = 260
    for k, (m, found, label) in enumerate(((old, found_old, f'{len(found_old)} overlap'), (new, found_new, 'none'))):
        ox, base = 160 + k * 300, 400
        sx = lambda x: ox + x * S                                           # noqa: E731
        sz = lambda z: base - (z - 2.0) * S                                 # noqa: E731
        top = max(v[2] for f, c in zip(m.faces, m.colors) if c == 'basalt' for v in (m.vertices[i] for i in f))
        d.rectangle([sx(-.18), sz(top), sx(.18), sz(2.0)], fill=(70, 72, 78), outline=INK)
        d.rectangle([sx(-.22), sz(3.0), sx(.22), sz(2.92)], fill=(38, 36, 34), outline=INK)
        if found:
            d.line([sx(-.24), sz(3.0) - 2, sx(.24), sz(3.0) - 2], fill=(220, 40, 40), width=4)
        d.text((ox - 70, base + 12), f'stack top {top:.2f} m, cap top 3.00 m: {label}', fill=INK)

    # 2. a smoke puff's cycle
    ox, oy, W_, H = 760, 70, 620, 300
    d.text((ox, oy - 40), 'One Gompa smoke puff over its 9 s cycle (phase 0): opacity (orange), rise in m (blue)', fill=INK)
    d.rectangle([ox, oy, ox + W_, oy + H], outline=GREY)
    poses = [TR.smoke_pose(9 * k / 200, 0, (0, 0, 0)) for k in range(201)]
    d.line([(ox + W_ * k / 200, oy + H - H * p['opacity']) for k, p in enumerate(poses)], fill=(230, 120, 30), width=3)
    d.line([(ox + W_ * k / 200, oy + H - H * p['z'] / 2.4) for k, p in enumerate(poses)], fill=(40, 100, 200), width=3)
    for s in range(10):
        d.text((ox + W_ * s / 9 - 4, oy + H + 6), f'{s}', fill=GREY)
    d.text((ox + W_ + 8, oy - 4), '1 / 2.4 m', fill=GREY)
    d.text((ox + W_ + 8, oy + H - 10), '0', fill=GREY)

    # 3. stacked layers
    ox, oy, W_, H = 120, 560, 520, 260
    d.text((ox, oy - 40), 'Stacked translucent layers: 1 - (1 - a)^n', fill=INK)
    d.rectangle([ox, oy, ox + W_, oy + H], outline=GREY)
    for a, colour in ((.32, (90, 150, 90)), (.42, (60, 110, 190)), (.55, (200, 90, 60))):
        pts = [(ox + W_ * (n - 1) / 3, oy + H - H * TR.effective_opacity(a, n)) for n in range(1, 5)]
        d.line(pts, fill=colour, width=3)
        for (x, y), n in zip(pts, range(1, 5)):
            d.ellipse([x - 4, y - 4, x + 4, y + 4], fill=colour)
        d.text((pts[-1][0] + 10, pts[-1][1] - 6), f'a = {a}', fill=colour)
    for n in range(1, 5):
        d.text((ox + W_ * (n - 1) / 3 - 4, oy + H + 6), f'{n}', fill=GREY)
    d.text((ox + W_ / 2 - 30, oy + H + 24), 'layers', fill=GREY)

    # 4. a cloud sea in section
    ox, oy = 780, 560
    d.text((ox, oy - 40), 'Cloud sea in section (Gompa): two mist layers at 0.42 over an opaque floor', fill=INK)
    zs = {'cliff top': 18.0, 'CloudLayer0': -8.0, 'CloudLayer1': -10.5, 'CloudFloor': -14.0}
    sz = lambda z: oy + 10 + (18.0 - z) * 7                               # noqa: E731
    d.polygon([(ox + 260, sz(18)), (ox + 330, sz(18)), (ox + 350, sz(-15)), (ox + 240, sz(-15))], fill=(110, 100, 92))
    d.rectangle([ox, sz(-14.0), ox + 560, sz(-14.0) + 6], fill=(205, 212, 222))
    for name in ('CloudLayer1', 'CloudLayer0'):
        d.rectangle([ox, sz(zs[name]) - 2, ox + 560, sz(zs[name]) + 2], fill=(235, 238, 245), outline=GREY)
        d.text((ox + 380, sz(zs[name]) - 16), f'{name}  z {zs[name]:.1f}  opacity 0.42', fill=INK)
    d.text((ox + 380, sz(-14.0) + 10), 'CloudFloor  z -14.0  opaque', fill=INK)
    d.text((ox, sz(-14.0) + 34), f'Seen through both layers: {TR.effective_opacity(.42, 2):.2f}; the rock fades, the floor ends the view',
           fill=INK)
    img.save(HERE / 'example-translucency.png')

    data = {'chimney_old_overlaps': len(found_old), 'chimney_new_overlaps': len(found_new),
            'smoke_peak_opacity': round(max(p['opacity'] for p in poses), 4),
            'smoke_rise_m': 2.4, 'smoke_period_s': 9.0,
            'stacked': {str(a): [round(TR.effective_opacity(a, n), 4) for n in range(1, 5)] for a in (.32, .42, .55)}}
    (HERE / 'example-translucency.json').write_text(json.dumps(data, indent=1) + '\n')
    print(json.dumps(data))


if __name__ == '__main__':
    main()
