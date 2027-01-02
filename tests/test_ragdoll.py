"""Ragdoll actors in the real engine (docs/plans/2027-01-02-jolt-interface.md, step B).

Needs the levels from tests/fixtures/ragdoll/build.sh and an engine, both built in containers:
    WF_GAME=/build/wf-game/src/engine/wf_game pytest tests/test_ragdoll.py
"""
import importlib.util
import json
import os
import re
import struct
import subprocess
import sys
import types
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "wftools/wf_blender"))
import ragdoll_chunk  # noqa: E402

LEVEL = Path(os.environ.get("WF_RAGDOLL_LEVEL", ROOT / "build/ragdoll/ragdoll-standalone.iff"))
GAME = Path(os.environ.get("WF_GAME", "/build/wf-game/src/engine/wf_game"))
FRAMES = 1060
HUMAN = json.loads((ROOT / "wflevels/feature_studies/human.json").read_text())
engine = pytest.mark.skipif(not (LEVEL.is_file() and GAME.is_file()), reason="needs the built level and engine")


def source():
    """The fixture's own names, with its Blender imports stubbed."""
    for name, members in (("scene", ("Shape", "material", "start")), ("figure", ("figure",))):
        stub = types.ModuleType(name)
        for member in members:
            setattr(stub, member, None)
        sys.modules[name] = stub
    try:
        spec = importlib.util.spec_from_file_location("ragdoll_level", ROOT / "tests/fixtures/ragdoll/ragdoll.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
    finally:
        del sys.modules["scene"], sys.modules["figure"]
    return module


def play(level, frames=FRAMES, cycles=1):
    return subprocess.run(
        ["xvfb-run", "-a", "-s", "-screen 0 640x480x24", str(GAME), f"--frame-step-smoke={frames}",
         f"--cycles={cycles}", "-rate60", "--no-fps", f"-L{level.resolve()}"],
        cwd=ROOT / "wfsource/source/game", stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
        errors="replace", timeout=400,
        env=dict(os.environ, LD_LIBRARY_PATH=str(GAME.parent / "libs"), LIBGL_ALWAYS_SOFTWARE="1", vblank_mode="0"))


@pytest.fixture(scope="module")
def run(tmp_path_factory):
    result = play(LEVEL, cycles=2)
    (tmp_path_factory.getbasetemp() / "engine.log").write_text(result.stdout)
    assert result.returncode == 0, result.stdout[-3000:]
    assert "out of room" not in result.stdout
    level, frames = source(), []
    names, width = level.WATCH + level.SPAWNED, len(level.POSE)
    for block in re.findall(r"-777(?:\.0+)? (.*?)-778", result.stdout, re.S):
        values = [float(v) for v in re.findall(r"-?[\d.]+(?:e[-+]?\d+)?", block)]
        if len(values) == 1 + width * len(names):
            frames.append({n: values[1 + width * i:][:width] for i, n in enumerate(names)})
    assert len(frames) == 2 * FRAMES, f"{len(frames)} complete frames printed"
    return frames


X, Y, Z, A, B, C, KEYFRAME = range(7)


@engine
def test_figures_fall_and_lie_on_the_floor(run):
    for name in ("Man", "Turned", "Thrown"):
        assert 0.03 < run[398][name][Z] < 0.45, (name, run[398][name])


@engine
def test_held_pose_keeps_the_limbs_until_it_lets_go(run):
    assert run[1]["Held"][KEYFRAME] == 1 and run[1]["Man"][KEYFRAME] == -1
    assert run[201]["Held"][KEYFRAME] == -1
    assert 0.03 < run[398]["Held"][Z] < 0.45


@engine
def test_speed_throws_the_whole_figure(run):
    assert run[30]["Thrown"][X] == pytest.approx(-7 + 6 * 0.5, abs=0.3)
    assert max(f["Thrown"][Z] for f in run[:60]) == pytest.approx(1.5 + 9 / (2 * 9.81), abs=0.1)


@engine
def test_a_smaller_rig_slides_down_the_ramp(run):
    assert run[0]["Doll"][Z] > 3 and run[398]["Doll"][X] > 8 and 0.1 < run[398]["Doll"][Z] < 0.5


@engine
def test_position_and_rotation_move_the_figure_as_one_piece(run):
    before, moved = run[398]["Turned"], run[401]["Turned"]
    assert moved[Y] == pytest.approx(12, abs=0.05) and moved[Z] == pytest.approx(4, abs=0.1)
    assert moved[X] == pytest.approx(before[X], abs=0.05)
    assert min(moved[A], 1 - moved[A]) < 0.02 and min(moved[B], 1 - moved[B]) < 0.02
    # A limb left behind would pull it back across 12 metres.
    assert all(abs(f["Turned"][Y] - 12) < 1.5 for f in run[401:FRAMES])
    assert 0.03 < run[FRAMES - 1]["Turned"][Z] < 0.45


@engine
def test_removing_one_spawned_figure_leaves_the_other(run):
    gone = source().MISSING
    assert run[310]["First"][Z] < 3 and run[310]["First"][KEYFRAME] == 2
    assert run[325]["First"][Z] == gone
    assert run[325]["Second"][Z] > run[345]["Second"][Z] > 0 and 0.03 < run[500]["Second"][Z] < 0.45


@engine
def test_second_load_starts_alike(run):
    """Every figure falls the same way until it touches something; 120 spawned figures left no body behind."""
    for name in ("Man", "Held", "Turned", "Thrown", "Doll"):
        for a, b in zip(run[:15], run[FRAMES:]):
            assert a[name] == pytest.approx(b[name], abs=1e-3), name


@engine
def test_missing_pose_stops_with_the_reason():
    result = play(LEVEL.with_name("nopose-standalone.iff"), 30)
    assert result.returncode == 255 and re.search(r"Actor \d+: its rig has no pose with that number", result.stdout)


# --- the chunk writer

def bones(rig):
    return [(n, p["parent"], p["at"]) for n, p in rig["parts"].items()]


def test_human_rig_encodes_to_its_documented_size():
    shapes = sum(len(p["shapes"]) for p in HUMAN["parts"].values())
    data = ragdoll_chunk.encode(HUMAN, bones(HUMAN))
    assert struct.unpack_from("<4I", data) == (1, 23, 4, 0)
    assert len(data) == 16 + 23 * (28 + 80) + 44 * shapes + 4 * 23 * 16
    assert 60 < sum(p["mass"] for p in HUMAN["parts"].values()) < 110


@pytest.mark.parametrize("change, message", [
    (lambda r: r["parts"]["head"].update(mass=0), "needs a mass"),
    (lambda r: r["parts"]["head"].update(shapes=[]), "1 to 16 shapes"),
    (lambda r: r["parts"]["head"]["joint"].update(plane=[0, 0, 1]), "perpendicular"),
    (lambda r: r["parts"]["head"]["shapes"][0].update(capsule=[0, 0, 0]), "needs a size"),
    (lambda r: r["parts"].update(tail=r["parts"]["head"]), "must match"),
    (lambda r: r.update(poses=[{"tail": [0, 0, 0, 1]}]), "do not exist"),
    (lambda r: r.update(poses=[{"torso": [1, 0, 0, 0]}]), "turns the root"),
])
def test_bad_rigs_are_refused(change, message):
    rig = json.loads(json.dumps(source().DOLL))
    names = bones(rig)
    change(rig)
    with pytest.raises(ValueError, match=message):
        ragdoll_chunk.encode(rig, names)
