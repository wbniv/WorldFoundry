#!/usr/bin/env python3
"""Build one landscape A3 sheet, with selectable text and linked references."""

import json
import re
import shutil
import subprocess
from html import escape
from math import sin, tau
from pathlib import Path

from playwright.sync_api import sync_playwright
from art import (
    INK,
    PAPER,
    RUST,
    SEA,
    blade,
    bone,
    claw,
    crab,
    defs,
    dot,
    group,
    marker,
    path,
)

HERE = Path(__file__).resolve().parent
PDF = HERE / "crab-biomechanics-a3.pdf"
NOTES = (HERE.parent / "crab-research.md").read_text()
SOURCES = [
    ("Herreid & Full · Walking, p. 367", "014_Herreid"),
    ("Fiddler Crab · Claw anatomy", "Major_Cheliped_Manus"),
    ("Spirito (1972) · Swimming", "10.1080/10236247209386902"),
    ("Animal Diversity Web · Fiddler", "/Uca_pugnax/"),
    ("National Park Service · Ghost", "ghost_crab.htm"),
    ("Allen et al. · Sand pellets, fig. 6", "Allen_et_al_2011.pdf"),
    ("Chesapeake Bay · Blue crab", "entry/blue-crab"),
    ("Aquarium of the Pacific · Spider", "giant_spider_crab"),
    ("Monterey Bay Aquarium · Decorator", "a-to-z/decorator-crab"),
    ("Parks Australia · Migration", "red-crab-migration/"),
]
SPECIES = [
    (
        "fiddler",
        "Marsh fiddler",
        "Minuca pugnax",
        0.76,
        21,
        [
            "The male sweeps his",
            "large claw in a loop. He",
            "feeds with the small one.",
        ],
    ),
    (
        "ghost",
        "Atlantic ghost",
        "Ocypode quadrata",
        0.72,
        6,
        ["A sudden sideways dash", "takes this beach runner", "back to its burrow."],
    ),
    (
        "sand",
        "Sand bubbler",
        "Dotilla intermedia",
        0.64,
        4,
        [
            "After sifting sand, it",
            "passes a pellet between",
            "its legs. The trails fan",
            "out around its burrow.",
        ],
    ),
    (
        "blue",
        "Blue crab",
        "Callinectes sapidus",
        0.73,
        1,
        [
            "Its last pair of legs ends",
            "in broad paddles. With",
            "each sweep the crab can",
            "swim sideways.",
        ],
    ),
    (
        "spider",
        "Japanese spider",
        "Macrocheira kaempferi",
        0.46,
        -4,
        [
            "It walks slowly on long",
            "legs, then lifts and tears",
            "food with its claws.",
        ],
    ),
    (
        "kelp",
        "Decorator",
        "Loxorhynchus crispatus",
        0.70,
        1,
        [
            "It hooks algae onto tiny",
            "bristles on its shell. A",
            "patch of green gives it",
            "away when it walks.",
        ],
    ),
    (
        "red",
        "Christmas Island red",
        "Gecarcoidea natalis",
        0.77,
        6,
        [
            "Wet-season rains bring",
            "millions of crabs out of",
            "the forest on a journey",
            "to the sea.",
        ],
    ),
]
MUTED = "#40595a"
RULE = "#b7baab"


def label(
    x,
    y,
    s,
    size=17,
    colour=INK,
    weight=400,
    font="IBM Plex Sans",
    anchor="start",
    tracking=0,
):
    return (
        f'<text x="{x}" y="{y}" font-size="{size}" fill="{colour}" font-family="{font}" '
        f'font-weight="{weight}" text-anchor="{anchor}" letter-spacing="{tracking}">{escape(s)}</text>'
    )


def tag(x, y, s, colour=RUST):
    return label(x, y, s, 15, colour, 600, "IBM Plex Mono", tracking=1.4)


def rule(x, y, u, v, col=RULE, w=1):
    return path(f"M{x} {y}L{u} {v}", stroke=col, width=w)


def rows(x, y, lines, size=17, gap=23):
    return "".join(label(x, y + i * gap, t, size) for i, t in enumerate(lines))


