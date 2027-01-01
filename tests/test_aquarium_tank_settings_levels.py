"""The seven Aquarium tanks place their settings holder and their Directors read it.

Plan docs/plans/2026-12-11-aquarium-tank-settings.md, verification step 2 (the types themselves are
tests/test_aquarium_tank_settings.py; the scripts in the real VM are tests/verify_aquarium_tank_settings_forth.py).

    scripts/in-linux-container.sh python3 -m pytest -q tests/test_aquarium_tank_settings_levels.py
"""
import json
from pathlib import Path
import re
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "tests"), str(ROOT / "wflevels/aquarium_tanks")]
import tank_settings as ts  # noqa: E402
from test_aquarium_tank_settings import FIELDS, TANKS, NAME, TYPE, catalog  # noqa: E402


# The betta tank of a web page (the TM.30 assistant's unlock page), not one of the Aquarium app's.
WEB_TANKS = {"tm30_betta"}


def test_the_helper_covers_exactly_the_seven_tanks():
    assert set(ts.TANKS) == set(FIELDS) | WEB_TANKS
    assert {t: ts.type_name(t) for t in TANKS} == TYPE


def level(tank):
    text = (ROOT / f"wflevels/{tank}/{tank}.lev").read_text()
    return text, [NAME.search(b).group(1) for b in text.split("{ 'OBJ'")[1:]]


@pytest.mark.parametrize("tank", TANKS)
def test_the_level_holds_one_holder_and_the_director_reads_it(tank):
    text, names = level(tank)
    holder = ts.type_name(tank)
    assert names.count(holder) == 1 and "LevelSettings" not in names
    owner = names.index(holder) + 1
    fields = {f["key"]: f["index"] for f in catalog(tank)["fields"] if f["width"]}
    assert f": ts-speed@ {owner} {fields['Speed']} property@ if else drop 1 then ;" in text
    if "Population" in FIELDS[tank]:
        maximum = FIELDS[tank]["Population"][1]
        assert f": ts-pop@ {owner} {fields['Population']} property@ if else drop {maximum} then" in text
    if "Plants" in FIELDS[tank]:               # read by the planting's own words (clumps.py)
        assert f"{owner} {fields['Plants']} property@ if else drop 0 then" in text
    actor_map = ROOT / f"wflevels/{tank}/actor-map.json"
    if actor_map.exists():                     # the clownfish tank writes none
        entry = json.loads(actor_map.read_text())["settings"]
        assert entry["type"] == holder and entry["owner"] == owner
        assert entry["fields"] == {k: fields[k] for k in FIELDS[tank] if k not in ("Palette", "Plants")}


@pytest.mark.parametrize("tank", TANKS)
def test_no_other_script_or_object_uses_the_settings_cells(tank):
    """SPEED_CELL and POPULATION_CELL are level-global (at most GLOBAL_USER_MAX): only the ts- words touch them."""
    text, _ = level(tank)
    scripts = "".join(json.loads(m) for m in re.findall(r"""\{ 'NAME' "Script" \} \{ 'STR' ("(?:[^"\\]|\\.)*")""", text))
    assert ": ts-speedf" in scripts
    rest = re.sub(r":\s+ts-[\w@-]+\s.*?\s;", "", scripts, flags=re.S)
    attributes = re.sub(r"""\{ 'STR' \{ 'NAME' "Script" \}.*""", "", text)
    for cell in (ts.SPEED_CELL, ts.POPULATION_CELL):
        assert cell <= 1900
        assert not re.search(rf"(?<![\w.]){cell}(?![\w.])", rest), f"{cell} used outside the settings words"
        assert not re.search(rf"'DATA' {cell}l", attributes), f"{cell} used by an object attribute"
