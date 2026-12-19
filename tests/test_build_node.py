import importlib.util
import json
import os
from pathlib import Path
import sys

import pytest


spec = importlib.util.spec_from_file_location("build_node", Path(__file__).resolve().parents[1] / "scripts/build_node.py")
node = importlib.util.module_from_spec(spec)
spec.loader.exec_module(node)


def test_node_tracks_content_outputs_command_and_environment(tmp_path, monkeypatch):
    source = tmp_path / "source"
    source.mkdir()
    asset = source / "texture.png"
    asset.write_bytes(b"first")
    output = tmp_path / "level.iff"
    count = tmp_path / "count"
    state = tmp_path / "state.json"
    code = ("from pathlib import Path; import sys; "
            "a,o,n=map(Path,sys.argv[1:]); "
            "n.write_text(str(int(n.read_text())+1) if n.exists() else '1'); "
            "o.write_bytes(a.read_bytes())")
    command = [sys.executable, "-c", code, str(asset), str(output), str(count)]
    monkeypatch.setenv("NODE_TEST", "one")
    call = lambda: node.run(state, [source], [output], command, ["NODE_TEST"])
    assert call() and count.read_text() == "1"
    assert not call() and count.read_text() == "1"
    # Content changes count even when timestamps are restored.
    stat = asset.stat()
    asset.write_bytes(b"other")
    os.utime(asset, ns=(stat.st_atime_ns, stat.st_mtime_ns))
    assert call() and output.read_bytes() == b"other"
    output.write_bytes(b"corrupt")
    assert call() and output.read_bytes() == b"other"
    monkeypatch.setenv("NODE_TEST", "two")
    assert call()
    (source / "new-asset").write_bytes(b"x")
    assert call()
    output.unlink()
    assert call()
    assert count.read_text() == "6"


def test_failed_build_does_not_mark_node_fresh(tmp_path):
    state, output = tmp_path / "state.json", tmp_path / "output"
    with pytest.raises(Exception):
        node.run(state, [], [output], [sys.executable, "-c", "raise SystemExit(1)"], [])
    assert not state.exists()
    with pytest.raises(RuntimeError, match="did not produce"):
        node.run(state, [], [output], [sys.executable, "-c", "pass"], [])
    assert not state.exists()


def test_input_changed_during_build_does_not_become_fresh(tmp_path):
    source, output, state = tmp_path / "source", tmp_path / "output", tmp_path / "state.json"
    source.write_text("before")
    command = [sys.executable, "-c", "from pathlib import Path; import sys; "
               "s,o=map(Path,sys.argv[1:]); o.write_text(s.read_text()); s.write_text('after')",
               str(source), str(output)]
    with pytest.raises(RuntimeError, match="inputs changed while"):
        node.run(state, [source], [output], command, [])
    assert not state.exists()
    assert output.read_text() == "before"
    stable = [sys.executable, "-c", "from pathlib import Path; import sys; "
              "s,o=map(Path,sys.argv[1:]); o.write_text(s.read_text())", str(source), str(output)]
    assert node.run(state, [source], [output], stable, [])
    assert output.read_text() == "after"
    previous = state.read_bytes()
    source.write_text("changed-again")
    with pytest.raises(RuntimeError, match="inputs changed while"):
        node.run(state, [source], [output], command, [])
    assert state.read_bytes() == previous


def test_input_changed_while_recording_is_not_marked_fresh(tmp_path, monkeypatch):
    source, output, state, finished = (tmp_path / name for name in ("source", "output", "state.json", "finished"))
    source.write_text("before")
    command = [sys.executable, "-c", "from pathlib import Path; import sys; "
               "s,o,f=map(Path,sys.argv[1:]); o.write_text(s.read_text()); f.touch()",
               str(source), str(output), str(finished)]
    original = node.fingerprint
    changed = False
    def mutate_after_snapshot(paths, excludes=None, skip=frozenset()):
        nonlocal changed
        result = original(paths, excludes, skip)
        if finished.exists() and source in paths and not changed:
            source.write_text("after")
            changed = True
        return result
    monkeypatch.setattr(node, "fingerprint", mutate_after_snapshot)
    with pytest.raises(RuntimeError, match="inputs changed while"):
        node.run(state, [source], [output], command, [])
    assert not state.exists()
    assert output.read_text() == "before"


