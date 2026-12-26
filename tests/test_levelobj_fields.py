"""Level Object compatibility for its appended fields.

PrewarmNoPaletteProgram, then the three Runtime Editing offsets (Editable
Objects, Editable Object Labels, Editable Type Descriptors), were appended to
levelobj.oas after its original layout.

The engine casts a level's Level Object OAD payload to ``_LevelObj``. The new
field is appended after the original 568-byte layout, so a level compiled
before it existed has no bytes for it: at that offset lies the next object.
``game/levelobj_fields.hp`` reads the field only when the payload's on-disk
length (``_ObjectOnDisk::OADSize``) holds it.

* The original Level Object payload from mm_practice decodes as off, from an allocation of exactly its payload, under
  AddressSanitizer. The unchecked read of the same payload is the negative
  control: ASan must report the over-read, so the probe can detect one.
* A level compiled after PrewarmNoPaletteProgram but before the Runtime Editing
  fields (``wflevels/aquarium_thai_reef/aquarium_thai_reef.lvl``, 572 bytes)
  reads as nothing editable, with the same ASan negative control
  (docs/plans/2026-10-16-runtime-object-editing.md, verification step 7).
* The same level's ``.lev`` recompiled with the current schema (levcomp reads
  ``wfsource/source/oas``) gains exactly the 16 appended bytes, defaults off
  without editing, decodes on when the field is authored ``True``, keeps the
  original values apart from relocated page offsets, and writes offsets
  to the default settings holder.

Needs g++ with -fsanitize=address and the iffcomp/levcomp Rust tools (built
with cargo when absent; CARGO_TARGET_DIR is honoured).
See docs/level-building.md "No-palette opaque shader and level prewarm".
"""
from __future__ import annotations

import os
import re
import shutil
import struct
import subprocess
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
OAS = REPO / "wfsource" / "source" / "oas"
OLD_LEVEL = REPO / "wflevels" / "mm_practice"
PREWARM_LEVEL = REPO / "wflevels" / "aquarium_thai_reef" / "aquarium_thai_reef.lvl"
LEVELOBJ_KIND = 15        # Actor::LevelObj_KIND, objects.e order
OBJ_HEADER = 68           # sizeof(_ObjectOnDisk); OADSize is the int16 at 66
# Exact payload from mm_practice.lvl at 8cb83a132. Keep the historical values
# independent of levels-build, which recompiles the file with today's schema.
ORIGINAL_PAYLOAD = struct.pack("<10I514xH12x", 2280, 1088, 1112, 0, 1816, 1312, 0, 101, 10, 200, 20)
ORIGINAL_BYTES = 568      # Level Object payload before the field was appended
PREWARM_BYTES = 572       # ... with PrewarmNoPaletteProgram, before Runtime Editing
CURRENT_BYTES = 584       # ... with the three Runtime Editing offsets
EDITING = ["EditableObjects", "EditableObjectLabels", "EditableTypeDescriptors"]
NOTHING_EDITABLE = "editable=-1 labels=-1 types=-1 has-editable=0"
FIELD = "Prewarm No Palette Program"


def level_object_payload(lvl: bytes) -> bytes:
    """Return the first LevelObj object's OAD payload, OADSize bytes long."""
    count, objects = struct.unpack_from("<ii", lvl, 4)
    found = []
    for index in range(count):
        offset = struct.unpack_from("<i", lvl, objects + 4 * index)[0]
        if struct.unpack_from("<h", lvl, offset)[0] == LEVELOBJ_KIND:
            size = struct.unpack_from("<h", lvl, offset + 66)[0]
            found.append(lvl[offset + OBJ_HEADER:offset + OBJ_HEADER + size])
    assert len(found) == 1, f"expected one Level Object, found {len(found)}"
    return found[0]


@pytest.fixture(scope="session")
def probe(tmp_path_factory) -> Path:
    if not shutil.which("g++"):
        pytest.skip("g++ not available")
    binary = tmp_path_factory.mktemp("levelobj") / "levelobj_fields_test"
    subprocess.run(["g++", "-std=c++17", "-fpermissive", "-w", "-g", "-O0",
                    "-fsanitize=address", "-fno-omit-frame-pointer",
                    f"-I{REPO / 'wfsource' / 'source'}", "-D__LINUX__", "-DWF_TARGET_LINUX",
                    "-DSCALAR_TYPE_FLOAT", "-DSW_DBSTREAM=0", "-DDO_ASSERTIONS=0", "-DDO_IOSTREAMS=1",
                    str(REPO / "tests" / "levelobj_fields_test.cc"), "-o", str(binary)], check=True)
    return binary


def tool(name: str) -> Path:
    crate = REPO / "wftools" / f"{name}-rs"
    target = Path(os.environ.get("CARGO_TARGET_DIR", crate / "target"))
    binary = target / "release" / name
    if not binary.exists():
        if not shutil.which("cargo"):
            pytest.skip(f"{binary} missing and cargo not available")
        subprocess.run(["cargo", "build", "--release", "--quiet",
                        "--manifest-path", str(crate / "Cargo.toml")], check=True)
    return binary


def run(probe: Path, mode: str, payload: bytes, tmp_path: Path) -> subprocess.CompletedProcess:
    path = tmp_path / f"{mode}-{len(payload)}.bin"
    path.write_bytes(payload)
    env = dict(os.environ, ASAN_OPTIONS="detect_leaks=0:abort_on_error=0")
    return subprocess.run([str(probe), mode, str(path)], capture_output=True, text=True, env=env)


