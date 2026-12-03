"""The Advent snow control is exposed as a live, default-on checkbox."""
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_snowfall_schema_and_registry():
    oas = ROOT / 'wfsource/source/oas'
    catalog = ROOT / 'wftools/wf_attr_edit/target/release/catalog'
    data = json.loads(subprocess.check_output([catalog, oas / 'adventsettings.oad'], text=True))
    fields = {f['key']: f for f in data['fields']}
    snow = fields['Snowfall']
    assert (snow['kind'], snow['min'], snow['max'], snow['default'], snow['live']) == ('Bool', 0, 1, 1, True)
    assert 'Show framerate' in fields
    for name in ('Ambient motion', 'Camera drift', 'Window lights'):
        setting = fields[name]
        assert (setting['kind'], setting['default'], setting['live']) == ('Bool', 1, True)
    pace = fields['Reveal pace']
    assert (pace['min'], pace['max'], pace['default'], pace['live']) == (12, 40, 20, True)
    assert (oas / 'objects.mac').read_text().count('OBJECTENTRY(AdventSettings,0)') == 1
