"""
Test the wf_blender add-on's level exporter against pinned Blender versions.

Loads a fixture .blend in headless Blender, runs WF_OT_export_level, and
byte-compares the output .lev against a checked-in golden.

To run locally against an arbitrary Blender install:

    BLENDER_BIN=/path/to/blender pytest tests/test_blender_addon_export.py

If $BLENDER_BIN is unset the test is skipped (so the broader pytest run
doesn't fail on developer machines without a pinned Blender). CI sets the
env var explicitly per matrix job.

The fixture .blend is saved by the newest Blender in the matrix, which older ones cannot
open. For those, the test regenerates the scene with the running Blender from the
fixture's own build script (wflevels/qbert_practice/blender_create_qbert.py) in a
scratch copy, and exports that instead. See _qbert_input().
"""
from __future__ import annotations

import os
import re
import shutil
import subprocess
import textwrap
import zipfile
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
ADDON_PARENT = REPO / "wftools"
ADDON_DIR = ADDON_PARENT / "wf_blender"
WF_PY_DIR = ADDON_PARENT / "wf_py"
WF_OAD_DIR = ADDON_PARENT / "wf_oad"
FIXTURE_BLEND = REPO / "wflevels" / "qbert_practice" / "qbert_practice.blend"
GOLDEN_LEV = REPO / "tests" / "fixtures" / "qbert_practice-golden.lev"
INPUT_CHECKED_IN = "checked-in file"
RUNNER = REPO / "tests" / "blender_runner" / "run_export.py"


@pytest.fixture(scope="session")
def wf_core_so() -> Path:
    """Locate or build the wf_core Rust extension; return the .so path.

    Search order:
      1. wftools/wf_py/target/wheels/wf_core-*.whl — newest wheel from a
         prior maturin build.
      2. Build via `maturin build --release` (slow, ~1-2 min cold).
    Either way, extract the .so into tests/.cache/ and return that path.

    The .so is built with pyo3 abi3 so a single artifact works across the
    Python versions that ship in different Blender releases (verified
    on 3.10/4.0.2)."""
    cache_dir = REPO / "tests" / ".cache"
    cache_dir.mkdir(exist_ok=True)
    cache_so = cache_dir / "wf_core.so"

    def _wheels() -> list[Path]:
        wheels_dir = WF_PY_DIR / "target" / "wheels"
        return sorted(wheels_dir.glob("wf_core-*.whl"), key=lambda p: p.stat().st_mtime)

    wheels = _wheels()
    if not wheels:
        if not shutil.which("maturin"):
            pytest.skip("wf_core not built and maturin not on PATH — "
                        "install maturin or pre-build the wheel "
                        "(cd wftools/wf_py && maturin build --release)")
        subprocess.run(
            ["maturin", "build", "--release"],
            cwd=str(WF_PY_DIR), check=True,
        )
        wheels = _wheels()
        if not wheels:
            pytest.fail("maturin build succeeded but produced no wheel")

    # Extract wf_core's .so from the newest wheel
    wheel = wheels[-1]
    with zipfile.ZipFile(wheel) as z:
        so_names = [n for n in z.namelist() if n.endswith(".so")]
        if not so_names:
            pytest.fail(f"no .so found inside {wheel}")
        cache_so.write_bytes(z.read(so_names[0]))
    return cache_so


def _blender_bin() -> Path:
    bin_path = os.environ.get("BLENDER_BIN")
    if not bin_path:
        pytest.skip("BLENDER_BIN not set — point at a Blender binary to run this test")
    p = Path(bin_path)
    if not p.is_file() or not os.access(p, os.X_OK):
        pytest.skip(f"BLENDER_BIN={bin_path} is not an executable file")
    return p


def _blender_version(bin_path: Path) -> str:
    out = subprocess.run(
        [str(bin_path), "--version"],
        capture_output=True, text=True, timeout=15,
    )
    # First line: "Blender X.Y.Z", or "Blender X.Y.Z LTS" for the long-term-support releases
    m = re.match(r"Blender (\d+\.\d+\.\d+)", out.stdout)
    return m.group(1) if m else "unknown"


