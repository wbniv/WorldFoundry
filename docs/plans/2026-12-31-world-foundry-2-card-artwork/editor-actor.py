"""Run in Blender at the repository root to prepare a single editable robot for wf-edit."""
from pathlib import Path
import runpy
import shutil

import bpy

root = Path.cwd()
folder = root / 'build-docker' / 'editor_actor'
folder.mkdir(parents=True, exist_ok=True)
source = root / 'wflevels' / 'spawn_study'
# Stage the original generator at the same depth to keep its exports out of the level.
generator = folder / 'generate.py'
shutil.copyfile(source / 'generate.py', generator)
study = runpy.run_path(str(generator))
objects = bpy.data.objects
for name in ('Chassis', 'Cage', 'Porcelain', 'Vermilion', 'Brass', 'Plinth1', 'Plinth2', 'Plinth3'):
    bpy.data.objects.remove(objects[name], do_unlink=True)
plinth = objects['Plinth']
plinth.location.x = 0
plinth.scale = (1, 1, 1)
plinth.rotation_euler.z = 0
for name in ('Camera', 'cs_wide'):
    objects[name].location = (0.35, -3.1, 2.25)
objects['LookAt'].location = (0, 0, 1.52)
objects['Director']['wf_Script'] = '7 INDEXOF_CAMSHOT write-mailbox\n'
# A single edit should move the entire robot including its visor and antenna.
robot = study['chassis']()
shell = study['shell'](study['RED'])
offset = len(robot.verts)
robot.verts.extend(shell.verts)
robot.colors.extend(shell.colors)
robot.faces.extend(tuple(index + offset for index in face) for face in shell.faces)
actor = robot.export('Ember')
actor.rotation_euler.z = -0.17
bpy.ops.wf.export_level(filepath=str(folder / 'editor_actor.lev'))
wrapper = (source / 'spawn_study-standalone.iff.txt').read_text()
(folder / 'editor_actor-standalone.iff.txt').write_text(wrapper.replace('spawn_study.iff','editor_actor.iff'))
