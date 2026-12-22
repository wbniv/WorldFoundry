"""Run from repo root with a scratch path and a frozen clocks APK."""

from pathlib import Path
import os
import shutil
import subprocess
import struct
import sys
import zipfile

d = Path(sys.argv[1]).resolve()
apk = Path(sys.argv[2])
level = "faery_garden"
src = Path("wflevels") / level
d.mkdir(exist_ok=True)
manifest = "title WF Clocks\nprompt Choose a clock\n"
for label in ["garden", "sky", "linear"]:
    target = d / label
    shutil.copytree(src, target, dirs_exist_ok=True)
    flags = target / "textile.flags"
    if label == "garden":
        flags.write_text(
            flags.read_text().split("MIPMAP_TEXTURES=")[0]
            + "MIPMAP_TEXTURES=garden.tga\n"
        )
    lev = target / (level + ".lev")
    s = lev.read_text()

    def change(old, new):
        global s
        assert s.count(old) == 1, old
        s = s.replace(old, new)

    def field(name, old, before, new, after):
        def value(n, text):
            return f'''"{name}" }} {{ 'DATA' {n}l }} {{ 'STR' "{text}"'''

        change(value(old, before), value(new, after))

    for unit, number in [("HOUR", 10), ("MINUTE", 8), ("SECOND", 33)]:
        change("INDEXOF_WALL_" + unit + " mc@", str(number))
    field("Camera motion", 2, "Cottage Walk", 1, "Still")
    field("Scene resolution", 0, "Auto", 3, "Third")
    if label == "linear":
        field("Mipmapping", 1, "1", 0, "0")
    lev.write_text(s)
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
    dest = d / ("fg_" + label + "-standalone.iff")
    (d / (level + "-standalone.iff")).replace(dest)
    subprocess.run(["python3", src / "about.py", dest], check=True)
    manifest += f"level {dest.name} | Garden {label}\n"

# Check the packed level, including every reduced page and its texture bindings.
on = (d / "fg_sky-standalone.iff").read_bytes()
off = (d / "fg_linear-standalone.iff").read_bytes()
assert len(on) == len(off)
i = next(i for i, (a, b) in enumerate(zip(on, off)) if a != b)
assert on[i] == 1 and off[i] == 0 and on[i + 1 :] == off[i + 1 :]
for label in ["garden", "sky"]:
    packed = (d / ("fg_" + label + "-standalone.iff")).read_bytes()
    records = (d / label / "Perm.ruv").read_bytes()
    assert records in packed
    mapped = {
        name.rstrip(b"\0").decode()
        for name, *fields in struct.iter_unpack("<32s8H", records[12:])
        if fields[-1] & 63 == 3
    }
    expected = {"garden.tga"}
    if label == "sky":
        expected.update(["gardenskyday.tga", "gardenskynight.tga", "gardenskywarm.tga"])
    assert mapped == expected
    for n, size in enumerate([2048, 1024, 512, 256]):
        suffix = f".mip{n}" if n else ""
        page = (d / label / f"Perm.miptex1{suffix}.tga").read_bytes()
        assert struct.unpack_from("<HHB", page, 12) == (size, size, 16)
        assert page in packed

roster = d / "clocks-menu.manifest"
roster.write_text(manifest)
subprocess.run(
    [
        "python3",
        "scripts/pack-clocks-bundle.py",
        "--manifest",
        roster,
        "--output",
        d / "cd.iff",
        "--no-link",
    ],
    check=True,
)
with zipfile.ZipFile(apk) as z:
    (d / "wf_args.txt").write_bytes(
        z.read("assets/wf_args.txt") + b"\n--frame-profile\n"
    )
subprocess.run(
    [
        "python3",
        "scripts/swap-apk-assets.py",
        "--apk",
        apk,
        "--file",
        f"assets/cd.iff={d}/cd.iff",
        "--file",
        f"assets/levels.manifest={roster}",
        "--file",
        f"assets/wf_args.txt={d}/wf_args.txt",
        "--out",
        d / "profile.apk",
    ],
    check=True,
)
