"""Build the Walden Ducks scene in Blender and export it. Run by build.sh in the Blender container.

    blender -b --python wflevels/walden_ducks/generate.py -- OUT_DIR

The ducks come out of wflevels/walden_duck_assets/walden-ducks.blend, enlarged by timeline.SCALE in the mesh and in the
skeleton: POSE wants a uniform positive scale, and a scale of 1 on the object is the plainest one. cove.py has the
scenery, stage.py and director.py the Forth, timeline.py the numbers. Writes walden_ducks.lev, the meshes, director.fth and
actor-map.json into OUT_DIR.
"""

import json
import subprocess
import sys
from math import radians
from pathlib import Path

import bpy
from mathutils import Matrix

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ASSETS = HERE.parent / "walden_duck_assets"
sys.path[:0] = [str(HERE), str(HERE.parent / "clock_common"), str(ROOT / "wftools")]
import cove  # noqa: E402
import sky_dome  # noqa: E402
import stage  # noqa: E402
import timeline as tl  # noqa: E402
import wf_blender  # noqa: E402
import wf_core  # noqa: E402
from wf_blender.export_level import _seed_defaults, export_scene_to_lev  # noqa: E402
from wf_blender.pose_chunk import joint_order  # noqa: E402

S = tl.SCALE
ATLAS = "walden-ducks-atlas.png"
MARGIN = (60, 60, 20)            # m of level round timeline.ROOM: the camera, the lights and the scenery's middles
BOX = (-0.5, -0.5, -0.5, 0.5, 0.5, 0.5)
# timeline.ACTORS -> (engine name, model)
CAST = {"hen": ("Hen", "BlackDuck"), "wood_drake": ("WoodDrake", "WoodDuckDrake"), "wood_hen": ("WoodHen", "WoodDuckHen"),
        "merganser": ("Merganser", "MerganserDrake")} | {a: (a.capitalize(), "BlackDuckling") for a in tl.DUCKLINGS}


def actor(name, cls, obj=None, mesh=None, pos=(0, 0, 0), bounds=BOX, **fields):
    if obj is None:
        obj = bpy.data.objects.new(name, mesh)
    obj.name = name
    assert obj.name == name, f"two objects called {name}"
    bpy.context.scene.collection.objects.link(obj)
    obj.location = pos
    schema = ROOT / "wfsource/source/oas" / (cls + ".oad")
    obj["wf_schema_path"] = str(schema)
    _seed_defaults(obj, wf_core.load_schema(str(schema)))
    solid = obj.type == "MESH"
    values = {
        "Mobility": "Anchored", "Mass": 0.0, "Model Type": "Mesh" if solid else "None", "Visibility Mailbox": int(solid),
        "Script": "", "Script Controls Input": "False", "Moves Between Rooms": "False", "Number Of Local Mailboxes": 0, **fields,
    }
    for key, value in values.items():
        obj["wf_" + key] = value
    if solid:
        obj["wf_Mesh Name"] = fields.get("Mesh Name", name.lower() + ".iff")
    obj["wf_original_bbox"] = bounds
    obj["wf_had_authored_bbox"] = True
    return obj


def surface(name, shape, opacity=1.0):
    """A cove.Shape at level size, one flat lit material for each colour."""
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([tuple(v * S for v in p) for p in shape.points], [], shape.faces)
    mesh.update()
    palette = list(dict.fromkeys(shape.colours))
    for code in palette:
        mat = bpy.data.materials.get(f"{code}-{opacity}") or bpy.data.materials.new(f"{code}-{opacity}")
        mat.use_nodes = True
        mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*cove.rgb(code), 1)
        mat["wf_opacity"] = opacity
        mesh.materials.append(mat)
    mesh.polygons.foreach_set("material_index", [palette.index(c) for c in shape.colours])
    return mesh


