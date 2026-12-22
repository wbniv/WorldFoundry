"""Reconstruct the earlier Discus texture pairs without changing the active palettes."""

import argparse
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent


def restore(output: Path) -> None:
    output.mkdir(parents=True, exist_ok=True)
    with Image.open(HERE.parent / "wild-brown.png") as master:
        if master.mode != "P":
            raise ValueError("Expected the indexed wild-brown.png master")
        for table in sorted(HERE.glob("*.act")):
            palette = table.read_bytes()
            if len(palette) != 256 * 3:
                raise ValueError(f"Expected 256 RGB entries in {table}")
            image = master.copy()
            image.putpalette(palette)
            image.save(output / f"{table.stem}.png")
            image.convert("RGB").save(output / f"{table.stem}.tga")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="Directory for the 12 PNG and TGA pairs")
    restore(parser.parse_args().output)
