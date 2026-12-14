"""Check automatic and interactive camera timing in the real Forth VM."""
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import verify_advent_24_buildings_forth as verify


def test_dream_transition_smooths_irregular_clock_samples(tmp_path, monkeypatch):
    marker = '(kv.first >= 300 && kv.first < 600)'
    monkeypatch.setattr(verify, 'HOST', verify.HOST.replace(marker, '(kv.first >= 300 && kv.first < 710)'))
    ids, _ = verify.build(tmp_path, 'dream')
    host = verify.Host(tmp_path, ids)
    try:
        sod = 36000.0
        phase, raw = [], []
        for dt in [1 / 60] * 30 + [.012, .015, .023] * 30:
            sod += dt
            _, dsp, rsp, _, cells = host.frame(9840, sod, dt=dt)
            assert dsp == rsp == 0
            phase.append(cells[verify.AF.T4])
            raw.append(sod)
        steps = lambda s: [b - a for a, b in zip(s[30:], s[31:])]
        assert statistics.pstdev(steps(phase)) < statistics.pstdev(steps(raw)) / 2
    finally:
        host.close()


def test_interactive_flights_smooth_frame_time(tmp_path, monkeypatch):
    marker = '(kv.first >= 300 && kv.first < 600)'
    monkeypatch.setattr(verify, 'HOST', verify.HOST.replace(marker, '(kv.first >= 300 && kv.first < 700)'))
    ids, _ = verify.build(tmp_path, 'app')
    host = verify.Host(tmp_path, ids)
    try:
        for _ in range(20):
            host.frame(9840, 23 * 3600, dt=1 / 60)
        for phase in (verify.L.PH_IN, verify.L.PH_OUT):
            host.proc.stdin.write(f'M {verify.L.C_PHASE} {phase}\n')
            host.proc.stdin.write(f'M {verify.L.C_TIMER} 0.5\n')
            _, _, _, _, cells = host.frame(9840, 23 * 3600, dt=.05)
            assert .515 < cells[verify.L.C_TIMER] < .54
    finally:
        host.close()
