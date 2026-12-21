"""Terrain and dressing. The dry and submerged habitats meet at the foam strip."""

from math import cos, pi, sin, tau
from random import Random

from model import Mesh, rgb
from scatter import scatter

PATCHES = {
    "mud": ([(-6.6, 0.56), (-2, 0.52), (-1.2, 2.48), (-6.2, 2.7)], 2, 0.69, ()),
    "forest": ([(-8, 3.1), (-1.5, 2.96), (-0.7, 5.38), (-7.3, 5.65)], 8, 0.445, ((-5.6, 4.22, 0.4),)),
    "shells": ([(2.2, 0.54), (7.7, 0.58), (8, 2), (3, 1.87)], 14, 0.16, ()),
}


def shore():
    rng = Random(76)
    m = Mesh()
    n = 150
    for j in range(68):
        for i in range(n + 1):
            x = (i - 75) * 0.3 + max(0, i - 142) * 1.5 - max(0, 8 - i) * 1.5
            u = (j - 32) * 0.3 + max(0, j - 57) * 1.42 + min(0, j - 6)
            y = u + 0.21 * sin(x * 1.15) + 0.125 * cos(x * 2.43)
            z = max(-1.44, min(0, u * 1.12))
            shade = rng.uniform(0.94, 1.05)
            if u >= 0:
                mud = max(0, min(1, (-x - 1) * 0.75, (3.6 - u) * 1.4))
                grass = max(0, min(1, (u - 2.6) * 0.48, (-x + 0.6) * 0.7))
                base = rgb("f5c987", shade * (0.8 + 0.18 * min(1, u)))
                c = tuple(
                    a * (1 - grass) + b * grass
                    for a, b in zip(
                        [s * (1 - mud) + t * mud for s, t in zip(base, rgb("a8714b", shade))],
                        rgb("79833d", shade),
                    )
                )
            else:
                shine = (1 - min(1, abs(u) / 6)) ** 1.4
                ray = max(0, cos(4 * x + u * 1.4 + sin(u * 6)) + sin(5 * u + 2 * x) - 1) ** 2
                c = tuple(
                    a + (b - a) * shine
                    for a, b in zip(rgb("094565", shade), rgb("38d6c3", shade + ray * 0.4))
                )
            p = m.vertex((x, y, z), c)
            if i and j:
                m.faces.append((p - n - 2, p - n - 1, p, p - 1))
    for i in range(480):
        x, y = rng.uniform(-18, 18), rng.uniform(-6, 6)
        if -1.75 < y < 0.38:
            continue
        z = 0 if y > 0 else -1.44
        r = rng.uniform(0.018, 0.085)
        m.ball(
            (x, y, z + 0.011),
            (r, r * 0.47, 0.007),
            rng.choice(["fff0cb", "b97847"]) if z == 0 else "85e2da",
            5,
            2,
        )
    return m


