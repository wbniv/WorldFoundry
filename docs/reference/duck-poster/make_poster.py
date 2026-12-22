#!/usr/bin/env python3
"""Build one landscape A3 sheet about the ducks of Walden Pond, with linked sources."""

import json
import re
import shutil
import subprocess
import sys
from html import escape
from math import asin, cos, degrees, pi, radians, sin, tan
from pathlib import Path

import qrcode
from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parent))
from art import (  # noqa: E402
    AMBER,
    DEEP,
    INK,
    PAPER,
    RUST,
    SEA,
    SPAN,
    WATER,
    defs,
    dot,
    duck,
    duckling,
    egg,
    group,
    leg,
    path,
)

HERE = Path(__file__).resolve().parent
PDF = HERE / "walden-ducks-a3.pdf"
NOTES = (HERE.parent / "duck-research.md").read_text()
PLAIN = NOTES.replace("\u00a0", " ").replace("\u2011", "-")
MUTED = "#40595a"
RULE = "#b7baab"
NB = "\u00a0"

# The model in source 12, and what follows from it.
U = 0.48  # m/s, the modelled mother's speed
WAVE_CM = 2 * pi * U * U / 9.81 * 100  # one transverse wavelength at that speed
KELVIN = degrees(asin(1 / 3))  # half-angle of a wake on deep water
CRUISE, LIMIT, SPRINT = 0.5, 0.7, 1.73  # m/s, sources 10 and 11
FIRST, LAST, MOST = 7, 5, 12  # black duck broods, source 3

SOURCES = [
    ("Thoreau · Walden, 1854", "gutenberg.org/files/205"),
    ("Thoreau · Notes on New England Birds", "notesonnewenglan00thor"),
    ("Mass Audubon · Black duck", "bba1?id=47"),
    ("Mass Audubon · Wood duck", "bba1?id=45"),
    ("Mass Audubon · Mallard", "bba1?id=48"),
    ("Ducks Unlimited · Waterfowl ID", "waterfowl-id/american-black-duck"),
    ("Johansson & Norberg 2003 · Webbed feet", "nature01695"),
    ("Ribak et al. 2010 · The stroke", "journal.pone.0012565"),
    ("Csillag & Ribak 2025 · Alternate feet", "PMC12079667"),
    ("Prange & Schmidt-Nielsen 1970 · Speed", "jeb.53.3.763"),
    ("Aigeldinger & Fish 1995 · Sprinting", "jeb.198.7.1567"),
    ("Yuan et al. 2021 · Riding the wave", "jfm.2021.820"),
]
# kind, name, Thoreau's name, Latin name, length in cm, two lines
SPECIES = [
    (
        "black",
        "American black duck",
        "“dusky duck”",
        "Anas rubripes",
        56,
        ["Dark body, pale streaked head, olive", "bill. Drake and hen look alike.  [6]"],
    ),
    (
        "wood_m",
        "Wood duck, drake",
        "“summer duck”",
        "Aix sponsa",
        51,
        ["“That duck was all jewels combined,”", "wrote Thoreau.  [2, 6]"],
    ),
    (
        "wood_f",
        "Wood duck, hen",
        "",
        "Aix sponsa",
        48,
        ["Grey-brown, with a white teardrop", "round the eye.  [6]"],
    ),
    (
        "merg",
        "Common merganser",
        "“sheldrake”",
        "Mergus merganser",
        66,
        ["A fishing diver. Likelier on deep", "Walden than a black duck.  [2, 6]"],
    ),
    (
        "mallard",
        "Mallard",
        "",
        "Anas platyrhynchos",
        63,
        ["Rare in Massachusetts before the", "1930s. Not for an 1845 pond.  [5]"],
    ),
]
# What the poster prints as fact has to be in the research file.
FACTS = [
    "158 %",
    "132 %",
    "62.8 %",
    f"{U} m/s",
    f"{CRUISE:.2f} m/s",
    f"{LIMIT:.2f} m/s",
    f"{SPRINT} m/s",
    f"{WAVE_CM:.0f} cm",
    f"{KELVIN:.1f}°",
    "66 to 70 %",
    "7 to 12",
    f"averaged {FIRST} ducklings",
    "10 May",
    "7 July",
    "about 60 days",
    "0 to 12, default 7",
    "30 March 1859",
    "rare in Massachusetts prior to the 1930s",
    "all jewels combined",
]


def label(x, y, s, size=17, colour=INK, weight=400, font="IBM Plex Sans", anchor="start", tracking=0):
    return (
        f'<text x="{x}" y="{y}" font-size="{size}" fill="{colour}" font-family="{font}" '
        f'font-weight="{weight}" text-anchor="{anchor}" letter-spacing="{tracking}">{escape(s)}</text>'
    )