def _can_open(bin_path: Path, blend: Path) -> bool:
    """Whether this Blender opens `blend`. Asked of Blender itself: a file saved by a newer
    release is refused by some (4.0 and 4.2 stop at "not a blend file") and read by others
    (4.5 reads a 5.0 file), so the version numbers alone do not say."""
    result = subprocess.run(
        [str(bin_path), "--background", "--factory-startup", str(blend),
         "--python-expr", "import bpy; print('WF_BLEND_OPENED', len(bpy.data.objects))"],
        capture_output=True, text=True, timeout=120,
    )
    return "WF_BLEND_OPENED" in result.stdout


def _addon_sandbox(tmp_path: Path, wf_core_so: Path) -> Path:
    """A throwaway $BLENDER_USER_RESOURCES holding the wf_blender add-on from the repo
    plus wf_core.so beside its __init__.py, so Blender (a) doesn't pick up the
    developer's installed add-ons from ~/.config/blender/<ver>/ and (b) DOES find
    wf_blender from the repo's source tree.

    We need the *RESOURCES* env var (not SCRIPTS) because --factory-startup
    excludes user scripts from addon-discovery; pointing the whole user-
    resources dir at a sandbox sidesteps that gating. Layout under it:
    scripts/addons/<addon> (NO version subdir — that's only how
    ~/.config/blender/<ver>/ is laid out; the BLENDER_USER_RESOURCES override
    uses a flat layout per Blender's bpy.utils.user_resource('SCRIPTS') resolution).
    The addon source is copied (rather than symlinked) so wf_core.so can sit
    beside it without polluting the developer's working tree."""
    user_resources = tmp_path / "blender-user-resources"
    addons_dir = user_resources / "scripts" / "addons"
    addons_dir.mkdir(parents=True)
    sandbox_addon = addons_dir / "wf_blender"
    shutil.copytree(ADDON_DIR, sandbox_addon, symlinks=False)
    shutil.copy(wf_core_so, sandbox_addon / "wf_core.so")
    return user_resources


def _regenerate_qbert_blend(bin_path: Path, tmp_path: Path, wf_core_so: Path) -> Path:
    """Rebuild qbert_practice.blend with `bin_path` from its build script; return the new file.

    The script writes qbert_practice.blend and .lev beside itself and finds the rest of
    the repo from its own location, so it runs in a scratch tree: a copy of the level
    folder without its .blend files, with the rest of the repo it reads symlinked in.
    The shipped files are never touched."""
    scratch = tmp_path / "qbert-regenerate"
    level = scratch / "wflevels" / "qbert_practice"
    shutil.copytree(FIXTURE_BLEND.parent, level, ignore=shutil.ignore_patterns("*.blend", "*.blend1"))
    for rel in ("wflevels/snowgoons-blender", "wfsource", "wftools"):
        os.symlink(REPO / rel, scratch / rel)
    env = os.environ.copy()
    user_resources = _addon_sandbox(scratch, wf_core_so)
    # The importer finds the object schemas (.oad) by walking up from the add-on's own location
    # looking for wf_oad/tests/fixtures (export_level._default_oad_dirs); the add-on copy sits in
    # the sandbox, so put wf_oad where that walk reaches it. Without it every imported object
    # comes in with no schema and the build script cannot tell actors from others.
    os.symlink(WF_OAD_DIR, user_resources / "wf_oad")
    env["BLENDER_USER_RESOURCES"] = str(user_resources)
    result = subprocess.run(
        [str(bin_path), "--background", "--python-exit-code", "1",
         "--python", str(level / "blender_create_qbert.py")],
        capture_output=True, text=True, env=env, timeout=600,
    )
    blend = level / "qbert_practice.blend"
    if result.returncode != 0 or not blend.is_file():
        pytest.fail(f"regenerating qbert_practice.blend failed (exit {result.returncode})\n"
                    f"--- stdout (tail) ---\n{result.stdout[-3000:]}\n--- stderr (tail) ---\n{result.stderr[-3000:]}")
    return blend


