import importlib.util
from pathlib import Path
import re
import pytest


ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("clock_dependencies", ROOT / "scripts/clock_dependencies.py")
deps = importlib.util.module_from_spec(spec)
spec.loader.exec_module(deps)


def test_monastery_about_art_dependencies():
    paths = deps.dependencies("monastery_village")
    assert ROOT / "scripts/about_art.py" in paths
    assert ROOT / "wflevels/monastery_village/about.py" in paths
    assert ROOT / "docs/plans/2026-12-02-himalayan-monastery-cuckoo-village/bridge-view.png" in paths


def test_all_clock_about_art_sources_are_build_dependencies():
    from clock_about import CARDS
    for clock, (_, _, artwork) in CARDS.items():
        paths = deps.dependencies(clock)
        assert ROOT / artwork in paths, clock
        assert ROOT / "scripts/about_art.py" in paths, clock
    for clock, artwork in {
        "midnight_painters": "docs/investigations/cuckoo-village-concepts/van-gogh-auvers.png",
        "bruegel_winter": "docs/plans/2026-12-20-bruegel-winter-village/bruegel-1565-rmfab-8724.jpg",
        "faery_garden": "docs/plans/2026-12-21-faery-garden/loading.png",
        "gnome_cuckoo_village": "docs/plans/2026-12-22-gnome-cuckoo-village/art/day.png",
        "walden_ducks": "wflevels/walden_ducks/art/about.png",
        "mexican_cuckoo_village": "docs/plans/2026-12-12-mexican-cuckoo-village/art/dusk.png",
        "train_loops": "docs/plans/2026-11-23-train-loops/concept-mockup.png",
        "monastery_village": "docs/plans/2026-12-02-himalayan-monastery-cuckoo-village/bridge-view.png",
        "iceland_cuckoo_village": "docs/plans/2026-12-02-icelandic-cuckoo-village/village-day.png",
        "mondriaan_cuckoo_village": "docs/plans/2026-12-19-mondriaan-cuckoo-village/beat.png",
    }.items():
        paths = deps.dependencies(clock)
        assert ROOT / artwork in paths, clock
        assert ROOT / "scripts/about_art.py" in paths, clock


def test_mondriaan_tracks_layout_numerals_and_solid_sky():
    names = {path.name for path in deps.dependencies("mondriaan_cuckoo_village")}
    assert {"layout.json", "dial_numerals.py", "zfight.py", "sky_dome.py"} <= names
    assert names.isdisjoint({"paint.png", "horizon.png"})


def test_bamboo_tracks_used_textures_not_unrelated_art():
    names = {path.name for path in deps.dependencies("bamboo_tipper_pond")}
    assert {"director.py", "maple_mesh.py", "tree.py", "trunk.py", "spray.py"} <= names
    assert {"sky_dome.py", "landscape.py", "planting.py", "scatter.py", "thicket.py"} <= names
    assert {"generate.py", "model.py", "water-source.png", "stone-grain-source.png"} <= names
    assert "stone-source.png" not in names
    assert "bamboo_tipper_pond.blend" not in names


def test_new_local_import_and_texture_are_discovered(tmp_path):
    directory = tmp_path / "wflevels/bamboo_tipper_pond"
    directory.mkdir(parents=True)
    (directory / "generate.py").write_text("import model\n")
    (directory / "model.py").write_text("TEXTURE = 'new.png'\n")
    names = {path.name for path in deps.dependencies("bamboo_tipper_pond", tmp_path)}
    assert {"generate.py", "model.py", "new.png"} <= names


def test_generated_asset_manifest_is_general_and_validated(tmp_path):
    directory = tmp_path / "wflevels/bamboo_tipper_pond"
    directory.mkdir(parents=True)
    (directory / "generate.py").write_text("TEXTURE = 'generated.png'\n")
    manifest = directory / "generated-assets.txt"
    manifest.write_text("# written before use\ngenerated.png\n")
    paths = deps.dependencies("bamboo_tipper_pond", tmp_path)
    assert manifest in paths
    assert directory / "generated.png" not in paths
    manifest.write_text("../elsewhere.png\n")
    with pytest.raises(ValueError, match="invalid generated asset"):
        deps.dependencies("bamboo_tipper_pond", tmp_path)