def walk():
    s = tag(44, 156, "01   /   ATLANTIC GHOST CRAB")
    s += label(44, 201, "How eight feet take turns", 36, INK, 600, "IBM Plex Serif")
    s += rows(
        44,
        235,
        [
            "When a ghost crab walks sideways, neighbouring legs tend to take turns. Opposite legs do too.",
            "The result is a loose rhythm of two groups of four. Real steps overlap and vary.  [1]",
        ],
        19,
        25,
    )
    s += rule(64, 302, 1072, 302, SEA, 2) + path("M1055 294L1074 302 1055 310Z", SEA)
    s += label(64, 292, "Direction of travel", 15, SEA, 600)
    for i, (title, lines) in enumerate(
        [
            (
                "Plant",
                ["Four feet brace on the sand.", "The other four start to lift."],
            ),
            (
                "Shift",
                ["The shell moves right while the", "planted feet stay on the ground."],
            ),
            (
                "Switch",
                ["The travelling feet land and take", "the weight for the next step."],
            ),
        ]
    ):
        x = 216 + 347 * i
        s += group(crab("ghost", i), x, 439, 1.04)
        s += label(
            x, 566, f"{i + 1}    {title}", 22, INK, 600, "IBM Plex Serif", "middle"
        )
        for j, t in enumerate(lines):
            s += label(x, 594 + j * 22, t, 17, INK, 400, "IBM Plex Sans", "middle")
    s += rule(44, 639, 1094, 639)
    s += marker(55, 666, True) + label(72, 672, "Planted foot", 16)
    s += marker(206, 666, False) + label(223, 672, "Lifted foot", 16)
    s += bone([(340, 666), (369, 666)]) + label(382, 672, "Rig joints", 16)
    s += (
        dot(500, 666, 7, PAPER, INK, 2)
        + dot(500, 666, 3, INK)
        + label(515, 672, "Body root", 16)
    )
    s += label(
        1094,
        672,
        "Top views  /  proposed rig over the middle pose",
        16,
        MUTED,
        500,
        anchor="end",
    )
    return s


def details():
    s = rule(1120, 143, 1120, 685)
    s += tag(1150, 156, "02   /   CLAW CONTROL")
    s += label(1150, 189, "A hinge inside a wave", 30, INK, 600, "IBM Plex Serif")
    s += group(claw("ivory", -17), 1200, 275, 3.1)
    s += dot(1274, 247, 6, PAPER, INK, 2.5) + dot(1274, 247, 2.5, INK)
    s += path(
        "M1274 247L1234 218H1160 M1346 228L1384 231H1410 M1344 294L1386 275H1410",
        stroke=INK,
        width=1.5,
    )
    s += (
        label(1150, 213, "Pivot", 15)
        + label(1418, 236, "Movable finger", 16)
        + label(1418, 280, "Fixed finger", 16)
    )
    s += rows(
        1150,
        344,
        [
            "The fixed finger is part of the palm. Give the movable",
            "finger its own pivot so the pincer can open while",
            "the whole arm waves.  [2, 4]",
        ],
        17,
        22,
    )
    s += rule(1150, 408, 1636, 408) + tag(1150, 440, "03   /   BLUE CRAB")
    s += label(1150, 478, "Two swimming rhythms", 30, INK, 600, "IBM Plex Serif")
    for i, (t, n, col) in enumerate([("Paddles", 4, SEA), ("Leading legs", 2, RUST)]):
        y = 523 + i * 55
        s += label(1150, y + 6, t, 17, INK, 600)
        if not i:
            s += group(blade(), 1226, y, 0.9, -12)
        s += rule(1278, y, 1574, y)
        s += path(
            "M"
            + " ".join(
                f"{1278 + u:.2f} {y - 15 * sin(tau * n * u / 296):.2f}"
                for u in range(297)
            ),
            stroke=col,
            width=3,
        )
        s += label(1583, y + 6, f"≈ {n} Hz", 16, col, 600)
    s += rule(1278, 499, 1278, 602) + rule(1574, 499, 1574, 602)
    s += label(1278, 619, "0", 14, MUTED) + label(
        1574, 619, "1 second", 14, MUTED, anchor="end"
    )
    return s + rows(
        1150,
        646,
        [
            "In a sideways swim the two paddles beat almost together,",
            "about twice as fast as the leading walking legs.  [3]",
        ],
        17,
        22,
    )


