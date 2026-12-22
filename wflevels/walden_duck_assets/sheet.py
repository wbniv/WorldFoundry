#!/usr/bin/env python3
"""Lay the review renders, the atlas and the mesh counts out as one labelled sheet."""

import json
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
REVIEW = HERE / "review"
INK, PAPER, MUTED = "#122f37", "#fffaf0", "#40595a"
NAMES = {"black": "American black duck", "wood_m": "Wood duck, drake", "wood_f": "Wood duck, hen", "merg": "Common merganser", "duckling": "Black duckling"}
VIEWS = [
    ("side", "Side, no water. Blender render of the built meshes, Cycles."),
    ("quarter", "Three-quarter, afloat on a plane at z = 0."),
    ("top", "From above, afloat."),
    ("rig", "The rig at work: a different pose for each. Red marks the hinges, nine on an adult and four on the duckling."),
    ("front", "Head-on, no water."),
    ("duckling", "The black duckling alone, about five times larger than in the row: side, head-on, three-quarter, above."),
]
CLOSE = ["side", "front", "quarter", "top"]
COLUMNS = [("", 0), ("length", 290), ("width", 390), ("height", 490), ("draught", 590), ("vertices", 700), ("triangles", 800), ("joints", 910)]


def font(style, size):
    path = subprocess.check_output(["fc-match", "-f", "%{file}", f"IBM Plex Sans:style={style}"], text=True)
    return ImageFont.truetype(path, size)


def main():
    models = json.loads((HERE / "models.json").read_text())["ducks"]
    hinges = Image.open(REVIEW / "rig-hinges.png").convert("RGBA")
    posed = Image.open(REVIEW / "rig.png").convert("RGBA")
    Image.alpha_composite(posed, hinges).convert("RGB").save(REVIEW / "rig-marked.png")
    strip = Image.new("RGB", (1800, 330))
    for i, name in enumerate(CLOSE):
        strip.paste(Image.open(REVIEW / f"duckling-{name}.png").convert("RGB"), (i * 450, 0))
    strip.save(REVIEW / "duckling.png")
    width, pad, bar = 1800, 36, 44
    pictures = [(Image.open(REVIEW / (f"{name}.png" if name != "rig" else "rig-marked.png")).convert("RGB"), text) for name, text in VIEWS]
    atlas = Image.open(HERE / "walden-ducks-atlas.png").convert("RGB").resize((768, 768), Image.LANCZOS)
    height = 96 + sum(p.height + bar for p, _ in pictures) + atlas.height + 2 * pad + 30
    sheet = Image.new("RGB", (width + 2 * pad, height), PAPER)
    draw = ImageDraw.Draw(sheet)
    draw.text((pad, 26), "Walden ducks: models and textures", INK, font("SemiBold", 40))
    y = 96
    for picture, text in pictures:
        draw.text((pad, y + 8), text, MUTED, font("Medium", 20))
        sheet.paste(picture, (pad, y + bar))
        y += picture.height + bar
    y += pad
    sheet.paste(atlas, (pad, y))
    note = "The plumage atlas, 1024 × 1024, in cells of 512 × 256. Three are empty. Painted by textures.py."
    draw.text((pad, y + atlas.height + 8), note, MUTED, font("Medium", 18))
    x = pad + atlas.width + 48
    draw.text((x, y), "Built meshes", INK, font("SemiBold", 26))
    for label, dx in COLUMNS:
        draw.text((x + dx, y + 48), label, MUTED, font("Medium", 18))
    for i, m in enumerate(models):
        row = y + 84 + i * 38
        cells = [NAMES[m["kind"]], f"{m['length_m'] * 100:.0f} cm", f"{m['width_m'] * 100:.1f} cm", f"{m['height_m'] * 100:.1f} cm"]
        cells += [f"{m['draught_m'] * 100:.1f} cm", str(m["vertices"]), str(m["triangles"]), str(len(m["joints"]))]
        for (label, dx), text in zip(COLUMNS, cells):
            draw.text((x + dx, row), text, INK, font("Regular" if dx else "SemiBold", 21))
    row = y + 84 + len(models) * 38 + 20
    for text in (
        "Each faces +X, left is +Y, waterline at z = 0.",
        "POSE rig: 27 mailboxes for an adult, 12 for the duckling.",
        "Smallest triangle at four times life size: "
        + f"{min(m['smallest_triangle_mm2_at_level_scale'] for m in models):.0f} mm². The build refuses less than 30 mm².",
    ):
        draw.text((x, row), text, MUTED, font("Medium", 18))
        row += 28
    # 256 colours: a third of the bytes, and the renders are flat enough not to show it
    sheet.quantize(256, dither=Image.Dither.FLOYDSTEINBERG).save(REVIEW / "sheet.png", optimize=True)
    print(sheet.size)


if __name__ == "__main__":
    main()