def dressing():
    m = Mesh()
    rng = Random(48)
    for x, y in [(-16, 4.2), (-13, 5.4), (-10.5, 4.4), (-8, 5.3), (-5.6, 5.85), (-2, 6.6)]:
        m.rod((x, y, 0.5), (x - 0.55, y + 0.5, 4.7), 0.41, 0.72, "663725", 9)
        for j in range(7):
            a = j * tau / 7
            p = (x + cos(a) * 0.94, y + sin(a) * 0.85, 0.79)
            m.rod((x, y, 1.68), p, 0.24, 0.145, "925438")
            m.rod(p, (x + cos(a) * 1.63, y + sin(a) * 1.47, -0.05), 0.145, 0.08, "753623")
    # Mangrove foliage above and between the arching roots.
    for i in range(52):
        x, y = rng.uniform(-18, -0.8), rng.uniform(6.3, 9.4)
        r = rng.uniform(0.54, 1.46)
        m.ball(
            (x, y, rng.uniform(1.25, 2.4)),
            (r, r * 0.81, r * 0.92),
            rng.choice(["16583e", "377d3f", "69a635", "257755"]),
            8,
            4,
        )
    for i in range(50):
        x, y = rng.uniform(-17, 0), rng.uniform(3.5, 6.1)
        m.ball((x, y, 0.018), (0.18, 0.082, 0.021), rng.choice(["bb8226", "f4ba38", "8dad42"]), 6, 3)
    for i in range(31):
        x, y = rng.choice([(-7, 0), (-6.4, -4.8), (7.4, -1.2), (5, -5.1), (8, 3.7), (-8, 2.8), (1, 5.8)])
        x += rng.uniform(-1.3, 1.3)
        y += rng.uniform(-0.52, 0.52)
        r = rng.uniform(0.24, 0.89)
        z = -1.46 if y < -1.4 else min(-0.01, y * 1.12)
        m.ball(
            (x, y, z),
            (r, r * 0.8, r * 0.66),
            rng.choice(["25516b", "397f7e", "385365"]) if z < -0.1 else "bd7b55",
            7,
            4,
        )
        for j in range(4):
            m.blade(
                (x + r * 0.62, y, z),
                rng.uniform(0.6, 1.58),
                rng.uniform(0.064, 0.18),
                rng.uniform(-0.53, 0.53),
                rng.choice(["15b080", "6ddd90", "57b138", "d6ce43"]),
            )
    for x, y in [(-6.5, -2), (-2.7, -4.5), (6, -4.4)]:
        for j in range(9):
            a = (x + 0.12 * j, y + sin(j) * 0.25, -1.44)
            b = (a[0] + rng.uniform(-0.32, 0.32), a[1], rng.uniform(-1.07, -0.34))
            m.rod(a, b, 0.085, 0.045, "fb6b48")
            m.ball(b, (0.06,) * 3, "ffa465", 6, 3)
    # Foreshore wrack, shells, beach grass and dwarf fan corals.
    for i in range(23):
        x, y = rng.uniform(0.3, 11), rng.uniform(5.1, 8)
        for j in range(4):
            m.blade(
                (x, y, 0),
                rng.uniform(0.35, 1.16),
                0.08,
                rng.uniform(-0.4, 0.4),
                rng.choice(["669a34", "cad958", "adc648"]),
            )
    for x, y in ((-2.8, -4.38), (-7.33, -3.6), (6.28, -4.67), (7.1, -2.68)):
        for j in range(6):
            a = (x, y, -1.45)
            for k in range(4):
                b = (
                    a[0] + 0.053 * (j - 2.5) + rng.uniform(-0.07, 0.07),
                    a[1] + rng.uniform(-0.15, 0.15),
                    a[2] + rng.uniform(0.12, 0.3),
                )
                m.rod(a, b, 0.064 - k * 0.01, 0.052 - k * 0.01, "dc4551", 5)
                m.rod(b, (b[0] + rng.uniform(-0.17, 0.17), b[1], b[2] + 0.12), 0.035, 0.013, "ff987d", 5)
                a = b
    # Mangrove nursery and a sheltered cove with a sandstone arch.
    for x in (-13.95, -12.55):
        burrow(m, x, 1.83, 0.21)
    for i in range(13):
        a = pi * i / 12
        m.ball((13 + 2.55 * cos(a), 1.52, 2.12 * sin(a)), (0.69, .79, .61),
               rng.choice(["c27b50", "bb7951", "e9ae76"]), 8, 5)
    for i in range(56):
        x = rng.choice([-16.4, -10.6, 9.7, 16.1]) + rng.uniform(-1.35, 1.35)
        y = rng.uniform(-5.6, -1.87)
        r = rng.uniform(.16, .81)
        m.ball((x, y, -1.44), (r, .84*r, .93*r), rng.choice(["28526b", "26877b", "446978"]), 7, 4)
        for j in range(4):
            m.blade((x + .5*r, y, -1.38), rng.uniform(.54, 1.7), .10, rng.uniform(-.46, .46),
                    rng.choice(["76c848", "4dbf99", "e29549"]))
    for i in range(52):
        x = rng.uniform(9, 17)
        y = rng.uniform(.45, 4.5)
        r = rng.uniform(.06, .24)
        m.ball((x, y, .012), (r, r*.68, r*.4), rng.choice(["fff2bf","ee896d","b57042"]), 7, 3)
    # Two burrows and a low step for the long-legged spider.
    for x, y, r in ((5.65, 3.33, 0.39), (0.42, 1.39, 0.21)):
        burrow(m, x, y, r)
    m.ball((6.65, -2.656, -1.428), (0.38, 0.34, 0.208), "408895", 12, 8)
    return m


def burrow(m, x, y, r):
    m.ball((x, y, 0.012), (r * 1.18, r, 0.068), "b87646", 12, 4)
    m.ball((x, y, 0.058), (r, r * 0.78, 0.054), "432329", 12, 4)


def leaf(m, x, y):
    m.ball((x + 0.12, y - 0.41, 0.046), (0.22, 0.12, 0.039), "d6b53b")
    m.rod((x - 0.16, y - 0.41, 0.07), (x + 0.29, y - 0.41, 0.09), 0.015, 0.005, "8c6523")


