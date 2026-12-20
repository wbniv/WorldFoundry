"""Run at repository root. Compare all tracked standalone packs to the pre-sweep tree."""
from collections import Counter, defaultdict
from pathlib import Path
import csv
import re
import struct
import subprocess
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "2026-12-20-material-overrides"))
from audit import chunks, fields, triangles

BASE = "44cfae98d"
COLORS = {"train_loops", "minute_machine", "shackleton_shift_cuckoo_village", "mondriaan_cuckoo_village"}


def word(data, offset):
    return struct.unpack_from("<I", data, offset)[0]


def snapshot(data):
    assert data[:4] == b"L4\0\0" and len(data) == word(data, 4) + 8
    i, n = next((i, n) for k, i, n in chunks(data, 8, len(data)) if k == b"LVAS")
    body = data[i-8:i+n]
    parts = {k: (j-8, size) for k, j, size in chunks(body, 8, len(body)) if k != b"ALGN"}
    for key, off, size in struct.iter_unpack("<4sII", body[16:16+word(body, 12)]):
        if key != b"FAKE":
            assert (off, size) == parts[key] and off % 2048 == 0
    for tag in (b'ABUT', b'DPLT'):
        at = data.find(tag, 2056, 2056 + word(data, 2052))
        if at >= 0:
            pos = 2048 + word(data, at+4)
            assert data[pos:pos+4] == tag and pos + word(data, at+8) <= len(data)
    models, other, names = {}, {}, {}
    for room, (off, size) in parts.items():
        if room == b"ASMP":
            j = off + 8
            while j < off + 8 + size:
                assert body[j+4:j+8] == b"STR\0"
                length = word(body, j+8)
                names[word(body, j)] = body[j+12:j+12+length]
                j += 12 + ((length+3) & ~3)
            assert j == off + 8 + size
        if room == b"PERM" or room.startswith(b"RM"):
            for k, j, length in chunks(body, off+8, off+8+size):
                asset = word(body, j)
                payload = body[j+4:j+length]
                if k == b"ASS\0" and payload.startswith(b"MODL"):
                    assert asset not in models and length == 12 + word(payload, 4)
                    models[asset] = payload
                else:
                    other[room, asset] = payload
    assert set(models) <= names.keys()
    off, n = parts[b"LVL\0"]
    return body[off+8:off+8+n], models, other, data[i+len(body)-8:]


def bindings(level, models):
    # Level v28 actor.inc starts with three common offsets followed by MeshName.
    assert word(level, 0) == 28
    offsets = struct.unpack_from(f"<{word(level, 4)}I", level, word(level, 8))
    normalized = bytearray(level)
    actors = {}
    for index, offset in enumerate(offsets):
        if struct.unpack_from("<H", level, offset+66)[0] < 16:
            continue
        asset = word(level, offset+80)
        if asset in models:
            actors[index] = asset
            struct.pack_into("<I", normalized, offset+80, 0)
    assert set(actors.values()) == set(models)
    return actors, normalized


def compare(name, before, after):
    a, old, assets, tail = snapshot(before)
    b, new, packed, rest = snapshot(after)
    assert (assets, tail) == (packed, rest), name
    old_ids, src = bindings(a, old)
    new_ids, dst = bindings(b, new)
    assert old_ids.keys() == new_ids.keys()
    changes = defaultdict(dict)
    if name in COLORS:
        init = b.split(b"1812 read-mailbox 0 = if\n")[1].split(b"1 1812 write-mailbox then")[0]
        for line in init.splitlines():
            rgb, box, actor = map(int, re.fullmatch(rb"(\d+) (303[789]) (\d+) write-actor-mailbox", line).groups())
            changes[actor][box-3037] = rgb
        assert changes.keys() <= new_ids.keys()
    else:
        assert src == dst, name
    for index, asset in old_ids.items():
        target = new_ids[index]
        assert asset >> 12 == target >> 12
        orig, final = old[asset], new[target]
        if orig == final and index not in changes:
            continue
        assert name in COLORS
        values = fields(final)
        start = next(i for k, i, n in chunks(final, 8, len(final)) if k == b"MATL")
        model = bytearray(final)
        for slot, rgb in changes[index].items():
            assert slot * 264 < len(values["MATL"])
            struct.pack_into("<I", model, start + 264*slot + 4, rgb)
        assert triangles(orig) == triangles(bytes(model)), (name, index)
        assert all(values[k] == v for k, v in fields(orig).items() if k not in ("MATL", "FACE"))
    return len(old_ids), len(changes)


def stats(models):
    groups = defaultdict(set)
    exact = Counter()
    for asset, model in models.items():
        d = fields(model)
        groups[asset >> 12, d["xyz"], d["FACE"]].add(model)
        exact[asset >> 12, model] += 1
    return (len(models), sum(n-1 for n in exact.values()),
            sum(len(m)*(n-1) for (_, m), n in exact.items()), sum(len(g)>1 for g in groups.values()))


def main():
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow("level,bytes_before,bytes_after,saved,models_before,models_after,duplicates,duplicate_bytes,variants_before,variants_after,actors_checked,tinted".split(","))
    for path in subprocess.check_output(["git", "ls-files", "wflevels/*-standalone.iff"], text=True).splitlines():
        name = path[9:-15]
        before = subprocess.check_output(["git", "show", f"{BASE}:{path}"])
        after = Path(path).read_bytes()
        old, copies, repeated, variants = stats(snapshot(before)[1])
        new, left, _, remaining = stats(snapshot(after)[1])
        assert not left, name
        checked = ("", "")
        if before != after:
            if "/" not in name:
                assert Path(f"wflevels/{name}.iff").read_bytes() in after
            if name != "monastery_village":
                checked = compare(name, before, after)
        out.writerow([name, len(before), len(after), len(before)-len(after), old, new, copies,
                      repeated, variants, remaining, *checked])


if __name__ == "__main__":
    main()
