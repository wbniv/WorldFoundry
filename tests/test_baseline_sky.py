"""Baseline's sky (docs/plans/2026-12-16-mesh-mattes.md, step 8): textures of a few texels, sampled only inside themselves.

The engine wraps a triangle whose u (or v) are all 1 back to 0, and filters across the texel corner a coordinate falls on
(gfx/material.cc). A 2-pixel sky with u = 1 came out at half brightness that way, blended with its atlas neighbour."""
import ast, json, math
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
BASELINE = ROOT / 'wflevels/baseline'


class Faces:
    def __init__(self, name): self.faces = []
    def face(self, vertices, mat, uv): self.faces.append((vertices, uv))


@pytest.fixture(scope='module')
def sky():
    """The generator's sky functions alone: the module itself needs Blender."""
    names = {'SKY_LAYERS', 'SKY_RADIUS', 'SKY_TEXELS', 'sky_tga', 'sky_rings', 'sky_dome'}
    def named(node):
        if isinstance(node, ast.FunctionDef): return {node.name}
        if isinstance(node, ast.Assign): return {n.id for t in node.targets for n in ast.walk(t) if isinstance(n, ast.Name)}
        return set()
    tree = ast.parse((BASELINE / 'generate.py').read_text())
    tree.body = [n for n in tree.body if named(n) & names]
    scope = {'math': math, 'Geometry': Faces}
    exec(compile(tree, 'generate.py', 'exec'), scope)
    return scope


def rows(sky, colours):
    """The texture's rows, top first, as the engine's v counts them."""
    data, (w, h) = sky['sky_tga'](colours), sky['SKY_TEXELS']
    assert len(data) == 18 + 3 * w * h
    pixels = [[tuple(data[18 + 3 * (y * w + x):][:3][::-1]) for x in range(w)] for y in range(h)]
    assert all(len(set(row)) == 1 for row in pixels), 'every column is the same'
    return [row[0] for row in reversed(pixels)]


def test_every_sample_stays_inside_the_texture(sky):
    w, h = sky['SKY_TEXELS']
    for _, uv in sky['sky_dome']('sky').faces:
        for axis, size in ((0, w), (1, h)):
            values = [p[axis] for p in uv]
            assert 0 <= min(values) and max(values) < 1, 'a whole coordinate is wrapped back to 0'
            assert all(1 <= int(x * (size - 1)) <= size - 2 for x in values), 'corners 0 and size-1 reach the atlas neighbours'


def test_the_horizon_and_the_zenith_show_the_authored_colours(sky):
    for name, colours, _, _ in sky['SKY_LAYERS']:
        r = rows(sky, colours)
        corner = lambda k: [(a + b) / 2 for a, b in zip(r[k - 1], r[k])]
        for elevation, v in sky['sky_rings']():
            stop = {0.0: colours[0], math.pi / 2: colours[-1]}.get(elevation)
            if stop:
                want = [int(stop[i:i + 2], 16) for i in (1, 3, 5)]
                got = corner(int(v * (sky['SKY_TEXELS'][1] - 1)))
                assert all(abs(a - b) <= 4 for a, b in zip(got, want)), (name, elevation, got, want)


def test_no_flat_band_between_the_horizon_and_the_zenith(sky):
    for name, colours, _, _ in sky['SKY_LAYERS']:
        r = rows(sky, colours)[:5]
        assert all(a != b for a, b in zip(r, r[1:])), name


def test_the_committed_textures_are_the_generators(sky):
    for name, colours, _, _ in sky['SKY_LAYERS']:
        assert (BASELINE / f'{name.lower()}.tga').read_bytes() == sky['sky_tga'](colours)


def test_the_sky_was_added_after_every_earlier_actor():
    ids = json.loads((BASELINE / 'actor-map.json').read_text())['indices']
    assert sorted(ids, key=ids.get)[29:33] == ['SkySettings', 'SkyNight', 'SkyDay', 'SkyWarm']
