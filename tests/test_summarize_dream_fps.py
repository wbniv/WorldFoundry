"""scripts/summarize-dream-fps.py: engine frame rates per window, read by the shared cast1 measurement module.

The fixtures are Yule Lads' Cove runs on cast1 kept with the module (docs/howto/cuckoo-clock-village/measuring-on-cast1/fixtures/).
"""
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIX = ROOT / "docs/howto/cuckoo-clock-village/measuring-on-cast1/fixtures"
spec = importlib.util.spec_from_file_location("summarize_dream_fps", ROOT / "scripts/summarize-dream-fps.py")
dream = importlib.util.module_from_spec(spec)
spec.loader.exec_module(dream)


def run(monkeypatch, capsys, *logs):
    monkeypatch.setattr("sys.argv", ["summarize-dream-fps.py", *map(str, logs)])
    code = dream.main()
    return code, capsys.readouterr().out.strip().splitlines()


def test_a_wf_log_gives_its_window_count_and_fps_range(monkeypatch, capsys):
    code, lines = run(monkeypatch, capsys, FIX / "yule-defaults-0041.wf.log")
    rates = list(dream.frame_rates(FIX / "yule-defaults-0041.wf.log"))
    assert code == 0 and len(rates) == 22
    assert lines[-1] == f"| {FIX / 'yule-defaults-0041.wf.log'} | 22 | {min(rates):.2f} | {max(rates):.2f} |"
    assert 37.0 < min(rates) < max(rates) < 50.0        # the published median is 44.8 fps


def test_a_logcat_is_read_as_it_comes_with_its_repeats_merged(tmp_path):
    log = tmp_path / "logcat.txt"
    log.write_text('12-11 00:41:14.434  1  2 I wf_dream: frame-window: start-ns=1000000000 end-ns=6000000000\n'
                   '12-11 00:41:14.434  1  2 I wf_dream: frame-profile: total frames=150 mean=11 p50=10 p95=13 max=20 cpu-ms\n'
                   '12-11 00:41:14.434  1  2 I wf_dream: frame-window: start-ns=1000000000 end-ns=6000000000\n'
                   '12-11 00:41:14.434  1  2 I wf_dream: frame-profile: total frames=150 mean=11 p50=10 p95=13 max=20 cpu-ms\n'
                   '12-11 00:41:19.435  1  2 I wf_dream: frame-window: start-ns=6000000000 end-ns=11000000000\n'
                   '12-11 00:41:19.435  1  2 I wf_dream: frame-profile: total frames=100 mean=11 p50=10 p95=13 max=20 cpu-ms\n')
    assert list(dream.frame_rates(log)) == [30.0, 20.0]


def test_windows_without_a_total_or_a_length_are_left_out_and_nothing_to_read_exits_1(tmp_path, monkeypatch, capsys):
    odd = tmp_path / "odd.log"
    odd.write_text("frame-window: start-ns=1000000000 end-ns=6000000000\n"
                   "frame-profile: render frames=90 mean=9 p50=8 p95=10 max=18 cpu-ms\n"
                   "frame-window: start-ns=11000000000 end-ns=11000000000\n"
                   "frame-profile: total frames=5 mean=11 p50=10 p95=13 max=20 cpu-ms\n"
                   "frame-window: start-ns=11000000000 end-ns=16000000000\n"
                   "frame-profile: total frames=100 mean=11 p50=10 p95=13 max=20 cpu-ms\n")
    assert list(dream.frame_rates(odd)) == [20.0]
    empty = tmp_path / "empty.log"
    empty.write_text("")
    code, lines = run(monkeypatch, capsys, empty)
    assert code == 1 and lines[-1] == f"| {empty} | 0 | — | — |"