def portraits():
    s = rule(44, 702, 1636, 702, INK, 2) + tag(44, 738, "04   /   SEVEN SPECIES")
    s += label(
        1636,
        738,
        "Individual scales vary to show the limbs clearly.",
        16,
        MUTED,
        anchor="end",
    )
    for i, (k, name, latin, scale, dy, lines) in enumerate(SPECIES):
        assert "*" + latin + "*" in NOTES
        x = 44 + i * 230
        if i:
            s += rule(x - 11, 762, x - 11, 1042)
        s += group(crab(k), x + 102, 846 + dy, scale)
        s += label(x, 958, name, 19, INK, 600)
        s += f'<g font-style="italic">{label(x, 982, latin, 16, SEA, 500, "IBM Plex Serif")}</g>'
        lines = lines.copy()
        lines[-1] += f"  [{i + 4}]"
        s += rows(x, 1008, lines, 16, 20)
    return s


def sources():
    s = rule(44, 1084, 1636, 1084, INK, 1.6)
    for i, (name, key) in enumerate(SOURCES):
        url = next(url for url in re.findall(r"https://[^)]+", NOTES) if key in url)
        x = 44 + (i % 5) * 318
        y = 1115 + 24 * (i // 5)
        s += (
            f'<a href="{escape(url)}">'
            + label(x, y, f"[{i + 1}]", 14, RUST, 600)
            + label(x + 33, y, name, 14, INK, 500)
            + "</a>"
        )
    return s


def page():
    art = defs() + tag(44, 47, "WORLD FOUNDRY    /    BIOMECHANICS", SEA)
    art += label(41, 109, "How crabs move", 67, INK, 600, "IBM Plex Serif")
    art += label(1636, 64, "One proposed animation rig", 25, INK, 600, anchor="end")
    art += label(
        1636,
        96,
        "Two claw arms and four more pairs of limbs, fitted to each species.",
        20,
        MUTED,
        anchor="end",
    )
    art += (
        rule(44, 124, 1636, 124, INK, 2.5)
        + walk()
        + details()
        + portraits()
        + sources()
    )
    return f"""<!doctype html><html lang="en"><meta charset="utf-8"><title>How crabs move · World Foundry</title>
<style>@page{{size:420mm 297mm;margin:0}}body{{margin:0;background:{PAPER};print-color-adjust:exact}}
svg{{display:block;width:100%;height:auto;stroke-linejoin:round;stroke-linecap:round}}
a:hover text{{text-decoration:underline}}@media print{{svg{{width:419.9mm;height:296.9mm}}}}</style>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1680 1188">{art}</svg></html>"""


def main():
    html = HERE / "poster.html"
    html.write_text(page())
    with sync_playwright() as p:
        browser = p.chromium.launch(
            executable_path=shutil.which("google-chrome") or shutil.which("chromium")
        )
        tab = browser.new_page()
        tab.goto(html.as_uri())
        tab.evaluate("document.fonts.ready")
        bounds = tab.locator("svg").evaluate(
            "el=>{const {x,y,width,height}=el.getBBox();return {x,y,width,height}}"
        )
        tab.pdf(path=str(PDF), prefer_css_page_size=True, print_background=True)
        browser.close()
    info = subprocess.check_output(["pdfinfo", PDF], text=True)
    pages = int(re.search(r"Pages:\s+(\d+)", info)[1])
    mm = [
        round(float(x) * 25.4 / 72, 2)
        for x in re.search(r"Page size:\s+([\d.]+) x ([\d.]+)", info).groups()
    ]
    links = subprocess.check_output(["pdfinfo", "-url", PDF], text=True)
    margins = [
        bounds["x"],
        bounds["y"],
        1680 - bounds["x"] - bounds["width"],
        1188 - bounds["y"] - bounds["height"],
    ]
    review = dict(
        pages=pages,
        page_mm=mm,
        margin_mm=[round(x / 4, 1) for x in margins],
        sources=len(SOURCES),
    )
    print(review)
    assert pages == 1 and all(abs(x - y) < 1 for x, y in zip(mm, [420, 297]))
    assert min(margins) > 24 and all(key in links for _, key in SOURCES)
    subprocess.run(
        ["pdftoppm", "-png", "-singlefile", "-r", "90", PDF, HERE / "poster"],
        check=True,
    )
    (HERE / "layout-review.json").write_text(json.dumps(review, indent=2) + "\n")


if __name__ == "__main__":
    main()
