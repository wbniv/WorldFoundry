"""IcelandVillageSettings: Yule Lads' Cove's settings type, its registration, the level's holder and the phone asset.

Plan docs/plans/2026-12-02-icelandic-cuckoo-village.md, "Settings" and build step 5; recipe docs/level-building.md,
"Adding a settings object to a level". That every field changes the running scene is tests/verify_iceland_cuckoo_
village_forth.py (the director in the real VM, each setting and no holder at all) and the plan's captures.

    scripts/in-linux-container.sh python3 -m pytest -q tests/test_iceland_cuckoo_village_settings.py
"""
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tests"))
import level_modules  # noqa: E402

OAS = ROOT / "wfsource/source/oas"
GAME = ROOT / "wfsource/source/game"
LEVEL = ROOT / "wflevels/iceland_cuckoo_village"
ASSET = ROOT / "android/screensaver/src/clocks/assets/iceland-cuckoo-village-settings.json"
CATALOG = ROOT / "wftools/wf_attr_edit/target/release/catalog"
OAS2OAD = ROOT / "wftools/oas2oad-rs/target/debug/oas2oad"
PREP = ROOT / "wftools/prep/prep"
TYPE = "IcelandVillageSettings"


def test_smoke_visibility_tracks_each_house_count_and_toggle():
    layout, timeline = level_modules.load('iceland_cuckoo_village', 'layout', 'timeline')
    for count in range(layout.MAX_HOUSES + 1):
        for smoke in (0, 1):
            _, cells = timeline.frame(10, 8, 4, houses=count, smoke=smoke)
            for i in layout.SMOKES:
                assert cells[layout.HOUSE_CELL0 + i] == (i < count)
                assert cells[layout.SMOKE_CELL0 + i] == (i < count and bool(smoke))

# label: (min, max, default). No Sound until the level has audio; no seasonal mode for the lads or the puffin.
FIELDS = {"Window lights": (0, 1, 1), "Camera motion": (0, 1, 0), "Houses": (0, 24, 13), "Seasonal events": (0, 1, 1),
          "Numerals": (0, 2, 0), **{key: (0, 1, 1) for key in (
              "Chimney smoke", "Surf foam", "Waterfall streaks", "Grass", "Shore puffins", "Sky",
              "Clockwork show", "Sea motion", "Boat motion")}}
FIELDS["Sky detail"] = (0, 1, 1)
FIELDS["Time of day"] = (0, 4, 0)
# field ids are appended, never moved: saved values and the director read them by these numbers
IDS = {"Window lights": 129, "Camera motion": 130, "Houses": 131, "Seasonal events": 132, "Numerals": 133}


def catalog():
    if not CATALOG.exists():
        pytest.skip("build the catalog tool first: cargo build --release --manifest-path "
                    "wftools/wf_attr_edit/Cargo.toml --bin catalog")
    out = subprocess.run([str(CATALOG), str(OAS / "icelandvillagesettings.oad")], check=True, capture_output=True,
                         text=True).stdout
    return json.loads(out)


def test_the_fields_have_the_plan_ranges_and_defaults_and_are_live():
    fields = {f["key"]: f for f in catalog()["fields"]}
    for label, (low, high, default) in FIELDS.items():
        f = fields[label]
        assert (f["min"], f["max"], f["default"]) == (low, high, default), label
        assert f["live"], label
    assert "Show framerate" in fields, "the holder ends with @include global_settings.inc"
    assert {label: fields[label]["index"] for label in IDS} == IDS, "a field moved: append new fields after the last"
    assert "Sound" not in fields, "no Sound control until the level has audio (plan build step 5)"


def test_seasonal_events_describes_the_window_shoe():
    line = next(l for l in (OAS / "icelandvillagesettings.oas").read_text().splitlines() if "Seasonal events" in l)
    assert "window shoe" in line and "December 11" in line and "December 24" in line