def _qbert_input(tmp_path: Path, wf_core_so: Path, bin_path: Path, bl_ver: str) -> tuple[Path, str]:
    """(the .blend to export, how it was got) for this Blender.

    The checked-in file when this Blender can open it; otherwise a regeneration of it
    by this Blender, because the file was saved by a newer one (750a8db4a saved it
    with Blender 5; 4.0 and 4.2 cannot read that, 4.5 can).
    WF_QBERT_REGENERATE=1 regenerates whatever the version, to compare a regeneration with the file."""
    forced = bool(os.environ.get("WF_QBERT_REGENERATE"))
    if forced or not _can_open(bin_path, FIXTURE_BLEND):
        script = FIXTURE_BLEND.with_name("blender_create_qbert.py").name
        note = (f"regenerated by Blender {bl_ver} from {script} (WF_QBERT_REGENERATE is set)" if forced else
                f"{FIXTURE_BLEND.name} cannot be opened by Blender {bl_ver} (saved by a newer one); "
                f"regenerated by it from {script}")
        print(f"\n  {note}")
        return _regenerate_qbert_blend(bin_path, tmp_path, wf_core_so), note
    return FIXTURE_BLEND, INPUT_CHECKED_IN


_EXPORT_CACHE: dict = {}


def _export_fixture(tmp_path: Path, wf_core_so: Path) -> tuple[Path, str, str]:
    """Run the headless export of the qbert fixture once per session; both tests below
    read the same output directory (the .lev plus the per-mesh .iff files beside it)."""
    if 'out' in _EXPORT_CACHE:
        return _EXPORT_CACHE['out']
    if not FIXTURE_BLEND.is_file():
        pytest.fail(f"fixture missing: {FIXTURE_BLEND}")
    if not RUNNER.is_file():
        pytest.fail(f"runner missing: {RUNNER}")

    bin_path = _blender_bin()
    bl_ver = _blender_version(bin_path)
    print(f"\n  Testing against Blender {bl_ver} ({bin_path})")

    out_lev = tmp_path / "qbert_practice-out.lev"
    blend, how = _qbert_input(tmp_path, wf_core_so, bin_path, bl_ver)

    env = os.environ.copy()
    env["WF_EXPORT_OUT"] = str(out_lev)
    env["BLENDER_USER_RESOURCES"] = str(_addon_sandbox(tmp_path, wf_core_so))

    # Run Blender headless with our runner. NO --factory-startup: that flag
    # disables user-scripts entirely, defeating the sandbox we built above.
    # The sandbox itself provides the isolation --factory-startup would
    # normally give us.
    result = subprocess.run(
        [
            str(bin_path),
            "--background",
            str(blend),
            "--python", str(RUNNER),
            "--python-exit-code", "1",  # propagate script errors to exit code
        ],
        capture_output=True, text=True, env=env, timeout=120,
    )

    if result.returncode != 0:
        # Surface Blender's stdout/stderr so the failure is debuggable
        pytest.fail(textwrap.dedent(f"""
            Blender headless export failed (exit {result.returncode})

            --- stdout ---
            {result.stdout}

            --- stderr ---
            {result.stderr}
        """).strip())

    if not out_lev.is_file():
        pytest.fail(f"runner exited cleanly but {out_lev} was not produced")
    _EXPORT_CACHE['out'] = (out_lev, bl_ver, how)
    return _EXPORT_CACHE['out']


