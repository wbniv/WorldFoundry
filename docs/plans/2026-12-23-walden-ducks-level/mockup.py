#!/usr/bin/env python3
"""Draw the plan's mockup: the cove from above with every route, and the day's schedule. Writes cove.html."""

from pathlib import Path

INK, PAPER, SEA, RUST, AMBER, MUTED = "#122f37", "#fffaf0", "#00786f", "#bd4024", "#a85f00", "#40595a"
K = 38  # px per metre
OX, OY = 80 + 12 * K, 96 + 8 * K  # the cove's centre on the page

# Routes in life metres: x east, y north. The camera stands to the south.
ROUTES = {
    "Brood · shore feed": ("#4a372b", [(-1, 4.2), (3, 3.8), (6.5, 3.4), (8.5, 1.2), (5, 0.8), (1, 1.6), (-4, 2.6), (-3.2, 4.3)]),
    "Brood · crossing": ("#bd4024", [(-2, 4.2), (-6, 0), (-3, -3.2), (2, -3.8), (7.5, -2.2), (9.5, 1.5), (5.5, 3.6), (0.5, 4.3)]),
    "Wood ducks · under the bank": ("#1f5a48", [(-9.6, 4), (-7.8, 1), (-8.8, -2.4), (-9.8, -5), (-10.2, -1), (-10.2, 2.6)]),
    "Merganser · deep water": ("#17382e", [(3.5, -5.2), (7, -4.4), (10, -5.4), (8, -6.9), (5, -6.6)]),
    "Autumn raft · mid-pond": ("#a85f00", [(-2, -1.2), (1.5, -0.4), (3, -2), (0, -2.8), (-2.6, -2)]),
}
DAY = [  # start hour, end hour, brood, wood ducks, merganser (spring and autumn)
    (0, 4.5, "roost", "roost", "raft asleep"),
    (4.5, 8.5, "shore feed", "bank loop", "fishing dives"),
    (8.5, 11, "loaf and preen", "bank loop", "rest"),
    (11, 15, "rest in the rushes", "rest", "rest"),
    (15, 18, "crossing", "bank loop", "fishing dives"),
    (18, 21, "shore feed", "bank loop", "rest"),
    (21, 24, "roost", "roost", "raft asleep"),
]
TONE = {"roost": "#c9d3d0", "raft asleep": "#c9d3d0", "rest": "#e4dcc6", "rest in the rushes": "#e4dcc6", "loaf and preen": "#f0dca0"}


def p(x, y):
    return OX + x * K, OY - y * K


def closed(points):
    pts = [p(*q) for q in points]
    d = f"M{(pts[-1][0] + pts[0][0]) / 2:.0f} {(pts[-1][1] + pts[0][1]) / 2:.0f}"
    for a, b in zip(pts, pts[1:] + pts[:1]):
        d += f"Q{a[0]:.0f} {a[1]:.0f} {(a[0] + b[0]) / 2:.0f} {(a[1] + b[1]) / 2:.0f}"
    return d + "Z"


def text(x, y, s, size=15, fill=INK, weight=400, anchor="start"):
    return f'<text x="{x:.0f}" y="{y:.0f}" font-size="{size}" fill="{fill}" font-weight="{weight}" text-anchor="{anchor}">{s}</text>'


