"""MexicanVillageSettings: Marigold Plaza's settings type, its registration, the level's holder and the phone's page.

Plan docs/plans/2026-12-12-mexican-cuckoo-village.md, "Settings" (Phase 6). That every field changes the running scene is
tests/verify_marigold_forth.py: the director in the real VM, every setting at every value and no holder at all.

    scripts/in-linux-container.sh python3 -m pytest -q tests/test_mexican_cuckoo_village_settings.py
"""
import json
from pathlib import Path
import re
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tests'))
import verify_marigold_forth as V  # noqa: E402

OAS, LEVEL = ROOT / 'wfsource/source/oas', ROOT / 'wflevels/mexican_cuckoo_village'
CATALOG = ROOT / 'wftools/wf_attr_edit/target/release/catalog'
TYPE = 'MexicanVillageSettings'
# label: (min, max, default). No Sound until the level has audio.
FIELDS = {'Time of day': (0, 4, 0), 'Camera motion': (0, 1, 0), 'Parade': (0, 1, 1), 'Houses': (0, 35, 18), 'Numerals': (0, 1, 0),
          'Seasonal events': (0, 1, 1), 'Marigold density': (0, 2, 0), 'Candle glow': (0, 1, 1), 'Window lights': (0, 1, 1),
          'Fountain': (0, 1, 1), 'Papel picado': (0, 1, 1)}


def catalog():
    if not CATALOG.exists():
        pytest.skip('build the catalog tool first: cargo build --release --manifest-path wftools/wf_attr_edit/Cargo.toml --bin catalog')
    out = subprocess.run([str(CATALOG), str(OAS / f'{TYPE.lower()}.oad')], check=True, capture_output=True, text=True).stdout
    return {f['key']: f for f in json.loads(out)['fields']}


def test_the_fields_have_the_plan_ranges_and_defaults_and_are_live():
    fields = catalog()
    for label, wanted in FIELDS.items():
        f = fields[label]
        assert (f['min'], f['max'], f['default']) == wanted and f['live'], label
    assert 'Show framerate' in fields and 'Sound' not in fields


def test_the_director_the_vm_test_and_the_type_agree():
    """Field ids are appended, never moved: saved values and the director read them by number."""
    fields, built = catalog(), json.loads((LEVEL / 'actor-map.json').read_text())
    _, tl, _, _ = V.load('mexican_cuckoo_village')
    settings = type(tl.LIFE).__init__.__globals__['SETTINGS']
    assert {label for _, label, _ in settings} == set(FIELDS)
    lev = (LEVEL / 'mexican_cuckoo_village.lev').read_text()
    for name, label, default in settings:
        assert fields[label]['index'] == V.FIELDS[name] == built['fields'][label], label
        assert default == FIELDS[label][2], label
        assert f"{built['indices'][TYPE]} {V.FIELDS[name]} property@ if else drop {default} then" in lev, label


def test_help_has_no_commas_or_apostrophes_the_preprocessor_would_split_on():
    for line in (OAS / f'{TYPE.lower()}.oas').read_text().splitlines():
        m = re.search(r',"([^"]*)"\)$', line)
        assert not (m and ',' in m.group(1)), line
        if line.strip().startswith(('TYPEENTRY', 'PROPERTY_SHEET_HEADER', 'TYPEHEADER')):
            assert "'" not in line, line


def test_the_type_is_registered_once():
    mac = re.findall(r'^\s*OBJECTENTRY\((\w+),', (OAS / 'objects.mac').read_text(), re.M)
    assert mac.count(TYPE) == 1 and mac.index(TYPE) == mac.index('CrabTanksSettings') + 1       # appended: the place is the type's id
    for path, pattern in (('objects.h', r'^\s*(\w+)_KIND,'), ('objects.e', r'^\s*(\w+)_KIND,'), ('objects.names', r'^\s*"(\w+)",')):
        found = re.findall(pattern, (OAS / path).read_text(), re.M)
        assert found.index(TYPE) == found.index('CrabTanksSettings') + 1, path
    assert (OAS / 'objects.c').read_text().count(f'case Actor::{TYPE}_KIND:') == 2


def test_the_phone_page_describes_the_holder():
    doc = json.loads((ROOT / 'android/screensaver/src/clocks/assets/mexican-cuckoo-village-settings.json').read_text())
    owner = doc['objects'][0]
    assert doc['schema'] == 2 and owner['type'] == TYPE
    assert owner['owner'] == json.loads((LEVEL / 'actor-map.json').read_text())['indices'][TYPE]
    assert set(FIELDS) <= {s['key'] for s in owner['settings']}