def test_blender_addon_export_qbert_practice(tmp_path: Path, wf_core_so: Path) -> None:
    """End-to-end: load fixture .blend, run wf_blender's level export, compare
    output to the committed golden .lev. Byte-identical match required.

    Regen the golden when an EXPECTED export-format change lands (or when the Blender
    version's float noise moves the slope/bbox digits — check the diff is only that):
        BLENDER_BIN=$(which blender) python3 -m pytest tests/test_blender_addon_export.py
        cp <printed out.lev> tests/fixtures/qbert_practice-golden.lev
    """
    out_lev, bl_ver, how = _export_fixture(tmp_path, wf_core_so)

    if how != INPUT_CHECKED_IN:
        # The golden is the export of the checked-in file. A regeneration by an older Blender
        # gives the same level but not the same bytes: checked 2026-12-18, 4.0.2, 4.2.21 and 4.5.10
        # each differed from 5.0.1 in the slopeA..D fields of two actors, by about 1e-8
        # (a 5.0.1 regeneration reproduces the file's export byte for byte). So there is nothing to compare; say so, never pass.
        pytest.skip(f"golden compare needs the checked-in file, which Blender {bl_ver} cannot open; "
                    f"its regeneration differs from the golden in float noise (slope fields) — "
                    f"the export itself ran and the face-direction test checks it")

    if not GOLDEN_LEV.is_file():
        # On first run there's no golden yet. Print the produced output and
        # the regen command, but still fail — the developer must review +
        # commit the golden explicitly. Don't silently auto-generate.
        produced = out_lev.read_text()
        pytest.fail(textwrap.dedent(f"""
            Golden not found at {GOLDEN_LEV}.

            Test produced {out_lev.stat().st_size} bytes. Review the output:

                {out_lev}

            If it looks right, commit it as the golden:

                mkdir -p {GOLDEN_LEV.parent}
                cp {out_lev} {GOLDEN_LEV}
                git add {GOLDEN_LEV.relative_to(REPO)}
                git commit
        """).strip())

    # Byte-identical check
    actual = out_lev.read_bytes()
    expected = GOLDEN_LEV.read_bytes()
    if actual != expected:
        # Surface a first-line-of-divergence hint for easy triage
        for i, (a, e) in enumerate(zip(actual, expected)):
            if a != e:
                pytest.fail(textwrap.dedent(f"""
                    Export output differs from golden at byte {i}.

                    Blender version: {bl_ver}
                    Input: {how}
                    Actual:   {out_lev} ({len(actual)} bytes)
                    Expected: {GOLDEN_LEV} ({len(expected)} bytes)

                    Run a diff:

                        diff {out_lev} {GOLDEN_LEV}

                    If the change is intentional + the new output is correct,
                    regenerate the golden:

                        cp {out_lev} {GOLDEN_LEV}
                """).strip())
        # If lengths differ but the common prefix matches:
        pytest.fail(
            f"Export output length differs from golden: "
            f"actual={len(actual)}, expected={len(expected)}"
        )


# ── Face hand ─────────────────────────────────────────────────────────────────
# The engine and Blender both compute (v1−v0)×(v2−v0). Every face of an exported
# closed box must therefore point away from the box centroid without a hand swap.
_VRTX_SIZE, _FACE_SIZE = 24, 8


def _iff_chunks(data: bytes) -> dict:
    """Flat {tag: payload} over a binary IFF blob (first occurrence of each tag)."""
    chunks, i = {}, 0
    while i + 8 <= len(data):
        tag = data[i:i + 4]
        if not tag.isalpha() and tag not in (b'FORM',):
            i += 1
            continue
        size = int.from_bytes(data[i + 4:i + 8], 'little')
        if 0 < size <= len(data) - i - 8:
            key = tag.decode('ascii', 'replace')
            if key not in chunks:
                chunks[key] = data[i + 8:i + 8 + size]
            if key in ('MODL', 'FORM'):
                i += 8                      # descend
                continue
            i += 8 + size
        else:
            i += 1
    return chunks


