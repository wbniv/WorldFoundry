#!/usr/bin/env python3
"""Draw the leg positions that the hero painting must follow, from the level's own walk (timeline.leg_pose).

The yak walks to the right, so its right legs are the near ones. PHASE is the moment of the gait cycle, in cycles since the
left hind hoof landed: at 0.625 the right fore is in mid-swing and the other three hooves are on the ground.
"""
import argparse
import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'tests'))
import level_modules  # noqa: E402

L, TL = level_modules.load('monastery_village', 'layout', 'timeline')
PHASE = .625
NAMES = {'RL': 'left hind (far)', 'FL': 'left fore (far)', 'RR': 'right hind (near)', 'FR': 'right fore (near)'}


def legs(phase):
    """tag -> (hip x ahead of the body's centre, hoof x, hoof height, on the ground), metres at size 1."""
    out = {}
    for tag, _, back, lag in TL.YAK_LEGS:
        q = (phase - lag) % 1.0
        r, lift = TL.leg_pose(q)
        out[tag] = (-back, -back + L.YAK_HIP * r, TL.LIFT * lift, q < TL.DUTY)
    return out


def draw(path, size=(1536, 1024)):
    im = Image.new('RGB', size, '#f4f1ea')
    d = ImageDraw.Draw(im)
    font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 24)
    k, cx, gy = 560, 730, 860
    d.line((60, gy, size[0] - 60, gy), fill='#777', width=5)
    d.ellipse((cx - 560, gy - 730, cx + 470, gy - 300), fill='#cfc8ba')                       # torso, hump, neck and head
    d.ellipse((cx + 60, gy - 790, cx + 470, gy - 420), fill='#cfc8ba')
    d.ellipse((cx + 430, gy - 600, cx + 700, gy - 400), fill='#cfc8ba')
    for tag, (hip, x, up, down) in sorted(legs(PHASE).items(), key=lambda i: i[0][1] == 'R'):
        near = tag in ('RR', 'FR')
        col = {'RR': '#0b8f74', 'FR': '#d98e00', 'RL': '#2a6fdb', 'FL': '#e0602b'}[tag]
        hx, hy, fx, fy = cx + hip * k, gy - L.YAK_HIP * k * .95, cx + x * k, gy - up * k * 2.2
        knee = ((hx + fx) / 2 + (0 if down else 48), (hy + fy) / 2)
        d.line((hx, hy, *knee, fx, fy - 16), fill=col, width=40 if near else 24, joint='curve')
        d.rounded_rectangle((fx - 34, fy - 34, fx + 40, fy), 10, fill=col)
        d.text((fx - 100, gy + (18 if near else 54)), NAMES[tag] + ('' if down else ': RAISED'), fill=col, font=font)
    im.save(path)


if __name__ == '__main__':
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument('out', nargs='?', default=str(Path(__file__).with_name('art') / 'pose-guide.png'))
    draw(a.parse_args().out)
    print({k: tuple(round(v, 3) if isinstance(v, float) else v for v in q) for k, q in legs(PHASE).items()}, 'phase', PHASE, math.degrees(math.asin(TL.REACH)))