def tag(x, y, s, colour=RUST):
    return label(x, y, s, 15, colour, 600, "IBM Plex Mono", tracking=1.4)


def rule(x, y, u, v, col=RULE, w=1, extra=""):
    return path(f"M{x} {y}L{u} {v}", stroke=col, width=w, extra=extra)


def rows(x, y, lines, size=17, gap=23, colour=INK, anchor="start"):
    return "".join(label(x, y + i * gap, t, size, colour, anchor=anchor) for i, t in enumerate(lines))


def arrow(x, y, u, v, col=INK, w=1.6, head=7):
    a = radians(degrees(__import__("math").atan2(v - y, u - x)))
    left = (u - head * cos(a - 0.45), v - head * sin(a - 0.45))
    right = (u - head * cos(a + 0.45), v - head * sin(a + 0.45))
    return rule(x, y, u, v, col, w) + path(f"M{left[0]:.1f} {left[1]:.1f}L{u} {v}L{right[0]:.1f} {right[1]:.1f}Z", col)


def pond(x, y, w, h):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="url(#pond)"/>'


def link(key):
    return next(u for u in re.findall(r"https://[^)\s]+", NOTES) if key in u)


def qr(url, x, y, size, caption):
    q = qrcode.QRCode(border=0, box_size=1, error_correction=qrcode.constants.ERROR_CORRECT_M)
    q.add_data(url)
    q.make()
    m = q.get_matrix()
    k = size / len(m)
    d = "".join(f"M{c * k:.2f} {r * k:.2f}h{k:.2f}v{k:.2f}h-{k:.2f}Z" for r, row in enumerate(m) for c, on in enumerate(row) if on)
    s = f'<rect x="-4" y="-4" width="{size + 8}" height="{size + 8}" fill="#fff"/>' + path(d, INK)
    s = group(s, x, y) + label(x + size / 2, y + size + 16, caption, 11.5, MUTED, 500, anchor="middle")
    return f'<a href="{escape(url)}">{s}</a>'


def look():
    s = tag(44, 156, "01   /   WHAT THEY LOOK LIKE")
    s += label(44, 198, "Thoreau’s ducks were not mallards", 36, INK, 600, "IBM Plex Serif")
    s += rows(
        760,
        172,
        [
            "In 1845 the family duck of the Concord meadows was the black duck. The showy one was",
            "the wood duck. Divers such as the sheldrake rested out on the deep pond.  [1, 2, 3]",
        ],
        19,
        25,
    )
    px_cm = 4.3
    water = 372
    s += pond(44, water + 2, 1592, 26)
    for i, (kind, name, old, latin, cm, lines) in enumerate(SPECIES):
        assert f"*{latin}*" in NOTES, latin
        assert f"{cm}{NB}cm" in NOTES, (name, cm)
        x = 44 + i * 318
        if i:
            s += rule(x - 12, 226, x - 12, 484)
        dx = {"merg": 128, "black": 150}.get(kind, 144)
        bird = group(duck(kind, seed=3 + i), x + dx, water, cm * px_cm / SPAN)
        s += f'<g opacity=".5">{bird}</g>' if kind == "mallard" else bird
        s += label(x, 416, name, 19, INK, 600)
        s += label(x + 290, 416, f"{cm}{NB}cm", 16, MUTED, 500, anchor="end")
        sub = f'<g font-style="italic">{label(x, 438, latin, 16, SEA, 500, "IBM Plex Serif")}</g>'
        if old:
            sub += label(x + 290, 438, old, 15, MUTED, 500, anchor="end")
        if kind == "mallard":
            sub += tag(x, 248, "NOT IN 1845")
        s += sub + rows(x, 461, lines, 16, 20)
    # scale bar
    bar = 20 * px_cm
    s += path(f"M44 226v10M{44 + bar} 226v10M44 231H{44 + bar}", stroke=INK, width=1.6)
    s += label(44 + bar + 10, 236, f"20{NB}cm · all five to one scale", 14, MUTED)
    return s


