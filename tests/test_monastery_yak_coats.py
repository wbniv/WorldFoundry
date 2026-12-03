"""Cloudgate Gompa's yak coats, the Discus way: one indexed sheet, a table per coat, banks shared with the prayer flags.

Plan docs/plans/2026-12-03-gompa-yak-coats.md. The regression guard is the cutout one: the Discus's indexed shader
replaced the texel's alpha with the table's opaque alpha, so an ALPHA_CUTOUT material lost its holes.
"""
from pathlib import Path
import re
import struct
import sys

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tests"))
sys.path.insert(0, str(ROOT / "wflevels/clock_common"))
import level_modules  # noqa: E402

yaktex, yak_coats, palettes = level_modules.load("monastery_village", "yaktex", "yak_coats", "palettes")
OAS = ROOT / "wfsource/source/oas/monasterysettings.oas"


@pytest.fixture(scope="module")
def master():
    return yak_coats.master()


def test_coat_names_are_the_settings_choices_in_order_with_black_first():
    line = next(l for l in OAS.read_text().splitlines() if "TYPEENTRYINT32(Yak coat," in l)
    choices = re.search(r',"([^"]*)",SHOW_AS', line).group(1).split("|")
    assert choices == yak_coats.NAMES and choices[0] == "Black"
    assert re.search(r"Yak coat,,0,(\d+),0,", line).group(1) == str(len(choices) - 1)
    assert f"kYakCoats = {len(choices)};" in (ROOT / "wfsource/source/game/monasterysettings.cc").read_text()


def test_indices_stay_in_bank_y_and_in_their_ranges(master):
    index, holes, coat_pal, fixed_pal = master
    assert index.shape == (yaktex.H, yaktex.W) and index[~holes].max() < yak_coats.BANK
    fur, fixed = yak_coats.regions()
    assert (index[fur & ~holes] < yak_coats.FIXED).all()
    assert (index[fixed & ~holes] >= yak_coats.FIXED).all()
    assert not ((index >= yak_coats.SPARE) & (index < yak_coats.FIXED)).any(), "48-95 are reserved for per-yak coats"
    assert coat_pal.shape == (yak_coats.N_COAT, 3) and fixed_pal.shape == (yak_coats.N_FIXED, 3)


def test_black_coat_is_the_sheet_as_painted(master):
    """The default must look as the level did before: the quantised sheet stays within a few levels of the painting."""
    painted = np.round(yaktex.array())
    keep = ~master[1]
    err = np.abs(yak_coats.coat_rgb("Black").astype(float) - painted)[keep]
    assert err.mean() < 2.0 and np.percentile(err, 99) < 16, (err.mean(), np.percentile(err, 99))


def test_holes_are_alpha_zero_exactly_where_the_painted_sheet_is_black(master):
    image = yak_coats.encoded_image()
    painted = np.round(yaktex.array())
    holes = (painted < 8).all(axis=2)
    assert holes.any() and ((image[..., 3] == 0) == holes).all()
    assert (image[holes] == 0).all()                              # the zero texel after the RGB555 cook: transparent
    solid = image[~holes]
    assert (solid[:, 3] == 255).all() and ((solid[:, 2] >> 3) != 0).all()   # blue 8: no index is the zero texel
    decoded = ((solid[:, 0].astype(int) >> 3) << 3) | (solid[:, 1] >> 3)
    assert (decoded == master[0][~holes]).all()
    x0, y0, x1, y1 = yaktex._box("skirt")
    outside = holes.copy()
    outside[y0 + int(yaktex.V_OPAQUE * (y1 - y0)):y1, x0:x1] = False
    assert not outside.any(), "holes only between the skirt's ragged tips"


def test_every_index_survives_the_rgb555_cook():
    discus = level_modules.load("aquarium", "discus_palettes")
    for i in range(256):
        r, g, b = yak_coats.encoded_index_rgb(i)
        assert ((r >> 3) << 3) | (g >> 3) == i and b >> 3
        assert yak_coats.encoded_index_rgb(i) == discus.encoded_index_rgb(i)


def test_coats_differ_only_in_the_fur(master):
    """No patchy markings (Will, 2026-12-03, on a piebald coat: "rather ugly"): a coat recolours the fur indices only."""
    tables = {name: np.frombuffer(yak_coats.bank(name), np.uint8).reshape(128, 3) for name in yak_coats.NAMES}
    F = yak_coats.FIXED
    for name, t in tables.items():
        assert (t[F:] == tables["Black"][F:]).all(), f"{name}: horn, hoof, blanket and eyes are the same in every coat"
    S = yak_coats.SPARE
    for name, t in tables.items():
        assert (t[S:F] == t[:S]).all(), f"{name}: the spare range repeats the coat"
    assert len({t[:S].tobytes() for t in tables.values()}) == len(tables)
    assert "Piebald" not in yak_coats.NAMES
    luma = lambda t: (t.astype(float) @ yak_coats.LUMA).mean()
    assert luma(tables["White"][:F]) > luma(tables["Honey"][:F]) > luma(tables["Brown"][:F]) > luma(tables["Black"][:F])
    grey = tables["Grey"][:F].astype(float)
    assert (grey.max(1) - grey.min(1)).mean() < 12, "Grey reads grey"


def test_dplt_tables_are_coats_by_flag_sets_with_disjoint_banks():
    entries = palettes.tables()
    flags = palettes.flag_banks()
    assert len(entries) == len(yak_coats.NAMES) * len(flags)
    for c, (coat, ybank) in enumerate(yak_coats.banks()):
        for f, (_, fbank) in enumerate(flags):
            name, table = entries[c * len(flags) + f]
            assert name.startswith(coat + "/") and len(table) == 768
            assert table[:384] == ybank and table[384:] == fbank
    data = palettes.dplt(entries)
    assert data[:4] == b"DPLT" and struct.unpack_from("<HH", data, 4) == (1, len(entries))
    assert len(data) == 8 + 768 * len(entries)


def test_indexed_shader_keeps_the_index_texels_alpha_for_cutout():
    """Regression guard: with the table's opaque alpha, Yak-fur-cut drew its holes as black fringes."""
    src = (ROOT / "wfsource/source/gfx/glpipeline/backend_modern.cc").read_text()
    lookup = re.search(r'"\s*texel = (.*texelFetch\(u_index_palette[^\n]*)\\n"', src).group(1)
    assert lookup.endswith("index_texel.a);"), lookup
    order = [src.index(s) for s in ("texelFetch(u_index_palette", "u_alpha_cutout != 0 &&")]
    assert order == sorted(order), "the lookup runs before the cutout test"


def test_cooked_level_carries_the_table_and_the_setting():
    level = (ROOT / "wflevels/monastery_village-standalone.iff").read_bytes()
    assert b"IPLT" in level[2048:4096]
    pos = level.index(b"DPLT", 4096)
    version, count = struct.unpack_from("<HH", level, pos + 4)
    assert version == 1 and count % len(yak_coats.NAMES) == 0 and count // len(yak_coats.NAMES) >= 1
    assert b"Yak coat" in level and b"Honey" in level and b"Piebald" not in level
    assert b"yak-index.png" in level or b"yak-index" in level