def sky():
    """Three domes of plain colour round the camera (docs/howto/cuckoo-clock-village/day-night-and-sky.md): this level has no
    painted panorama, so the shared builder's mesh wears a colour for each latitude instead of its pictures."""
    for (layer, opacity, scale), cell in zip((("Night", 1, 1.0), ("Day", 0.999, 0.997), ("Warm", 0.999, 0.994)), stage.SKY_CELLS):
        name, radius = "Sky" + layer, cove.SKY_RADIUS * S * scale
        mesh = sky_dome._dome(name, radius, 0, cove.SKY_HEIGHT * S * scale, 0.5, segments=16, rings=cove.SKY_LATITUDES)
        mat = bpy.data.materials.new(name)
        mat.use_nodes = True
        mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (1, 1, 1, 1)
        mat["wf_prelit"] = mat["wf_baked_vertex_color"] = True
        mat["wf_opacity"] = opacity
        mesh.materials.append(mat)
        rows = len(cove.SKY_LATITUDES)
        shade = mesh.color_attributes.new("shade", "BYTE_COLOR", "CORNER")
        for loop in mesh.loops:
            row = loop.vertex_index // (len(mesh.vertices) // rows)
            shade.data[loop.index].color_srgb = (*cove.sky_colour(layer, cove.SKY_LATITUDES[row]), 1)
        obj = actor(name, "matte", mesh=mesh, **{"Model Type": "Matte", "Matte Type": "Mesh", "Distance": round(radius, 3),
                                                 "Moves Between Rooms": "True", "Visibility Mailbox": cell})
        obj["wf_baked_vertex_color"] = "shade"


def ducks(out, scale=S):
    """The sixteen, in timeline.ACTORS order, so that a duck's engine index is the hen's plus its number."""
    models = sorted({model for _, model in CAST.values()})
    with bpy.data.libraries.load(str(ASSETS / "walden-ducks.blend")) as (_, into):
        into.objects = [n for m in models for n in (m, m + "Rig")]
    for image in bpy.data.images:
        if Path(image.filepath).name == ATLAS:
            image.filepath = str(out / ATLAS)
    recorded = {d["object"]: d["joints"] for d in json.loads((ASSETS / "models.json").read_text())["ducks"]}
    grow, source, orders = Matrix.Scale(scale, 4), {}, {}
    for model in models:
        body, rig = bpy.data.objects[model], bpy.data.objects[model + "Rig"]
        assert body["wf_pose"] and body.modifiers[0].object == rig, model
        assert tuple(body.scale) == tuple(rig.scale) == (1, 1, 1), model
        body.data.transform(grow, shape_keys=True)
        rig.data.transform(grow)
        source[model] = body, rig
        body.name, rig.name = model + "Source", model + "SourceRig"
    for i, a in enumerate(tl.ACTORS):
        name, model = CAST[a]
        body, rig = (o.copy() for o in source[model])
        rig.name = name + "Rig"
        bpy.context.scene.collection.objects.link(rig)
        body.modifiers[0].object = rig
        reach = (-1.6, -1.6, -1.6, 1.6, 1.6, 1.6) if a in tl.ADULTS else (-0.5, -0.5, -0.5, 0.5, 0.5, 0.5)
        actor(name, "platform", obj=body, pos=tuple(v * scale for v in tl.PARK), bounds=reach,
              **{"Mesh Name": model.lower() + ".iff", "Visibility Mailbox": stage.VISIBLE + i})
        rig.location = body.location
        orders[name] = [b.name for b in joint_order(rig)]
        # The director's pose blocks are in timeline.py's joint order. The engine's channels must be in the same one.
        want = tl.ADULT_JOINTS if a in tl.ADULTS else tl.DUCKLING_JOINTS
        assert tuple(orders[name]) == tuple(want) == tuple(recorded[model]), (name, orders[name])
    return orders


