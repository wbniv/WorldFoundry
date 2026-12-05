import importlib.util
from pathlib import Path
import sys

import pytest


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
spec = importlib.util.spec_from_file_location("schema_view", ROOT / "scripts/prepare-schema-view.py")
view = importlib.util.module_from_spec(spec)
spec.loader.exec_module(view)


def test_view_uses_cached_descriptors_without_changing_source(tmp_path, monkeypatch):
    source = tmp_path / "oas"
    source.mkdir()
    (source / "actor.oas").write_text("source")
    (source / "actor.oad").write_text("original")
    cache = tmp_path / "cache"
    cache.mkdir()
    (cache / "actor.oad").write_text("generated")
    monkeypatch.setattr(view, "OAS", source)
    monkeypatch.setattr(view, "VIEWS", tmp_path / "views")
    monkeypatch.setattr(view.schema_cache, "CACHE", cache)
    monkeypatch.setattr(view.schema_cache, "update", lambda name: None)
    result = view.prepare()
    assert (result / "actor.oad").read_text() == "generated"
    assert (source / "actor.oad").read_text() == "original"
    assert view.prepare() == result


def test_view_rejects_concurrent_source_change(tmp_path, monkeypatch):
    source = tmp_path / "oas"
    source.mkdir()
    (source / "actor.oas").write_text("source")
    (source / "actor.oad").write_text("original")
    cache = tmp_path / "cache"
    cache.mkdir()
    (cache / "actor.oad").write_text("generated")
    monkeypatch.setattr(view, "OAS", source)
    monkeypatch.setattr(view, "VIEWS", tmp_path / "views")
    monkeypatch.setattr(view.schema_cache, "CACHE", cache)
    monkeypatch.setattr(view.schema_cache, "update", lambda name: (source / "actor.oas").write_text("changed"))
    with pytest.raises(RuntimeError, match="changed while preparing"):
        view.prepare()
    assert list((tmp_path / "views").glob("view-*")) == []


def test_selective_view_only_updates_required_schemas(tmp_path, monkeypatch):
    source = tmp_path / "oas"
    source.mkdir()
    cache = tmp_path / "cache"
    cache.mkdir()
    for name in ("actor", "unrelated"):
        (source / f"{name}.oas").write_text(name + " source")
        (source / f"{name}.oad").write_text(name + " checked in")
        (cache / f"{name}.oad").write_text(name + " generated")
    monkeypatch.setattr(view, "OAS", source)
    monkeypatch.setattr(view, "VIEWS", tmp_path / "views")
    monkeypatch.setattr(view.schema_cache, "CACHE", cache)
    updates = []
    monkeypatch.setattr(view.schema_cache, "update", lambda name: updates.append(name))
    selected = view.prepare({"actor"})
    assert updates == ["actor"]
    assert (selected / "actor.oad").read_text() == "actor generated"
    assert (selected / "unrelated.oad").read_text() == "unrelated checked in"
    full = view.prepare()
    assert full != selected
    assert (full / "unrelated.oad").read_text() == "unrelated generated"
    with pytest.raises(ValueError, match="unknown generated schemas"):
        view.prepare({"missing"})


def test_selective_view_can_generate_a_new_source_without_checked_in_oad(tmp_path, monkeypatch):
    source = tmp_path / "oas"
    source.mkdir()
    cache = tmp_path / "cache"
    cache.mkdir()
    (source / "actor.oas").write_text("source")
    (source / "actor.oad").write_text("checked in")
    (source / "newclass.oas").write_text("new source")
    monkeypatch.setattr(view, "OAS", source)
    monkeypatch.setattr(view, "VIEWS", tmp_path / "views")
    monkeypatch.setattr(view.schema_cache, "CACHE", cache)
    monkeypatch.setattr(view.schema_cache, "update", lambda name: (cache / f"{name}.oad").write_text(name))
    initial = view.prepare({"actor"})
    assert (initial / "newclass.oad").read_bytes() == b""
    expanded = view.prepare({"actor", "newclass"})
    assert (expanded / "newclass.oad").read_text() == "newclass"
    assert not (source / "newclass.oad").exists()
    full = view.prepare()
    assert (full / "newclass.oad").read_text() == "newclass"


def test_advent_selection_requires_both_level_proofs(tmp_path, monkeypatch):
    import schema_selection
    monkeypatch.chdir(tmp_path)
    directory = tmp_path / "wfsource/source/oas"
    directory.mkdir(parents=True)
    for name in ("appclass", "dreamclass", "adventsettings"):
        (directory / f"{name}.oas").write_text("source")
        (directory / f"{name}.oad").write_text("compiled")
    seen = []
    def reusable(state, command):
        seen.append((state.stem, command))
        name = "appclass" if state.stem == "advent-app" else "dreamclass"
        return {Path("wfsource/source/oas") / f"{name}.oad"}
    monkeypatch.setattr(schema_selection, "reusable_descriptors", reusable)
    assert view.required_for_profile("advent") == {"appclass", "dreamclass", "adventsettings"}
    assert [name for name, _ in seen] == ["advent-app", "advent-dream"]
    monkeypatch.setattr(schema_selection, "reusable_descriptors", lambda state, command: None)
    assert view.required_for_profile("advent") is None


