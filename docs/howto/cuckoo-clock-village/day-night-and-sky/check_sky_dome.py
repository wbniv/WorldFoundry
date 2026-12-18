"""Check that day_night.py's copies of the sky builder's steps equal wflevels/clock_common/sky_dome.py's own.

Runs inside Blender (sky_dome imports bpy), in the Blender container:

    WF_CONTAINER_IMAGE=blender scripts/in-linux-container.sh \
        blender --background --factory-startup --python docs/howto/cuckoo-clock-village/day-night-and-sky/check_sky_dome.py

Prints "sky_dome copies agree" and exits 0, or raises.
"""
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / 'wflevels/clock_common'))

import numpy as np  # noqa: E402
import bpy  # noqa: E402

import day_night as DNS  # noqa: E402
import sky_dome  # noqa: E402

assert (sky_dome.SEGMENTS, sky_dome.RINGS, sky_dome.SEAM) == (DNS.SEGMENTS, DNS.RINGS, DNS.SEAM)
px = np.random.default_rng(7).random((256, 1024, 4)).astype(np.float32)
assert np.array_equal(sky_dome._seamless(px), DNS.seamless(px))
assert np.array_equal(sky_dome._flat_nadir(px), DNS.flat_nadir(px))

src = (ROOT / 'wflevels/clock_common/sky_dome.py').read_text()
assert 'np.array((.14, .20, .36)' in src and DNS.NIGHT_TINT == (.14, .20, .36)
assert 'np.array((.95, .60, .38)' in src and 'np.array((.06, .015, 0)' in src
assert "('Night', night_pixels, (1024, 256), 1.0, None)" in src and "('Day', day_pixels, (1024, 256), .997, .999)" in src
assert "('Warm', warm_pixels, (512, 256), .994, .999)" in src

for args in ((30, 4, 20, .83), (88, 10, 60, .55), (37.0, 3.5, 26.0, .62), (34, 3.5, 24, .80)):   # Dutch, Gompa, Yule, Lantern
    mesh = sky_dome._dome('check', *args)
    verts, uvs, _ = DNS.dome(*args)
    assert len(mesh.vertices) == len(verts), args
    for v, w in zip(mesh.vertices, verts):
        assert max(abs(a - b) for a, b in zip(v.co, w)) < 1e-4, (args, tuple(v.co), w)
    uv = mesh.uv_layers['UVMap']
    for loop in mesh.loops:
        got, want = uv.data[loop.index].uv, uvs[loop.vertex_index]
        assert abs(got[0] - want[0]) < 1e-6 and abs(got[1] - want[1]) < 1e-6, args
    # the builder turns every face inwards: each face normal points towards the dome's centre axis
    centre_z = args[1]
    inward = sum(1 for p in mesh.polygons if (p.center.x * p.normal.x + p.center.y * p.normal.y
                                               + (p.center.z - centre_z) * p.normal.z) < 0)
    assert inward == len(mesh.polygons), (args, inward, len(mesh.polygons))

# Exercise the actual builder, including its default and per-level layer spacing.
with tempfile.TemporaryDirectory() as td:
    here = Path(td)
    image = bpy.data.images.new('sky-test-source', width=8, height=8, alpha=True)
    image.filepath_raw = str(here / 'source.tga')
    image.file_format = 'TARGA'
    image.save()
    for prefix, override, expected in (('CheckDefault', None, (1.0, .997, .994)),
                                       ('CheckTight', (1.0, .9999, .9998), (1.0, .9999, .9998))):
        sky_dome.build(ROOT, here, 'source.tga', prefix, (1, 2, 3), 37, 3.5, 26, .62,
                       alternate=(prefix + 'Low', (4, 5, 6), 8, 4), layer_scales=override)
        for kind, scale in zip(('Night', 'Day', 'Warm'), expected):
            for stem in (prefix, prefix + 'Low'):
                assert abs(bpy.data.objects[stem + kind].scale.x - scale) < 1e-6
    for invalid in ((1.0, 1.0, .9), (1.0, .9), (1.1, .9, .8)):
        try:
            sky_dome.build(ROOT, here, 'source.tga', 'Bad', (1, 2, 3), 37, 3.5, 26, .62,
                           layer_scales=invalid)
        except ValueError:
            pass
        else:
            raise AssertionError(f'accepted invalid layer scales: {invalid}')
    sky_dome.build(ROOT, here, 'source.tga', 'CheckTransparent', (7, 8, 9), 37, 3.5, 26, .62,
                   layer_scales=(1, 1, 1), transparent_base=True)
    assert bpy.data.objects['CheckTransparentNight'].data.materials[0]['wf_opacity'] == .999
    assert all(bpy.data.objects['CheckTransparent' + kind].scale.x == 1 for kind in ('Night', 'Day', 'Warm'))

    # flat_nadir: the default fades the bottom rows (Blender's row 0) to one colour; False keeps the panorama's own
    # rows there, and both agree above row 40, for the day layer, its tints and a painted dusk
    rng = np.random.default_rng(11)
    for name in ('nadir-source', 'nadir-dusk'):
        noisy = bpy.data.images.new(name, width=64, height=32, alpha=True)
        noisy.pixels.foreach_set(rng.random(64 * 32 * 4).astype(np.float32))
        noisy.filepath_raw = str(here / (name + '.tga'))
        noisy.file_format = 'TARGA'
        noisy.save()

    def layer(name):
        img = bpy.data.images[name]
        px = np.empty(img.size[0] * img.size[1] * 4, dtype=np.float32)
        img.pixels.foreach_get(px)
        return px.reshape((img.size[1], img.size[0], 4))

    for dusk in (None, 'nadir-dusk.tga'):
        flat_prefix, raw_prefix = ('Flat', 'Raw') if dusk is None else ('FlatDusk', 'RawDusk')
        sky_dome.build(ROOT, here, 'nadir-source.tga', flat_prefix, (11, 12, 13), 37, 3.5, 26, .62, dusk_source=dusk)
        sky_dome.build(ROOT, here, 'nadir-source.tga', raw_prefix, (14, 15, 16), 37, 3.5, 26, .62, dusk_source=dusk,
                       flat_nadir=False)
        for kind in ('Night', 'Day', 'Warm'):
            flat, raw = layer(flat_prefix + kind), layer(raw_prefix + kind)
            top = 40 * flat.shape[0] // 256                       # the rows the flattening never touches
            assert np.array_equal(flat[top:], raw[top:]), (dusk, kind)
            assert np.ptp(flat[0, :, :3], axis=0).max() < 2 / 255, (dusk, kind)        # one ground colour
            assert np.ptp(raw[0, :, :3], axis=0).max() > .1, (dusk, kind)              # the panorama's own row
print('sky_dome copies agree')
