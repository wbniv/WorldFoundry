"""Check the building-detail LOD word in the real zForth VM."""
import subprocess
import sys
import types
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tests'))
import verify_advent_24_buildings_forth as verify
import verify_minute_machine_forth as mm


def test_normal_wide_view_keeps_building_detail():
    layout = verify.L
    nearest_cutoff = layout.DETAIL_LOD_DISTANCE - layout.DETAIL_LOD_HYSTERESIS
    assert all(math.dist(layout.WIDE_EYE, layout.plaque_centre(day)) < nearest_cutoff for day in range(1, 25))


def test_the_orbit_and_the_steering_keep_building_detail_to_both_ends():
    """At 90 m the far houses lost their frames, and since 2026-12-16 their painted side walls, whenever the orbit came to an end."""
    layout = verify.L
    nearest_cutoff = layout.DETAIL_LOD_DISTANCE - layout.DETAIL_LOD_HYSTERESIS
    for step in range(-20, 21):
        turn = 2 * math.pi * layout.STEER_AZ_MAX * step / 20
        for z in (0, layout.DRIFT_Z):
            eye = (layout.ORBIT_R * math.sin(turn), layout.WIDE_LOOK[1] - layout.ORBIT_R * math.cos(turn), layout.WIDE_EYE[2] + z)
            assert all(math.dist(eye, layout.plaque_centre(day)) < nearest_cutoff for day in range(1, 25)), (step, z)


def test_distance_hysteresis_and_live_switches(tmp_path):
    forth, layout = verify.AF, verify.L
    host_src = mm.HOST.replace('static std::map<int, float> mbx;',
                               'static std::map<int, float> mbx;\nstatic std::vector<int> mwrites;')
    host_src = host_src.replace('mbx[i] = v; }', 'mbx[i] = v; mwrites.push_back(i); }')
    host_src = host_src.replace('writes.clear(); fins.clear();', 'writes.clear(); fins.clear(); mwrites.clear();')
    host_src = host_src.replace('eval("mm-tick")', 'eval("av-detail-lod")')
    host_src = host_src.replace('for (auto& w : writes) printf(',
                                'for (int i : mwrites) printf("M %d %.9g\\n", i, mbx[i]);\n      for (auto& w : writes) printf(')
    gen = types.SimpleNamespace(default_indices=forth.default_indices,
                                definitions=lambda ix: '\n'.join(forth.base_words() + forth.detail_lod_words(ix, forth.DEFAULT_FIELDS)))
    mm.build_with(tmp_path, host_src, [], gen)
    with (tmp_path / 'bootstrap.fth').open('a') as f:
        f.write('\n: property@ nip 1000 + read-mailbox 1 ;\n')
    proc = subprocess.Popen([str(tmp_path / 'host'), str(tmp_path / 'bootstrap.fth'), str(tmp_path / 'director.fth')],
                            stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
    cells = {}
    near = layout.DETAIL_LOD_DISTANCE - layout.DETAIL_LOD_HYSTERESIS           # shown again under this, hidden over near + 4

    def frame(eye_x, master=1, lod=1):
        for address, value in [(forth.OUT_E, eye_x), (forth.OUT_E + 1, 0), (forth.OUT_E + 2, 0),
                               (forth.CENTRE0, near - 1), (forth.CENTRE0 + 1, 0), (forth.CENTRE0 + 2, 0),
                               (layout.VIS_DETAIL, master), (1000 + forth.DEFAULT_FIELDS[forth.DETAIL_LOD_FIELD], lod)]:
            proc.stdin.write(f'M {address} {value}\n')
        proc.stdin.write('T\n')
        proc.stdin.flush()
        assert proc.stdout.readline().split() == ['RESULT', '0', 'dsp', '0', 'rsp', '0']
        writes = []
        while True:
            row = proc.stdout.readline().split()
            if row == ['END']:
                break
            assert row[0] == 'M'
            address, value = int(row[1]), float(row[2])
            cells[address] = value
            writes.append(address)
        return writes

    try:
        frame(0)
        assert cells[layout.VIS_DETAIL0] == 1
        assert not any(layout.VIS_DETAIL0 <= i < layout.VIS_DETAIL0 + 24 for i in frame(0))
        frame(-2)       # near + 1 m: visible stays visible inside the hysteresis band
        assert cells[layout.VIS_DETAIL0] == 1
        frame(-6)       # near + 5 m: hide
        assert cells[layout.VIS_DETAIL0] == 0
        frame(-4)       # near + 3 m: hidden stays hidden inside the band
        assert cells[layout.VIS_DETAIL0] == 0
        frame(0)        # near - 1 m: show
        assert cells[layout.VIS_DETAIL0] == 1
        frame(-6, lod=0)
        assert cells[layout.VIS_DETAIL0] == 1
        frame(-6, master=0, lod=0)
        assert cells[layout.VIS_DETAIL0] == 0
    finally:
        proc.stdin.close()
        proc.wait(timeout=10)


def test_side_walls_follow_the_detail_the_paintings_and_the_lit_windows(tmp_path):
    """av-sides: a painted side wall shows with its building's detail while the painted facades are on, its lit windows with the front's."""
    forth, layout = verify.AF, verify.L
    host_src = mm.HOST.replace('eval("mm-tick")', 'eval("av-sides")')
    host_src = host_src.replace('for (auto& w : writes) printf(', 'for (auto& m : mbx) printf("M %d %.9g\\n", m.first, m.second);\n      for (auto& w : writes) printf(')
    gen = types.SimpleNamespace(default_indices=forth.default_indices, definitions=lambda ix: '\n'.join(forth.base_words() + forth.side_words()))
    mm.build_with(tmp_path, host_src, [], gen)
    facades = layout.VIS_LOOK0 + layout.LOOKS.index('facades')
    proc = subprocess.Popen([str(tmp_path / 'host'), str(tmp_path / 'bootstrap.fth'), str(tmp_path / 'director.fth')],
                            stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
    try:
        for detail in (0, 1):
            for faces in (0, 1):
                for lit in (0, 1):
                    cells = {facades: faces}
                    for d in range(24):                          # door 7 the other way round: each door follows its own cells
                        cells[layout.VIS_DETAIL0 + d], cells[layout.VIS_FACADE_LIT0 + d] = (1 - detail, 1 - lit) if d == 6 else (detail, lit)
                    proc.stdin.write(''.join(f'M {a} {v}\n' for a, v in cells.items()) + 'T\n')
                    proc.stdin.flush()
                    assert proc.stdout.readline().split() == ['RESULT', '0', 'dsp', '0', 'rsp', '0']
                    got = {}
                    while (row := proc.stdout.readline().split()) != ['END']:
                        got[int(row[1])] = float(row[2])
                    for d in range(24):
                        mine, light = cells[layout.VIS_DETAIL0 + d], cells[layout.VIS_FACADE_LIT0 + d]
                        assert got[layout.VIS_SIDE0 + d] == mine * faces and got[layout.VIS_SIDE_LIT0 + d] == mine * light
    finally:
        proc.stdin.close()
        proc.wait(timeout=10)
