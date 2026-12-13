"""Yule Lads' Cove: no two differently coloured faces share a plane where they overlap (they would fight in the depth
buffer and flicker), and the chimney smoke is the only translucent model.

Will, 2026-12-11: "fix flicker on chimney tops": the basalt stack's top face lay in the plane of the wider dark cap's
top face. Plan docs/plans/2026-12-02-icelandic-cuckoo-village.md, "Chimneys and smoke".

Same-coloured coplanar faces are allowed: they sample the same atlas tile, so whichever wins the depth test looks the
same (the dial's label strokes overlap at their joints, for example). The check is the shared module's
zfight.coplanar_overlaps, which began as this file's own copy.

    python3 -m pytest -q tests/test_iceland_cuckoo_village_faces.py
    python3 tests/test_iceland_cuckoo_village_faces.py        # lists every coplanar overlap in every model
"""
from __future__ import annotations

from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tests"))
sys.path.insert(0, str(ROOT / "docs/howto/cuckoo-clock-village/smoke-and-translucency"))
import level_modules  # noqa: E402
from zfight import coplanar_overlaps  # noqa: E402  the shared check (docs/howto/cuckoo-clock-village/smoke-and-translucency.md)

L, S, M = level_modules.load("iceland_cuckoo_village", "layout", "scene", "materials")


def chimney_mesh():
    m = S.Mesh("chimney")
    S.chimney(m, 0.0, 0.0, 2.0, 3.0)
    return m


def test_a_chimney_has_no_coplanar_faces_and_its_stack_ends_inside_the_cap():
    m = chimney_mesh()
    assert coplanar_overlaps(m) == []
    top = max(m.vertices[v][2] for f, c in zip(m.faces, m.colors) if c == "basalt" for v in f)
    assert 3.0 - S.CHIMNEY_CAP < top < 3.0, top


def test_the_check_finds_the_old_chimney_top():
    """Mutation: the stack ending at the cap's top plane, as before the fix, is caught."""
    m = S.Mesh("old")
    S.box(m, -0.18, -0.18, 2.0, 0.18, 0.18, 3.0, "basalt")
    S.box(m, -0.22, -0.22, 3.0 - S.CHIMNEY_CAP, 0.22, 0.22, 3.0, "dark")
    found = coplanar_overlaps(m)
    assert len(found) == 1 and {found[0][2], found[0][3]} == {"basalt", "dark"} and abs(found[0][5][2] - 3.0) < 1e-9


def test_houses_and_smoke_have_no_coplanar_faces():
    models = S.build().models
    for name, (mesh, _, _) in models.items():
        if name.startswith(("House", "Smoke")):
            assert coplanar_overlaps(mesh) == [], name


def test_the_smoke_alone_is_translucent():
    """Will, 2026-12-11: "make them translucent". Only the Smoke models take the translucent material, every smoking
    chimney has one, and generate.py gives that material layout.SMOKE_OPACITY."""
    assert 0.0 < L.SMOKE_OPACITY < 1.0
    models = S.build().models
    smoke = sorted(n for n in models if M.material_for(n) == "smoke")
    expected = [f"{prefix}{i + 1:02}" for i in L.SMOKES for prefix in ("Smoke", "SmokeBase")]
    assert smoke == sorted(expected) and smoke
    assert all(M.material_for(n) == "glow" for n in ("DialAM", "DialPM", "RunesAM", "RunesPM", "RomanAM", "RomanPM"))
    source = (ROOT / "wflevels/iceland_cuckoo_village/generate.py").read_text()
    assert re.search(r"smoke\['wf_opacity'\] = L\.SMOKE_OPACITY", source)
    assert "smoke['wf_prelit']" not in source, "the smoke takes the day and night light"


if __name__ == "__main__":
    for name, (mesh, at, _) in S.build().models.items():
        for i, j, ci, cj, area, p in coplanar_overlaps(mesh, undersides="--undersides" in sys.argv):
            print(f"{name}: faces {i} ({ci}) and {j} ({cj}) share a plane at "
                  f"({p[0] + at[0]:.2f}, {p[1] + at[1]:.2f}, {p[2] + at[2]:.2f}), {area * 1e4:.1f} cm2")
