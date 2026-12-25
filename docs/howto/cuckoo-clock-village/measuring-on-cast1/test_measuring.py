"""Tests for the measuring-on-cast1 resources, and the engine facts the sub-HOWTO states.

    scripts/in-linux-container.sh python3 -m pytest -q -p no:cacheprovider docs/howto/cuckoo-clock-village/measuring-on-cast1/test_measuring.py
"""
import json
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(HERE))

import frame_profile as F  # noqa: E402
import presented as P  # noqa: E402

FIX = HERE / 'fixtures'


# ---------------------------------------------------------------- frame_profile

# Yule Lads' Cove on cast1, one-level probe, 100 s check jobs: the numbers its plan published
# ("Cost on cast1"), which these fixtures (the last 22 windows of each run's wf.log) must give back.
PUBLISHED = {
    'yule-defaults-0041': dict(cpu_p50=10.62, cpu_p95=12.21, worst_p95=13.04, frames=(188, 237), fps=44.8,
                               triangles=12361, draws=127, update=1.94, director=1.01, render=8.63),
    'yule-still-0947': dict(cpu_p50=10.22, cpu_p95=12.25, worst_p95=12.93, frames=(178, 220), fps=42.5,
                            triangles=12349, draws=113, update=1.99, director=1.02, render=8.16),
    'yule-houses24-0951': dict(cpu_p50=11.57, cpu_p95=13.18, worst_p95=15.91, frames=(130, 229), fps=40.6,
                               triangles=13951, draws=130, update=2.02, director=1.03, render=9.52),
}


@pytest.mark.parametrize('name', sorted(PUBLISHED))
def test_summary_reproduces_the_published_table(name):
    s = F.summary(F.windows((FIX / f'{name}.wf.log').read_text()))
    want = PUBLISHED[name]
    assert s['windows'] == 22
    for key in ('cpu_p50', 'cpu_p95', 'worst_p95', 'update', 'director', 'render'):
        assert round(s[key], 2) == pytest.approx(want[key], abs=0.006), key
    assert (s['frames_min'], s['frames_max']) == want['frames']
    assert round(s['fps'], 1) == pytest.approx(want['fps'])
    assert round(s['triangles']) == want['triangles'] and round(s['draws']) == want['draws']


def test_gpu_windows_pair_with_their_frames_by_start_time():
    # Two windows from a cast1 log: the engine prints the GPU line after its frame window.
    sections = ''.join(f'frame-profile: {name} frames=102 mean=11 p50=10 p95=13 max=20 cpu-ms\n'
                       for name in ('update', 'actors', 'director', 'render', 'total'))
    text = ('frame-window: start-ns=18787607177622 end-ns=18792647086083\n' + sections +
            'gpu-window: start-ns=18787607177622 samples=100 sum-ns=3596248796 issued=102 skipped=0 disjoint=0\n'
            'frame-window: start-ns=18792647086083 end-ns=18797662721085\n' + sections +
            'gpu-window: start-ns=18792647086083 samples=100 sum-ns=3636518648 issued=102 skipped=0 disjoint=1\n')
    first, second = F.windows(text)
    assert first['gpu'] == pytest.approx(35.96, abs=.01)
    assert second['gpu'] is None                                   # the timer was interrupted, so it says nothing
    assert F.summary([first, second])['gpu'] == first['gpu']


def test_windows_merge_logcat_repeats_and_read_wall_time():
    text = ('12-11 00:41:14.434  1  2 I wf_dream: frame-window: start-ns=1000000000 end-ns=6000000000\n'
            '12-11 00:41:14.434  1  2 I wf_dream: frame-profile: total frames=150 mean=11 p50=10 p95=13 max=20 cpu-ms\n'
            '12-11 00:41:14.434  1  2 I wf_dream: frame-window: start-ns=1000000000 end-ns=6000000000\n'
            '12-11 00:41:14.434  1  2 I wf_dream: frame-profile: render frames=150 mean=9 p50=8 p95=10 max=18 cpu-ms\n'
            '12-11 00:41:14.434  1  2 I wf_dream: frame-profile: total frames=150 mean=11 p50=10 p95=13 max=20 cpu-ms\n'
            '12-11 00:41:14.435  1  2 I wf_dream: frame-count: draws frames=150 mean=113.000 max=113\n')
    ws = F.windows(text)
    assert len(ws) == 1
    w = ws[0]
    assert w['fps'] == pytest.approx(30.0) and w['wall'] == '12-11 00:41:14.434'
    assert w['sections']['render']['p50'] == 8 and w['counts']['draws']['mean'] == 113


def test_load_skips_and_slices(tmp_path):
    path = FIX / 'yule-still-0947.wf.log'
    assert len(F.load(str(path), skip=2)) == 20
    assert len(F.load(f'{path}@5:10')) == 5
    assert len(F.load(f'{path}@-3:')) == 3


