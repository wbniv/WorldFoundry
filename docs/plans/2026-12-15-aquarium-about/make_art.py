#!/usr/bin/env python3
"""Capture the About pictures of the tanks that have no suitable concept art.

Runs each tank in the desktop engine at 2560 x 1440 with the scripted input of scripts/aquarium-settings-capture.py
and the framerate overlay off, takes one simulated frame, optionally crops it, and scales it to 1280 x 720:

    scripts/in-linux-container.sh xvfb-run -a -s "-screen 0 2560x1440x24" \\
        python3 docs/plans/2026-12-15-aquarium-about/make_art.py --engine /build/wf_game [TANK ...]

Nothing is painted over. The Planted Tank is cropped because the desktop always draws its seed strip below the tank.
"""
import argparse
from pathlib import Path
import subprocess
import sys
import tempfile

from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent / "art"
GROWN = ["PlantedTankSettings.Initial age=194", "PlantedTankSettings.Random seed on entry=0",
         "PlantedTankSettings.Seed=713"]
# tank: (picture, settings type, simulated frame, crop as fractions of the frame or None, more properties)
SHOTS = {
    "aquarium_blue_shrimp": ("blue-shrimp", "BlueShrimpSettings", 30, None, []),
    "aquarium_betta": ("betta", "BettaSettings", 60, None, []),
    "aquarium_jellyfish": ("jellyfish", "JellyfishSettings", 60, None, []),
    "aquarium_lionfish": ("lionfish", "LionfishSettings", 75, None, []),
    "aquarium_plants": ("planted-tank", "PlantedTankSettings", 45, (.19, .21, .81, .83), GROWN),
    "aquarium_arowana": ("arowana", "ArowanaSettings", 30, None, []),
    "aquarium_tiger_barbs": ("tiger-barbs", "TigerBarbsSettings", 60, None, []),
    "aquarium_thai_reef": ("thai-reef", "ReefSettings", 60, None, []),
    "aquarium_thai_reef_anime": ("thai-reef-anime", "ReefSettings", 60, None, []),
    "aquarium_sea_stars": ("sea-stars", "SeaStarsSettings", 60, None, []),
    "aquarium_discus": ("discus", "DiscusSettings", 75, None, []),
}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("tanks", nargs="*", default=list(SHOTS), metavar="TANK")
    ap.add_argument("--engine", required=True)
    ap.add_argument("--levels", type=Path, default=ROOT / "wflevels")
    args = ap.parse_args()
    for tank in args.tanks:
        name, holder, frame, crop, properties = SHOTS[tank]
        with tempfile.TemporaryDirectory() as scratch:
            command = [sys.executable, str(ROOT / "scripts/aquarium-settings-capture.py"), "--engine", args.engine,
                       "--level", str(args.levels / (tank + "-standalone.iff")), "--out", scratch,
                       "--frames", str(frame), "--shots", str(frame), "--size", "2560x1440"]
            for value in [holder + ".Show framerate=0", *properties]:
                command += ["--property", value]
            subprocess.run(command, check=True)
            image = Image.open(Path(scratch) / f"frame-{frame:04d}.png").convert("RGB")
        if crop:
            image = image.crop(tuple(round(f * n) for f, n in zip(crop, image.size * 2)))
        image.resize((1280, 720), Image.LANCZOS).save(OUT / (name + ".png"), optimize=True)
        print(OUT / (name + ".png"), flush=True)


if __name__ == "__main__":
    main()