def test_output_changed_while_recording_is_not_marked_fresh(tmp_path, monkeypatch):
    output, state = tmp_path / "output", tmp_path / "state.json"
    command = [sys.executable, "-c", "from pathlib import Path; import sys; Path(sys.argv[1]).write_text('built')",
               str(output)]
    original = node.fingerprint
    changed = False
    def mutate_after_snapshot(paths, excludes=None, skip=frozenset()):
        nonlocal changed
        result = original(paths, excludes, skip)
        if output in paths and output.exists() and not changed:
            output.write_text("altered")
            changed = True
        return result
    monkeypatch.setattr(node, "fingerprint", mutate_after_snapshot)
    with pytest.raises(RuntimeError, match="outputs changed while"):
        node.run(state, [], [output], command, [])
    assert not state.exists()


def test_environment_prefix_tracks_added_and_removed_generator_options(tmp_path, monkeypatch):
    output = tmp_path / "output"
    state = tmp_path / "state.json"
    command = [sys.executable, "-c", "from pathlib import Path; import sys; Path(sys.argv[1]).write_text('done')", str(output)]
    call = lambda: node.run(state, [], [output], command, [], ["WF_TEST_OPTION_"])
    assert call()
    assert not call()
    monkeypatch.setenv("WF_TEST_OPTION_QUALITY", "high")
    assert call()
    assert not call()
    monkeypatch.delenv("WF_TEST_OPTION_QUALITY")
    assert call()


def test_schema_dependencies_refresh_after_generated_class_changes(tmp_path, monkeypatch):
    schema_spec = importlib.util.spec_from_file_location(
        "level_schema_inputs", Path(__file__).resolve().parents[1] / "scripts/level_schema_inputs.py")
    schema_module = importlib.util.module_from_spec(schema_spec)
    schema_spec.loader.exec_module(schema_module)
    discover = schema_module.level_schema_inputs
    monkeypatch.setattr(schema_module, "level_schema_inputs", lambda level: discover(level, tmp_path))
    monkeypatch.setitem(sys.modules, "level_schema_inputs", schema_module)
    directory = tmp_path / "wfsource/source/oas"
    directory.mkdir(parents=True)
    for name in ("player", "camera", "unrelated", "actor", "levelobj", "levelsettings"):
        (directory / f"{name}.oad").write_text(name)
    source = tmp_path / "class-name"
    source.write_text("player")
    level, output = tmp_path / "generated.lev", tmp_path / "level.iff"
    code = ("from pathlib import Path; import sys; "
            "s,l,o=map(Path,sys.argv[1:]); "
            "l.write_text(\"{ 'OBJ' { 'STR' { 'NAME' \\\"Class Name\\\" } { 'DATA' \\\"\"+s.read_text()+\"\\\" } } }\"); "
            "o.write_text('built')")
    command = [sys.executable, "-c", code, str(source), str(level), str(output)]
    call = lambda: node.run(tmp_path / "state.json", [source], [output], command, [], schema_level=level)
    assert call()
    assert not call()
    (directory / "unrelated.oad").write_text("changed")
    assert not call()
    source.write_text("camera")
    assert call()
    assert not call()
    (directory / "camera.oad").write_text("changed")
    assert call()


