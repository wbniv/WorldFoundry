import importlib.util
from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("tank_dependencies", ROOT / "scripts/tank_dependencies.py")
deps = importlib.util.module_from_spec(spec)
spec.loader.exec_module(deps)


def names(tank):
    return {path.name for path in deps.dependencies(tank)}


def test_tank_specific_forth_assets_do_not_invalidate_unrelated_tanks():
    assert "fish_motion.fth" in names("aquarium_betta")
    assert "jelly_motion.fth" not in names("aquarium_betta")
    assert "jelly_motion.fth" in names("aquarium_jellyfish")
    assert "fish_motion.fth" not in names("aquarium_jellyfish")
    assert "lionfish_feeding.fth" in names("aquarium_lionfish")
    assert "lionfish_feeding.fth" not in names("aquarium_betta")
    assert "seahorse_behaviour.fth" in names("aquarium_plants")
    assert "seahorse_behaviour.fth" not in names("planted_tank_screensaver")
    assert "planted_cycle.fth" in names("planted_tank_screensaver")
    assert "planted_cycle.fth" not in names("aquarium_plants")


def test_new_local_import_is_discovered_before_caching(tmp_path):
    common = tmp_path / "aquarium_tanks"
    common.mkdir()
    (common / "generate.py").write_text("import helper\n")
    (common / "helper.py").write_text("ASSET = 'detail.fth'\n")
    (common / "detail.fth").write_text("first")
    assert {"generate.py", "helper.py", "detail.fth"} <= {p.name for p in deps.dependencies("aquarium_betta", common)}
    (common / "generate.py").write_text("import helper\nimport new_piece\n")
    (common / "new_piece.py").write_text("VALUE = 1\n")
    assert "new_piece.py" in {p.name for p in deps.dependencies("aquarium_betta", common)}


def test_changed_kind_requires_a_dependency_audit(tmp_path):
    common = tmp_path / "aquarium_tanks"
    common.mkdir()
    (common / "generate.py").write_text("pass\n")
    config = tmp_path / "aquarium_betta/config.py"
    config.parent.mkdir()
    config.write_text("KIND = 'lionfish'\n")
    with pytest.raises(ValueError, match="audit tank dependencies"):
        deps.dependencies("aquarium_betta", common)


def test_shared_tank_generator_rejects_unaudited_imports(tmp_path):
    common = tmp_path / "aquarium_tanks"
    common.mkdir()
    generator = common / "generate.py"
    generator.write_text("import missing_helper\n")
    with pytest.raises(ValueError, match="missing_helper.*not audited"):
        deps.dependencies("aquarium_betta", common)
    generator.write_text("__import__(variable)\n")
    with pytest.raises(ValueError, match="dynamically computed import"):
        deps.dependencies("aquarium_betta", common)
    generator.write_text("import importlib.util\nimportlib.util.spec_from_file_location('x', variable)\n")
    with pytest.raises(ValueError, match="file-based import"):
        deps.dependencies("aquarium_betta", common)


def test_shrimp_tracks_used_sources_not_generated_or_unrelated_assets(tmp_path):
    tank = tmp_path / "aquarium_blue_shrimp"
    tank.mkdir()
    (tank / "blender_create_aquarium_blue_shrimp.py").write_text(
        "import geometry\nscript = 'shrimp.fth'\ntexture = 'blue_jelly.tga'\n"
    )
    (tank / "geometry.py").write_text("import detail\n")
    (tank / "detail.py").write_text("value = 1\n")
    (tank / "unused.png").write_bytes(b"unused")
    found = {p.name for p in deps.shrimp_dependencies(tank)}
    assert {"geometry.py", "detail.py", "shrimp.fth"} <= found
    assert "blue_jelly.tga" not in found
    assert "unused.png" not in found


def test_standalone_tank_imports_must_be_audited(tmp_path):
    tank = tmp_path / "aquarium_blue_shrimp"
    tank.mkdir()
    entry = tank / "blender_create_aquarium_blue_shrimp.py"
    entry.write_text("import missing_local_helper\n")
    with pytest.raises(ValueError, match="missing_local_helper.*not audited"):
        deps.shrimp_dependencies(tank)
    entry.write_text("__import__(computed_name)\n")
    with pytest.raises(ValueError, match="dynamically computed import"):
        deps.shrimp_dependencies(tank)
    entry.write_text("import helper\n")
    (tank / "helper.py").write_text("VALUE = 1\n")
    assert tank / "helper.py" in deps.shrimp_dependencies(tank)


def test_sea_stars_rejects_new_unaudited_reef_import(tmp_path):
    tank = tmp_path / "aquarium_sea_stars"
    tank.mkdir()
    entry = tank / "generate.py"
    entry.write_text("from reef.rockscape import rock_blob\n")
    assert entry in deps.local_python_dependencies(tank, ("generate.py",), set())
    entry.write_text("from reef.new_module import data\n")
    with pytest.raises(ValueError, match="reef import.*not audited"):
        deps.local_python_dependencies(tank, ("generate.py",), set())


def test_tank_local_inputs_include_authored_files_but_not_generated_assets(tmp_path):
    betta = {p.name for p in deps.local_dependencies("aquarium_betta", tmp_path)}
    plants = {p.name for p in deps.local_dependencies("aquarium_plants", tmp_path)}
    assert {"config.py", "detailed_model.py", "fin_motion.fth"} <= betta
    assert "leaf_surfaces.tga" in plants
    assert "leaf-surfaces-source.png" not in plants  # tracked by the atlas node
    assert "urchin_surfaces.tga" not in plants  # generated during the level build


