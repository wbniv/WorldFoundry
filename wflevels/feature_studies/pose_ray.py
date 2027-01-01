"""Use the regression fixture's actual mesh, weights, shape keys and skeleton."""

import sys
import bpy
from scene import start, ROOT

sys.path.insert(0, str(ROOT / "tests/fixtures/pose_ray"))
from generate import seabed, ray_mesh, rig, joint_order


def build():
    start(
        eye=(1.6, -3.2, 2.86),
        target=(0, 0.42, 0),
        ambient=(1, 1, 1),
        sun=None,
        sky=0x051934,
    )
    bpy.data.objects["Main"]["wf_FOV"] = 30.0
    seabed()
    ray = ray_mesh()
    arm = rig(ray)
    bpy.context.view_layer.update()
    channels = ["wave .45 * .5 + 1 alternate - *"] + ["0"] * 5 + ["1"] * 4
    for bone in joint_order(arm):
        turn = "0"
        if bone.parent:
            turn = (
                "phase .14 - sin-rev .063 *"
                if bone.name.endswith("tip")
                else "wave .072 *"
            )
            if bone.name.startswith("right"):
                turn += " negate"
            turn += " enabled *"
        channels.extend(["0", turn, "0"])
    channels.extend(["phase", "1 alternate -"])
    return (
        "\n".join(f"{v} {730 + i} write-mailbox" for i, v in enumerate(channels))
        + f"\n730 {len(channels)} 8 {{Ray}} deform-block drop"
    )
