"""The four Walden duck models and the black duckling, exported, cooked and running in the desktop engine.

`task walden-ducks-engine` builds the level and runs this in the linux-test container. Every check
compares an engine capture with wflevels/walden_duck_assets/engine/model.py, which draws the exported
mesh without the engine. Plan: docs/plans/2026-12-23-walden-duck-models.md.
"""

import json
import os
import sys
from pathlib import Path
from unittest.mock import patch

import pytest

np = pytest.importorskip("numpy")
Image = pytest.importorskip("PIL.Image")

ROOT = Path(__file__).resolve().parents[1]
ASSET = ROOT / "wflevels/walden_duck_assets"
LEVEL = ROOT / "build/walden-ducks"
with patch.object(sys, "path", [str(ASSET / "engine"), *sys.path]):
    import director as d
    import drive
    import model

HEADINGS = (0, 0.25, 0.5, -0.25)
PULSE = 0.05
SCREEN = (255, 0, 255)  # the measuring backdrop, a colour no duck has
FLAT = {d.AMBIENT: 1, d.SUN: 0, d.WATER: 0, d.SCREEN: 1}  # the bare texture, nothing else in shot
KINDS = ("black", "wood_m", "wood_f", "merg", "duckling")
ATLAS = (1024, 1024)
ADULT = ["body", "leg_l", "foot_l", "leg_r", "foot_r", "neck", "neck2", "head", "tail"]
JOINTS = {k: ADULT for k in KINDS} | {"duckling": ["body", "head", "leg_l", "leg_r"]}
pytestmark = pytest.mark.skipif(not (LEVEL / "walden_ducks-standalone.iff").is_file(), reason="run task walden-ducks-engine")
needs_engine = pytest.mark.skipif(not os.environ.get("WF_GAME"), reason="set WF_GAME to the container's dev engine")


@pytest.fixture(scope="module")
def atlas():
    return np.asarray(Image.open(ASSET / "walden-ducks-atlas.png").convert("RGB")).astype(float)


@pytest.fixture(scope="module")
def ducks():
    return [model.Duck(LEVEL / f"walden_ducks/{name.lower()}.iff") for name in d.DUCKS]


@pytest.fixture(scope="module")
def recorded():
    return json.loads((ASSET / "models.json").read_text())["ducks"]


def run(size, name):
    with drive.Engine(size, size, LEVEL / f"{name}.log") as engine:
        yield engine
        assert [engine.status(i) for i in range(len(d.DUCKS))] == [0] * len(d.DUCKS)
    assert drive.assertions(engine.log) == []


@pytest.fixture(scope="module")
def close():
    """900 pixels square: 1.5 mm to a pixel on a duck 1.2 m away."""
    yield from run(900, "measure")


@pytest.fixture(scope="module")
def sweep():
    """Smaller, because the engine takes seconds to write a large PNG and this one takes 116."""
    yield from run(480, "sweep")


def shoot(engine, eye, aim, i=0, heading=0, turns=None):
    """Capture one duck at the origin. Returns the picture and the camera that took it."""
    places = [(0, 0, 0, heading) if j == i else None for j in range(len(d.DUCKS))]
    engine.set(FLAT | drive.view(eye, aim) | drive.ducks_at(places) | engine.pose(i, turns or {}))
    assert engine.status(i) == 0
    return engine.capture(), model.Camera(eye, aim, engine.width, engine.height)


def wrong(a, b):
    """Pixels where two pictures plainly differ. Filtering and 5-bit colour stay below this."""
    return int((np.abs(a - b).max(-1) > 64).sum())


def duck_pixels(image):
    return np.abs(image - SCREEN).max(-1) > 8


# --- the exported files -------------------------------------------------------------------------


