"""Diagnostic only. Use the real planting VM, then group non-swaying plants for seed 121."""

import json
import re
import shutil
import struct
import subprocess
import sys
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path("tests").resolve()))
import verify_cuckoo_village_forth as harness  # noqa: E402
import level_modules  # noqa: E402

layout, planting, forth = level_modules.load(
    "faery_garden", "layout", "planting", "forth"
)
src = Path("wflevels/faery_garden")
ids = json.loads((src / "actor-map.json").read_text())["indices"]


def poses(tmp, s):
    # Take the exported sites, including the current Blender exclusions.
    script = s.split(": garden-rand ", 1)[1].split(": mc-night-factor", 1)[0]

    class Generator:
        @staticmethod
        def default_indices():
            return ids

        @staticmethod
        def definitions(ix):
            return (
                "\n".join(forth.common("Planting"))
                + "\n: garden-rand "
                + script.replace("\\n", "\n")
                + "\n"
            )

    boxes, _ = harness.mm.build_with(
        tmp,
        harness.HOST.replace('eval("cv-tick")', 'eval("garden-tick")'),
        harness.CONSTANTS,
        Generator,
    )
    host = harness.mm.Host(tmp, boxes)
    try:
        code, ds, rs, writes = host.frame(0)
        assert (code, ds, rs) == (0, 0, 0)
        return boxes, writes
    finally:
        host.close()


def parts(mesh):
    data = (src / mesh).read_bytes()
    assert data[:4] == b"MODL"
    i = 8
    chunks = {}
    while i < len(data):
        key, size = struct.unpack_from("<4sI", data, i)
        chunks[key] = data[i + 8 : i + 8 + size]
        i += 8 + ((size + 3) & ~3)
    assert set(chunks) == {b"VRTX", b"MATL", b"FACE"}
    verts = np.frombuffer(chunks[b"VRTX"], dtype="<i4").reshape(-1, 6).copy()
    faces = np.frombuffer(chunks[b"FACE"], dtype="<u2").reshape(-1, 4).astype(int)
    mats = [chunks[b"MATL"][j : j + 264] for j in range(0, len(chunks[b"MATL"]), 264)]
    assert faces[:, 3].max() < len(mats) and faces[:, :3].max() < len(verts)
    return verts, faces, mats


def outside(points):
    eye = np.array(layout.FRONT[:3])
    forward = np.array(layout.FRONT[3:]) - eye
    forward /= np.linalg.norm(forward)
    right = np.cross(forward, [0, 0, 1])
    right /= np.linalg.norm(right)
    up = np.cross(right, forward)
    y = np.tan(np.radians(layout.FOV_V / 2))
    x = y * 16 / 9
    # Retain any object close to a side plane. No near, far or occlusion tests.
    return any(
        np.max((points - eye) @ plane) < -0.5
        for plane in (
            x * forward + right,
            x * forward - right,
            y * forward + up,
            y * forward - up,
        )
    )


def plants(tmp, s):
    boxes, writes = poses(tmp, s)
    objs = {o.split('"')[1]: o for o in s.split("{ 'OBJ'")[1:]}
    for prefix, _, _, count, _, base in planting.FAMILIES:
        if prefix in ("Bell", "River"):
            continue
        for i in range(count):
            name = prefix + str(i)
            index = ids[name]
            obj = objs[name]
            mesh = re.search(r'''"Mesh Name" } { 'STR' "([^"]+.iff)"''', obj)[1]
            v, f, m = parts(mesh)
            pos = [
                float(x)
                for x in re.findall(
                    r"([-+\d.]+)\(1\.15\.16\)",
                    obj.split('"Position"')[1].splitlines()[0],
                )
            ]
            for j, k in enumerate(("X_POS", "Y_POS", "Z_POS")):
                pos[j] = writes.get((index, boxes[k]), pos[j])
            theta = 2 * np.pi * writes.get((index, boxes["ROTATION_C"]), 0)
            c, t = np.cos(theta), np.sin(theta)
            points = (
                v[:, 3:] / 65536 @ np.array([[c, t, 0], [-t, c, 0], [0, 0, 1]]) + pos
            )
            v[:, 3:] = np.rint(points * 65536).astype(int)
            m[0] = m[0][:4] + struct.pack("<I", int(writes[index, 3037])) + m[0][8:]
            yield name, base + i, outside(points), v, f, m


def chunk(tag, data):
    assert not len(data) % 4
    return struct.pack("<4sI", tag, len(data)) + data


