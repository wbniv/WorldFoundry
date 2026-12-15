from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'wflevels/monastery_village'), str(ROOT / 'wflevels/clock_common')]
import flags
import layout as L
import town
import texture_selection


def test_house_counts_reveal_sites_across_the_village():
    # The first four reach the village's east, west, north and south, and every
    # additional count adds a single different site without moving earlier ones.
    sites = L.HOUSES_RAW
    assert len({house[0] for house in sites}) == L.HOUSES_MAX == 24
    first = sites[:4]
    assert max(h[2] for h in first) - min(h[2] for h in first) > 25
    assert max(h[3] for h in first) - min(h[3] for h in first) > 25
    for count in range(L.HOUSES_MAX + 1):
        assert len({house[0] for house in sites[:count]}) == count
    assert [(sites[i][0], sites[j][0]) for i, j in L.LINE_HOUSES] == [
        ('H7', 'H14'), ('H3', 'H11'), ('H12', 'H19')]      # 4-7 m apart, off the lane


def test_bridge_flag_strand_clears_both_portals_with_flutter_allowance():
    strand = flags.strands('printed')[5]
    left = L.GATEHOUSE[2] + .35
    right = L.FAR_GATE[0] - .4
    # Fin deformation can sweep the tips by up to 0.15 m along x.
    assert min(p[0] for p in strand.vertices) - .15 > left
    assert max(p[0] for p in strand.vertices) + .15 < right


def test_bridge_posts_are_in_a_separate_static_mesh():
    t = town.Town()
    town.bridge(t)
    deck, at, _ = t.models['Bridge']
    posts, posts_at, _ = t.models['BridgePosts']
    assert deck.faces and posts.faces and posts_at == at
    assert max(v[2] for v in posts.vertices) > 4.4


def test_village_pennants_share_the_printed_flag_texture():
    pennants = [s for s in flags.strands('printed') if s.kind == 'pennant']
    assert pennants and all(s.printed for s in pennants)
    for s in pennants:
        assert all(0 <= v <= 1 for _, v in s.uvs)
        for k in range(0, len(s.uvs), 3):
            # u may pass 1 on a long string (cloth_strings.printed_u): the renderer drops its whole part per triangle,
            # so a pennant must stay inside one design's column
            us = [u * flags.DESIGNS for u, _ in s.uvs[k:k + 3]]
            assert int(min(us)) == int(max(us)), (s.name, k, us)


def test_snow_uses_the_original_small_crossed_flakes():
    scene = town.Town()
    town.snow(scene)
    assert len(scene.models) == L.SNOW_GROUPS
    for name, (mesh, _, _) in scene.models.items():
        assert name.startswith('SnowFlight')
        assert len(mesh.faces) == 140 and all(len(face) == 3 for face in mesh.faces)
        assert texture_selection.texture_for(name, 'snowflake') is None


def test_chimney_smoke_uses_small_transparent_plumes():
    from PIL import Image
    sprite = ROOT / 'wflevels/monastery_village/textures/src/chimney-smoke.png'
    with Image.open(sprite) as image:
        assert 'A' in image.getbands()
        assert image.getchannel('A').getextrema()[0] == 0
        assert image.getchannel('A').getextrema()[1] > 170
    scene = town.Town()
    town.smoke(scene)
    assert len(scene.models) == len(L.CHIMNEYS)
    for name, (mesh, _, _) in scene.models.items():
        assert len(mesh.faces) == 2 and all(len(face) == 4 for face in mesh.faces)
        assert texture_selection.texture_for(name, 'cloud') == 'chimney-smoke'


def test_baked_thirty_percent_flag_variation_is_deterministic_and_separated():
    import math
    strands = flags.strands('printed', spacing=.3)
    assert strands == flags.strands('printed', spacing=.3)
    for strand in strands:
        if not strand.printed:
            continue
        spec = L.STRINGS[int(strand.name[6:])] if strand.name.startswith('String') else L.LINES[int(strand.name[4:])][:7]
        horizontal = math.hypot(spec[3] - spec[0], spec[4] - spec[1])
        for p, q in zip(strand.pieces, strand.pieces[1:]):
            assert q.left > p.right
            assert q.left - p.right + (q.shift - p.shift) / horizontal > 0
