"""scripts/blend.py (`task blend`): which level a name means, when a scene is made again, and that an
edited or an older scene is never lost. Plan: docs/plans/2027-01-01-blend-on-demand.md.

The last test makes a real scene in the Blender image and is skipped where that image is missing.
"""
import importlib.util
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("blend", ROOT / "scripts" / "blend.py")
blend = importlib.util.module_from_spec(spec)
spec.loader.exec_module(blend)

NAMES = ["hour_tree", "hour_tree-art", "japanese_maple", "wind_orchard", "cuckoo_village", "dutch_cuckoo_village"]


@pytest.mark.parametrize("typed,level", [
    ("hour_tree", "hour_tree"), ("Hour Tree", "hour_tree"), ("hour-tree-art", "hour_tree-art"),
    ("orchard", "wind_orchard"), ("cuckoo_village", "cuckoo_village"), ("dutch", "dutch_cuckoo_village")])
def test_a_name_or_part_of_one_finds_its_level(typed, level):
    assert blend.find(typed, NAMES) == level


@pytest.mark.parametrize("typed,says", [("maple_tree", "japanese_maple"), ("cuckoo", "matches 2 levels"), ("zzz", "lists them all")])
def test_an_unclear_name_says_what_to_type(typed, says):
    with pytest.raises(blend.Failed, match=says):
        blend.find(typed, NAMES)


def test_every_source_file_exists_and_every_menu_level_made_in_blender_has_a_recipe():
    for path in blend.SOURCES.values():
        assert subprocess.run(["git", "ls-files", "--error-unmatch", path], cwd=ROOT, capture_output=True).returncode == 0, path
    made = blend.recipes(ROOT)
    for manifest in ("aquarium", "clocks"):
        missing = set(blend.lp.manifest_ids(ROOT, f"wflevels/{manifest}-menu.manifest")) - set(made)
        assert {m for m in missing if not m.startswith(blend.TEXT)} == set()


@pytest.fixture
def repo(tmp_path, monkeypatch):
    level = tmp_path / "wflevels" / "pond"
    level.mkdir(parents=True)
    (level / "build.sh").write_text("blender\n")
    (level / "generate.py").write_text("image = 'fish.png'\n")
    (level / "fish.png").write_bytes(b"fish")
    (tmp_path / ".gitignore").write_text("build-docker/\nbuild/\n*.tga\n")
    subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
    monkeypatch.setattr(blend, "OUT", tmp_path / "build-docker" / "blend")
    return tmp_path


def fake(content=b"scene", reads=("wflevels/pond/generate.py",), code=86, during=lambda scratch: None):
    """A container run that saves CONTENT as the scene."""
    def run(root, level, script, scene, mounts, log):
        log.write_text('File "/src/wflevels/pond/generate.py", line 7, in <module>\nKeyError: \'bark\'\n')
        during(Path(next(m for m in mounts if m.endswith("/wflevels/pond")).split(":")[0]))
        if content is not None:
            scene.write_bytes(content)
            Path(f"{scene}.json").write_text(json.dumps(list(reads)))
        return code
    return run


def test_ready_until_a_source_changes(repo):
    assert blend.state(repo, "pond")[0] == "missing"
    blend.make(repo, "pond", "", fake())
    assert blend.state(repo, "pond")[0] == "ready"
    for change in (lambda: (repo / "wflevels/pond/generate.py").write_text("image = 'fish.png' # 2\n"),
                   lambda: (repo / "wflevels/pond/fish.png").write_bytes(b"carp"),
                   lambda: (repo / "wflevels/pond/koi.py").write_text("")):
        change()
        assert blend.state(repo, "pond")[0] == "stale"
        blend.make(repo, "pond", "", fake())
        assert blend.state(repo, "pond")[0] == "ready"


def test_what_the_script_writes_is_not_a_source(repo):
    (repo / "wflevels/pond/map.json").write_text("old")
    os.utime(repo / "wflevels/pond/map.json", (1, 1))
    blend.make(repo, "pond", "", fake(reads=["wflevels/pond/map.json"],
                                      during=lambda scratch: (scratch / "map.json").write_text("new")))
    assert "wflevels/pond/map.json" not in blend.read_record("pond")["inputs"]
    assert (repo / "wflevels/pond/map.json").read_text() == "old"


