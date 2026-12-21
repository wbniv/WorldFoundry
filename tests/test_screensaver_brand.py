"""Regression checks for standalone screensaver launcher art."""

import re
import runpy
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import screensaver_brand as brand  # noqa: E402

ANDROID = "{http://schemas.android.com/apk/res/android}"
FLAVORS = brand.ICONS["FLAVORS"]


def test_new_release_flavors_have_a_generator_and_an_apk_check():
    gradle = (brand.SRC.parent / "build.gradle.kts").read_text()
    flavors = set(re.findall(r'create\("(\w+)"\)\s*\{', gradle))
    # Pre-existing single-density Advent resources and internal engine spikes.
    flavors -= {"advent", "tidespike", "lavaspike"}
    assert flavors == set(FLAVORS)
    assets = runpy.run_path(str(ROOT / "scripts/check-screensaver-apk-assets.py"))[
        "ASSETS"
    ]
    assert flavors <= assets.keys()


@pytest.mark.parametrize("flavor", FLAVORS)
def test_launcher_references_and_badges(flavor):
    app = ET.parse(brand.SRC / flavor / "AndroidManifest.xml").find("application")
    for attr, reference in brand.REFERENCES.items():
        assert app.get(ANDROID + attr) == "@" + reference
    assert len(list(brand.source_images(flavor))) == 16


@pytest.mark.parametrize("key,density,size,params", brand.images())
def test_unbadged_or_erased_resource_is_rejected(key, density, size, params):
    plain = Image.new("RGB", size, "navy")
    with pytest.raises(ValueError, match="WF badge"):
        brand.check_badge(plain, key, size, params)


def test_crabs_generated_resources_match_clean_art(tmp_path, monkeypatch):
    art = tmp_path / "android/screensaver/art-src"
    art.parent.mkdir(parents=True)
    art.symlink_to(brand.SRC.parent / "art-src", target_is_directory=True)
    build = FLAVORS["crabs"]
    monkeypatch.setitem(build.__globals__, "ROOT", tmp_path)
    build()
    for file in (brand.SRC / "crabs/res").rglob("*.png"):
        generated = tmp_path / file.relative_to(ROOT)
        with Image.open(generated) as expected, Image.open(file) as actual:
            assert expected.tobytes() == actual.tobytes(), file


def test_apk_cannot_point_to_unbadged_drawable_even_with_branded_mipmaps(monkeypatch):
    # The original Crabs APK also shipped the unused default Aquarium launcher.
    def dump(args, **kwargs):
        if "resources" in args:
            return "resource 0x7f040000 mipmap/ic_launcher\nresource 0x7f020002 drawable/crab_icon"
        return "E: application (line=18)\n  A: android:icon(0x01010002)=@0x7f020002"

    monkeypatch.setattr(brand, "aapt2", lambda: "aapt2")
    monkeypatch.setattr(brand.subprocess, "check_output", dump)
    with pytest.raises(ValueError, match="expected android:icon=@mipmap/ic_launcher"):
        brand.verify_launcher("crabs.apk", "crabs")
