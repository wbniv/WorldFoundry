"""Gompa tower prayer wheels. Each spindle shows one of ten shared inscribed drums."""
import math

from clockexpr import floor, fmod, ite, sm

# From left to right, the number of attainable digits and the spindle offset.
SLOTS = ((3, -4.95), (10, -1.85), (6, 1.85), (10, 4.95))
FIRST_CELL = 1100


def animate(program, hour, minute, second, enabled):
    digits = (floor(hour / 10), fmod(hour, 10), floor(minute / 10), fmod(minute, 10))
    # A single clockwise revolution at each carry, including 23:59 -> 00:00.
    changes = ((minute < 1) & (digits[1] < 1), minute < 1, digits[3] < 1, second >= 0)
    for slot, ((count, _), digit, change) in enumerate(zip(SLOTS, digits, changes)):
        program.cells_range(FIRST_CELL + 10 * slot, count, digit, digit + ite(enabled, 1, 0))
        key = f'mani{slot}'
        program.set(key, ite(change, 1 - sm(second / 1.2), 0))
        for n in range(count):
            program.write(f'Mani{slot}_{n}', 'c', program.var(key))


# Unrolled calligraphy in metres (arc length, height). Give the brush a
# broad downstroke and a fine return. Closed loops repeat the first knot.
def oval(z, width, height):
    return [(width * math.sin(a), z + height * math.cos(a)) for a in
            (i % 12 * math.tau / 12 for i in range(13))]


SIX = [(.76, 1.40), (.04, 1.26), (-.62, .63), (-.79, -.43),
       (-.56, -1.14), (.04, -1.38), (.69, -1.05), (.77, -.38),
       (.41, .08), (-.18, .12), (-.73, -.23)]
GLYPHS = (
    [oval(0, .79, 1.38)],
    [[(-.74, .85), (-.30, 1.07), (.08, 1.41), (.05, .15), (.03, -1.28)],
     [(-.73, -1.38), (-.13, -1.25), (.54, -1.33), (.78, -1.16)]],
    [[(-.76, .63), (-.55, 1.19), (.05, 1.39), (.68, 1.08), (.74, .44),
      (.29, -.15), (-.35, -.78), (-.82, -1.38), (-.27, -1.26), (.52, -1.34), (.86, -.97)]],
    [[(-.76, .98), (-.21, 1.36), (.52, 1.23), (.68, .63), (.33, .18), (-.29, .01)],
     [(-.29, .01), (.38, -.01), (.81, -.43), (.62, -1.08), (-.04, -1.39), (-.77, -1.06)]],
    [[(.40, 1.44), (-.16, .76), (-.91, -.40), (-.12, -.36), (.88, -.32)],
     [(.37, 1.44), (.33, .14), (.30, -1.09), (.56, -1.43)]],
    [[(.78, 1.48), (.31, 1.29), (-.53, 1.32), (-.69, .02), (-.09, .22),
      (.59, .03), (.76, -.69), (.30, -1.30), (-.39, -1.32), (-.80, -.92)]],
    [SIX],
    [[(-.86, .81), (-.64, 1.36), (.19, 1.26), (.86, 1.39), (.41, .56),
      (-.13, -.58), (-.27, -1.48)], [(-.36, .04), (.04, .02), (.52, .10)]],
    [oval(.70, .67, .67), oval(-.69, .79, .71)],
    [[(-x, -z) for x, z in SIX]],
)


