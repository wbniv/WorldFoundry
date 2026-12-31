"""scripts/level_producers.py, levels-build.py and levels-check.py: the producer map accounts for
every tracked level, the D2 list parses, and the tracked-level guard names a stray level.
Plan: docs/plans/2026-12-18-stop-tracking-built-levels.md, Phase 2."""
import importlib.util
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import level_producers as lp  # noqa: E402


def load(name, file):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / file)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


build = load("levels_build", "levels-build.py")
check = load("levels_check", "levels-check.py")


def tracked_levels():
    out = subprocess.run(["git", "ls-files", "*.iff"], cwd=ROOT, check=True, capture_output=True, text=True).stdout
    return {p for p in out.split() if lp.is_level_file(p)}


def test_every_tracked_level_is_built_or_listed():
    plan, _ = lp.build_plan(ROOT)
    outputs = [o for p in plan for o in p["outputs"]]
    listed = set(lp.read_tracked_list(ROOT))
    assert len(outputs) == len(set(outputs)), "two producers write the same level file"
    assert not set(outputs) & listed, "a listed (D2) level is also built"
    assert tracked_levels() - set(outputs) - listed == set(), "tracked level with no producer and not listed"
    assert listed - tracked_levels() == set(), "listed in wflevels/tracked-levels.txt but not tracked"


def test_listed_producers_are_skipped_with_a_reason():
    plan, skipped = lp.build_plan(ROOT)
    names = {p["name"] for p in plan}
    reasons = dict(skipped)
    for name in ("blender:moon_site01", "blender:condo_639_640", "wflevels/baseline/build.py", "build-level:basic"):
        assert name not in names
        assert reasons[name].startswith("wflevels/tracked-levels.txt: ")
    assert "advent" in reasons and "advent" not in names


def test_kind_of_level_files():
    assert lp.is_level_file("wflevels/dome.iff")
    assert lp.is_level_file("wflevels/qbert_practice/qbert_practice-standalone.iff")
    assert not lp.is_level_file("wflevels/clocks-cd.iff")
    assert not lp.is_level_file("wflevels/dome/dome_shell.iff")
    assert not lp.is_level_file("wfsource/levels.src/cube/cube.iff")


@pytest.mark.parametrize("text, error", [
    ("wflevels/a.iff\n", "expected `PATH  # reason`"),
    ("wflevels/a.iff  #\n", "expected `PATH  # reason`"),
    ("wflevels/a.iff  # x\nwflevels/a.iff  # y\n", "listed twice"),
])
def test_tracked_list_rejects_bad_lines(text, error):
    with pytest.raises(ValueError, match=error):
        lp.parse_tracked_list(text)


def test_tracked_list_comments_and_reasons():
    assert lp.parse_tracked_list("# head\n\nwflevels/a.iff  # no producer\n") == {"wflevels/a.iff": "no producer"}


def test_node_inputs_leave_out_built_files_and_keep_the_lev_only_for_build_level():
    plan, _ = lp.build_plan(ROOT)
    dome = next(p for p in plan if p["name"] == "blender:dome")
    inputs = {str(p) for p in build.node_inputs(ROOT, dome)}
    assert "wflevels/dome/blender_dome.py" in inputs
    assert "scripts/level-build.sh" in inputs and "wftools/levcomp-rs/target/release/levcomp" in inputs
    assert not {i for i in inputs if i.endswith((".iff", ".lvl", ".lev", ".blend")) or "/Room0." in i or "/Perm." in i}
    assert "wflevels/dome/dome.ini" not in inputs
    assert "wflevels/dome/dome.iff.txt" not in inputs
    assert "wflevels/dome/dome-standalone.iff.txt" in inputs
    fallback = next(p for p in plan if p["name"] == "build-level:mm_practice")
    assert "wflevels/mm_practice/mm_practice.lev" in {str(p) for p in build.node_inputs(ROOT, fallback)}


def git(repo, *args):
    subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", *args], cwd=repo, check=True,
                   capture_output=True)