def test_exported_meshes_are_the_reviewed_models(ducks, recorded):
    exported = json.loads((LEVEL / "walden_ducks/actor-map.json").read_text())["joints"]
    assert [r["kind"] for r in recorded] == list(KINDS)
    for duck, record in zip(ducks, recorded):
        joints = exported[record["object"]]
        assert len(duck.faces) == record["triangles"]
        assert record["joints"] == joints == JOINTS[record["kind"]]
        assert duck.pivots == pytest.approx(np.array([record["pivots_m"][j] for j in joints]), abs=1e-4)
        assert (duck.texture, duck.material_flags) == ("walden-ducks-atlas.png", 2)
        assert np.ptp(duck.rest[:, 0]) == pytest.approx(record["length_m"], abs=1e-3)
        # What Blender said a positive turn does, from the exported skin and hinges.
        for name, move in record["positive_turns"].items():
            joint, turns, _, _, axis = name.split()
            now = duck.posed({(joints.index(joint), "XYZ".index(axis)): float(turns)}) - duck.rest
            assert now[probe(duck, move["probe"])] * 1000 == pytest.approx(move["moved_mm"], abs=0.1), name


def test_no_triangle_is_too_small_at_the_level_scale(ducks, recorded):
    """Walden Ducks is built four times life size. Its plan asks for at least 30 mm2 in every triangle."""
    print("\nduck            smallest triangle, mm2 at life size / at four times")
    for name, duck, record in zip(d.DUCKS, ducks, recorded):
        a, b, c = (duck.rest[duck.faces[:, k]] for k in range(3))
        life = np.linalg.norm(np.cross(b - a, c - a), axis=1).min() / 2 * 1e6
        print(f"{name:15} {life:.2f} / {16 * life:.1f}")
        assert life == pytest.approx(record["smallest_triangle_mm2"], rel=0.02)
        assert 16 * life >= 30


def test_nothing_painted_over_the_back_colours_it(ducks, atlas):
    """From 0.60 m a pale wedge once showed behind every neck: the hull's top took the neck's colour and
    the pale upper flank. Now the back from the rump to the neck is dark all the way across."""
    print("\nduck            brightest texel on the back / neck, of 255")
    for name, kind, duck in zip(d.DUCKS, KINDS, ducks):
        body = (duck.weights[:, JOINTS[kind].index("body")] > 0.999)[duck.faces].all(1)
        length = np.ptp(duck.rest[:, 0])
        corners = duck.rest[duck.faces]
        normal = np.cross(corners[:, 1] - corners[:, 0], corners[:, 2] - corners[:, 0])
        up = normal[:, 2] / np.linalg.norm(normal, axis=1)
        x = duck.rest[:, 0]
        behind = (x[duck.faces] < 0.13 * length).all(1) & (x[duck.faces] > -0.36 * length).all(1)
        high = (np.abs(duck.rest[duck.faces][:, :, 1]).min(1) < 1e-4) & (np.abs(up) > 0.6) & (corners[:, :, 2].min(1) > 0)
        back = np.flatnonzero(body & behind & high)
        assert len(back) >= 6, name
        mix = np.array([(p, q, 1 - p - q) for p in np.linspace(0, 1, 13) for q in np.linspace(0, 1, 13) if p + q <= 1])
        at = (mix @ duck.uv[duck.faces[back]]).reshape(-1, 2) * ATLAS
        texels = atlas[at[:, 1].astype(int), at[:, 0].astype(int)].max(-1)
        print(f"{name:15} {texels.max():.0f}")
        assert texels.max() < 130, name


def probe(duck, name):
    if name == "bill":
        return int(duck.rest[:, 0].argmax())
    if name == "tail tip":
        return int(duck.rest[:, 0].argmin())
    if name == "rear left toe":  # the middle toe, the foot's outline from below at rest and pulsed
        foot = duck.owned(2)
        return int(foot[duck.rest[foot, 0].argmin()])
    left = np.flatnonzero(duck.rest[:, 1] > 0)
    return int(left[duck.rest[left, 2].argmin()])


def legs_of(duck, kind):
    """How much of each vertex the leg and foot joints carry."""
    return duck.weights[:, [j for j, n in enumerate(JOINTS[kind]) if n.startswith(("leg", "foot"))]].sum(1)


