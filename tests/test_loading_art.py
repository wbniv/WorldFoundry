"""Per-level loading artwork for the Clocks and Aquarium packages (HOWTO "Loading screens").

Every `loading/<level-id>.jpg` that build.gradle.kts's `clocksLoadingArt` packages must come from a
tracked PNG that decodes at the size the overlay was laid out for, and belong to a level in the
roster; a level with no pair must keep the neutral screen. scripts/check-screensaver-apk-assets.py
re-encodes the PNG originals to verify the JPEGs in a built APK.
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
# Checked source sizes for every roster title screen. The view fits each full
# image under its title and progress panel without cropping it.
EXPECTED_SIZE = {
    "minute_machine": (1280, 720), "tide_harbour": (1280, 720),
    "train_loops": (1672, 941), "bamboo_tipper_pond": (1672, 941),
    "triple_axis_tourbillon": (1672, 941), "cuckoo_village": (1672, 941),
    "moon_lantern": (1672, 941), "metronome_forest": (1752, 897),
    "lighthouse": (1536, 1024), "anamorphic_shards": (1280, 720),
    "hour_tree": (1672, 941), "corolla_gauge": (1280, 720),
    "dutch_cuckoo_village": (1672, 941), "mirror_haze": (1536, 1024),
    "globe_sun_ring": (1672, 941), "lava_lamp": (1672, 941),
    "lantern_bridge": (1280, 720), "iceland_cuckoo_village": (1280, 720),
    "mondriaan_cuckoo_village": (1280, 720),
    "shackleton_shift_cuckoo_village": (1672, 941),
    "bruegel_winter": (1280, 720),
    "faery_garden": (1280, 720),
    "gnome_cuckoo_village": (1672, 941),
    "walden_ducks": (1280, 720),
    "walden_pond": (1672, 941),
    "mexican_cuckoo_village": (1672, 941),
    "midnight_painters": (1672, 941),
}
GOMPA = ("assets/gompa-loading.jpg", "docs/plans/2026-12-02-himalayan-monastery-cuckoo-village/bridge-view.png")


def roster_ids():
    return [line.split("|", 1)[0].split(None, 1)[1].strip().removesuffix("-standalone.iff")
            for raw in ROSTER.read_text().splitlines() if (line := raw.strip()).startswith("level ")]


def per_level_art():
    return {member.removeprefix("assets/loading/").removesuffix(".jpg"): source
            for member, source in check.loading_art("clocks").items() if member.startswith("assets/loading/")}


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
    assert GOMPA in check.loading_art("clocks").items()


def test_every_packaged_loading_image_is_listed_in_the_apk_check():
    assert {f"assets/loading/{level}.jpg" for level in per_level_art()} <= set(check.ASSETS["clocks"])


@pytest.mark.parametrize("level", sorted(per_level_art()))
def test_loading_art_decodes_at_its_size_and_belongs_to_the_roster(level):
    assert level in roster_ids(), f"loading/{level}.jpg names no level in {ROSTER.name}"
    source = ROOT / per_level_art()[level]
    assert source.is_file(), f"{source} is not in the tree"
    assert level in EXPECTED_SIZE, f"check {level}'s art under the panel and record its size"
    assert decode_png(source.read_bytes()) == EXPECTED_SIZE[level]


def test_every_clock_level_has_its_own_loading_art():
    art = per_level_art()
    assert set(art) == set(roster_ids()) - {"monastery_village"}
    assert set(art) == set(EXPECTED_SIZE)
    source = VIEW.read_text()
    assert 'prayerFlags ? "gompa-loading" : "loading/" + levelId' in source
    assert 'name + context.getString(R.string.loading_art_suffix)' in source
    for flavor, suffix in (("main", "png"), ("clocks", "jpg"), ("aquarium", "jpg"), ("crabs", "jpg")):
        resource = ROOT / f"android/screensaver/src/{flavor}/res/values/loading.xml"
        assert f'>.{suffix}</string>' in resource.read_text()
    assert re.search(r"catch \(java\.io\.FileNotFoundException missing\) \{[^}]*\}\s*artwork = image;", source)
    assert "if (artwork != null) canvas.drawBitmap(artwork" in source


def test_decode_png_rejects_a_damaged_file():
    data = bytearray((ROOT / per_level_art()["iceland_cuckoo_village"]).read_bytes())
    data[60] ^= 0xFF
    with pytest.raises(AssertionError):
        decode_png(bytes(data))


INDICATOR = ROOT / "android/screensaver/src/main/java/org/worldfoundry/screensaver/LoadingIndicator.java"
MOCK = ROOT / "docs/plans/2026-12-02-icelandic-cuckoo-village/build_loading_mock.py"


def indicator_styles():
    return dict(re.findall(r'styles\.put\("([^"]+)", Style\.(\w+)\);', INDICATOR.read_text()))


AQUARIUM_ROSTER = ROOT / "wflevels/aquarium-menu.manifest"


def aquarium_art():
    return {member.removeprefix("assets/loading/").removesuffix(".jpg"): source
            for member, source in check.loading_art("aquarium").items()}


def test_every_aquarium_tank_has_a_title_screen_the_apk_check_verifies():
    tanks = [line.split("|", 1)[0].split(None, 1)[1].strip().removesuffix("-standalone.iff")
             for raw in AQUARIUM_ROSTER.read_text().splitlines() if (line := raw.strip()).startswith("level ")]
    assert sorted(aquarium_art()) == sorted(tanks)
    assert set(check.loading_art("aquarium")) <= set(check.ASSETS["aquarium"])


@pytest.mark.parametrize("tank", sorted(aquarium_art()))
def test_aquarium_title_art_decodes(tank):
    assert aquarium_art()[tank] == f"docs/plans/2026-12-17-aquarium-title-concept-art/art/{tank}.png"
    assert decode_png((ROOT / aquarium_art()[tank]).read_bytes()) == (1280, 720)


@pytest.mark.parametrize("level", ["minute_machine", "tide_harbour", "anamorphic_shards",
                                   "corolla_gauge", "lantern_bridge"])
def test_clock_title_is_concept_art_not_an_engine_capture(level):
    assert per_level_art()[level] == f"docs/plans/2026-12-17-aquarium-title-concept-art/art/{level}.png"


def test_standalone_crabs_shares_the_aquarium_painting():
    member = "assets/loading/crabs.jpg"
    assert check.ASSETS["crabs"][member] == check.ASSETS["aquarium"][member]


def test_title_hold_times():
    res = ROOT / "android/screensaver/src"
    def hold(flavor):
        text = (res / flavor / "res/values/loading.xml").read_text()
        return int(re.search(r'name="loading_title_min_ms">(\d+)<', text).group(1))
    assert (hold("aquarium"), hold("clocks"), hold("crabs"), hold("main")) == (2000, 2000, 2000, 0)


def test_indicator_styles_are_keyed_by_level():
    # Yule Lads' Cove draws the lava crack with a halo, Gompa keeps its flags, every other level the Night halo.
    styles = indicator_styles()
    assert styles == {"monastery_village": "PRAYER_FLAGS", "iceland_cuckoo_village": "LAVA_HALO"}
    assert set(styles) <= set(roster_ids())
    text = INDICATOR.read_text()
    assert "return style == null ? Style.LAVA_HALO : style;" in text
    # A screensaver shows no loading screen: the player asks, and the app is the only place it is drawn.
    assert "static boolean shownIn(boolean screensaver) {\n        return !screensaver;" in text
    player = (ROOT / "android/screensaver/src/main/java/org/worldfoundry/screensaver/TankPlayer.java").read_text()
    assert "LoadingIndicator.shownIn(screensaver || view.getContext() instanceof android.service.dreams.DreamService)" in player
    preview = (ROOT / "android/screensaver/src/main/java/org/worldfoundry/screensaver/ScreensaverPreviewActivity.java").read_text()
    assert "player.setScreensaver(true);" in preview      # the preview is the Dream's content on demand


def test_view_draws_each_style_and_no_bar_for_the_lava_level():
    source = VIEW.read_text()
    assert "indicator = LoadingIndicator.forLevel(levelId);" in source
    bar = source.index("if (indicator == LoadingIndicator.Style.BAR) {")
    lava = source.index("if (indicator == LoadingIndicator.Style.LAVA_HALO) {")
    flags = source.index("path.quadTo((startX + endX) / 2, cordY + 17 * unit, endX, cordY);")
    assert bar < lava < flags, "bar and lava return before Gompa's flags are drawn"
    # The generic bar is unchanged and only drawn in the BAR branch; the lava branch returns at once.
    assert source.count("canvas.drawRect(startX, cordY, startX + (endX - startX) * progressState.filled(), cordY + 5 * unit, paint);") == 1
    assert source[lava:flags].count("drawLavaHalo(canvas, startX, endX, cordY + 2.5f * unit, unit);\n            return;") == 1
    assert "setShadowLayer" not in source


def test_mock_renders_the_lava_halo_without_a_bar():
    pytest.importorskip("numpy")
    spec = importlib.util.spec_from_file_location("lava_mock", MOCK)
    mock = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mock)
    frame = mock.render(progress=.5, t=1.2)
    assert frame.size == (1920, 1080)
    art = mock.Image.open(mock.ART)
    _, _, _, _, unit, cord_y, start_x, end_x = mock.layout(1920, 1080, art)
    y = round(cord_y + 2.5 * unit)
    r, g, b = frame.getpixel((round(start_x + (end_x - start_x) * .25), y))
    assert r > 180 and r > b + 100, "the lit crack is lava-coloured"
    tan = (226, 205, 164)
    row = [frame.getpixel((x, round(cord_y + 1))) for x in range(round(start_x), round(end_x), 8)]
    assert tan not in row, "no generic bar"


def test_loading_encoder_preserves_dimensions_and_full_chroma(tmp_path):
    from PIL import Image, JpegImagePlugin

    source = ROOT / GOMPA[1]
    assets = tmp_path / "assets"
    assets.mkdir()
    (assets / "gompa-loading.png").write_bytes(b"stale")
    target = "gompa-loading.jpg"
    check.screensaver_loading_art.generate(assets, [str(source), target])
    assert list(assets.iterdir()) == [assets / target]
    with Image.open(assets / target) as encoded, Image.open(source) as original:
        encoded.load()
        assert encoded.format == "JPEG"
        assert encoded.size == original.size
        assert JpegImagePlugin.get_sampling(encoded) == 0
        assert encoded.quantization[0][:8] == [3, 2, 2, 3, 5, 8, 10, 12]
    with pytest.raises(ValueError, match="duplicate"):
        check.screensaver_loading_art.generate(assets, [str(source), target] * 2)


def test_loading_art_accepts_only_opaque_alpha(tmp_path):
    from PIL import Image

    source = tmp_path / "painting.png"
    image = Image.new("RGBA", (8, 8), (12, 34, 56, 255))
    image.save(source)
    opaque = check.screensaver_loading_art.encode(source)
    image.convert("RGB").save(source)
    assert check.screensaver_loading_art.encode(source) == opaque
    image.putpixel((0, 0), (12, 34, 56, 254))
    image.save(source)
    with pytest.raises(ValueError, match="opaque"):
        check.screensaver_loading_art.encode(source)
