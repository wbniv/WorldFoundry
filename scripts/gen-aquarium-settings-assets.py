#!/usr/bin/env python3
"""Generate (or check) the Aquarium flavor's phone settings assets, one per settings holder.

Each tank whose level places a settings holder gets android/screensaver/src/aquarium/assets/<stem>-settings.json,
made by scripts/gen-settings-capabilities.py from the holder's OAD (recipe docs/level-building.md, "Adding a
settings object to a level", step 8). The owner is the holder's actor index in the exported level: its place
among the .lev's objects, which is what the engine uses (the clownfish tank writes no actor map). The stems
and titles here are the rows of LevelSettingsRegistry.java; both Thai Reefs share one row and one asset.

    python3 scripts/gen-aquarium-settings-assets.py           # write the assets
    python3 scripts/gen-aquarium-settings-assets.py --check   # exit 1 naming any asset that is stale

Needs the catalog tool (cargo build --release --manifest-path wftools/wf_attr_edit/Cargo.toml --bin catalog).
"""
import argparse
import json
from pathlib import Path
import re
import runpy
import sys

ROOT = Path(__file__).resolve().parents[1]
OAS = ROOT / "wfsource/source/oas"
ASSETS = ROOT / "android/screensaver/src/aquarium/assets"
# (stem, holder type, title, the levels that read it; the first one's level gives the owner)
ROWS = [
    ("clownfish", "ClownfishSettings", "Clownfish", ["aquarium"]),
    ("blue-shrimp", "BlueShrimpSettings", "Blue Shrimp", ["aquarium_blue_shrimp"]),
    ("betta", "BettaSettings", "Betta", ["aquarium_betta"]),
    ("jellyfish", "JellyfishSettings", "Jellyfish", ["aquarium_jellyfish"]),
    ("lionfish", "LionfishSettings", "Lionfish", ["aquarium_lionfish"]),
    ("planted-tank", "PlantedTankSettings", "Planted Tank", ["aquarium_plants"]),
    ("arowana", "ArowanaSettings", "Arowana", ["aquarium_arowana"]),
    ("tiger-barbs", "TigerBarbsSettings", "Tiger Barbs", ["aquarium_tiger_barbs"]),
    ("thai-reef", "ReefSettings", "Gulf of Thailand Reef", ["aquarium_thai_reef", "aquarium_thai_reef_anime"]),
    ("sea-stars", "SeaStarsSettings", "Sea Stars", ["aquarium_sea_stars"]),
    ("discus", "DiscusSettings", "Discus", ["aquarium_discus"]),
    ("crabs", "CrabSettings", "Crabs", ["crabs"]),
    ("seahorse-grid", "LevelSettings", "Seahorse Grid", ["seahorse_grid"]),
]
NAME = re.compile(r"""\{ 'NAME' "([^"]+)" \}""")
CLASS = re.compile(r"""\{ 'NAME' "Class Name" \} \{ 'DATA' "(\w+)" \}""")


def owner(level: str, holder: str) -> int:
    """The holder's actor index: its 1-based place among the exported level's objects, found by class."""
    blocks = (ROOT / "wflevels" / level / f"{level}.lev").read_text().split("{ 'OBJ'")[1:]
    found = [i + 1 for i, block in enumerate(blocks)
             if (m := CLASS.search(block)) and m.group(1) == holder.lower()]
    if len(found) != 1:
        raise SystemExit(f"{level}: expected one {holder}, found {len(found)}")
    return found[0]


def document(stem: str, holder: str, title: str, levels: list[str]) -> str:
    generator = runpy.run_path(str(ROOT / "scripts/gen-settings-capabilities.py"))
    owners = {level: owner(level, holder) for level in levels}
    if len(set(owners.values())) != 1:
        raise SystemExit(f"{stem}: the levels place the holder at different indices {owners}")
    doc = generator["capabilities_oad"](OAS / f"{holder.lower()}.oad", OAS / "actor.oad", owners[levels[0]],
                                        holder, title)
    return json.dumps(doc, separators=(",", ":")) + "\n"   # the same bytes gen-settings-capabilities.py writes


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--check", action="store_true", help="compare instead of writing; exit 1 if any is stale")
    args = ap.parse_args()
    stale = []
    for stem, holder, title, levels in ROWS:
        path = ASSETS / f"{stem}-settings.json"
        text = document(stem, holder, title, levels)
        if args.check:
            if not path.exists() or path.read_text() != text:
                stale.append(path.name)
        else:
            path.write_text(text)
            print(f"{path.relative_to(ROOT)}: {holder}, owner {json.loads(text)['objects'][0]['owner']}, "
                  f"{len(json.loads(text)['objects'][0]['settings'])} settings")
    if stale:
        print("stale: " + ", ".join(stale) + " (run scripts/gen-aquarium-settings-assets.py)", file=sys.stderr)
    return 1 if stale else 0


if __name__ == "__main__":
    sys.exit(main())
