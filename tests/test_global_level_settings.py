"""The settings every level offers: declared once (oas/global_settings.inc), carried by every settings holder.

docs/plans/2026-11-22-global-level-settings.md. Will, 2026-11-22: "Show framerate: hook that up and make sure
all wf levels include this level setting"; "i recommend having a global declaration (right now consisting
only of Show FPS) so you only have to change in 1 place in future".
"""
import json
from pathlib import Path
import re
import subprocess

import pytest

ROOT = Path(__file__).resolve().parents[1]
OAS = ROOT / "wfsource/source/oas"
GAME = ROOT / "wfsource/source/game"
CATALOG = ROOT / "wftools/wf_attr_edit/target/release/catalog"


def declared_globals():
    """The keys global_settings.inc declares, in order: the one place a global is declared."""
    text = (OAS / "global_settings.inc").read_text()
    return re.findall(r"^\s*TYPEENTRY\w+\(([^,]+),", text, re.M)


def holders():
    """Every .oas that includes settings.inc: a settings holder."""
    return sorted(p for p in OAS.glob("*.oas") if "@include settings.inc" in p.read_text())


def test_one_declaration_holds_exactly_show_framerate_today():
    # Show framerate, then the hidden Maximum surface height (the lava lamp asks a 4K TV for 1080 rows;
    # docs/plans/2026-11-26-lava-lamp.md): appended, so no field a level already uses moves.
    assert declared_globals() == ["Show framerate", "Maximum surface height", "Mipmapping"]
    hidden = (OAS / "global_settings.inc").read_text().split("TYPEENTRYINT32(Maximum surface height", 1)[1].splitlines()[0]
    assert ',0,4320,0,"",SHOW_AS_HIDDEN,' in hidden, "hidden, not live, default 0 (the display's size)"
    text = (OAS / "global_settings.inc").read_text()
    line = text.split("TYPEENTRYINT32(Show framerate", 1)[1].splitlines()[0]
    # An on/off setting is a real checkbox: a 0..1 integer with the checkbox display and an EMPTY choice string.
    # TYPEENTRYBOOLEAN adds a hidden "False|True" choice list, which makes the catalog call it an Enum and the touch
    # form draw a drop-down (Will, 2026-11-22: "i wish they were all checkboxes and actually had a checkbox").
    # Default on (Will, 2026-12-04: "also default 'Show FPS' to on (and update HOWTO)").
    assert ',0,1,1,"",SHOW_AS_CHECKBOX|SHOW_AS_LIVE,' in line, "a live checkbox, default on"
    mip = text.split("TYPEENTRYINT32(Mipmapping", 1)[1].splitlines()[0]
    assert ',0,1,1,"",SHOW_AS_CHECKBOX|SHOW_AS_LIVE,' in mip, "mipmapping is a live checkbox, default on"
    assert "TYPEENTRYBOOLEAN(" not in text.replace("Do not use TYPEENTRYBOOLEAN", "")


def test_every_holder_includes_the_global_sheet_once_after_base_settings():
    assert len(holders()) >= 10
    for oas in holders():
        lines = [l.strip() for l in oas.read_text().splitlines() if l.strip() and not l.lstrip().startswith("@*")]
        assert lines[-1] == "TYPEFOOTER", oas.name
        assert lines.count("@include global_settings.inc") == 1, oas.name
        # New scene-specific sheets may follow the globals without moving existing field IDs.
        assert lines.index("@include global_settings.inc") > lines.index("@include settings.inc"), oas.name
    assert "@include global_settings.inc" not in (OAS / "settings.inc").read_text().replace("@*", "#"), \
        "settings.inc must not include it: each holder includes the global sheet explicitly"


def test_the_engine_table_has_one_row_for_each_declared_global():
    source = (GAME / "global_settings.cc").read_text()
    rows = re.findall(r'^\s*\{"([^"]+)",\s*\w+\},', source, re.M)
    assert rows == declared_globals(), "global_settings.inc and the engine table in global_settings.cc must list the same keys"


def test_the_level_applies_the_globals_on_change_and_at_load():
    level = (GAME / "level.cc").read_text()
    assert '#include "global_settings.hp"' in level
    assert "wfglobals::applyChanged(*object);" in level
    assert "wfglobals::applyAtLoad(_runtimeProperties);" in level


