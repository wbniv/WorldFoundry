"""Exercise the candidate moon scheduler in the shipped zForth VM."""
import importlib.util
import math
import subprocess
import sys
import types
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tests'))
sys.path.insert(0, str(ROOT / 'wflevels/advent_24_buildings'))
import verify_minute_machine_forth as mm


def load(name, file):
    spec = importlib.util.spec_from_file_location(name, ROOT / 'wflevels/advent_24_buildings' / file)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_scheduler_in_real_vm(tmp_path):
    mf = load('advent_moon_forth', 'moon_forth.py')
    ref = load('advent_moon_phase', 'moon_phase.py')
    host = mm.HOST.replace('static std::map<int, float> mbx;',
                           'static std::map<int, float> mbx;\nstatic std::vector<int> mwrites;')
    host = host.replace('mbx[i] = v; }', 'mbx[i] = v; mwrites.push_back(i); }')
    host = host.replace('writes.clear(); fins.clear();', 'writes.clear(); fins.clear(); mwrites.clear();')
    host = host.replace('eval("mm-tick")', 'eval("moon-tick")')
    host = host.replace('for (auto& w : writes) printf(',
                        'for (int i : mwrites) printf("M %d %.9g\\n", i, mbx[i]);\n      for (auto& w : writes) printf(')
    gen = types.SimpleNamespace(default_indices=lambda: {}, definitions=lambda ix: mf.definitions())
    ids, _ = mm.build_with(tmp_path, host, ['WALL_DAY', 'WALL_HOUR', 'WALL_MINUTE', 'WALL_UTC_OFFSET'], gen)
    proc = subprocess.Popen([str(tmp_path / 'host'), str(tmp_path / 'bootstrap.fth'), str(tmp_path / 'director.fth')],
                            stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
    cells = [0] * mf.MOON_PHASE_COUNT
    values = {}

    def frame(day, hour, minute, offset):
        for key, value in [('WALL_DAY', day), ('WALL_HOUR', hour), ('WALL_MINUTE', minute), ('WALL_UTC_OFFSET', offset)]:
            proc.stdin.write(f'M {ids[key]} {value}\n')
        proc.stdin.write('T\n')
        proc.stdin.flush()
        result = proc.stdout.readline().split()
        assert result == ['RESULT', '0', 'dsp', '0', 'rsp', '0']
        writes = []
        while True:
            row = proc.stdout.readline().split()
            if row == ['END']:
                break
            assert row[0] == 'M'
            addr, value = int(row[1]), float(row[2])
            writes.append(addr)
            values[addr] = value
            if mf.MOON_VISIBILITY_BASE <= addr < mf.MOON_VISIBILITY_BASE + mf.MOON_PHASE_COUNT:
                cells[addr - mf.MOON_VISIBILITY_BASE] = int(value)
        assert sum(cells) == 1
        expected = ref.phase_index(ref.phase(day, hour, minute, 0, offset))
        assert cells[expected] == 1
        assert math.isclose(values[mf.MOON_ILLUMINATION],
                            ref.illuminated_fraction(ref.phase(day, hour, minute, 0, offset)), abs_tol=.003)
        return writes

    try:
        start = frame(9840, 0, 0, 0)
        assert sum(mf.MOON_VISIBILITY_BASE <= i < mf.MOON_VISIBILITY_BASE + mf.MOON_PHASE_COUNT for i in start) == mf.MOON_PHASE_COUNT
        assert frame(9840, 0, 0, 0) == []
        assert not any(mf.MOON_VISIBILITY_BASE <= i < mf.MOON_VISIBILITY_BASE + mf.MOON_PHASE_COUNT for i in frame(9840, 0, 1, 0))
        changed = frame(9848, 0, 0, 0)
        assert sum(mf.MOON_VISIBILITY_BASE <= i < mf.MOON_VISIBILITY_BASE + mf.MOON_PHASE_COUNT for i in changed) == 2
        frame(9840, 0, 0, 420)
        # Sample both a forward-running clock and backward jumps in a variety
        # of time zones; compare each resulting phase slot to the reference.
        for day in range(9497, 9862, 7):
            frame(day, 12, 17, 0)
        for day in range(9861, 9496, -17):
            frame(day, 23, 45, -300)
    finally:
        proc.stdin.close()
        proc.wait(timeout=10)
