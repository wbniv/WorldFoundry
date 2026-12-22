"""Run from repository root in a scratch directory with a copy of the built clock."""

from pathlib import Path
import argparse
import os
import subprocess
import json

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("scratch", type=Path)
mode = parser.add_mutually_exclusive_group()
mode.add_argument(
    "--switches",
    action="store_true",
    help="Fixed 100-house wide view with one changed field per entry",
)
mode.add_argument(
    "--native",
    action="store_true",
    help="Pair the Full sweep with the route 1 stress pose at Full",
)
mode.add_argument(
    "--mips",
    action="store_true",
    help="Compare the original scene with textured filtering off/on",
)
args = parser.parse_args()
if args.mips:
    args.switches = True
d = args.scratch.resolve()
level = "gnome_cuckoo_village"
original = (Path("wflevels") / level / (level + ".lev")).read_text()


def replace(old, new):
    global original
    assert original.count(old) == 1, old
    original = original.replace(old, new)


# The rotating sweep drives the same site count used by bb-site. Sample wall time once per tick.
replace(": bb-houses 146 bb-setting ;", ": bb-houses 780 read-mailbox ;")
replace(": bb-mode 132 bb-setting ;", ": bb-mode 1 ;")
replace(
    "bb-winter 710 bb-gate",
    r"""INDEXOF_WALL_SECOND read-mailbox 781 bb!\n781 bb@ 15 < if 0 else 781 bb@ 30 < if 25 else 781 bb@ 45 < if 50 else 100 then then then 780 bb!\n781 bb@ floor 782 bb@ = if else 781 bb@ floor 782 bb! 66 0 sys 72 0 sys 32 0 sys 781 bb@ 1 sys bb-houses 1 sys 10 0 sys then\n1 710 bb-gate""",
)
replace("bb-look-sod bb-s bb!", "43200 bb-s bb!")
replace("\\nbb-view\\n", "\\nbb-wide\\n")
assets = d / "assets"
assets.mkdir(exist_ok=True)
(assets / "wf_args.txt").write_text(
    Path("android/screensaver/src/clocks/assets/wf_args.txt").read_text()
    + "\n--frame-profile\n"
)
manifest = "title WF Clocks\nprompt Choose a clock\n"
variants = {
    "Reference": None,
    "NoBloom": ("Bloom", 1, 0, "1", "0"),
    "OneBlur": ("Bloom quality", 3, 1, "3", "1"),
    "NoSnow": ("Snowfall", 1, 0, "Light", "Off"),
    "NoIce": ("Icicles", 1, 0, "True", "False"),
    "NoMip": ("Mipmapping", 1, 0, "1", "0"),
    "NoRange": ("Cull distant lights", 1, 0, "1", "0"),
}
if args.mips:
    variants = {"Plain": None, "Linear": variants["NoMip"], "Mips": None}
    assert "MIPMAP_TEXTURES=" in (d / level / "textile.flags").read_text()
labels = variants if args.switches else ("Full", "Stress" if args.native else "Auto")
for label in labels:
    name = "beech_" + label.lower()
    target = d / "plain" if label == "Plain" else d / level
    s = original
    if args.switches or label == "Stress":
        s = s.replace(
            "781 bb@ 15 < if 0 else 781 bb@ 30 < if 25 else 781 bb@ 45 < if 50 else 100 then then then 780 bb!",
            "100 780 bb!",
        )
        assert "100 780 bb!" in s
    if args.switches and variants[label]:
        setting, default, value, before, after = variants[label]

        def field(number, text):
            return f'''"{setting}" }} {{ 'DATA' {number}l }} {{ 'STR' "{text}" '''

        assert s.count(field(default, before)) == 1
        s = s.replace(field(default, before), field(value, after))
    if label == "Stress":
        s = s.replace("\\nbb-wide\\n", "\\n128 755 bb! bb-route1\\n")
        assert "100 780 bb!" in s and "128 755 bb! bb-route1" in s
    if label == "Auto":
        s = s.replace(
            "\"Scene resolution\" } { 'DATA' 1l } { 'STR' \"Full\"",
            "\"Scene resolution\" } { 'DATA' 0l } { 'STR' \"Auto\"",
        )
        assert s != original
    (target / (level + ".lev")).write_text(s)
    subprocess.run(
        ["bash", "wftools/wf_blender/build_level_binary.sh", level],
        env=dict(
            os.environ,
            WF_ROTATION_TIMER="1",
            WF_LEVEL_DIR=str(target),
            WF_LEVEL_OUT_DIR=str(d),
        ),
        check=True,
    )
    dest = d / (name + "-standalone.iff")
    (d / (level + "-standalone.iff")).replace(dest)
    subprocess.run(["python3", "wflevels/" + level + "/about.py", dest], check=True)
    manifest += f"level {dest.name} | Under the Beech {label}\n"
    recipe = json.loads((d / "base.json").read_text())
    recipe["intent"]["extras"]["org.worldfoundry.screensaver.LEVEL"] = name
    recipe.update(
        apk=str(d / "profile.apk"),
        duration=60 if args.switches or label == "Stress" else 135,
        warmup=15,
    )
    (d / (label.lower() + ".json")).write_text(json.dumps(recipe))
(d / "clocks-menu.manifest").write_text(manifest)
subprocess.run(
    [
        "python3",
        "scripts/pack-clocks-bundle.py",
        "--manifest",
        d / "clocks-menu.manifest",
        "--output",
        assets / "cd.iff",
        "--no-link",
    ],
    check=True,
)