def test_an_edited_scene_opens_as_it_is_and_is_kept_when_remade(repo):
    scene, _ = blend.make(repo, "pond", "", fake(b"first"))
    scene.write_bytes(b"my edit")
    assert blend.state(repo, "pond")[0] == "edited"
    (repo / "wflevels/pond/generate.py").write_text("")
    assert blend.state(repo, "pond")[0] == "stale"
    scene, kept = blend.make(repo, "pond", "", fake(b"second"))
    assert scene.read_bytes() == b"second" and kept.read_bytes() == b"my edit"


def test_saving_without_a_change_is_not_an_edit(repo):
    scene, _ = blend.make(repo, "pond", "", fake())
    os.utime(scene)
    assert blend.state(repo, "pond")[0] == "ready"


def test_a_failed_script_keeps_the_old_scene_and_names_the_line(repo):
    scene, _ = blend.make(repo, "pond", "", fake(b"old"))
    with pytest.raises(blend.Failed) as e:
        blend.make(repo, "pond", "", fake(None, code=1))
    assert "KeyError: 'bark' (generate.py:7)" in str(e.value) and "old scene is untouched" in str(e.value)
    assert scene.read_bytes() == b"old" and not list(blend.OUT.glob(".scratch/*"))


CHECK = r"""
import bpy, os, sys
bad = []
sys.path.insert(0, '/src/wftools/wf_blender')
import wf_core
for o in bpy.data.objects:
    for k in o.keys():
        if isinstance(o[k], str) and o[k].startswith('/src/'):
            bad.append(f'{o.name}.{k} = {o[k]}')
    raw = o.get('wf_schema_path')
    if raw:
        wf_core.load_schema(bpy.path.abspath(raw))
bad += [f'{i.name} is not packed' for i in bpy.data.images if i.source == 'FILE' and i.filepath and not i.packed_file]
spaces = [a.spaces.active for s in bpy.data.screens for a in s.areas if a.type == 'VIEW_3D']
if {s.shading.type for s in spaces} != {'MATERIAL'}:
    bad.append('the view is not in colour')
print('CHECKED', len(bpy.data.objects), bad)
sys.exit(1 if bad else 0)
"""


def test_a_real_scene_stands_on_its_own():
    """Regression: saved scenes named field definitions at /src, a path only the build container has,
    and opened in grey (2027-01-01)."""
    if os.environ.get("WF_IN_CONTAINER") or not shutil.which("docker") or subprocess.run(
            ["docker", "image", "inspect", "wf-blender:local"], capture_output=True).returncode:
        pytest.skip("needs Docker and the wf-blender image")
    scene, _ = blend.make(ROOT, "moon_lantern", "bash wflevels/moon_lantern/build.sh")
    (blend.OUT / "logs" / "check.py").write_text(CHECK)
    env = dict(os.environ, WF_CONTAINER_IMAGE="blender")
    done = subprocess.run(["scripts/in-linux-container.sh", "blender", "-b",
                           str(scene.relative_to(ROOT)), "--python-exit-code", "1", "--python", "build-docker/blend/logs/check.py"],
                          cwd=ROOT, env=env, capture_output=True, text=True, timeout=300)
    assert done.returncode == 0 and "CHECKED" in done.stdout, done.stdout[-3000:] + done.stderr[-2000:]


def test_no_level_script_saves_a_blend_git_does_not_track():
    """Regression: builds saved .blend files that never match between two runs, and reports called them stale."""
    found = subprocess.run(["git", "grep", "-nE", r"save_as_mainfile\(", "--", "wflevels/*/generate.py", "wflevels/*/level.py",
                            "wflevels/*/blender_create_*.py"], cwd=ROOT, capture_output=True, text=True).stdout
    kept = {"aquarium_spike", "aquarium_swim_spike", "baseline", "condo_639_640", "cuckoo_village_assets",
            "cuckoo_village_layout", "pilot_demo", "qbert_practice", "walden_duck_assets"}
    assert {line.split("/")[1] for line in found.splitlines()} <= kept
