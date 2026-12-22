"""Run from repository root in a scratch directory with a copy of the built clock."""

from pathlib import Path
import argparse
import os
import subprocess
import shutil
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
mode.add_argument(
    "--passes",
    action="store_true",
    help="Native GL pass isolation with alternating 0 and 100 houses",
)
mode.add_argument(
    "--pacing",
    action="store_true",
    help="Compare cottage draw grouping at 1080p with wall and thread timing",
)
mode.add_argument(
    "--clear",
    action="store_true",
    help="Compare early and deferred window clears at 100 individual houses",
)
mode.add_argument(
    "--lights",
    action="store_true",
    help="Test conservative GL lighting with the same 100 houses and floor",
)
mode.add_argument(
    "--gpu",
    action="store_true",
    help="Scene workload and matched material sampling cycles",
)
args = parser.parse_args()
timed = args.pacing or args.clear or args.gpu or args.lights
if timed:
    args.passes = True
if args.mips:
    args.switches = True
d = args.scratch.resolve()
level = "gnome_cuckoo_village"
original = (Path("wflevels") / level / (level + ".lev")).read_text()


def replace(old, new):
    global original
    assert original.count(old) == 1, old
    original = original.replace(old, new)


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
env = os.environ.copy()
if args.passes:
    # Expose the extra live views only in this scratch bundle.
    schema = d / "oas"
    shutil.copytree("wfsource/source/oas", schema, dirs_exist_ok=True)
    inc = schema / "scenelighting.inc"
    source = inc.read_text()
    assert source.count("Lighting view,,0,3,0") == 1
    inc.write_text(
        source.replace("Lighting view,,0,3,0", "Lighting view,,0,5,0").replace(
            "Final or isolate emission, blur or direct light",
            "Final / emission / blur / direct light / color only / raw screen",
        )
    )
    if args.pacing:
        oas = schema / "beechsettings.oas"
        oas.write_text(
            oas.read_text().replace(
                "    @include global_settings.inc",
                """    PROPERTY_SHEET_HEADER(Profiling,1)
    TYPEENTRYINT32(Cottage groups,,0,2,2,"Individual|Grouped|Cycle",SHOW_AS_RADIOBUTTONS|SHOW_AS_LIVE,"Batch groups of five at 100 houses")
    PROPERTY_SHEET_FOOTER
    @include global_settings.inc""",
            )
        )
    if args.clear:
        oas = schema / "beechsettings.oas"
        oas.write_text(
            oas.read_text().replace(
                "    @include global_settings.inc",
                """    PROPERTY_SHEET_HEADER(Profiling,1)
    TYPEENTRYINT32(Window clear,,0,2,2,"Early|Deferred|Cycle",SHOW_AS_RADIOBUTTONS|SHOW_AS_LIVE,"Clear the window at render start or at composition")
    PROPERTY_SHEET_FOOTER
    @include global_settings.inc""",
            )
        )
    if args.lights:
        from floor_build import COMPARISON

        oas = schema / "beechsettings.oas"
        oas.write_text(oas.read_text().replace("TYPEFOOTER", COMPARISON + "TYPEFOOTER"))
    if args.gpu:
        oas = schema / "beechsettings.oas"
        oas.write_text(
            oas.read_text().replace(
                "    @include global_settings.inc",
                """    PROPERTY_SHEET_HEADER(Profiling,1)
    TYPEENTRYINT32(GPU workload,,0,11,0,"Normal|No local|No vertex|Unlit|No texture|No blend|Minimal|Depth only|Discard|Overdraw|Cycle|Texture cycle",SHOW_AS_RADIOBUTTONS|SHOW_AS_LIVE,"Scene shading and coverage diagnostics")
    PROPERTY_SHEET_FOOTER
    @include global_settings.inc""",
            )
        )
    tools = Path("wftools").resolve()
    subprocess.run(
        [
            tools / "oas2oad-rs/target/debug/oas2oad",
            f"--prep={tools}/prep/prep",
            "--types=types3ds.s",
            "--objects-lc=objects.lc",
            "-o",
            "beechsettings.oad",
            "beechsettings.oas",
        ],
        cwd=schema,
        check=True,
    )
    env["WF_OAD_DIR"] = str(schema)
    if args.pacing:
        target = d / level
        target.mkdir(exist_ok=True)
        subprocess.run(
            [
                "blender",
                "--background",
                "--python-exit-code",
                "1",
                "--python",
                f"wflevels/{level}/generate.py",
            ],
            env=dict(env, WF_LEVEL_DIR=str(target), WF_BEECH_BATCH_TRIAL="1"),
            check=True,
        )
        original = (target / (level + ".lev")).read_text()
        assert "Cottage groups" in original
    if timed:
        display = next(
            line for line in original.splitlines() if '"Show framerate"' in line
        )
        cap = (
            display.replace("Show framerate", "Maximum surface height")
            .replace("1l", "1080l")
            .replace('"1"', '"1080"')
        )
        replace(display, display + "\n" + cap)
        assert "\"Maximum surface height\" } { 'DATA' 1080l" in original