def join(items):
    vs, fs, materials = [], [], {}
    offset = 0
    for _, _, _, v, f, m in items:
        remap = [materials.setdefault(a, len(materials)) for a in m]
        g = f.copy()
        g[:, 3] = np.array(remap)[g[:, 3]]
        g[:, :3] += offset
        vs.append(v)
        fs.append(g)
        offset += len(v)
    assert offset < 32768
    return chunk(
        b"MODL",
        chunk(b"VRTX", np.vstack(vs).tobytes())
        + chunk(b"MATL", b"".join(materials))
        + chunk(b"FACE", np.vstack(fs).astype("<u2").tobytes()),
    )


def schema(d):
    oas = d / "oas"
    shutil.copytree("wfsource/source/oas", oas, dirs_exist_ok=True)
    p = oas / "faerysettings.oas"
    p.write_text(
        p.read_text().replace(
            "TYPEFOOTER",
            """    PROPERTY_SHEET_HEADER(Profiling,1)
    TYPEENTRYINT32(Plant path,,0,4,4,"Individual|Bounds|Grouped|Both|Cycle",SHOW_AS_RADIOBUTTONS|SHOW_AS_LIVE,"Fixed seed and camera only")
    PROPERTY_SHEET_FOOTER
TYPEFOOTER""",
        )
    )
    tools = Path("wftools").resolve()
    subprocess.run(
        [
            tools / "oas2oad-rs/target/release/oas2oad",
            f"--prep={tools}/prep/prep",
            "--types=types3ds.s",
            "--objects-lc=objects.lc",
            "-o",
            "faerysettings.oad",
            "faerysettings.oas",
        ],
        cwd=oas,
        check=True,
    )
    catalog = json.loads(
        subprocess.check_output(
            [tools / "wf_attr_edit/target/release/catalog", oas / "faerysettings.oad"]
        )
    )
    return next(e["index"] for e in catalog["fields"] if e["key"] == "Plant path")


def trial(d, target, s):
    field = schema(d)
    items = list(plants(d, s))
    assert len(items) == 301
    hidden = [g for _, g, off, *_ in items if off]
    print("outside", len(hidden))
    template = next(obj for obj in s.split("{ 'OBJ'")[1:] if '"Flowers0"' in obj)
    assert s.endswith("}\n")
    s = s[:-2]
    # Give each batch its own unrotated origin. Levcomp calculates the mesh bounds.
    num = 0
    for side in (False, True):
        group = [a for a in items if a[2] == side]
        for j in range(0, len(group), 16):
            name = f"bed{num}"
            (target / (name + ".iff")).write_bytes(join(group[j : j + 16]))
            obj = template.replace("Flowers0", name).replace(
                "flowers0.iff", name + ".iff"
            )
            obj = re.sub(
                r'("Position"[^\n]+?\x27DATA\x27 )[^/]+',
                lambda m: m[1] + "0(1.15.16) " * 3,
                obj,
            )
            obj = obj.replace("850l", str(1350 + side) + "l").replace(
                '"850"', f'"{1350 + side}"'
            )
            s += "\t{ 'OBJ'" + obj.rstrip() + "\n"
            num += 1
    s += "}\n"
    # Refresh normal count gates only at the switch. Do not burden the frame
    # loop with the offline visibility calculation or repeated mailbox writes.
    setting = next(line for line in s.splitlines() if '"Show framerate"' in line)
    s = s.replace(
        setting,
        setting
        + """\n        { 'I32' { 'NAME' "Plant path" } { 'DATA' 4l } { 'STR' "Cycle" } }""",
    )
    s = s.replace(
        "683 mc! 682",
        f"683 mc! 10 {field} property@ if dup 4 < if 683 mc! else drop then else drop then 682",
    )
    code = (
        "683 mc@ 1 + 685 mc@ = if 0 else 683 mc@ 1 + 685 mc! "
        "0 1500 mc! 0 1504 mc! 0 1506 mc! 0 1508 mc! 1 then 686 mc! garden-tick "
        "686 mc@ if 683 mc@ 2 >= if 1 else 0 then 1350 mc! "
        "683 mc@ 2 = if 1 else 0 then 1351 mc! "
        "683 mc@ 1 = if " + " ".join(f"0 {g} mc!" for g in hidden) + " then then "
    )
    return s.replace(
        "mc-density garden-tick mc-motion", "mc-density " + code + "mc-motion"
    )
