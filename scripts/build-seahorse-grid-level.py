#!/usr/bin/env python3
"""Build a separate World Foundry level with 24 independently animated seahorses.

The planted tank supplies the exported seahorse meshes and basic room objects.
This level has its own Director script and no planted-tank gameplay objects.
"""
from __future__ import annotations

import json
from pathlib import Path
import re
import subprocess

import about_art
from level_asset_links import link_source_assets


ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "wflevels/aquarium_plants"
TARGET = ROOT / "wflevels/seahorse_grid"
SCRIPT_FIELD = re.compile(r"(\{ 'STR' \{ 'NAME' \"Script\" \} \{ 'STR' )"
                          r"(\"(?:\\.|[^\"\\])*\")", re.S)
NAME = re.compile(r'\{ \'NAME\' "([^"]+)" \}')
KEEP = {"Room", "SunLight", "Camera", "Director", "LevelObj", "Matte",
        "cs_wide", "LookAt", "Player", "AmbientLight"}
COLS, ROWS = 6, 4
COUNT = COLS * ROWS
COLUMN_SPACING = 2.8
ROW_SPACING = COLUMN_SPACING * (COLS - 1) * 9 / (16 * (ROWS - 1))
BOTTOM_ROW_Z = .25
GRID_CENTER_Z = BOTTOM_ROW_Z + (ROWS - 1) * ROW_SPACING / 2
BLOCK_BASE, BLOCK_STRIDE = 100, 40


def replace_script(block: str, source: str) -> str:
    match = SCRIPT_FIELD.search(block)
    if match is None:
        # Mesh templates do not normally carry behavior. Add the standard
        # object property before the OBJ's closing brace when one is needed.
        end = block.rfind("\n\t}")
        if end < 0:
            raise ValueError("object has no Script field or closing brace")
        return block[:end] + "\n\t\t{ 'STR' { 'NAME' \"Script\" } { 'STR' " + \
            json.dumps(source) + " } }" + block[end:]
    return block[:match.start(2)] + json.dumps(source) + block[match.end(2):]


def set_position(block: str, x: float, y: float, z: float) -> str:
    coordinates = f"{x:.8f}(1.15.16) {y:.8f}(1.15.16) {z:.8f}(1.15.16)  //x,y,z"
    block, count = re.subn(
        r"(\{ 'VEC3' \{ 'NAME' \"Position\" \} \{ 'DATA' )[^\n]+",
        lambda match: match.group(1) + coordinates, block, count=1)
    if count != 1:
        raise ValueError("Position missing")
    return block


def place(block: str, name: str, x: float, y: float, z: float,
          room_local: bool = False) -> str:
    block = NAME.sub(lambda _: "{ 'NAME' " + json.dumps(name) + " }", block, count=1)
    block = set_position(block, x, y, z)
    block, count = re.subn(
        r"(\{ 'EULR' \{ 'NAME' \"Orientation\" \} \{ 'DATA' )[^\n]+",
        lambda match: match.group(1) + "0(1.15.16) 0(1.15.16) 0(1.15.16)  //a,b,c",
        block, count=1)
    if count != 1:
        raise ValueError(f"{name}: Orientation missing")
    block, count = re.subn(
        r'\{ \'I32\' \{ \'NAME\' "Visibility Mailbox" \} '
        r'\{ \'DATA\' \d+l \} \{ \'STR\' "\d+" \} \}',
        '{ \'I32\' { \'NAME\' "Visibility Mailbox" } '
        '{ \'DATA\' 1l } { \'STR\' "1" } }', block, count=1)
    if count != 1:
        raise ValueError(f"{name}: Visibility Mailbox missing")
    if room_local:
        block, count = re.subn(
            r'(\{ \'NAME\' "Moves Between Rooms" \} \{ \'DATA\' )1l'
            r'( \} \{ \'STR\' )"True"',
            r'\g<1>0l\g<2>"False"', block, count=1)
        if count != 1:
            raise ValueError(f"{name}: Moves Between Rooms missing")
    return block


