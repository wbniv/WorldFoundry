"""Spike 1, the pose: does a papel picado string authored along local X, its actor turned a quarter turn, flutter
across its cord in the world? Pure Python, from the engine's deformer as cloth_strings.fin_pose copies it.

    python3 string_check.py [OUT.png]      prints the table; with OUT.png, also draws the top view

For each all-year string it poses the mesh (mesh space, as FinDeformer::Pose does, before the actor's transform) at
16 phases and the plan's amplitudes (0.16 at rest, 0.26 asked on the hour, which the deformer clamps to 0.25), turns and
places it as the actor would (WF Euler C about Z: local +X goes to (cos C, sin C), the currentDir formula in
CLAUDE.md), and splits every tip's movement from rest into along the cord, across it (horizontal) and vertical. The
counterfactual is Gompa's way: the same cord authored in world space with the actor at the origin and no turn.
The engine capture (capture.py) is the check that the engine turns a deformed actor this way.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import scene as S                  # noqa: E402
CS = S.CS


def to_world(p, location, yaw):
    c, s = math.cos(yaw), math.sin(yaw)
    return (location[0] + p[0] * c - p[1] * s, location[1] + p[0] * s + p[1] * c, location[2] + p[2])


def tip_motion(vertices, uvs, location, yaw, heading, amplitude, phases=16):
    """Max |movement| of the tip row (v = 1) from rest, split along the cord's world heading, across it and up."""
    d = (math.cos(heading), math.sin(heading))
    n = (-d[1], d[0])
    rest = [to_world(p, location, yaw) for p in vertices]
    worst = [0.0, 0.0, 0.0]
    for k in range(phases):
        posed = [to_world(p, location, yaw) for p in CS.fin_pose(vertices, uvs, k / phases, amplitude)]
        for (u, v), r, q in zip(uvs, rest, posed):
            if v < .999:
                continue
            dx, dy, dz = q[0] - r[0], q[1] - r[1], q[2] - r[2]
            for i, m in enumerate((abs(dx * d[0] + dy * d[1]), abs(dx * n[0] + dy * n[1]), abs(dz))):
                worst[i] = max(worst[i], m)
    return worst


def world_authored(part):
    """The counterfactual: Gompa's authoring, vertices in world space, actor at the origin, no turn."""
    return [to_world(p, part.location, part.yaw) for p in part.vertices]


def table():
    rows = []
    for part in S.strings():
        s = part.string
        heading = part.yaw
        for amp in (CS.WAVE_REST, CS.WAVE_REST + CS.WAVE_LIFT):
            along, across, up = tip_motion(part.vertices, part.uvs, part.location, part.yaw, heading, amp)
            g_along, g_across, g_up = tip_motion(world_authored(part), part.uvs, (0, 0, 0), 0.0, heading, amp)
            rows.append((part.name, round(math.degrees(heading)), len(s.pieces), amp, along, across, up, g_along, g_across))
    return rows


def twist(designs=8):
    """Radians between a printed piece's two edges as the wave crosses it: 3 pi x 0.88 / designs."""
    return CS.FIN_DELAY_U * (CS.T1 - CS.T0) / designs


def draw(path):
    """Top view of PapelW1 (turned) and the counterfactual: rest tips grey, posed tips at four phases coloured."""
    from PIL import Image, ImageDraw
    W, H, sc = 900, 520, 34
    img = Image.new('RGB', (W, H), (250, 248, 243))
    d = ImageDraw.Draw(img)
    part = next(p for p in S.strings() if p.name == 'PapelW1')
    cols = [(194, 51, 122), (242, 154, 29), (58, 160, 200), (99, 90, 148)]
    for col_x, title, verts, loc, yaw in ((40, 'Turned actor (local X, C = 90°): ripple across the cord',
                                          part.vertices, part.location, part.yaw),
                                         (480, "Gompa's way (world space, no turn): ripple along the cord",
                                          world_authored(part), (0, 0, 0), 0.0)):
        d.text((col_x, 12), title, fill=(40, 40, 40))
        d.text((col_x, 28), 'top view, X right, Y up the page; tips of each sheet; amplitude 0.25 (the clamp)',
               fill=(90, 90, 90))

        def px(p):
            return col_x + 200 + (p[0] - part.location[0]) * sc * 4, 480 - (p[1] - part.location[1] + 7.6) * sc * .62
        rest = [to_world(p, loc, yaw) for p in verts]
        for (u, v), r in zip(part.uvs, rest):
            if v > .999:
                x, y = px(r)
                d.ellipse((x - 2, y - 2, x + 2, y + 2), fill=(170, 170, 170))
        for k, ph in enumerate((0, .25, .5, .75)):
            posed = [to_world(p, loc, yaw) for p in CS.fin_pose(verts, part.uvs, ph, .25)]
            for (u, v), q in zip(part.uvs, posed):
                if v > .999:
                    x, y = px(q)
                    d.ellipse((x - 2, y - 2, x + 2, y + 2), fill=cols[k])
        a, b = px(part.location), px((part.location[0], part.location[1] + 10.2))
        d.line((a, b), fill=(60, 60, 60), width=1)
    d.text((40, 496), 'X is stretched 4x so the across-cord motion shows; the cord (thin line) is 10.2 m long, along +Y.',
           fill=(90, 90, 90))
    img.quantize(32).save(path, optimize=True)


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] in ('-h', '--help'):
        sys.exit(__doc__)
    print(f'{"string":12s} {"head":>5s} {"sheets":>6s} {"amp":>5s} | turned: along across  up   | world-authored: along across')
    for name, head, n, amp, al, ac, up, gal, gac in table():
        print(f'{name:12s} {head:5d} {n:6d} {amp:5.2f} |        {al:5.3f} {ac:6.3f} {up:5.3f} |                 {gal:5.3f} {gac:6.3f}')
    print(f'twist across one printed sheet with 8 designs: {twist():.2f} rad (Gompa, 15 designs: {twist(15):.2f})')
    if len(sys.argv) > 1:
        draw(sys.argv[1])
        print('wrote', sys.argv[1])
