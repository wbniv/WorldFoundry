"""Prepare the moving lap profiles or one paired comparison APK from the repo root.
Pass an empty scratch folder and a profiling-enabled WF Clocks base APK.
"""

import argparse
import os
from pathlib import Path
import shutil
import subprocess

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("work", type=Path)
parser.add_argument("apk", type=Path)
parser.add_argument("--night", action="store_true")
trial = parser.add_mutually_exclusive_group()
trial.add_argument("--oak", action="store_true", help="compare whole and split old oak with filtering on")
trial.add_argument("--banks", action="store_true", help="compare whole and split banks with filtering on")
trial.add_argument("--fixtures", action="store_true", help="compare per-draw fixture lists on a night lap")
trial.add_argument("--interpolated", action="store_true", help="compare specialized vertex lighting on a night lap")
trial.add_argument("--materials", action="store_true")
trial.add_argument(
    "--visibility",
    action="store_true",
    help="two night entries differing only in Skip unreachable lights",
)
trial.add_argument(
    "--wings",
    action="store_true",
    help="Opaque and translucent wings plus a daytime recording entry",
)
parser.add_argument("--skip", action="store_true", help="Test wing opacity with light skipping enabled")
parser.add_argument("--spill-loop", action="store_true", help="repeat 165–180 s and gate porch light power after ranking")
args = parser.parse_args()
if args.spill_loop and not (args.interpolated and args.night):
    parser.error("--spill-loop requires --interpolated --night")
if args.skip and not args.wings:
    parser.error("--skip requires --wings")
night = args.night
work, apk = args.work.resolve(), args.apk.resolve()
oas = Path("wfsource/source/oas").resolve()
src = Path("wflevels/faery_garden")
target = work / "level"
shutil.copytree(src, target, dirs_exist_ok=True)
lev = target / "faery_garden.lev"
s = lev.read_text()
setting = "Glass wings" if args.wings else "Skip unreachable lights"
if args.interpolated:
    setting = "Specialize vertex lighting"
split = args.banks or args.oak
if split:
    setting = "Split old oak" if args.oak else "Split riverbanks"
if args.fixtures:
    setting = "Filter lights per draw"
if args.materials:
    from materials_probe import make_pair

    s, oas = make_pair(target, s)


if args.wings:
    from wing_probe import make_wings

    assert night
    s, oas = make_wings(target, s)


def replace(before, after):
    global s
    assert s.count(before) == 1
    s = s.replace(before, after)


# Shift the real advancing clock to 10:04:26 or 22:04:26 on the first tick.
# The usual sky, actors, handoff, lamp selection, routing and easing still run.
# 682 = initial second of hour + 1, 683 = shifted time, 684 = log gate.
replace(
    "INDEXOF_WALL_SECOND mc@ mc-sc mc! INDEXOF_WALL_MINUTE mc@ mc-mi mc! INDEXOF_WALL_HOUR mc@ mc-hr mc!",
    "INDEXOF_WALL_MINUTE mc@ 60 * INDEXOF_WALL_SECOND mc@ + "
    "682 mc@ 0 = if dup 1 + 682 mc! then "
    "682 mc@ 1 - - dup 0 < if 3600 + then 266 + dup 683 mc! "
    f"dup 60 / floor mc-mi mc! mc-mi mc@ 60 * - mc-sc mc! {22 if night else 10} mc-hr mc!",
)
# Log shifted seconds and actual route phase once per second for verification.
replace(
    "mc-spill ;\\nmc-tick",
    "mc-spill 683 mc@ floor 684 mc@ = if else 683 mc@ floor 684 mc! "
    "76 0 sys 65 0 sys 80 0 sys 32 0 sys 683 mc@ 1 sys mc-gg mc@ 1 sys "
    "mc-uu mc@ 1 sys 200 mc@ 1 sys 201 mc@ 1 sys 202 mc@ 1 sys 10 0 sys then ;\\nmc-tick",
)
if night:
    # Verify the phase and all twelve visible cottage window gates on the device.
    probes = " ".join(f"{430 + i} mc@ +" for i in range(16))
    replace(
        "202 mc@ 1 sys 10 0 sys",
        f"202 mc@ 1 sys mc-hr mc@ 1 sys 0 {probes} 1 sys 10 0 sys",
    )
if args.materials:
    # Start after 30 s. Allow three seconds on each side of the switch.
    assert night
    replace(
        "266 + dup 683 mc!",
        "dup 325 >= if 1 else 0 then dup 685 mc! 298 * - 286 + dup 683 mc!",
    )
    replace("1 sys 10 0 sys then ;", "1 sys 686 mc@ 1 sys 10 0 sys then ;")
if args.wings:
    replace("1 sys 10 0 sys then ;", "1 sys 686 mc@ 1 sys 10 0 sys then ;")
paired_lighting = args.visibility or args.interpolated or args.fixtures or split
if paired_lighting:
    import json

    assert night
    catalog = json.loads(
        subprocess.check_output(
            ["wftools/wf_attr_edit/target/release/catalog", oas / "faerysettings.oad"]
        )
    )
    index = next(
        f["index"] for f in catalog["fields"] if f["key"] == setting
    )
    actor = json.loads((target / "actor-map.json").read_text())["indices"][
        "FaerySettings"
    ]
    replace(
        "1 sys 10 0 sys then ;",
        f"1 sys {actor} {index} property@ if else drop -1 then 1 sys 10 0 sys then ;",
    )

