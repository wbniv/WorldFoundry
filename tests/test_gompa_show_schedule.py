"""Wall-clock schedule and simulation-time pause behavior for Gompa."""
import importlib.util
import sys
from pathlib import Path

path = Path(__file__).resolve().parents[1] / 'wflevels/monastery_village/show_schedule.py'
spec = importlib.util.spec_from_file_location('gompa_show_schedule', path)
module = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = module
spec.loader.exec_module(module)
ShowSchedule = module.ShowSchedule


def test_interrupted_show_finishes_then_next_show_is_on_wall_time():
    s = ShowSchedule()
    assert s.step(3602, 10) == (4, 2)
    assert s.step(3722, 10) == (4, 2)
    assert s.step(3723, 11) == (4, 3)
    assert s.step(3771, 59) is None
    assert s.step(4455, 743) == (5, -45)
    assert s.step(4500, 788) == (5, 0)


def test_missed_show_plays_after_lead_and_does_not_repeat():
    s = ShowSchedule()
    assert s.step(3500, 10) is None
    assert s.step(3640, 10) == (4, -15)
    assert s.step(3655, 25) == (4, 0)
    assert s.step(3706, 76) is None
    assert s.step(4455, 825) == (5, -45)


def test_long_pause_queues_only_latest_performance():
    s = ShowSchedule()
    assert s.step(3500, 10) is None
    assert s.step(7300, 10) == (8, -15)
    assert s.step(7366, 76) is None


def test_no_duplicate_when_opened_during_camera_lead():
    s = ShowSchedule()
    assert s.step(3580, 10) == (4, -20)
    assert s.step(3630, 10) == (4, -20)
    assert s.step(3650, 30) == (4, 0)
    assert s.step(3701, 81) is None


def test_clock_set_back_does_not_suppress_future_performances():
    s = ShowSchedule()
    assert s.step(4500, 0) == (5, 0)
    assert s.step(4551, 51) is None
    assert s.step(3500, 52) is None
    assert s.step(3555, 107) == (4, -45)


def test_missed_midnight_show_uses_the_new_day():
    s = ShowSchedule()
    assert s.step(86300, 0) is None
    assert s.step(86420, 0) == (96, -15)
    assert s.step(86435, 15) == (96, 0)
