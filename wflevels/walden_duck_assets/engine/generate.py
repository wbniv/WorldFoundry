"""Export the finished ducks and the duckling, unchanged from walden-ducks.blend, as a World Foundry review level.

Run in the Blender container (see build.sh). The ducks come out of the committed .blend, so this
tests the asset itself and not a second build of it. director.py explains how the level is driven.
"""

import json
import sys
from math import radians
from pathlib import Path

import bpy

HERE = Path(__file__).resolve().parent
ASSET = HERE.parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(HERE), str(ROOT / "wftools")]
import director  # noqa: E402
import wf_blender  # noqa: E402
import wf_core  # noqa: E402
from wf_blender.export_level import _seed_defaults, export_scene_to_lev  # noqa: E402
from wf_blender.pose_chunk import joint_order  # noqa: E402

GAP = 0.78  # metres between ducks, as in the Blender review row
PLACES = [0, GAP, 2 * GAP, 3 * GAP, -0.42]  # the duckling follows the black duck
ATLAS = "walden-ducks-atlas.png"
SKY = 0xC4CFCB


def actor(name, cls, obj=None, mesh=None, pos=(0, 0, 0), bounds=None, **fields):
    if obj is None:
        obj = bpy.data.objects.new(name, mesh)
    if obj.name not in bpy.context.scene.collection.objects:
        bpy.context.scene.collection.objects.link(obj)
    obj.location = pos
    schema = ROOT / "wfsource/source/oas" / (cls + ".oad")
    obj["wf_schema_path"] = str(schema)
    _seed_defaults(obj, wf_core.load_schema(str(schema)))
    solid = obj.type == "MESH"
    values = {
        "Mobility": "Anchored",
        "Mass": 0.0,
        "Model Type": "Mesh" if solid else "None",
        "Visibility Mailbox": int(solid),
        "Script": "",
        "Script Controls Input": "False",
        "Moves Between Rooms": "False",
        "Number Of Local Mailboxes": 0,
        **fields,
    }
    for key, value in values.items():
        obj["wf_" + key] = value
    if solid:
        obj["wf_Mesh Name"] = name.lower() + ".iff"
    obj["wf_original_bbox"] = bounds or (-0.05, -0.05, -0.05, 0.05, 0.05, 0.05)
    obj["wf_had_authored_bbox"] = True
    return obj


def flat(name, points, faces, colour, visible, bounds, opacity=1.0):
    """A one-colour surface that ignores the lights."""
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(points, [], faces)
    mesh.update()
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (1, 1, 1, 1)
    mat["wf_prelit"] = mat["wf_double_sided"] = mat["wf_baked_vertex_color"] = True
    mat["wf_opacity"] = opacity
    mesh.materials.append(mat)
    shade = mesh.color_attributes.new("shade", "BYTE_COLOR", "CORNER")
    for corner in shade.data:
        corner.color_srgb = (*colour, 1.0)
    obj = actor(name, "platform", mesh=mesh, bounds=bounds, **{"Visibility Mailbox": visible})
    obj["wf_baked_vertex_color"] = "shade"


def main(out):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    wf_blender.register()
    aim, eye = (1.5 * GAP, 0, 0.09), (1.5 * GAP, -2.1, 0.35)
    actor("Level", "levelobj")
    actor("Room", "room", bounds=(-60, -60, -20, 60, 60, 30))
    boss = actor("Director", "director")
    actor("Player", "player", pos=(0, 20, 0))
    actor("Camera", "camera", pos=eye, Mobility="Camera",
          **{"Moves Between Rooms": "True", "FoggingStartDistance": 900.0, "FoggingCompleteDistance": 1000.0})
    actor("LookAt", "target", pos=aim)
    actor("cs_wide", "camshot", pos=eye, Follow="LookAt", Target="LookAt", Rotation="Fixed", Hither=1.0, Yon=200.0,
          FOV=60.0, **{"Track Object": "LookAt", "Position X": "Absolute", "Position Y": "Absolute",
                       "Position Z": "Absolute", "Pan Time In Seconds": 0.0})
    actor("Ambient", "light", lightType="Ambient", lightRed=1.0, lightGreen=1.0, lightBlue=1.0)
    sun = actor("Sun", "light", lightType="Directional", lightRed=0.0, lightGreen=0.0, lightBlue=0.0)
    sun.rotation_euler = (0, radians(40), radians(60))
    actor("Background", "matte", **{"Matte Type": "Color", "Background Color": SKY})
    actor("Settings", "levelsettings", **{"Show framerate": 0})
    flat("Pond", [(-50, -50, 0), (50, -50, 0), (50, 50, 0), (-50, 50, 0)], [(0, 1, 2, 3)], (0.36, 0.47, 0.46),
         director.WATER, (-50, -50, -0.1, 50, 50, 0.1), opacity=0.7)
    r = 8.0
    corners = [(x, y, z) for z in (-r, r) for y in (-r, r) for x in (-r, r)]
    flat("Screen", corners, [(0, 1, 3, 2), (4, 5, 7, 6), (0, 1, 5, 4), (2, 3, 7, 6), (0, 2, 6, 4), (1, 3, 7, 5)],
         (1, 0, 1), director.SCREEN, (-r, -r, -r, r, r, r))

    source = ASSET / "walden-ducks.blend"
    wanted = [n for d in director.DUCKS for n in (d, d + "Rig")]
    with bpy.data.libraries.load(str(source)) as (_, into):
        into.objects = list(wanted)
    for image in bpy.data.images:
        if Path(image.filepath).name == ATLAS:
            image.filepath = str(out / ATLAS)
    orders = {}
    for i, name in enumerate(director.DUCKS):
        duck, rig = bpy.data.objects[name], bpy.data.objects[name + "Rig"]
        assert duck["wf_pose"] and duck.modifiers[0].object == rig, name
        actor(name, "platform", obj=duck, pos=(PLACES[i], 0, 0), bounds=(-0.6, -0.6, -0.6, 0.6, 0.6, 0.6),
              **{"Visibility Mailbox": director.duck_cell(i, director.VISIBLE)})
        bpy.context.scene.collection.objects.link(rig)
        rig.location = duck.location
        for bone in rig.pose.bones:
            assert tuple(bone.rotation_euler) == (0, 0, 0), (name, bone.name)
        names = [b.name for b in joint_order(rig)]
        assert len(names) == director.JOINTS[i], (name, names)
        orders[name] = names
    bpy.context.view_layer.update()

    indices = {n: i + 1 for i, n in enumerate(o.name for o in bpy.context.scene.objects if o.get("wf_schema_path"))}
    defaults = {director.EYE + k: eye[k] for k in range(3)} | {director.AIM + k: aim[k] for k in range(3)}
    defaults |= {director.AMBIENT: 0.55, director.SUN: 0.6, director.WATER: 1, director.SCREEN: 0}
    for i in range(len(director.DUCKS)):
        defaults[director.duck_cell(i, director.X)] = PLACES[i]
        defaults[director.duck_cell(i, director.VISIBLE)] = 1
    boss["wf_Script"] = director.script(indices, defaults)
    (out / "director.fth").write_text(boss["wf_Script"])
    (out / "actor-map.json").write_text(
        json.dumps(dict(indices=indices, joints=orders, places=PLACES, defaults=defaults), indent=2) + "\n")
    ok, message = export_scene_to_lev(bpy.context, str(out / "walden_ducks.lev"))
    if not ok:
        raise RuntimeError(message)
    print(message)


if __name__ == "__main__":
    main(Path(sys.argv[sys.argv.index("--") + 1]).resolve())