def main():
    x0, y0 = p(-12, 8)
    s = f'<rect width="1440" height="900" fill="{PAPER}"/>'
    s += text(80, 52, "Walden Ducks · the cove from above, and one day", 30, INK, 600)
    s += text(80, 78, "Life-size metres. The level is built larger; see the plan. North is up, the camera stands to the south.", 15, MUTED)
    s += f'<rect x="{x0}" y="{y0}" width="{24 * K}" height="{16 * K}" fill="#cfe3df" stroke="{INK}"/>'
    s += f'<path d="M{x0} {y0}h{24 * K}v{2.6 * K}q{-6 * K} {0.9 * K} {-12 * K} {0.2 * K}t{-12 * K} {0.5 * K}Z" fill="#b9a56b"/>'  # north shore
    s += f'<path d="M{x0} {y0}h{1.4 * K}q{0.9 * K} {8 * K} {-0.2 * K} {16 * K}h{-1.2 * K}Z" fill="#5d6b3c"/>'  # wooded west bank
    rx, ry = p(-4.2, 5.4)
    s += f'<rect x="{rx}" y="{ry}" width="{5.2 * K}" height="{1.5 * K}" rx="14" fill="#7f9a4a" opacity=".85"/>' + text(rx + 8, ry - 8, "rushes: the nursery", 14, "#3f5a1a", 600)
    s += text(*p(-11.9, 7.4), "wooded bank", 13, PAPER, 600) + text(*p(4, 7.2), "north shore", 14, "#5a4a1a", 600)
    s += text(*p(-9.9, -7.5), "← railway: the whistle comes from the west", 13, RUST, 600)
    for i, (name, (colour, pts)) in enumerate(ROUTES.items()):
        s += f'<path d="{closed(pts)}" fill="none" stroke="{colour}" stroke-width="3" stroke-dasharray="{"" if i < 2 else "9 6"}"/>'
        lx, ly = 80 + 24 * K + 40, 130 + i * 30
        s += f'<path d="M{lx} {ly - 5}h34" stroke="{colour}" stroke-width="4"/>' + text(lx + 44, ly, name, 15)
    hx, hy = p(6.5, 3.4)
    for i in range(8):
        s += f'<ellipse cx="{hx - i * 9 - (8 if i else 0)}" cy="{hy + i * 0.6:.1f}" rx="{9 if not i else 4}" ry="{4.5 if not i else 2.2}" fill="{"#4a372b" if not i else "#e6c860"}" stroke="#241a14"/>'
    s += text(hx - 60, hy - 12, "hen and seven, 15 cm apart", 13, INK, 600)
    cx, cy = p(0, -8)
    s += f'<path d="M{cx - 16} {cy + 26}l16 -22 16 22Z" fill="{INK}"/>' + text(cx + 24, cy + 24, "camera, low over the water", 14, INK, 600)
    lx = 80 + 24 * K + 40
    s += text(lx, 320, "Settings", 18, INK, 600)
    for i, line in enumerate(["Time · Fast day, Local, Dawn, Day, Dusk, Night", "Season · Summer, Local, Spring, Autumn, Winter", "Ducklings · 0 to 12, default 7", "View · Tour, Wide, Brood, Wood ducks, Merganser", "Paddle, Wakes · on or off"]):
        s += text(lx, 348 + i * 24, line, 14)
    s += text(lx, 500, "On the hour", 18, RUST, 600)
    for i, line in enumerate(["The whistle. Every duck starts:", "heads up, then a dash to the east,", "ducklings bunched and skimming.", "Back to the schedule in 24 s."]):
        s += text(lx, 528 + i * 22, line, 14)
    # the day
    bx, by, bw = 80, 96 + 16 * K + 60, 1240
    for h in range(0, 25, 3):
        s += text(bx + bw * h / 24, by - 8, f"{h:02d}:00", 12, MUTED, anchor="middle")
    for row, name in enumerate(["Brood", "Wood ducks", "Merganser"]):
        y = by + row * 26
        for a, b, *what in DAY:
            label = what[row]
            s += f'<rect x="{bx + bw * a / 24:.0f}" y="{y}" width="{bw * (b - a) / 24:.0f}" height="22" fill="{TONE.get(label, "#9cc3c0")}" stroke="{PAPER}"/>'
            if b - a >= 2.5:
                s += text(bx + bw * (a + b) / 48, y + 16, label, 12, INK, 500, "middle")
        s += text(bx - 8, y + 16, name, 13, INK, 600, "end") if False else text(bx + bw + 8, y + 16, name, 13, INK, 600)
    html = f'<!doctype html><html lang="en"><meta charset="utf-8"><title>Walden Ducks: cove and day</title><body style="margin:0;background:{PAPER}"><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1440 900" width="1440" height="900" font-family="IBM Plex Sans, sans-serif">{s}</svg></body></html>'
    Path(__file__).with_name("cove.html").write_text(html)


if __name__ == "__main__":
    main()
