"""Audit packed clock models and verify a lossless Gompa mask remap. Run from repo root."""
from collections import Counter, defaultdict
import csv
from pathlib import Path
import struct
import sys

LEVELS = Path("wflevels")


def chunks(data, start, end):
    while start < end:
        tag, size = struct.unpack_from("<4sI", data, start)
        start += 8
        assert start + size <= end
        yield tag, start, size
        start += (size + 3) & ~3
    assert start == end


def models(path):
    data = path.read_bytes()
    assert data[:4] == b"L4\0\0"
    level = next((i, n) for k, i, n in chunks(data, 8, 8 + struct.unpack_from("<I", data, 4)[0])
              if k == b"LVAS")
    i, n = level
    parts = list(chunks(data, i, i + n))
    i, n = next((i, n) for k, i, n in parts if k == b"ASMP")
    names = {}
    end = i + n
    while i < end:
        asset, tag, size = struct.unpack_from("<I4sI", data, i)
        assert tag == b"STR\0"
        names[asset] = data[i+12:i+12+size].rstrip(b"\0").decode()
        i += 12 + ((size + 3) & ~3)
    for room, i, n in parts:
        if room != b"PERM" and not room.startswith(b"RM"):
            continue
        for k, j, size in chunks(data, i, i + n):
            if k != b"ASS\0" or data[j+4:j+8] != b"MODL":
                continue
            asset, = struct.unpack_from("<I", data, j)
            assert size == 12 + struct.unpack_from("<I", data, j+8)[0]
            yield room.rstrip(b"\0").decode(), names[asset], data[j+4:j+size]


def fields(model):
    items = [(k.decode(), model[i:i+n]) for k, i, n in chunks(model, 8, len(model))]
    d = dict(items)
    assert len(items) == len(d)
    assert len(d["VRTX"]) % 24 == 0
    vertices = d.pop("VRTX")
    for name, start, end in (("uv", 0, 8), ("rgb", 8, 12), ("xyz", 12, 24)):
        d[name] = b"".join(vertices[i+start:i+end] for i in range(0, len(vertices), 24))
    return d


