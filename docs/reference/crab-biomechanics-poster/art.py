"""Original dorsal drawings and pose guides. Coordinates are local to each crab."""

from math import atan2, degrees, hypot
from random import Random

INK = "#122f37"
SEA = "#00786f"
RUST = "#bd4024"
PAPER = "#fffaf0"
# edge, shell, light, underside
PAL = {
    "ghost": ("#6d452b", "#dc9c53", "#fff0be", "#ae6237"),
    "fiddler": ("#372729", "#824733", "#eaa667", "#542c26"),
    "sand": ("#605343", "#c6a571", "#fff2c9", "#867158"),
    "blue": ("#123e4b", "#447679", "#b6c973", "#285158"),
    "spider": ("#7f3927", "#ea6430", "#ffd394", "#ac3f25"),
    "kelp": ("#393326", "#937954", "#cfb37a", "#5d4534"),
    "red": ("#691621", "#e02e21", "#ff9457", "#952129"),
    "ivory": ("#83401d", "#ffbf57", "#fff6cb", "#d5792c"),
    "azure": ("#103452", "#167dba", "#96dce7", "#244b76"),
    "slate": ("#31475c", "#8ea6b4", "#e9edf1", "#687981"),
}


def path(d, fill="none", stroke="none", width=1, extra=""):
    return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{width}" {extra}/>'


def dot(x, y, r, fill, edge="none", w=1):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{edge}" stroke-width="{w}"/>'


def group(s, x=0, y=0, scale=1, angle=0, flip=1):
    return f'<g transform="translate({x} {y}) rotate({angle}) scale({scale * flip} {scale})">{s}</g>'


def defs():
    return (
        "<defs>"
        + "".join(
            f'<radialGradient id="{k}" cx="41%" cy="23%" r="79%">'
            f'<stop stop-color="{hi}"/><stop offset=".56" stop-color="{mid}"/>'
            f'<stop offset="1" stop-color="{lo}"/></radialGradient>'
            for k, (_, mid, hi, lo) in PAL.items()
        )
        + "</defs>"
    )


def segment(a, b, r, k, tip=False):
    x, y = a
    u, v = b[0] - x, b[1] - y
    d = hypot(u, v)
    edge, mid, hi, lo = PAL[k]
    t = 0.04 if tip else 0.64
    outline = f"M0 -{r * 0.67} Q{d * 0.36} -{r * 1.35} {d} -{r * t} L{d} {r * t} Q{d * 0.4} {r * 1.32} 0 {r * 0.68}Z"
    s = path(outline, mid, edge, 1.25)
    s += path(
        f"M1 0 Q{d * 0.32} {r * 0.62} {d} 0 L{d} {r * t} Q{d * 0.45} {r * 1.25} 1 {r * 0.6}Z",
        lo,
    )
    s += path(f"M2 -{r * 0.5} L{d * 0.82} -{r * 0.42}", stroke=hi, width=r * 0.26)
    s += dot(0, 0, r * 0.61, hi, edge, 1)
    return group(s, x, y, 1, degrees(atan2(v, u)))


def claw(k, angle=0):
    edge, mid, hi, lo = PAL[k]
    s = path(
        "M-5 4 Q-10 -4 0 -14 Q12 -22 27 -13 L30 -3 Q39 4 62 -3 Q55 9 32 12 Q7 19 -5 4Z",
        f"url(#{k})",
        edge,
        1.7,
    )
    s += path("M4 -10 Q14 -16 22 -10 M7 -6 L15 -8 M35 7 L48 5", stroke=hi, width=2)
    s += path("M31 0l3 -4 3 5 4 -3 2 4 5 -4 2 3", lo, edge, 0.9)
    s += group(
        path(
            "M-3 0 Q-2 -8 10 -8 Q32 -8 40 7 Q26 -1 18 2 L15 5 L11 2 Q-1 9 -3 0Z",
            hi,
            edge,
            1.6,
        )
        + path("M4 -4 Q18 -8 32 1", stroke=mid, width=2),
        24,
        -9,
        1,
        angle,
    )
    return s + dot(24, -9, 2.4, lo, edge)


def blade():
    return path(
        "M-2 -3 Q12 -21 33 -9 Q45 -1 29 8 Q8 15 -2 3Z", "url(#azure)", INK, 1.5
    ) + path("M3 0L31 -4 M6 3L28 3", stroke="#8adeef", width=1.6)


def shell(k):
    edge, mid, hi, lo = PAL[k]
    d = "M0 -31 L44 -35 Q55 -7 39 21 Q34 36 0 36 Q-34 36 -39 21 Q-55 -7 -44 -35Z"
    if k in ("kelp", "spider"):
        d = "M0 -42 L6 -50 10 -36 Q24 -30 31 -7 Q50 38 0 41 Q-50 38 -31 -7 Q-24 -30 -10 -36 L-6 -50Z"
    if k in ("red", "sand"):
        d = "M0 -36 C76 -44 60 43 0 39 C-60 43 -76 -44 0 -36Z"
    if k == "blue":
        side = "L30 -25 38 -28 38 -23 46 -24 45 -19 53 -18 51 -14 58 -12 57 -9 64 -6 60 -4 82 0 Q51 5 36 19 L24 28 0 29"
        d = (
            "M0 -27 "
            + side
            + " -24 28 -36 19 Q-51 5 -82 0 L-60 -4 -64 -6 -57 -9 -58 -12 -51 -14 -53 -18 -45 -19 -46 -24 -38 -23 -38 -28 -30 -25Z"
        )
    s = path(d, f"url(#{k})", edge, 2)
    rng = Random(7)
    for sign in (-1, 1):
        s += group(
            path(
                "M3 -13 Q14 -9 22 -15 M4 8 Q17 4 19 -4 M5 15 Q14 19 24 12 M15 23 L23 20",
                stroke=lo,
                width=1.5,
            ),
            flip=sign,
        )
        for i in range(46):
            x, y = rng.uniform(0, 1), rng.uniform(-24, 25)
            width = (
                24 + y * 0.35
                if k in ("spider", "kelp")
                else (46 - abs(y) * 0.7 if k == "blue" else 36)
            )
            r = rng.uniform(0.35, 2.6 if k == "spider" else 1.35)
            s += dot(sign * x * width, y, r, hi if i % 3 else lo)
    if k == "fiddler":
        s += path("M-39 -30 Q0 -22 39 -30 L30 -20 Q0 -12 -32 -20Z", "#137bb8")
    if k == "kelp":
        for i in range(24):
            x, y = rng.randint(-26, 26), rng.randint(-15, 36)
            leaf = path(
                "M0 1 Q-13 -12 -7 -21 Q-3 -21 0 -12 Q4 -35 10 -26 Q15 -20 0 1Z",
                rng.choice(["#518045", "#aac43d", "#14635a", "#a34936"]),
                "#273f2d",
                1.2,
            )
            s += group(
                leaf + path("M0 0L7 -19", stroke="#d8d896"),
                x,
                y,
                rng.uniform(0.6, 1.2),
                rng.randint(-120, 120),
            )
    return s


