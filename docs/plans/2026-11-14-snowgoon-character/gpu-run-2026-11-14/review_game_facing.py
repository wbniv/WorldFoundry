"""Render raw multi-view candidates from four axes before cleanup.

blender -b --python route_c_multiview_review.py -- CANDIDATES OUT
These are Blender previews, never native-engine evidence.
"""
import math
from pathlib import Path
import sys

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parents[4].parent / "finding-your-way" / "game" / "parmenides-slice"))
import player_route_c as rc


def main(source, output):
    source, output = Path(source).resolve(), Path(output).resolve()
    output.mkdir(parents=True, exist_ok=False)
    entries = []
    for seed in (42, 7):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        obj = rc.import_glb(source / f'seed-{seed}-colour.glb', f'Snowgoon_seed_{seed}')
        # TRELLIS is Z-up; Blender's glTF import rotates that into -Y.
        rc.HEIGHT = 2.2
        rc.orient(obj, 90, '-Y')
        rc.emission_material(obj)
        scene = bpy.context.scene
        scene.render.engine = 'CYCLES'
        scene.cycles.samples = 1  # Emission-only inspection needs no lighting samples.
        scene.render.resolution_x = 512
        scene.render.resolution_y = 768
        scene.render.resolution_percentage = 100
        scene.world = bpy.data.worlds.new('Review background')
        scene.world.color = (.12, .12, .12)
        scene.view_settings.view_transform = 'Standard'
        camera_data = bpy.data.cameras.new('Review camera')
        camera_data.type = 'ORTHO'
        camera_data.ortho_scale = 2.7
        camera = bpy.data.objects.new('Review camera', camera_data)
        scene.collection.objects.link(camera)
        scene.camera = camera
        for label, angle in [('+X', 0), ('+Y', math.pi / 2), ('-X', math.pi), ('-Y', 3 * math.pi / 2)]:
            camera.location = (8 * math.cos(angle), 8 * math.sin(angle), 1.1)
            camera.rotation_euler = (Vector((0, 0, 1.1)) - camera.location).to_track_quat('-Z', 'Y').to_euler()
            filename = f'seed-{seed}-{label}.png'
            scene.render.filepath = str(output / filename)
            bpy.ops.render.render(write_still=True)
            entries.append(f'<figure><img src="{filename}"><figcaption>Seed {seed}, {label} — Blender raw preview, game-facing orientation</figcaption></figure>')
        bpy.ops.wm.save_as_mainfile(filepath=str(output / f'seed-{seed}-review.blend'))
    (output / 'index.html').write_text('''<!doctype html><meta charset="utf-8"><title>Goddess raw multi-view candidates</title>
<style>body{background:#24252a;color:#eee;font:16px sans-serif;margin:24px}main{display:grid;grid-template-columns:repeat(4,1fr);gap:12px}figure{margin:0}img{width:100%}figcaption{padding:8px}</style>
<h1>Snowgoon — raw multi-view candidates</h1><p>Blender previews before cleanup, orientation selection or native integration. All four reference images conditioned each seed.</p><main>''' + '\n'.join(entries) + '</main>')


if __name__ == '__main__':
    main(*sys.argv[sys.argv.index('--') + 1:])