def follow():
    s = rule(44, 496, 1636, 496, INK, 2) + tag(44, 528, "02   /   HOW DUCKLINGS FOLLOW")
    s += label(44, 568, "In single file, riding her wave", 32, INK, 600, "IBM Plex Serif")
    s += rows(
        44,
        600,
        [
            "A swimming duck trails a train of waves. A duckling",
            "one wavelength behind sits on a forward slope and is",
            "pushed along. It hands the wave to the next in line,",
            "so the whole brood travels almost free.  [12]",
        ],
        19,
        25,
    )
    # seen from above
    ax, ay, reach = 480, 752, 190
    k = radians(KELVIN)
    half = reach * tan(k)
    s += path(f"M{ax} {ay}L{ax - reach} {ay - half:.1f}L{ax - reach} {ay + half:.1f}Z", WATER, extra='opacity=".7"')
    s += path(f"M{ax - reach} {ay - half:.1f}L{ax} {ay}L{ax - reach} {ay + half:.1f}", stroke=SEA, width=1.8)
    step = 21
    crests = ""
    for i in range(1, 9):
        cx = ax - 14 - i * step
        h = (ax - cx) * tan(k) * 0.86
        crests += f"M{cx - h * 0.28:.1f} {ay - h:.1f}Q{cx + 4:.1f} {ay} {cx - h * 0.28:.1f} {ay + h:.1f}"
    s += path(crests, stroke=DEEP, width=1.2)
    s += f'<ellipse cx="{ax - 16}" cy="{ay}" rx="17" ry="7.5" fill="#4a372b" stroke="#241a14"/>'
    s += path(f"M{ax - 1} {ay - 2.5}L{ax + 8} {ay}L{ax - 1} {ay + 2.5}Z", "#b3a437", "#4a4212", 0.8)
    for i in range(FIRST):
        s += f'<ellipse cx="{ax - 46 - i * step}" cy="{ay}" rx="6.5" ry="3.6" fill="#e6c860" stroke="#3a2c18"/>'
    r = 120
    s += path(f"M{ax - r} {ay}A{r} {r} 0 0 1 {ax - r * cos(k):.1f} {ay - r * sin(k):.1f}", stroke=RUST, width=1.8)
    s += rule(ax - r - 22, ay, ax - 44 - FIRST * step, ay, RUST, 1, 'stroke-dasharray="3 4"')
    s += label(ax - 62, ay - 44, f"{KELVIN:.1f}° each side", 16, RUST, 600)
    s += rows(44, 722, ["Seen from above, her wake", "is a V of the same angle", "at any speed."], 15, 19, MUTED)
    # a duckling, large
    s += group(duckling(11), 742, 600, 1.9)
    s += label(840, 548, "Afloat within a day or two", 17, INK, 600)
    s += rows(
        840,
        571,
        [
            "A hen leads her brood to water as soon as the down is dry.  [5]",
            f"Wood ducklings jump from the nest hole, 12{NB}m or more.  [4]",
        ],
        15,
        20,
    )
    s += label(840, 611, "Our duckling’s colours are a guess. Check photographs before modelling.", 13.5, MUTED, 500)
    # the brood from the side
    px_cm = 5.3
    water = 716
    hs = 56 * px_cm / SPAN
    hx = 1612 - 134 * hs
    stern = hx - 84 * hs
    s += pond(540, water + 2, 1096, 78)
    wave = px_cm * WAVE_CM
    first = stern - wave * 1.25
    crest = first - 14  # the crest lifts the duckling's tail, the trough lies under its breast
    profile = "M" + "L".join(
        f"{x:.1f} {770 - (9 - 3 * (hx - x) / 900) * cos(2 * pi * (x - crest) / wave):.2f}"
        for x in [556 + 3 * i for i in range(int((stern - 556) / 3) + 1)]
    )
    s += path(profile, stroke=SEA, width=2.2)
    s += group(duck("black", seed=9), hx, water, hs)
    for i in range(FIRST):
        x = first - i * wave
        s += group(duckling(i), x, water, 0.74)
        if i < 2:
            s += label(x, 664, ["158", "132"][i] + f"{NB}%", 21, RUST, 600, anchor="middle")
            s += label(x, 681, "pushed", 13.5, MUTED, 500, anchor="middle")
    x3, x7 = first - 2 * wave, first - (FIRST - 1) * wave
    s += path(f"M{x7 - 26:.1f} 674v-7H{x3 + 26:.1f}v7", stroke=RUST, width=1.5)
    s += label((x3 + x7) / 2, 659, f"toward 100{NB}%: each passes the wave on", 15.5, RUST, 600, anchor="middle")
    s += label(first + 34, 637, "Wave drag saved, against swimming alone", 14.5, MUTED, 500, anchor="end")
    # one wavelength, crest to crest
    a, b = crest - 3 * wave, crest - 2 * wave
    s += path(f"M{a:.1f} 786v6M{b:.1f} 786v6M{a:.1f} 789H{b:.1f}", stroke=INK, width=1.4)
    s += label(b + 10, 794, f"one wavelength, {WAVE_CM:.0f}{NB}cm at {U}{NB}m/s", 14.5, INK, 500)
    s += label(556, 794, "her wave in profile", 14.5, SEA, 600)
    s += arrow(hx - 20, 548, hx + 96, 548, SEA, 2.2, 9) + label(hx - 30, 553, "Direction of travel", 15, SEA, 600, anchor="end")
    s += label(
        1636,
        816,
        f"Model: a 40{NB}cm mother at {U}{NB}m/s with one to six ducklings. Tank trials found savings of up to 62.8{NB}% of a duckling’s effort.  [12]",
        14.5,
        MUTED,
        anchor="end",
    )
    return s


