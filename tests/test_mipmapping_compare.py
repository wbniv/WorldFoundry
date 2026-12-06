"""Guard the campaign against mismatched APKs and misreported evidence."""
import importlib.util
import json
import struct
import sys
from pathlib import Path
import zipfile

import pytest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("mip_compare", ROOT / "scripts/mipmapping_compare.py")
mip = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mip)


def apk(path, bundle, *, level="sample", library=b"engine"):
    with zipfile.ZipFile(path, "w") as out:
        out.writestr("assets/levels.manifest", f"level {level}-standalone.iff | Sample\n")
        out.writestr("assets/cd.iff", bundle)
        out.writestr("lib/armeabi-v7a/libwf_dream.so", library)


def test_pair_requires_matching_engine_level_and_single_setting_byte(tmp_path):
    off, on = tmp_path / "off.apk", tmp_path / "on.apk"
    apk(off, b"ABC\0DEF")
    apk(on, b"ABC\1DEF")
    result = mip.inspect_pair({"off": str(off), "on": str(on), "eligible": True}, "sample")
    assert result["bundle_difference_offsets"] == [3]
    apk(on, b"ABC\1DEF", library=b"different")
    with pytest.raises(ValueError, match="libraries differ"):
        mip.inspect_pair({"off": str(off), "on": str(on), "eligible": True}, "sample")
    apk(on, b"ABXYDEF")
    with pytest.raises(ValueError, match="one setting byte"):
        mip.inspect_pair({"off": str(off), "on": str(on), "eligible": True}, "sample")
    apk(on, b"ABC\1DEF", level="wrong")
    with pytest.raises(ValueError, match="expected only"):
        mip.inspect_pair({"off": str(off), "on": str(on), "eligible": True}, "sample")


def test_extracts_fps_window_and_distinguishes_memory_snapshot(tmp_path):
    (tmp_path / "summary.json").write_text(json.dumps({"fps": 30, "frames": 300, "sampling_holes": []}))
    (tmp_path / "presents-ns.json").write_text(json.dumps([i * 100_000_000 for i in range(101)]))
    (tmp_path / "meminfo.txt").write_text("GL mtrack 1200 1200\nTOTAL PSS: 2200 TOTAL RSS: 3300\n")
    result = mip.parse_run(tmp_path)
    assert result["weakest_5s_fps"] == 10
    assert result["memory"]["gl_mtrack_kib"] == 1200
    assert result["memory"]["total_pss_kib"] == 2200
    assert "not peak" in result["memory"]["note"]


def test_alpha_scan_distinguishes_opaque_black_and_partial_alpha(tmp_path):
    path = tmp_path / "colors.tga"
    header = bytearray(18)
    header[2], header[16] = 2, 16
    struct.pack_into("<HH", header, 12, 4, 1)
    path.write_bytes(header + struct.pack("<HHHH", 0, 0x8000, 0x8001, 0x7fff))
    assert mip.source_alpha(path) == {"status": "scanned_rgb555", "transparent_texels": 1,
                                      "partially_transparent_texels": 1}


def test_campaign_saves_and_resumes_coordinated_results(tmp_path, monkeypatch):
    manifest = tmp_path / "roster.manifest"
    manifest.write_text("level sample-standalone.iff | Sample\n")
    monkeypatch.setattr(mip, "MANIFESTS", {"clocks": manifest})
    off, on = tmp_path / "off.apk", tmp_path / "on.apk"
    apk(off, b"ABC\0DEF")
    apk(on, b"ABC\1DEF")
    matrix = tmp_path / "matrix.json"
    matrix.write_text(json.dumps({"clocks": {"sample": {
        "off": str(off), "on": str(on), "restore": str(on), "eligible": True}}}))
    out = tmp_path / "campaign"
    monkeypatch.setattr(sys, "argv", ["compare", "--matrix", str(matrix), "--out", str(out)])
    calls = []

    def coordinator(*args):
        calls.append(args[0])
        if args[0] == "chromecast:submit":
            return "Accepted J-123456789abc: queued"
        if args[0] == "chromecast:evidence":
            evidence = Path(next(a[4:] for a in args if a.startswith("OUT=")))
            evidence.mkdir(parents=True)
            (evidence / "receipt.json").write_text(json.dumps({"status": "succeeded", "health": "ready", "journal": [{"restored": 1}]}))
            for label in ("off1", "on", "off2"):
                run = evidence / label / "run-1"
                run.mkdir(parents=True)
                (run / "summary.json").write_text(json.dumps({"fps": 30, "frames": 300, "sampling_holes": []}))
                (run / "presents-ns.json").write_text(json.dumps([i * 100_000_000 for i in range(101)]))
                (run / "meminfo.txt").write_text("GL mtrack 1200 1200\nTOTAL PSS: 2200 TOTAL RSS: 3300\n")
        return ""

    monkeypatch.setattr(mip, "task", coordinator)
    assert mip.main() == 0
    row = json.loads((out / "results.json").read_text())["levels"][0]
    assert row["complete"] and row["comparison"]["delta_fps"] == 0
    assert row["runs"]["on"]["memory"]["gl_mtrack_kib"] == 1200
    assert not row["mip_residency_verified"]
    calls.clear()
    assert mip.main() == 0
    assert calls == []
