"""Generate full-size screensaver JPEGs from the tracked opaque PNG paintings."""
from io import BytesIO
from pathlib import Path
import sys


def encode(source: Path) -> bytes:
    from PIL import Image

    with Image.open(source, formats=["PNG"]) as image:
        # Seahorse Grid has a redundant, entirely opaque alpha channel.
        if image.mode == "RGBA" and image.getchannel("A").getextrema() == (255, 255):
            image = image.convert("RGB")
        if image.mode != "RGB" or "transparency" in image.info:
            raise ValueError(f"{source}: expected an opaque RGB PNG for loading artwork")
        out = BytesIO()
        image.save(out, "JPEG", quality=90, subsampling=0, optimize=True)
        return out.getvalue()


def generate(directory: Path, pairs: list[str]) -> None:
    outputs = set()
    for source, asset in zip(pairs[::2], pairs[1::2], strict=True):
        path = directory / asset
        if path in outputs or path.suffix != ".jpg" or path.parent not in (directory, directory / "loading"):
            raise ValueError(f"Invalid or duplicate artwork target {asset}")
        data = encode(Path(source))
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        outputs.add(path)
    # This generated directory used to contain PNGs. Also drop retired levels.
    for path in directory.rglob("*"):
        if path.is_file() and path not in outputs and path.suffix in {".png", ".jpg"}:
            path.unlink()


if __name__ == "__main__":
    if sys.argv[1:] == ["--version"]:
        from PIL import __version__, features

        if not features.check("jpg"):
            raise SystemExit("Loading artwork requires Pillow with JPEG support (python3-pil)")
        print(__version__, features.version("jpg"), features.version("libjpeg_turbo"))
        sys.exit()
    if len(sys.argv) < 4:
        raise SystemExit("usage: screensaver_loading_art.py OUTPUT_DIR SOURCE.png TARGET.jpg ...")
    generate(Path(sys.argv[1]), sys.argv[2:])