def test_help_and_names_have_no_commas_or_apostrophes_the_preprocessor_would_split_on():
    """prep splits macro arguments on commas, and an apostrophe opens a character literal that swallows the next
    comma (found 2026-12-10: "Yule Lads' Cove,1" came out as the sheet's whole name)."""
    for line in (OAS / "icelandvillagesettings.oas").read_text().splitlines():
        m = re.search(r',"([^"]*)"\)$', line)
        if m:
            assert "," not in m.group(1), m.group(1)
        if line.strip().startswith(("TYPEENTRY", "PROPERTY_SHEET_HEADER", "TYPEHEADER")):
            assert "'" not in line, line


def test_the_type_is_registered_once_and_appended_after_advent_settings():
    """objects.mac appends, never inserts: the position is the type id compiled into every level."""
    mac = re.findall(r"^\s*OBJECTENTRY\((\w+),", (OAS / "objects.mac").read_text(), re.M)
    assert mac.count(TYPE) == 1 and mac.index(TYPE) == mac.index("AdventSettings") + 1
    for path, pattern in (("objects.h", r"^\s*(\w+)_KIND,"), ("objects.e", r"^\s*(\w+)_KIND,"),
                          ("objects.names", r'^\s*"(\w+)",'), ("objects.col", r"//\s*(\w+)\s*$")):
        found = re.findall(pattern, (OAS / path).read_text(), re.M)
        assert found.index(TYPE) == found.index("AdventSettings") + 1, path
    lc = (OAS / "objects.lc").read_text().split()
    assert lc.index("icelandvillagesettings") == lc.index("adventsettings") + 1
    assert '#include "icelandvillagesettings.hp"' in (OAS / "objects.inc").read_text()
    objects_c = (OAS / "objects.c").read_text()
    assert objects_c.count(f"case Actor::{TYPE}_KIND:") == 2
    assert objects_c.count(f"Oad{TYPE}(startData)") == 2


def test_the_actor_class_is_a_trivial_settings_holder():
    source = (GAME / "icelandvillagesettings.cc").read_text()
    assert f"Actor* Oad{TYPE}(const SObjectStartupData* startupData);" in (GAME / "icelandvillagesettings.hp").read_text()
    assert f"bool {TYPE}::CanRender() const {{ return false; }}" in source
    assert f"bool {TYPE}::CanUpdate() const {{ return false; }}" in source


def test_the_oad_is_what_the_tool_makes_from_the_oas():
    if not (OAS2OAD.exists() and PREP.exists()):
        pytest.skip("build oas2oad (cargo build --manifest-path wftools/oas2oad-rs/Cargo.toml) and prep first")
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / "icelandvillagesettings.oad"
        subprocess.run([str(OAS2OAD), f"--prep={PREP}", f"--types={OAS / 'types3ds.s'}", f"--objects-lc={OAS / 'objects.lc'}",
                        "-o", str(out), str(OAS / "icelandvillagesettings.oas")], check=True, capture_output=True, cwd=str(OAS))
        assert out.read_bytes() == (OAS / "icelandvillagesettings.oad").read_bytes(), "regenerate it with oas2oad"


def test_the_level_holds_one_and_the_director_reads_it_with_property_fetch():
    data = json.loads((LEVEL / "actor-map.json").read_text())
    assert data["indices"][TYPE] > 0
    import verify_iceland_cuckoo_village_forth as v           # the VM test's field table matches the export
    assert {k: data["fields"][k] for k in v.FIELDS} == v.FIELDS
    lev = (LEVEL / "iceland_cuckoo_village.lev").read_text()
    who = data["indices"][TYPE]
    for word, label, default in level_modules.load("iceland_cuckoo_village", "layout").SETTINGS:
        assert f": ic-{word} {who} {data['fields'][label]} property@ if else drop {default} then ;" in lev, word


def test_the_phone_asset_describes_the_holder():
    doc = json.loads(ASSET.read_text())
    owner = doc["objects"][0]
    assert doc["schema"] == 2 and owner["type"] == TYPE
    assert owner["owner"] == json.loads((LEVEL / "actor-map.json").read_text())["indices"][TYPE]
    assert set(FIELDS) <= {s["key"] for s in owner["settings"]}


