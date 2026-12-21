"""Export Crabs as a World Foundry standalone level."""

import json
import os
import subprocess
import sys
from math import cos, pi, sin
from pathlib import Path

import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE), str(HERE.parent), str(ROOT / "wftools")]
import placement  # noqa
import shore  # noqa: E402
import wf_blender  # noqa: E402
import wf_core  # noqa: E402
from director import director_script  # noqa: E402
from model import Mesh, crab  # noqa: E402
from wf_blender.export_level import _seed_defaults, export_scene_to_lev  # noqa: E402
from wf_blender.pose_chunk import joint_order  # noqa: E402


def actor(name, cls, mesh=None, pos=(0, 0, 0), bounds=None, **fields):
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = pos
    schema = ROOT / "wfsource/source/oas" / (cls + ".oad")
    obj["wf_schema_path"] = str(schema)
    _seed_defaults(obj, wf_core.load_schema(str(schema)))
    values = {
        "Mobility": "Anchored",
        "Mass": 0.0,
        "Model Type": "Mesh" if mesh else "None",
        "Visibility Mailbox": int(bool(mesh)),
        "Script": "",
        "Script Controls Input": "False",
        "Moves Between Rooms": "False",
        "Number Of Local Mailboxes": 0,
        **fields,
    }
    for key, value in values.items():
        obj["wf_" + key] = value
    if mesh:
        obj["wf_Mesh Name"] = fields.get("Mesh Name", name.lower() + ".iff")
        obj["wf_baked_vertex_color"] = "shade"
    obj["wf_original_bbox"] = bounds or (-0.05, -0.05, -0.05, 0.05, 0.05, 0.05)
    obj["wf_had_authored_bbox"] = True
    return obj


def make_mesh(name, points, faces, colours):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(points, [], faces)
    mesh.update()
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat.diffuse_color = (1, 1, 1, 1)
    mat.node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value = (1, 1, 1, 1)
    mat["wf_prelit"] = mat["wf_double_sided"] = mat["wf_baked_vertex_color"] = True
    mesh.materials.append(mat)
    shade = mesh.color_attributes.new("shade", "BYTE_COLOR", "CORNER")
    for loop in mesh.loops:
        shade.data[loop.index].color_srgb = (*colours[loop.vertex_index], 1.0)
    return mesh


def place(name, m, position=(0, 0, 0), **fields):
    extent = [(min(v) - 0.12, max(v) + 0.12) for v in zip(*m.points)]
    bounds = tuple(v for side in zip(*extent) for v in side)
    if m.joints:
        bounds = (-3, -3, -1.5, 3, 3, 3)
    return actor(name, "platform", make_mesh(name, m.points, m.faces, m.colours), position, bounds, **fields)


def bind(obj, m):
    obj["wf_pose"] = True
    obj.shape_key_add(name="Basis")
    key = obj.shape_key_add(name="morph_feed", from_mix=False)
    for i, dy in enumerate(m.morph):
        key.data[i].co.y -= dy
    if any(w for w, _ in m.waves):
        attrs = obj.data.attributes
        attrs.new("wf_wave_offset", "FLOAT_VECTOR", "POINT")
        attrs.new("wf_wave_delay", "FLOAT", "POINT")
        for i, (w, d) in enumerate(m.waves):
            attrs["wf_wave_offset"].data[i].vector = (w, 0, 0)
            attrs["wf_wave_delay"].data[i].value = d
    arm = bpy.data.objects.new(obj.name + "Rig", bpy.data.armatures.new(obj.name + "Rig"))
    bpy.context.scene.collection.objects.link(arm)
    arm.location = obj.location
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="EDIT")
    bones = arm.data.edit_bones
    for name, (head, parent) in m.joints.items():
        bone = bones.new(name)
        bone.head = head
        bone.tail = Vector(head) + Vector((0, 0.15, 0))
        if parent:
            bone.parent = bones[parent]
        group = obj.vertex_groups.new(name=name)
        group.add([i for i, b in enumerate(m.weights) if b == name], 1.0, "REPLACE")
    bpy.ops.object.mode_set(mode="OBJECT")
    obj.modifiers.new("Limbs", "ARMATURE").object = arm
    return [b.name for b in joint_order(arm)]


