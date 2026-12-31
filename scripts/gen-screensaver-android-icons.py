#!/usr/bin/env python3
"""Build the screensaver launcher icons and TV banners with the approved WF badge.

Usage: gen-screensaver-android-icons.py [-h] [{all,aquarium,crabs,choir,crabtanks,cathedral,seahorse,clocks,planted}]

The aquarium icons and its "WF Aquarium" banner come from the approved artwork
android/app/art-src/aquarium-icon-2026-10-03/artwork-betta-lowered.png (clownfish, tiger barb
and betta; the same source as the older android/app Aquarium icon). Seahorse and Planted Tank
artwork comes from local renders of the levels. All use the shared Android icon
treatment. With no argument every flavor is rebuilt; name one to rewrite only
that flavor's files (aquarium: src/main/res, crabs: src/crabs/res, seahorse: src/seahorse/res,
planted: src/planted/res, clocks: src/clocks/res). The WF Clocks art is drawn
by scripts/gen-wf-clocks-art.py (a clock face on brass gears), not taken from one clock level.
"""
from __future__ import annotations

import argparse
import importlib.util
from pathlib import Path

from PIL import Image


ROOT = Path(__file__).resolve().parent.parent
RES = ROOT / "android/screensaver/src/main/res"
BANNER = RES / "drawable/tv_banner.png"
AQUARIUM_ART = ROOT / "android/app/art-src/aquarium-icon-2026-10-03/artwork-betta-lowered.png"
AQUARIUM_BAND_TOP = 0.5   # 0 = the top of the art, 1 = the bottom: where the 16:9 banner band sits
SEAHORSE_FRAME = ROOT / "android/screensaver/art-src/seahorse-grid-frame.png"
SEAHORSE_RES = ROOT / "android/screensaver/src/seahorse/res"
CLOCKS_FRAME = ROOT / "android/screensaver/art-src/wf-clocks-frame.png"
CLOCKS_ICON = ROOT / "android/screensaver/art-src/wf-clocks-icon.png"
CLOCKS_RES = ROOT / "android/screensaver/src/clocks/res"
PLANTED_FRAME = ROOT / "android/screensaver/art-src/planted-tank-frame.png"
PLANTED_RES = ROOT / "android/screensaver/src/planted/res"
DENSITIES = {"mdpi": 108, "hdpi": 162, "xhdpi": 216, "xxhdpi": 324, "xxxhdpi": 432}
LEGACY = {"mdpi": 48, "hdpi": 72, "xhdpi": 96, "xxhdpi": 144, "xxxhdpi": 192}
INNER = 72 / 108

spec = importlib.util.spec_from_file_location("add_wf_logo", ROOT / "scripts/add-wf-logo.py")
assert spec and spec.loader
badge = importlib.util.module_from_spec(spec)
spec.loader.exec_module(badge)
banner_spec = importlib.util.spec_from_file_location(
    "android_icons", ROOT / "scripts/gen-android-icons.py")
assert banner_spec and banner_spec.loader
android_icons = importlib.util.module_from_spec(banner_spec)
banner_spec.loader.exec_module(android_icons)


def write_icons(art: Image.Image, res: Path) -> None:
    margin = round(art.width * (1 - INNER) / 2)
    legacy_art = art.crop((margin, margin, art.width - margin, art.height - margin))
    for density, pixels in DENSITIES.items():
        target = res / f"mipmap-{density}"
        target.mkdir(parents=True, exist_ok=True)
        foreground = art.resize((pixels, pixels), Image.Resampling.LANCZOS).convert("RGBA")
        badge.add_logo(foreground, scale=.17, safe_circle=INNER).save(
            target / "ic_launcher_foreground.png", optimize=True)
    for density, pixels in LEGACY.items():
        target = res / f"mipmap-{density}"
        square = legacy_art.resize((pixels, pixels), Image.Resampling.LANCZOS)
        badge.add_logo(square, scale=.26, margin=.05).convert("RGB").save(
            target / "ic_launcher.png", optimize=True)
        badge.add_logo(square, scale=.24, margin=.05, circle=True).save(
            target / "ic_launcher_round.png", optimize=True)
    print(f"Wrote screensaver launcher icons under {res}")


def build_aquarium() -> None:
    # The approved Aquarium artwork (clownfish, tiger barb, betta; 2026-10-03, README beside it), the same source
    # as the older android/app Aquarium icon. The banner is a 16:9 band of it with the name "WF Aquarium".
    if not AQUARIUM_ART.exists():
        raise FileNotFoundError(f"{AQUARIUM_ART} is missing")
    art = Image.open(AQUARIUM_ART).convert("RGB")
    if art.width != art.height:
        raise ValueError(f"the Aquarium artwork must be square, got {art.size}")
    write_icons(art, RES)
    band = round(art.width * 9 / 16)
    top = round((art.height - band) * AQUARIUM_BAND_TOP)
    banner = android_icons.banner({
        "banner": AQUARIUM_ART,
        "banner_crop": (0, top, art.width, top + band),
        "name": "WF Aquarium",
    })
    banner.save(BANNER, optimize=True)
    print(f"Wrote {BANNER}")


