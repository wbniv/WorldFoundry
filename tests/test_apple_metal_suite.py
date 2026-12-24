"""Opt-in Apple verification must fail closed even if other runs succeeded."""

import pytest
from check_ios_metal_suite import CASES, check
from check_macos_metal_suite import cases


def test_scene_matrix():
    names = {case[1] for case in cases()}
    assert names == set(CASES) - {"walden_pond-ipad"}
    pond = {case[0]: case[3] for case in cases() if case[1] == "walden_pond"}
    assert pond["pond"]["Ducklings"] == 12
    for label, field in (
        ("rain", "Weather"),
        ("wash", "Wash"),
        ("drift", "Screen drift"),
    ):
        assert {k for k in pond[label] if pond[label][k] != pond["pond"][k]} == {field}


def test_ios_suite_requires_actual_process_evidence(tmp_path):
    rows = []
    text = "MetalBackend ready\nFPS CHECK PASS backend=zforth raw=30\n"
    paint = "Metal material IMPA bound for draw\nMetal material SKYI bound for draw\n"
    for scene in CASES:
        key = "level-" + scene
        rows.append(f"{key}|sim|yes|yes|yes|104|8|ok")
        (tmp_path / f"ios-{key}-screenshot.png").write_bytes(b"stub")
        (tmp_path / f"ios-{key}-launch.log").write_text(text + paint)
    verdict = tmp_path / "ios-verdict.txt"
    verdict.write_text("\n".join(rows))
    check(tmp_path)
    painter = tmp_path / "ios-level-midnight_painters-launch.log"
    painter.write_text(text + "=== unified log\n" + paint)
    with pytest.raises(SystemExit, match="missing SKYI draw"):
        check(tmp_path)
    painter.write_text(text + paint + "shader compile failed")
    with pytest.raises(SystemExit, match="shader compile failed"):
        check(tmp_path)
    painter.write_text(text + paint)
    verdict.write_text("\n".join(rows[2:]))
    with pytest.raises(SystemExit, match="walden_pond-ipad"):
        check(tmp_path)
