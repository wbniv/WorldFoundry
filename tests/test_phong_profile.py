"""Desktop Phong CPU/GPU measurement without a live graphics device."""
import importlib.util
import io
from pathlib import Path
from types import SimpleNamespace

import pytest

script = Path(__file__).resolve().parents[1]/'wflevels/baseline/profile_phong.py'
spec = importlib.util.spec_from_file_location('profile_phong', script)
profile = importlib.util.module_from_spec(spec)
spec.loader.exec_module(profile)


def test_duplicate_drm_descriptors_count_once(tmp_path):
    fds = tmp_path/'2/fdinfo'
    fds.mkdir(parents=True)
    (fds/'0').write_text('pos: 0')
    with pytest.raises(RuntimeError):
        profile.render_ns(2, tmp_path)
    for fd, client, busy in [(3, 7, 1800), (5, 7, 1800), (8, 9, 2100)]:
        (fds/str(fd)).write_text(f'drm-client-id: {client}\ndrm-pdev: 0000:00:02.0\n'
                                 f'drm-engine-render: {busy} ns\ndrm-engine-copy: 25 ns\n')
    assert profile.render_ns(2, tmp_path) == 3900


def test_profile_window_ignores_partial_report(monkeypatch):
    monkeypatch.setattr(profile, 'render_ns', lambda pid: 100)
    log = io.StringIO('frame-count: matte-draws frames=1 mean=1.000 max=1\n'
                      'frame-window: start-ns=12 end-ns=39\n'
                      'frame-profile: total frames=2 mean=3.5 p50=3.5\n'
                      'frame-count: matte-draws frames=2 mean=1.000 max=1\n')
    row = profile.next_window(log, SimpleNamespace(pid=1, poll=lambda: None))
    assert (row['start'], row['end'], row['frames'], row['total'], row['gpu']) == (12, 39, 2, 3.5, 100)
