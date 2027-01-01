"""The Marigold troupe's choreography (wflevels/marigold_common/marigold_troupe.py), checked on the posed figures: what
the director and its model could get wrong together. Plan docs/plans/2026-12-12-mexican-cuckoo-village.md, Phase 3."""
import itertools
import math
from pathlib import Path
import sys

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tests'))
import verify_marigold_forth as V  # noqa: E402

L, tl, _, _ = V.load('mexican_cuckoo_village')
sys.path.insert(0, str(ROOT / 'wflevels/marigold_common'))
try:
    import marigold_cast as C
    import marigold_kit as K
    import marigold_troupe as T
finally:
    del sys.path[0]
TROUPE = tl.TROUPE
BY_NAME = {p.who: p for p in TROUPE.performers}
SHOWS = [(0, T.HOUR_LEN), (15, T.SOLO_LEN), (30, T.SOLO_LEN), (45, T.SOLO_LEN)]


class At:
    """One performer at a moment: where a point carried by a bone is in the square."""

    def __init__(self, p, minute, second):
        writes, poses = TROUPE.frame(minute, second)
        self.p = p
        self.place = np.array([writes[p.actor, a] for a in 'xyz'])
        self.turn = writes[p.actor, 'c']
        self.pose = {key: poses[p.actor][i] for key, i in p.ch.items() if poses[p.actor][i]}
        self.bones = C.transforms(p.figure, self.pose)
        c, s = math.cos(math.tau * self.turn), math.sin(math.tau * self.turn)
        self.R = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])

    def point(self, bone, at):
        R, T0 = self.bones[bone]
        return self.R @ (R @ np.array(at) + T0) + self.place

    def mesh(self):
        return np.array(C.posed(self.p.figure, self.pose)) @ self.R.T + self.place


