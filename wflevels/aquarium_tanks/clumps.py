"""Loose clumps of broad-leaved plants for the betta tanks, and where they stand.

Six clumps are actors of their own, and the Director puts them into one of several plantings when
the level starts. Mailbox 763 names the planting, from 1. With 0 the level picks one from the clock.
"""
import math
from random import Random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scatter import scatter

STALKS = (5, 3, 4, 2, 3, 4)
SETUP = 763          # which planting, from 1
SHOWN = 1000         # the last mode, then the row's visibility and one for each clump
ROW, FIRST = SHOWN + 1, SHOWN + 2


def stalk(m, px, py, h, sand, size=1, sides=(-1, 1)):
    """One stem with two broad leaves, seen from both sides. `size` scales the leaves."""
    m.tube([(px, py, sand), (px + .1, py, sand + h)], .025, 'stem', 5)
    for z, side in zip((sand + h * .45, sand + h * .78), sides):
        base = (px, py, z)
        tip = (px + side * .68 * size, py - .18 * size, z + .65 * size)
        left = (px + side * .16 * size, py - .32 * size, z + .38 * size)
        right = (px + side * .49 * size, py + .18 * size, z + .30 * size)
        m.face([base, left, tip, right], 'leaf_hi' if size > .9 else 'leaf')
        m.face([right, tip, left, base], 'leaf')
        m.tube([base, tip], .016, 'stem', 4)


def meshes(Mesh, sand):
    """The same six shapes in every tank. tm30_betta's table of places was made for exactly these."""
    made = []
    for k, count in enumerate(STALKS):
        m, rng = Mesh(f'plant_clump_{k}'), Random(f'stalks:{k}')
        bed = [(.42 * math.cos(a), .30 * math.sin(a)) for a in (math.tau * n / 16 for n in range(16))]
        for site in scatter(f'clump{k}', 5, bed, count, .07, .05)[0]:
            first = rng.choice((-1, 1))
            stalk(m, site.x, site.y, rng.uniform(.9, 2.9), sand, rng.uniform(.62, 1), (first, -first))
        made.append(m)
    return made


def corners(mesh, x, y, turn):
    """Every corner of a clump that stands at x, y, seen from above."""
    a = math.tau * turn
    return [(x + u * math.cos(a) - v * math.sin(a), y + u * math.sin(a) + v * math.cos(a)) for u, v, _ in mesh.vertices]


def plantings(shapes, pavilion, count=12):
    """For a tank whose fish goes anywhere: the clumps stand behind its lane (.27 from the middle and
    half the fish), before the back glass, and clear of the pavilion and of each other.
    [[clump, x, y, turn], ...] for each planting."""
    strip = [(-5.4, .62), (5.4, .62), (5.4, 1.45), (-5.4, 1.45)]
    holes = [(pavilion[0] + dx, pavilion[1], .75) for dx in (-.6, 0, .6)]

    def fits(row):
        return all(abs(x) < 5.9 and .48 < y < 1.5 and not (abs(x - pavilion[0]) < 1 and abs(y - pavilion[1]) < .38)
                   for x, y in corners(shapes[row[0]], *row[1:]))

    made = []
    for n in range(count):
        rng, rows = Random(f'planting:{n}'), []
        # A clump that does not fit where it fell is thrown again.
        while len(rows) < len(STALKS):
            free = holes + [(x, y, .5) for _, x, y, _ in rows]
            site = scatter(f'betta:{n}', rng.random(), strip, 1, .3, .1, free)[0]
            if not site:
                rows = []
                continue
            row = [len(rows), round(site[0].x, 2), round(site[0].y, 2), round(rng.choice((0, .5)) + rng.uniform(-.04, .04), 3)]
            if fits(row):
                rows.append(row)
        made.append(rows)
    return made


def num(v):
    return f'{v:.4f}'.rstrip('0').rstrip('.') if v else '0'


def forth(plants, actors, places=(), fixed=None):
    """The Director's words; `pl-tick` belongs at the start of its tick. `actors` are the clumps'
    indices. `places` adds the pavilion's (index, x, y, turn) for each planting. `fixed` is the
    (owner, field) of the live setting Plants, in a level that also has the old row."""
    out = ('\\ Plants: a planting for each start (clumps.py)\n'
           f': pl-pick {SETUP} read-mailbox 1 < if INDEXOF_WALL_SECOND read-mailbox\n'
           f'  {len(plants)} / dup floor - {len(plants)} * floor 1 + {SETUP} write-mailbox then ;\n'
           ': pl-put ( x y turn actor -- ) >r INDEXOF_ROTATION_C r@ write-actor-mailbox\n'
           '  INDEXOF_Y_POS r@ write-actor-mailbox INDEXOF_X_POS r> write-actor-mailbox ;\n')
    for n, rows in enumerate(plants):
        out += f': pl-{n + 1}\n'
        for k, x, y, turn in rows:
            out += f'  {num(x)} {num(y)} {num(turn)} {actors[k]} pl-put 1 {FIRST + k} write-mailbox\n'
        if places:
            index, x, y, turn = places[n]
            out += f'  {num(x)} {num(y)} {num(turn)} {index} pl-put\n'
        out += ';\n'
    out += ': pl-place pl-pick\n' + ''.join(
        f'  {SETUP} read-mailbox {n + 1} = if pl-{n + 1} then\n' for n in range(len(plants))) + ';\n'
    mode = f'{fixed[0]} {fixed[1]} property@ if else drop 0 then 1 +' if fixed else '1'
    return out + (f': pl-mode@ {mode} ;\n'
                  f': pl-tick pl-mode@ dup {SHOWN} read-mailbox = if drop else\n'
                  f'    dup {SHOWN} write-mailbox\n'
                  f'    {FIRST + len(STALKS)} {ROW} do 0 i write-mailbox loop\n'
                  f'    2 = if 1 {ROW} write-mailbox else pl-place then\n'
                  '  then ;\n')
