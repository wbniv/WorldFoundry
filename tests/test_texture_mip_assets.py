"""The level manifest must reference each standalone texture and mip level."""
import importlib.util
import struct
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "wftools/wf_blender/add-texture-mip-assets.py"
spec = importlib.util.spec_from_file_location("texture_mip_assets", SCRIPT)
mip = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mip)


def tga(path, width, height):
    header = bytearray(18)
    header[2] = 2
    struct.pack_into("<HH", header, 12, width, height)
    header[16] = 16
    path.write_bytes(header + bytes(width * height * 2))


def ruv(path, flags):
    entries = []
    for flag in flags:
        entry = bytearray(48)
        struct.pack_into("<H", entry, 46, flag)
        entries.append(entry)
    path.write_bytes(b"rmuv" + struct.pack("<II", 4 + len(entries) * 48, len(entries)) + b"".join(entries))


def test_merged_room_uses_permanent_standalone_mips(tmp_path):
    ruv(tmp_path / "Perm.ruv", [3, 3, 5, 0])
    ruv(tmp_path / "Room0.ruv", [3, 3, 5, 0])
    tga(tmp_path / "Perm.tga", 16, 16)
    tga(tmp_path / "Room0.tga", 0, 0)
    for page in (1, 2):
        tga(tmp_path / f"Perm.miptex{page}.tga", 8, 8)
        tga(tmp_path / f"Perm.miptex{page}.mip1.tga", 4, 4)
        tga(tmp_path / f"Perm.miptex{page}.mip2.tga", 2, 2)
        tga(tmp_path / f"Perm.miptex{page}.mip3.tga", 1, 1)
    manifest = tmp_path / "level.iff.txt"
    manifest.write_text("{ 'ASS' $1ffffffl [ \"Perm.tga\" ] }\n{ 'ASS' $1000fffl [ \"Room0.tga\" ] }\n")
    mip.add_mips(manifest, tmp_path)
    text = manifest.read_text()
    assert all(f"$1fff{index:03x}l" in text for index in (0xd00, 0xd01, 0xd02, 0xd03, 0xd10, 0xd11, 0xd12, 0xd13))
    assert text.count(".miptex") == 8
    assert "Room0.miptex" not in text


def test_rejects_mip_flag_without_page(tmp_path):
    ruv(tmp_path / "Perm.ruv", [1])
    with pytest.raises(ValueError, match="invalid mip page"):
        mip.pages(tmp_path / "Perm.ruv")


def test_rejects_existing_reserved_asset_id(tmp_path):
    ruv(tmp_path / "Perm.ruv", [3])
    tga(tmp_path / "Perm.tga", 4, 4)
    tga(tmp_path / "Perm.miptex1.tga", 1, 1)
    manifest = tmp_path / "level.iff.txt"
    manifest.write_text("{ 'ASS' $1ffffffl [ \"Perm.tga\" ] }\n{ 'ASS' $1fffd00l [ \"existing.tga\" ] }\n")
    with pytest.raises(ValueError, match="already exists"):
        mip.add_mips(manifest, tmp_path)


def test_compact_marker_and_unmipped_partial_alpha_page(tmp_path):
    ruv(tmp_path / "Perm.ruv", [3, 4])
    tga(tmp_path / "Perm.tga", 8, 8)
    tga(tmp_path / "Perm.miptex1.tga", 8, 8)
    for level in range(1, 4):
        tga(tmp_path / f"Perm.miptex1.mip{level}.tga", 8 >> level, 8 >> level)
    tga(tmp_path / "Perm.miptex2.tga", 3, 2)
    smoke = tmp_path / "Perm.miptex2.tga"
    data = bytearray(smoke.read_bytes())
    struct.pack_into("<H", data, 18, 0x8001)
    smoke.write_bytes(data)
    manifest = tmp_path / "level.iff.txt"
    manifest.write_text("{ 'ASS' $1ffffffl [ \"Perm.tga\" ] }\n")
    mip.add_mips(manifest, tmp_path, True)
    text = manifest.read_text()
    assert text.index("$5fffffel") < text.index("$1ffffffl")
    assert "$1fffd10l" in text and "$1fffd11l" not in text
    assert (tmp_path / "Perm.texture-format").read_bytes() == b"WF16"


def test_rejects_partial_alpha_in_compact_atlas(tmp_path):
    ruv(tmp_path / "Perm.ruv", [3])
    tga(tmp_path / "Perm.tga", 1, 1)
    (tmp_path / "Perm.tga").write_bytes((tmp_path / "Perm.tga").read_bytes()[:18] + b"\x01\x80")
    for level in range(4):
        name = "Perm.miptex1.tga" if level == 0 else f"Perm.miptex1.mip{level}.tga"
        tga(tmp_path / name, 8 >> level, 8 >> level)
    manifest = tmp_path / "level.iff.txt"
    manifest.write_text("{ 'ASS' $1ffffffl [ \"Perm.tga\" ] }\n")
    with pytest.raises(ValueError, match="partial alpha"):
        mip.add_mips(manifest, tmp_path, True)
