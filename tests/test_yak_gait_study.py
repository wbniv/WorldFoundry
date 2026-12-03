"""Yak gait study: the reference model's own checks and the director in the real zForth VM.

Plan docs/plans/2026-12-03-yak-gait-study.md. The gait itself is Cloudgate Gompa's (timeline.yak_legs), imported, not
copied; tests/test_monastery_village.py checks it inside the village.
"""
from pathlib import Path
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tests"))
import level_modules  # noqa: E402


def test_the_reference_model_checks_itself():
    gait = level_modules.load("yak_gait_study", "gait")
    gait.selftest()


def test_the_study_poses_the_villages_own_gait():
    gait = level_modules.load("yak_gait_study", "gait")
    assert gait.gompa.__file__.endswith("monastery_village/timeline.py")
    # one cycle per stride, the hooves landing a quarter cycle apart in the bovine lateral sequence (LH, LF, RH, RF)
    assert [(tag, lag) for tag, _, _, lag in gait.gompa.YAK_LEGS] == [('RL', 0.0), ('FL', .25), ('RR', .5), ('FR', .75)]


def test_a_planted_hoof_does_not_slide():
    """Regression guard for the 24 cm a step a planted hoof slid in the first four-leg walk (plan "Planted hooves")."""
    gait = level_modules.load("yak_gait_study", "gait")
    m = gait.measure()
    for name in gait.LEGS:
        assert m['slip'][name] < 1e-4, (name, m['slip'][name])          # metres per step
        assert abs(m['duty'][name] - gait.gompa.DUTY) < .002, (name, m['duty'][name])


def test_the_director_matches_the_reference_model_in_the_real_vm():
    import verify_yak_gait_study_forth as v
    with tempfile.TemporaryDirectory() as tmp:
        count, worst, bad = v.run(Path(tmp))
    assert not bad, bad[:10]
    assert count > 90