def test_schema_selection_requires_unchanged_build_evidence(tmp_path, monkeypatch):
    schema_spec = importlib.util.spec_from_file_location(
        "level_schema_inputs", Path(__file__).resolve().parents[1] / "scripts/level_schema_inputs.py")
    schema_module = importlib.util.module_from_spec(schema_spec)
    schema_spec.loader.exec_module(schema_module)
    discover = schema_module.level_schema_inputs
    monkeypatch.setattr(schema_module, "level_schema_inputs", lambda level: discover(level, tmp_path))
    monkeypatch.setitem(sys.modules, "level_schema_inputs", schema_module)
    monkeypatch.setitem(sys.modules, "build_node", node)
    selection_spec = importlib.util.spec_from_file_location(
        "schema_selection", Path(__file__).resolve().parents[1] / "scripts/schema_selection.py")
    selection = importlib.util.module_from_spec(selection_spec)
    selection_spec.loader.exec_module(selection)
    monkeypatch.setitem(sys.modules, "schema_selection", selection)
    directory = tmp_path / "wfsource/source/oas"
    directory.mkdir(parents=True)
    for name in ("player", "actor", "levelobj", "levelsettings"):
        (directory / f"{name}.oad").write_text(name)
    source = tmp_path / "source"
    source.write_text("source")
    level = tmp_path / "generated.lev"
    level.write_text("{ 'OBJ' { 'STR' { 'NAME' \"Class Name\" } { 'DATA' \"player\" } } }")
    output = tmp_path / "out"
    state = tmp_path / "state.json"
    command = [sys.executable, "-c", "from pathlib import Path; import sys; Path(sys.argv[1]).write_text('built')", str(output)]
    node.run(state, [source], [output], command, [], ["SCHEMA_PROOF_TEST_"], schema_level=level)
    assert selection.reusable_descriptors(state, command) == {directory / f"{name}.oad" for name in ("player", "actor", "levelobj", "levelsettings")}
    monkeypatch.chdir(tmp_path)
    for name in ("player", "actor", "levelobj", "levelsettings"):
        (directory / f"{name}.oas").write_text("source")
    (directory / ".wf-schema-selection.json").write_text('["player", "actor", "levelobj", "levelsettings"]')
    assert not node.run(state, [source], [output], command, [], ["SCHEMA_PROOF_TEST_"], schema_level=level)
    source.write_text("changed")
    with pytest.raises(node.FullSchemaViewRequired):
        node.run(state, [source], [output], command, [], ["SCHEMA_PROOF_TEST_"], schema_level=level,
                 allow_schema_only=True)
    source.write_text("source")
    (directory / "player.oad").write_text("changed descriptor")
    assert selection.reusable_descriptors(state, command) is not None
    assert node.run(state, [source], [output], command, [], ["SCHEMA_PROOF_TEST_"], schema_level=level,
                    allow_schema_only=True)
    assert not node.run(state, [source], [output], command, [], ["SCHEMA_PROOF_TEST_"], schema_level=level,
                        allow_schema_only=True)
    extra = tmp_path / "new-input"
    extra.write_text("new")
    with pytest.raises(node.FullSchemaViewRequired):
        node.run(state, [source, extra], [output], command, [], ["SCHEMA_PROOF_TEST_"], schema_level=level,
                 allow_schema_only=True)
    assert selection.reusable_descriptors(state, ["different"]) is None
    monkeypatch.setenv("SCHEMA_PROOF_TEST_OPTION", "changed")
    assert selection.reusable_descriptors(state, command) is None
    monkeypatch.delenv("SCHEMA_PROOF_TEST_OPTION")
    source.write_text("changed")
    assert selection.reusable_descriptors(state, command) is None
    assert selection.previous_descriptors(state, command) is not None
    source.write_text("source")
    original_level = level.read_text()
    level.write_text(original_level + " damaged")
    assert selection.reusable_descriptors(state, command) is None
    assert selection.previous_descriptors(state, command) is None
    level.write_text(original_level)
    output.write_text("damaged")
    assert selection.reusable_descriptors(state, command) is None