def build_crabs() -> None:
    art = ROOT / "android/screensaver/art-src"
    res = ROOT / "android/screensaver/src/crabs/res"
    crab = Image.open(art / "crabs-icon.png").convert("RGB")
    banner = Image.open(art / "crabs-banner.png").convert("RGB")
    if crab.size != (216, 216) or banner.size != (640, 360):
        raise ValueError("Unexpected Crabs source art dimensions")
    # Keep the crab inside the adaptive mask and lift its legs clear of the badge.
    canvas = Image.new("RGB", (324, 324), crab.getpixel((0, 0)))
    canvas.paste(crab.resize((204, 204), Image.Resampling.LANCZOS), (60, 40))
    write_icons(canvas, res)
    # The clean banner already includes the title.
    target = res / "drawable/tv_banner.png"
    target.parent.mkdir(parents=True, exist_ok=True)
    badge.add_logo(banner, scale=.22, margin=.05).convert("RGB").save(target, optimize=True)
    print(f"Wrote {target}")


def build_choir() -> None:
    frame = ROOT / "android/screensaver/art-src/choir-frame.png"
    res = ROOT / "android/screensaver/src/choir/res"
    write_icons(Image.open(frame).convert("RGB").crop((0, 170, 320, 490)), res)
    banner = android_icons.banner({
        "banner": frame, "banner_crop": (0, 0, 960, 540), "name": "WF Crab Choir",
    })
    target = res / "drawable/tv_banner.png"
    target.parent.mkdir(parents=True, exist_ok=True)
    banner.save(target, optimize=True)


def build_crabtanks() -> None:
    frame = ROOT / "docs/diagnostics/2026-12-31-crab-tanks/mix.png"
    res = ROOT / "android/screensaver/src/crabtanks/res"
    write_icons(Image.open(frame).convert("RGB").crop((295, 95, 565, 365)), res)
    banner = android_icons.banner({
        "banner": frame, "banner_crop": (0, 0, 1280, 720), "name": "WF Crab Tanks",
    })
    target = res / "drawable/tv_banner.png"
    target.parent.mkdir(parents=True, exist_ok=True)
    banner.save(target, optimize=True)


def build_cathedral() -> None:
    frame = ROOT / "docs/howto/audio-reactive-screensavers/all.png"
    res = ROOT / "android/screensaver/src/cathedral/res"
    write_icons(Image.open(frame).convert("RGB").crop((400, 120, 880, 600)), res)
    banner = android_icons.banner({
        "banner": frame, "banner_crop": (0, 0, 1280, 720), "name": "WF Signal Cathedral",
    })
    target = res / "drawable/tv_banner.png"
    target.parent.mkdir(parents=True, exist_ok=True)
    banner.save(target, optimize=True)


def build_seahorse() -> None:
    frame = Image.open(SEAHORSE_FRAME).convert("RGB")
    if frame.size != (1280, 720):
        raise ValueError(f"unexpected Seahorse render size: {frame.size}")
    write_icons(frame.crop((475, 190, 655, 370)), SEAHORSE_RES)
    banner = android_icons.banner({
        "banner": SEAHORSE_FRAME,
        "banner_crop": (0, 0, 1280, 720),
        "name": "seahorse grid",
    })
    target = SEAHORSE_RES / "drawable/tv_banner.png"
    target.parent.mkdir(parents=True, exist_ok=True)
    banner.save(target, optimize=True)
    print(f"Wrote {target}")


def build_clocks() -> None:
    # The WF Clocks art is drawn, not rendered: scripts/gen-wf-clocks-art.py writes both files.
    icon, frame = CLOCKS_ICON, CLOCKS_FRAME
    for path, size in ((icon, (720, 720)), (frame, (1280, 720))):
        if not path.exists():
            raise FileNotFoundError(f"{path} is missing: run scripts/gen-wf-clocks-art.py")
        if Image.open(path).size != size:
            raise ValueError(f"unexpected size for {path}: {Image.open(path).size}")
    write_icons(Image.open(icon).convert("RGB"), CLOCKS_RES)
    banner = android_icons.banner({
        "banner": frame,
        "banner_crop": (0, 0, 1280, 720),
        "name": "WF Clocks",
    })
    target = CLOCKS_RES / "drawable/tv_banner.png"
    target.parent.mkdir(parents=True, exist_ok=True)
    banner.save(target, optimize=True)
    print(f"Wrote {target}")


def build_planted() -> None:
    frame = Image.open(PLANTED_FRAME).convert("RGB")
    if frame.size != (1280, 720):
        raise ValueError(f"unexpected Planted Tank frame size: {frame.size}")
    # A 360 x 360 square inside the tank on the planted section: no glass, stand, seed strip or FPS counter.
    write_icons(frame.crop((430, 200, 790, 560)), PLANTED_RES)
    banner = android_icons.banner({
        "banner": PLANTED_FRAME,
        "banner_crop": (0, 0, 1280, 720),
        "name": "Planted Tank",
    })
    target = PLANTED_RES / "drawable/tv_banner.png"
    target.parent.mkdir(parents=True, exist_ok=True)
    banner.save(target, optimize=True)
    print(f"Wrote {target}")


FLAVORS = {"aquarium": build_aquarium, "crabs": build_crabs, "choir": build_choir, "crabtanks": build_crabtanks, "cathedral": build_cathedral, "seahorse": build_seahorse, "clocks": build_clocks, "planted": build_planted}


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Build screensaver launcher icons and TV banners with the WF badge.")
    parser.add_argument("flavor", nargs="?", default="all", choices=["all", *FLAVORS],
                        help="flavor to rebuild (default: all); other flavors' files are left untouched")
    args = parser.parse_args()
    for name, build in FLAVORS.items():
        if args.flavor in ("all", name):
            build()


if __name__ == "__main__":
    main()