def grid_position(n: int) -> tuple[float, float, float]:
    col, row = n % COLS, n // COLS
    return ((col - (COLS - 1) / 2) * COLUMN_SPACING,
            -.15, BOTTOM_ROW_Z + row * ROW_SPACING)


def shared_animation_definitions(first_body: int) -> str:
    """Use the current actor ID and separate mailbox blocks for pose and state."""
    return "\n".join([
        ": sg@ read-mailbox ; : sg! write-mailbox ;",
        ": sg-now INDEXOF_TIME sg@ ;",
        f": sg-first-body {first_body} ;",
        ": sg-actor INDEXOF_ACTOR_INDEX sg@ ;",
        ": sg-n sg-actor sg-first-body - 2 / ;",
        ": sg-block sg-n 40 * 100 + ;",
        ": sg-b@ sg-block + sg@ ; : sg-b! sg-block + sg! ;",
        ": sg-meta sg-n 4 * 1200 + ;",
        ": sg-m@ sg-meta + sg@ ; : sg-m! sg-meta + sg! ;",
        ": sg-play ( clip fade -- )",
        "  27 sg-b@ 0 <> if 27 sg-b@ 25 sg-b!",
        "    28 sg-b@ 26 sg-b! then",
        "  29 sg-b! 27 sg-b! sg-now 28 sg-b! ;",
        ": sg-step",
        "  sg-now 1 sg-m@ < if exit then",
        "  0 sg-m@ 0 = if",
        "    2 sg-m@ 0 = if 8 1.3 sg-play 1 0 sg-m! sg-now 5 + 1 sg-m!",
        "    else 2 sg-m@ 1 = if 4 1.3 sg-play 2 0 sg-m! sg-now 2.7 + 1 sg-m!",
        "    else sg-n 2 mod 1 + 1.5 sg-play 3 0 sg-m! sg-now 6.3 + 1 sg-m! then then",
        "  else 6 1.5 sg-play 0 0 sg-m! sg-now 7.5 + 1 sg-m!",
        "    2 sg-m@ 1 + 3 mod 2 sg-m! then ;",
        ": sg-init-fish 3 sg-m@ 0 = if",
        "  6 25 sg-b! 0 27 sg-b! 0 28 sg-b! 0 29 sg-b!",
        "  0 0 sg-m! 0 2 sg-m!",
        "  sg-now sg-n dup 2 mod - 2 / 1.3 * - 26 sg-b!",
        "  sg-now 8 sg-n dup 2 mod - 2 / 2.6 * + + 1 sg-m!",
        "  1 3 sg-m! then ;",
        ": sg-tick sg-init-fish sg-step",
        "  sg-block sg-actor dfrm-pose drop",
        "  sg-now 2.2 * sg-n .071 * + .022 0 1",
        "  sg-actor 1 + fin-deform ;",
    ]) + "\n"


def director_script(indices: dict[str, int]) -> str:
    """Keep the authored Director's camera selection."""
    return f"{indices['cs_wide']} INDEXOF_CAMSHOT write-mailbox\n"


def animation_script(first_body: int) -> str:
    """Every seahorse body runs identical code in its own actor context."""
    return shared_animation_definitions(first_body) + "sg-tick\n"