def swim():
    s = rule(44, 832, 1636, 832, INK, 2) + tag(44, 864, "03   /   HOW THEY SWIM")
    s += label(44, 900, "One foot at a time", 29, INK, 600, "IBM Plex Serif")
    s += rows(
        44,
        928,
        [
            "The web opens for the push and",
            "closes for the return. The push",
            "takes two thirds of each stroke,",
            "and the feet take turns.  [7, 8, 9]",
        ],
        16,
        21,
    )
    k, cx, water = 0.64, 448, 946
    art = pond(-170, 2, 330, 104)
    art += leg((-26, 14), (-50, 40), True, 12) + leg((-14, 14), (16, 36), False, 58)
    art += duck("black", water=False, seed=5)
    art += f'<rect x="-130" y="0" width="216" height="30" fill="{WATER}" opacity=".5"/>'
    art += rule(-170, 0, 160, 0, SEA, 1.6)
    s += group(art, cx, water, k)
    s += arrow(cx - 22, water + 68, cx - 62, water + 68, RUST, 1.8) + label(cx - 68, water + 73, "push", 14.5, RUST, 600, anchor="end")
    s += arrow(cx + 6, water + 50, cx + 44, water + 50, SEA, 1.8) + label(cx + 50, water + 55, "return", 14.5, SEA, 600)
    # speeds
    x0, per, y = 44, 276, 1040
    s += rule(x0, y, x0 + LIMIT * per, y, SEA, 5) + rule(x0 + LIMIT * per, y, x0 + SPRINT * per, y, RUST, 2.2, 'stroke-dasharray="2 6"')
    marks = [(0, "0", "", MUTED, "start"), (CRUISE, f"{CRUISE:g}", "cruise", SEA, "middle"), (LIMIT, f"{LIMIT:g}", "limit", SEA, "middle")]
    marks += [(SPRINT, f"{SPRINT}{NB}m/s", "duckling sprint  [10, 11]", RUST, "end")]
    for v, top, name, col, anchor in marks:
        x = x0 + v * per
        s += rule(x, y - 7, x, y + 7, col, 2)
        s += label(x + (6 if anchor == "end" else 0), y - 13, top, 14.5, col, 600, anchor=anchor)
        s += label(x + (6 if anchor == "end" else 0), y + 22, name, 13.5, MUTED, 500, anchor=anchor)
    return s


def count():
    x = 588
    s = rule(564, 846, 564, 1066) + tag(x, 864, "04   /   HOW MANY")
    s += label(x, 900, "Seven set out. Five remain.", 29, INK, 600, "IBM Plex Serif")
    for i in range(MOST):
        e = group(egg(), x + 106 + i * 26, 926, 1)
        s += e if i < 7 else f'<g opacity=".45">{e}</g>'
    s += label(x, 931, "Eggs", 16, INK, 600) + label(1084, 931, "7 to 12", 16, MUTED, 500, anchor="end")
    for row, (name, n, note) in enumerate([("First seen", FIRST, f"{FIRST} on average"), ("Last seen", LAST, f"{LAST} on average")]):
        y = 972 + row * 40
        s += pond(x + 90, y + 1, 290, 12)
        for i in range(FIRST):
            d = group(duckling(i + row * 7), x + 112 + i * 40, y, 0.44)
            s += d if i < n else f'<g opacity=".2">{d}</g>'
        s += label(x, y + 1, name, 16, INK, 600) + label(1084, y + 1, note, 16, MUTED, 500, anchor="end")
    s += rows(
        x,
        1040,
        [
            "Black duck broods at Quabbin, Massachusetts, from 4 to 12 strong.",
            "First broods about 10 May, last hatch 7 July, flying at 60 days.  [3]",
        ],
        15,
        20,
        MUTED,
    )
    return s


