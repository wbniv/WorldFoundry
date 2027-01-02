"""Cloudgate Gompa, layout 3: the climb, its gate, its walkers and the show, checked against the meshes town.py draws, and
the regression guards for the walkers that "scale into nothing" (Will, 2026-12-03).

Plan docs/plans/2026-12-15-gompa-village-climb.md (Verification 1). The director's reference model (timeline.py) must put
every walker where paths.py's timetable does, no walker is ever scaled, and a prayer wheel turns only while a person
passes it.
"""
import math
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tests"))
import level_modules  # noqa: E402

L, climb, PA, tl, town, mani = level_modules.load("monastery_village", "layout", "climb", "paths", "timeline", "town", "mani")
WALKERS = ("CaravanYak0", "CaravanYak1", "CaravanYak2", "Herder", "PackYak", "Villager0", "Villager1")
CELL = {"CaravanYak0": L.CARAVAN_CELLS[0], "CaravanYak1": L.CARAVAN_CELLS[1], "CaravanYak2": L.CARAVAN_CELLS[2],
        "Herder": L.CARAVAN_CELLS[3], "PackYak": L.PACK_CELL, "Villager0": L.VILLAGER_CELL0, "Villager1": L.VILLAGER_CELL0 + 1}

class World:
    """The level's own still meshes (town.py), as triangles to cast rays at. Every house is there, the turning drums and
    everything that moves or that light passes through are not."""
    MOVERS = ("Dancer", "Drummer", "Cymbal", "Horn", "Yak", "HerdYak", "Cloud", "Snow", "minute_hand", "hour_hand", "Door",
              "Caravan", "Herder", "Pack", "Villager", "Vulture", "Smoke", "Plume", "Fall", "Spray", "WaterWheel", "DialLit",
              "Lit", "Lamps", "WheelTurn", "WheelPart", "String", "Line", "TerracesOptimized", "TerraceSidesSmall", "MillWheel")

    def __init__(self, extra=()):
        a, b, c, self.names, self.cells = [], [], [], [], {}
        for name, (mesh, at, cell) in town.build().models.items():
            self.cells[name] = cell
            if name.startswith(self.MOVERS) and not name.startswith("Snowcaps") or name.startswith("House") and "Block" not in name:
                continue
            t = math.tau * HEADINGS.get(name, 0.0)
            cs, sn = math.cos(t), math.sin(t)
            v = [(at[0] + x * cs - y * sn, at[1] + x * sn + y * cs, at[2] + z) for x, y, z in mesh.vertices]
            for f in mesh.faces:
                for k in range(1, len(f) - 1):
                    a.append(v[f[0]]); b.append(v[f[k]]); c.append(v[f[k + 1]]); self.names.append(name)
        for name, tri in extra:
            a.append(tri[0]); b.append(tri[1]); c.append(tri[2]); self.names.append(name)
        self.a, b, c = np.array(a), np.array(b), np.array(c)
        self.e1, self.e2 = b - self.a, c - self.a
        self.lo = np.minimum(np.minimum(self.a, b), c) - 1e-6
        self.hi = np.maximum(np.maximum(self.a, b), c) + 1e-6

    def showing(self, cells):
        """This world with only the clockface these cells show: the dial and the four prayer wheels share one place on the
        tower and the Clockface setting draws one of them (mani.py)."""
        off = {n for n, c in self.cells.items() if c in CLOCKFACE_CELLS and not cells[c]}
        keep = np.array([n not in off for n in self.names])
        w = object.__new__(World)
        w.names, w.cells = [n for n in self.names if n not in off], self.cells
        for k in ("a", "e1", "e2", "lo", "hi"):
            setattr(w, k, getattr(self, k)[keep])
        return w

    def hit(self, p, q):
        """(distance, mesh name, its outer side?) of the first surface on the straight line from p to q, or None."""
        p, q = np.asarray(p, float), np.asarray(q, float)
        k = np.flatnonzero(np.all((self.lo <= np.maximum(p, q)) & (self.hi >= np.minimum(p, q)), axis=1))
        d = q - p
        e1, e2 = self.e1[k], self.e2[k]
        h = np.cross(d, e2)
        det = (e1 * h).sum(1)
        with np.errstate(divide="ignore", invalid="ignore"):
            f = 1 / det
            o = p - self.a[k]
            u = f * (o * h).sum(1)
            g = np.cross(o, e1)
            v = f * (g @ d)
            t = f * (e2 * g).sum(1)
            ok = (np.abs(det) > 1e-12) & (u >= -1e-9) & (v >= -1e-9) & (u + v <= 1 + 1e-9) & (t >= 0) & (t <= 1)
        if not ok.any():
            return None
        n = np.flatnonzero(ok)[np.argmin(t[ok])]
        return float(t[n]) * float(np.linalg.norm(d)), self.names[k[n]], bool(np.cross(e1[n], e2[n]) @ d < 0)

    def floor(self, x, y, z, up=.6, down=1.0):
        """Height of the first surface under a point `up` above z."""
        h = self.hit((x, y, z + up), (x, y, z - down))
        return None if h is None else z + up - h[0]


