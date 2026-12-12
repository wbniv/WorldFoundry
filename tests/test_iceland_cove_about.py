"""Yule Lads' Cove's embedded About card and settings sheet."""
import importlib.util
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import about_art

spec = importlib.util.spec_from_file_location('iceland_about', ROOT / 'wflevels/iceland_cuckoo_village/about.py')
about = importlib.util.module_from_spec(spec)
spec.loader.exec_module(about)


def test_card_and_sheet():
    name, version, width, height, pixels = about_art.unpack(about.chunk())
    assert (name, version, width, height) == ("Yule Lads' Cove", about.VERSION, 256, 144)
    assert pixels == about_art.cut_thumbnail(about.ART)[2]
    schema = (ROOT / 'wfsource/source/oas/icelandvillagesettings.oas').read_text()
    assert schema.index('@include global_settings.inc') < schema.index('@include about_settings.inc')


def test_built_card():
    path = ROOT / 'wflevels/iceland_cuckoo_village-standalone.iff'
    assert about_art.extract(path.read_bytes())[:2] == (about.NAME, about.VERSION)