def level():
    x = 1112
    s = f'<rect x="{x}" y="846" width="524" height="224" rx="5" fill="{INK}"/>'
    s += tag(x + 20, 874, "05   /   FOR OUR POND   ·   A PROPOSAL", "#f0b24a")
    s += label(x + 20, 906, "A black duck and seven ducklings", 25, PAPER, 600, "IBM Plex Serif")
    for i, (key, value) in enumerate(
        [
            ("Ducklings", "a setting, 0 to 12, default 7"),
            ("Line", f"single file, {WAVE_CM:.0f}{NB}cm apart, along her path"),
            ("Speed", f"{CRUISE:g}{NB}m/s, never above {LIMIT:g}; a straggler sprints"),
            ("Wake", f"a V of {KELVIN:.1f}° each side, at any speed"),
            ("Season", "ducklings mid-May to mid-September; none on ice"),
            ("Train", "every duck starts at the whistle  [2]"),
        ]
    ):
        y = 934 + i * 21
        s += label(x + 20, y, key, 15, "#f0b24a", 600) + label(x + 112, y, value, 15, PAPER)
    return s + label(x + 20, 1060, "Our design, not research. Nothing here is built yet.", 12.5, "#a9bcbb", 500)


def sources():
    s = rule(44, 1082, 1636, 1082, INK, 1.6)
    for i, (name, key) in enumerate(SOURCES):
        x = 44 + (i % 4) * 346
        y = 1108 + 22 * (i // 4)
        s += f'<a href="{escape(link(key))}">' + label(x, y, f"[{i + 1}]", 14, RUST, 600) + label(x + 36, y, name, 14, INK, 500) + "</a>"
    s += qr(link("strathprints"), 1466, 1094, 46, "The wave paper")
    s += qr(link("notesonnewenglan00thor"), 1566, 1094, 46, "Thoreau’s birds")
    return s


def page():
    art = defs() + tag(44, 47, "WORLD FOUNDRY    /    FIELD STUDY", SEA)
    art += label(41, 109, "Ducks on Walden Pond", 67, INK, 600, "IBM Plex Serif")
    art += label(1636, 64, "A study for the Walden Pond clock", 25, INK, 600, anchor="end")
    art += label(1636, 96, "What the ducks of 1845 looked like, how they swim and how a brood follows.", 20, MUTED, anchor="end")
    art += rule(44, 124, 1636, 124, INK, 2.5) + look() + follow() + swim() + count() + level() + sources()
    return f"""<!doctype html><html lang="en"><meta charset="utf-8"><title>Ducks on Walden Pond · World Foundry</title>
<style>@page{{size:420mm 297mm;margin:0}}body{{margin:0;background:{PAPER};print-color-adjust:exact}}
svg{{display:block;width:100%;height:auto;stroke-linejoin:round;stroke-linecap:round}}
a:hover text{{text-decoration:underline}}@media print{{svg{{width:419.9mm;height:296.9mm}}}}</style>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1680 1188">{art}</svg></html>"""


def main():
    missing = [f for f in FACTS if f not in PLAIN]
    assert not missing, f"not in duck-research.md: {missing}"
    html = HERE / "poster.html"
    html.write_text(page())
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=shutil.which("google-chrome") or shutil.which("chromium"))
        tab = browser.new_page()
        tab.goto(html.as_uri())
        tab.evaluate("document.fonts.ready")
        bounds = tab.locator("svg").evaluate("el=>{const {x,y,width,height}=el.getBBox();return {x,y,width,height}}")
        tab.pdf(path=str(PDF), prefer_css_page_size=True, print_background=True)
        browser.close()
    info = subprocess.check_output(["pdfinfo", PDF], text=True)
    pages = int(re.search(r"Pages:\s+(\d+)", info)[1])
    mm = [round(float(x) * 25.4 / 72, 2) for x in re.search(r"Page size:\s+([\d.]+) x ([\d.]+)", info).groups()]
    links = subprocess.check_output(["pdfinfo", "-url", PDF], text=True)
    margins = [bounds["x"], bounds["y"], 1680 - bounds["x"] - bounds["width"], 1188 - bounds["y"] - bounds["height"]]
    review = dict(pages=pages, page_mm=mm, margin_mm=[round(x / 4, 1) for x in margins], sources=len(SOURCES), facts=len(FACTS))
    print(review)
    assert pages == 1 and all(abs(x - y) < 1 for x, y in zip(mm, [420, 297]))
    assert min(margins) > 24, margins
    assert all(key in links for _, key in SOURCES), "a source link is missing from the PDF"
    subprocess.run(["pdftoppm", "-png", "-singlefile", "-r", "90", PDF, HERE / "poster"], check=True)
    (HERE / "layout-review.json").write_text(json.dumps(review, indent=2) + "\n")


if __name__ == "__main__":
    main()
