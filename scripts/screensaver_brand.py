"""Check launcher resources in the source tree and in an AAPT2-optimized APK."""

from __future__ import annotations

import io
import os
from pathlib import Path
import re
import runpy
import shutil
import subprocess
from zipfile import ZipFile

from PIL import Image, ImageChops

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "android/screensaver/src"
ICONS = runpy.run_path(str(ROOT / "scripts/gen-screensaver-android-icons.py"))
REFERENCES = {
    "icon": "mipmap/ic_launcher",
    "roundIcon": "mipmap/ic_launcher_round",
    "banner": "drawable/tv_banner",
}
FOREGROUND = "mipmap/ic_launcher_foreground"


def images():
    yield "drawable/tv_banner", "", (640, 360), dict(scale=0.22)
    for density, size in ICONS["LEGACY"].items():
        yield "mipmap/ic_launcher", density, (size, size), dict(scale=0.26)
        yield (
            "mipmap/ic_launcher_round",
            density,
            (size, size),
            dict(scale=0.24, safe_circle=1.0),
        )
    for density, size in ICONS["DENSITIES"].items():
        yield FOREGROUND, density, (size, size), dict(scale=0.17, safe_circle=72 / 108)


def check_badge(image, label, size, params):
    if image.size != size:
        raise ValueError(f"{label}: expected {size}, got {image.size}")
    # Use the circular placement without masking the blank canvas. Its only
    # opaque pixels should be the approved rectangular panel.
    expected = ICONS["badge"].add_logo(Image.new("RGBA", size), **params)
    box = expected.getbbox()
    if not box or box[0] < size[0] // 2 or box[1] < size[1] // 2:
        raise ValueError(f"{label}: expected a lower-right WF badge")
    actual = image.convert("RGBA").crop(box)
    diff = ImageChops.difference(actual, expected.crop(box))
    if any(
        channel.histogram()[0] < 0.99 * actual.width * actual.height
        for channel in diff.split()
    ):
        raise ValueError(f"{label}: missing or incorrect lower-right WF badge")


def source_images(flavor):
    base = SRC / ("main" if flavor == "aquarium" else flavor) / "res"
    for key, density, size, params in images():
        kind, name = key.split("/")
        path = base / (f"{kind}-{density}" if density else kind) / f"{name}.png"
        with Image.open(path) as source:
            check_badge(source, path, size, params)
            yield key, density, source.convert("RGBA")


def aapt2():
    if tool := shutil.which("aapt2"):
        return tool
    for home in (
        os.getenv("ANDROID_HOME"),
        os.getenv("ANDROID_SDK_ROOT"),
        Path.home() / "Android/Sdk",
        "/usr/lib/android-sdk",
    ):
        if home:
            tools = sorted((Path(home) / "build-tools").glob("*/aapt2"))
            if tools:
                return str(tools[-1])
    raise ValueError("Set ANDROID_HOME to an Android SDK with build-tools/aapt2")


def verify_launcher(apk, flavor):
    """Resolve compiled IDs and resource paths, which shrinkers may rename."""
    tool = aapt2()

    def dump(kind, *args):
        return subprocess.check_output([tool, "dump", kind, str(apk), *args], text=True)

    ids, files = {}, {}
    key = None
    for line in dump("resources").splitlines():
        if resource := re.match(r"\s*resource (0x\w+) (\S+)", line):
            identifier, key = resource.groups()
            ids[key] = identifier
        elif key and (entry := re.match(r"\s*\(([^)]*)\) \(file\) (\S+)", line)):
            density, path = entry.groups()
            files[key, density] = path

    def member(key, config):
        if (key, config) not in files:
            raise ValueError(f"{apk}: missing {key} ({config or 'default'})")
        return files[key, config]

    manifest = dump("xmltree", "--file", "AndroidManifest.xml")
    application = re.search(r"E: application [^\n]*((?:\n\s*A:[^\n]*)+)", manifest)
    if not application:
        raise ValueError(f"{apk}: missing application attributes")
    for attr, key in REFERENCES.items():
        refs = re.findall(rf"android:{attr}\(\w+\)=@(0x\w+)", manifest)
        if (
            not refs
            or any(ref != ids.get(key) for ref in refs)
            or f"android:{attr}(" not in application.group(1)
        ):
            raise ValueError(f"{apk}: expected android:{attr}=@{key}")

    for key in (REFERENCES["icon"], REFERENCES["roundIcon"]):
        xml = dump("xmltree", "--file", member(key, "anydpi-v26"))
        foreground = re.search(
            r"E: foreground [^\n]*\n\s*A: .*:drawable\(\w+\)=@(0x\w+)", xml
        )
        if not foreground or foreground.group(1) != ids.get(FOREGROUND):
            raise ValueError(f"{apk}: {key} must use @{FOREGROUND}")

    with ZipFile(apk) as archive:
        for key, density, source in source_images(flavor):
            path = member(key, density)
            with Image.open(io.BytesIO(archive.read(path))) as packaged:
                # PNG crunching can discard RGB underneath transparent pixels.
                actual = packaged.convert("RGBA").convert("RGBa")
                if (
                    actual.size != source.size
                    or actual.tobytes() != source.convert("RGBa").tobytes()
                ):
                    raise ValueError(
                        f"{apk}: {key} {density} differs from branded {flavor} art"
                    )
