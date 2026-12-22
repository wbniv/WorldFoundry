import importlib.util
from pathlib import Path

import pytest

spec = importlib.util.spec_from_file_location('android_profile', Path(__file__).resolve().parents[1]
                                             / 'wflevels/baseline/read_android_profile.py')
profile = importlib.util.module_from_spec(spec)
spec.loader.exec_module(profile)


def trial():
    lines = ['=== wf_game android_main']
    for i, phong in enumerate([0]*10+[2.5]+[8]*9+[4]+[0]*9):
        start = i*5_000_000_000
        lines.extend([
            f'frame-window: start-ns={start} end-ns={start+5_000_000_000}',
            'frame-profile: total frames=150 mean=4.5 p50=4',
            'frame-profile: render frames=150 mean=4.0 p50=4',
            'frame-count: triangles frames=150 mean=18403.000 max=18403',
            'frame-count: static-draws frames=150 mean=17.000 max=17',
            'frame-count: draws frames=150 mean=18.000 max=18',
            f'frame-count: phong-draws frames=150 mean={phong} max=8',
            f'gpu-window: start-ns={start} samples=147 sum-ns=147000000 issued=150 skipped=0 disjoint=1',
        ])
    return '\n'.join(lines)


def test_warmup_transitions_and_previous_launch_excluded():
    rows = profile.comparison(trial()+'\n'+trial())
    assert [r['phong_draws'] for r in rows] == [0]*6+[8]*6+[0]*6
    assert [r['start_ns']//10**9 for r in rows[::6]] == [15,65,115]
    assert profile.summary(rows[:6]) == pytest.approx((30,303.75,67.5,882,900))
    assert rows[0]['gpu_disjoint'] == 1


def test_missing_timer_does_not_report_zero():
    rows = profile.comparison(trial().replace('gpu-window:', 'unavailable:'))
    assert profile.summary(rows)[2] is None


def test_reject_geometry_change_or_partial_window():
    with pytest.raises(ValueError, match='Changed triangles'):
        profile.comparison(trial().replace('mean=18403.000', 'mean=18405.000', 5))
    with pytest.raises(ValueError, match='Incomplete window'):
        profile.comparison(trial().rsplit('frame-window:', 2)[0])


def test_android_timer_ring(tmp_path):
    import shutil
    import subprocess
    compiler = shutil.which('c++')
    if not compiler or not all((Path('/usr/include')/header).exists()
                               for header in ('EGL/egl.h','GLES3/gl3.h','GLES2/gl2ext.h')):
        pytest.skip('Requires a host compiler and EGL/GLES headers')
    root = Path(__file__).resolve().parents[1]
    binary = tmp_path/'timer'
    subprocess.run([compiler, '-std=c++17', '-Wall', '-Werror', '-I', root/'wfsource/source',
                    root/'tests/android_gpu_timer_test.cpp', '-o', binary], check=True)
    subprocess.run([binary], check=True)
