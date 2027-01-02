"""Rigid bodies in the real engine: what an author may rely on (docs/plans/2027-01-02-jolt-interface.md).

Needs the level from tests/fixtures/rigid_bodies/build.sh and an engine, both built in containers:
    WF_RIGID_LEVEL=build/rigid-bodies/rigid_bodies-standalone.iff WF_GAME=/build/wf-game/src/engine/wf_game \
        pytest tests/test_rigid_bodies.py
"""
import importlib.util
import math
import os
import re
import subprocess
import sys
import types
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
LEVEL = Path(os.environ.get("WF_RIGID_LEVEL", ROOT / "build/rigid-bodies/rigid_bodies-standalone.iff"))
GAME = Path(os.environ.get("WF_GAME", "/build/wf-game/src/engine/wf_game"))
FRAMES = 700
G = 9.81

pytestmark = pytest.mark.skipif(not (LEVEL.is_file() and GAME.is_file()), reason="needs the built level and engine")


def watched():
    """The print order, from the level source itself (its Blender imports are stubbed)."""
    path = ROOT / "tests/fixtures/rigid_bodies/rigid_bodies.py"
    stub = types.ModuleType("scene")
    stub.Shape = stub.actor = stub.material = stub.start = None
    saved = sys.modules.get("scene")
    sys.modules["scene"] = stub
    try:
        spec = importlib.util.spec_from_file_location("rigid_level", path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
    finally:
        if saved is None:
            del sys.modules["scene"]
        else:
            sys.modules["scene"] = saved
    return module.WATCH


def play(level, cycles=1, rate=60):
    return subprocess.run(
        ["xvfb-run", "-a", "-s", "-screen 0 640x480x24", str(GAME), f"--frame-step-smoke={FRAMES}",
         f"--cycles={cycles}", f"-rate{rate}", "--no-fps", f"-L{level.resolve()}"],
        cwd=ROOT / "wfsource/source/game", stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace", timeout=240,
        env=dict(os.environ, LD_LIBRARY_PATH=str(GAME.parent / "libs"), LIBGL_ALWAYS_SOFTWARE="1", vblank_mode="0"))


NUMBER = r"-?[\d.]+(?:e[-+]?\d+)?"


def poses(log):
    names, frames = watched(), []
    for block in re.findall(r"-777(?:\.0+)? (.*?)-778", log, re.S):
        values = [float(v) for v in re.findall(NUMBER, block)]
        if len(values) == 1 + 6 * len(names):
            frames.append({n: values[1 + 6 * i:7 + 6 * i] for i, n in enumerate(names)} | {"tick": int(values[0])})
    return frames


@pytest.fixture(scope="module")
def run(tmp_path_factory):
    result = play(LEVEL, cycles=2)
    (tmp_path_factory.getbasetemp() / "engine.log").write_text(result.stdout)
    assert result.returncode == 0, result.stdout[-3000:]
    frames, crates = poses(result.stdout), []
    crates = [float(v) for v in re.findall(rf"-999(?:\.0+)? ({NUMBER})|({NUMBER}) -999", result.stdout) for v in v if v]
    assert len(frames) == 2 * FRAMES, f"{len(frames)} complete frames printed"
    return frames, crates


def test_too_many_bodies_stops_with_the_reason():
    """WF_RIGID_CASE=crowd spawns more crates than its Number Of Temporary Objects.

    The world is sized from that number, so a debug engine stops at it. A release
    engine has no such check and stops when the physics world is full.
    """
    crowd = LEVEL.with_name("crowd-standalone.iff")
    assert crowd.is_file(), "task test-rigid-bodies builds it"
    result = play(crowd)
    assert result.returncode == 255 and re.search(
        r"Too many temporary objects|Actor \d+: no room left in the physics world", result.stdout)


def at(frames, tick, name):
    return next(f for f in frames if f["tick"] == tick)[name]


def turn(angle):
    """Revolutions from -0.5 to 0.5: the mailboxes report 0 to 1."""
    return (angle + 0.5) % 1 - 0.5


def track(run, name, axis):
    return [f[name][axis] for f in run[0][:FRAMES]]


def test_box_rests_on_its_face_wherever_its_origin_is(run):
    for name, height in (("Centred", 0.5), ("Based", 0.0)):
        pose = at(run[0], FRAMES, name)
        assert pose[2] == pytest.approx(height, abs=0.03), name
        assert all(abs(turn(a)) < 0.005 for a in pose[3:]), (name, pose)


def test_ball_bounces_by_its_elasticity(run):
    z = track(run, "Bouncy", 2)
    landed = next(i for i in range(len(z)) if z[i] < 0.7)
    assert max(z[landed:]) == pytest.approx(0.5 + 0.8 ** 2 * 4, abs=0.25)


def test_friction_sets_the_sliding_distance(run):
    for name, own in (("Smooth", 0.1), ("Rough", 0.9)):
        expected = 4 ** 2 / (2 * G * math.sqrt(own * 0.5))
        assert at(run[0], FRAMES, name)[0] + 20 == pytest.approx(expected, rel=0.15), name


def test_off_centre_hit_spins_the_box(run):
    pose = at(run[0], FRAMES, "Hit")
    assert pose[0] > 0.5 and max(abs(turn(a)) for a in track(run, "Hit", 5)) > 0.03


def test_lift_raises_and_carries_its_rider(run):
    for tick in (170, 235, 300, 400, FRAMES):
        rider, lift = at(run[0], tick, "Rider"), at(run[0], tick, "Lift")
        assert rider[2] - lift[2] == pytest.approx(0.6, abs=0.08), tick
        assert rider[0] == pytest.approx(lift[0], abs=0.15), tick
    assert at(run[0], FRAMES, "Lift")[0] == pytest.approx(8, abs=0.05)


@pytest.mark.parametrize("rate", (61, 73, 100))
def test_lift_carries_its_rider_when_frames_and_steps_do_not_line_up(rate):
    """Physics steps 60 times a second. At other frame rates the lift once shook its rider loose."""
    frames = poses(play(LEVEL, rate=rate).stdout)
    assert len(frames) == FRAMES
    # The lift starts sideways at tick 241 and stops at 420. Starting and stopping may slip a little.
    slip = [frames[t]["Rider"][0] - frames[t]["Lift"][0] for t in range(260, 420)]
    assert max(slip) - min(slip) < 0.06, slip[::20]


def test_authored_tilt_is_kept_until_it_lands_flat(run):
    assert abs(turn(at(run[0], 3, "Tilted")[3])) == pytest.approx(0.5 / math.tau, abs=0.003)
    assert at(run[0], FRAMES, "Tilted")[2] == pytest.approx(0.5, abs=0.03)


def test_ball_rolls_down_a_turned_ramp(run):
    assert at(run[0], FRAMES, "Roller")[0] > 15


def test_position_mailboxes_move_and_wake_a_resting_box(run):
    assert at(run[0], 299, "Moved")[2] == pytest.approx(0.5, abs=0.03)
    moved = at(run[0], 302, "Moved")
    assert moved[0] == pytest.approx(27, abs=0.01) and moved[2] > 4.9
    assert at(run[0], FRAMES, "Moved")[2] == pytest.approx(0.5, abs=0.03)


def test_box_rests_on_a_static_mesh(run):
    assert at(run[0], FRAMES, "OnStatic")[2] == pytest.approx(2.0, abs=0.03)


def test_every_spawned_crate_falls(run):
    crates = run[1]
    assert len(crates) == 2 * (FRAMES // 20)
    assert all(5 < z < 5.9 for z in crates), crates


def test_second_load_repeats_the_first(run):
    """Nothing of the first level's physics is left behind, its clock included.

    Bodies that touch another moving body are left out. Jolt solves contacts in body-number
    order, and a second load hands out the freed numbers in a different order.
    """
    first, second = run[0][:FRAMES], run[0][FRAMES:]
    for name in set(first[0]) - {"tick", "Hit", "Ball", "Bouncy", "Rider"}:
        for a, b in zip(first, second):
            assert a[name][:3] == pytest.approx(b[name][:3], abs=1e-4), (a["tick"], name)
