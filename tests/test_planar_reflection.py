"""The reflection helper uses actor instances and works without a clock."""

import importlib.util
from pathlib import Path

import pytest

spec = importlib.util.spec_from_file_location(
    "planar_reflection",
    Path(__file__).resolve().parents[1] / "wflevels/planar_reflection.py",
)
planar = importlib.util.module_from_spec(spec)
spec.loader.exec_module(planar)


def test_vertical_mirror():
    ids = {"BeamOne": 3, "BeamTwo": 4, "Glass": 9, "StandIn": 15}
    text = planar.planar_pass(
        ids,
        quality="3",
        plane=(1, 0, 0, -2),
        sources=["BeamOne"],
        receivers=["Glass"],
        proxies=["StandIn"],
        conditional={"BeamTwo": "show-second"},
    )
    assert "1 801 write-mailbox" in text and "-2 804 write-mailbox" in text
    assert "1 813 write-mailbox" in text and "show-second 814 write-mailbox" in text
    assert "2 819 write-mailbox" in text and "3 825 write-mailbox" in text


def test_reject_invalid_membership():
    for index in (0, 1091):
        with pytest.raises(ValueError):
            planar.planar_pass(
                {"A": index},
                quality="2",
                plane=(0, 0, 1, 0),
                sources=[],
                receivers=["A"],
            )
    with pytest.raises(ValueError):
        planar.planar_pass(
            {"A": 7}, quality="2", plane=(0, 0, 1, 0), sources=["A"], receivers=["A"]
        )
    with pytest.raises(ValueError):
        planar.planar_pass(
            {}, quality="2", plane=(0, 0, 0, 0), sources=[], receivers=[]
        )