def test_only_legs_and_feet_sample_the_swatch(ducks):
    cells = json.loads((ASSET / "atlas.json").read_text())["cells"]
    for duck, kind in zip(ducks, KINDS):
        c = cells[kind]
        u, v = (duck.uv * ATLAS).T
        assert ((u >= c["x"]) & (u <= c["x"] + c["w"]) & (v >= c["y"]) & (v <= c["y"] + c["h"])).all()
        swatch = (u < c["x"] + 32) & (v > c["y"] + c["h"] - 32)  # bottom left, v from the top
        legs = legs_of(duck, kind) > 0
        assert (swatch == legs).all() and legs.sum() == (20 if kind == "duckling" else 32)


# --- UV direction and cells ---------------------------------------------------------------------


@needs_engine
def test_each_duck_wears_its_own_cell_the_right_way_up(close, ducks, atlas):
    print("\nduck            side   IoU     wrong px   flipped v   next cell   colour error /255")
    for i, (name, duck) in enumerate(zip(d.DUCKS, ducks)):
        for side, y in (("right", -1.2), ("left", 1.2)):
            image, camera = shoot(close, (0, y, 0.06), (0, 0, 0.06), i)

            def predicted(uv):
                return model.draw(camera, duck.rest, uv, duck.faces, atlas, SCREEN)

            want, seen = predicted(duck.uv)
            a, b = duck_pixels(image), seen >= 0
            overlap = (a & b).sum() / (a | b).sum()
            error = np.abs(image - want)[a & b].mean()
            right = wrong(image, want)
            flipped = wrong(image, predicted(np.stack([duck.uv[:, 0], 1 - duck.uv[:, 1]], 1))[0])
            other = wrong(image, predicted((duck.uv + (0.5, 0)) % 1)[0])
            print(f"{name:15} {side:5} {overlap:.4f} {right:9} {flipped:11} {other:11} {error:12.1f}")
            assert overlap > 0.995
            assert error < 12
            assert flipped > 10 * right and other > 10 * right


@needs_engine
def test_named_colours_land_on_the_named_parts(close, ducks, atlas):
    """Colours read out of the engine's picture, against what the poster says each part is."""
    with patch.object(sys, "path", [str(ASSET), *sys.path]):
        from ducks import FRAME, art, cell

    def hue(text):
        return np.array([int(text[k : k + 2], 16) for k in (1, 3, 5)], float)

    print("\nduck            part        painted              engine median")
    for i, (name, kind, duck) in enumerate(zip(d.DUCKS, KINDS, ducks)):
        # From below and to the right: legs, bill and eye all in view.
        image, camera = shoot(close, (0.25, -1.2, -0.35), (0.02, 0, 0.02), i)
        want, seen = model.draw(camera, duck.rest, duck.uv, duck.faces, atlas, SCREEN)
        head, legs = duck.weights[:, JOINTS[kind].index("head")] > 0.999, legs_of(duck, kind) > 0.999
        tip = duck.rest[:, 0].max()
        bill = head & (duck.rest[:, 0] > tip - 0.05) & (duck.rest[:, 0] < tip - 0.004)
        parts = {"legs": (legs[duck.faces].all(1), art.PAL[kind][8])}
        if kind in ("black", "merg"):  # the wood ducks' bills are patterned
            parts["bill"] = (bill[duck.faces].all(1), art.PAL[kind][6])
        for part, (faces, painted) in parts.items():
            mask = np.isin(seen, np.flatnonzero(faces)) & duck_pixels(image)
            got = np.median(image[mask], 0)
            print(f"{name:15} {part:6} {painted} {hue(painted)} {got} from {mask.sum()} px")
            assert mask.sum() > 60
            assert np.abs(got - hue(painted)).max() <= 12, (name, part)
        if kind == "wood_m":
            # The iris is a ring about (80, -98) in the drawing, drawn at 3.3 units.
            x0, y0 = cell(kind)
            k = 512 / FRAME[2]
            texel = np.array([x0 + (80 - FRAME[0]) * k, y0 + (-98 - FRAME[1]) * k])
            corner = duck.uv * ATLAS
            found = []
            for index, face in enumerate(duck.faces):
                (ax, ay), (bx, by), (cx, cy) = corner[face]
                area = (bx - ax) * (cy - ay) - (cx - ax) * (by - ay)
                if abs(area) < 1e-9:
                    continue
                b = ((texel[0] - ax) * (cy - ay) - (cx - ax) * (texel[1] - ay)) / area
                c = ((bx - ax) * (texel[1] - ay) - (texel[0] - ax) * (by - ay)) / area
                point = duck.rest[face].T @ (1 - b - c, b, c)
                if min(b, c, 1 - b - c) >= 0 and head[face].all() and point[1] < 0:
                    found.append(camera.project(point))
            x, y, _ = min(found, key=lambda p: p[2])
            patch_ = image[int(y) - 7 : int(y) + 8, int(x) - 7 : int(x) + 8].reshape(-1, 3)
            red = patch_[(patch_[:, 0] > 110) & (patch_[:, 0] > 2.2 * patch_[:, 1]) & (patch_[:, 0] > 2.2 * patch_[:, 2])]
            print(f"{name:15} eye    {art.PAL[kind][7]} {hue(art.PAL[kind][7])} {np.median(red, 0)} from {len(red)} px within 7 px of the pupil")
            assert len(red) >= 8


