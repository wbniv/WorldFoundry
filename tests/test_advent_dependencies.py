import importlib.util
from pathlib import Path
import subprocess

import pytest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("advent_dependencies", ROOT / "scripts/advent_dependencies.py")
deps = importlib.util.module_from_spec(spec)
spec.loader.exec_module(deps)
GEN = "wflevels/advent_24_buildings"


def tree(tmp_path, generator, **files):
    """A scratch repository with the generator at its real path and extra files beside it."""
    directory = tmp_path / GEN
    (directory / "textures/src").mkdir(parents=True)
    (tmp_path / "wflevels/clock_common").mkdir(parents=True)
    (tmp_path / GEN / "blender_create_advent_24_buildings.py").write_text(generator)
    for name, text in files.items():
        path = tmp_path / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
    return tmp_path


def test_generator_modules_and_shared_blender_module_are_inputs():
    names = {path.relative_to(ROOT).as_posix() for path in deps.dependencies("app")}
    assert {f"{GEN}/{n}.py" for n in ("blender_create_advent_24_buildings", "layout", "buildings", "surprises", "forth")} <= names
    assert "wflevels/clock_common/sky_dome.py" in names


def test_timeline_is_the_vm_reference_and_not_a_build_input():
    names = {path.name for path in deps.dependencies("app")}
    assert "timeline.py" not in names


def test_named_textures_are_inputs_and_unnamed_art_is_not():
    names = {path.name for path in deps.dependencies("dream")}
    assert {"winter-sky.png", "stone-concept.png", "tower-lit-concept.png", "tower-unlit-concept.png"} <= names
    on_disk = {p.name for p in (ROOT / GEN / "textures/src").glob("*.png")}
    named = {n for n in names if n.endswith(".png")}
    assert named <= on_disk and len(named) >= 50


def test_each_mode_adds_only_its_own_level_files():
    app = {path.relative_to(ROOT).as_posix() for path in deps.dependencies("app")}
    dream = {path.relative_to(ROOT).as_posix() for path in deps.dependencies("dream")}
    for name, own, other in (("advent_24_buildings", app, dream), ("advent_24_buildings_screensaver", dream, app)):
        for leaf in ("build.sh", "textile.flags", f"{name}-standalone.iff.txt"):
            assert f"wflevels/{name}/{leaf}" in own
            assert f"wflevels/{name}/{leaf}" not in other
    assert not any(p.endswith((".lev", ".blend", "actor-map.json")) for p in app | dream)


def test_outputs_cover_engine_files_and_committed_generator_outputs():
    assert [p.relative_to(ROOT).as_posix() for p in deps.outputs("dream")] == [
        "wflevels/advent_24_buildings_screensaver.iff",
        "wflevels/advent_24_buildings_screensaver-standalone.iff",
        "wflevels/advent_24_buildings_screensaver/advent_24_buildings_screensaver.lev",
        "wflevels/advent_24_buildings_screensaver/advent_24_buildings_screensaver.blend",
        "wflevels/advent_24_buildings_screensaver/actor-map.json",
    ]


def test_a_new_local_import_and_texture_are_discovered(tmp_path):
    root = tree(tmp_path, "import model\n", **{f"{GEN}/model.py": "ART = 'new.png'\n", f"{GEN}/textures/src/new.png": "x"})
    names = {p.name for p in deps.source_dependencies(root)}
    assert {"blender_create_advent_24_buildings.py", "model.py", "new.png"} <= names


def test_cli_only_branch_of_an_imported_module_is_skipped(tmp_path):
    root = tree(tmp_path, "import model\n", **{f"{GEN}/model.py": "if __name__ == '__main__':\n    import other\n"})
    (root / GEN / "other.py").write_text("")
    assert "other.py" not in {p.name for p in deps.source_dependencies(root)}


def test_unaudited_import_is_refused(tmp_path):
    root = tree(tmp_path, "import some_unknown_package\n")
    with pytest.raises(ValueError, match="some_unknown_package"):
        deps.source_dependencies(root)


def test_missing_named_texture_is_refused(tmp_path):
    root = tree(tmp_path, "T = 'absent.png'\n")
    with pytest.raises(FileNotFoundError, match="absent.png"):
        deps.source_dependencies(root)


@pytest.mark.parametrize("expression", ["f'{name}-lit.png'", "name + '-lit.png'", "'%s-lit.png' % name", "'{}-lit.png'.format(name)"])
def test_asset_names_built_at_run_time_are_refused(tmp_path, expression):
    root = tree(tmp_path, f"name = 'x'\nT = {expression}\n")
    with pytest.raises(ValueError, match="built at run time"):
        deps.source_dependencies(root)


def test_unknown_mode_is_refused():
    with pytest.raises(ValueError, match="unknown Advent mode"):
        deps.dependencies("screensaver")


def test_cli_lists_repo_relative_paths():
    result = subprocess.run(["python3", str(ROOT / "scripts/advent_dependencies.py"), "inputs", "app"],
                            check=True, capture_output=True, text=True)
    assert f"{GEN}/layout.py" in result.stdout.splitlines()


def test_script_help_and_syntax():
    script = ROOT / "scripts/advent-levels.sh"
    assert subprocess.run(["bash", "-n", str(script)]).returncode == 0
    out = subprocess.run(["bash", str(script), "-h"], check=True, capture_output=True, text=True).stdout
    assert "update|pack-release" in out


def test_update_refuses_probe_knobs():
    script = ROOT / "scripts/advent-levels.sh"
    result = subprocess.run(["bash", str(script), "update"], capture_output=True, text=True,
                            env={"PATH": "/usr/bin:/bin", "ADVENT_SHOW_FPS": "1"})
    assert result.returncode != 0 and "ADVENT_SHOW_FPS" in result.stderr


def test_the_traced_window_table_is_an_input():
    names = {path.name for path in deps.dependencies("app")} | {path.name for path in deps.dependencies("dream")}
    assert "windows.json" in names