def test_betta_detailed_model_follows_local_imports(tmp_path):
    common = tmp_path / "aquarium_tanks"
    common.mkdir()
    (common / "generate.py").write_text("pass\n")
    tank = tmp_path / "aquarium_betta"
    tank.mkdir()
    (tank / "detailed_model.py").write_text("import detail_helper\n")
    helper = tank / "detail_helper.py"
    helper.write_text("VALUE = 1\n")
    assert helper in deps.dependencies("aquarium_betta", common)


def test_reef_follows_package_imports_for_both_styles(tmp_path):
    reef = tmp_path / "aquarium_thai_reef"
    (reef / "reef").mkdir(parents=True)
    (reef / "generate.py").write_text("from reef.geometry import build\nfrom reef import atlas\n")
    (reef / "reef/__init__.py").write_text("")
    (reef / "reef/geometry.py").write_text("from . import rocks\n")
    (reef / "reef/rocks.py").write_text("value = 1\n")
    (reef / "reef/atlas.py").write_text("value = 2\n")
    (reef / "reef/unused.py").write_text("value = 3\n")
    for tank in ("aquarium_thai_reef", "aquarium_thai_reef_anime"):
        found = deps.reef_dependencies(tank, tmp_path)
        assert {"geometry.py", "rocks.py", "atlas.py"} <= {p.name for p in found}
        assert reef / "reef/unused.py" not in found
        assert tmp_path / tank / "textile.flags" in found


def test_reef_missing_import_fails_closed(tmp_path):
    reef = tmp_path / "aquarium_thai_reef"
    (reef / "reef").mkdir(parents=True)
    (reef / "generate.py").write_text("from reef import new_module\n")
    (reef / "reef/__init__.py").write_text("")
    with pytest.raises(FileNotFoundError, match="new_module"):
        deps.reef_dependencies("aquarium_thai_reef", tmp_path)
    (reef / "generate.py").write_text("import local_helper\n")
    helper = reef / "local_helper.py"
    helper.write_text("VALUE = 1\n")
    assert helper in deps.reef_dependencies("aquarium_thai_reef", tmp_path)
    helper.write_text("import missing_local\n")
    with pytest.raises(ValueError, match="missing_local.*not audited"):
        deps.reef_dependencies("aquarium_thai_reef", tmp_path)


def test_arowana_tracks_cross_directory_python_imports():
    found = set(deps.dependencies("aquarium_arowana"))
    assert ROOT / "wflevels/aquarium_arowana/pigment.py" in found
    assert ROOT / "wflevels/aquarium_arowana/textile.flags" in found
    assert ROOT / "wflevels/aquarium/clownfish.py" in found
    assert ROOT / "wflevels/aquarium/aquarium_constants.py" in found


def test_arowana_follows_new_shared_model_import(tmp_path):
    levels = tmp_path / "wflevels"
    shared = levels / "aquarium_tanks"
    shared.mkdir(parents=True)
    (shared / "arowana.py").write_text("import new_shared_model\n")
    helper = shared / "new_shared_model.py"
    helper.write_text("VALUE = 1\n")
    assert helper in deps.arowana_shared_dependencies(levels)
    helper.write_text("import missing_helper\n")
    with pytest.raises(ValueError, match="missing_helper.*not audited"):
        deps.arowana_shared_dependencies(levels)


def test_aquarium_family_uses_only_relevant_fish_sources(monkeypatch):
    for name in ("AQUARIUM_FOLLOWER_ASSET", "AQUARIUM_SCHOOL_N", "AQUARIUM_SCHOOL_BENCH"):
        monkeypatch.delenv(name, raising=False)
    clown = set(deps.dependencies("aquarium"))
    barb = set(deps.dependencies("aquarium_tiger_barbs"))
    discus = set(deps.dependencies("aquarium_discus"))
    photo = ROOT / "wflevels/aquarium/art/tiger-barb-source.png"
    master = ROOT / "wflevels/discus_asset/wild-brown.png"
    school = ROOT / "wflevels/aquarium/school.fth"
    assert photo in barb and photo not in clown and photo not in discus
    assert master in discus and master not in clown and master not in barb
    assert school not in clown and school in barb and school in discus
    monkeypatch.setenv("AQUARIUM_SCHOOL_N", "3")
    assert school in deps.dependencies("aquarium")
    monkeypatch.setenv("AQUARIUM_FOLLOWER_ASSET", "barb_mesh")
    assert photo in deps.dependencies("aquarium")
    monkeypatch.setenv("AQUARIUM_SCHOOL_N", "0")
    assert photo not in deps.dependencies("aquarium")


def test_aquarium_family_follows_new_imports_and_rejects_unknown(tmp_path, monkeypatch):
    for name in ("AQUARIUM_FOLLOWER_ASSET", "AQUARIUM_SCHOOL_N", "AQUARIUM_SCHOOL_BENCH"):
        monkeypatch.delenv(name, raising=False)
    levels = tmp_path / "wflevels"
    source = levels / "aquarium"
    source.mkdir(parents=True)
    generator = source / "blender_create_aquarium.py"
    generator.write_text("import new_helper\n")
    helper = source / "new_helper.py"
    helper.write_text("VALUE = 1\n")
    assert helper in deps.aquarium_family_dependencies("aquarium", levels)
    generator.write_text("import missing_helper\n")
    with pytest.raises(ValueError, match="missing_helper.*not audited"):
        deps.aquarium_family_dependencies("aquarium", levels)
    generator.write_text("import importlib\nimportlib.import_module(variable)\n")
    with pytest.raises(ValueError, match="dynamic import is not audited"):
        deps.aquarium_family_dependencies("aquarium", levels)