def test_level_settings_and_later_types_keep_consistent_registry_order():
    """Later types are appended after LevelSettings in every generated registry."""
    mac = re.findall(r"^\s*OBJECTENTRY\((\w+),", (OAS / "objects.mac").read_text(), re.M)
    assert mac.count("LevelSettings") == 1
    suffix = mac[mac.index("LevelSettings"):]
    assert suffix[:5] == ["LevelSettings", "DiscusSettings", "AnamorphicShardsSettings", "GlobeSunRingSettings", "TrainLoopsSettings"]
    for name,pattern in (("objects.e",r"^\s*(\w+)_KIND,"), ("objects.h",r"^\s*(\w+)_KIND,"),
                         ("objects.names",r'^\s*"(\w+)",'), ("objects.col",r"//\s*(\w+)\s*$")):
        assert re.findall(pattern,(OAS/name).read_text(),re.M)[-len(suffix):] == suffix
    lower=[name.lower() for name in suffix]
    assert [l.strip() for l in (OAS / "objects.lc").read_text().splitlines() if l.strip().isidentifier()][-len(suffix):] == lower
    assert re.findall(r'#include "(\w+)\.hp"', (OAS / "objects.inc").read_text())[-len(suffix):] == lower
    c = (OAS / "objects.c").read_text()
    assert c.count("case Actor::LevelSettings_KIND:") == 2 and c.count("OadLevelSettings(startData)") == 2
    header = (GAME / "levelsettings.hp").read_text()
    source = (GAME / "levelsettings.cc").read_text()
    assert "class LevelSettings: public Actor" in header and "Actor* OadLevelSettings(" in header
    assert "bool LevelSettings::CanRender() const { return false; }" in source
    assert "bool LevelSettings::CanUpdate() const { return false; }" in source


def test_the_minimal_holder_has_no_sheet_of_its_own():
    text = (OAS / "levelsettings.oas").read_text()
    assert "PROPERTY_SHEET_HEADER" not in text and "@include settings.inc" in text


@pytest.mark.parametrize("name", [p.stem for p in holders()])
def test_each_compiled_holder_lists_the_global_fields_together(name):
    if not CATALOG.exists():
        pytest.skip("build the catalog tool first: task build-test-tools")
    oad = OAS / f"{name}.oad"
    fields = json.loads(subprocess.check_output([str(CATALOG), str(oad)], text=True))["fields"]
    stored = [f for f in fields if f["width"] and f["show"] != 14]   # SHOW_AS_ABOUT: the About sheet after the globals
    globals_ = declared_globals()
    keys = [f["key"] for f in stored]
    start = keys.index(globals_[0])
    assert keys[start:start + len(globals_)] == globals_, f"{name}.oad: regenerate it with oas2oad"
    framerate = stored[start]
    assert framerate["kind"] == "Bool", f"{name}.oad: Show framerate must be a real checkbox (Bool), not an Enum"
    assert framerate["live"] and framerate["default"] in (1, "1"), f"{name}.oad: Show framerate defaults to on; regenerate it with oas2oad"
    assert [f["key"] for f in stored].count("Show framerate") == 1