def _wf_faces(iff_path: Path):
    """→ (verts[(x, y, z)], faces[(a, b, c)]) in WF's on-disk order."""
    import struct
    chunks = _iff_chunks(iff_path.read_bytes())
    vrtx, face = chunks.get('VRTX', b''), chunks.get('FACE', b'')
    verts = []
    for i in range(len(vrtx) // _VRTX_SIZE):
        _u, _v, _c, x, y, z = struct.unpack_from('<iiIiii', vrtx, i * _VRTX_SIZE)
        verts.append((x / 65536.0, y / 65536.0, z / 65536.0))
    faces = [struct.unpack_from('<hhh', face, i * _FACE_SIZE) for i in range(len(face) // _FACE_SIZE)]
    return verts, faces


def test_exported_faces_are_wf_outward(tmp_path: Path, wf_core_so: Path) -> None:
    out_lev, _, _ = _export_fixture(tmp_path, wf_core_so)
    boxes = []
    for iff in sorted(out_lev.parent.glob('*.iff')):
        verts, faces = _wf_faces(iff)
        if len(verts) == 8 and len(faces) == 12:      # a closed box
            boxes.append((iff.name, verts, faces))
    assert boxes, f"no 8-vertex/12-face box mesh among {[p.name for p in out_lev.parent.glob('*.iff')]}"
    for name, verts, faces in boxes:
        cx = sum(v[0] for v in verts) / 8; cy = sum(v[1] for v in verts) / 8; cz = sum(v[2] for v in verts) / 8
        for a, b, c in faces:
            v0, v1, v2 = verts[a], verts[b], verts[c]
            e1 = (v1[0] - v0[0], v1[1] - v0[1], v1[2] - v0[2])       # WF and Blender
            e2 = (v2[0] - v0[0], v2[1] - v0[1], v2[2] - v0[2])
            n = (e1[1] * e2[2] - e1[2] * e2[1], e1[2] * e2[0] - e1[0] * e2[2], e1[0] * e2[1] - e1[1] * e2[0])
            fc = ((v0[0] + v1[0] + v2[0]) / 3 - cx, (v0[1] + v1[1] + v2[1]) / 3 - cy, (v0[2] + v1[2] + v2[2]) / 3 - cz)
            dot = n[0] * fc[0] + n[1] * fc[1] + n[2] * fc[2]
            assert dot > 0, f"{name}: face ({a},{b},{c}) points INTO the box (dot {dot:.4g})"


def test_baked_vertex_colors_preserve_seams_and_default_white(tmp_path: Path, wf_core_so: Path) -> None:
    blender = _blender_bin()
    subprocess.run([str(blender), '--background', '--factory-startup', '--python-exit-code', '1',
                    '--python', str(REPO/'tests/blender_runner/baked_vertex_colors.py'), '--',
                    str(REPO), str(tmp_path), str(wf_core_so.parent)], check=True, timeout=120)


def test_packed_pictures_are_exported(tmp_path: Path, wf_core_so: Path) -> None:
    """docs/plans/2026-12-17-packed-textures-in-the-blend.md: a scene with packed pictures, saved,
    moved alone to an empty folder and reopened, exports with its texture files."""
    blender = _blender_bin()
    result = subprocess.run([str(blender), '--background', '--factory-startup', '--python-exit-code', '1',
                             '--python', str(REPO/'tests/blender_runner/check_packed_textures.py'), '--',
                             str(REPO), str(tmp_path), str(wf_core_so.parent)],
                            capture_output=True, text=True, timeout=180)
    assert result.returncode == 0 and 'PACKED TEXTURES OK' in result.stdout, result.stdout[-3000:] + result.stderr[-3000:]


def test_mesh_reuse(tmp_path: Path, wf_core_so: Path) -> None:
    blender = _blender_bin()
    result = subprocess.run([str(blender), '--background', '--factory-startup', '--python-exit-code', '1',
                             '--python', str(REPO/'tests/blender_runner/mesh_reuse.py'), '--',
                             str(REPO), str(tmp_path), str(wf_core_so.parent)],
                            capture_output=True, text=True, timeout=180)
    assert result.returncode == 0 and 'MESH REUSE OK' in result.stdout, result.stdout[-3000:] + result.stderr[-3000:]


def test_volume_display(tmp_path: Path, wf_core_so: Path) -> None:
    result = subprocess.run(
        [str(_blender_bin()), '--background', '--factory-startup', '--python-exit-code', '1',
         '--python', str(REPO / 'tests/blender_runner/volume_display.py'), '--',
         str(REPO), str(tmp_path), str(wf_core_so.parent)],
        capture_output=True, text=True, timeout=120,
    )
    assert result.returncode == 0 and 'VOLUME DISPLAY OK' in result.stdout, result.stdout + result.stderr
