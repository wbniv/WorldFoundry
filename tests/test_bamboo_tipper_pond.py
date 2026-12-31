import importlib.util
import math
from pathlib import Path

path=Path(__file__).resolve().parents[1]/'wflevels/bamboo_tipper_pond/model.py'
spec=importlib.util.spec_from_file_location('bamboo_model',path)
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)


def test_clock_orbits_and_rollover():
    assert m.phases(0,0,0)==m.phases(12,0,0)==(0,0)
    h,k=m.phases(10,8,22)
    assert math.isclose(h,(10+8/60+22/3600)/12)
    assert math.isclose(k,(8+22/60)/60)
    a=m.phases(11,59,59.999);b=m.phases(12,0,0)
    assert all(math.dist(m.orbit(3,x),m.orbit(3,y))<.001 for x,y in zip(a,b))


def test_tipper_cycle():
    assert m.tip_angle(0)==m.tip_angle(3)==0
    assert m.tip_angle(1)==m.tip_angle(2)==.10
    assert m.fill(0)==m.fill(3)==0
    assert m.fill(59) > .98


def test_camera_path_closes_and_approaches_tipper():
    assert math.dist(m.camera_pose(0),m.camera_pose(60))<1e-9
    assert m.camera_pose(30)[0]>6
    eps=.001
    for t in range(0,60,10):
        a,b,c=(m.camera_pose(t-eps),m.camera_pose(t),m.camera_pose(t+eps))
        assert all(abs((y-x)-(z-y))<1e-5 for x,y,z in zip(a,b,c))


def test_seeded_grove_clearances(monkeypatch):
    levels = path.parents[1]
    for folder in (levels, levels/'clock_common', path.parent):
        monkeypatch.syspath_prepend(str(folder))
    import planting
    rows = list(planting.sites())
    assert rows == list(planting.sites())
    assert [(g, k) for g, k, _ in rows] == [(g, k) for g in range(8) for k in range(6)]
    roots = []
    for group, slot, p in rows:
        assert (p.x < 0) == (group % 2 == 0)
        assert math.hypot(p.x, p.y) > 4.81 and abs(p.x) > 1.1
        toe, _ = m.bank_profile(math.atan2(p.y, p.x))[0]
        assert math.hypot(p.x, p.y) + .11 < toe
        assert all(math.dist(root, (p.x, p.y)) >= .27 for root in roots)
        roots.append((p.x, p.y))
        mesh = planting.stalk(group, slot, p)
        assert all(abs(p.x + x) < 10 and abs(p.y + y) < 10 for x, y, z in mesh.vertices)


def test_export_preserves_hidden_garden_positions():
    import re
    source = path.with_name('bamboo_tipper_pond.lev').read_text()

    def position(actor):
        row = source.split(f"{{ 'NAME' \"{actor}\" }}\n", 1)[1].splitlines()[0]
        return tuple(float(n) for n in re.findall(r'(-?\d+\.\d+)\(1\.15\.16\)', row))

    for part in ('RimGlass', 'RimLantern'):
        assert math.dist(position(part), (0, 5.12, 0)) < .001
    roots = [position(f'Culm{g}_{s}') for g in range(8) for s in range(6)]
    assert len(set(roots)) == 48
    assert all(math.hypot(x, y) > 4.81 and abs(z + .15) < .001 for x, y, z in roots)


def test_bank_has_a_continuous_rolling_crest():
    sections = [m.bank_profile(i*math.tau/80) for i in range(80)]
    for section in sections:
        assert all(a[0] < b[0] for a, b in zip(section, section[1:]))
        assert section[0][1] == -.14 and section[-1][1] < -.14
    assert math.dist(m.bank_profile(0)[2], m.bank_profile(math.tau)[2]) < 1e-8
    crest = [max(section, key=lambda point: point[1])[0] for section in sections]
    # A square perimeter has sharp radial changes at the four diagonals.
    assert max(crest) - min(crest) > 1
    assert max(abs(crest[i] - 2*crest[i-1] + crest[i-2]) for i in range(80)) < .2
