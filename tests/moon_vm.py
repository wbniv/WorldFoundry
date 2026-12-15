"""The lunar scheduler of wflevels/clock_common/moon_forth.py alone in the real zForth VM (tests/verify_minute_machine_forth.py's host)."""
import importlib.util
import subprocess
import sys
import types
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'tests'), str(ROOT / 'wflevels/clock_common')]
import verify_minute_machine_forth as mm


def load(name):
    spec = importlib.util.spec_from_file_location('moon_vm_' + name, ROOT / 'wflevels/clock_common' / (name + '.py'))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


MF, REF = load('moon_forth'), load('moon_phase')


class MoonVM:
    """frame() runs moon-tick for one wall clock and returns the mailboxes it wrote, in order; values keeps every mailbox's last value."""

    def __init__(self, tmp, nearest=False):
        host = mm.HOST.replace('static std::map<int, float> mbx;', 'static std::map<int, float> mbx;\nstatic std::vector<int> mwrites;')
        host = host.replace('mbx[i] = v; }', 'mbx[i] = v; mwrites.push_back(i); }')
        host = host.replace('writes.clear(); fins.clear();', 'writes.clear(); fins.clear(); mwrites.clear();')
        host = host.replace('eval("mm-tick")', 'eval("moon-tick")')
        host = host.replace('for (auto& w : writes) printf(', 'for (int i : mwrites) printf("M %d %.9g\\n", i, mbx[i]);\n      for (auto& w : writes) printf(')
        gen = types.SimpleNamespace(default_indices=lambda: {}, definitions=lambda ix: MF.definitions(nearest=nearest))
        self.ids, _ = mm.build_with(tmp, host, ['WALL_DAY', 'WALL_HOUR', 'WALL_MINUTE', 'WALL_UTC_OFFSET'], gen)
        self.proc = subprocess.Popen([str(tmp / 'host'), str(tmp / 'bootstrap.fth'), str(tmp / 'director.fth')],
                                     stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
        self.values = {}

    def frame(self, day, hour, minute, offset=0):
        for key, value in (('WALL_DAY', day), ('WALL_HOUR', hour), ('WALL_MINUTE', minute), ('WALL_UTC_OFFSET', offset)):
            self.proc.stdin.write(f'M {self.ids[key]} {value}\n')
        self.proc.stdin.write('T\n')
        self.proc.stdin.flush()
        assert self.proc.stdout.readline().split() == ['RESULT', '0', 'dsp', '0', 'rsp', '0']
        writes = []
        while (row := self.proc.stdout.readline().split()) != ['END']:
            assert row[0] == 'M'
            writes.append(int(row[1]))
            self.values[int(row[1])] = float(row[2])
        return writes

    @property
    def shown(self):
        """The one shape whose visibility cell is set."""
        lit = [i for i in range(MF.MOON_PHASE_COUNT) if self.values[MF.MOON_VISIBILITY_BASE + i]]
        assert len(lit) == 1, lit
        return lit[0]

    @property
    def phase(self):
        return self.values[MF.MOON_PHASE]

    @property
    def illumination(self):
        return self.values[MF.MOON_ILLUMINATION]

    def close(self):
        self.proc.stdin.close()
        self.proc.wait(timeout=10)