def test_cross_level_and_nested_authored_assets_are_tracked():
    tide = deps.dependencies("tide_harbour")
    assert ROOT / "wflevels/tide_harbour/fonts/NotoSansThai-Bold.ttf" in tide
    assert ROOT / "wflevels/tide_harbour/tide_constants.json" in tide
    assert ROOT / "wflevels/hour_tree/hour_tree_art.blend" in deps.dependencies("hour_tree")
    # Moon Lantern once borrowed the tourbillon's brass, and a new tourbillon texture set repainted it.
    moon = deps.dependencies("moon_lantern")
    assert ROOT / "wflevels/moon_lantern/brass-source.png" in moon
    assert not [p for p in moon if ROOT / "wflevels/triple_axis_tourbillon" in p.parents]
    # The tourbillon's shipped pictures: an edited one has to rebuild the clock.
    tourbillon = deps.dependencies("triple_axis_tourbillon")
    for name in ("bandout", "bandmid", "bandin", "geara", "gearb", "gearc", "geard", "balwheel", "dialface", "plate",
                 "leather", "armface", "bearcap", "brass"):
        assert ROOT / f"wflevels/triple_axis_tourbillon/{name}-source.png" in tourbillon, name
    cuckoo = deps.dependencies("cuckoo_village")
    assert ROOT / "wflevels/cuckoo_village/alpine-panorama-source.png" in cuckoo
    assert ROOT / "wflevels/cuckoo_village/alpine-night-source.png" not in cuckoo
    assert ROOT / "wflevels/dutch_cuckoo_village/houses-atlas.png" in deps.dependencies("dutch_cuckoo_village")
    assert ROOT / "wflevels/monastery_village/yak.png" not in deps.dependencies("monastery_village")
    assert ROOT / "wflevels/monastery_village/yak-index.png" not in deps.dependencies("monastery_village")
    assert ROOT / "wflevels/monastery_village/yak_coats.json" in deps.dependencies("monastery_village")


def test_every_audited_generator_has_a_real_entrypoint():
    manifest = (ROOT / "wflevels/clocks-menu.manifest").read_text()
    roster = set(re.findall(r"^level ([a-z0-9_]+)-standalone\.iff", manifest, re.M))
    assert set(deps.ENTRYPOINTS) == roster
    for name, entrypoints in deps.ENTRYPOINTS.items():
        paths = deps.dependencies(name)
        for entrypoint in entrypoints:
            assert ROOT / "wflevels" / name / entrypoint in paths


def test_dutch_director_tracks_shared_cuckoo_forth():
    paths = deps.dependencies("dutch_cuckoo_village")
    assert ROOT / "wflevels/cuckoo_village/forth.py" in paths
    assert ROOT / "wflevels/cuckoo_village/timeline.py" in paths


def test_iceland_tracks_season_sky_and_about_art():
    paths = deps.dependencies("iceland_cuckoo_village")
    for relative in (
        "wflevels/iceland_cuckoo_village/seasonal.py",
        "wflevels/clock_common/sky_dome.py",
        "wflevels/iceland_cuckoo_village/iceland-panorama-source.png",
        "wflevels/iceland_cuckoo_village/about.py",
        "scripts/about_art.py",
        "docs/plans/2026-12-02-icelandic-cuckoo-village/village-day.png",
    ):
        assert ROOT / relative in paths


def test_monastery_tracks_shared_cloth_modules():
    paths = deps.dependencies("monastery_village")
    for name in ("cloth_strings.py", "cloth_texture.py"):
        assert ROOT / "docs/howto/cuckoo-clock-village/cloth" / name in paths


def test_iceland_asset_changes_invalidate_build_node(tmp_path):
    import shutil
    import sys
    sys.path.insert(0, str(ROOT / "scripts"))
    import build_node

    for source in deps.dependencies("iceland_cuckoo_village"):
        if not source.exists():
            continue  # Optional flag files are tracked even when absent.
        destination = tmp_path / source.relative_to(ROOT)
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, destination)
    output = tmp_path / "out"
    command = [sys.executable, "-c", "from pathlib import Path; import sys; Path(sys.argv[1]).write_text('built')", str(output)]

    def build():
        return build_node.run(tmp_path / "state.json", deps.dependencies("iceland_cuckoo_village", tmp_path),
                              [output], command, [])

    assert build()
    assert not build()
    for relative in ("wflevels/iceland_cuckoo_village/seasonal.py",
                     "wflevels/clock_common/sky_dome.py",
                     "docs/plans/2026-12-02-icelandic-cuckoo-village/village-day.png"):
        path = tmp_path / relative
        path.write_bytes(path.read_bytes() + b"\n")
        assert build(), relative
        assert not build(), relative


