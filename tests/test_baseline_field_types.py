"""Compare the full presentation matrix with the scalar examples on the real actor."""
from oad_fixture import compile_actor, diagnostics_sources
import test_editable_objects_export as export
import importlib.util
import json
from pathlib import Path
import re
import struct
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / 'wflevels/baseline'
sys.path.insert(0, str(BASE))
import field_types  # noqa: E402


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


TOUCH = load('touch_examples_test', ROOT / 'tests/test_touch_settings_plan_examples.py')
CASES = json.loads(field_types.EXAMPLES_PATH.read_text())
IDS = json.loads((BASE / 'actor-map.json').read_text())['indices']
FORM_ONLY = {'str-plain','str-uint32','str-multiline','str-filename','ref-readonly','action','spacer'}
ACTOR = ROOT / 'wfsource/source/oas/fieldtypes.oad'


def check_source(rows):
    """field_types.ROWS against the examples JSON: one row per id, nothing else."""
    keys = [r['key'] for r in rows]
    assert len(keys) == len(set(keys))
    assert sorted(keys) == sorted(c['id'] for c in CASES)
    ids = [r['id'] for r in rows]
    assert len(ids) == len(set(ids)) and all(1 <= i < 1000 for i in ids)  # clear of runtime/memory ids


def test_field_ids_are_the_28_examples():
    assert len(CASES) == 28  # the 27 touch examples and int-slider-stepped (slider steps)
    check_source(field_types.rows())


def test_clean_gallery_generation(tmp_path):
    import settings_fixture
    settings_fixture.create(output=tmp_path)
    assert {p.name for p in tmp_path.iterdir()} == {
        'settings-gallery.oas', 'settings-coverage.json', 'runtime-options.json'}
    for output in tmp_path.iterdir():
        assert output.read_bytes() == (BASE / output.name).read_bytes()


def test_generated_actor_matches_field_types_py():
    import settings_fixture
    assert ACTOR.with_suffix('.oas').read_text() == field_types.actor_oas(settings_fixture.TYPES, settings_fixture.SHOW)


def test_every_required_type_showas_pair_has_an_example():
    """Check the matrix and compare the 21 stored examples with the actor."""
    covered = {(EXAMPLE['type'], EXAMPLE['showAs']) for EXAMPLE in (r['case'] for r in field_types.rows())}
    assert TOUCH.REQUIRED_PAIRS <= covered
    assert covered == {(c['type'], c['showAs']) for c in CASES}
    schema = json.loads(subprocess.check_output(
        [ROOT / 'wftools/wf_attr_edit/target/release/catalog', ACTOR], text=True))
    compiled = {f['key']: f for f in schema['fields']}
    # Normalizer kind per JSON type (its first word, or the whole type when it names two).
    kinds = {'Int': {'Int'}, 'Float': {'Float'}, 'Enum': {'Enum'}, 'Bool': {'Bool'}, 'Str': {'Str'},
             'Str / Annotation': {'Annotation'}, 'FileRef / ObjRef': {'ObjRef'}}
    for row in field_types.rows():
        if row['key'] in FORM_ONLY:
            continue
        f = compiled[row['key']]
        show = int(re.search(r'\((\d+)\)', row['case']['showAs']).group(1))
        assert f['show'] == show, row['key']
        assert f['label'] == row['label'], row['key']
        family = row['case']['type'] if row['case']['type'] in kinds else row['case']['type'].split()[0]
        assert f['kind'] in kinds[family], (row['key'], f['kind'])
    # Both Bool cases compile to Bool: the normalizer reads an integer TOGGLE without choices
    # as on/off, like CHECKBOX (docs/plans/2026-11-01-field-presentations.md).
    assert compiled['bool-checkbox']['kind'] == 'Bool' and compiled['bool-toggle']['kind'] == 'Bool'


def test_labels_and_values_come_from_the_examples_json():
    for row in field_types.rows():
        label, value = field_types.split_sample(row['case'])
        if row['kind'] == 'action':
            assert row['label'] == ('' if row['key'] == 'spacer' else row['case']['sample'])
            continue
        assert (row['group'] + ' / ' + row['label'] if row['group'] else row['label']) == label
        if row['kind'] == 'Enum':
            choices, shown = row['choices'], row['display']
            # The sample names the chosen option, lists every option, counts them, gives
            # "id (label)", or cuts a long label short with an ellipsis.
            assert (value == shown or value.split(' / ') == choices or value == '%d choices' % len(choices)
                    or value == '%d (%s)' % (choices.index(shown), shown)
                    or (value.endswith('…') and shown.startswith(value[:-1]))), row['key']
        elif row['kind'] == 'Annotation':
            assert row['initial'].split('\n')[0] == value.rstrip('…'), row['key']
        else:
            assert row['display'] == value, row['key']


def test_the_two_owners_share_one_spot():
    """Check compiled positions directly, independent of stale Blender inventories."""
    sys.path.insert(0,str(ROOT/'scripts'))
    from plant_settings_actor import level_data
    data = (ROOT/'wflevels/baseline-standalone.iff').read_bytes()
    start, end = level_data(data)
    raw = data[start:end]
    level = export.Level(raw)
    table, = struct.unpack_from('<i', raw, 8)
    for name, schema in [('FieldTypes','fieldtypes'), ('RuntimeSettings','runtimediagnostics')]:
        index = IDS[name]
        assert index in level.editable() and level.objects[index][0] == export.kinds().index(schema)
        offset, = struct.unpack_from('<i',raw,table+4*index)
        assert tuple(v/65536 for v in struct.unpack_from('<iii',raw,offset+4)) == field_types.POSITION