def main(out):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    wf_blender.register()
    (x0, x1), (y0, y1), (z0, z1) = tl.ROOM
    room = tuple(v * S - m for v, m in zip((x0, y0, z0), MARGIN)) + tuple(v * S + m for v, m in zip((x1, y1, z1), MARGIN))
    eye, aim = (tuple(v * S for v in p) for p in (stage.WIDE_EYE, stage.WIDE_AIM))
    actor("Level", "levelobj")
    actor("Room", "room", bounds=room)
    boss = actor("Director", "director")
    actor("Player", "player", pos=(0, y1 * S + 30, 20))
    actor("Camera", "camera", pos=eye, Mobility="Camera",
          **{"Moves Between Rooms": "True", "FoggingStartDistance": 900.0, "FoggingCompleteDistance": 1000.0})
    actor("LookAt", "target", pos=aim)
    actor("cs_wide", "camshot", pos=eye, Follow="LookAt", Target="LookAt", Rotation="Fixed", Hither=1.0, Yon=800.0, FOV=60.0,
          **{"Track Object": "LookAt", "Position X": "Absolute", "Position Y": "Absolute", "Position Z": "Absolute",
             "Pan Time In Seconds": 0.0})
    actor("Ambient", "light", lightType="Ambient", lightRed=0.6, lightGreen=0.6, lightBlue=0.6)
    sun = actor("Sun", "light", lightType="Directional", lightRed=0.8, lightGreen=0.8, lightBlue=0.7)
    sun.rotation_euler = (0, radians(38), radians(62))       # it travels down, north and a little east: the camera's side is lit
    actor("Background", "matte", **{"Matte Type": "Color", "Background Color": 0x142038})
    holder = actor("WaldenDucksSettings", "waldenduckssettings")
    for name, (shape, opacity) in cove.scenery().items():
        actor(name, "platform", mesh=surface(name, shape, opacity), bounds=(-40, -30, -5, 40, 30, 5),
              **{"Visibility Mailbox": stage.SEASON_CELLS.get(name, 1)})
    sky()
    for k in range(len(tl.ADULTS)):
        actor(f"Wake{k}", "platform", mesh=surface(f"Wake{k}", cove.wake(), cove.WAKE_OPACITY), pos=tuple(v * S for v in tl.PARK),
              bounds=(-7, -7, -1, 7, 7, 1), **{"Mesh Name": "wake.iff", "Visibility Mailbox": stage.WAKES + k})
    orders = ducks(out)
    bpy.context.view_layer.update()

    ix = {n: i + 1 for i, n in enumerate(o.name for o in bpy.context.scene.objects if o.get("wf_schema_path"))}
    assert [ix[CAST[a][0]] for a in tl.ACTORS] == list(range(ix["Hen"], ix["Hen"] + len(tl.ACTORS)))
    assert [ix[f"Wake{k}"] for k in range(4)] == list(range(ix["Wake0"], ix["Wake0"] + 4))
    catalog = json.loads(subprocess.check_output([ROOT / "wftools/wf_attr_edit/target/release/catalog", holder["wf_schema_path"]]))
    fields = {f["key"]: f for f in catalog["fields"] if f["width"]}
    assert {n: int(fields[n]["default"]) for n in stage.SETTINGS} == stage.SETTINGS, "the .oas and stage.py have different defaults"
    boss["wf_Script"] = stage.script(ix, {n: fields[n]["index"] for n in stage.SETTINGS}, cove.WAKE_OPACITY)
    (out / "director.fth").write_text(boss["wf_Script"])
    (out / "actor-map.json").write_text(json.dumps(dict(
        indices=ix, joints=orders, ducks={a: CAST[a][0] for a in tl.ACTORS}, room=room, scale=S,
        fields={n: fields[n]["index"] for n in stage.SETTINGS}), indent=2) + "\n")
    ok, message = export_scene_to_lev(bpy.context, str(out / "walden_ducks.lev"))
    if not ok:
        raise RuntimeError(message)
    print(message)


if __name__ == "__main__":
    main(Path(sys.argv[sys.argv.index("--") + 1]).resolve())