HEADINGS = town.build().headings
CLOCKFACE_CELLS = {L.DIAL_CELL, L.DIALLIT_CELL, L.RACK_CELL} | {mani.FIRST_CELL + 10 * s + n for s, (count, _) in enumerate(mani.SLOTS) for n in range(count)}
DIAL, WHEELS = 0, 1                                             # the Clockface setting


@pytest.fixture(scope="module")
def world():
    return World()


def _steps(e, step=.3):
    n = max(1, int(e["len"] / step))
    return [(e["len"] * i / n, *PA.edge_pose(e, e["len"] * i / n)) for i in range(n + 1)]


CLIMBING = [e for e in PA.EDGES if e["kind"] in ("climb", "spur", "court", "kora")]


def _walkers_on(e):
    """A path on the yak's line carries the pack yak, the others a person."""
    yak = e["a"].startswith(("BY", "Y")) or e["b"].startswith(("BY", "Y")) or e["a"] == "CN" and e["b"] == "HDo"
    return ("yak", "person") if e["a"] == "CN" else ("yak",) if yak else ("person",)


# ---- the climb (docs/plans/2026-12-15-gompa-village-climb.md) --------------------------------------------------------
def test_the_lane_climbs_all_the_way_without_a_step():
    """Will, 2026-12-15: the houses and the prayer wheels are "all part of the inclined path (use stairs sparingly)"."""
    for line in (climb.WALK, climb.PERSON_LINE, climb.YAK_LINE):
        for p, q in zip(line.pts, line.pts[1:]):
            run = math.dist(p[:2], q[:2])
            assert -.04 < (q[2] - p[2]) / run < .40, (p, q)               # a stride on the inside of a bend is the steepest
        for s in range(0, int(line.length) - 4, 2):                       # over a yak's length or two: nothing steeper than it can walk
            p, q = line.point(s), line.point(s + 4)
            assert (q[2] - p[2]) / math.dist(p[:2], q[:2]) < .25, (s, p, q)
    assert abs(climb.WALK.pts[-1][2] - L.COURT_Z) < 1e-6


def test_the_hillside_is_one_closed_surface():
    """Nothing to see into: every edge of the hillside joins two triangles, except round its outside, where the cliff
    goes down from."""
    count = {}
    for t in climb.TRIS:
        for i in range(3):
            e = tuple(sorted((t[i], t[(i + 1) % 3])))
            count[e] = count.get(e, 0) + 1
    rim = {tuple(sorted((a, b))) for a, b in zip(climb.EDGE, climb.EDGE[1:] + climb.EDGE[:1])}
    assert {e for e, n in count.items() if n == 1} == rim and max(count.values()) == 2


