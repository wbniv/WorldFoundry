"""Standalone, reproducible gnome benchmark. Never updates the clock rotation."""

import argparse
import json
import os
from pathlib import Path
import re
import shutil
import subprocess

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
TOOLS = ROOT / "wftools"
LEVEL = HERE.name


def run(*cmd, cwd=ROOT, **env):
    subprocess.run(cmd, cwd=cwd, env=dict(os.environ, **env), check=True)


def descriptor(schema, crowd, *, profiling="", extend_views=False):
    # Inherit the normal lighting layout. Keep village-only fields at their
    # original offsets but off the menu. The copy is private to this build.
    shutil.copytree(ROOT / "wfsource/source/oas", schema, dirs_exist_ok=True)
    path = schema / "beechsettings.oas"
    source = path.read_text()
    a = source.index("    PROPERTY_SHEET_HEADER(Under the Beech,")
    b = source.index("@define DEFAULT_BLOOM_INTENSITY", a)
    old = source[a:b].replace(
        "@include clocktime.inc", (schema / "clocktime.inc").read_text()
    )
    old = re.sub(r"SHOW_AS_\w+\|SHOW_AS_LIVE", "SHOW_AS_HIDDEN", old)
    source = source[:a] + old + source[b:]
    controls = (HERE / "controls.inc").read_text()
    if not crowd:
        controls = controls.replace("Gnomes,,0,4000,", "Gnomes,,0,1,")
    if extend_views:
        lighting = schema / "scenelighting.inc"
        lighting.write_text(
            lighting.read_text().replace("Lighting view,,0,3,0", "Lighting view,,0,5,0")
        )
    path.write_text(
        source.replace(
            "    @include global_settings.inc",
            controls + profiling + "    @include global_settings.inc",
        )
    )
    run(
        TOOLS / "oas2oad-rs/target/debug/oas2oad",
        f"--prep={TOOLS}/prep/prep",
        "--types=types3ds.s",
        "--objects-lc=objects.lc",
        "-o",
        path.with_suffix(".oad").name,
        path.name,
        cwd=schema,
    )


def populate(target):
    # Expand only actor records after Blender exports the one mesh. Local
    # visibility cells let the director update just the changed range.
    path = target / f"{LEVEL}.lev"
    src = path.read_text().rstrip()
    actors = src[:-1].split("{ 'OBJ'")[1:]
    assert len(actors) == 15 and actors[10].split('"')[1] == "Gnome"
    model = actors[10]
    for key, old, new in (
        ("Number Of Local Mailboxes", 0, 1),
        ("Visibility Mailbox", 740, 2000),
    ):
        field = """"{}" }} {{ 'DATA' {}l }} {{ 'STR' "{}" }}"""
        assert field.format(key, old, old) in model
        model = model.replace(field.format(key, old, old), field.format(key, new, new))
    position = re.search(r""""Position" } { 'DATA' (.*?)  //""", model)[1]
    with path.open("w") as f:
        f.write(src[:-1])
        for i in range(1, 4000):
            row, column = divmod(i, 80)
            x = -6 + (column + 1) // 2 * (1.6 if column % 2 else -1.6)
            y = -2 + row * 1.8
            coords = f"{x:.5f}(1.15.16) {y:.5f}(1.15.16) 0.125(1.15.16)"
            f.write(
                "\t{ 'OBJ'"
                + model.replace('"Gnome"', f'"Gnome{i}"').replace(position, coords)
            )
        f.write("}\n")
    wrapper = target / f"{LEVEL}-standalone.iff.txt"
    wrapper.write_text(
        wrapper.read_text().replace("'OBJD' 1000000l", "'OBJD' 4000000l")
    )


def build(out, cycle, crowd, sweep):
    schema = out / "oas"
    target = out / LEVEL
    target.mkdir(exist_ok=True, parents=True)
    descriptor(schema, crowd)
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
        **env,
        WF_BENCH_CYCLE=str(int(cycle)),
        WF_BENCH_CROWD=str(int(crowd)),
        WF_BENCH_SWEEP=str(int(sweep)),
    )
    if crowd:
        populate(target)
    run(
        "bash",
        TOOLS / "wf_blender/build_level_binary.sh",
        LEVEL,
        **env,
        WF_ROTATION_TIMER="1",
    )
    manifest = out / "clocks-menu.manifest"
    manifest.write_text(
        f"title WF Clocks\nprompt Choose a clock\nlevel {LEVEL}-standalone.iff | Gnome benchmark\n"
    )
    assets = out / "assets"
    assets.mkdir(exist_ok=True)
    args = (ROOT / "android/screensaver/src/clocks/assets/wf_args.txt").read_text()
    (assets / "wf_args.txt").write_text(args + "\n--pacing-profile\n")
    run(
        "python3",
        "scripts/pack-clocks-bundle.py",
        "--manifest",
        manifest,
        "--output",
        assets / "cd.iff",
        "--no-link",
    )
    recipe = dict(
        app="clocks",
        workflow="profile",
        apk=str(out / "profile.apk"),
        duration=135,
        warmup=15,
        runs=1,
        intent={"extras": {"org.worldfoundry.screensaver.LEVEL": LEVEL}},
    )
    (out / "bench.json").write_text(json.dumps(recipe, indent=2) + "\n")
    print(out)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--cycle", action="store_true", help="Run the four 15-second measurement phases"
    )
    parser.add_argument(
        "--crowd", action="store_true", help="Keep 4,000 actors resident during --cycle"
    )
    parser.add_argument(
        "--sweep", action="store_true", help="Desktop stress test at fixed wall seconds"
    )
    args = parser.parse_args()
    if args.cycle and args.sweep:
        parser.error("choose one timing script")
    suffix = (
        "-sweep"
        if args.sweep
        else ("-idle" if args.crowd else "-cycle")
        if args.cycle
        else ""
    )
    build(
        ROOT / "build-docker" / ("beech-bench" + suffix),
        args.cycle,
        args.crowd or not args.cycle,
        args.sweep,
    )
