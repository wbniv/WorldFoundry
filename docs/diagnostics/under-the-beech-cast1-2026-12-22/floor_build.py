"""Assemble live floor probes from the same 15-actor export in a private bundle."""

import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "wflevels/beech_bench"))
from build import HERE, LEVEL, TOOLS, descriptor, run  # noqa: E402

OUT = ROOT / "build-docker/beech-floor"
COMPARISON = """    PROPERTY_SHEET_HEADER(Profiling,1)
    TYPEENTRYINT32(Light comparison,,0,1,0,"",SHOW_AS_CHECKBOX|SHOW_AS_LIVE,"Alternate GL light visibility every 15 seconds")
    PROPERTY_SHEET_FOOTER
"""
EXTRA = """    PROPERTY_SHEET_HEADER(Floor profiling,1)
    TYPEENTRYINT32(GPU workload,,0,10,0,"Normal|No local|No vertex|Unlit|No texture|No blend|Minimal|Depth only|Discard|Overdraw|Cycle",SHOW_AS_RADIOBUTTONS|SHOW_AS_LIVE,"Scene shading and coverage probes")
    TYPEENTRYINT32(Floor test,,0,6,0,"Full|Short|Lamps off|Receive off|Surface cycle|Shader cycle|Empty and floor",SHOW_AS_RADIOBUTTONS|SHOW_AS_LIVE,"Compare the same plane at native resolution")
    PROPERTY_SHEET_FOOTER
"""
# All entries support the same live controls. The differing launch presets
# let the coordinator sample without opening the settings UI during playback.
PRESETS = {
    "floor": (5, 10, 1, 0, 225),
    "surface": (4, 0, 1, 0, 135),
    "resolve": (6, 0, 0, 0, 75),
    "raw": (6, 0, 0, 5, 75),
}


def director(ids, index):
    # Match the existing GPU cycle's two Normal intervals, hiding the plane
    # on the first (seconds 0..9 of 100) and showing it on the second.
    return f"""
: setting {index["BeechSettings"]} swap property@ if else drop 0 then ;
: sec INDEXOF_WALL_SECOND read-mailbox floor ;
: phase sec 15 / floor ;
: shader-step INDEXOF_WALL_MINUTE read-mailbox floor 60 * sec +
  dup 100 / floor 100 * - 10 / floor ;
: lamp-scale 780 read-mailbox 2 = if 0 else 1 then ;
: choose
  {ids["Floor test"]} setting 780 write-mailbox
  780 read-mailbox 4 = if phase 780 write-mailbox then
  780 read-mailbox 5 = if
    {ids["GPU workload"]} setting 10 = if
      shader-step 0 = if 0 742 write-mailbox then
    then
  then
  780 read-mailbox 6 = if
    phase 0 = phase 2 = + if 0 742 write-mailbox then
  then
;
{index["cs_main"]} INDEXOF_CAMSHOT write-mailbox
{ids["Floor"]} setting 742 write-mailbox
{ids["Gnomes"]} setting 740 write-mailbox
{ids["Sky"]} setting 741 write-mailbox
choose
780 read-mailbox 1 = if -202.5 else 0 then INDEXOF_Y_POS {index["Ground"]} write-actor-mailbox
780 read-mailbox 3 = if 0 else 1 then INDEXOF_RECEIVE_LOCAL_LIGHT {index["Ground"]} write-actor-mailbox
lamp-scale INDEXOF_POINT_POWER_SCALE {index["WickLight"]} write-actor-mailbox
lamp-scale INDEXOF_POINT_POWER_SCALE {index["TrailLight"]} write-actor-mailbox
sec 782 read-mailbox = if else
  sec 782 write-mailbox
  66 0 sys 70 0 sys 32 0 sys INDEXOF_WALL_SECOND read-mailbox 1 sys
  780 read-mailbox 6 = if 742 read-mailbox else 780 read-mailbox then 1 sys 10 0 sys
then
"""


