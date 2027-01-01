"""Save a level's scene as a .blend for a person to open (`task blend`, scripts/blend.py).

Every level script ends in export_level.export_scene_to_lev, which calls save_if_asked() first. It
does nothing unless WF_SCENE_FILE names a file; then it saves the scene there, writes what the scene
was made from beside it, and ends Blender, so no level file is exported. A script that alters its
scene for the export calls save_if_asked() itself, before that change.

The saved scene stands on its own: its pictures are packed, its field definitions (.oad) are found
from the file's own folder, and it opens in colour on the level's first shot. The file must stay in
build-docker/blend/ for the field definitions to be found.
"""
import json
import math
import os
import re
import sys

import bpy

SAVED = 86          # Blender's exit status after a save; scripts/blend.py expects the script to stop here
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.realpath(__file__)), "..", ".."))
SCHEMA = "wf_schema_path"
_read = set()


def _watch(event, args):
    if event == "open" and isinstance(args[0], (str, bytes)) and isinstance(args[1], (str, type(None))) \
            and not set(args[1] or "r") & set("wax+"):
        _read.add(os.path.abspath(os.fsdecode(args[0])))


if os.environ.get("WF_SCENE_FILE"):
    sys.addaudithook(_watch)


def _kind(obj):
    return os.path.splitext(os.path.basename(str(obj.get(SCHEMA, ""))))[0].lower()


def _localise_schema_paths(objects):
    """Name each object's field definitions relative to the saved file, not to the build container."""
    found = set()
    for obj in objects:
        raw = obj.get(SCHEMA)
        if not raw:
            continue
        path = os.path.abspath(bpy.path.abspath(raw))
        if not path.startswith(ROOT + os.sep) or not os.path.isfile(path):
            raise RuntimeError(f"{obj.name}: its field definitions are not in this checkout: {raw}")
        found.add(path)
        obj[SCHEMA] = "//../../" + os.path.relpath(path, ROOT).replace(os.sep, "/")
    return found


def _pack_pictures():
    found = set()
    for image in bpy.data.images:
        if image.source != 'FILE' or not image.filepath:
            continue
        found.add(os.path.abspath(bpy.path.abspath(image.filepath)))
        if not image.packed_file:
            image.pack()
    return found


def _first_shot(objects):
    """(eye, target, vertical field of view in degrees or None) of the level's opening shot, or None."""
    shots = [o for o in objects if _kind(o) == "camshot"] or [o for o in objects if _kind(o) == "camera"]
    if not shots:
        return None
    shot = shots[0]
    names = [shot.get("wf_Target"), shot.get("wf_Track Object"), shot.get("wf_Follow")]
    target = next((bpy.data.objects[n] for n in names if n and n in bpy.data.objects and n != shot.name), None)
    target = target or next((o for o in objects if _kind(o) == "target"), None)
    if target is None:
        return None
    fov = shot.get("wf_FOV")
    return shot.matrix_world.translation, target.matrix_world.translation, float(fov) if fov else None


def _set_view(objects):
    bpy.context.view_layer.update()
    shot = _first_shot(objects)
    camera = bpy.context.scene.camera
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type != 'VIEW_3D':
                continue
            space = area.spaces.active
            space.shading.type = 'MATERIAL'
            space.clip_end = max(space.clip_end, 5000.0)
            view = space.region_3d
            if camera:                # the script's own preview camera, which may move
                view.view_perspective = 'CAMERA'
            elif shot and (shot[0] - shot[1]).length > 1e-3:
                eye, target, fov = shot
                away = eye - target
                view.view_perspective = 'PERSP'
                view.view_rotation = away.to_track_quat('Z', 'Y')
                view.view_location = target
                view.view_distance = away.length
                if fov and 1 < fov < 170:
                    # The viewport's lens is measured against a sensor twice a camera's 36 mm.
                    across = 2 * math.atan(math.tan(math.radians(fov) / 2) * 16 / 9)
                    space.lens = min(250, max(1, 36 / math.tan(across / 2)))


def _sources():
    """Files of this checkout that the running scripts loaded."""
    modules = {getattr(m, "__file__", None) for m in list(sys.modules.values())}
    scripts = {sys.argv[i + 1] for i, a in enumerate(sys.argv[:-1]) if a in ("--python", "-P")}
    return {os.path.abspath(p) for p in modules | scripts if p} | _read


def save_if_asked(context=None, style=None):
    """Save the scene and end Blender when WF_SCENE_FILE is set; otherwise return at once."""
    path = os.environ.get("WF_SCENE_FILE")
    if not path:
        return
    if style is None:
        from .export_level import style_level_volumes as style
    context = context or bpy.context
    objects = list(context.scene.objects)
    used = _sources()
    used |= _pack_pictures()
    used |= _localise_schema_paths(objects)
    style(objects)
    for obj in objects:
        if obj.type == 'MESH' and _kind(obj) == 'room':
            obj.hide_set(True)      # the size of the whole level: it would cover everything
    _set_view(objects)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=path, compress=True, relative_remap=False)
    inside = sorted(os.path.relpath(p, ROOT) for p in used
                    if p.startswith(ROOT + os.sep) and not re.search(r"(\.pyc|\.so|\.blend1)$", p))
    with open(path + ".json", "w") as f:
        json.dump(inside, f)
    print(f"[scene] saved {path}", flush=True)
    sys.stdout.flush()
    sys.stderr.flush()
    os._exit(SAVED)
