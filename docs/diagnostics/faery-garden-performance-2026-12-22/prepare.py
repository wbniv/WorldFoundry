"""Build controlled Færy Garden profiles from the exported level in a scratch directory."""

import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

d = Path(sys.argv[1]).resolve()
d.mkdir(exist_ok=True)
level = "faery_garden"
src = Path("wflevels") / level
settings = json.loads(
    Path("android/screensaver/src/clocks/assets/faery-garden-settings.json").read_text()
)["objects"][0]
fields = {s["key"]: s for s in settings["settings"]}
plants = (
    "Hour blooms",
    "Bellflowers",
    "Bank trios",
    "Water lilies",
    "Oak clusters",
    "River bellflowers",
)


def replace(s, old, new):
    assert s.count(old) == 1, old
    return s.replace(old, new)


def sample(s, name, mask):
    field = fields[name]
    read = f"{settings['owner']} {field['id']} property@ if else drop {field['value']} then"
    return replace(s, read, read + " " + mask + " *")


def build(label):
    target = d / label
    shutil.copytree(src, target, dirs_exist_ok=True)
    lev = target / (level + ".lev")
    s = lev.read_text()

    def field(name, old, before, new, after):
        def value(n, text):
            return f'''"{name}" }} {{ 'DATA' {n}l }} {{ 'STR' "{text}"'''

        return replace(s, value(old, before), value(new, after))

    for unit, number in [("HOUR", 10), ("MINUTE", 8), ("SECOND", 33)]:
        s = replace(s, "INDEXOF_WALL_" + unit + " mc@", str(number))
    s = field("Camera motion", 2, "Cottage Walk", 1, "Still")
    s = field("Scene resolution", 0, "Auto", 3, "Third")
    if label != "fixed":
        # Use the device second only to select a phase. The garden itself stays still.
        phase = (
            "INDEXOF_WALL_SECOND mc@ 682 mc! 682 mc@ 15 / floor 683 mc! "
            "682 mc@ floor 684 mc@ = if else 682 mc@ floor 684 mc! "
            "70 0 sys 71 0 sys 32 0 sys 682 mc@ 1 sys 683 mc@ 1 sys 10 0 sys then "
        )
        s = replace(s, ": mc-tick", ": mc-tick " + phase)
    if label == "groups":
        for name in plants:
            s = sample(s, name, "683 mc@ 1 = 683 mc@ 2 = + if 0 else 1 then")
        s = sample(s, "Residents", "683 mc@ 2 < if 1 else 0 then")
    elif label == "beds":
        for group, names in enumerate(
            [("Bank trios",), ("Oak clusters",), ("Houses",)], 1
        ):
            for name in names:
                s = sample(s, name, f"683 mc@ {group} = if 0 else 1 then")
    elif label == "batch":
        import batch

        for name in ("Hour blooms", "Bank trios", "Water lilies", "Oak clusters"):
            s = sample(s, name, "683 mc@ 2 < if 1 else 0 then")
        s = batch.trial(d, target, s)
    elif label != "fixed":
        raise ValueError(label)
    lev.write_text(s)
    subprocess.run(
        ["bash", "wftools/wf_blender/build_level_binary.sh", level],
        env=dict(
            os.environ,
            WF_OAD_DIR=str(
                d / "oas" if label == "batch" else Path("wfsource/source/oas").resolve()
            ),
            WF_LEVEL_DIR=str(target),
            WF_LEVEL_OUT_DIR=str(d),
            WF_ROTATION_TIMER="1",
        ),
        check=True,
    )
    dest = d / ("fg_" + label + "-standalone.iff")
    (d / (level + "-standalone.iff")).replace(dest)
    subprocess.run(["python3", src / "about.py", dest], check=True)


for label in sys.argv[2:]:
    build(label)