def test_the_gate_is_roofed_and_its_floor_has_no_gap(world):
    """Will, 2026-12-15: the old way in was "uncapped so people can see in it", and came in at a corner."""
    g = L.GATE
    for i in range(41):
        x = g["x0"] - .6 + (L.COURT[0] + .6 - g["x0"] + .6) * i / 40
        for j in range(-4, 5):
            y = g["y"] + j / 4 * (g["clear"] / 2 - .06)
            z = world.floor(x, y, L.COURT_Z)
            want = L.COURT_Z if x > climb.WALK.pts[-1][0] else climb.lane_z(x, y)
            assert z is not None and abs(z - want) < .06, (x, y, z, want)
            if g["x0"] < x < g["x1"]:
                up = world.hit((x, y, L.COURT_Z + .2), (x, y, L.COURT_Z + 6))
                assert up and up[1] == "Gate" and abs(up[0] + .2 - g["head"]) < .1, (x, y, up)
    # straight in on one side: both walkers cross the court's edge within 10 degrees of square to it
    for line in (climb.PERSON_LINE, climb.YAK_LINE):
        (x0, y0, _), (x1, y1, _) = line.point(line.length - 1.5), line.pts[-1]
        assert abs(math.degrees(math.atan2(y1 - y0, x1 - x0))) < 10


def test_no_sky_shows_round_the_gate(world):
    """From above and from behind the gate, no line of sight down on to the join slips through into the hollow mountain:
    whatever it meets first it meets on its outer side, and on to the lane and the court it always meets something."""
    for eye in ((-9, -4, 27), (-9, 13, 27), (5, 8, 26), (2, -4, 25), (-2, 5, 33)):
        for i in range(13):
            for j in range(13):
                p = (-4.5 + 4.5 * i / 12, L.GATE["y"] - 3 + 6 * j / 12, L.COURT_Z)
                h = world.hit(eye, [a + (b - a) * 2 for a, b in zip(eye, p)])          # on past it, to the ground below
                assert h is None or h[2], (eye, p, h)
                assert h is not None or not L.pip(climb.PAVED, p[0], p[1]), (eye, p)


def test_every_walker_stands_on_the_drawn_ground(world):
    off = []
    for e in CLIMBING:
        for s, p, _ in _steps(e):
            z = world.floor(*p)
            if z is None or not -.09 < p[2] - z < .06:
                off.append((e["a"], e["b"], round(s, 1), [round(c, 2) for c in p], None if z is None else round(p[2] - z, 3)))
    assert not off, (len(off), off[:12])


def test_no_walker_passes_through_anything(world):
    """Lines swept along every path at shin, waist and head height, at both sides of the body and its middle."""
    hits = []
    for e in CLIMBING:
        for who in _walkers_on(e):
            _, width, tall = PA.L.KINDS[who]
            pts = [(s, p, d) for s, p, d in _steps(e) if not (e["kind"] == "spur" and s > e["len"] - .5) and not (e["b"] == "HDo" and s > e["len"] - .5)]
            for (s, p, d), (_, q, _) in zip(pts, pts[1:]):
                n = math.hypot(d[0], d[1])
                for side in (-.5, 0, .5):
                    o = (-d[1] / n * side * width, d[0] / n * side * width)
                    for h in (.45, 1.0, tall - .05):
                        k = world.hit((p[0] + o[0], p[1] + o[1], p[2] + h), (q[0] + o[0], q[1] + o[1], q[2] + h))
                        if k:
                            hits.append((who, e["a"], e["b"], round(s, 1), side, h, k[1]))
    assert not hits, (len(hits), hits[:12])


def test_houses_stand_clear_of_the_lane_and_of_each_other():
    sites = L.HOUSES + [L.BYRE]
    lane = climb.PAVED
    for k, h in enumerate(sites):
        fp = L.rect_poly(h[2], h[3], h[5], h[6], h[4])
        edge = [(a[0] + (b[0] - a[0]) * i / 12, a[1] + (b[1] - a[1]) * i / 12) for a, b in zip(fp, fp[1:] + fp[:1]) for i in range(12)]
        assert not any(L.pip(lane, *p) for p in edge), h[0]
        for o in sites[k + 1:]:
            other = L.rect_poly(o[2], o[3], o[5], o[6], o[4], .3)
            assert not any(L.pip(other, *p) for p in edge), (h[0], o[0])