def test_numerals_offers_runes_roman_and_arabic_with_runes_first():
    """Will, 2026-12-11: "icelandic runes vs. roman vs. arabic numbers (default runes)". The radio buttons' order is the
    value the director reads (numerals.STYLES)."""
    line = next(l for l in (OAS / "icelandvillagesettings.oas").read_text().splitlines() if "(Numerals," in l)
    assert '"Runes|Roman|Arabic",SHOW_AS_RADIOBUTTONS|SHOW_AS_LIVE' in line
    numerals = level_modules.load("iceland_cuckoo_village", "numerals")
    assert numerals.STYLES == ("runes", "roman", "arabic") and numerals.DEFAULT == 0
    owner = json.loads(ASSET.read_text())["objects"][0]
    field = next(f for f in owner["settings"] if f["key"] == "Numerals")
    assert field["type"] == "choice" and field["value"] == "0"
    assert [o["label"] for o in field["options"]] == ["Runes", "Roman", "Arabic"]


def test_each_numerals_style_labels_the_24_hours_in_the_same_places():
    """Every style: two rings of twelve, position i is hour i before noon and i + 12 after; runes are the Kylver row
    with hour n the n-th rune and 00 the 24th; Roman has XXIV for 00; nothing repeats within a style."""
    N = level_modules.load("iceland_cuckoo_village", "numerals")
    assert N.ring("arabic", False) == [f"{h:02d}" for h in range(12)]
    assert N.ring("arabic", True) == [f"{h:02d}" for h in range(12, 24)]
    assert N.ring("roman", False) == "XXIV I II III IV V VI VII VIII IX X XI".split()
    assert N.ring("roman", True) == "XII XIII XIV XV XVI XVII XVIII XIX XX XXI XXII XXIII".split()
    assert "".join(N.ring("runes", False) + N.ring("runes", True)) == "ᛟᚠᚢᚦᚨᚱᚲᚷᚹᚺᚾᛁᛃᛇᛈᛉᛊᛏᛒᛖᛗᛚᛜᛞ"
    for style in N.STYLES:
        labels = N.ring(style, False) + N.ring(style, True)
        assert len(labels) == 24 == len(set(labels)), style


def test_the_rune_and_roman_rings_are_drawn_where_the_labels_belong():
    """The scene's ring meshes: each label's strokes sit round its own dial position, inside its box, and the six
    rings use six visibility cells."""
    import math
    L, N, S = level_modules.load("iceland_cuckoo_village", "layout", "numerals", "scene")
    models = S.build().models
    cells = {name: cell for name, (_, _, cell) in models.items() if name in ("DialAM", "DialPM", "RunesAM", "RunesPM", "RomanAM", "RomanPM")}
    assert sorted(cells.values()) == sorted(c for style in N.STYLES for c in L.DIAL_CELLS[style])
    d = L.DIAL
    for style, stem in (("runes", "Runes"), ("roman", "Roman")):
        size = N.SIZES[style]
        for half, late in (("AM", False), ("PM", True)):
            mesh = models[stem + half][0]
            want = []                                  # label by label, stroke by stroke, round its own position
            for i, text in enumerate(N.ring(style, late)):
                a = math.tau * i / 12
                cx, cz = d["x"] + size["r"] * math.sin(a), d["z"] + size["r"] * math.cos(a)
                for (x0, z0), (x1, z1) in N.strokes(text, size["h"], size["t"], size["gap"]):
                    assert abs(x0) <= N.width(text, size["t"], size["gap"]) * size["h"] / 2 + 1e-9
                    assert abs(z0) <= size["h"] / 2 + 1e-9 and abs(z1) <= size["h"] / 2 + 1e-9
                    want.append([(x, d["y"] - 0.03, z) for x, z in
                                 N.quad((cx + x0, cz + z0), (cx + x1, cz + z1), size["t"] * size["h"])])
            got = [[mesh.vertices[v] for v in face] for face in mesh.faces]
            assert len(got) == len(want), (style, half)
            for g, w in zip(got, want):
                assert all(math.dist(a, b) < 1e-9 for a, b in zip(g, w)), (style, half)