def test_generated_artifact_set_refreshes_and_repairs_damage(tmp_path, monkeypatch):
    artifact_spec = importlib.util.spec_from_file_location(
        "level_artifacts", Path(__file__).resolve().parents[1] / "scripts/level_artifacts.py")
    artifact_module = importlib.util.module_from_spec(artifact_spec)
    artifact_spec.loader.exec_module(artifact_module)
    monkeypatch.setitem(sys.modules, "level_artifacts", artifact_module)
    source = tmp_path / "mesh-name"
    source.write_text("first.iff")
    level, output = tmp_path / "level.lev", tmp_path / "level.iff"
    builder = tmp_path / "build.py"
    builder.write_text('''from pathlib import Path
import sys
source, level, output = map(Path, sys.argv[1:])
name = source.read_text()
level.write_text("level")
level.with_name("asset.inc").write_text("FILE_HEADER(level,1)\\nROOM_ENTRY(" + name + ",1)\\n")
level.with_name(name).write_bytes(b"mesh")
output.write_bytes(b"compiled")
''')
    command = [sys.executable, str(builder), str(source), str(level), str(output)]
    call = lambda: node.run(tmp_path / "state.json", [source, builder], [output], command, [], artifact_level=level)
    assert call()
    assert not call()
    source.write_text("second.iff")
    assert call()
    assert not call()
    (tmp_path / "second.iff").write_bytes(b"damaged")
    assert call()
    assert not call()


def test_traced_selective_build_rejects_unprepared_schema(tmp_path, monkeypatch):
    if sys.platform != "linux":
        pytest.skip("schema access tracing uses Linux inotify")
    scripts = Path(__file__).resolve().parents[1] / "scripts"
    monkeypatch.syspath_prepend(str(scripts))
    monkeypatch.chdir(tmp_path)
    schema_spec = importlib.util.spec_from_file_location("level_schema_inputs", scripts / "level_schema_inputs.py")
    schema_module = importlib.util.module_from_spec(schema_spec)
    schema_spec.loader.exec_module(schema_module)
    discover = schema_module.level_schema_inputs
    monkeypatch.setattr(schema_module, "level_schema_inputs", lambda level: discover(level, tmp_path))
    monkeypatch.setitem(sys.modules, "level_schema_inputs", schema_module)
    directory = tmp_path / "wfsource/source/oas"
    directory.mkdir(parents=True)
    for name in ("actor", "levelobj", "levelsettings", "player", "newclass"):
        (directory / f"{name}.oas").write_text("source")
        (directory / f"{name}.oad").write_text("schema")
    (directory / ".wf-schema-selection.json").write_text('["actor", "levelobj", "levelsettings", "player"]')
    level = tmp_path / "level.lev"
    level.write_text("{ 'OBJ' { 'STR' { 'NAME' \"Class Name\" } { 'DATA' \"player\" } } }")
    output = tmp_path / "output"
    command = [sys.executable, "-c", "from pathlib import Path; import sys; "
               "Path(sys.argv[1]).read_bytes(); Path(sys.argv[2]).write_text('output')",
               str(directory / "newclass.oad"), str(output)]
    state = tmp_path / "state.json"
    with pytest.raises(node.FullSchemaViewRequired) as error:
        node.run(state, [], [output], command, [], schema_level=level, trace_schemas=True)
    assert error.value.missing == {"newclass"}
    assert not state.exists()
    request = tmp_path / "requests" / "missing.json"
    monkeypatch.setenv("WF_SCHEMA_MISSING_FILE", str(request))
    assert node.report_schema_retry(error.value) == 75
    assert request.read_text() == '["newclass"]\n'
    failed = [sys.executable, "-c", "from pathlib import Path; import sys; Path(sys.argv[1]).read_bytes(); sys.exit(3)",
              str(directory / "newclass.oad")]
    with pytest.raises(node.FullSchemaViewRequired) as error:
        node.run(state, [], [output], failed, [], schema_level=level, trace_schemas=True)
    assert error.value.missing == {"newclass"}
    (directory / ".wf-schema-selection.json").write_text('["actor", "levelobj", "levelsettings", "player", "newclass"]')
    assert node.run(state, [], [output], command, [], schema_level=level, trace_schemas=True)
    assert not node.run(state, [], [output], command, [], schema_level=level, trace_schemas=True)
    assert "newclass.oad" in json.loads(state.read_text())["schema_reads"]
    (directory / "newclass.oad").write_text("changed directly read schema")
    assert node.run(state, [], [output], command, [], schema_level=level, trace_schemas=True)
    assert not node.run(state, [], [output], command, [], schema_level=level, trace_schemas=True)