def generate(out):
    patches = placement.load_patches(os.environ.get("CRABS_PLACEMENT", "blender"))
    bpy.ops.wm.read_factory_settings(use_empty=True)
    wf_blender.register()
    eye = (0, -5.65, 8.85)
    actor("Level", "levelobj")
    actor("Room", "room", bounds=(-60, -60, -30, 60, 60, 40))
    director = actor("Director", "director")
    actor("Player", "player", pos=(0, 17, 0))
    actor(
        "Camera",
        "camera",
        pos=eye,
        Mobility="Camera",
        **{"Moves Between Rooms": "True", "FoggingStartDistance": 900.0, "FoggingCompleteDistance": 1000.0},
    )
    actor("LookAt", "target")
    actor(
        "cs_wide",
        "camshot",
        pos=eye,
        Follow="LookAt",
        Target="LookAt",
        Rotation="Fixed",
        Hither=0.25,
        Yon=200.0,
        FOV=30.0,
        **{
            "Track Object": "LookAt",
            "Position X": "Absolute",
            "Position Y": "Absolute",
            "Position Z": "Absolute",
            "Pan Time In Seconds": 0.0,
        },
    )
    actor("Ambient", "light", lightType="Ambient", lightRed=1.0, lightGreen=1.0, lightBlue=1.0)
    actor("Sun", "light", lightType="Directional", lightRed=0.0, lightGreen=0.0, lightBlue=0.0)
    actor("Background", "matte", **{"Matte Type": "Color", "Background Color": 0x084864})
    holder = actor("CrabSettings", "crabsettings", **{"Show framerate": 1})
    catalog = json.loads(
        subprocess.check_output(
            [ROOT / "wftools/wf_attr_edit/target/release/catalog", holder["wf_schema_path"]]
        )
    )
    fields = {f["key"]: f["index"] for f in catalog["fields"] if f["width"]}
    place("Shore", shore.shore())
    place("Garden", shore.dressing(), **{"Visibility Mailbox": 275})
    layouts = []
    for i in range(3):
        sites, decor, guide = shore.layout(i + 1)
        layouts.append(sites)
        place("Sites" + str(i), decor, **{"Visibility Mailbox": 220 + i})
        place("Guide" + str(i), guide, **{"Visibility Mailbox": 223 + i})
    cast = {}

    def resident(kind, size, x, y, z=0, name=None):
        name = name or kind
        m = crab(kind, size)
        visible = 274
        if name in ("Fiddler", "Female"):
            visible = 640 + int(name == "Female")
        elif kind == "Red":
            visible = 642 + int(name[3:])
        obj = place(name, m, (x, y, z), **{"Visibility Mailbox": visible})
        if name != kind:
            obj["wf_Mesh Name"] = kind.lower() + ".iff"
        bones = bind(obj, m)
        assert len(bones) == (29 if kind == "Blue" else 27)
        cast[name] = dict(kind=kind, size=size, pos=(x, y, z), bones=bones)

    for i, kind in enumerate(("Fiddler", "Female")):
        v = layouts[0]["mud"][i]
        resident(kind, 0.67 if not i else 0.52, v.x, v.y)
    resident("Ghost", 0.8, 4, 3.25)
    resident("Bubbler", 0.49, 0.42, 1.39)
    resident("Blue", 0.86, 0, -2.55, -1.38)
    resident("Spider", 1.04, 4, -2.3, -1.41)
    resident("Decorator", 0.91, -4, -2.38, -1.41)
    for i, v in enumerate(layouts[0]["forest"]):
        resident("Red", 0.42, v.x, v.y, name="Red" + str(i))
    resident("Fiddler", .67, -13.95, 1.83, name="Nursery")
    resident("Female", .52, -12.55, 1.83, name="NurseryMate")
    resident("Blue", .86, 13, -2.55, -1.38, name="Cove")
    sprig = Mesh()
    sprig.blade((0, 0, 0), 0.41, 0.08, 0.09, "cdf444")
    place("Sprig", sprig)
    pellet_heights = []
    for j in range(6):
        for i in range(7):
            m = Mesh()
            a = (0.194 + j * 0.067) * 2 * pi
            d = 0.37 + (i + 1) * 0.92 / 7 - 0.29
            pellet_heights.append(1.39 + d * sin(a))
            m.ball((0, 0, 0), (0.062, 0.062, 0.055), "d39558", 6, 3)
            place(
                "Fan" + str(7 * j + i),
                m,
                (0.42 + d * cos(a), 1.39 + d * sin(a), 0.052),
                **{"Visibility Mailbox": 230 + 7 * j + i, "Mesh Name": "sandball.iff"},
            )
    pellet = Mesh()
    pellet.ball((0, 0, 0), (0.066,) * 3, "d39558", 6, 3)
    place("Pellet", pellet, **{"Visibility Mailbox": 272})
    for name, geometry, opacity in (
        ("Tide", shore.tide(), .19), ("Wash", shore.foam(), .78),
        ("Glints", shore.glints(56), .57), ("Ripples", shore.glints(82), .38),
        ("Caustics", shore.caustics(), .26),
    ):
        water = place(name, geometry, **{"Visibility Mailbox": 276})
        water.data.materials[0]["wf_opacity"] = opacity
    shade = Mesh()
    shade.ball((0, 0, 0), (.59, .36, .008), "063459", 14, 3)
    for name in ("BlueShade", "CoveShade"):
        shadow = place(name, shade, **{"Mesh Name": "swimmer_shadow.iff"})
        shadow.data.materials[0]["wf_opacity"] = .36
    # Use the same authored bounds for the preview and the runtime sampler.
    guide = Mesh()
    for _, _, _, includes, excludes in patches:
        for areas, colour in ((includes, "ffdf75"), (excludes, "fe534f")):
            for x, y, *r in areas:
                if len(r) == 1:
                    offsets = [(r[0]*cos(i*pi/16), r[0]*sin(i*pi/16)) for i in range(32)]
                else:
                    w, h = r
                    offsets = [(-w,-h), (w,-h), (w,h), (-w,h)]
                points = [((x+dx)/100, (y+dy)/100, .14) for dx, dy in offsets]
                for a, b in zip(points, points[1:]+points[:1]):
                    guide.rod(a, b, .025, .025, colour)
    place("RuntimeGuide", guide, **{"Visibility Mailbox": 617})
    # Pool slots 0..13 shells, 14..15 central burrows, 16 lead red's leaf.
    for i in range(17):
        m = Mesh()
        if i < 14:
            shore.shell_pair(m, 0, 0, 0)
            mesh_name = "shellpair.iff"
        elif i < 16:
            shore.burrow(m, 0, 0, .26)
            mesh_name = "mudburrow.iff"
        else:
            shore.leaf(m, 0, 0)
            mesh_name = "feeding_leaf.iff"
        place(f"Site{i}", m, **{"Visibility Mailbox": 600 + i, "Mesh Name": mesh_name})
    bpy.context.view_layer.update()
    indices = {
        name: i + 1
        for i, name in enumerate(o.name for o in bpy.context.scene.objects if o.get("wf_schema_path"))
    }
    data = dict(
        indices=indices, fields=fields, cast=cast, layouts=layouts, eye=eye, pellet_heights=pellet_heights, patches=patches
    )
    script = director_script(**data)
    (out / "director.fth").write_text(script)
    (out / "actor-map.json").write_text(json.dumps(data, default=vars, indent=2))
    director["wf_Script"] = script
    ok, message = export_scene_to_lev(bpy.context, str(out / "crabs.lev"))
    if not ok:
        raise RuntimeError(message)


if __name__ == "__main__":
    generate(Path(sys.argv[sys.argv.index("--") + 1]))
