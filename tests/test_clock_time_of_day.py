"""Time of day, shared by the clocks (wflevels/clock_common/time_of_day.py), in the engine's zForth VM, and what every
clock that has the setting must hold: the field, the phone form, and a director that reads it.

Plan: docs/plans/2026-12-15-clocks-time-of-day-all-levels.md. What each level looks like is captured from the engine by
scripts/capture-clock-looks.py.
"""
import json
import re
import shutil
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "tests"), str(ROOT / "wflevels/clock_common"), str(ROOT / "scripts")]
import level_manifest  # noqa: E402
import time_of_day as tod  # noqa: E402

CLOCKS = level_manifest.read(str(ROOT / "wflevels/clocks-menu.manifest")).ids
OAS = ROOT / "wfsource/source/oas"


def test_the_field_is_the_shared_one():
    line = next(l for l in (OAS / "clocktime.inc").read_text().splitlines() if "TYPEENTRYINT32" in l)
    assert f'({tod.FIELD},,0,4,0,"{"|".join(tod.CHOICES)}",' in line


def test_the_look_hour_and_the_lamps():
    assert [tod.look_seconds(c, 5.0) for c in range(5)] == [5.0, 22500.0, 43200.0, 65160.0, 82800.0]
    assert [tod.dark(0, h) for h in (5, 6, 17, 18)] == [True, False, False, True]
    assert [tod.dark(c, 12) for c in range(5)] == [False, False, False, True, True]


@pytest.mark.skipif(shutil.which("c++") is None, reason="needs a C++ compiler")
def test_the_words_in_the_real_vm(tmp_path):
    import verify_tide_harbour_forth as v       # its host runs a generated director in the engine's VM

    looks = [(.1 * c, .5, 1 - .1 * c, 20 + c, 45) for c in range(5)]
    words = (tod.choice_word("xx", 7, 3) + tod.dark_word("xx") + tod.seconds_word("xx", "777") + tod.light_words("xx", {9: looks})
             + tod.tint_words("xx", {11: (.72, .46, .18)}, ((1, 1, 1), (1, .5, .5), (2, 2, 2), (.5, 1, 1), (.1, .1, .1)))
             + [": th-tick xx-dark 300 write-mailbox xx-look-sod 301 write-mailbox xx-lights xx-tints ;"])

    class Director:
        default_indices = staticmethod(dict)
        definitions = staticmethod(lambda ix: "\n".join(words) + "\n")

    ids, _ = v.mm.build_with(tmp_path, v.HOST, v.CONSTANTS, Director)
    with open(tmp_path / "bootstrap.fth", "a") as f:
        f.write(": property@ 178 sys ;\n")
    host = v.Host(tmp_path, ids)
    try:
        for choice in range(5):
            for hour in (3, 12, 20):
                host.proc.stdin.write(f"Q\nP 7 3 {choice}\nM {ids['WALL_HOUR']} {hour}\nT\n")
                host.proc.stdin.flush()
                head, writes = host.proc.stdout.readline().split(), {}
                assert (head[0], head[1], head[3], head[5]) == ("RESULT", "0", "0", "0"), head
                while (line := host.proc.stdout.readline().split())[0] != "END":
                    writes[int(line[1]), int(line[2])] = float(line[3])
                assert (host.read(300), host.read(301)) == (int(tod.dark(choice, hour)), tod.look_seconds(choice, 777))
                want = dict(zip((3048, 3049, 3050), looks[choice])) | {ids["ROTATION_B"]: looks[choice][3] / 360, ids["ROTATION_C"]: .125}
                assert {m for a, m in writes if a == 9} == set(want)
                assert writes[11, tod.FACE_COLOR] == (0xB7752D, 0xB73A16, 0xFFEA5B, 0x5B752D, 0x120B04)[choice]
                assert all(abs(writes[9, m] - x) < 1e-4 for m, x in want.items())
    finally:
        host.close()


def settings_type(level):
    lev = (ROOT / "wflevels" / level / f"{level}.lev").read_text(errors="replace")
    registry = re.findall(r"^\s*OBJECTENTRY\((\w+Settings),", (OAS / "objects.mac").read_text(), re.M)
    return next(t for t in registry if f'"{t.lower()}"' in lev.lower() and t not in ("LevelRenderSettings", "LevelSettings"))


# Every clock's settings type. Pinned here so that a level that changes its type, or joins the pack, is checked on purpose.
TYPES = {
    "minute_machine": "MinuteMachineSettings", "tide_harbour": "TideHarbourSettings", "train_loops": "TrainLoopsSettings",
    "bamboo_tipper_pond": "BambooPondSettings", "triple_axis_tourbillon": "TourbillonSettings",
    "cuckoo_village": "CuckooVillageSettings", "moon_lantern": "MoonLanternSettings", "metronome_forest": "MetronomeForestSettings",
    "lighthouse": "LighthouseSettings", "anamorphic_shards": "AnamorphicShardsSettings", "hour_tree": "HourTreeSettings",
    "corolla_gauge": "CorollaGaugeSettings", "dutch_cuckoo_village": "DutchCuckooVillageSettings", "mirror_haze": "MirrorHazeSettings",
    "globe_sun_ring": "GlobeSunRingSettings", "lava_lamp": "LavaLampSettings", "monastery_village": "MonasterySettings",
    "lantern_bridge": "LanternBridgeSettings", "iceland_cuckoo_village": "IcelandVillageSettings",
    "mondriaan_cuckoo_village": "MondriaanSettings",
    "shackleton_shift_cuckoo_village": "ShackletonSettings",
    "bruegel_winter": "BruegelSettings",
    "faery_garden": "FaerySettings",
    "gnome_cuckoo_village": "BeechSettings",
    "walden_ducks": "WaldenDucksSettings",
    "mexican_cuckoo_village": "MexicanVillageSettings",
    "walden_pond": "WaldenSettings",
    "midnight_painters": "MidnightPaintersSettings",
}


def test_the_table_is_the_pack():
    assert set(TYPES) == set(CLOCKS)


WAITING = set()        # the plan's order of work: a level leaves this set with the commit that gives it the setting


@pytest.mark.parametrize("level", [c for c in CLOCKS if c not in WAITING])
def test_every_clock_offers_it_and_its_director_reads_it(level):
    if not (ROOT / "wflevels" / level).exists():
        pytest.skip("not in this sparse checkout")
    kind = settings_type(level)
    assert kind == TYPES[level]
    source = (OAS / f"{kind.lower()}.oas").read_text()
    assert "@include clocktime.inc" in source or "TYPEENTRYINT32(Time of day," in source
    asset = json.loads((ROOT / "android/screensaver/src/clocks/assets" / f"{level.replace('_', '-')}-settings.json").read_text())
    (field,) = [s for o in asset["objects"] for s in o["settings"] if s["key"] == tod.FIELD]
    assert [o["label"] for o in field["options"]] == list(tod.CHOICES) and field["value"] == "0" and not field["readonly"]
    lev = (ROOT / "wflevels" / level / f"{level}.lev").read_text(errors="replace")
    assert re.search(rf"\b{field['id']} property@", lev) or re.search(rf": \S+ {field['id']} ;", lev), "the director does not read the field"
