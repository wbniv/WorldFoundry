"""The Advent snow control is exposed as a live, default-on checkbox."""
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_sky_and_lod_are_live_default_on_checkboxes():
    catalog = ROOT / 'wftools/wf_attr_edit/target/release/catalog'
    oad = ROOT / 'wfsource/source/oas/adventsettings.oad'
    fields = {f['key']: f for f in json.loads(subprocess.check_output([catalog, oad], text=True))['fields']}
    for name in ('Stars', 'Stars twinkle', 'Moon', 'Moon glow', 'Detail LOD'):
        setting = fields[name]
        assert (setting['kind'], setting['min'], setting['max'], setting['default'], setting['live']) == ('Bool', 0, 1, 1, True)


def test_star_settings_are_live_with_the_scripts_defaults():
    import sys
    sys.path.insert(0, str(ROOT / 'wflevels/advent_24_buildings'))
    import forth
    catalog = ROOT / 'wftools/wf_attr_edit/target/release/catalog'
    fields = {f['key']: f for f in json.loads(subprocess.check_output([catalog, ROOT / 'wfsource/source/oas/adventsettings.oad'], text=True))['fields']}
    want = {'Star count': ('Int32', 0, 240), 'Star size': ('Enum', 0, 2), 'Twinkle strength': ('Int32', 0, 200), 'Twinkle speed': ('Int32', 1, 10), 'Twinkle style': ('Enum', 0, 2)}
    assert list(want) == list(forth.STAR_FIELDS)
    for name, (kind, least, most) in want.items():
        field = fields[name]
        assert (field['min'], field['max'], field['default'], field['live']) == (least, most, forth.STAR_FIELDS[name], True), name
        assert field['index'] == forth.DEFAULT_FIELDS[name], name
    for name in (forth.MOON_FIELD, forth.GLOW_FIELD, forth.DETAIL_LOD_FIELD):
        assert fields[name]['index'] == forth.DEFAULT_FIELDS[name], name


def test_settings_are_in_pages_that_fit_the_form():
    """Will, 2026-12-16: "way too many settings on a single tab". The form (runtime_property_ui.cc) lists six pages at once and cuts a title at 17 letters."""
    import importlib.util
    import sys
    sys.path.insert(0, str(ROOT / 'wflevels/advent_24_buildings'))
    import forth
    spec = importlib.util.spec_from_file_location('advent_sky_fps', ROOT / 'scripts/advent-sky-fps.py')
    recipe = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(recipe)
    pages = recipe.pages()
    assert [title for title, _ in pages] == ['Scene', 'Night sky', 'Lights', 'Camera', 'Surfaces', 'Display']
    assert len(pages) <= 6 and all(len(title) <= 17 for title, _ in pages) and all(len(names) <= 10 for _, names in pages)
    catalog = ROOT / 'wftools/wf_attr_edit/target/release/catalog'
    data = json.loads(subprocess.check_output([catalog, ROOT / 'wfsource/source/oas/adventsettings.oad'], text=True))['fields']
    own = [f for f in data if f['index'] >= min(forth.DEFAULT_FIELDS.values()) - 1]
    assert own[0]['key'] == 'Scene'
    in_form = [(f['key'], f['index']) for f in own if f['width'] and f['key'] != 'Maximum surface height']               # what the .oad says, against the .oas the routes are read from
    assert [name for name, _ in in_form] == [name for _, names in pages for name in names]
    assert {name: index for name, index in in_form if name in forth.DEFAULT_FIELDS} == forth.DEFAULT_FIELDS
    names = [f['key'] for f in own if f['kind'] != 'GroupEnd']
    assert len(names) == len(set(names))                         # a heading named like a setting would hide it from --property and the exporter