def inscription(mesh, digit):
    def wrap(x, z, radius):
        return radius * math.sin(x / 1.4), -radius * math.cos(x / 1.4), z

    for knots in GLYPHS[digit]:
        # Catmull-Rom through the knots, with matching tangents at the seam.
        loop = knots[0] == knots[-1]
        path = [knots[-2] if loop else knots[0], *knots, knots[1] if loop else knots[-1]]
        samples = []
        for quartet in zip(path, path[1:], path[2:], path[3:]):
            for t in (0, .25, .5, .75):
                samples.append(tuple(b + .5*t*((c-a) + t*((2*a-5*b+4*c-d) + t*(3*(b-c)+d-a)))
                                     for a, b, c, d in zip(*quartet)))
        samples.append(knots[-1])
        last = None
        for i, (x, z) in enumerate(samples):
            x0, z0 = samples[i-1 if i else -2 if loop else 0]
            x1, z1 = samples[i+1 if i+1 < len(samples) else 1 if loop else i]
            a = math.atan2(z1-z0, x1-x0)
            width = .145 + .088 * abs(math.sin(a - .22))
            if not loop:
                width *= min(1, .42 + .22 * min(i, len(samples)-1-i))
            # Sloped bronze shoulders and a burnished raised centre.
            row = [wrap(x - k*width*math.sin(a), z + k*width*math.cos(a), r)
                   for k, r in ((-1.13, 1.396), (-.78, 1.485), (.78, 1.485), (1.13, 1.396))]
            if last:
                for j, colour in enumerate(('brass', 'glow', 'gold')):
                    mesh.face([last[j], row[j], row[j+1], last[j+1]], colour)
            last = row


def drum(mesh, digit):
    def point(i, r, z):
        a = math.tau * i / 24
        return r * math.sin(a), -r * math.cos(a), z

    # Rolled brass rims, enamel body, stepped cap and foot.
    for side in (-1, 1):
        for lo, hi, r, colour in ((0, 1.85, 1.40, 'darkred'), (1.85, 1.94, 1.43, 'gold'),
                                   (1.94, 2.19, 1.40, 'red'), (2.19, 2.36, 1.47, 'gold'),
                                   (2.36, 2.51, 1.20, 'brass'), (2.51, 2.64, .76, 'gold')):
            a, b = sorted((side * lo, side * hi))
            for i in range(24):
                # Bake a gentle falloff into the illuminated face.
                tint = 'red' if colour == 'darkred' and i in (22, 23) else colour
                if colour == 'gold' and 3 <= i < 21:
                    tint = 'brass'
                if colour == 'darkred' and 3 <= i < 21:
                    tint = 'dark'
                mesh.face([point(i, r, a), point(i+1, r, a), point(i+1, r, b), point(i, r, b)], tint)
            mesh.face([point(side*i, r, side*hi) for i in range(24)], colour)
        # Two rows of overlapping lotus petals around the ends of the drum.
        for i in range(12):
            k = i * 2
            mesh.face([point(k-.95, 1.43, side*2.19), point(k-.67, 1.46, side*1.95),
                       point(k, 1.48, side*1.66), point(k+.67, 1.46, side*1.95),
                       point(k+.95, 1.43, side*2.19)][::side], 'gold')
            mesh.face([point(k-.43, 1.49, side*2.12), point(k, 1.50, side*1.82),
                       point(k+.43, 1.49, side*2.12)][::side], 'darkred')
    inscription(mesh, digit)


def build(town, dial, rack_cell):
    at = (dial['x'], dial['y'] - 1.65, dial['z'])
    rack = town.mesh('WheelRack', at, rack_cell)
    for side in (-1, 1):
        z = side * 3.1
        rack.box((-6.8, -1.56, z-.19), (6.8, 1.75, z+.19), 'darkwood')
        rack.box((-6.9, -1.60, z-.06), (6.9, 1.8, z+.06), 'gold')
    drums = [town.shared(f'Drum{n}') for n in range(10)]
    for n, mesh in enumerate(drums):
        drum(mesh, n)
    for slot, (count, x) in enumerate(SLOTS):
        rack.box((x-.16, -.16, -3), (x+.16, .16, 3), 'brass')
        for n in range(count):
            town.place(f'Mani{slot}_{n}', drums[n], (at[0]+x, at[1], at[2]), FIRST_CELL + slot*10 + n)