def component(model, mask, keep_mask):
    """Emit an ordinary MODL. The body keeps the neutral rig, masks need no pose."""
    d = fields(model)
    indices = [i for i in range(len(d["xyz"]) // 12) if (i in mask) == keep_mask]
    remap = {old: new for new, old in enumerate(indices)}
    vertices = b"".join(model[16+i*24:40+i*24] for i in indices)
    faces = b"".join(struct.pack("<4H", remap[a], remap[b], remap[c], mat)
                     for a, b, c, mat in struct.iter_unpack("<4H", d["FACE"]) if a in remap)

    def chunk(tag, data):
        return struct.pack("<4sI", tag, len(data)) + data

    rig = b"" if keep_mask else chunk(b"LRIG", struct.pack("<II", 1, len(indices)) + bytes(len(indices)*20))
    materials = d["MATL"][:264] if keep_mask else d["MATL"]
    return chunk(b"MODL", chunk(b"VRTX", vertices) + rig + chunk(b"MATL", materials) + chunk(b"FACE", faces))


def triangles(model):
    """Compare oriented triangles including all vertex bytes and bound material."""
    d = fields(model)
    return Counter((tuple(model[16+i*24:40+i*24] for i in (a, b, c)), d["MATL"][m*264:(m+1)*264])
                   for a, b, c, m in struct.iter_unpack("<4H", d["FACE"]))


def masks(dancers):
    # Offsets in UV space from the orange tile. Packed V increases downwards.
    offsets = [(0, 0), (-1, 1), (0, 1), (3, 1), (5, 1), (2, 1)]
    base = dancers["dancer0.iff"]
    d = fields(base)
    assert len(dancers) == 6 and len(base) == 30440
    assert len(d["xyz"]) == 614 * 12 and len(d["FACE"]) == 356 * 8
    assert d["LRIG"] == struct.pack("<II", 1, 614) + bytes(614 * 20)
    uv = list(struct.iter_unpack("<ii", d["uv"]))
    other = fields(dancers["dancer1.iff"])
    mask = {i for i, pair in enumerate(struct.iter_unpack("<ii", other["uv"])) if pair != uv[i]}
    assert len(mask) == 116
    faces = Counter()
    for a, b, c, material in struct.iter_unpack("<4H", d["FACE"]):
        count = sum(i in mask for i in (a, b, c))
        assert count in (0, 3), "mask shares a triangle with the body"
        if count:
            assert material == 0
        faces["mask" if count else "body"] += 1
    body = component(base, mask, False)
    pieces = [body]
    for i, (dx, dy) in enumerate(offsets):
        candidate = bytearray(base)
        assert candidate[8:12] == b"VRTX"
        for index in mask:
            u, v = uv[index]
            struct.pack_into("<ii", candidate, 16 + index*24, u + dx*8192, v + dy*8192)
        assert candidate == dancers[f"dancer{i}.iff"], i
        assert component(candidate, mask, False) == body
        piece = component(candidate, mask, True)
        assert triangles(body) + triangles(piece) == triangles(bytes(candidate))
        pieces.append(piece)
    assert sum(map(len, pieces)) == 46376
    print("Split model bytes:", [len(x) for x in pieces], sum(map(len, pieces)), file=sys.stderr)
    print(f"Validated 6 exact reconstructions, {len(mask)} mask vertices, {faces}, "
          f"{len(base)} bytes each", file=sys.stderr)


def main():
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["level", "slot", "varying_fields", "models", "distinct_payloads",
                     "position_face_bytes_repeated", "color_slots", "names"])
    files = [s.split()[1] for s in (LEVELS / "clocks-menu.manifest").read_text().splitlines()
             if s.startswith("level ")]
    totals = Counter()
    assert "monastery_village-standalone.iff" in files
    for filename in files:
        groups = defaultdict(dict)
        dancers = {}
        level = filename.removesuffix("-standalone.iff")
        for slot, name, data in models(LEVELS / filename):
            totals["models"] += 1
            d = fields(data)
            key = slot, d["xyz"], d["FACE"]
            assert name not in groups[key]
            groups[key][name] = data
            if level == "monastery_village" and name in {f"dancer{i}.iff" for i in range(6)}:
                dancers[name] = data
        if level == "monastery_village":
            masks(dancers)
        for (slot, xyz, faces), group in groups.items():
            if len(group) < 2:
                continue
            variants = [fields(m) for m in set(group.values())]
            keys = set().union(*variants)
            diff = "+".join(sorted(k for k in keys if len({d.get(k) for d in variants}) > 1))
            color_slots = []
            if "MATL" in diff:
                def slot_values(model, start, end):
                    mat = model["MATL"]
                    assert len(mat) % 264 == 0
                    return tuple(mat[j+start:j+end] for j in range(0, len(mat), 264))
                parts = [kind for kind, a, b in (("flags", 0, 4), ("color", 4, 8), ("texture", 8, 264))
                         if len({slot_values(d, a, b) for d in variants}) > 1]
                if "color" in parts:
                    colors = [slot_values(d, 4, 8) for d in variants]
                    color_slots = [str(i) for i, values in enumerate(zip(*colors, strict=True))
                                   if len(set(values)) > 1]
                diff = diff.replace("MATL", "+".join(parts))
            repeated = (len(variants)-1) * (len(xyz)+len(faces))
            totals[diff or "exact"] += 1
            totals["repeated"] += repeated
            writer.writerow([level, slot, diff or "exact", len(group), len(variants), repeated,
                             " ".join(color_slots), " ".join(sorted(group))])
    print(len(files), "levels", totals, file=sys.stderr)


if __name__ == "__main__":
    main()