# --- the rig at four headings -------------------------------------------------------------------


def outermost(mask, camera, along, point, normal):
    """The masked pixel farthest along a world direction, as a point on the plane through the probe."""
    rows, columns = np.nonzero(mask)
    centre = camera.project(point)[:2]
    towards = camera.project(point + 0.01 * along)[:2] - centre
    towards /= np.linalg.norm(towards)
    reach = np.stack([columns + 0.5, rows + 0.5], 1) @ towards
    far = np.flatnonzero(reach > reach.max() - 0.75)
    pixel = np.array([columns[far].mean() + 0.5, rows[far].mean() + 0.5]) + 0.5 * towards  # its outer edge
    return camera.on_plane(pixel, point, normal)


@needs_engine
def test_displacement_turns_once_with_the_heading(close, ducks, atlas):
    """docs/howto/pose-rigging.md, step 5, on the black duck.

    Two measurements, both from engine pixels. The first follows one point of the silhouette. The
    second asks which way round the whole displacement field has to be turned to reproduce the
    capture; the answer must be the heading, not zero (never turned) and not twice it.
    """
    duck, joints = ducks[0], close.joints["BlackDuck"]
    rest, turned = duck.rest, lambda h: model.turn(2, h)
    cases = [
        # joint, axis, probe, eye and aim in the duck's own frame, direction the probe sticks out, plane seen face on
        ("tail", 2, "tail tip", (0, -0.01, 1.35), (0, 0, 0), (-1, 0, 0), (0, 0, 1)),
        ("leg_l", 1, "rear left toe", (0, -0.01, -1.3), (0, 0, 0), (-1, 0, 0), (0, 0, 1)),
        ("head", 1, "bill", (0, -1.2, 0.06), (0, 0, 0.06), (1, 0, 0), (0, 1, 0)),
    ]
    print("\njoint  heading   expected mm (x, y, z)      measured mm, - along the view   best field turn   wrong px at heading / 0 / twice")
    for joint, axis, name, eye, aim, out, face_on in cases:
        point = probe(duck, name)
        pose = {(joints.index(joint), axis): PULSE}
        local = duck.posed(pose) - rest
        for heading in HEADINGS:
            r = turned(heading)
            shots, spots = [], []
            for turns, body in (({}, rest), (pose, rest + local)):
                # The camera goes round with the duck, so each heading is seen from the same side.
                image, camera = shoot(close, tuple(r @ eye), tuple(r @ aim), 0, heading, turns)
                mask = duck_pixels(image)
                if joint == "leg_l":
                    # Only leg-coloured pixels on the duck's left, which the body cannot hide from below.
                    leg = np.median(atlas[250:256, 2:8].reshape(-1, 3), 0)
                    mask &= np.abs(image - leg).max(-1) < 40
                    rows, columns = np.nonzero(mask)
                    side = np.array([(r.T @ camera.on_plane((x + 0.5, y + 0.5), r @ rest[point], (0, 0, 1)))[1] for x, y in zip(columns, rows)])
                    mask[rows[side <= 0], columns[side <= 0]] = False
                at = r @ body[point]
                spots.append(outermost(mask, camera, r @ out, at, r @ face_on))
                shots.append((image, camera))
            measured = (spots[1] - spots[0]) * 1000
            expected = r @ local[point] * 1000
            seen = np.eye(3) - np.outer(r @ face_on, r @ face_on)  # a camera cannot see along its own axis
            image, camera = shots[1]

            def field(phi):
                world = rest @ r.T + local @ turned(phi).T
                return wrong(image, model.draw(camera, world, duck.uv, duck.faces, atlas, SCREEN)[0])

            score = {k / 24: field(k / 24) for k in range(-11, 13)}
            best = min(score, key=score.get)
            once, never, twice = score[heading], field(0), field(2 * heading)
            print(f"{joint:6} {heading:+.2f}   {fmt(expected)}   {fmt(measured, r @ face_on)}   {best:+.3f}            {once} / {never} / {twice}")
            assert seen @ measured == pytest.approx(seen @ expected, abs=4), (joint, heading)
            assert best == heading, (joint, heading, score)
            if heading:
                assert never > 2 * once
            if abs(heading) == 0.25:
                assert twice > 2 * once