@pytest.mark.parametrize("houses", [0, 14, 24])
def test_no_two_walkers_meet(houses):
    by_w = _hour(houses)
    worst = (9e9, None)
    for t in range(0, 7200):
        at = [(n, PA.pose(n, t / 2, by_w)) for n in by_w]
        out = [(n, p) for n, (p, _, vis, _, _) in at if vis]
        for i, (n, p) in enumerate(out):
            for m, q in out[i + 1:]:
                if abs(p[2] - q[2]) < 2:
                    worst = min(worst, (math.dist(p, q), (t / 2, n, m)))
    assert worst[0] > 1.3, worst


# ---- the show -------------------------------------------------------------------------------------------------------
DANCER_H, DANCER_HEAD, DANCER_CHEST = 2.05, 1.62, 1.25          # town.py dancer(): the hat's tip, the mask's centre, the sleeves
SHOW_MIN = {"dial": .20, "wheel": .18, "Drummer": .075, "Cymbalist": .075}    # of picture height, at the farthest; every dancer .08
CLOCK_FROM = {"the hour show at 10:00": 20.0, "the hour show at 12:00": 20.0}      # the pull-back from the yak; 0 elsewhere
SOLO = ("the solo dance at :45", 10, 45, 0.0, 12.0)
SHOW = (("the hour show at 10:00", 10, 0, 0.0, 30.0), ("the hour show at 12:00", 12, 0, 0.0, 30.0), ("the drummers at :30", 10, 30, 0.0, 12.0), SOLO)


def framed(cam, look, p):
    """Is the point inside the 16:9 picture of a camera at cam looking at look?"""
    f, d = np.subtract(look, cam), np.subtract(p, cam)
    right = np.cross(f, (0, 0, 1))
    up = np.cross(right, f)
    ahead = d @ f / np.linalg.norm(f)
    half = ahead * math.tan(math.radians(30))
    return ahead > 0 and abs(d @ right) / np.linalg.norm(right) < half * 16 / 9 and abs(d @ up) / np.linalg.norm(up) < half


def show_sight(world, segments=SHOW, back=0.0, face=DIAL):
    """(blocked sightlines, sizes too small) from timeline.py's own camera every half second of the shows; `back` moves
    the camera that many metres back along its view. The clock counts while it is in the picture: the hour show opens on
    the calling yak with the clock behind the camera (layout.py YAK_CLOSE), and must show it from CLOCK_FROM on."""
    tan = math.tan(math.radians(30))
    blocked, sizes, drawn = [], {}, {}
    for seg, hr, mi, s0, s1 in segments:
        for i in range(int((s1 - s0) * 2) + 1):
            s = s0 + i / 2
            w, cells = tl.frame(hr, mi, s, wheels=L.PRAYER_WHEELS_MAX, houses=L.HOUSES_MAX, effects={"Clockface": face})
            on = frozenset(c for c in CLOCKFACE_CELLS if cells[c])
            if on not in drawn:
                drawn[on] = world.showing(cells)
            cam, look = ([w[n, a] for a in "xyz"] for n in ("Camera", "LookAt"))
            n = math.dist(cam, look)
            look = [k - (k - c) / n * back for c, k in zip(cam, look)]
            cam = [c - (k - c) / n * back for c, k in zip(cam, look)]
            targets = []
            for k in range(L.DANCERS):
                if cells[L.SPLIT_DANCER_CELL] or (k == 0 and cells[L.SPLIT_SOLO_CELL]):
                    x, y, z = (w[f"DancerBody{k}", a] for a in "xyz")
                    if y < L.HALL[1] - .2:                              # out of the doorway
                        targets += [(f"Dancer{k}", (x, y, z + DANCER_HEAD), DANCER_H, .25), (f"Dancer{k}", (x, y, z + DANCER_CHEST), DANCER_H, .3)]
            if targets or cells[L.DRUM_CELL]:
                if L.DIAL_CELL in on:
                    targets.append(("dial", (L.DIAL["x"], L.DIAL["y"], L.DIAL["z"]), 2 * L.DIAL["r"], .15))
                if L.RACK_CELL in on:                                   # each wheel's digit, on the front of its drum
                    targets += [("wheel", (L.DIAL["x"] + x, L.DIAL["y"] - 1.65 - 1.5, L.DIAL["z"]), 5.28, .1) for _, x in mani.SLOTS]
            for who in ("Drummer", "Cymbalist"):
                if cells[L.DRUM_CELL] and w[who, "y"] < L.HALL[1] - .2:
                    targets.append((who, (w[who, "x"], w[who, "y"], w[who, "z"] + 1.55), 1.7, .25))
            for who, p, h, stop in targets:
                if who in ("dial", "wheel") and not framed(cam, look, p):
                    if s >= CLOCK_FROM.get(seg, 0):
                        blocked.append((seg, s, who, "outside the picture"))
                    continue
                d = math.dist(cam, p)
                sizes.setdefault(who, []).append(h / (2 * d * tan))
                k = drawn[on].hit(cam, [c + (q - c) * (1 - stop / d) for c, q in zip(cam, p)])
                if k:
                    blocked.append((seg, s, who, k[1]))
    return blocked, {w: min(v) for w, v in sizes.items() if min(v) < SHOW_MIN.get(w, .08)}


