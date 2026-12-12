"""Cloudgate Gompa's About sheet: the OAD field, the card source and the build step.
docs/plans/2026-12-12-gompa-about-sheet.md"""
import importlib.util
import json
from pathlib import Path
import re
import struct
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import about_art

spec = importlib.util.spec_from_file_location('gompa_about', ROOT / 'wflevels/monastery_village/about.py')
gompa_about = importlib.util.module_from_spec(spec); spec.loader.exec_module(gompa_about)


def test_the_card_names_the_level_the_holder_names():
    generate = (ROOT / 'wflevels/monastery_village/generate.py').read_text()
    assert f"'Editor Label': '{gompa_about.NAME}'" in generate


def test_version_is_semver():
    assert re.fullmatch(r'\d+\.\d+\.\d+', gompa_about.VERSION)


def test_the_card_is_built_from_the_concept_art():
    name, version, w, h, rgb = about_art.unpack(gompa_about.chunk())
    assert (name, version, w, h) == ('Cloudgate Gompa', gompa_about.VERSION, 256, 144)
    assert rgb == about_art.cut_thumbnail(gompa_about.ART)[2]


def test_the_about_sheet_is_last_and_the_display_sheet_just_before_it():
    oas = (ROOT / 'wfsource/source/oas/monasterysettings.oas').read_text()
    assert oas.index('@include global_settings.inc') < oas.index('@include about_settings.inc') < oas.index('TYPEFOOTER')
    inc = (ROOT / 'wfsource/source/oas/about_settings.inc').read_text()
    field = next(l for l in inc.splitlines() if l.strip().startswith('TYPEENTRYINT32'))
    assert 'SHOW_AS_ABOUT' in field and 'SHOW_AS_LIVE' not in field


def test_the_phone_asset_lists_one_readonly_about_entry_and_no_old_field_moved():
    asset = json.loads((ROOT / 'wflevels/monastery_village/settings-capabilities.json').read_text())
    settings = asset['objects'][0]['settings']
    about = [s for s in settings if s['type'] == 'about']
    assert len(about) == 1 and about[0]['readonly'] is True and about[0]['key'] == 'About'
    ids = [int(s['id']) for s in settings]
    assert ids == sorted(ids) and about[0]['id'] == str(max(ids))          # appended last: no id moved
    assert settings[0]['key'] == 'Camera motion' and settings[0]['id'] == '129'


def test_build_script_attaches_the_card_after_the_palette():
    build = (ROOT / 'wflevels/monastery_village/build.sh').read_text()
    assert build.index('attach_indexed_palette.py') < build.index('monastery_village/about.py')


def test_a_built_level_carries_the_card_when_present():
    level = ROOT / 'wflevels/monastery_village-standalone.iff'
    if not level.exists():
        import pytest; pytest.skip('level not built')
    card = about_art.extract(level.read_bytes())
    if card is None:
        import pytest; pytest.skip('built before the About card')
    assert card[:2] == ('Cloudgate Gompa', gompa_about.VERSION)