def test_unknown_import_fails_closed(tmp_path):
    directory = tmp_path / "wflevels/bamboo_tipper_pond"
    directory.mkdir(parents=True)
    (directory / "generate.py").write_text("import mysterious_new_module\n")
    with pytest.raises(ValueError, match="not audited"):
        deps.dependencies("bamboo_tipper_pond", tmp_path)


def test_dynamic_import_is_followed_or_rejected(tmp_path):
    directory = tmp_path / "wflevels/bamboo_tipper_pond"
    directory.mkdir(parents=True)
    entry = directory / "generate.py"
    entry.write_text("module = __import__('new_module')\n")
    module = directory / "new_module.py"
    module.write_text("VALUE = 1\n")
    assert module in deps.dependencies("bamboo_tipper_pond", tmp_path)
    entry.write_text("module = __import__(variable_name)\n")
    with pytest.raises(ValueError, match="dynamically computed import"):
        deps.dependencies("bamboo_tipper_pond", tmp_path)
    entry.write_text("from . import new_module\n")
    with pytest.raises(ValueError, match="relative import"):
        deps.dependencies("bamboo_tipper_pond", tmp_path)


def test_dutch_shared_forth_change_invalidates_its_node(tmp_path):
    import sys
    sys.path.insert(0, str(ROOT / "scripts"))
    import build_node
    directory = tmp_path / "wflevels/dutch_cuckoo_village"
    shared = tmp_path / "wflevels/cuckoo_village"
    directory.mkdir(parents=True)
    shared.mkdir(parents=True)
    (directory / "generate.py").write_text("import director\n")
    (directory / "director.py").write_text("import forth\n")
    forth = shared / "forth.py"
    forth.write_text("VERSION = 1\n")
    output, count = tmp_path / "out", tmp_path / "count"
    command = [sys.executable, "-c", "from pathlib import Path; import sys; "
               "o,c=map(Path,sys.argv[1:]); o.write_text('built'); "
               "c.write_text(c.read_text()+'x' if c.exists() else 'x')", str(output), str(count)]
    def build():
        return build_node.run(tmp_path / "state.json", deps.dependencies("dutch_cuckoo_village", tmp_path),
                              [output], command, [])
    assert build()
    assert not build()
    forth.write_text("VERSION = 2\n")
    assert build()
    assert count.read_text() == "xx"


def test_corolla_tracks_artwork_not_its_generated_petal_images():
    paths = deps.dependencies("corolla_gauge")
    directory = ROOT / "wflevels/corolla_gauge"
    assert directory / "petal-basal-v2-source.png" in paths
    assert directory / "generated-assets.txt" in paths
    for name in ("petal-rose-index.png", "petal-ivory-index.png",
                 "petal-rose-fold-index.png", "petal-ivory-fold-index.png"):
        assert directory / name not in paths


def test_water_module_is_tracked_by_every_level_that_imports_it():
    # The shared water module (docs/howto/cuckoo-clock-village/water/water.py) feeds three clocks; a change to it
    # must rebuild them, and an unaudited import makes `task clocks-update` fail for every clock after it.
    for clock in ("lantern_bridge", "dutch_cuckoo_village", "monastery_village"):
        assert ROOT / "docs/howto/cuckoo-clock-village/water/water.py" in deps.dependencies(clock), clock


def test_smoke_module_is_tracked_by_gompa():
    # Cloudgate Gompa builds its smoke cards, cloud sea and snow and poses its smoke and snow with the shared smoke
    # module (docs/howto/cuckoo-clock-village/smoke-and-translucency/translucency.py); a change to it rebuilds Gompa.
    assert (ROOT / "docs/howto/cuckoo-clock-village/smoke-and-translucency/translucency.py"
            in deps.dependencies("monastery_village"))