@pytest.mark.parametrize("face", (DIAL, WHEELS), ids=("dial", "wheels"))
def test_the_show_keeps_the_dial_and_dancers_in_clear_sight(world, face):
    """Will, 2026-12-03: "have we verified that the clock and dancers are visible (mostly closely)? last time the view was
    too far away AND obstructed by the prayer wheels"."""
    blocked, small = show_sight(world, face=face)
    assert not blocked, (len(blocked), blocked[:8])
    assert not small, small


@pytest.mark.parametrize("face", (DIAL, WHEELS), ids=("dial", "wheels"))
def test_the_long_horns_show_beside_either_clockface(world, face):
    """Will, 2027-01-02: "move them out so they also show beside the prayer wheels". Played out in
    every quarter's show (on the hour once the camera is back from the yak) and at rest, from halfway along to the bell."""
    hidden = []
    for hr, mi, s in ((10, 15, 4.0), (10, 30, 4.0), (10, 45, 4.0), (10, 0, 24.0), (10, 15, 9.5), (10, 30, 9.5), (10, 45, 9.5)):
        w, cells = tl.frame(hr, mi, s, effects={"Clockface": face})
        cam, look = ([w[n, a] for a in "xyz"] for n in ("Camera", "LookAt"))
        shown = world.showing(cells)
        for name, (x, y, z, way) in L.HORNS.items():
            for part in (.5, .75, .97):
                along = (part * L.HORN_LEN - L.HORN_BEHIND) * w[name, 3040]
                roll = math.tau * w[name, "b"]                          # about +y, which turns +x down
                tip = (x + way * along * math.cos(roll), y, z - way * along * math.sin(roll))
                assert tip[2] >= z, (name, "droops")
                hit = shown.hit(cam, tip)
                if hit or not framed(cam, look, tip):
                    hidden.append((f"{hr}:{mi:02}:{s:02.0f}", name, part, hit[1] if hit else "outside the picture"))
    assert not hidden, hidden


def test_the_long_horns_are_solid_from_outside():
    """Every face of each horn turns outward: seen in the engine, 2027-01-02, as half horns with their insides showing."""
    for name, (*_, way) in L.HORNS.items():
        mesh = town.build().models[name][0]
        for f in mesh.faces:
            p = np.array([mesh.vertices[i] for i in f])
            n, c = np.cross(p[1] - p[0], p[2] - p[0]), p.mean(0)
            if len(f) == town.HORN_SIDES:                                        # the two ends
                assert n[0] * (way if way * c[0] > 0 else -way) > 0, (name, c)
            else:
                assert n[1] * c[1] + n[2] * c[2] > 0, (name, c)


