"""Seeded placement of circular group footprints on a polygonal patch."""

from dataclasses import dataclass
from math import dist, tau
from random import Random


@dataclass(frozen=True)
class Site:
    x: float
    y: float
    heading: float


def contains(poly, x, y, radius):
    """Even/odd interior test plus clearance from every edge, including corners."""
    inside = False
    a, b = poly[-1]
    for c, d in poly:
        u, v = c - a, d - b
        if u or v:
            t = max(0, min(1, ((x - a) * u + (y - b) * v) / (u * u + v * v)))
            if (x - a - u * t) ** 2 + (y - b - v * t) ** 2 < radius**2:
                return False
            if (b > y) != (d > y) and x < a + (y - b) * u / v:
                inside = not inside
        a, b = c, d
    return inside


def scatter(patch, seed, poly, count, radius, gap=0.0, holes=(), support=None, attempts=1500):
    """Return accepted sites and a small diagnostic sample. Holes are (x,y,radius)."""
    if min(count, radius, gap, attempts) < 0 or len(poly) < 3:
        raise ValueError("invalid patch or spacing")
    rng = Random(f"{seed}:{patch}")
    xs, ys = zip(*poly)
    sites, rejected = [], []
    for _ in range(attempts):
        if len(sites) == count:
            break
        x, y = rng.uniform(min(xs), max(xs)), rng.uniform(min(ys), max(ys))
        if (
            contains(poly, x, y, radius)
            and all(dist((x, y), (a, b)) >= radius + r for a, b, r in holes)
            and all(dist((x, y), (s.x, s.y)) >= 2 * radius + gap for s in sites)
            and (support is None or support(x, y, radius))
        ):
            sites.append(Site(x, y, rng.uniform(0, tau)))
        elif len(rejected) < 20:
            rejected.append((x, y))
    return sites, rejected
