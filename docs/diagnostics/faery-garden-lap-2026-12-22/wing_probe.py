"""Diagnostic copy only. Mailbox 3051 controls material slot zero."""

import struct
from materials_probe import experiment_schema


def make_wings(target, level):
    oas, fields, actors = experiment_schema(
        target,
        'TYPEENTRYINT32(Glass wings,,0,1,0,"",SHOW_AS_CHECKBOX|SHOW_AS_LIVE,"Translucent wing membranes")',
    )
    for i in range(5):
        path = target / f"faery{i}.iff"
        data = bytearray(path.read_bytes())
        mat = data.index(b"MATL") + 8
        assert data[mat : mat + 264] == data[mat + 264 : mat + 528]
        op = data.index(b"OPAC") + 8
        assert struct.unpack_from("<4I", data, op) == (1, 2, 65536, 36700)
        struct.pack_into("<II", data, op + 8, 36700, 65536)
        face = data.index(b"FACE") + 8
        size = struct.unpack_from("<I", data, face - 4)[0]
        slots = range(face + 6, face + size, 8)
        assert sum(data[j] for j in slots) == 48
        for j in slots:
            assert data[j] in (0, 1)
            data[j] ^= 1
        path.write_bytes(data)
    marker = "mc-spill ;"
    assert level.count(marker) == 1
    # 686 holds the live value, 687 suppresses redundant writes.
    switch = f"{actors['FaerySettings']} {fields['Glass wings']} property@ if else drop -1 then dup 686 mc! 1 + 687 mc@ = if else 686 mc@ if .56 else 1 then "
    for i in range(5):
        switch += f"dup 3051 {actors[f'Faery{i}']} write-actor-mailbox "
    switch += "drop 686 mc@ 1 + 687 mc! then "
    key = """{ 'I32' { 'NAME' "Glass wings" } { 'DATA' 0l } { 'STR' "0" } }"""
    line = next(
        line for line in level.splitlines() if '"Skip unreachable lights"' in line
    )
    return level.replace(line, line + "\n\t\t" + key).replace(
        marker, switch + marker
    ), oas
