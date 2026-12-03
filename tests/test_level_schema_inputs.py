import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("level_schema_inputs", ROOT / "scripts/level_schema_inputs.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


def test_schema_roster_tracks_compiler_inputs_only(tmp_path):
    folder = tmp_path / "wfsource/source/oas"
    folder.mkdir(parents=True)
    for name in ("actor.oad", "common.oad", "actor.oas", "actor.ht", "objects.lc", "global_settings.inc"):
        (folder / name).touch()
    assert {p.name for p in module.schema_inputs(tmp_path)} == {"actor.oad", "objects.lc", "global_settings.inc"}
    (folder / "extra.oad").touch()
    assert folder / "extra.oad" in module.schema_inputs(tmp_path)


def test_level_classes_and_shared_settings_are_discovered(tmp_path):
    folder = tmp_path / "wfsource/source/oas"
    folder.mkdir(parents=True)
    for name in ("player.oad", "actor.oad", "levelobj.oad", "levelsettings.oad", "unrelated.oad"):
        (folder / name).touch()
    level = tmp_path / "test.lev"
    level.write_text('{ \'OBJ\' { \'STR\' { \'NAME\' "Class Name" } { \'DATA\' "player" } } }')
    names = {p.name for p in module.level_schema_inputs(level, tmp_path)}
    assert {"player.oad", "actor.oad", "levelobj.oad", "levelsettings.oad", "objects.lc", "global_settings.inc"} <= names
    assert "unrelated.oad" not in names
    level.write_text(level.read_text() + " { 'OBJ' malformed }")
    assert folder / "unrelated.oad" in module.level_schema_inputs(level, tmp_path)
    level.unlink()
    assert folder / "unrelated.oad" in module.level_schema_inputs(level, tmp_path)