def test_engine_registry_loads_both_owners_syncs_runtime_and_ignores_the_action(tmp_path):
    actor = compile_actor(tmp_path, 'fieldtypes')
    exe = tmp_path / 'baseline-owners'
    subprocess.run(['c++', '-std=c++17', '-O1', *diagnostics_sources(tmp_path), '-I' + str(ROOT / 'engine'), str(ROOT / 'tests/baseline_owners_test.cpp'),
                    *[str(ROOT / 'engine' / n) for n in ['runtime_oad_adapter.cpp','runtime_properties.cpp', 'runtime_property_form.cpp', 'runtime_property_host.cpp']],
                    str(ROOT / 'wftools/wf_attr_edit/target/release/libwf_attr_edit.a'), '-ldl', '-lpthread', '-lm', '-o', str(exe)], check=True)
    out = subprocess.run([exe, actor, str(IDS['FieldTypes']), str(IDS['RuntimeSettings'])],
                         capture_output=True, text=True)
    assert out.returncode == 0, out.stdout + out.stderr
    values, controls = {}, {}
    for line in out.stdout.splitlines():
        if line.startswith('field %d ' % IDS['FieldTypes']):
            key = re.search(r' key=(\S+) ', line).group(1)
            values[key] = json.loads(line.split(' value=', 1)[1])
            controls[key] = re.search(r' control=(\S+) ', line).group(1)
    expected = {c['id']: c['control'] for c in CASES if c['id'] not in FORM_ONLY}
    assert len(expected) == 21
    assert {key: controls[key] for key in expected} == expected
    for row in field_types.rows():
        if row['key'] in expected:
            if row['kind']=='Float':
                assert float(values[row['key']]) == pytest.approx(float(row['initial']), abs=1/65536)
            else:
                assert values[row['key']] == row['initial'], row['key']
    assert 'editable %d %d' % (IDS['FieldTypes'], IDS['RuntimeSettings']) in out.stdout
    assert 'action-inert key=action' in out.stdout


# --- Mutation checks: the tests above must fail when the owners lose a field. ---

def test_source_check_fails_when_a_field_is_dropped(monkeypatch):
    for dropped in (field_types.ROWS[0], field_types.ROWS[-1]):  # a descriptor row, and the spacer
        monkeypatch.setattr(field_types, 'ROWS', [r for r in field_types.ROWS if r is not dropped])
        with pytest.raises(AssertionError):
            check_source(field_types.rows())
# --- Slider steps in the capabilities asset (docs/plans/2026-12-03-slider-up-down-steps.md). ---

def _capability_commands():
    """Each level build's gen-settings-capabilities.py command, continuation lines joined."""
    import shlex
    for script in sorted(ROOT.glob('wflevels/*/build.sh')):
        text = script.read_text().replace('\\\n', ' ')
        for line in text.splitlines():
            if 'scripts/gen-settings-capabilities.py' in line:
                words = shlex.split(line.split('python3', 1)[1])
                yield script.parent.name, words


def test_capabilities_assets_without_steps_are_unchanged(tmp_path):
    """Every committed level asset rebuilds byte for byte: keys appear only when a level's own rows declare a step."""
    checked = 0
    for level, words in _capability_commands():
        out = words.index('--out')
        committed = ROOT / words[out + 1]
        if not committed.exists():
            continue
        words[out + 1] = str(tmp_path / (level + '.json'))
        subprocess.run([sys.executable, *words], cwd=ROOT, check=True, capture_output=True)
        rebuilt = (tmp_path / (level + '.json')).read_bytes()
        assert rebuilt == committed.read_bytes(), level
        source = (ROOT / words[words.index('--oad') + 1]).with_suffix('.oas').read_text()
        stepped = 'stepUp=>' in source or 'stepDown=>' in source
        assert (b'"stepUp"' in rebuilt or b'"stepDown"' in rebuilt) == stepped, level
        checked += 1
    assert checked >= 10


def test_capabilities_carry_the_stepped_slider(tmp_path):
    out = tmp_path / 'field-types-capabilities.json'
    subprocess.run([sys.executable, 'scripts/gen-settings-capabilities.py', '--oad', 'wfsource/source/oas/fieldtypes.oad',
                    '--inherited-oad', 'wfsource/source/oas/actor.oad', '--actor-map', 'wflevels/baseline/actor-map.json',
                    '--actor-name', 'FieldTypes', '--type', 'FieldTypes', '--title', 'Field types', '--out', str(out)],
                   cwd=ROOT, check=True, capture_output=True)
    settings = {s['key']: s for s in json.loads(out.read_text())['objects'][0]['settings']}
    stepped = settings['int-slider-stepped']
    assert (stepped['stepUp'], stepped['stepDown']) == ('5', '2')
    assert stepped['type'] == 'integer' and stepped['value'] == '7' and stepped['maximum'] == '100'
    assert [k for k, s in settings.items() if 'stepUp' in s or 'stepDown' in s] == ['int-slider-stepped']
    assert '"stepUp":"5","stepDown":"2"' in out.read_text()


def test_catalog_reports_the_stepped_slider():
    schema = json.loads(subprocess.check_output(
        [ROOT / 'wftools/wf_attr_edit/target/release/catalog', ACTOR], text=True))
    steps = {f['key']: (f['step_up'], f['step_down']) for f in schema['fields']}
    assert steps['int-slider-stepped'] == (5, 2)
    assert all(v == (1, 1) for k, v in steps.items() if k != 'int-slider-stepped')
