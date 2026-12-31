"""Condo options are appended without changing existing actor IDs."""
import json
from pathlib import Path
import subprocess

import pytest

ROOT = Path(__file__).resolve().parents[1]
OAS = ROOT / 'wfsource/source/oas'


def test_registration():
    names = (OAS / 'objects.lc').read_text().split()
    assert names.count('condosettings') == 1
    assert names[names.index('maplesettings') + 1] == 'condosettings'


def test_walkthrough_defaults():
    catalog = ROOT / 'wftools/wf_attr_edit/target/release/catalog'
    if not catalog.exists():
        pytest.skip('Build wf_attr_edit catalog first')
    data = json.loads(subprocess.check_output([catalog, OAS / 'condosettings.oad']))
    fields = {f['key']: f for f in data['fields'] if f['live']}
    for key, high in [('Controls', 1), ('Guided tour', 1), ('Balcony', 3)]:
        f = fields[key]
        assert (f['min'], f['max'], f['default']) == (0, high, 0)
        assert len(f['choices'].split('|')) == high + 1
    assert fields['Balcony']['choices'].startswith('Motorised shade|')
    assert {'Show framerate', 'Mipmapping'} <= fields.keys()