def test_clock_selection_uses_every_manifest_entry(tmp_path, monkeypatch):
    import schema_selection
    monkeypatch.chdir(tmp_path)
    directory = tmp_path / "wfsource/source/oas"
    directory.mkdir(parents=True)
    for name in ("actor", "platform", "firstsettings", "secondsettings"):
        (directory / f"{name}.oas").write_text("source")
        (directory / f"{name}.oad").write_text("compiled")
    (tmp_path / "wflevels").mkdir()
    (tmp_path / "wflevels/clocks-menu.manifest").write_text(
        "title Test\nprompt Pick\nlevel first-standalone.iff | First\nlevel second-standalone.iff | Second\n")
    def reusable(state, command):
        name = state.stem.removeprefix("clock-")
        assert command == ["bash", f"wflevels/{name}/build.sh"]
        return {Path("wfsource/source/oas") / f"{name}settings.oad"}
    monkeypatch.setattr(schema_selection, "reusable_descriptors", reusable)
    assert view.required_for_profile("clocks") == {"actor", "platform", "firstsettings", "secondsettings"}
    monkeypatch.setattr(schema_selection, "reusable_descriptors",
                        lambda state, command: None if state.stem == "clock-second" else reusable(state, command))
    assert view.required_for_profile("clocks") is None


def test_aquarium_dream_selection_requires_every_tank(tmp_path, monkeypatch):
    import schema_selection
    import level_manifest
    from types import SimpleNamespace
    monkeypatch.chdir(tmp_path)
    directory = tmp_path / "wfsource/source/oas"
    directory.mkdir(parents=True)
    for name in ("first", "second"):
        (directory / f"{name}.oas").write_text("source")
        (directory / f"{name}.oad").write_text("compiled")
    monkeypatch.setattr(level_manifest, "read", lambda: SimpleNamespace(ids=["first", "second"]))
    def reusable(state, command):
        tank = state.stem.removeprefix("dream-")
        assert command == ["python3", "/src/scripts/build-aquarium-screensaver-levels.py", tank]
        return {Path("wfsource/source/oas") / f"{tank}.oad"}
    monkeypatch.setattr(schema_selection, "reusable_descriptors", reusable)
    assert view.required_for_profile("aquarium-dream") == {"first", "second"}
    monkeypatch.setattr(schema_selection, "reusable_descriptors",
                        lambda state, command: None if state.stem == "dream-second" else reusable(state, command))
    assert view.required_for_profile("aquarium-dream") is None


def test_aquarium_selected_tank_does_not_require_other_tanks(tmp_path, monkeypatch):
    import schema_selection
    import level_manifest
    from types import SimpleNamespace
    monkeypatch.chdir(tmp_path)
    directory = tmp_path / "wfsource/source/oas"
    directory.mkdir(parents=True)
    for name in ("actor", "platform", "plants"):
        (directory / f"{name}.oas").write_text("source")
        (directory / f"{name}.oad").write_text("compiled")
    monkeypatch.setattr(level_manifest, "read", lambda: SimpleNamespace(ids=["aquarium", "aquarium_plants"]))
    def reusable(state, command):
        assert state.stem == "tank-aquarium_plants"
        assert command == ["bash", "wflevels/aquarium_plants/build.sh"]
        return {Path("wfsource/source/oas/plants.oad")}
    monkeypatch.setattr(schema_selection, "reusable_descriptors", reusable)
    assert view.required_for_profile("aquarium:aquarium_plants") == {"actor", "platform", "plants"}
    assert view.required_for_profile("aquarium:unknown") is None


def test_view_accepts_its_generated_header_update(tmp_path, monkeypatch):
    source = tmp_path / "oas"
    source.mkdir()
    (source / "actor.oas").write_text("source")
    (source / "actor.ht").write_text("stale")
    cache = tmp_path / "cache"
    cache.mkdir()
    (cache / "actor.oad").write_text("generated")
    monkeypatch.setattr(view, "OAS", source)
    monkeypatch.setattr(view, "VIEWS", tmp_path / "views")
    monkeypatch.setattr(view.schema_cache, "CACHE", cache)
    monkeypatch.setattr(view.schema_cache, "update", lambda name: (source / "actor.ht").write_text("fresh"))
    result = view.prepare()
    assert (result / "actor.ht").read_text() == "fresh"
