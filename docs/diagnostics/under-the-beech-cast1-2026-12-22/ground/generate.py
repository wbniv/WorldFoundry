"""Private Beech ground trial. Run through build.sh from the repository root."""

import json
import os
import runpy
import subprocess
import sys
from pathlib import Path

import bpy

root = Path.cwd()
src = root / "wflevels/gnome_cuckoo_village"
sys.path.insert(0, str(src))
import beech_scene as scene  # noqa: E402
import winter_ground  # noqa: E402

out = scene.OUT.parent
shared = os.environ.get("WF_GROUND_SHARED_PIVOT") == "1"
assert out == root / "build-docker" / (
    "beech-ground-common" if shared else "beech-ground"
)
finish = scene.finish
schema = out / "oas/beechsettings.oad"
catalog = json.loads(
    subprocess.check_output(
        [root / "wftools/wf_attr_edit/target/release/catalog", schema]
    )
)
setting = next(f["index"] for f in catalog["fields"] if f["key"] == "Ground layout")


def export():
    original = bpy.data.objects["Block415"]
    boxes = winter_ground.separate(original, 794)
    for k, n in enumerate((4, 8), 1):
        winter_ground.tiles(
            original,
            boxes,
            790 + k,
            [-300 + i * 600 / n for i in range(n + 1)],
            [-200 + i * 400 / n for i in range(n + 1)],
            shared=shared,
        )
    winter_ground.tiles(original, boxes, 793, shared=shared)
    holder = bpy.data.objects["BeechSettings"]
    holder["wf_schema_path"] = str(schema)
    holder["wf_Ground layout"] = "Cycle"
    holder["wf_Skip unreachable lights"] = 1
    holder["wf_Maximum surface height"] = 1080
    holder["wf_Show framerate"] = 1
    holder["wf_Camera"] = "Journey"
    script = scene.direct["wf_Script"]
    for old, new in [
        (": bb-houses 146 bb-setting ;", ": bb-houses 100 ;"),
        (": bb-mode 132 bb-setting ;", ": bb-mode 1 ;"),
        ("bb-winter 710 bb-gate", "1 710 bb-gate"),
        ("bb-look-sod bb-s bb!", "43200 bb-s bb!"),
        ("\nbb-view\n", "\nbb-wide\n"),
    ]:
        assert script.count(old) == 1, old
        script = script.replace(old, new)
    scene.direct["wf_Script"] = (
        script
        + f"""
{setting} bb-setting 788 bb!
788 bb@ 4 = if bb-seconds 15 / floor 788 bb! then
788 bb@ 0 = 790 bb-gate
788 bb@ 1 = 791 bb-gate
788 bb@ 2 = 792 bb-gate
788 bb@ 3 = 793 bb-gate
788 bb@ 794 bb-gate
71 0 sys 84 0 sys 32 0 sys 788 bb@ 1 sys bb-houses 1 sys 10 0 sys"""
    )
    bpy.context.view_layer.update()
    finish()
    recipe = dict(
        app="clocks",
        workflow="profile",
        apk=str(out / "profile.apk"),
        runs=1,
        duration=195,
        warmup=15,
        intent={"extras": {"org.worldfoundry.screensaver.LEVEL": "beech_ground"}},
    )
    (out / "ground.json").write_text(json.dumps(recipe))


scene.finish = export
os.environ["WF_BEECH_GROUND_TRIAL"] = "1"
runpy.run_path(str(src / "generate.py"), run_name="__main__")
