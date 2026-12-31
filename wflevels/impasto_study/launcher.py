"""Package the reviewed engine capture at the Android launcher densities."""

from pathlib import Path
import runpy

from PIL import Image, ImageDraw, ImageFont, ImageOps

root = Path(__file__).resolve().parents[2]
add_logo = runpy.run_path(str(root / "scripts/add-wf-logo.py"))["add_logo"]
res = root / "android/app/src/impasto/res"
frame = Image.open(root / "docs/release-2/captures/impasto_study.png").convert("RGB")


def save(im, size, path, **kw):
    im = im.resize(size, Image.Resampling.LANCZOS)
    path.parent.mkdir(parents=True, exist_ok=True)
    add_logo(im, **kw).save(path)


square = frame.crop((512, 0, 1100, 588))
adaptive = ImageOps.fit(frame, (720, 720), centering=(0.78, 0.5))
for i, d in enumerate(["mdpi", "hdpi", "xhdpi", "xxhdpi", "xxxhdpi"]):
    folder = res / f"mipmap-{d}"
    n = [48, 72, 96, 144, 192][i]
    save(square, (n, n), folder / "ic_launcher.png")
    save(square, (n, n), folder / "ic_launcher_round.png", scale=0.24, circle=True)
    size = n * 108 // 48
    save(
        adaptive,
        (size, size),
        folder / "ic_launcher_foreground.png",
        scale=0.17,
        safe_circle=72 / 108,
    )
banner = frame.resize((1920, 1080))
font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 87)
ImageDraw.Draw(banner).text(
    (56, 1010),
    "Impasto Study",
    font=font,
    anchor="ls",
    fill="white",
    stroke_width=6,
    stroke_fill="black",
)
save(banner, (640, 360), res / "drawable/tv_banner.png", scale=0.22)
