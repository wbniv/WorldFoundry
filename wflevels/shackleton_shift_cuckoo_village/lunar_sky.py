"""Connecting Ridge sky. Offline SPICE coefficients use turns and UTC days."""

import json
import math
from pathlib import Path

from forth import n

HERE = Path(__file__).parent
EARTH, SUN, STARS, RIDGE = 580, 581, 582, 583
RADIUS = (4.6, 1.72)
# Global scratch 810..833. Seconds and days stay separate until epoch subtraction.
EYE = 810
TIME = 813
VALID = 814
BASE = 815
DISTANCE = 827
FRACTION = 828


def words(ix, setting):
    curves = json.loads((HERE / "harmonics.json").read_text())
    out = [
        ": sky-term ( sum frequency phase amplitude -- sum )",
        "829 mc! swap 813 mc@ * + mc-frac sin-rev 829 mc@ * + ;",
    ]
    for i, (offset, rate, terms) in enumerate(curves):
        # Spin is unwrapped at six-hour intervals after subtracting one turn
        # per day. Restore the whole-day factor via fractional UTC alone.
        out += [f": sky-{i} {TIME} mc@ {n(rate)} * {n(offset % 1)} + mc-frac"]
        for frequency, phase, amplitude in terms:
            out.append(f"{n(frequency)} {n(phase)} {n(amplitude)} sky-term")

        out.append(f"{BASE + i} mc! ;")
    out += [
        ": sky-update",
        f"mc-now mc@ INDEXOF_WALL_UTC_OFFSET mc@ 60 * - 86400 / dup mc-frac {FRACTION} mc!",
        # Classify a whole UTC day before the float sum rounds near midnight.
        f"INDEXOF_WALL_DAY mc@ 10958 - swap dup floor 833 mc! + {TIME} mc!",
        "INDEXOF_WALL_DAY mc@ 10958 - 833 mc@ + 833 mc!",
        f"833 mc@ -1826 >= 833 mc@ 2191 < & dup {VALID} mc! if",
        # The float day count changes every few seconds at most dates.
        # Reuse the matching fit, but always update camera translation and spin.
        f"{TIME} mc@ 831 mc@ = 832 mc@ & 0 = if",
        " ".join(f"sky-{i}" for i in range(12)),
        f"{TIME} mc@ 831 mc! 1 832 mc! then",
        f"{setting('Earth')} {EARTH} mc! {setting('Sun disk')} {SUN} mc! {setting('Stars')} {STARS} mc!",
        f"{EARTH} mc@ {SUN} mc@ + {STARS} mc@ + 0 > {RIDGE} mc!",
    ]
    for i, name in enumerate(("Terra", "SolDisk")):
        actor = ix[name]
        az, el, size = range(BASE + i * 3, BASE + i * 3 + 3)
        out.append(f"{n(RADIUS[i])} {size} mc@ .5 * sin-rev / {DISTANCE} mc!")
        for j, axis in enumerate("xyz"):
            expr = [
                f"{az} mc@ sin-rev {el} mc@ cos-rev *",
                f"{az} mc@ cos-rev {el} mc@ cos-rev *",
                f"{el} mc@ sin-rev",
            ][j]
            out.append(f"{expr} {DISTANCE} mc@ * {EYE + j} mc@ + {actor} mc-w{axis}")
    for i, name in enumerate(("Terra", "FixedStars")):
        for j, axis in enumerate("abc"):
            spin = f"{FRACTION} mc@ +" if i == 0 and j == 0 else ""
            out.append(
                f"{BASE + 6 + i * 3 + j} mc@ {spin} mc-frac {ix[name]} mc-w{axis}"
            )
    for j, axis in enumerate("xyz"):
        out.append(f"{EYE + j} mc@ {ix['FarHorizon']} mc-w{axis}")
    out += [
        "else",
        f"0 {EARTH} mc! 0 {SUN} mc! 0 {STARS} mc! 0 {RIDGE} mc! then",
        f"{VALID} mc@ {setting('Solar lighting')} & if",
        # Light.Set transforms +X into the direction light travels.
        f"{BASE + 4} mc@ mc-frac {ix['Sun']} mc-wb .75 {BASE + 3} mc@ - mc-frac {ix['Sun']} mc-wc",
        f"{BASE + 4} mc@ sin-rev 105 * .5 + mc-sm 830 mc!",
    ]
    for j, day in enumerate((0.89, 0.87, 0.82)):
        out.append(f"830 mc@ {day} * {3048 + j} {ix['Sun']} write-actor-mailbox")
    out += [
        "else",
        f"{n(68 / 360)} {ix['Sun']} mc-wb {n(58 / 360)} {ix['Sun']} mc-wc then ;",
    ]
    return out


def geometry(mesh):
    """Sphere axes are (north, Greenwich, 90 degrees east)."""
    data = json.loads((HERE / "sky_assets.json").read_text())
    for name, cell, key, radius, steps in [
        ("Terra", EARTH, "earth", RADIUS[0], 32),
        ("SolDisk", SUN, "+sun", RADIUS[1], 16),
    ]:
        m = mesh()
        for i in range(steps):
            for j in range(steps // 2):
                uv = [
                    ((i + a) / steps, (j + b) * 2 / steps)
                    for a, b in [(0, 0), (1, 0), (1, 1), (0, 1)]
                ]
                points = []
                for u, v in uv:
                    lat, lon = (v - 0.5) * math.pi, (u - 0.5) * math.tau
                    d = math.cos(lat) * radius
                    points.append(
                        (math.sin(lat) * radius, d * math.cos(lon), d * math.sin(lon))
                    )
                m.poly(points, key, uv)
        yield name, m, cell
    m = mesh()
    for ra, dec, mag in data["stars"]:
        a, d = math.radians(ra), math.radians(dec)
        c, s = math.cos(a), math.sin(a)
        h, z = math.cos(d), math.sin(d)
        size = 0.16 + 0.045 * (3.5 - mag)
        m.poly(
            [
                (
                    220 * z + v * h,
                    220 * h * c - u * s - v * z * c,
                    220 * h * s + u * c - v * z * s,
                )
                for u, v in [(-size, 0), (0, size), (size, 0), (0, -size)]
            ],
            "+bright" if mag < 1.6 else "+faint",
        )
    yield "FixedStars", m, STARS
    m = mesh()
    ring = []
    for i, slope in enumerate(data["slopes"]):
        a = math.tau * i / len(data["slopes"])
        ring.append(
            [(235 * math.sin(a), 235 * math.cos(a), z) for z in (-195, 235 * slope)]
        )
    for p, q in zip(ring, ring[1:] + ring[:1]):
        m.poly([p[0], q[0], q[1], p[1]], "+horizon")
    yield "FarHorizon", m, RIDGE