assert '"Cottage Walk"' in s and "\"Show framerate\" } { 'DATA' 1l" in s
run = subprocess.run
manifest = work / "levels.manifest"
entries = ["title WF Clocks", "prompt Choose a clock"]
names = (
    ("fg_off", "fg_on", "fg_demo")
    if args.wings
    else ("fg_off", "fg_on")
    if paired_lighting
    else ("fg_lap",)
)
# Reproduce the earlier controls even after the shipped default changes.
light_off = "\"Skip unreachable lights\" } { 'DATA' 0l } { 'STR' \"0\" }"
light_on = light_off.replace("0l", "1l").replace('"0"', '"1"')
# Keep historical trials on the general shader. The shader pair starts disabled.
specialized = light_on.replace("Skip unreachable lights", "Specialize vertex lighting")
if split:
    if args.oak:
        assert light_off.replace("Skip unreachable lights", "Split riverbanks") in s
    replace(light_off.replace("Skip unreachable lights", "Filter lights per draw"),
            light_on.replace("Skip unreachable lights", "Filter lights per draw"))
    filter_index = next(f["index"] for f in catalog["fields"] if f["key"] == "Filter lights per draw")
    replace("drop -1 then 1 sys 10 0 sys then ;",
            f"drop -1 then 1 sys {actor} {filter_index} property@ if else drop -1 then 1 sys 10 0 sys then ;")
if args.fixtures or split:
    assert specialized in s
else:
    replace(specialized, light_off.replace("Skip unreachable lights", "Specialize vertex lighting"))
if args.skip or args.interpolated or args.fixtures or split:
    assert light_on in s
elif (args.wings or args.visibility) and light_on in s:
    replace(light_on, light_off)
for name in names:
    if name == "fg_demo":
        replace("266 + dup 683 mc!", "16 mc-mod 404 + dup 683 mc!")
        replace("22 mc-hr mc!", "9 mc-hr mc!")
    if name == "fg_on":
        replace(
            light_off.replace("Skip unreachable lights", setting),
            light_on.replace("Skip unreachable lights", setting),
        )
        if args.spill_loop:
            # Repeat the 15-second moving shot in ABBA order. Keep the normal
            # live Cottage spill setting, ranking and fades active on all passes.
            replace(
                "266 + dup 683 mc!",
                "dup 15 / floor dup 685 mc! 4 mc-mod dup 0 = swap 3 = + if 1 else 0 then 686 mc! "
                "15 mc-mod 481 + dup 683 mc!",
            )
            replace("mc-spill 683 mc@", "0 687 mc! mc-spill 683 mc@")
            replace(
                "i 260 + mc@ 430 + mc@ * mc-night-factor *",
                "i 260 + mc@ 430 + mc@ * mc-night-factor * 686 mc@ * "
                "dup 687 mc@ + 687 mc!",
            )
            replace(
                "drop -1 then 1 sys 10 0 sys then ;",
                "drop -1 then 1 sys 685 mc@ 1 sys 686 mc@ 1 sys 687 mc@ 1 sys "
                "536 mc@ 1 sys 10 0 sys then ;",
            )
    lev.write_text(s)
    run(
        ["bash", "wftools/wf_blender/build_level_binary.sh", "faery_garden"],
        env=dict(
            os.environ,
            WF_OAD_DIR=str(oas),
            WF_LEVEL_DIR=str(target),
            WF_LEVEL_OUT_DIR=str(work),
            WF_ROTATION_TIMER="1",
        ),
        check=True,
    )
    level = work / (name + "-standalone.iff")
    (work / "faery_garden-standalone.iff").replace(level)
    run(["python3", src / "about.py", level], check=True)
    title = "Garden" if name == "fg_lap" else "Garden " + name[3:]
    entries.append(f"level {level.name} | {title}")
manifest.write_text("\n".join(entries) + "\n")
bundle = work / "cd.iff"
run(
    [
        "python3",
        "scripts/pack-clocks-bundle.py",
        "--manifest",
        manifest,
        "--output",
        bundle,
        "--no-link",
    ],
    check=True,
)
profiles = (
    ("frame",)
    if args.materials
    else ("pacing",)
    if paired_lighting or args.wings
    else ("pacing", "render")
)
for profile in profiles:
    profile_args = work / (profile + ".txt")
    # Identical sizes leave the target unchanged and provide periodic clock anchors.
    profile_args.write_text(
        "--vram-slot-width=2048\n--vram-slot-height=1024\n--"
        + profile
        + "-profile\n--scene-size=800x450,800x450\n"
    )
    run(
        [
            "python3",
            "scripts/swap-apk-assets.py",
            "--apk",
            apk,
            "--file",
            f"assets/cd.iff={bundle}",
            "--file",
            f"assets/levels.manifest={manifest}",
            "--file",
            f"assets/wf_args.txt={profile_args}",
            "--out",
            work / (profile + ".apk"),
        ],
        check=True,
    )
