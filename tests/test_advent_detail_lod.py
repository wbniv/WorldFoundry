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

    def frame(eye_x, master=1, lod=1):
        for address, value in [(forth.OUT_E, eye_x), (forth.OUT_E + 1, 0), (forth.OUT_E + 2, 0),
                               (forth.CENTRE0, 87), (forth.CENTRE0 + 1, 0), (forth.CENTRE0 + 2, 0),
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
        frame(-2)       # 89 m: visible stays visible inside the hysteresis band
        assert cells[layout.VIS_DETAIL0] == 1
        frame(-6)       # 93 m: hide
        assert cells[layout.VIS_DETAIL0] == 0
        frame(-4)       # 91 m: hidden stays hidden inside the band
        assert cells[layout.VIS_DETAIL0] == 0
        frame(0)        # 87 m: show
        assert cells[layout.VIS_DETAIL0] == 1
        frame(-6, lod=0)
        assert cells[layout.VIS_DETAIL0] == 1
        frame(-6, master=0, lod=0)
        assert cells[layout.VIS_DETAIL0] == 0
    finally:
        proc.stdin.close()
        proc.wait(timeout=10)