def test_the_remotes_way_through_the_pages():
    import importlib.util
    spec = importlib.util.spec_from_file_location('advent_sky_fps', ROOT / 'scripts/advent-sky-fps.py')
    recipe = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(recipe)
    U, D, R, X = 'DPAD_UP', 'DPAD_DOWN', 'DPAD_RIGHT', 'X'
    sheets = [('a', ['a0', 'a1', 'a2']), ('b', ['b0', 'b1']), ('c', ['c0'])]
    assert recipe.route([('a2', X, 1)], sheets) == [D, D, X]
    assert recipe.route([('b1', X, 2)], sheets) == [U, D, R, D, X, X]
    assert recipe.route([('a1', X, 1), ('c0', X, 1), ('a0', X, 1)], sheets) == [D, X, U, U, D, D, R, X, U, U, U, R, X]


def test_candle_modes_are_live_and_default_on():
    catalog = ROOT / 'wftools/wf_attr_edit/target/release/catalog'
    oad = ROOT / 'wfsource/source/oas/adventsettings.oad'
    fields = {f['key']: f for f in json.loads(subprocess.check_output([catalog, oad], text=True))['fields']}
    field = fields['Candles']
    assert (field['kind'], field['choices'], field['min'], field['max'], field['default'], field['live']) == (
        'Enum', 'Off|On|Night', 0, 2, 1, True)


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


def test_every_texture_is_a_default_on_live_checkbox_except_the_stone_fronts():
    """Each textured surface has one Level Settings checkbox (forth.LOOK_FIELDS); the stone fronts ship plain."""
    import sys
    sys.path.insert(0, str(ROOT / 'wflevels/advent_24_buildings'))
    import forth
    oas = ROOT / 'wfsource/source/oas'
    catalog = ROOT / 'wftools/wf_attr_edit/target/release/catalog'
    data = json.loads(subprocess.check_output([catalog, oas / 'adventsettings.oad'], text=True))
    fields = {f['key']: f for f in data['fields']}
    for name, default in zip(forth.LOOK_FIELDS, forth.LOOK_DEFAULTS):
        field = fields[name]
        assert (field['kind'], field['default'], field['live']) == ('Bool', default, True), name
        assert field['index'] == forth.DEFAULT_FIELDS[name], name
    assert forth.LOOK_DEFAULTS[forth.LOOK_FIELDS.index('Terrace stone texture')] == 0


