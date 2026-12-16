"""Desktop captures at a width that is not a multiple of 4.

GL pads each glReadPixels row to 4 bytes by default. The capture buffer is width * height * 3, so a
603-pixel-wide capture wrote past its end and the engine aborted with "corrupted top size" (2026-12-17).
"""
from pathlib import Path

DISPLAY = Path(__file__).resolve().parent.parent / "wfsource/source/gfx/gl/display.cc"


def test_capture_reads_tightly_packed_rows():
    source = DISPLAY.read_text()
    assert source.count("glReadPixels(") == 1
    read = source.index("glReadPixels(")
    assert "glPixelStorei(GL_PACK_ALIGNMENT, 1);" in source[read - 120:read]