def shell_pair(m, x, y, h):
    m.ball((x, y, 0.03), (0.129, 0.1, 0.07), "fff0ce", 7, 4)
    m.ball((x + cos(h) * 0.12, y + sin(h) * 0.12, 0.034), (0.06, 0.06, 0.04), "be6c59", 6, 3)


def layout(seed):
    sites = {}
    decor, guide = Mesh(), Mesh()
    for name, (poly, count, radius, holes) in PATCHES.items():
        selected, rejected = scatter(name, seed, poly, count, radius, 0.055, holes)
        if len(selected) != count:
            raise ValueError(f"{name}: placed {len(selected)} of {count}")
        sites[name] = selected
        for a, b in zip(poly, poly[1:] + poly[:1]):
            guide.rod((*a, 0.14), (*b, 0.14), 0.028, 0.028, "fffd91")
        for x, y, r in holes:
            guide.ball((x, y, 0.04), (r, r, 0.06), "f73e32")
        for x, y in rejected:
            guide.ball((x, y, 0.106), (0.047, 0.047, 0.055), "ff2336", 5, 3)
        for x, y, h in ((v.x, v.y, v.heading) for v in selected):
            guide.ball((x, y, 0.12), (0.095, 0.095, 0.08), "23ffbf", 6, 3)
            if name == "mud":
                burrow(decor, x, y, 0.26)
            if name == "forest" and (x, y) == (selected[0].x, selected[0].y):
                # The lead crab pauses to feed at this leaf before joining the group.
                leaf(decor, x, y)
            if name == "shells":
                shell_pair(decor, x, y, h)
    return sites, decor, guide


def tide():
    """Thin moving sheet with a scalloped leading edge that travels up the beach."""
    m = Mesh()
    for i in range(161):
        x = (i - 80) * .26
        y = .21 * sin(x * 1.15) + .125 * cos(x * 2.43) + .08 * sin(5 * x)
        for dy, colour in ((-14, "126b99"), (-1, "17bbc6"), (-.21, "70ede2"), (0, "cdfaf1")):
            k = m.vertex((x, y + dy, 0), rgb(colour))
            if i and dy != -14:
                m.faces.append((k-5, k-4, k, k-1))
    return m


def foam():
    m = Mesh()
    for row in range(3):
        for i in range(321):
            x = (i - 160) * .13
            y = .21 * sin(x * 1.15) + .125 * cos(x * 2.43) + .08 * sin(5 * x)
            y -= row * (.135 + .056 * sin(x * 4 + row))
            weight = sin(x * 3 + row * 5) + .63 * sin(x * 7) + .36 * sin(x * 27) + .72 - .69 * row
            w = .069 * max(0, weight)
            m.vertex((x, y, 0), rgb("fffde0"))
            k = m.vertex((x, y - w, 0), rgb("95f1e1"))
            if i and weight > 0:
                m.faces.append((k-3, k-2, k, k-1))
    return m


def glints(seed):
    """Tapered reflections in independent wave trains above the swimming channel."""
    rng = Random(seed)
    m = Mesh()
    for _ in range(136):
        x, y = rng.uniform(-20, 20), rng.uniform(-7.8, -.85)
        length, phase = rng.uniform(.24, .96), rng.uniform(0, tau)
        for i in range(6):
            u = i / 5
            p = x + length * u
            q = y + .029 * sin(5*u + phase) + .014 * sin(p * 11)
            w = .004 + .039 * sin(pi * u)
            m.vertex((p, q, 0), rgb("effff8"))
            k = m.vertex((p, q-w, 0), rgb("77e2dc"))
            if i:
                m.faces.append((k-3,k-2,k,k-1))
    return m


def caustics():
    """Broken, tapered pools of refracted light drifting over the bottom."""
    m = Mesh()
    rng = Random(302)
    for i in range(96):
        x, y = rng.uniform(-17, 17), rng.uniform(-6.6, -1.93)
        rx, ry = rng.uniform(.24, .85), rng.uniform(.16, .43)
        angle = rng.uniform(0, tau)
        for j in range(9):
            a = angle + j * .61
            radius = 1 + .18 * sin(a * 3 + x) + .12 * sin(a * 5 + y)
            for r in (radius, radius + .09 * sin(pi * j / 8) ** 2 + .012):
                k = m.vertex((x + rx*r*cos(a), y + ry*r*sin(a), 0), rgb("a8ffeb"))
            if j:
                m.faces.append((k-3, k-2, k, k-1))
    return m
