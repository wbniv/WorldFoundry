"""Per-level loading artwork for the Clocks package (HOWTO "Loading screens").

Every `loading/<level-id>.png` that build.gradle.kts's `clocksLoadingArt` packages must come from a
tracked PNG that decodes at the size the overlay was laid out for, and belong to a level in the
roster; a level with no pair must keep the neutral screen. scripts/check-screensaver-apk-assets.py
compares the same pairs byte for byte against a built APK.
"""
import importlib.util
from pathlib import Path
import re
import struct
import zlib

import pytest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("apk_assets", ROOT / "scripts/check-screensaver-apk-assets.py")
check = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check)

VIEW = ROOT / "android/screensaver/src/main/java/org/worldfoundry/screensaver/GompaLoadingView.java"
ROSTER = ROOT / "wflevels/clocks-menu.manifest"
# The size each level's art was checked at under the title and progress panel (its plan's
# "Loading screen" section). Adding a level's art means adding it here after that check.
EXPECTED_SIZE = {"iceland_cuckoo_village": (1280, 720)}
GOMPA = ("assets/gompa-loading.png", "docs/plans/2026-12-02-himalayan-monastery-cuckoo-village/bridge-view.png")


def roster_ids():
    return [line.split("|", 1)[0].split(None, 1)[1].strip().removesuffix("-standalone.iff")
            for raw in ROSTER.read_text().splitlines() if (line := raw.strip()).startswith("level ")]


def per_level_art():
    return {member.removeprefix("assets/loading/").removesuffix(".png"): source
            for member, source in check.clocks_loading_art().items() if member.startswith("assets/loading/")}


def decode_png(data: bytes) -> tuple[int, int]:
    """Decode the whole PNG (chunk CRCs, IDAT inflate, scanline filters) and return its size."""
    assert data[:8] == b"\x89PNG\r\n\x1a\n", "not a PNG signature"
    pos, chunks = 8, []
    while pos < len(data):
        length, kind = struct.unpack_from(">I4s", data, pos)
        body = data[pos + 8:pos + 8 + length]
        (crc,) = struct.unpack_from(">I", data, pos + 8 + length)
        assert zlib.crc32(kind + body) == crc, f"bad CRC in {kind!r}"
        chunks.append((kind, body))
        pos += 12 + length
    assert chunks[0][0] == b"IHDR" and chunks[-1][0] == b"IEND"
    width, height, depth, colour, _, _, interlace = struct.unpack(">IIBBBBB", chunks[0][1])
    channels = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}[colour]
    assert depth == 8 and interlace == 0, "the check covers 8-bit non-interlaced art"
    raw = zlib.decompress(b"".join(body for kind, body in chunks if kind == b"IDAT"))
    stride = width * channels
    assert len(raw) == height * (stride + 1), "pixel data does not match IHDR"
    assert all(raw[row * (stride + 1)] <= 4 for row in range(height)), "unknown scanline filter"
    return width, height


def test_gompa_pair_is_unchanged():
    assert GOMPA in check.clocks_loading_art().items()


def test_every_packaged_loading_image_is_listed_in_the_apk_check():
    assert {f"assets/loading/{level}.png" for level in per_level_art()} <= set(check.ASSETS["clocks"])


@pytest.mark.parametrize("level", sorted(per_level_art()))
def test_loading_art_decodes_at_its_size_and_belongs_to_the_roster(level):
    assert level in roster_ids(), f"loading/{level}.png names no level in {ROSTER.name}"
    source = ROOT / per_level_art()[level]
    assert source.is_file(), f"{source} is not in the tree"
    assert level in EXPECTED_SIZE, f"check {level}'s art under the panel and record its size"
    assert decode_png(source.read_bytes()) == EXPECTED_SIZE[level]


def test_yule_lads_cove_has_art_and_other_levels_keep_the_neutral_screen():
    art = per_level_art()
    assert "iceland_cuckoo_village" in art
    without = [level for level in roster_ids() if level not in art and level != "monastery_village"]
    assert "minute_machine" in without
    # A level without its asset reaches the FileNotFoundException branch, leaving artwork null:
    # the view then draws the plain background, panel and bar, not another level's picture.
    source = VIEW.read_text()
    assert 'context.getAssets().open(prayerFlags ? "gompa-loading.png" : "loading/" + levelId + ".png")' in source
    assert re.search(r"catch \(java\.io\.FileNotFoundException missing\) \{[^}]*\}\s*artwork = image;", source)
    assert "if (artwork != null) canvas.drawBitmap(artwork" in source


def test_decode_png_rejects_a_damaged_file():
    data = bytearray((ROOT / per_level_art()["iceland_cuckoo_village"]).read_bytes())
    data[60] ^= 0xFF
    with pytest.raises(AssertionError):
        decode_png(bytes(data))