def test_dial_module_is_tracked_by_every_level_that_imports_it():
    # The German village (bavaria.py) and Yule Lads' Cove (numerals.py, scene.digits) build their dial labels with the
    # shared dial module (docs/howto/cuckoo-clock-village/numerals-and-dial/dial_numerals.py); a change to it must
    # rebuild both, and an unaudited import makes `task clocks-update` fail.
    for clock in ("cuckoo_village", "iceland_cuckoo_village"):
        assert (ROOT / "docs/howto/cuckoo-clock-village/numerals-and-dial/dial_numerals.py"
                in deps.dependencies(clock)), clock


def test_the_standalone_wrapper_is_a_build_dependency():
    """It holds the level's memory sizes. Without it here a raised arena was never built in (Hour Tree, 2026-12-15)."""
    for clock in deps.ENTRYPOINTS:
        assert ROOT / f"wflevels/{clock}/{clock}-standalone.iff.txt" in deps.dependencies(clock), clock


def test_every_clock_of_the_roster_has_an_audited_source_set():
    """`clocks-levels.sh update` refuses a clock whose generators import a module the audit does not know. It refused six
    after day_night and season_calendar arrived on 2026-12-18 (found by the levels census, 2026-12-19)."""
    ids = [line.split()[1].removesuffix("-standalone.iff") for line in (ROOT / "wflevels/clocks-menu.manifest").read_text().splitlines()
           if line.startswith("level ")]
    assert len(ids) >= 19
    for clock in ids:
        assert deps.dependencies(clock), clock


def test_corolla_declares_the_palette_json_its_build_writes():
    """palette_assets.py writes tulip-palettes.json while the build runs; listed as an input instead, it made the update fail
    'inputs changed while the command was running' in every fresh tree."""
    declared = (ROOT / "wflevels/corolla_gauge/generated-assets.txt").read_text().split()
    assert "tulip-palettes.json" in declared
    assert ROOT / "wflevels/corolla_gauge/tulip-palettes.json" not in deps.dependencies("corolla_gauge")


def test_the_check_exports_everything_the_audit_says_a_clock_reads():
    """`clocks-levels.sh check` rebuilds in a copy made from a list of committed paths. A shared module a generator imports
    but the list lacks stops the rebuild with ModuleNotFoundError (season_calendar did, 2026-12-19), so every audited
    dependency of every clock must be covered by the static list, the per-clock folders or the About art the script adds."""
    import subprocess
    script = (ROOT / "scripts/clocks-levels.sh").read_text()
    array = re.search(r"INPUTS=\((.*?)\n\)", script, re.S).group(1)
    exported = {token for token in re.findall(r"(?<![\w:])([\w./-]+)(?=\s|$)", array) if "/" in token or token in ("wftools", "scripts", "docker")}
    exported |= {"wfsource/source", "docs/plans/2026-12-02-himalayan-monastery-cuckoo-village/bridge-view.png",
                 "docs/plans/2026-11-23-train-loops/concept-mockup.png"}
    ids = [line.split()[1].removesuffix("-standalone.iff") for line in (ROOT / "wflevels/clocks-menu.manifest").read_text().splitlines()
           if line.startswith("level ")]
    exported |= {f"wflevels/{clock}" for clock in ids}
    from clock_about import CARDS
    exported |= {artwork for _, _, artwork in CARDS.values()}
    missing = []
    for clock in ids:
        for path in deps.dependencies(clock):
            try:
                rel = path.relative_to(ROOT).as_posix()
            except ValueError:
                continue                                  # system fonts and the like
            if not any(rel == item or rel.startswith(item + "/") for item in exported):
                missing.append(f"{rel} (read by {clock})")
    assert not missing, "not exported by clocks-levels.sh check: " + ", ".join(sorted(set(missing)))


def test_mirror_cove_tracks_shared_birds():
    paths = set(deps.dependencies("walden_pond"))
    # mesh.flags is an optional input for all clocks.
    assert not [p for p in paths if p.name != "mesh.flags" and not p.is_file()]
    for name in ("walden-ducks.blend", "walden-ducks-atlas.png", "models.json"):
        assert ROOT / "wflevels/walden_duck_assets" / name in paths
    for name in ("generate.py", "timeline.py", "cove.py", "stage.py"):
        assert ROOT / "wflevels/walden_ducks" / name in paths
    assert ROOT / "wflevels/walden_pond/walden-ducks-atlas.png" not in paths
