"""Standalone stage. Reuse the Crabs model factory and pose exporter, never the shore."""
import sys
from pathlib import Path
import bpy

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parent / "crabs"))
from generate import Mesh, actor, bind, crab, export_scene_to_lev, place, wf_blender

cast = ("Red", "Spider", "Fiddler", "Ghost", "Decorator", "Female", "Blue", "Bubbler")


def singer(kind, size, *, mesh_factory=Mesh):
    m = crab(kind, size, mesh_factory=mesh_factory)
    # The first four rings are a baked patch of ground under the land animals.
    if kind != "Blue":
        m.faces = [face for face in m.faces if min(face) >= 64]
    # Grow each eye about the eyeball centre, leaving the stalk rooted in the shell.
    for i, (point, joint) in enumerate(zip(m.points, m.weights)):
        if joint.endswith("eye"):
            x, y, z = m.joints[joint][0]
            center = (x, y-.105*size, z+(.31 if kind=="Ghost" else .18)*size)
            if point[2] > center[2]-.11*size:
                factor = 1.42 if kind in ("Fiddler","Female") else 1.75
                m.points[i] = tuple(c+(v-c)*factor for c,v in zip(center,point))
    return m


def pose(kind, bones):
    lines = [": pose-"+kind]
    for i,name in enumerate(bones):
        side = -1 if name.startswith("l") else 1
        part = name[1:]
        axis = 0
        if part == "arm":
            lift = .14 if name=="rarm" and kind=="Fiddler" else .072
            expr = f"lift {lift} * .021 + sway .012 * + -1 *"
        elif part == "fore":
            axis,expr = 2,f"lift .035 * .042 + {side} *"
        elif part == "finger":
            axis,expr = 2,f"lift .079 * .018 + {-side} *"
        elif part == "eye":
            expr = "sway .016 * .015 -"
        elif part == "paddle":
            expr = "phase 2 * sin-rev .11 *"
        elif part and part[0].isdigit():
            axis = 0 if part.endswith("shin") else 2
            expr = f"phase {int(part[0])*.13} + sin-rev {side*.028} *"
        else:
            continue
        lines.append(f"{expr} {710+3*i+axis} !c")
    if kind=="Decorator":
        lines.append("phase 791 !c .75 792 !c")
    return "\n".join(lines)+" ;\n"


def build(out):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    wf_blender.register()
    actor("Level","levelobj")
    actor("Room","room",bounds=(-60,-60,-30,60,60,40))
    director = actor("Director","director")
    actor("Player","player",pos=(0,17,0))
    eye = (0,-8.25,0)
    actor("Camera","camera",pos=eye,Mobility="Camera",**{"Moves Between Rooms":"True","FoggingStartDistance":900.,"FoggingCompleteDistance":1000.})
    actor("LookAt","target")
    actor("cs_wide","camshot",pos=eye,Follow="LookAt",Target="LookAt",Rotation="Fixed",
          Hither=.25,Yon=200.,FOV=30.,**{"Track Object":"LookAt","Position X":"Absolute",
          "Position Y":"Absolute","Position Z":"Absolute","Pan Time In Seconds":0.})
    actor("Ambient","light",lightType="Ambient",lightRed=1.,lightGreen=1.,lightBlue=1.)
    actor("Background","matte",**{"Matte Type":"Color","Background Color":0})
    script = (here/"choir.fth").read_text()
    cues = []
    for i,kind in enumerate(cast):
        # Only Blue has extra paddle channels, so clear scratch at its two boundaries.
        if kind in ("Blue","Bubbler"):
            cues.append("710 begin 0 over !c 1 + dup 797 >= until drop")
        cues.append(f"{i} band")
        for j,side in enumerate((0,-1,1)):
            size = (.48 if j else 1.16 if i%2 else .97)*(.55 if kind=="Spider" else 1)
            m = singer(kind,size)
            k = i*3+j
            obj = place(kind+str(j),m,**{"Mesh Name":kind.lower()+("small" if j else "")+".iff",
                                        "Visibility Mailbox":240+k})
            bones = bind(obj,m)
            if j==0:
                script += pose(kind,bones)
            count = 10+3*len(bones)+2*(kind=="Decorator")
            cues.append(f"{side} {k} {10+k} stage {240+k} @c if pose-{kind} 700 {count} 8 {10+k} deform-block {800+k} !c then")
    bpy.context.view_layer.update()
    names = [o.name for o in bpy.context.scene.objects if o.get("wf_schema_path")]
    assert names[2]=="Director" and names[9:]==[k+str(j) for k in cast for j in range(3)]
    script += ": sing\nsetup\n"+"\n".join(cues)+" ;\nsing\n"
    director["wf_Script"] = script
    (out/"director.fth").write_text(script)
    ok,msg = export_scene_to_lev(bpy.context,str(out/"crab_choir.lev"))
    if not ok:
        raise RuntimeError(msg)


if __name__ == "__main__":
    build(Path(sys.argv[-1]))
