import importlib.util
import struct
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


def test_committed_settings_schemas_know_their_class():
    """A schema compiled without objects.lc gets MovementClass 0; level builds use a cached copy and hide it."""
    oas = ROOT / "wfsource/source/oas"
    block = (oas / "objects.lc").read_text().split("{", 1)[1].split("}", 1)[0]
    classes = [line.split()[0].lower() for line in block.splitlines()
               if line.strip() and not line.strip().startswith(("//", "/*"))]
    wrong = {}
    checked = 0
    for path in sorted(oas.glob("*settings.oad")):
        data = path.read_bytes()
        at = data.find(b"MovementClass")
        if at < 0 or path.stem not in classes:
            continue
        checked += 1
        value, = struct.unpack_from("<i", data, at + 72)
        if value != classes.index(path.stem):
            wrong[path.stem] = (value, classes.index(path.stem))
    assert checked > 20 and not wrong
