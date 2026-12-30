"""Generate the benchmark without creating or ticking the woodland village."""

import gzip
import json
import math
import os
from pathlib import Path
import subprocess
import sys

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path.cwd() / "wflevels/gnome_cuckoo_village"))
sys.path.insert(0, str(Path.cwd() / "wflevels/clock_common"))
from beech_scene import HERE, ROOT, OUT, actor, direct, finish  # noqa: E402
import sky_dome  # noqa: E402

assert OUT.name == "beech_bench" and OUT.resolve() != Path(__file__).resolve().parent
schema = Path(os.environ["WF_OAD_DIR"]) / "beechsettings.oad"
holder = actor("BeechSettings", "beechsettings")
holder["wf_schema_path"] = str(schema)
holder["wf_Maximum surface height"] = 1080
for key in ("Floor", "Sky"):
    holder["wf_" + key] = "True"
holder["wf_Gnomes"] = 1
fields = json.loads(
    subprocess.check_output(
        [ROOT / "wftools/wf_attr_edit/target/release/catalog", schema]
    )
)["fields"]
ids = {f["key"]: f["index"] for f in fields if f["width"]}
for name in ("Camera", "cs_main"):
    bpy.data.objects[name].location = (-6, -7, 1.55)
bpy.data.objects["LookAt"].location = (-6, -2, 1.26)


def color(name, rgb):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*rgb, 1)
    return m


def gnome():
    # Reuse the three authored parts in their bind pose. This benchmark has
    # neither a skeleton update nor per-gnome deformation storage.
    with gzip.open(HERE / "woodland.json.gz") as stream:
        groups = json.load(stream)["groups"]
    vertices, faces, colors = [], [], []
    for g in groups:
        if g["layer"] not in ("Worker0", "Hat0", "Tool0"):
            continue
        vs = g["vertices"]
        for m, c, *_ in g["items"]:
            mat = Matrix([m[i : i + 4] for i in range(0, 16, 4)]).transposed()
            start = len(vertices)
            for i in range(0, len(vs), 3):
                x, y, z = mat @ Vector(vs[i : i + 3])
                vertices.append(Vector((x, -z, y)))
            indices = g["indices"]
            for i in range(0, len(indices), 3):
                face = tuple(start + j for j in indices[i : i + 3])
                a, b, d = (vertices[k] for k in face)
                if (b - a).cross(d - a).length >= 0.00015:
                    faces.append(face)
                    colors.append(c)
    assert len(faces) == 1420
    origin = Vector((-6, -2, min(v.z for v in vertices)))
    mesh = bpy.data.meshes.new("Gnome")
    mesh.from_pydata([v - origin for v in vertices], [], faces)
    mesh.update()
    slots = {}
    for f, c in zip(mesh.polygons, colors, strict=True):
        if c not in slots:
            slots[c] = len(slots)
            mesh.materials.append(
                color("Paint", [(c >> k & 255) / 255 for k in (16, 8, 0)])
            )
        f.material_index = slots[c]
    return actor("Gnome", "platform", origin, mesh, **{"Visibility Mailbox": 740})


worker = gnome()
plane = bpy.data.meshes.new("Ground")
plane.from_pydata(
    [(-200, -200, 0), (200, -200, 0), (200, 200, 0), (-200, 200, 0)],
    [],
    [(0, 1, 2), (0, 2, 3)],
)
plane.update()
plane.materials.append(color("Snow", (0.68, 0.8, 0.87)))
actor(
    "Ground",
    "platform",
    (0, 0, worker.location.z),
    plane,
    **{"Visibility Mailbox": 742},
)
sky_dome.build(
    ROOT,
    OUT,
    None,
    "BeechSky",
    (739, 741, 743),
    radius=620,
    centre_z=0,
    height=410,
    horizon_v=0.8,
    solid_colors=((19, 30, 53), (205, 219, 220), (255, 163, 92)),
)
for name in ("BeechSkyNight", "BeechSkyWarm"):
    bpy.data.objects.remove(bpy.data.objects[name], do_unlink=True)
# Keep the noon lighting pass active, including when every mesh is hidden.
for name, pos in (
    ("WickLight", (6.49, -2.51, 0.74)),
    ("TrailLight", (-229.44, -125.79, 0.655)),
):
    lamp = bpy.data.lights.new(name, "POINT")
    lamp.energy = 4 * math.pi * 1.5
    lamp.color = (1, 0.38, 0.075)
    lamp.use_custom_distance = True
    lamp.cutoff_distance = 3
    obj = actor(name, "light", pos, lamp)
    obj["wf_Point power scale"] = 1.0
    if name == "WickLight":
        obj["wf_Primary light"] = "True"

indices = {
    o.name: i
    for i, o in enumerate(
        (o for o in bpy.context.scene.objects if o.get("wf_schema_path")), 1
    )
}
script = f"""
: setting {indices[holder.name]} swap property@ if else drop 0 then ;
{indices["cs_main"]} INDEXOF_CAMSHOT write-mailbox
{ids["Floor"]} setting 742 write-mailbox
{ids["Gnomes"]} setting 740 write-mailbox
{ids["Sky"]} setting 741 write-mailbox
"""
if os.environ["WF_BENCH_CYCLE"] == "1":
    script += """
INDEXOF_WALL_SECOND read-mailbox 781 write-mailbox
781 read-mailbox 15 < if 0 742 write-mailbox then
781 read-mailbox 30 < if 0 740 write-mailbox then
781 read-mailbox 45 < if 0 741 write-mailbox then
781 read-mailbox floor 782 read-mailbox = if else
781 read-mailbox floor 782 write-mailbox
66 0 sys 76 0 sys 32 0 sys 781 read-mailbox 1 sys
742 read-mailbox 740 read-mailbox 2 * + 741 read-mailbox 4 * + 1 sys 10 0 sys then
"""
if os.environ["WF_BENCH_SWEEP"] == "1":
    script += """
INDEXOF_WALL_SECOND read-mailbox floor 781 write-mailbox
781 read-mailbox 10 < if 0 else
781 read-mailbox 20 < if 1 else
781 read-mailbox 30 < if 2 else
781 read-mailbox 40 < if 100 else
781 read-mailbox 50 < if 4000 else 3 then then then then then
740 write-mailbox
"""
if os.environ["WF_BENCH_CROWD"] == "1":
    assert len(indices) == 15 and indices["Gnome"] == 11
    # The lead worker reads 740 directly. Gnome1..3999 occupy IDs 16..4014.
    definitions = """
: limit 1 max 15 + ;
: update-workers
  740 read-mailbox limit 783 write-mailbox
  784 read-mailbox 16 max 785 write-mailbox
  783 read-mailbox 785 read-mailbox > if
    783 read-mailbox 785 read-mailbox do 1 2000 i write-actor-mailbox loop
  then
  785 read-mailbox 783 read-mailbox > if
    785 read-mailbox 783 read-mailbox do 0 2000 i write-actor-mailbox loop
  then
  783 read-mailbox 784 write-mailbox
;
"""
    script = (
        definitions
        + script
        + """
740 read-mailbox 786 read-mailbox = if else
  update-workers
  740 read-mailbox 786 write-mailbox
then
"""
    )
direct["wf_Script"] = script
finish()