def moving(minute):
    return [p for p in TROUPE.performers if minute == 0 or p.k == minute // 15 - 1]


@pytest.mark.parametrize('who', ['guitarist', 'violinist', 'trumpeter'])
def test_a_planted_sole_stays_where_it_is(who):
    """In full stride a foot on the ground keeps its place from landing to lifting: to 4 mm walking straight, and to
    40 mm (of an 840 mm step) round the loop, whose tight ends turn under it with a radius of 0.8 m."""
    p = BY_NAME[who]
    for minute, spans in ((0, [(5.0, 17.2)]), (15 * (p.k + 1), [(.7, 2.1), (11.6, 13.0)])):
        for start, end in spans:
            steps, now = [], {}
            for i in range(int((end - start) * 50)):
                at = At(p, minute, start + i / 50)
                for side in 'LR':
                    ankle = p.figure.joints['Foot' + side][0]
                    sole = at.point('Foot' + side, (ankle[0], ankle[1], 0))
                    if sole[2] < .002:
                        now.setdefault(side, []).append(sole[:2])
                    elif side in now:
                        steps.append(np.array(now.pop(side)))
            drift = [np.linalg.norm(s - s[len(s) // 2], axis=1).max() for s in steps]
            assert len(steps) >= (25 if minute == 0 else 1)
            assert max(drift) < (.040 if minute == 0 else .004), (who, minute, max(drift))


@pytest.mark.parametrize('minute, length', SHOWS)
def test_nothing_jumps_and_every_show_ends_where_it_began(minute, length):
    for p in moving(minute):
        rest = At(p, 7, 0)
        for second in (0.0, length - .001):
            at = At(p, minute, second)
            assert np.abs(at.mesh() - rest.mesh()).max() < .01, (p.who, second)
        points = {b: q for b, (q, _) in p.figure.joints.items()}
        before = None
        for i in range(int(length * 60)):
            at = At(p, minute, i / 60)
            now = np.array([at.point(b, q) for b, q in points.items()])
            assert before is None or np.linalg.norm(now - before, axis=1).max() < .16, (p.who, i / 60)
            before = now


@pytest.mark.parametrize('minute, length', SHOWS)
def test_feet_stay_on_the_ground(minute, length):
    """Nothing under the paving, and somebody walking always has a foot down."""
    for p in moving(minute):
        if p.who == 'catrina dancer':
            continue
        for i in range(int(length * 10)):
            low = At(p, minute, i / 10 + .03).mesh()[:, 2].min()
            assert -.012 < low < .012, (p.who, minute, i / 10, low)
    if minute == 0:
        hem = [At(BY_NAME['catrina dancer'], 0, s).mesh()[:, 2].min() for s in np.arange(0, 24, .3)]
        assert -.001 < min(hem) and max(hem) < .02


@pytest.mark.parametrize('minute, length', SHOWS)
def test_everybody_clears_the_piers(minute, length):
    clock, half = L.D.CLOCK, K.PIER / 2
    y0 = clock['portal_y0'] + .3
    for p in moving(minute):
        for i in range(int(length * 15)):
            at = At(p, minute, i / 15)
            if at.place[1] < 2.6:
                continue
            m = at.mesh()
            for px in K.PIERS:
                inside = (abs(m[:, 0] - px) < half) & (abs(m[:, 1] - y0) < half) & (m[:, 2] < clock['portal_h'] - .4)
                assert not inside.any(), (p.who, minute, i / 15, px)


def test_the_promenade():
    """Single file behind the catrina, once round the loop, never closer than 1.9 m, on the square and off the fountain."""
    times = np.arange(0, 24, .1)
    places = {p.who: np.array([At(p, 0, s).place for s in times]) for p in TROUPE.performers}
    for a, b in itertools.combinations(places, 2):
        assert np.linalg.norm(places[a] - places[b], axis=1).min() > 1.9, (a, b)
    loop = TROUPE.loop
    order = ['catrina dancer', 'trumpeter', 'violinist', 'guitarist']
    for s in np.arange(5, 17, .5):
        turns = []
        for who in order:
            x, y, _ = At(BY_NAME[who], 0, s).place
            turns.append(math.atan2((x - loop.cx) / loop.rx, (y - loop.cy) / loop.ry) / math.tau)
        gaps = [(a - b) % 1 for a, b in zip(turns, turns[1:])]
        assert all(.05 < g < .35 for g in gaps), (s, gaps)                     # each a little behind the one before
    F = L.D.FOUNTAIN
    for who, at in places.items():
        on = at[at[:, 1] < 3]
        assert (abs(on[:, 0]) < 12).all() and (on[:, 1] > L.D.PLAZA[1] + 1).all()
        assert np.hypot(at[:, 0] - F['x'], at[:, 1] - F['y']).min() > F['r'] + 1.2
        walked = np.linalg.norm(np.diff(at, axis=0), axis=1)[(times[1:] > T.LAP[0]) & (times[1:] < sum(T.LAP))].sum()
        assert abs(walked - loop.length) < .4, who


def test_they_face_where_they_walk():
    for p in TROUPE.performers[:3]:
        for s in np.arange(5, 17, .25):
            a, b = At(p, 0, s), At(p, 0, s + .01)
            way = (b.place - a.place)[:2] / np.linalg.norm((b.place - a.place)[:2])
            assert way @ (a.R @ np.array([0, -1, 0]))[:2] > .995, (p.who, s)
    c = [At(BY_NAME['catrina dancer'], 0, s).turn for s in np.arange(0, 24, .05)]
    assert c[0] == 0 and abs(c[-1] - (len(T.TWIRLS) - 1)) < 1e-6               # her turns, less the lap's own


def test_the_bow_follows_its_stroke():
    p = BY_NAME['violinist']
    heel, b, contact = (p.figure.facts[k] for k in ('heel', 'bow', 'contact'))
    rest = np.linalg.norm(np.cross(contact - heel, b))
    travel = []
    for s in np.arange(3.5, 10.3, .07):
        at = At(p, 30, s)
        R, T0 = at.bones['Chest']
        on = np.linalg.inv(R)
        h, tip = (on @ (at.bones['Bow'][0] @ q + at.bones['Bow'][1] - T0) for q in (heel, heel - b * .68))
        line = (tip - h) / np.linalg.norm(tip - h)
        assert abs(np.linalg.norm(np.cross(contact - h, line)) - rest) < .006   # the hair stays on the strings
        travel.append((h - heel) @ b)
    assert max(travel) > .11 and min(travel) < -.11


def test_only_the_soloist_moves_at_a_quarter():
    for minute in (15, 30, 45):
        rest, _ = TROUPE.frame(7, 0)
        writes, poses = TROUPE.frame(minute, 6.0)
        who = {a for (a, axis), v in writes.items() if abs(v - rest[a, axis]) > 1e-9} | {a for a, c in poses.items() if any(c)}
        assert who == {f'Performer{minute // 15}'}
    for minute, second in ((0, T.HOUR_LEN), (15, T.SOLO_LEN), (59, 59.99), (14, 59.99), (16, 3)):
        assert not any(any(c) for c in TROUPE.frame(minute, second)[1].values())
    assert L.HOLD_HOUR == T.HOUR_LEN and L.HOLD_QUARTER == T.SOLO_LEN           # the camera stays for all of it


@pytest.mark.parametrize('minute, length', SHOWS)
def test_the_held_view_shows_all_of_everybody(minute, length):
    """Hat to hem, the whole show: the first loop ran its front off the bottom of the screen."""
    eye, look = (np.array(v) for v in (L.D.FRONT_EYE, L.D.FRONT_LOOK))
    ahead = (look - eye) / np.linalg.norm(look - eye)
    right = np.cross(ahead, (0, 0, 1))
    up = np.cross(right := right / np.linalg.norm(right), ahead)
    half = math.tan(math.radians(L.FOV_V / 2))
    for p in moving(minute):
        for s in np.arange(0, length, .2):
            d = At(p, minute, s).mesh() - eye
            x, y = (d @ right / (d @ ahead) / half / (16 / 9), d @ up / (d @ ahead) / half)
            assert abs(x).max() < .97 and abs(y).max() < .97, (p.who, minute, s, abs(x).max(), y.min())
