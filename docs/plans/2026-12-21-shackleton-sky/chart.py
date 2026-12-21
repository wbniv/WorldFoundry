"""Plot the Still bearing and the month of samples in the adjacent reference CSV."""

import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
with (HERE / "december-2026.csv").open() as source:
    rows = list(csv.DictReader(source))
bodies = {"EARTH": "#67d7ff", "SUN": "#ffbf5b"}
white, muted, grid = "#f4f8ff", "#afc3d7", "#273950"
svg = [
    '<svg xmlns="http://www.w3.org/2000/svg" width="1140" height="730" viewBox="0 0 1140 730">',
    "<title>Connecting Ridge sky at midnight UTC on December 21 and hourly elevations across December 2026</title>",
    '<rect width="1140" height="730" rx="18" fill="#0a1422"/>',
    '<g font-family="DejaVu Sans, sans-serif">',
]


def label(x, y, value, color=muted, size=16, anchor="start", weight=400):
    svg.append(
        f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" text-anchor="{anchor}" font-weight="{weight}">{value}</text>'
    )


def line(x, y, x2, y2, color=grid, dash="none"):
    svg.append(
        f'<path d="M{x},{y} L{x2},{y2}" stroke="{color}" stroke-dasharray="{dash}"/>'
    )


def dot(x, y, r, color):
    svg.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{color}"/>')


label(38, 44, "Looking toward the clock", white, 26, weight=700)
label(1094, 43, "21 DEC 2026    /    00:00 UTC", white, 17, "end")
label(
    38,
    75,
    "Connecting Ridge   ·   Elevation above the local horizontal   ·   Disk diameters drawn to angular scale",
)
# Both axes use 18 pixels per degree. The clock faces the Still camera.
left, right, center, zero = 86, 1094, 338, 278
for angle in (0, 2, 4, 6, 8):
    y = zero - 18 * angle
    label(69, y + 6, f"{angle}°", muted, 16, "end")
    line(left, y, right, y, muted if angle == 0 else grid)
for angle in range(-10, 41, 5):
    x = center + 18 * angle
    line(x, 112, x, zero, muted if angle == 0 else grid, "5 5")
    label(
        x,
        305,
        f"{angle:+}°" if angle else "0°",
        white if not angle else muted,
        16,
        "middle",
    )
label(center, 106, "Clock centreline", white, 16, "middle", 700)
label(
    590,
    338,
    "Bearing relative to the clock    ·    − left    /    + right",
    white,
    17,
    "middle",
)
for name, color in bodies.items():
    row = next(
        r for r in rows if r["body"] == name and r["utc"] == "2026-12-21T00:00:00Z"
    )
    az, el, diameter = (
        float(row[k]) for k in ("grid_bearing_deg", "el_deg", "diameter_deg")
    )
    x, y = center + 18 * az, zero - 18 * el
    line(x, y, x, zero, color, "3 4")
    dot(x, y, diameter * 9, color)
    if name == "EARTH":
        tx, ty = 381, 155
        line(x + 24, y, tx - 13, y, color)
    else:
        tx, ty = 719, 204
        line(x, y - 10, x, ty - 6, color)
        line(x, ty - 6, tx + 245, ty - 6, color)
    label(tx, ty, name.title(), color, 20, weight=700)
    label(
        tx,
        ty + 26,
        f"{abs(az):.2f}° {'left' if az < 0 else 'right'}   ·   {el:.2f}° up",
        white,
        17,
    )

line(38, 363, 1100, 363)
label(38, 405, "How high are they in December?", white, 25, weight=700)
for name, x in (("EARTH", 884), ("SUN", 1003)):
    line(x, 397, x + 26, 397, bodies[name])
    dot(x + 13, 397, 5, bodies[name])
    label(x + 35, 403, name.title(), bodies[name], 17, weight=700)
mid = 552
for angle in range(-8, 9, 4):
    y = mid - 13 * angle
    line(left, y, right, y, muted if angle == 0 else grid)
    label(69, y + 6, f"{angle}°", muted, 16, "end")
for day in (1, 5, 8, 12, 15, 18, 21, 25, 28, 31):
    x = left + (right - left) * (day - 1) / 31
    line(x, 448, x, 656, white if day == 21 else grid, "4 5")
    label(
        x,
        680,
        f"{day:02}",
        white if day == 21 else muted,
        16,
        "middle",
        700 if day == 21 else 400,
    )
for name, color in bodies.items():
    points = [
        (left + (right - left) * i / 744, mid - 13 * float(r["el_deg"]))
        for i, r in enumerate(r for r in rows if r["body"] == name)
    ]
    coords = " ".join(f"{x:.2f},{y:.2f}" for x, y in points)
    svg.append(
        f'<polyline fill="none" stroke="{color}" stroke-width="3" points="{coords}"/>'
    )
    dot(*points[20 * 24], 6, color)
label(
    590,
    713,
    "December 2026   ·   UTC day   ·   Dots mark the view above",
    white,
    17,
    "middle",
)
svg.append("</g></svg>")
(HERE / "sky.svg").write_text("\n".join(svg) + "\n")