def build(out=OUT, manifest=None):
    testing = manifest is not None
    target = out / LEVEL
    schema = out / "floor-oas"
    target.mkdir(exist_ok=True, parents=True)
    descriptor(
        schema, False, profiling=COMPARISON if testing else EXTRA, extend_views=True
    )
    env = dict(
        WF_OAD_DIR=str(schema), WF_LEVEL_DIR=str(target), WF_LEVEL_OUT_DIR=str(out)
    )
    run(
        "blender",
        "--background",
        "--python-exit-code",
        "1",
        "--python",
        HERE / "generate.py",
        WF_BENCH_CYCLE="0",
        WF_BENCH_CROWD="0",
        WF_BENCH_SWEEP="0",
        **env,
    )
    import subprocess

    fields = json.loads(
        subprocess.check_output(
            [
                TOOLS / "wf_attr_edit/target/release/catalog",
                schema / "beechsettings.oad",
            ]
        )
    )["fields"]
    ids = {f["key"]: f["index"] for f in fields if f["width"]}
    path = target / f"{LEVEL}.lev"
    source = path.read_text()
    index = {s.split('"')[1]: i for i, s in enumerate(source.split("{ 'OBJ'")[1:], 1)}
    assert len(index) == 15
    if not testing:
        script = director(ids, index)
        (out / "floor.fth").write_text(script)
        source, count = re.subn(
            r'''("Script" } { 'STR' )"[^"]*property@[^"]*"''',
            lambda m: m[1] + json.dumps(script),
            source,
        )
        assert count == 1
    presets = PRESETS
    if testing:
        presets = {"plane": (0, 0, 1, 0, 135), "planebase": (0, 0, 1, 0, 35)}
    else:
        manifest = "title WF Clocks\nprompt Choose a clock\n"
    for label, (test, gpu, bloom, view, duration) in presets.items():
        s = source
        for key, value in (
            ("Gnomes", 0),
            ("Sky", 0),
            ("Bloom", bloom),
            ("Lighting view", view),
        ):
            text = "False" if key == "Sky" else str(value)
            s, n = re.subn(
                rf'''("{key}" }} {{ 'DATA' )\d+l }} {{ 'STR' "[^"]*"''',
                lambda m: m[1] + str(value) + "l } { 'STR' " + json.dumps(text),
                s,
            )
            assert n == 1, key
        display = next(line for line in s.splitlines() if '"Show framerate"' in line)
        controls = (("GPU workload", gpu), ("Floor test", test))
        if testing:
            controls = (("Light comparison", int(label == "plane")),)
        for key, value in controls:
            assert f'"{key}"' not in s
            line = (
                display.replace("Show framerate", key)
                .replace("1l", f"{value}l")
                .replace('"1"', f'"{value}"')
            )
            s = s.replace(display, display + "\n" + line)
        path.write_text(s)
        run(
            "bash",
            TOOLS / "wf_blender/build_level_binary.sh",
            LEVEL,
            **env,
            WF_ROTATION_TIMER="1",
        )
        name = "beech_" + label
        dest = out / (name + "-standalone.iff")
        (out / (LEVEL + "-standalone.iff")).replace(dest)
        manifest += f"level {dest.name} | Floor {label}\n"
        recipe = dict(
            app="clocks",
            workflow="profile",
            apk=str(out / "profile.apk"),
            duration=duration,
            warmup=15,
            runs=1,
            intent={"extras": {"org.worldfoundry.screensaver.LEVEL": name}},
        )
        (out / (label + ".json")).write_text(json.dumps(recipe, indent=2) + "\n")
    if testing:
        return manifest
    (OUT / "clocks-menu.manifest").write_text(manifest)
    assets = OUT / "assets"
    assets.mkdir(exist_ok=True)
    args = (ROOT / "android/screensaver/src/clocks/assets/wf_args.txt").read_text()
    (assets / "wf_args.txt").write_text(args + "\n--pacing-profile\n")
    run(
        "python3",
        "scripts/pack-clocks-bundle.py",
        "--manifest",
        OUT / "clocks-menu.manifest",
        "--output",
        assets / "cd.iff",
        "--no-link",
    )


if __name__ == "__main__":
    build()
