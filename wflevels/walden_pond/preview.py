"""Run in Blender after generate.py, after all World Foundry exports."""

from math import cos, sin, tau
from pathlib import Path
import sys

import bpy

import shore_ice
import screensaver_drift


def surface(mat):
    # Exported prelit colours are display values. Evaluate the authored
    # image instead where the runtime uses a texture.
    graph = mat.node_tree
    base = graph.nodes["Principled BSDF"].inputs["Base Color"]
    paint = graph.nodes.new("ShaderNodeEmission")
    if base.links:
        graph.links.new(base.links[0].from_socket, paint.inputs["Color"])
    else:
        paint.inputs["Color"].default_value = [
            c**2.2 for c in base.default_value[:3]
        ] + [1]
    transparent = graph.nodes.new("ShaderNodeBsdfTransparent")
    blend = graph.nodes.new("ShaderNodeMixShader")
    graph.links.new(transparent.outputs[0], blend.inputs[1])
    graph.links.new(paint.outputs[0], blend.inputs[2])
    graph.links.new(blend.outputs[0], graph.nodes["Material Output"].inputs["Surface"])
    alpha = blend.inputs[0]
    alpha.default_value = mat.get("wf_opacity", 1)
    return alpha


def key_visible(obj, yes, frame):
    for name in ("hide_render", "hide_viewport"):
        setattr(obj, name, not yes)
        obj.keyframe_insert(data_path=name, frame=frame)


def preview(path):
    scene = bpy.context.scene
    objects = scene.objects
    lens = bpy.data.cameras.new("Mirror Cove")
    camera = bpy.data.objects.new("Fixed lens", lens)
    scene.collection.objects.link(camera)
    scene.camera = camera
    camera.location = objects["Camera"].location
    camera.rotation_euler = (
        (objects["LookAt"].location - camera.location)
        .to_track_quat("-Z", "Y")
        .to_euler()
    )
    # Runtime VIEW reports a fixed vertical field of 60 degrees at 16:9.
    lens.sensor_fit = "VERTICAL"
    lens.angle = tau / 6
    lens.clip_end = 300
    focal_length = lens.lens
    scene.render.resolution_x, scene.render.resolution_y = 960, 540
    scene.render.resolution_percentage = 100
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 6
    scene.cycles.transparent_max_bounces = 16
    scene.view_settings.view_transform = "Standard"
    scene.render.fps = 24
    scene.frame_end = 241

    # Summer at 10:08, no passing train. Keep only the authored low
    # reflections. A separate step below animates the Patches path.
    active = {
        1,
        700,
        702,
        752,
        771,
        774,
        775,
        788,
        799,
        1081,
        1083,
        1084,
        *range(1208, 1216),
        1132,
        *range(1108, 1116),
    }
    alphas = {}
    for obj in objects:
        if obj.type != "MESH":
            continue
        gate = obj.get("wf_Visibility Mailbox")
        hidden = gate not in active
        obj.hide_render = obj.hide_viewport = hidden
        if (
            hidden
            and not obj.name.startswith("Shelf")
            and obj.name not in ("IceDial", "LoonShadow")
        ):
            continue
        if obj.data.uv_layers:
            for loop in obj.data.uv_layers.active.data:
                loop.uv.y = 1 - loop.uv.y
        for mat in obj.data.materials:
            if mat not in alphas:
                alphas[mat] = surface(mat)
    start, end = shore_ice.dial_range()
    for frame in range(1, scene.frame_end + 1):
        t = (frame - 1) / scene.render.fps
        # Compress the first ten minutes into this ten-second preview.
        screensaver_drift.key_lens(lens, focal_length, 16 / 9, frame, 60 * t)
        ice = 0.5 - 0.5 * cos(tau * t / 10)
        mix = min(1, max(0, (ice - start) / (end - start)))
        mix = mix * mix * (3 - 2 * mix)
        for i in range(shore_ice.BANDS):
            key_visible(objects[f"Shelf{i}"], ice * shore_ice.BANDS >= i + 0.5, frame)
        key_visible(objects["LoonShadow"], mix == 1, frame)
        key_visible(objects["LoonWake"], mix < 1, frame)
        key_visible(objects["IceDial"], mix > 0, frame)
        for name, value in [
            ("Mirror", 1 - mix),
            ("IceDial", 0.76 * mix),
            ("Sheen", 0.85 * (1 - ice)),
        ]:
            alpha = alphas[objects[name].data.materials[0]]
            alpha.default_value = value
            alpha.keyframe_insert(data_path="default_value", frame=frame)
        for name, period in (("Minute", 3600), ("Hour", 43200)):
            obj = objects[name]
            obj.rotation_euler.y = tau * (36480 + t) / period
            obj.keyframe_insert(data_path="rotation_euler", frame=frame)
        body = objects["Pivot"]
        body.scale.z = 1 + 0.045 * sin(tau * t / 4.6)
        body.keyframe_insert(data_path="scale", frame=frame)
        turn = max(0, 1 - abs(t / 16 - 0.18) / 0.13)
        for name in ("LoonHead", "LoonEye"):
            obj = objects[name]
            obj.rotation_euler.z = -0.06 * tau * turn * turn * (3 - 2 * turn)
            obj.keyframe_insert(data_path="rotation_euler", frame=frame)
        key_visible(objects["LoonEye"], abs(t / 7.7 % 1 - 0.32) >= 0.012, frame)
    for frame in (1, 41, 61, 81, 121, 161, 181, 201, 241):
        amount = round(50 - 50 * cos(tau * (frame - 1) / 240))
        scene.timeline_markers.new(f"{amount}% ice", frame=frame)
    scene.frame_set(1)
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(path))


preview(Path(sys.argv[sys.argv.index("--") + 1]).resolve())