def test_aba_effect_against_drift():
    base = dict(fps=20.0, cpu_p50=10.0, draws=286, triangles=None)
    cand = dict(fps=29.7, cpu_p50=10.1, draws=286, triangles=None)
    base2 = dict(fps=20.1, cpu_p50=10.0, draws=286, triangles=None)
    r, = F.aba([('A', base), ('B', cand), ('A', base2)])
    assert r['fps']['effect'] == pytest.approx(9.65) and r['fps']['clear']
    assert r['cpu_p50']['effect'] == pytest.approx(0.1) and r['cpu_p50']['drift'] == 0   # clear of zero drift, but tiny
    assert r['draws']['effect'] == 0 and not r['draws']['clear']
    assert 'triangles' not in r
    assert F.aba([('A', base), ('B', cand)]) == []          # no A after B: no verdict


# ---------------------------------------------------------------- presented

FLOWERS = ROOT / 'docs/diagnostics/cuckoo-village-flowers-2026-11-22/report.json'
# One coordinator profile job on cast1, 2026-12-02: its run folder's summary, present times and meminfo
PROFILE_RUN = FIX / 'advent-atlas24-profile'


def test_flowers_verdict_reproduced():
    sets = json.loads(FLOWERS.read_text())['sets']
    result, rows = P.verdict(sets['Off'], sets['On'], sets['Off again'])
    assert result == 'PASS', rows                                 # the published verdict, at the 29.5 floor
    result59, _ = P.verdict(sets['Off'], sets['On'], sets['Off again'], dict(P.GATE, fps_floor=59.0))
    assert result59 == 'FAIL'                                     # a 30 fps scene fails a 60 fps floor
    drifted = dict(sets['Off again'], p50_ms=sets['Off']['p50_ms'] + 1.0)
    assert P.verdict(sets['Off'], sets['On'], drifted)[0] == 'DRIFT'


def test_recomputed_stats_match_the_job_summary():
    run, = P.load_runs(PROFILE_RUN)
    ts = P.presents(run)
    got = P.stats_from(ts, float(run['refresh_ms']))
    assert got['fps'] == pytest.approx(run['fps'], rel=0.01)
    assert got['p50_ms'] == pytest.approx(run['p50_ms'], abs=0.05)
    assert got['missed_refresh_percent'] == pytest.approx(run['missed_refresh_percent'], abs=0.2)


def test_cadence_and_memory():
    run, = P.load_runs(PROFILE_RUN)
    c = P.cadence(run)
    assert sum(c.values()) == pytest.approx(100.0)
    assert c[1] > 95                                              # a 59 fps run: nearly every frame one refresh
    s = P.summarise([run])
    assert s['pss_kib'] == 113643 and s['gl_mtrack_kib'] == 52872


def test_trim_needs_frames(tmp_path):
    run, = P.load_runs(PROFILE_RUN)
    with pytest.raises(SystemExit):
        P.trimmed(run, 10_000)


# ---------------------------------------------------------------- what the sub-HOWTO says about the code

def test_engine_facts():
    prof = (ROOT / 'wfsource/source/game/runtime_profile.hp').read_text()
    assert 'CLOCK_THREAD_CPUTIME_ID' in prof
    assert 'count()<5) return;' in prof                           # a window every 5 s
    assert 's.frame[Total]=s.frame[Update]+s.frame[Render];' in prof
    assert '"update","actors","director","render","school","pose","animation","total"' in prof
    assert '"level-objects","render-actors","draws","triangles"' in prof
    assert '-frame-profile' in (ROOT / 'wfsource/source/game/main.cc').read_text()
    assert 'int VideoMemory::VRAMPermanentWidth  = 8192;' in (ROOT / 'wfsource/source/gfx/vmem.cc').read_text()
    assert '"--vram-perm-width=8192"' in (ROOT / 'android/screensaver/src/main/cpp/dream_host.cc').read_text()
    args = (ROOT / 'android/screensaver/src/clocks/assets/wf_args.txt').read_text().split()
    assert args == ['--vram-slot-width=2048', '--vram-slot-height=1024']


# ---------------------------------------------------------------- pairing by lap phase

def window(wall, p50):
    return dict(wall=f'12-11 {wall}', sections={'total': dict(p50=p50, p95=p50 + 2)}, counts={}, frames=150, fps=30.0)


def test_pairing_by_lap_phase():
    before = [window('09:00:05.000', 14.0), window('09:00:10.000', 14.5), window('09:00:15.000', 13.0)]
    after = [window('09:05:06.500', 14.3), window('09:05:10.200', 14.9), window('09:05:40.000', 99.0)]
    pairs, d = F.paired(before, after, lap=300, tolerance=2.0)
    assert len(pairs) == 2                                        # 09:05:40 has no partner, 09:00:15 none either
    assert d == pytest.approx(0.35)                               # median of +0.3 and +0.4
    assert F.lap_phase('12-11 23:59:59.000', 300) == pytest.approx(299.0)
    assert F.paired(before, after, lap=300, tolerance=0.1)[0] == []


def test_pairing_a_run_with_itself_gives_zero():
    ws = F.windows((FIX / 'yule-still-0947.logcat.txt').read_text())
    pairs, d = F.paired(ws, ws, lap=300)
    assert len(pairs) == len(ws) and d == 0


def test_pairing_needs_wall_times():
    with pytest.raises(ValueError):
        F.paired(F.windows((FIX / 'yule-still-0947.wf.log').read_text()), [], lap=300)
