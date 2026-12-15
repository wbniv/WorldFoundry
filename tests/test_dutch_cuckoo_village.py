"""Exercise the shipped director in the engine's zForth interpreter, including clock jumps."""
import json
import sys
from unittest.mock import patch
from pathlib import Path

import pytest
import level_modules

ROOT = Path(__file__).resolve().parents[1]
HERE = ROOT / 'wflevels/dutch_cuckoo_village'


def test_tulpenkade_director(tmp_path):
    # The existing clock VM harness imports several levels by unqualified name.
    with patch.dict(sys.modules), patch.object(sys, "path", list(sys.path)), pytest.MonkeyPatch.context() as monkeypatch:
        check_director(tmp_path, monkeypatch)


def check_director(tmp_path, monkeypatch):
    import verify_cuckoo_village_forth as village_vm
    monkeypatch.setitem(sys.modules, 'forth', village_vm.forth)
    monkeypatch.setitem(sys.modules, 'timeline', village_vm.tl)
    director = level_modules.load('dutch_cuckoo_village', 'director')
    ix = json.loads((HERE / 'actor-map.json').read_text())['indices']
    fields = {'Camera motion': 129, 'Window lights': 130, 'Rain': 131, 'Time of day': 132}
    vm = village_vm.mm

    class Dutch:
        @staticmethod
        def default_indices():
            return ix

        @staticmethod
        def definitions(indices):
            return director.script(indices, fields).rsplit('quay-tick', 1)[0]

    monkeypatch.setattr(vm, 'forth', Dutch)
    monkeypatch.setattr(vm, 'HOST', village_vm.HOST.replace('eval("cv-tick")', 'eval("quay-tick")'))
    monkeypatch.setattr(vm, 'CONSTANTS', village_vm.CONSTANTS)
    ids, _ = vm.build(tmp_path)
    with (tmp_path / 'bootstrap.fth').open('a') as f:
        f.write('\n: property@ 178 sys ;\n')
    host = vm.Host(tmp_path, ids)
    try:
        def sample(hour, minute, second):
            err, before, after, writes = host.frame(hour*3600 + minute*60 + second)
            assert (err, before, after) == (0, 0, 0)
            return {(name, axis): writes[index, ids[axis]]
                    for name, index in ix.items() for axis in ('X_POS','Y_POS','Z_POS','ROTATION_A','ROTATION_B')
                    if (index, ids[axis]) in writes}

        def cell(index):
            host.proc.stdin.write(f'R {index}\n')
            host.proc.stdin.flush()
            return float(host.proc.stdout.readline().split()[-1])

        # Skydome: the night dome, with day and twilight crossfading over it; the lights follow.
        for hour, minute, day, warm, sun_red in ((0,0,0,0,.20),(6,0,.5,.45,.63),(12,0,1,0,.78),
                                                 (18,0,.5,.45,.63),(23,59,0,0,.20)):
            writes = host.frame(hour*3600 + minute*60)[3]
            assert writes[ix['DutchSkyDay'], 3051] == pytest.approx(day, abs=.001)
            assert writes[ix['DutchSkyWarm'], 3051] == pytest.approx(warm, abs=.001)
            assert writes[ix['Sun'], 3048] == pytest.approx(sun_red, abs=.001)
            # only the layers this moment needs: night by night, day by day, all three through dawn and dusk
            assert [cell(c) for c in director.SKY_CELLS] == [int(day < .999), int(day > .001), int(warm > .005)]

        # Time of day: the sky, the lights and the windows of another moment; everything else keeps the real time.
        look = {ix[name] for name in ('DutchSkyDay','DutchSkyWarm','Sun','Ambient')}
        shown = (*director.SKY_CELLS, *range(200,208))
        def frame(when, choice):
            host.proc.stdin.write(f'P {ix["DutchCuckooVillageSettings"]} 132 {choice}\n')
            result = host.frame(when)
            assert result[:3] == (0, 0, 0)
            return result[3], [cell(c) for c in shown], [cell(c) for c in (215, 216, director.FRY_QUEUE_VIS)]
        for when in (10*3600+8*60+30, 22*3600+8*60+30, 11*3600+9):
            real = frame(when, 0)
            for choice in (1, 2, 3, 4, 0):
                then = frame(director.tod.look_seconds(choice, when), 0)
                got = frame(when, choice)
                assert got[0] == {k: (then if k[0] in look else real)[0][k] for k in real[0]}, (when, choice)
                assert got[1] == then[1] and got[2] == real[2], (when, choice)
        host.proc.stdin.write(f'P {ix["DutchCuckooVillageSettings"]} 132 0\n')

        for hour, start, end in ((10,-9.45,3.75),(11,3.75,-9.45),(0,-9.45,3.75)):
            for sec, lift in ((24,0),(0,0),(2,.108),(4,.216),(10,.216),(16,.216),(21,0)):
                pose = sample(hour,0,sec)
                assert pose['BridgeLeaf','ROTATION_A'] == pytest.approx(lift)
                assert pose['BridgeBeam','ROTATION_A'] == pytest.approx(lift)
                assert pose['cs_wide','X_POS'] == pytest.approx(director.ROUTE[0][0])
                pos = pose['BulbBarge','X_POS']
                if sec in (0,2,4):
                    assert pos == pytest.approx(start)
                elif sec == 24:
                    assert pos == pytest.approx(end)
                else:
                    assert min(start,end) < pos < max(start,end)
        for minute in (15,30,45):
            pose=sample(10,minute,4)
            assert pose['BridgeLeaf','ROTATION_A'] == 0
            assert pose['BulbBarge','X_POS'] == pytest.approx(3.75)
            assert pose['tower_figure_'+str(minute//15),'ROTATION_A'] > 0
        a,b,c=(sample(10,7,s) for s in (20,25,32))
        assert a['WeighedWheel','X_POS'] < b['WeighedWheel','X_POS']
        assert a['WeighedWheel','X_POS'] == c['WeighedWheel','X_POS']
        assert b['CheesePan','Z_POS'] < b['WeightPan','Z_POS']
        assert sample(10,8,0)['minute_hand','ROTATION_B'] == pytest.approx(48/360)
        assert sample(10,8,0)['hour_hand','ROTATION_B'] == pytest.approx(304/360)
        assert sample(10,5,3)['cs_wide','X_POS'] != pytest.approx(director.STILL[0])
        host.proc.stdin.write(f'P {ix["DutchCuckooVillageSettings"]} 129 1\n')
        flights = [f'RainFlight{i:02}' for i in range(director.RAIN_GROUPS)]
        def visible_flights():
            return sum(cell(director.RAIN_CELL+i) for i in range(len(flights)))

        # Check frame-to-frame travel in the real VM across the minute rollover.
        # The only upward step allowed is from below the canal to above the tower.
        pose = sample(10,0,58.75)
        for frame in range(1,66):
            following = sample(10,0,58.75+frame*.04)
            wraps = 0
            for i,name in enumerate(flights):
                dz = following[name,'Z_POS'] - pose[name,'Z_POS']
                dx = following[name,'X_POS'] - pose[name,'X_POS']
                if dz > 0:
                    assert pose[name,'Z_POS'] < 0 and following[name,'Z_POS'] > 8
                    wraps += 1
                else:
                    assert dz == pytest.approx(-director.RAIN_TRAVEL*.04/(2,2.5)[i%2], abs=.001)
                assert dx == pytest.approx(-dz*director.RAIN_WIND, abs=.001)
            assert wraps <= 2
            pose = following

        for sec in (5,85):
            sample(10,0,sec)
            assert 0 < visible_flights() < len(flights)
        for h,m,s,rain,drips in ((23,0,10,1,1),(10,1,45,0,1),(2,2,5,0,0)):
            pose=sample(h,m,s)
            for name,axis,want in zip(['cs_wide']*3+['LookAt']*3,['X_POS','Y_POS','Z_POS']*2,director.STILL):
                assert pose[name,axis] == pytest.approx(want)
            assert (visible_flights(),cell(216)) == (rain*len(flights),drips)
        assert cell(200)==1
        host.proc.stdin.write(f'P {ix["DutchCuckooVillageSettings"]} 130 0\n')
        sample(2,2,5)
        assert cell(200)==0

        # Rain (Will, 2026-12-12: an On/Off setting like the other costly effects). Off hides every rain mailbox in the
        # middle of a shower, live; back On, the shower is exactly where it would have been.
        def rain_cells():
            return [cell(c) for c in director.RAIN_CELLS]
        sample(23,0,10)
        wet = rain_cells()
        assert wet[0] == 1 and sum(wet[1:1+director.RING_FRAMES]) == 1 and sum(wet) == 2+len(flights)
        host.proc.stdin.write(f'P {ix["DutchCuckooVillageSettings"]} 131 0\n')
        for sec in (10, 10.04, 45, 100):
            sample(23,0,sec)
            assert rain_cells() == [0]*len(director.RAIN_CELLS), sec
        host.proc.stdin.write(f'P {ix["DutchCuckooVillageSettings"]} 131 1\n')
        sample(23,0,10)
        assert rain_cells() == wet

        # The fry stall keeps Vleminckx's hours (Will, 2026-12-06): shut before 11:00, the doors swing open over 6 s,
        # open all afternoon, shut at 19:00, or at 20:00 on Thursdays; the queue shows only while it is open.
        # WALL_DAY 0 is 2000-01-01, a Saturday; day 5 is a Thursday.
        def fry(day, h, m, s):
            host.proc.stdin.write(f'M {ids["WALL_DAY"]} {day}\n')
            w = host.frame(h*3600 + m*60 + s)[3]
            return w[ix['FryDoorL'], ids['ROTATION_C']], w[ix['FryDoorR'], ids['ROTATION_C']], cell(director.FRY_QUEUE_VIS)
        shut, wide = (0, 0, 0), (-.47, .47, 1)
        for day, h, m, s, want in ((0,10,59,58,shut),(0,11,0,10,wide),(0,15,0,0,wide),(0,18,59,58,wide),
                                   (0,19,0,10,shut),(5,19,0,10,wide),(5,19,30,0,wide),(5,20,0,10,shut),(1,23,0,0,shut)):
            assert fry(day, h, m, s) == pytest.approx(want), (day, h, m, s)
        left, right, queue = fry(0, 11, 0, 2)
        assert -.47 < left < 0 < right < .47 and left == pytest.approx(-right) and queue == 0      # swinging open
        left, right, queue = fry(0, 19, 0, 4)
        assert -.47 < left < 0 < right < .47 and queue == 0                                         # swinging shut
    finally:
        host.close()


def test_nothing_stands_in_the_canals():
    """Will, 2026-12-02: "on the dutch level, some objects extend into the water". A back-row house stood 0.15 m in the
    side canal and the quay coping and bollards sat half over the water. Nothing but the boats, the bridges, the
    landing stage, the slipway and the water's own glints may reach more than 2.5 cm over a canal below 0.6 m."""
    with patch.dict(sys.modules), patch.object(sys, "path", list(sys.path)):
        town = level_modules.load('dutch_cuckoo_village', 'town')
        models = town.build().models
    lip = 0.025

    def in_canal(x, y):
        front = -4.345 + lip < y < -1.70 - lip and -11.9 < x < 11.9
        side = 6.575 + lip < x < 8.305 - lip and -1.70 <= y < 10.84
        return front or side

    def meant_to_be_there(x, y):
        bridge = abs(x - town.BRIDGE[0]) < 0.75 and -4.6 < y < -1.5           # the lifting bridge and its posts
        stage = 3.0 < x < 4.8 and -4.6 < y < -3.6                                # the landing stage on its posts
        arches = any(abs(y - a) < 0.45 for a in (4.5, 9.2)) and 6.0 < x < 8.9    # the two arch bridges over the side canal
        rails = 5.0 < x < 6.575 and y < -1.70                                    # the slipway's rails, into the main canal only
        return bridge or stage or arches or rails

    # The slipway's shed and the boat on it are checked like everything else: its legs once stood in the side canal.
    allowed = ('BulbBarge', 'Wake', 'Dinghy', 'Bridge', 'WaterGlints', 'Rain', 'Lamplight')
    bad = []
    for name, (mesh, at, _) in models.items():
        if name.startswith(allowed):
            continue
        for v in mesh.vertices:
            x, y, z = (v[i] + at[i] for i in range(3))
            if 0.02 < z < 0.6 and in_canal(x, y) and not meant_to_be_there(x, y):
                bad.append((name, round(x, 2), round(y, 2), round(z, 2)))
    assert not bad, bad[:10]
