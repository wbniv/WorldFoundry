"""Crop away the generated contact sheet seams and pack the four materials."""

from pathlib import Path
from PIL import Image

root = Path(__file__).resolve().parent
(root / "earth.tga").write_bytes((root.parent / "moon_site01/earth.tga").read_bytes())
source = Image.open(root / "textures/src/surface-kit.png").convert("RGB")
atlas = Image.new("RGB", (1024, 1024))
for i in range(4):
    x, y = i % 2, i // 2
    a, b = 627 * x, 627 * y
    patch = source.crop((a + 7, b + 7, a + 620, b + 620)).resize(
        (512, 512), Image.Resampling.LANCZOS
    )
    atlas.paste(patch, (512 * x, 512 * y))
atlas.save(root / "lunar.tga")