def compile_level(lev_text: str, tmp_path: Path) -> bytes:
    (tmp_path / "level.lev").write_text(lev_text)
    subprocess.run([str(tool("iffcomp")), "-binary", f"-o={tmp_path / 'level.lev.bin'}",
                    str(tmp_path / "level.lev")], check=True, cwd=tmp_path, capture_output=True)
    subprocess.run([str(tool("levcomp")), "level.lev.bin", str(OAS / "objects.lc"), "level.lvl", str(OAS),
                    "--mesh-dir", str(OLD_LEVEL), "--iff-txt", "level.iff.txt",
                    "--textile-ini", "level.ini"], check=True, cwd=tmp_path, capture_output=True)
    return (tmp_path / "level.lvl").read_bytes()


def with_field(lev_text: str, value: bool) -> str:
    """Author the field on the level's levelobj object, as the exporter writes it."""
    entry = (f"\t\t{{ 'I32' {{ 'NAME' \"{FIELD}\" }} {{ 'DATA' {int(value)}l }} "
             f"{{ 'STR' \"{'True' if value else 'False'}\" }} }}  //False|True\n")
    marker = re.search(r"\{\s*'STR'\s*\{\s*'NAME'\s*\"Class Name\"\s*\}\s*\{\s*'DATA'\s*\"levelobj\"\s*\}\s*\}[ \t]*\n",
                       lev_text)
    assert marker, "no levelobj object in the source level"
    return lev_text[:marker.end()] + entry + lev_text[marker.end():]


def test_field_is_appended_after_the_original_layout(probe):
    out = subprocess.run([str(probe), "layout"], capture_output=True, text=True, check=True).stdout
    assert out.strip() == (f"prewarm={ORIGINAL_BYTES} editable={PREWARM_BYTES} labels={PREWARM_BYTES + 4} "
                           f"types={PREWARM_BYTES + 8} size={CURRENT_BYTES}")
    header = (OAS / "levelobj.ht").read_text()
    members = re.findall(r"^\s*(?:int32|fixed32)\s+(\w+);", header, re.M)
    assert members[-4:] == ["PrewarmNoPaletteProgram", *EDITING], "new Level Object fields must stay appended"


def test_old_level_decodes_off_without_reading_past_its_payload(probe, tmp_path):
    payload = ORIGINAL_PAYLOAD
    assert len(payload) == ORIGINAL_BYTES
    checked = run(probe, "decode", payload, tmp_path)
    assert checked.returncode == 0, checked.stderr
    assert checked.stdout.strip() == f"payload-bytes={ORIGINAL_BYTES} prewarm=0 {NOTHING_EDITABLE}"
    # Negative control: the same read without the length check is caught.
    unchecked = run(probe, "unchecked", payload, tmp_path)
    assert unchecked.returncode != 0 and "heap-buffer-overflow" in unchecked.stderr, unchecked.stderr[-2000:]


def test_level_before_runtime_editing_has_nothing_editable(probe, tmp_path):
    """A level compiled before the Runtime Editing appends loads unchanged, with nothing editable.

    PREWARM_LEVEL was such a level until it was rebuilt with the offsets (288b73df2), and since 561119f5b levcomp
    gives every level a settings holder, so none can be compiled that way now. The fields are appended (see
    test_field_is_appended_after_the_original_layout), so the payload cut back to its first PREWARM_BYTES is
    byte for byte what that compiler wrote."""
    payload = level_object_payload(PREWARM_LEVEL.read_bytes())
    assert len(payload) >= PREWARM_BYTES
    payload = payload[:PREWARM_BYTES]
    checked = run(probe, "decode", payload, tmp_path)
    assert checked.returncode == 0, checked.stderr
    assert checked.stdout.strip() == f"payload-bytes={PREWARM_BYTES} prewarm=0 {NOTHING_EDITABLE}"
    unchecked = run(probe, "unchecked-editable", payload, tmp_path)
    assert unchecked.returncode != 0 and "heap-buffer-overflow" in unchecked.stderr, unchecked.stderr[-2000:]


def test_recompiled_level_round_trips_the_field(probe, tmp_path):
    source = (OLD_LEVEL / "mm_practice.lev").read_text()
    # Three common-page offsets moved since the original fixture. Pin their
    # current locations and compare every other byte against the old payload.
    expected = bytearray(ORIGINAL_PAYLOAD)
    struct.pack_into("<I", expected, 0, 2328)       # moveblocPageOffset
    struct.pack_into("<II", expected, 16, 1840, 1324)  # meshPageOffset, shadowPageOffset
    results = {}
    for label, text in (("absent", source), ("false", with_field(source, False)), ("true", with_field(source, True))):
        work = tmp_path / label
        work.mkdir()
        payload = level_object_payload(compile_level(text, work))
        assert len(payload) == CURRENT_BYTES, label
        assert payload[:ORIGINAL_BYTES] == expected, f"{label}: original Level Object bytes changed"
        # mm_practice authors no settings object; since 561119f5b levcomp adds the default LevelSettings holder,
        # so the three Runtime Editing offsets point at it instead of being -1.
        offsets = struct.unpack_from("<3i", payload, PREWARM_BYTES)
        assert all(o > 0 for o in offsets), (label, offsets)
        decoded = run(probe, "decode", payload, tmp_path)
        assert decoded.returncode == 0, decoded.stderr
        results[label] = decoded.stdout.strip()
    assert results["absent"].startswith(f"payload-bytes={CURRENT_BYTES} prewarm=0 ") and "has-editable=1" in results["absent"]
    assert results["false"] == results["absent"]
    assert results["true"] == results["absent"].replace("prewarm=0", "prewarm=1")
