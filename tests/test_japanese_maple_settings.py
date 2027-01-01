"""Settings exported to the maple director and the live form."""
import json
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
OAS = ROOT / 'wfsource/source/oas'


def test_maple_registration():
    names = (OAS / 'objects.lc').read_text().split()
    assert names.count('maplesettings') == 1
    assert names[names.index('waldensettings') + 1] == 'maplesettings'


def test_maple_controls():
    catalog = ROOT / 'wftools/wf_attr_edit/target/release/catalog'
    if not catalog.exists():
        pytest.skip('Build the wf_attr_edit catalog first')
    result = json.loads(subprocess.check_output([catalog, OAS / 'maplesettings.oad']))
    fields = {f['key']: f for f in result['fields']}
    live = {'Growth speed', 'Initial age', 'Sapling end', 'Branching end', 'Canopy end', 'Shoot density', 'Seed', 'Grid', 'Player visible', 'Rulers',
            'Sway', 'Camera view', 'Tree detail', 'Wood', 'Leaves', 'Early leaves', 'Tip leaves', 'Leaf sprays', 'Leaf cards', 'Leaf colour', 'Show framerate', 'Mipmapping'}
    assert {name for name, f in fields.items() if f['live']} == live
    for name, high, default in [('Growth speed', 6, 3), ('Initial age', 120, 0),
                                ('Camera view', 3, 0), ('Tree detail', 1, 0), ('Leaf colour', 3, 2),
                                ('Seed', 65535, 42), ('Random seed on entry', 1, 0)]:
        field = fields[name]
        assert (field['min'], field['max'], field['default']) == (0, high, default)
    for name, bounds in [('Sapling end',(1,19,10)), ('Branching end',(20,44,30)),
                         ('Canopy end',(45,89,60)), ('Shoot density',(0,2,0))]:
        assert tuple(fields[name][key] for key in ('min','max','default')) == bounds
    assert fields['Shoot density']['choices'] == '100%|75%|50%'
    assert fields['Leaf cards']['choices'] == 'Square|Trimmed'
    assert fields['Leaf cards']['default'] == 0
    assert fields['Leaf colour']['choices'] == 'Summer|Spring|Autumn|Winter'
    assert fields['Camera view']['choices'] == 'Growth tour|Follow player|Orbit|Full tree'
    for name in ['Grid', 'Player visible', 'Rulers', 'Wood', 'Leaves', 'Early leaves', 'Tip leaves', 'Leaf sprays', 'Sway']:
        assert fields[name]['default'] == 1

    assert fields['Tree detail']['choices'] == 'Garden|Full'


def test_pond_uses_maple_controls():
    catalog = ROOT / 'wftools/wf_attr_edit/target/release/catalog'
    if not catalog.exists():
        pytest.skip('Build the wf_attr_edit catalog first')

    def fields(actor):
        data = json.loads(subprocess.check_output([catalog, OAS / (actor + '.oad')]))
        return {f['key']: f for f in data['fields']}

    maple, pond = fields('maplesettings'), fields('bamboopondsettings')
    for key in ('Growth speed', 'Initial age', 'Sapling end', 'Branching end', 'Canopy end', 'Shoot density', 'Seed', 'Random seed on entry',
                'Wood', 'Leaves', 'Early leaves', 'Tip leaves', 'Leaf sprays', 'Leaf cards', 'Leaf colour', 'Sway'):
        for attr in ('min', 'max', 'choices', 'live', 'default'):
            expected = 120 if (key, attr) == ('Initial age', 'default') else maple[key].get(attr)
            assert pond[key].get(attr) == expected, (key, attr)
    assert pond['Japanese maple']['live'] and pond['Japanese maple']['default'] == 1
    assert not {'Grid', 'Camera view', 'Player visible', 'Rulers', 'Tree detail'} & pond.keys()
