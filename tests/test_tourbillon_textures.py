"""The Triple-axis Tourbillon's painted textures and the faces that carry them.

Plan docs/plans/2026-12-24-tourbillon-textures.md, verification steps 1 and 2.
"""
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
LEVEL = ROOT / "wflevels/triple_axis_tourbillon"
sys.path[:0] = [str(ROOT / "wflevels/clock_common"), str(LEVEL)]
import joints  # noqa: E402
import textures  # noqa: E402

FLAT = {"steel", "ruby", "bead", "dark", "goldlight", "goldshade", "night_glow"}
MADE = textures.build(radii=(joints.R_OUTER, joints.R_MIDDLE, joints.R_INNER), top=joints.TOP, arm_length=joints.ARM_LENGTH)


def meshes():
    out = [joints.merge(name, body, pins) for name, (body, pins) in joints.parts().items()]
    return out + [joints.pedestal(), joints.night_lamps(), joints.movement(), joints.bead(), joints.dial(),
                  joints.hand("HourHand", .51, .07), joints.hand("MinuteHand", .78, .045)]


def test_textures_are_powers_of_two_never_black_and_repeatable():
    again = textures.build(radii=(joints.R_OUTER, joints.R_MIDDLE, joints.R_INNER), top=joints.TOP, arm_length=joints.ARM_LENGTH)
    for name, pixels in MADE.items():
        h, w = pixels.shape[:2]
        assert h & (h - 1) == 0 and w & (w - 1) == 0, name
        assert (pixels == again[name]).all(), name
        solid = pixels[..., 3] == 255
        assert (solid | (pixels[..., 3] == 0)).all(), name                    # a texel is there or it is a hole
        assert pixels[..., :3][solid].min() >= 9, name                        # black would read as a hole
        assert (pixels[~solid] == 0).all(), name


def test_only_the_cut_out_textures_have_holes():
    for name, pixels in MADE.items():
        share = (pixels[..., 3] == 0).mean()
        assert (share > .05) == (name in textures.CUTOUT), (name, share)


def test_a_band_tile_ends_on_a_jewel_and_wraps():
    for name in ("bandout", "bandmid", "bandin"):
        pixels = MADE[name].astype(int)
        h = pixels.shape[0]
        for column in (0, -1):
            r, g, b, a = pixels[h // 2, column]
            assert a == 255 and r > 2 * g and r > 2 * b, (name, column)          # ruby
        assert np.abs(pixels[:, 0, :3] - pixels[:, -1, :3]).mean() < 40, name      # the tile's ends meet


def test_every_face_uses_a_texture_or_a_flat_colour_and_stays_inside_it():
    for mesh in meshes():
        assert len(mesh.uvs) == len(mesh.faces) == len(mesh.colors), mesh.name
        for face, key, uv in zip(mesh.faces, mesh.colors, mesh.uvs):
            assert key in MADE or key in FLAT, (mesh.name, key)
            assert uv is None or key in MADE, (mesh.name, key)
            if uv is not None:
                assert len(uv) == len(face), (mesh.name, key)
                assert all(-1e-9 <= c <= 1 + 1e-9 for corner in uv for c in corner), (mesh.name, key, uv)


def test_the_painted_clock_is_light():
    assert sum(len(mesh.vertices) for mesh in meshes()) < 12000        # it was about 90,000 as tubes and tori


def test_painted_faces_are_wound_to_face_out():
    # the bands' two faces, and a wheel's, must face opposite ways so each side is lit
    for name, (body, _) in joints.parts().items():
        normals = {tuple(np.sign(np.round(joints.face_normal([body.vertices[i] for i in face]), 6)).astype(int))
                   for face, key in zip(body.faces, body.colors) if key.startswith(("band", "balwheel"))}
        assert len(normals) == 2 and sum(np.array(n) for n in normals).tolist() == [0, 0, 0], (name, normals)