def _audit():
    import importlib.util
    spec = importlib.util.spec_from_file_location("audit_level_settings", ROOT / "scripts/audit-level-settings.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_the_audit_reads_its_keys_from_the_one_declaration():
    assert _audit().global_keys() == ["Show framerate", "Mipmapping"]  # hidden globals are not audited
    assert declared_globals()[0] == "Show framerate"


def test_the_audit_finds_the_field_in_a_built_level_and_reports_its_absence(tmp_path, monkeypatch):
    audit = _audit()
    levels = tmp_path / "wflevels"
    levels.mkdir()
    (levels / "has-standalone.iff").write_bytes(b"\x00junk\x00Show framerate\x00Mipmapping\x00more")
    (levels / "lacks-standalone.iff").write_bytes(b"\x00junk\x00Seed\x00")
    monkeypatch.setattr(audit, "ROOT", tmp_path)
    assert audit.built_levels() == ["has", "lacks"]
    assert audit.missing_globals("has") == []
    assert audit.missing_globals("lacks") == ["Show framerate", "Mipmapping"]


def test_the_levels_roster_is_what_a_player_can_reach():
    audit = _audit()
    reachable = audit.shipped_levels()
    # every manifest's levels, plus an app's own level
    for manifest in (ROOT / "wflevels").glob("*.manifest"):
        for line in manifest.read_text().splitlines():
            m = re.match(r"\s*level\s+(\S+?)(?:-standalone)?\.iff\b", line)
            if m:
                assert m.group(1) in reachable, m.group(1)
    assert "condo_639_640" in reachable
    # not the style, practice or regression levels
    for hidden in ("style_flat_anime", "mm_practice", "teleport_regression", "unloaded_actor_regression"):
        assert hidden not in reachable
    # an exemption always names its reason, and only reachable levels are exempt
    assert audit.EXEMPT and all(reason.strip() and level in reachable for level, reason in audit.EXEMPT.items())


def test_the_audit_prints_every_row_and_strict_fails_exactly_when_a_reachable_level_is_missing():
    import subprocess, sys
    run = lambda *a: subprocess.run([sys.executable, str(ROOT / "scripts/audit-level-settings.py"), *a],
                                    capture_output=True, text=True)
    plain = run("--roster", "levels")
    assert plain.returncode == 0 and "levels audited" in plain.stdout        # prints even without --strict
    strict = run("--roster", "levels", "--strict")
    assert strict.returncode == (1 if "MISSING" in strict.stdout else 0)
    built = run("--roster", "built")
    assert built.returncode == 0 and "every wflevels/<id>-standalone.iff" in built.stdout


def test_no_settings_holder_declares_an_on_off_setting_as_off_on_radio_buttons():
    """Every on/off setting is a checkbox. A 0..1 choice labelled Off|On draws as Off/On segments and looks
    different from the rest of the form."""
    wrong = [oas.name for oas in holders() if '"Off|On"' in oas.read_text()]
    assert not wrong, f"{', '.join(wrong)}: declare it as a checkbox (see global_settings.inc)"


# Every level of both packs carries the global sheet and has a capabilities file
# (docs/plans/2026-12-04-single-room-levels-use-perm-vram.md, "Inventory"; Will, 2026-12-04: "all levels should have
# this setting"). Resolved from what the level places and from the built file, not from a grep of the .lev for the
# field's name: a .lev stores a holder's fields by value only when they differ from the default.
PACKS = {"clocks": ROOT / "wflevels/clocks-menu.manifest", "aquarium": ROOT / "wflevels/aquarium-menu.manifest"}
# Every tank now has one (2026-12-12, scripts/gen-aquarium-settings-assets.py; TODO "Phone settings assets for the
# levels that have a type"). strict xfail: a level listed here must gain one and leave the list.
TANKS_WITHOUT_CAPABILITIES = set()


def pack_levels():
    return [(pack, level) for pack, manifest in PACKS.items()
            for level in re.findall(r"^\s*level\s+(\S+?)-standalone\.iff", manifest.read_text(), re.M)]


def level_holders(level):
    """(object name, class name) of each settings holder the level places, from wflevels/<id>/<id>.lev."""
    stems = {p.stem for p in holders()}
    placed = []
    for chunk in (ROOT / "wflevels" / level / f"{level}.lev").read_text(errors="replace").split("{ 'OBJ'")[1:]:
        name = re.search(r"\{ 'NAME' \"([^\"]+)\" \}", chunk)
        cls = re.search(r"\{ 'NAME' \"Class Name\" \} \{ 'DATA' \"(\w+)\" \}", chunk)
        if name and cls and cls.group(1).lower() in stems:
            placed.append((name.group(1), cls.group(1).lower()))
    return placed


def capability_files(level):
    """The generator's --out in wflevels/<id>/build.sh, the conventional wflevels/<id>/settings-capabilities.json,
    and the Android assets (Sea Stars' was patched in place: no generator command)."""
    build_sh = ROOT / "wflevels" / level / "build.sh"   # the clownfish tank is built by scripts/aquarium-levels.sh
    build = build_sh.read_text().replace("\\\n", " ") if build_sh.exists() else ""
    outs = [ROOT / m for m in re.findall(r"gen-settings-capabilities\.py .*?--out\s+(\S+)", build)]
    outs.append(ROOT / "wflevels" / level / "settings-capabilities.json")
    outs.extend(sorted((ROOT / "android/screensaver/src").glob("*/assets/*-settings.json")))
    return [p for p in dict.fromkeys(outs) if p.exists()]


@pytest.mark.parametrize("pack,level", pack_levels())
def test_every_pack_level_places_a_holder_with_the_global_sheet(pack, level):
    placed = level_holders(level)
    assert len(placed) == 1, f"{level}: expected one settings holder, found {placed}"
    oas = (OAS / f"{placed[0][1]}.oas").read_text()
    assert "@include global_settings.inc" in oas, f"{level}: {placed[0][1]}.oas lacks the global sheet"


@pytest.mark.parametrize("pack,level", pack_levels())
def test_every_pack_levels_built_file_lists_show_framerate(pack, level):
    built = ROOT / "wflevels" / f"{level}-standalone.iff"
    assert built.exists(), f"build {level}"
    assert b"Show framerate" in built.read_bytes(), f"{level}: the built level does not list Show framerate; rebuild it"


@pytest.mark.parametrize("pack,level", [pytest.param(p, l, marks=pytest.mark.xfail(
    strict=True, reason="no capabilities yet: decision pending")) if l in TANKS_WITHOUT_CAPABILITIES else (p, l)
    for p, l in pack_levels()])
def test_every_pack_level_has_capabilities_with_show_framerate_on(pack, level):
    (name, cls), = level_holders(level)
    actor_map = ROOT / "wflevels" / level / "actor-map.json"
    if actor_map.exists():
        owner = json.loads(actor_map.read_text())["indices"][name]
    else:   # the clownfish tank writes no actor map: the holder's place among the level's objects
        names = [re.search(r"\{ 'NAME' \"([^\"]+)\" \}", c).group(1)
                 for c in (ROOT / "wflevels" / level / f"{level}.lev").read_text().split("{ 'OBJ'")[1:]]
        owner = names.index(name) + 1
    matches = [o for path in capability_files(level) for o in json.loads(path.read_text())["objects"]
               if o["owner"] == owner and o["type"].lower() == cls]
    assert matches, f"{level}: no capabilities file describes {name} ({cls}, actor {owner})"
    setting, = [s for s in matches[0]["settings"] if s["key"] == "Show framerate"]
    assert setting["type"] == "boolean" and setting["value"] == "true", f"{level}: Show framerate must default to on"
