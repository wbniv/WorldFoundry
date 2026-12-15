"""scripts/audit-level-settings.py: the roster parsing and the six-piece check, on levels whose state is known."""
import importlib.util
import json
import shutil
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("audit", ROOT / "scripts/audit-level-settings.py")
audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)


def test_rosters_follow_the_manifests():
    # 7ed6d60c5 replaced the clocks manifest's append-only rule (the saved Dream choice is the id, not the index) and put
    # the new clocks before Cuckoo Village; the first two are unchanged.
    clocks = audit.roster("clocks")
    assert clocks[:2] == ["minute_machine", "tide_harbour"] and "cuckoo_village" in clocks
    tanks = audit.roster("aquarium")
    # Append-only: the Discus tank (2026-11-22) is the twelfth, after Sea Stars.
    assert len(tanks) == 12 and tanks[0] == "aquarium" and tanks[-2:] == ["aquarium_sea_stars", "aquarium_discus"]


@pytest.mark.skipif(not (ROOT / "wflevels/aquarium_sea_stars").exists(), reason="not in this sparse checkout")
def test_sea_stars_has_all_six_pieces():
    r = audit.audit("aquarium_sea_stars")
    assert r["type_name"] == "SeaStarsSettings"
    assert all(r[k] for k in audit.CHECKS), r


def test_a_level_with_no_settings_object_reports_nothing():
    # aquarium_betta was this level until 8c78b004a gave every reachable level the global Level Settings holder
    # ("Show framerate"); the primitive test level cube has no settings object at all.
    r = audit.audit("cube")
    assert r["type_name"] is None and not any(r[k] for k in audit.CHECKS)


@pytest.mark.skipif(not (ROOT / "wflevels/aquarium_thai_reef_anime").exists(), reason="not in this sparse checkout")
def test_the_type_is_found_from_the_level_not_a_naming_rule():
    """Both reef tanks share ReefSettings, which no per-level name rule would find."""
    assert audit.audit("aquarium_thai_reef_anime")["type_name"] == "ReefSettings"


LEVEL, TYPE = "train_loops", "TrainLoopsSettings"


@pytest.fixture
def one_clock(tmp_path, monkeypatch):
    """A repository holding one real clock and only what the audit reads of it."""
    for path in [f"wflevels/{LEVEL}/{LEVEL}.lev", f"wflevels/{LEVEL}-standalone.iff", "wfsource/source/oas/objects.mac",
                 "android/screensaver/src/clocks/assets/train-loops-settings.json",
                 *(f"wfsource/source/oas/{n}" for n in ("trainloopssettings.oas", "trainloopssettings.oad", "settings.inc", "clocksettings.inc",
                                                        "clocktime.inc", "global_settings.inc", "about_settings.inc"))]:
        (tmp_path / path).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(ROOT / path, tmp_path / path)
    (tmp_path / "tests").mkdir()
    (tmp_path / "tests/test_one.py").write_text(TYPE)
    (tmp_path / "wflevels/clocks-menu.manifest").write_text(f"level {LEVEL}-standalone.iff | Train Loops\n")
    (tmp_path / "wflevels/aquarium-menu.manifest").write_text("")
    monkeypatch.setattr(audit, "ROOT", tmp_path)
    monkeypatch.setattr(audit, "OAS", tmp_path / "wfsource/source/oas")
    monkeypatch.setattr(audit, "ROSTERS", {k: tmp_path / f"wflevels/{k}-menu.manifest" for k in ("clocks", "aquarium")})
    return tmp_path


def strict(monkeypatch, roster):
    monkeypatch.setattr("sys.argv", ["audit", "--roster", roster, "--strict"])
    return audit.main()


def edit(path, old, new):
    data = path.read_bytes()
    assert old in data, (path, old)
    path.write_bytes(data.replace(old, new))


def field_id(root, key):
    asset = json.loads((root / "android/screensaver/src/clocks/assets/train-loops-settings.json").read_text())
    return next(s["id"] for o in asset["objects"] for s in o["settings"] if s["key"] == key).encode()


def test_a_clock_with_every_standard_setting_passes_strict(one_clock, monkeypatch):
    assert audit.standard(LEVEL, TYPE) == {"about": True, "camera": True, "time": True}
    assert strict(monkeypatch, "clocks") == 0


@pytest.mark.parametrize("check,file,old,new", [
    ("about", "wflevels/train_loops-standalone.iff", b"ABUT", b"GONE"),                                       # the card
    ("about", "wfsource/source/oas/trainloopssettings.oas", b"@include about_settings.inc", b""),            # the sheet
    ("camera", "wfsource/source/oas/trainloopssettings.oas", b"@include clocksettings.inc", b""),
    ("time", "wfsource/source/oas/trainloopssettings.oas", b"@include clocktime.inc", b""),
    ("time", "wfsource/source/oas/clocktime.inc", b"Local|Dawn|Day|Dusk|Night", b"Local|Dawn|Day|Night"),
])
def test_a_missing_standard_setting_fails_strict(one_clock, monkeypatch, capsys, check, file, old, new):
    edit(one_clock / file, old, new)
    assert audit.standard(LEVEL, TYPE) == {k: k != check for k in ("about", "camera", "time")}
    assert strict(monkeypatch, "clocks") == 1
    assert "MISSING" in capsys.readouterr().out


@pytest.mark.parametrize("check,key", [("camera", "Camera drift"), ("time", "Time of day")])
def test_a_field_the_director_never_reads_fails(one_clock, monkeypatch, check, key):
    """A field in the form that changes nothing is not a setting."""
    edit(one_clock / f"wflevels/{LEVEL}/{LEVEL}.lev", field_id(one_clock, key) + b" property@", b"999 property@")
    assert audit.standard(LEVEL, TYPE) == {k: k != check for k in ("about", "camera", "time")}
    assert strict(monkeypatch, "clocks") == 1


def test_an_aquarium_needs_about_but_not_the_clock_settings(one_clock, monkeypatch, capsys):
    manifest = one_clock / "wflevels/aquarium-menu.manifest"
    manifest.write_text(f"level {LEVEL}-standalone.iff | A tank\n")
    for name in ("clocksettings.inc", "clocktime.inc"):
        edit(one_clock / "wfsource/source/oas/trainloopssettings.oas", b"@include " + name.encode(), b"")
    assert strict(monkeypatch, "aquarium") == 0
    assert "MISSING" not in capsys.readouterr().out
    edit(one_clock / f"wflevels/{LEVEL}-standalone.iff", b"ABUT", b"GONE")
    assert strict(monkeypatch, "aquarium") == 1