# The rotating sweep drives the same site count used by bb-site. Sample wall time once per tick.
replace(": bb-houses 146 bb-setting ;", ": bb-houses 780 read-mailbox ;")
replace(": bb-mode 132 bb-setting ;", ": bb-mode 1 ;")
replace(
    "bb-winter 710 bb-gate",
    r"""INDEXOF_WALL_SECOND read-mailbox 781 bb!\n781 bb@ 15 < if 0 else 781 bb@ 30 < if 25 else 781 bb@ 45 < if 50 else 100 then then then 780 bb!\n781 bb@ floor 782 bb@ = if else 781 bb@ floor 782 bb! 66 0 sys 72 0 sys 32 0 sys 781 bb@ 1 sys bb-houses 1 sys 10 0 sys then\n1 710 bb-gate""",
)
replace("bb-look-sod bb-s bb!", "43200 bb-s bb!")
replace("\\nbb-view\\n", "\\nbb-wide\\n")
if args.passes:
    replace(
        "781 bb@ 15 < if 0 else 781 bb@ 30 < if 25 else 781 bb@ 45 < if 50 else 100 then then then 780 bb!",
        "781 bb@ 15 < if 0 else 781 bb@ 30 < if 100 else 781 bb@ 45 < if 0 else 100 then then then 780 bb!",
    )
    variants = {
        "Filters": None,
        "Resolve": variants["NoBloom"],
        "Color": ("Lighting view", 0, 4, "0", "4"),
        "Direct": ("Lighting view", 0, 5, "0", "5"),
    }
if args.pacing:
    replace(
        "781 bb@ 15 < if 0 else 781 bb@ 30 < if 100 else 781 bb@ 45 < if 0 else 100 then then then 780 bb!",
        "781 bb@ 15 < if 0 else 100 then 780 bb!",
    )
    variants = {"Pace": None, "Raw": variants["Direct"]}
if args.clear or args.gpu or args.lights:
    replace(
        "781 bb@ 15 < if 0 else 781 bb@ 30 < if 100 else 781 bb@ 45 < if 0 else 100 then then then 780 bb!",
        "100 780 bb!",
    )
    variants = {"Clear": None}
if args.lights:
    variants = {"Town": None, "Townbase": None}
if args.gpu:
    assert "MIPMAP_TEXTURES=" in (d / level / "textile.flags").read_text()
    variants = {"Workload": None, "Sampling": None}
if timed:
    flags = assets / "wf_args.txt"
    flags.write_text(flags.read_text().replace("--frame-profile", "--pacing-profile"))
labels = (
    variants
    if args.switches or args.passes
    else ("Full", "Stress" if args.native else "Auto")
)
for label in labels:
    name = "beech_" + label.lower()
    target = d / "plain" if label in ("Plain", "Workload") else d / level
    s = original
    if args.lights and label == "Town":
        replace_line = display.replace("Show framerate", "Light comparison")
        s = s.replace(display, display + "\n" + replace_line)
    if args.gpu:
        workload = 10 if label == "Workload" else 11
        switch = (
            display.replace("Show framerate", "GPU workload")
            .replace("1l", f"{workload}l")
            .replace('"1"', f'"{workload}"')
        )
        s = s.replace(display, display + "\n" + switch)
        assert s.count('"GPU workload"') == 1
    if args.switches or label == "Stress":
        s = s.replace(
            "781 bb@ 15 < if 0 else 781 bb@ 30 < if 25 else 781 bb@ 45 < if 50 else 100 then then then 780 bb!",
            "100 780 bb!",
        )
        assert "100 780 bb!" in s
    # Earlier studies used a single ground mesh and explicitly controlled
    # the whole-draw GL light-rejection test. Pin both for those replays.
    changes = [
        ("Adaptive winter ground", 1, 0, "1", "0"),
        ("Skip unreachable lights", 1, 0, "1", "0"),
    ]
    if args.passes and label in ("Color", "Direct", "Raw"):
        changes.append(("Bloom", 1, 0, "1", "0"))
    if (args.switches or args.passes) and variants[label]:
        changes.append(variants[label])
    for setting, default, value, before, after in changes:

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
            env,
            WF_ROTATION_TIMER="1",
            WF_LEVEL_DIR=str(target),
            WF_LEVEL_OUT_DIR=str(d),
        ),
        check=True,
    )
    dest = d / (name + "-standalone.iff")
    (d / (level + "-standalone.iff")).replace(dest)
    if label == "Sampling":
        from verify_mips import verify_pages

        verify_pages(target, dest.read_bytes())
    subprocess.run(["python3", "wflevels/" + level + "/about.py", dest], check=True)
    manifest += f"level {dest.name} | Under the Beech {label}\n"
    recipe = json.loads((d / "base.json").read_text())
    recipe["intent"]["extras"]["org.worldfoundry.screensaver.LEVEL"] = name
    recipe.update(
        apk=str(d / "profile.apk"),
        duration=225
        if label == "Workload"
        else 135
        if args.pacing or args.clear or label == "Town"
        else 35
        if args.lights
        else 75
        if args.passes
        else 60
        if args.switches or label == "Stress"
        else 135,
        warmup=15,
    )
    (d / (label.lower() + ".json")).write_text(json.dumps(recipe))
if args.lights:
    from floor_build import build

    manifest = build(d, manifest)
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
