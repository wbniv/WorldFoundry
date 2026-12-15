"""scripts/check-clock-readings.py: the contrast ratio, the limit, and one entry per clock that is read at a fixed place."""
import importlib.util
from pathlib import Path
import sys

from PIL import Image, ImageDraw
import pytest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("readings", ROOT / "scripts/check-clock-readings.py")
readings = importlib.util.module_from_spec(spec)
spec.loader.exec_module(readings)
BOX = readings.BOX["lantern_bridge"]["dial"]


def picture(mark, ground, size=(1920, 1080)):
    im = Image.new("RGB", (1920, 1080), ground)
    x, y, *_ = BOX
    ImageDraw.Draw(im).rectangle((x + 20, y + 20, x + 60, y + 30), fill=mark)
    return im.resize(size, Image.NEAREST)


def test_the_ratio_is_wcag_at_any_size():
    assert readings.contrast(picture((255,) * 3, (0,) * 3), BOX) == pytest.approx(21)
    assert readings.contrast(picture((0,) * 3, (255,) * 3), BOX) == pytest.approx(21)            # dark marks count the same
    assert readings.contrast(picture((118,) * 3, (255,) * 3, (1280, 720)), BOX) == pytest.approx(4.54, abs=.05)
    assert readings.contrast(picture((9,) * 3, (9,) * 3), BOX) == 1


@pytest.mark.parametrize("night,status", [((200,) * 3, 0), ((60,) * 3, 1)])
def test_a_look_that_loses_the_reading_fails(tmp_path, monkeypatch, capsys, night, status):
    picture((255,) * 3, (0,) * 3).save(tmp_path / "lantern_bridge-1008-local.png")
    picture(night, (0,) * 3).save(tmp_path / "lantern_bridge-1008-night.png")
    monkeypatch.setattr(sys, "argv", ["readings", str(tmp_path)])
    assert readings.main() == status
    assert ("LOW: night" in capsys.readouterr().out) == bool(status)