def _horn_growth():
    """{place along the horn: how much each of the six morph targets grows the radius there}, from HornL's mesh."""
    way, mesh = L.HORNS["HornL"][3], town.build().models["HornL"][0]
    growth = {}
    for v in mesh.vertices:
        targets = [town.horn_swell(v, way, place) for place in L.HORN_SWELL_AT]
        assert all(t[0] == v[0] for t in targets)
        growth[round((way * v[0] + L.HORN_BEHIND) / L.HORN_LEN, 4)] = [math.hypot(*t[1:]) / math.hypot(*v[1:]) - 1 for t in targets]
    return growth


@pytest.mark.parametrize("minute, first, count", ((0, 2.0, 20), (15, 1.2, 4), (30, 1.2, 4), (45, 1.2, 4)))
def test_the_long_horns_swell_from_mouthpiece_to_bell_as_they_sound(minute, first, count):
    """docs/plans/2027-01-02-gompa-long-horns.md: one way along, never more than the chosen size, and only while played out."""
    growth, top, last = _horn_growth(), 0, None
    for i in range(1, 30 * 20):
        s = i / 20
        w, cells = tl.frame(10, minute, s)
        weights = [cells[L.HORN_MORPH_CELL0 + k] for k in range(10)]
        assert weights[6:] == [1, 1, 1, 1]
        if not first <= s < first + count * L.HORN_SWELL_SECONDS:
            assert not any(weights[:6]), s
            continue
        assert w["HornL", 3040] > .9, s
        grown = {u: 1 + sum(k * g for k, g in zip(weights, gs)) for u, gs in growth.items()}
        u, size = max(grown.items(), key=lambda g: g[1])
        assert 1 <= size < 1 + 1.03 * L.HORN_SWELL, (s, size)
        top = max(top, size)
        beat = int((s - first) / L.HORN_SWELL_SECONDS + 1e-6)
        if size > 1.05:
            assert last is None or last[0] != beat or u >= last[1], (s, u, last)
            last = (beat, u)
    assert top > 1 + .95 * L.HORN_SWELL and last[0] == count - 1
    w, cells = tl.frame(10, 7, 0)
    assert w["HornL", 3040] == L.HORN_REST and not any(cells[L.HORN_MORPH_CELL0 + k] for k in range(6))


def test_the_show_check_can_fail(world):
    w, _ = tl.frame(10, 45, 6.0, wheels=L.PRAYER_WHEELS_MAX, houses=L.HOUSES_MAX)
    cam = [w["Camera", a] for a in "xyz"]
    m = [(a + b) / 2 for a, b in zip(cam, (L.DIAL["x"], L.DIAL["y"], L.DIAL["z"]))]
    fake = ("a board in the way", ((m[0] - 9, m[1], m[2] - 2), (m[0] + 9, m[1], m[2] - 2), (m[0], m[1], m[2] + 9)))
    at6 = ((SOLO[0], 10, 45, 6.0, 6.0),)
    assert not show_sight(world, at6)[0]
    assert any(b[2:] == ("dial", "a board in the way") for b in show_sight(World([fake]), at6)[0])
    assert any(b[2:] == ("wheel", "a board in the way") for b in show_sight(World([fake]), at6, face=WHEELS)[0])
    yak = (("the yak's close shot", 10, 0, 6.0, 6.0),)                  # no CLOCK_FROM of its own, so the clock is missed
    assert {b[2:] for b in show_sight(world, yak)[0]} >= {("dial", "outside the picture")}
    assert {"dial", "Dancer0"} <= set(show_sight(world, (SOLO,), back=40.0)[1])
    assert "wheel" in show_sight(world, (SOLO,), back=40.0, face=WHEELS)[1]


def test_the_still_view_shows_the_dial_large_enough():
    assert L.dial_fraction(L.STILL) >= .10