def generate() -> Path:
    source = (SOURCE / "aquarium_plants.lev").read_text()
    end = source.rfind("\n}")
    if end < 0:
        raise ValueError("planted level has no closing LVL brace")
    head, *chunks = source[:end].split("\t{ 'OBJ'")
    blocks = {NAME.search(chunk).group(1): chunk for chunk in chunks}
    if not KEEP <= blocks.keys():
        raise ValueError(f"missing template objects: {KEEP - blocks.keys()}")
    ordered = [name for name in blocks if name in KEEP]
    output = [blocks[name] for name in ordered]
    for name in ("Camera", "cs_wide"):
        output[ordered.index(name)] = set_position(
            output[ordered.index(name)], 0, -11, GRID_CENTER_Z)
    output[ordered.index("LookAt")] = set_position(
        output[ordered.index("LookAt")], 0, 0, GRID_CENTER_Z)
    for n in range(COUNT):
        sex = n % 2
        x, y, z = grid_position(n)
        for part in ("body", "fins"):
            name = f"seahorse-{n}-{part}"
            output.append(place(blocks[f"seahorse-{sex}-{part}"], name, x, y, z,
                                room_local=n == 0 and part == "body"))
            ordered.append(name)
    indices = {name: index + 1 for index, name in enumerate(ordered)}
    output[ordered.index("Director")] = replace_script(
        output[ordered.index("Director")], director_script(indices))
    output[ordered.index("Player")] = replace_script(
        output[ordered.index("Player")], "0 INDEXOF_INPUT write-mailbox\n")
    body_script = animation_script(indices["seahorse-0-body"])
    for n in range(COUNT):
        body_index = ordered.index(f"seahorse-{n}-body")
        output[body_index] = replace_script(output[body_index], body_script)

    # Make the compiler's default global holder explicit for phone settings.
    # Keep it last so the grid's actor indices stay fixed.
    # Match levcomp's default_holder.rs bounding box exactly in 16.16.
    radius = 6554 / 65536
    box = " ".join(f"{value:.16f}(1.15.16)" for value in [-radius] * 3 + [radius] * 3)
    output.append(f"""
		{{ 'NAME' "Level Settings" }}
		{{ 'VEC3' {{ 'NAME' "Position" }} {{ 'DATA' 0(1.15.16) 0(1.15.16) 0(1.15.16) }} }}
		{{ 'EULR' {{ 'NAME' "Orientation" }} {{ 'DATA' 0(1.15.16) 0(1.15.16) 0(1.15.16) }} }}
		{{ 'BOX3' {{ 'NAME' "Global Bounding Box" }} {{ 'DATA' {box} }} }}
		{{ 'STR' {{ 'NAME' "Class Name" }} {{ 'DATA' "levelsettings" }} }}
		{{ 'FX32' {{ 'NAME' "Mass" }} {{ 'DATA' 0(1.15.16) }} }}
		{{ 'I32' {{ 'NAME' "Model Type" }} {{ 'STR' "None" }} }}
	}}
""")
    TARGET.mkdir(exist_ok=True)
    (TARGET / "seahorse_grid.lev").write_text(head + "\t{ 'OBJ'" + "\t{ 'OBJ'".join(output) + source[end:])
    (TARGET / "seahorse_grid-standalone.iff.txt").write_text(
        "// Independent seahorse grid level, reusing the planted tank's exported meshes.\n"
        "{ 'L4'\n { 'ALGN' .align( 2048 ) }\n"
        " { 'RAM' 'OBJD' 1000000l 'PERM' 12000000l 'ROOM' 24000000l 'FLAG' 1l 1l 'SLOT' 1l }\n"
        " { 'ALGN' .align( 2048 ) }\n [ \"../seahorse_grid.iff\" ]\n}\n")
    link_source_assets(SOURCE, TARGET)
    (TARGET / ".gitignore").write_text(
        "# Keep the authored generated level; ignore compiled files and asset links.\n"
        "*\n!.gitignore\n!seahorse_grid.lev\n!seahorse_grid-standalone.iff.txt\n")
    subprocess.run(["bash", "wftools/wf_blender/build_level_binary.sh", "seahorse_grid"],
                   cwd=ROOT, check=True)
    level = ROOT / "wflevels/seahorse_grid-standalone.iff"
    art = ROOT / "android/screensaver/art-src/seahorse-grid-frame.png"
    card = about_art.pack("Seahorse Grid", "1.0.0", *about_art.cut_thumbnail(art), art)
    level.write_bytes(about_art.attach(level.read_bytes(), card))
    return level


if __name__ == "__main__":
    print(generate())
