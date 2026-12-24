"""Run in Blender after generate.py, after all World Foundry exports."""

import json
from math import cos, sin, tau
from pathlib import Path
import sys

import bpy

from wf_blender.pose_chunk import joint_order
import wildlife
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


def key_pose(rig, angles, frame):
    order = joint_order(rig)
    assert len(angles) == len(order) * 3
    for i, bone in enumerate(order):
        joint = rig.pose.bones[bone.name]
        joint.rotation_mode = "XYZ"
        joint.rotation_euler = [tau * t for t in angles[3 * i : 3 * i + 3]]
        joint.keyframe_insert(data_path="rotation_euler", frame=frame)


def key_season(scene, frames, alphas):
    names = set().union(*frames)
    previous = {}
    for frame, sample in enumerate(frames, 1):
        for name in names:
            body = scene.objects[name]
            if frame == 1 or (name in previous) != (name in sample):
                key_visible(body, name in sample, frame)
            if name not in sample:
                continue
            state = sample[name]
            rig = scene.objects.get(name + "Rig")
            for obj in (body, rig) if rig else (body,):
                obj.location = state["position"]
                obj.rotation_euler = [tau * t for t in state["rotation"]]
                obj.keyframe_insert(data_path="location", frame=frame)
                obj.keyframe_insert(data_path="rotation_euler", frame=frame)
            if rig:
                key_pose(rig, state["angles"], frame)
            if name == "FishRings":
                body.scale = (state["scale"], 1, state["scale"])
                body.keyframe_insert(data_path="scale", frame=frame)
            if name.startswith("Blink") or name == "FishRings":
                alpha = alphas[body.data.materials[0]]
                alpha.default_value = state["opacity"]
                alpha.keyframe_insert(data_path="default_value", frame=frame)
        previous = sample


def key_visitors(scene, samples):
    """Use the exported POSE channels, including exactly the runtime joint order."""
    objects = scene.objects
    visitors = [name for name, _ in wildlife.CAST] + ["DoeShadow"]
    scene.frame_end = len(samples)
    for frame, sample in enumerate(samples, 1):
        for name in visitors:
            visible = sample and (
                sample["name"] == name
                or (name == "DoeShadow" and sample["shadow"] is not None)
            )
            key_visible(objects[name], bool(visible), frame)
        if not sample:
            continue
        name = sample["name"]
        if frame == 1 or not samples[frame - 2]:
            scene.timeline_markers.new(name, frame=frame)
        rig = objects[name + "Rig"]
        for obj in (objects[name], rig):
            obj.location = sample["position"]
            obj.rotation_euler = (0, *(tau * t for t in sample["rotation"]))
            obj.keyframe_insert(data_path="location", frame=frame)
            obj.keyframe_insert(data_path="rotation_euler", frame=frame)
        key_pose(rig, sample["angles"], frame)
        if sample["shadow"]:
            shadow = objects["DoeShadow"]
            shadow.location = sample["shadow"]
            shadow.keyframe_insert(data_path="location", frame=frame)


def preview(path, samples=None):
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
    season = samples.get("season") if isinstance(samples, dict) else None
    if season:
        index = ("spring", "summer", "autumn", "winter").index(season)
        active.remove(771)
        active.add(770 + index)
        for base in (1100, 1200):
            active.difference_update(range(base + 8, base + 16))
            active.update(range(base + 8 * index, base + 8 * index + 8))
        if season == "winter":
            active.difference_update({774, 775, 788, 1081, 1083})
        active.update(set().union(*samples["frames"]))
        scene.frame_end = len(samples["frames"])
    elif samples:
        active.update(range(wildlife.GATE, wildlife.GATE + len(wildlife.CAST)))
        scene.frame_end = len(samples)
    alphas = {}
    for obj in objects:
        if obj.type != "MESH":
            continue
        gate = obj.get("wf_Visibility Mailbox")
        hidden = gate not in active and obj.name not in active
        if season and obj.name.startswith("Blink") and not hidden:
            obj.data.materials[0] = obj.data.materials[0].copy()
        obj.hide_render = obj.hide_viewport = hidden
        if (
            hidden
            and not obj.name.startswith("Shelf")
            and obj.name not in ("IceDial", "LoonShadow", "Mirror", "Sheen")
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
        ice = int(season == "winter") if samples else 0.5 - 0.5 * cos(tau * t / 10)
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
    if season:
        key_season(scene, samples["frames"], alphas)
    elif samples:
        key_visitors(scene, samples)
    for frame in () if samples else (1, 41, 61, 81, 121, 161, 181, 201, 241):
        amount = round(50 - 50 * cos(tau * (frame - 1) / 240))
        scene.timeline_markers.new(f"{amount}% ice", frame=frame)
    scene.frame_set(1)
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(path))


args = sys.argv[sys.argv.index("--") + 1 :]
preview(
    Path(args[0]).resolve(),
    json.loads(Path(args[1]).read_text()) if len(args) > 1 else None,
)
