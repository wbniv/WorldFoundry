"""The Marigold kit's cast (wflevels/marigold_common/marigold_cast.py): the rigs move the right way, hands stay on their
instruments, and nothing the engine refuses is exported. Plan docs/plans/2026-12-12-mexican-cuckoo-village.md, Phase 3."""
from pathlib import Path
import sys

import numpy as np
import pytest

KIT = Path(__file__).resolve().parents[1] / 'wflevels/marigold_common'
sys.path.insert(0, str(KIT))
import marigold_cast as C  # noqa: E402

CAST = {name: make() for name, make in C.PERFORMERS.items()}
MUSICIANS = ['guitarist', 'violinist', 'trumpeter']


def moved(f, pose):
    """bone -> the largest distance any vertex it owns alone travels."""
    d = np.linalg.norm(np.array(C.posed(f, pose)) - np.array(f.vertices), axis=1)
    out = {}
    for w, x in zip(f.weights, d):
        if len(w) == 1:
            out[w[0][0]] = max(out.get(w[0][0], 0), x)
    return out


def carried(f, pose, bone, point):
    R, T = C.transforms(f, pose)[bone]
    return R @ np.array(point) + T


@pytest.mark.parametrize('name', CAST)
def test_the_engine_accepts_the_figure(name):
    f = CAST[name]
    assert C.problems(f) == []
    assert np.abs(np.array(C.posed(f, {})) - np.array(f.vertices)).max() < 1e-12
    assert f.triangles() < 1800 and len(f.vertices) < 1200


def test_the_dog_fits_its_door():
    P = np.array(C.xolo('body').vertices + C.xolo('head').vertices)
    assert C.problems(C.xolo('body')) == C.problems(C.xolo('head')) == []
    assert P[:, 2].max() < 1.27 and abs(P[:, 0]).max() < .7          # the opening is 1.6 by 1.3 m


@pytest.mark.parametrize('name', CAST)
def test_every_uv_stays_in_one_cell(name):
    """A triangle across two cells smears half the atlas over the figure (seen under the first sombreros)."""
    for face in CAST[name].uvs:
        assert len({(int(u * 4), int(v * 4)) for u, v in face}) == 1


@pytest.mark.parametrize('name', MUSICIANS)
def test_legs_swing_forward_and_only_their_own_side(name):
    f = CAST[name]
    for side, other in ('LR', 'RL'):
        pose = {(f'Thigh{side}', 'x'): -.05}
        ankle, _ = f.joints['Foot' + side]
        to = carried(f, pose, 'Foot' + side, ankle) - np.array(ankle)
        assert to[1] < -.2 and to[2] > 0 and abs(to[0]) < 1e-9        # toward -Y, a little up, no sideways
        travel = moved(f, pose)
        assert travel['Foot' + side] > .2 and travel['Shin' + side] > .1
        assert all(travel[b] < 1e-12 for b in travel if b not in ('Thigh' + side, 'Shin' + side, 'Foot' + side)), other
    knee = carried(f, {('ShinL', 'x'): .1}, 'FootL', f.joints['FootL'][0])
    assert knee[1] > .1                                               # a knee folds the heel back


def test_the_bow_stays_across_the_strings():
    f = CAST['violinist']
    heel, b, contact = (f.facts[k] for k in ('heel', 'bow', 'contact'))
    for s in np.linspace(-.12, .13, 6):
        pose, miss = C.bow_stroke(f, s)
        assert miss < 1e-3
        h, tip = (carried(f, pose, 'Bow', p) for p in (heel, heel - b * .68))
        line = (tip - h) / np.linalg.norm(tip - h)
        rest = np.linalg.norm(np.cross(contact - heel, b))
        assert abs(np.linalg.norm(np.cross(contact - h, line)) - rest) < 2e-3
        assert 0 < np.dot(contact - h, line) < .68                    # the string is always under the hair


def test_the_trumpet_rises_with_the_mouth_and_hands():
    f = CAST['trumpeter']
    pose = C.signature(f)[1]
    bell = carried(f, pose, 'Prop', f.facts['bell'])
    assert bell[2] > f.facts['bell'][2] + .3
    for bone in ('HandL', 'HandR', 'Head'):
        p = np.array(f.joints[bone][0])
        before, after = np.linalg.norm(p - f.facts['bell']), np.linalg.norm(carried(f, pose, bone, p) - bell)
        assert abs(before - after) < 1e-9


def test_the_skirt_flares_all_round_and_keeps_the_waist():
    f = CAST['catrina dancer']
    pose = C.signature(f)[1]
    skirt = {k: v for k, v in pose.items() if k[0].startswith('Skirt')}
    P, Q = np.array(f.vertices), np.array(C.posed(f, skirt))
    hem = (P[:, 2] < .08) & (np.hypot(P[:, 0], P[:, 1]) > .7)
    out = np.hypot(Q[hem, 0], Q[hem, 1]) - np.hypot(P[hem, 0], P[hem, 1])
    assert hem.sum() >= 16 and out.min() > .08 and out.max() - out.min() < .06
    fixed = [i for i, w in enumerate(f.weights) if w == [('Hips', 1.0)]]
    assert np.abs(P[fixed] - Q[fixed]).max() < 1e-12


def test_every_performer_has_a_move_of_its_own():
    poses = [C.signature(f)[1] for f in CAST.values()]
    assert len({tuple(sorted(p)) for p in poses}) == 4
    for f, p in zip(CAST.values(), poses):
        assert max(moved(f, p).values()) > .08
        # the violinist's toes turn down: the director lifts the body by as much, to stand on them
        assert np.array(C.posed(f, p))[:, 2].min() > (-.07 if f.name == 'violinist' else -.05)


@pytest.mark.parametrize('name', CAST)
def test_no_two_faces_share_a_plane(name):
    """The HOWTO's flicker check, at rest and in the performer's own move."""
    sys.path.insert(0, str(KIT.parents[1] / 'docs/howto/cuckoo-clock-village/smoke-and-translucency'))
    try:
        import zfight
    finally:
        del sys.path[0]
    f = CAST[name]
    for pose in ({}, C.signature(f)[1]):
        posed = C.Figure(name)
        posed.vertices, posed.faces, posed.uvs = C.posed(f, pose), f.faces, f.uvs
        zfight.check_scene([(name, posed, (0, 0, 0))])