def test_guard_names_a_tracked_level_that_is_ignored_and_not_listed(tmp_path):
    (tmp_path / "wflevels").mkdir()
    for name in ("a.iff", "b.iff", "c-cd.iff"):
        (tmp_path / "wflevels" / name).write_bytes(b"x")
    (tmp_path / "wflevels/tracked-levels.txt").write_text("wflevels/b.iff  # no producer\n")
    git(tmp_path, "init", "-q")
    git(tmp_path, "add", ".")
    git(tmp_path, "commit", "-q", "-m", "levels tracked, no ignore rule yet")
    sha = subprocess.run(["git", "rev-parse", "HEAD"], cwd=tmp_path, capture_output=True, text=True).stdout.strip()
    assert check.guard(tmp_path, sha) == []          # before step 6: tracked on purpose
    (tmp_path / ".gitignore").write_text("wflevels/*.iff\n")
    git(tmp_path, "add", ".gitignore")
    git(tmp_path, "commit", "-q", "-m", "step 6's ignore rule")
    sha = subprocess.run(["git", "rev-parse", "HEAD"], cwd=tmp_path, capture_output=True, text=True).stdout.strip()
    problems = check.guard(tmp_path, sha)
    assert len(problems) == 1 and "wflevels/a.iff" in problems[0]
    (tmp_path / "wflevels/tracked-levels.txt").write_text("wflevels/b.iff  # no producer\nwflevels/gone.iff  # x\n")
    git(tmp_path, "commit", "-q", "-am", "stale list entry")
    sha = subprocess.run(["git", "rev-parse", "HEAD"], cwd=tmp_path, capture_output=True, text=True).stdout.strip()
    assert any("not tracked: wflevels/gone.iff" in p for p in check.guard(tmp_path, sha))


def test_snowgoons_producers_run_before_the_rosters_that_read_their_folder():
    plan, _ = lp.build_plan(ROOT)
    order = [p["name"] for p in plan]
    for first in lp.SETTLE_FIRST:
        assert order.index(first) < order.index("aquarium") and order.index(first) < order.index("clocks")


def test_rosters_own_midnight_painters_and_seahorse_grid():
    plan, _ = lp.build_plan(ROOT)
    for level, owner in (("midnight_painters", "clocks"), ("seahorse_grid", "aquarium")):
        assert [p["name"] for p in plan if level in p["levels"]] == [owner]


def test_a_link_to_a_piece_the_producer_writes_is_not_an_input():
    # wflevels/mm_practice_blender/player.iff links to wflevels/mm_practice/player.iff, which the
    # mm_practice_blender build rewrites; as an input it failed the build with "build inputs changed
    # while the command was running" (2026-12-19).
    plan, _ = lp.build_plan(ROOT)
    prod = next(p for p in plan if p["name"] == "blender:mm_practice_blender")
    assert (ROOT / "wflevels/mm_practice_blender/player.iff").is_symlink()
    assert "wflevels/mm_practice_blender/player.iff" not in {str(p) for p in build.node_inputs(ROOT, prod)}


EXCLUDED = lp.EXCLUDED_DOCS


def test_docs_inputs_cover_what_the_audits_and_the_about_cards_read():
    # Local CI's sparse clone leaves out EXCLUDED; a level build that reads a file there fails in CI
    # and nowhere else (2026-12-20: the tanks' About art, built from ART + name at run time).
    listed = set(lp.docs_inputs(ROOT))
    audited = {p for p in lp.audited_reads(ROOT) if p.startswith(EXCLUDED)}
    assert audited and audited <= listed, sorted(audited - listed)
    for script in ("aquarium_about", "clock_about"):
        cards = load(script, f"{script}.py").CARDS
        art = {path for *_, path in cards.values() if path.startswith(EXCLUDED)}
        assert art <= listed, (script, sorted(art - listed))


