"""Run under Blender. Each study gets a clean scene and an isolated output."""

import importlib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy
import scene

bpy.ops.wm.read_factory_settings(use_empty=True)
scene.wf_blender.register()
out = Path(sys.argv[sys.argv.index("--") + 1])
script = importlib.import_module(out.name).build()
scene.finish(out / (out.name + ".lev"), script)