def test_look_cells_do_not_collide_with_the_levels_other_mailboxes():
    import sys
    sys.path.insert(0, str(ROOT / 'wflevels/advent_24_buildings'))
    import layout as L
    n = len(L.LOOKS)
    ranges = {'look': range(L.VIS_LOOK0, L.VIS_LOOK0 + n), 'plain': range(L.VIS_LOOK_PLAIN0, L.VIS_LOOK_PLAIN0 + n),
              'facade lit': range(L.VIS_FACADE_LIT0, L.VIS_FACADE_LIT0 + 24), 'plain windows': range(L.VIS_PLAIN_WIN0, L.VIS_PLAIN_WIN0 + 24),
              'surprise': range(L.VIS_SURPRISE0, L.VIS_SURPRISE0 + 24), 'windows': range(L.VIS_WINDOWS0, L.VIS_WINDOWS0 + 24),
              'snow': range(L.SNOW_CELL0, L.SNOW_CELL0 + L.SNOW_GROUPS), 'singles': (L.VIS_FOCUS, L.VIS_LOCK, L.VIS_CARD, L.VIS_TREE, L.VIS_TRAIN),
              'state': range(L.C_STARTED, L.C_SWING0 + 24), 'scratch': range(L.C_TMP0, L.C_TMP0 + 172),
              'moon and sky': range(920, 980), 'smoke': range(906, 911), 'stars': range(L.VIS_STAR_TENS0, L.VIS_STAR_TENS0 + L.SKY_STARS_MAX // L.SKY_STARS_PER_CELL), 'side walls': range(L.VIS_SIDE0, L.VIS_SIDE_LIT0 + 24), 'detail LOD': range(L.VIS_DETAIL0, 1013),
              # game.cc draws the desktop's arcade HUD from these: with door 21's lit facade in 420 it said GAME OVER from 21 December
              "the engine's arcade HUD": (70, 71, 72, 420, 590, 591)}
    seen = {}
    for name, cells in ranges.items():
        for cell in cells:
            assert cell not in seen, f'{name} and {seen[cell]} share cell {cell}'
            seen[cell] = name


def test_each_look_has_a_textured_actor_and_a_plain_twin_in_the_built_level():
    import sys
    sys.path.insert(0, str(ROOT / 'wflevels/advent_24_buildings'))
    import layout as L
    names = json.loads((ROOT / 'wflevels/advent_24_buildings/actor-map.json').read_text())['indices']
    textured = {'terrace_snow': 'TerraceSnow', 'terrace_stone': 'TerraceStone', 'river_ice': 'RiverIce', 'bank_snow': 'BankSnow',
                'roofs': 'SnowyRoofs', 'wood_sides': 'WoodSides', 'plaster_sides': 'PlasterSides', 'facades': 'Facade01Unlit'}
    for key in L.LOOKS:
        assert textured[key] in names, key
        assert f'Plain_{key}' in names, key


def test_building_detail_is_one_default_on_live_checkbox_with_its_own_cell():
    """One checkbox switches the window relief and every later modelled extra (Will, 2026-12-03)."""
    import sys
    sys.path.insert(0, str(ROOT / 'wflevels/advent_24_buildings'))
    import forth
    import layout as L
    oas = ROOT / 'wfsource/source/oas'
    catalog = ROOT / 'wftools/wf_attr_edit/target/release/catalog'
    data = json.loads(subprocess.check_output([catalog, oas / 'adventsettings.oad'], text=True))
    field = {f['key']: f for f in data['fields']}[forth.DETAIL_FIELD]
    assert (field['kind'], field['default'], field['live'], field['index']) == ('Bool', 1, True, forth.DEFAULT_FIELDS[forth.DETAIL_FIELD])
    taken = set(range(L.VIS_LOOK0, L.VIS_LOOK0 + len(L.LOOKS))) | set(range(L.VIS_LOOK_PLAIN0, L.VIS_LOOK_PLAIN0 + len(L.LOOKS)))
    assert L.VIS_DETAIL not in taken and L.VIS_DETAIL not in range(L.VIS_FACADE_LIT0, L.VIS_PLAIN_WIN0 + 24)


def test_camera_motion_and_control_settings():
    """Camera motion is four radio buttons (default Orbit and tour); Camera control is a default-on checkbox (plan 2026-12-03-advent-camera.md)."""
    import sys
    sys.path.insert(0, str(ROOT / 'wflevels/advent_24_buildings'))
    import forth
    oas = ROOT / 'wfsource/source/oas'
    catalog = ROOT / 'wftools/wf_attr_edit/target/release/catalog'
    data = json.loads(subprocess.check_output([catalog, oas / 'adventsettings.oad'], text=True))
    fields = {f['key']: f for f in data['fields']}
    motion, control = fields['Camera motion'], fields['Camera control']
    assert (motion['kind'], motion['min'], motion['max'], motion['default'], motion['live']) == ('Enum', 0, 3, 3, True)
    assert (control['kind'], control['default'], control['live']) == ('Bool', 1, True)
    assert motion['index'] == forth.DEFAULT_FIELDS['Camera motion'] and control['index'] == forth.DEFAULT_FIELDS['Camera control']


def test_every_actor_of_the_level_knows_its_own_class():
    """A schema regenerated without the list of classes gave the settings object class 0 (2026-12-17); nothing else noticed."""
    import re
    kinds = re.findall(r'^\s*(\w+)_KIND\b', (ROOT / 'wfsource/source/oas/objects.e').read_text(), re.M)
    for level in ('advent_24_buildings', 'advent_24_buildings_screensaver'):
        text = (ROOT / f'wflevels/{level}/{level}.lev').read_text()
        seen = {}
        for actor in re.split(r"(?=\{ 'OBJ')", text)[1:]:
            cls = re.search(r"\"Class Name\" \} \{ 'DATA' \"(\w+)\"", actor)
            number = re.search(r"\"MovementClass\" \} \{ 'DATA' (\d+)l", actor)
            if cls and number:
                seen[cls[1].lower()] = int(number[1])
        assert 'adventsettings' in seen and len(seen) >= 8
        assert seen == {name: [k.lower() for k in kinds].index(name) for name in seen}
