"""Identify draws with long fixture lists or trace all split receivers."""

from collections import Counter, defaultdict
import json
import os
from pathlib import Path
import struct
import sys

from analyze import OUT, START, bank_models, section_output

control, replay = map(Path, sys.argv[1:3])
banks = os.environ.get("BANKS") == "1"
oak = os.environ.get("OAK") == "1"
whole_oak = oak and sys.argv[3:] == ["--whole"]
split = banks or oak
# Exported local positions are 16.16. Match at the same precision as the GL float attribute.
sections = bank_models(replay) if banks else set()
models = defaultdict(set)
for asset in (replay / "level").glob("*.iff"):
    # Both layouts reuse every local vertex. Exclude the hidden copy.
    if asset.stem == "oldoak" and oak and not whole_oak:
        continue
    if asset.stem in {"oaktrunk", "oakroots", "oakbranches"} and (not oak or whole_oak):
        continue
    if asset.stem == "garden" and banks:
        continue
    if asset.stem.startswith("bank") and asset.stem not in sections:
        continue
    if not banks and asset.stem == "riversurface":
        continue
    raw = asset.read_bytes()
    if raw[:4] != b"MODL" or raw[8:12] != b"VRTX":
        continue
    size, = struct.unpack_from("<I", raw, 12)
    assert size % 24 == 0
    for xyz in struct.iter_unpack("<12xiii", raw[16 : 16 + size]):
        models[struct.pack("<fff", *(x / 65536 for x in xyz))].add(asset.stem)


def frames(path):
    result = {}
    for line in path.read_text(errors="replace").splitlines():
        if line.startswith("LAP "):
            sec = int(line.split()[1]) - START
            if split:
                assert line.split()[-2:] == [str(int(not whole_oak)), "1"]
            row = result[sec] = {"draws": []}
        elif line.startswith("RECEIVER "):
            count, passed, _, *values = line.split()[1:]
            coords = list(zip(*[iter(map(float, values))] * 3, strict=True))
            candidates = set.intersection(*(models[struct.pack("<fff", *v)] for v in coords))
            if candidates == {"gardenskywarm", "gardenskyday", "gardenskynight"}:
                candidates = {"sky"}
            # Do not apportion samples in a mixed or ambiguous draw.
            name = next(iter(candidates)) if len(candidates) == 1 else "unresolved"
            if name == "garden":
                name = "water" if all(z == 0 for x, y, z in coords) else "banks"
            row["draws"].append((name, int(count), int(passed)))
        elif line.startswith("FIXTURES "):
            row["hist"] = list(map(int, line.split()[3::3]))
        elif line.startswith(("COVERAGE ", "IMAGE ")):
            row[line.split()[0]] = line
    return result


expected = frames(control / ("0.log" if whole_oak else "1.log"))
actual = frames(replay / ("control.log" if whole_oak else "trace.log"))
summary = {}
for start in (120, 170, 215, 225, 255):
    counts = defaultdict(Counter)
    total = 0
    for sec in range(start, start + 5):
        current = actual[sec]
        for field in ("hist", "COVERAGE", "IMAGE"):
            assert current[field] == expected[sec][field], (sec, field)
        assert len(current["hist"]) == 9
        total += sum(current["hist"])
        for n in range(0 if split else 4, 9):
            assert sum(s for _, k, s in current["draws"] if k == n) == current["hist"][n]
        for name, n, samples in current["draws"]:
            counts[n][name] += samples
    by_count = {k: dict(v.most_common()) for k, v in sorted(counts.items())}
    summary[start] = dict(local_static_samples=total, passing_by_fixture_count=by_count)
    for n, models_at_count in by_count.items():
        print(start, total, n, sum(models_at_count.values()), list(models_at_count.items())[:3])
kind = "whole-receivers" if whole_oak else "receivers"
dest = section_output(replay, kind, oak) if split else OUT / "fixture-receivers.json"
dest.write_text(json.dumps(summary, indent=2) + "\n")