def test_traced_build_rejects_new_exported_class_even_without_a_schema_open(tmp_path, monkeypatch):
    if sys.platform != "linux":
        pytest.skip("schema access tracing uses Linux inotify")
    scripts = Path(__file__).resolve().parents[1] / "scripts"
    monkeypatch.syspath_prepend(str(scripts))
    monkeypatch.chdir(tmp_path)
    schema_spec = importlib.util.spec_from_file_location("level_schema_inputs", scripts / "level_schema_inputs.py")
    schema_module = importlib.util.module_from_spec(schema_spec)
    schema_spec.loader.exec_module(schema_module)
    discover = schema_module.level_schema_inputs
    monkeypatch.setattr(schema_module, "level_schema_inputs", lambda level: discover(level, tmp_path))
    monkeypatch.setitem(sys.modules, "level_schema_inputs", schema_module)
    directory = tmp_path / "wfsource/source/oas"
    directory.mkdir(parents=True)
    for name in ("actor", "levelobj", "levelsettings", "player", "newclass"):
        (directory / f"{name}.oas").write_text("source")
        (directory / f"{name}.oad").write_text("schema")
    (directory / ".wf-schema-selection.json").write_text('["actor", "levelobj", "levelsettings", "player"]')
    level = tmp_path / "level.lev"
    level.write_text("{ 'OBJ' { 'STR' { 'NAME' \"Class Name\" } { 'DATA' \"player\" } } }")
    output = tmp_path / "output"
    command = [sys.executable, "-c", "from pathlib import Path; import sys; p=Path(sys.argv[1]); "
               "p.write_text(p.read_text().replace('player','newclass')); Path(sys.argv[2]).write_text('out')",
               str(level), str(output)]
    state = tmp_path / "state.json"
    with pytest.raises(node.FullSchemaViewRequired) as error:
        node.run(state, [], [output], command, [], schema_level=level, trace_schemas=True)
    assert error.value.missing == {"newclass"}
    assert not state.exists()
    with pytest.raises(node.FullSchemaViewRequired) as error:
        node.run(state, [], [output], command, [], schema_level=level, trace_schemas=True)
    assert error.value.missing == {"newclass"}


def test_an_output_inside_an_input_directory_is_not_one_of_its_inputs(tmp_path):
    """wftools/prep/prep is written inside the input directory wftools/prep: the node used to fail every fresh tree with
    'build inputs changed while the command was running', which stopped task clocks-check and task aquarium-check
    before they built a level (found by the 2026-12-19 levels census)."""
    source = tmp_path / "tool"
    source.mkdir()
    (source / "main.c").write_bytes(b"first")
    output = source / "tool"                       # the binary, inside its own source directory
    state = tmp_path / "state.json"
    count = tmp_path / "count"
    code = ("from pathlib import Path; import sys; s,o,n=map(Path,sys.argv[1:]); "
            "n.write_text(str(int(n.read_text())+1) if n.exists() else '1'); o.write_bytes(b'bin:'+s.read_bytes())")
    command = [sys.executable, "-c", code, str(source / "main.c"), str(output), str(count)]
    call = lambda: node.run(state, [source], [output], command, [])
    assert call() and output.read_bytes() == b"bin:first"        # a fresh tree: no output yet, and no failure
    assert not call() and count.read_text() == "1"               # fresh the second time: the output is not an input
    (source / "main.c").write_bytes(b"second")
    assert call() and output.read_bytes() == b"bin:second"       # a source change still rebuilds
    output.unlink()
    assert call() and count.read_text() == "3"                   # a missing output still rebuilds
