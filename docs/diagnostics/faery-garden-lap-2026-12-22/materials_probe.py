"""Scratch-only material ordering experiment. Only use on reviewed opaque assets."""

import json
from pathlib import Path
import shutil
import struct
import subprocess
import sys


def regroup(data):
    """Stable state grouping. Preserve each triangle and all bytes outside FACE."""
    tag, size = struct.unpack_from("<4sI", data)
    assert tag == b"MODL" and size + 8 == len(data)
    chunks = {}
    offset = 8
    while offset < len(data):
        tag, size = struct.unpack_from("<4sI", data, offset)
        assert tag not in chunks
        chunks[tag] = slice(offset + 8, offset + 8 + size)
        offset += 8 + ((size + 3) & ~3)
    # Reject animated, transparent and special shader inputs, including UV2.
    assert set(chunks) == {b"VRTX", b"MATL", b"FACE"}
    materials = list(struct.iter_unpack("<II256s", data[chunks[b"MATL"]]))
    assert all(flags in (0, 2, 4) for flags, _, _ in materials)
    faces = list(struct.iter_unpack("<4H", data[chunks[b"FACE"]]))

    def key(face):
        flags, _, texture = materials[face[3]]
        return ({2: 0, 0: 1, 4: 2}[flags], texture)

    out = bytearray(data)
    out[chunks[b"FACE"]] = b"".join(
        struct.pack("<4H", *t) for t in sorted(faces, key=key)
    )
    assert sorted(struct.iter_unpack("<4H", out[chunks[b"FACE"]])) == sorted(faces)
    return out


def experiment_schema(target, field):
    root = Path.cwd()
    oas = target.parent / "oas"
    shutil.copytree(root / "wfsource/source/oas", oas, dirs_exist_ok=True)
    schema = oas / "faerysettings.oas"
    marker = "    @include about_settings.inc"
    schema.write_text(
        schema.read_text().replace(
            marker,
            f"""    PROPERTY_SHEET_HEADER(Experiment,0)
    {field}
    PROPERTY_SHEET_FOOTER
"""
            + marker,
        )
    )
    subprocess.run(
        [
            root / "wftools/oas2oad-rs/target/release/oas2oad",
            f"--prep={root}/wftools/prep/prep",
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
            [
                root / "wftools/wf_attr_edit/target/release/catalog",
                oas / "faerysettings.oad",
            ]
        )
    )
    fields = {f["key"]: f["index"] for f in catalog["fields"] if f["width"]}
    original = json.loads((target / "actor-map.json").read_text())["indices"]
    return oas, fields, original


def make_pair(target, level):
    """Give each cottage two adjacent, mutually exclusive copies in the test level."""
    root = Path.cwd()
    sys.path.insert(0, str((root / "wflevels/faery_garden").resolve()))
    import director
    import layout

    oas, fields, original = experiment_schema(
        target,
        'TYPEENTRYINT32(Group cottages,,0,2,2,"Original|Grouped|Compare",SHOW_AS_RADIOBUTTONS|SHOW_AS_LIVE,"Compare opaque material order")',
    )
    marker = "\t{ 'OBJ'\n"
    head, *actors = level.split(marker)
    ordered = {}
    parts = [head]
    for name, obj in zip(original, actors, strict=True):
        assert obj.startswith("\t\t{ 'NAME' \"" + name + '" }')
        ordered[name] = len(ordered) + 1
        parts.append(marker + obj)
        if not name.startswith("Cap"):
            continue
        index = int(name[3:])
        newname = f"Order{index}"
        ordered[newname] = len(ordered) + 1
        gate = layout.HOUSES + index
        oldgate = f"{{ 'NAME' \"Visibility Mailbox\" }} {{ 'DATA' {gate}l }} {{ 'STR' \"{gate}\" }}"
        newgate = oldgate.replace(str(gate), str(300 + index))
        assert oldgate in obj
        mesh = name.lower() + ".iff"
        newmesh = newname.lower() + ".iff"
        assert mesh in obj
        (target / newmesh).write_bytes(regroup((target / mesh).read_bytes()))
        parts.append(
            marker
            + obj.replace(oldgate, newgate)
            .replace('"' + name + '"', '"' + newname + '"')
            .replace(mesh, newmesh)
        )

    level = "".join(parts)

    def escaped(script):
        return script.replace("\\", "\\\\").replace("\n", "\\n")

    old = escaped(director.script(original, fields))
    assert level.count(old) == 1
    # 685 tracks the pass. 686 records the effective setting. Both runs update
    # both sets of visibility gates, without changing the window or light gates.
    switch = f"""{ordered["FaerySettings"]} {fields["Group cottages"]} property@ if else drop 2 then
    dup 2 = if drop 685 mc@ then 686 mc!
    16 0 do
      i 400 + mc@ dup 686 mc@ * i 300 + mc!
      1 686 mc@ - * i 400 + mc!
    loop """
    new = director.script(ordered, fields).replace(
        "mc-spill ;\nmc-tick", switch + "mc-spill ;\nmc-tick"
    )
    return level.replace(old, escaped(new)), oas