def _hour(n_houses):
    return PA.by_walker(PA.BASE_TRIPS + PA.VILL_TRIPS[n_houses])


@pytest.mark.parametrize("houses", [0, 1, 14, 24])
def test_the_director_walks_the_timetable(houses):
    """Every walker, every second of a daylight hour: where paths.py (the timetable) puts it, and drawn exactly
    when the portal rule says, except within a frame of a portal (both models step at different instants there)."""
    by_w = _hour(houses)
    worst, flips = 0.0, 0
    for sec in range(3600):
        w, cells = tl.frame(10, sec // 60, sec % 60, houses=houses)
        for name in WALKERS:
            if name not in by_w:                                         # no villagers at 0 houses
                assert cells[CELL[name]] == 0, (houses, sec, name)
                continue
            pos, _, vis, _, _ = PA.pose(name, sec, by_w)
            if cells[CELL[name]] != (1 if vis else 0):
                near = [PA.pose(name, sec + d, by_w)[2] for d in (-.3, .3)]
                assert near[0] != near[1], (houses, sec, name, vis, cells[CELL[name]])
                flips += 1
                continue
            if vis:
                d = math.hypot(w[name, "x"] - pos[0], w[name, "y"] - pos[1])
                # a yak's corner in the stable corridor and outside the byre is rounded (paths.softened): up to 40 cm inside it
                rounded = "Yak" in name and ((pos[0] > 18 and pos[1] > 5.4 and pos[2] > 17.5) or math.dist(pos[:2], (-22.85, -11.75)) < 2)
                # within 3 cm: the director keeps the bridge as its chord and adds the sag from x (paths.deck_drop),
                # so along the deck it runs up to 2 cm off the timetable's sagging polyline
                assert d < (.4 if rounded else .03), (houses, sec, name, (w[name, "x"], w[name, "y"]), pos)
                assert abs(w[name, "z"] - pos[2]) < .16, (houses, sec, name, w[name, "z"], pos)   # body bob, the deck's dip
                worst = max(worst, 0 if rounded else d)
    assert flips < 40, flips
    print(f"houses {houses}: worst {worst * 1000:.2f} mm, {flips} portal-instant differences")


@pytest.mark.parametrize("houses", [0, 1, 14, 24])
def test_no_walker_is_ever_scaled(houses):
    """The bug (2026-12-03): the caravan, the pack yak and the villagers grew out of nothing and shrank into nothing.
    Nothing that walks, nor its legs, may be written a scale, at any second of the hour, by day or by night."""
    walkers = tuple(n for n in WALKERS)
    for hour in (10, 22):
        for sec in range(0, 3600, 3):
            w, _ = tl.frame(hour, sec // 60, sec % 60, houses=houses)
            for (name, axis) in w:
                if name.startswith(walkers):
                    assert axis not in (3040, 3041, 3042), (houses, hour, sec, name, axis)


def test_trips_start_only_in_daylight_and_are_never_cut():
    """A villager or the pack yak out at dusk walks on until it is in at its door."""
    for name in ("Villager0", "Villager1", "PackYak"):
        seen = []
        for sec in range(17 * 3600, 19 * 3600, 2):
            seen.append(tl.frame(sec // 3600, sec // 60 % 60, sec % 60)[1][CELL[name]])
        # once a trip has begun it runs whole: the cell never drops out and back within a trip
        runs = "".join("1" if c else "0" for c in seen)
        assert "101" not in runs and "1001" not in runs, name


def test_prayer_wheels_turn_only_as_a_person_passes():
    """At rest unless a visible villager came within reach in the last WHEEL_TURN seconds; and the walk up the climb
    turns its wheels one after another. A turn is drawn by a turning drum on the wheel (timeline.wheel_state)."""
    turned = set()
    for sec4 in range(0, 3600 * 4, 3):
        sec = sec4 / 4
        shown, turning = tl.wheel_state(tl.frame(10, int(sec // 60), sec % 60, wheels=L.PRAYER_WHEELS_MAX))
        for i, a in turning.items():
            assert i in tl.WHEEL_PASSES and i in shown, (sec, i)
            if min(a, 1 - a) < 1e-9:
                continue
            turned.add(i)
            ok = False
            for back in range(0, int(tl.WHEEL_TURN * 4) + 2):
                t_ = sec - back / 4
                if t_ < 0:
                    break
                w2, c2 = tl.frame(10, int(t_ // 60), t_ % 60)
                for v in (0, 1):
                    if c2[L.VILLAGER_CELL0 + v] and math.hypot(w2[f"Villager{v}", "x"] - L.WHEELS[i][0],
                                                               w2[f"Villager{v}", "y"] - L.WHEELS[i][1]) <= tl.WHEEL_REACH + .3:
                        ok = True
                if ok:
                    break
            assert ok, (sec, i, a)
    on_climb = [i for i, wl in enumerate(L.WHEELS) if wl[5] == L.CLIMB_RUN]
    assert len(set(on_climb) & turned) > .8 * len(on_climb), (len(set(on_climb) & turned), len(on_climb))


def test_the_climb_has_its_wheels_on_the_right_going_up():
    """Pilgrims keep prayer wheels on their right: every drum on the climb is to the right of the lane going up, within
    reach, and both villagers turn it (the one coming down passes it too)."""
    run = [(k, w) for k, w in enumerate(L.WHEELS) if w[5] == L.CLIMB_RUN]
    assert len(run) == 108
    for k, wheel in run:
        _, s, _ = climb.PERSON_LINE.nearest(wheel[0], wheel[1])
        (x, y, _), (ux, uy) = climb.PERSON_LINE.at(s)
        right = (wheel[0] - x) * uy - (wheel[1] - y) * ux
        assert .6 < right < tl.WHEEL_REACH, (k, right)
        assert {term[0] for term in tl.WHEEL_PASSES.get(k, [])} == {"Villager0", "Villager1"}, k


def test_settings_switch_whole_sites_and_nothing_moves():
    for n in (0, 1, 3, 4, 14, 23, 24):
        cells = tl.frame(21, 40, 0, houses=n)[1]
        assert [tl.house_shown(cells, k) for k in range(24)] == [True] * n + [False] * (24 - n), n
        assert [tl.lit_shown(cells, k) for k in range(24)] == [True] * n + [False] * (24 - n), n
        # each house drawn once: whole blocks of four as one mesh, the rest on their own
        own = [k for k in range(24) if cells[L.HOUSE_CELL0 + k]]
        assert own == list(range(n - n % L.HOUSE_BLOCK, n)), (n, own)
        assert sum(cells[L.HOUSE_BLOCK_CELL0 + b] for b in range(6)) == n // L.HOUSE_BLOCK
        assert not any(cells[L.LIT_CELL0 + k] and cells[L.LIT_BLOCK_CELL0 + k // 4] for k in range(24))
    for cloud, (tr, op) in ((0, (1, 0)), (1, (0, 1))):
        cells = tl.frame(12, 7, 0, cloud=cloud)[1]
        assert (cells[L.CLOUD_TRANSLUCENT_CELL], cells[L.CLOUD_OPAQUE_CELL]) == (tr, op)


def test_wheels_switch_as_a_complete_arrangement():
    for enabled in (0, 1):
        w, cells = tl.frame(12, 7, 0, wheels=enabled)
        shown, turning = tl.wheel_state((w, cells))
        assert shown == (set(range(L.PRAYER_WHEELS_MAX)) if enabled else set())
        if not enabled:
            assert not turning
    assert set(tl.WHEEL_PASSES) == set(range(L.PRAYER_WHEELS_MAX))


def test_the_still_view_is_the_fitted_view():
    w = tl.frame(10, 7, 0, still=1)[0]
    assert math.dist([w["Camera", a] for a in "xyz"], L.STILL[:3]) < 1e-6
    assert math.dist([w["LookAt", a] for a in "xyz"], L.STILL[3:]) < 1e-6