def test_docs_inputs_cover_every_plan_module_a_level_imports():
    # wflevels/mexican_cuckoo_village/layout.py and the Midnight Painters import layout_data from
    # their plan's folder after a sys.path insert (2026-12-20: ModuleNotFoundError in local CI).
    listed = set(lp.docs_inputs(ROOT))
    for layout in ("mexican_cuckoo_village", "midnight_painters"):
        text = (ROOT / "wflevels" / layout / "layout.py").read_text()
        folders = {m for m in __import__("re").findall(r"docs/plans/[A-Za-z0-9_.-]+", text) if (ROOT / m).is_dir()}
        assert folders, layout
        for folder in folders:
            modules = {str(p.relative_to(ROOT)) for p in (ROOT / folder).glob("*.py")}
            assert modules and modules <= listed, (layout, sorted(modules - listed))


def test_select_individual_levels_and_prerequisites():
    graph = build.level_graph
    plan, _ = lp.build_plan(ROOT)
    selection = graph.resolve(ROOT, plan, ["aquarium", "style_flat_anime", "walden_pond"])
    assert [p["levels"] for p in selection] == [
        ["aquarium"], ["aquarium_thai_reef_anime"], ["style_geom_anime"], ["style_flat_anime"], ["walden_pond"]]
    assert selection[0]["command"][-2:] == ["update", "aquarium"]
    assert selection[-1]["command"][-2:] == ["update", "walden_pond"]
    assert "--only style_flat_anime" in selection[-2]["command"][-1]
    assert Path("wflevels/style_geom_anime/style_geom_anime.lev") in build.node_inputs(ROOT, selection[-2])
    assert graph.resolve(ROOT, plan, {"advent_24_buildings_screensaver"})[0]["command"][-1] == "dream"
    assert graph.resolve(ROOT, plan, {"tide_spike_v"})[0]["command"][-1] == "v"


def test_level_graph_rejects_drift_cycles_and_binary_only_requests():
    graph = build.level_graph
    plan, _ = lp.build_plan(ROOT)
    rules = graph.read_manifest(ROOT)
    with pytest.raises(ValueError, match="register"):
        graph.resolve(ROOT, plan, set(), dict(rules, levels={}))
    with pytest.raises(ValueError, match="outside the repository"):
        graph.resolve(ROOT, plan, {"condo_639_640"})
    rules["levels"]["style_geom_anime"]["requires"] = ["style_flat_anime"]
    with pytest.raises(ValueError, match="cyclic"):
        graph.resolve(ROOT, plan, {"dome"}, rules)


def test_every_standalone_has_one_job_and_all_bundles_resolve():
    graph = build.level_graph
    plan, _ = lp.build_plan(ROOT)
    rules = graph.read_manifest(ROOT)
    targets = set(rules["levels"]) | set(rules["optional"])
    targets.update(n + "_screensaver" for n in graph.level_manifest.read().ids)
    jobs = graph.resolve(ROOT, plan, targets)
    assert len(jobs) == len(targets)
    outputs = [o for p in jobs for o in p["outputs"] if o.endswith("-standalone.iff")]
    assert len(outputs) == len(set(outputs)) == len(targets)
    assert all(len(p["levels"]) == 1 for p in jobs)


def test_bundle_plans_include_every_source_and_preserve_supplied_levels():
    graph = build.level_graph
    plan, _ = lp.build_plan(ROOT)
    for path in sorted((ROOT / "wflevels").glob("*.manifest")):
        names, imported, command = graph.bundle(ROOT, path.stem, "build/test/cd.iff")
        entries = graph.level_manifest.read(path).entries
        assert [e.id for e in entries if e.file not in imported] == names
        assert command[-1] == "build/test/cd.iff"
        jobs = graph.resolve(ROOT, plan, names)
        assert set(names) <= {level for job in jobs for level in job["levels"]}
    assert graph.bundle(ROOT, "smb", "test.iff")[0] == graph.bundle(ROOT, "smb-menu", "test.iff")[0]
    assert graph.bundle(ROOT, "condo", "test.iff")[:2] == ([], ["condo_639_640-standalone.iff"])
    assert graph.resolve(ROOT, plan, []) == []