def crab(k, frame=None):
    """Four left and four right limb chains. A planted foot stays put as the body moves."""
    study = frame is not None
    edge, mid, hi, lo = PAL[k]
    s = overlay = ""
    for sign in (-1, 1):
        for i in reversed(range(4)):
            leg = {"blue": "azure", "sand": "slate"}.get(k, k)
            end = [(114, -54), (134, -9), (122, 44), (86, 85)][i]
            hip = [(88, -26), (99, 3), (91, 33), (65, 54)][i]
            if k == "spider":
                hip = [(125, -65), (139, -8), (126, 67), (82, 99)][i]
                end = [(186, -115), (222, -4), (188, 121), (93, 185)][i]
            if k == "blue" and i == 3:
                hip, end = (48, 52), (71, 68)
            if k in ("red", "fiddler", "sand"):
                end = (end[0] * 0.88, end[1] * 0.88)
                hip = (hip[0] * 0.9, hip[1] * 0.9)
            ox, oy = 0, 0
            if study:
                first = (i % 2 == 0) == (sign == 1)
                planted = first if frame != 2 else not first
                # First quartet holds for one step. The others travel twice as far as the body.
                ox = (10 - frame * 10) * (1 if first else -1)
                oy = -6 if frame == 1 and not first else 0
            tip = (sign * end[0] + ox, end[1] + oy)
            a = (sign * (24 if k in ("kelp", "spider") else 34), i * 14 - 18)
            b = (sign * hip[0] + ox * 0.28, hip[1] + oy * 0.45)
            c = (b[0] * 0.45 + tip[0] * 0.55, b[1] * 0.45 + tip[1] * 0.55 + 6)
            pts = [a, b, c, tip]
            for j, r in enumerate([9, 6, 4]):
                s += segment(
                    pts[j],
                    pts[j + 1],
                    r * (1.25 if k == "red" else 1),
                    leg,
                    j == 2 and not (k == "blue" and i == 3),
                )
            if k == "blue" and i == 3:
                s += group(blade(), *tip, 1, sign * 25, sign)
            if study:
                if frame == 1:
                    overlay += bone(pts)
                overlay += marker(*tip, planted)
        arm = {"blue": "azure", "sand": "slate"}.get(k, k)
        big = k == "fiddler" and sign > 0
        start = (sign * 22, -22)
        elbow = (sign * 64, -52)
        wrist = (sign * 59, -76)
        scale = 0.83
        if k == "spider":
            elbow, wrist, scale = (sign * 74, -102), (sign * 66, -161), 0.85
        elif big:
            wrist, scale = (82, -83), 1.90
        elif k in ("sand", "kelp", "fiddler"):
            elbow, wrist, scale = (sign * 48, -53), (sign * 43, -68), 0.56
        elif k == "ghost" and sign < 0:
            scale = 0.62
        s += segment(start, elbow, 11, arm) + segment(elbow, wrist, 8, arm)
        s += group(
            claw("ivory" if big else arm, -20 if big else -13),
            *wrist,
            scale,
            sign * (8 if big else 30),
            -sign,
        )
        if frame == 1:
            overlay += bone([start, elbow, wrist])
    s += shell(k)
    for sign in (-1, 1):
        x = sign * ({"spider": 14, "kelp": 14, "fiddler": 10, "blue": 32}.get(k, 29))
        y = -51 if k in ("ghost", "fiddler") else -36
        s += (
            segment((x, -24), (x, y), 4.7, k)
            + dot(x, y, 6.5, INK, edge)
            + dot(x - 2, y - 2, 2, PAPER)
        )
    if frame == 1:
        overlay += path(
            "M-33 -19L0 0 33 -19M-33 23L0 0 33 23M-33 -5L0 0 33 -5M-33 9L0 0 33 9",
            stroke=INK,
            width=1.3,
        )
        overlay += dot(0, 0, 8, PAPER, INK, 3) + dot(0, 0, 3, INK)
    return s + overlay


def bone(points):
    return path(
        "M" + " L".join(f"{x} {y}" for x, y in points), stroke=INK, width=2.6
    ) + "".join(dot(x, y, 3.8, PAPER, INK, 2) for x, y in points)


def marker(x, y, planted):
    if planted:
        return group(path("M0 -8 L8 0 0 8 -8 0Z", SEA, PAPER, 1.5), x, y)
    return dot(x, y, 6, PAPER, RUST, 3)
