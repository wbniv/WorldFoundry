"""Texture subdivision must retain the face and map each repeat into 0–1."""
import importlib.util
from pathlib import Path


spec = importlib.util.spec_from_file_location(
    'gompa_texture_geometry', Path(__file__).resolve().parents[1]
    / 'wflevels/monastery_village/texture_geometry.py')
geometry = importlib.util.module_from_spec(spec)
spec.loader.exec_module(geometry)

selection_spec = importlib.util.spec_from_file_location(
    'gompa_texture_selection', Path(__file__).resolve().parents[1]
    / 'wflevels/monastery_village/texture_selection.py')
selection = importlib.util.module_from_spec(selection_spec)
selection_spec.loader.exec_module(selection)


def test_splits_a_large_face_at_repeat_boundaries():
    face = [(-2, 0, 1), (10, 0, 1), (10, 0, 7), (-2, 0, 7)]
    pieces = list(geometry.fragments(face, (0, 2), repeat=4))
    assert len(pieces) == 8
    area = 0
    for vertices, uvs in pieces:
        assert all(0 <= u <= 1 and 0 <= v <= 1 for u, v in uvs)
        assert all(p[1] == 0 for p in vertices)
        area += abs(sum(a[0] * b[2] - b[0] * a[2]
                        for a, b in zip(vertices, vertices[1:] + vertices[:1]))) / 2
    assert area == 72


def test_exact_boundary_does_not_create_degenerate_faces():
    face = [(0, 0, 0), (4, 0, 0), (4, 4, 0), (0, 4, 0)]
    pieces = list(geometry.fragments(face, (0, 1), repeat=4))
    assert len(pieces) == 1
    assert len(pieces[0][0]) == 4


def test_sloped_face_keeps_its_plane_and_area():
    face = [(-3, -3, 0), (5, 5, 0), (5, 5, 4), (-3, -3, 4)]
    pieces = list(geometry.fragments(face, (0, 2), repeat=4))
    assert len(pieces) == 3
    assert all(abs(x - y) < 1e-8 for vertices, _ in pieces for x, y, _ in vertices)
    assert sum(abs(sum(a[0] * b[2] - b[0] * a[2]
                       for a, b in zip(vertices, vertices[1:] + vertices[:1]))) / 2
               for vertices, _ in pieces) == 32


def test_material_selection_distinguishes_roof_face_and_roof_edge():
    assert selection.texture_for('HouseBlock0', 'roofred', 1.0) == 'roof-top'
    assert selection.texture_for('HouseBlock0', 'roofred', 0.0) == 'roof-edge'
    assert selection.texture_for('Stair', 'rubble-step', 1.0) == 'rubble-step'
    assert selection.texture_for('Rock', 'rock', 0.0) == 'granite-cliff'
    assert selection.texture_for('SnowFlight0', 'snowflake', 0.0) is None