def fmt(v, hidden=(0, 0, 0)):
    return "(" + ", ".join("     -" if abs(h) > 0.5 else f"{c + 0.0:6.1f}" for c, h in zip(v, hidden)) + ")"


@needs_engine
@pytest.mark.parametrize("i, headings", [(0, HEADINGS), (4, (0.25,))], ids=["black duck", "duckling"])
def test_every_joint_at_every_heading_and_back_to_rest(sweep, close, ducks, atlas, i, headings):
    """Every channel, one at a time, from a fixed camera that sees both legs, the tail and the head.

    The duckling has its own channel order and is small, so it is seen larger and at one heading.
    """
    duck, engine = ducks[i], close if i == 4 else sweep
    joints = JOINTS[KINDS[i]]
    eye, aim = (-0.75, -0.95, -0.55), (0, 0, 0.03)
    print("\nheading  joint    wrong pixels against the right pose / the rest pose / the opposite turn, for X, Y, Z")
    for heading in headings:
        r = model.turn(2, heading)
        before, camera = shoot(engine, eye, aim, i, heading)

        def predicted(turns):
            return model.draw(camera, duck.posed(turns) @ r.T, duck.uv, duck.faces, atlas, SCREEN)[0]

        still = predicted({})
        noise = wrong(before, still)
        for j, joint in enumerate(joints):
            row = []
            for axis in range(3):
                image, _ = shoot(engine, eye, aim, i, heading, {(j, axis): PULSE})
                right, wrong_way = predicted({(j, axis): PULSE}), predicted({(j, axis): -PULSE})
                scores = wrong(image, right), wrong(image, still), wrong(image, wrong_way)
                visible = wrong(right, still)
                row.append("/".join(map(str, scores)))
                assert scores[0] <= noise + 25, (heading, joint, axis, scores, noise)
                if visible > 60:  # some turns, such as a shank about its own length, hardly show
                    assert min(scores[1:]) > 2 * scores[0], (heading, joint, axis, scores)
            print(f"{heading:+.2f}    {joint:7} {'   '.join(row)}")
        after, _ = shoot(engine, eye, aim, i, heading)
        print(f"{heading:+.2f}    rest    {noise} against the model; {int((after != before).any(-1).sum())} pixels differ after {3 * len(joints)} pulses")
        assert (after == before).all()
