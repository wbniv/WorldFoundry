"""Compare source references and packed model bytes across the Clocks roster at a Git revision."""
import csv
import re
import struct
import subprocess
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OBJ = re.compile(r"^\s*\{\s*'OBJ'\s*$", re.M)
MESH = re.compile(r"""\{\s*'FILE'\s*\{\s*'NAME'\s*"Mesh Name"\s*\}\s*\{\s*'STR'\s*"([^"]*)"\s*\}""")


def read(revision, name):
    return subprocess.check_output(
        ["git", "show", f"{revision}:wflevels/{name}"], cwd=ROOT, text=True
    )


def packed_models(revision, level):
    """Inspect standalone model assets, excluding their file-specific IDs."""
    data = subprocess.check_output(
        ["git", "show", f"{revision}:wflevels/{level}-standalone.iff"], cwd=ROOT
    )
    models = Counter()
    for marker in re.finditer(b"ASS\x00........MODL....VRTX", data, re.DOTALL):
        pos = marker.start()
        asset_size = struct.unpack_from("<I", data, pos + 4)[0]
        model_size = struct.unpack_from("<I", data, pos + 16)[0]
        end = pos + 20 + model_size
        if asset_size != model_size + 12 or end > len(data):
            raise ValueError(f"Check model bounds in {level} at {pos}")
        models[data[pos + 12:end]] += 1
    return models


def census(revision):
    for line in read(revision, "clocks-menu.manifest").splitlines():
        if not line.startswith("level "):
            continue
        level = line.split()[1].removesuffix("-standalone.iff")
        objects = OBJ.split(read(revision, f"{level}/{level}.lev"))[1:]
        if not objects:
            raise ValueError(f"No object blocks found in {level}")
        # Match LevObject::find_field. The exporter can repeat the field.
        names = Counter()
        for obj in objects:
            match = MESH.search(obj)
            if match and match[1].lower().endswith(".iff"):
                names[match[1]] += 1
        peak = max(names.values(), default=0)
        models = packed_models(revision, level)
        if sum(models.values()) != len(names):
            raise ValueError(f"Check source vs packaged asset count in {level}")
        yield (
            level, sum(names.values()), len(names), sum(n for n in names.values() if n > 1),
            peak, names.most_common(1)[0][0] if peak > 1 else "",
            len(models), sum(n - 1 for n in models.values()), max(models.values()),
            sum((n - 1) * len(data) for data, n in models.items()),
        )


if __name__ == "__main__":
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow(("level", "references", "distinct_names", "in_repeated_groups", "largest_group", "example",
                  "distinct_payloads", "extra_copies", "largest_identical_group", "extra_bytes"))
    out.writerows(census(sys.argv[1] if len(sys.argv) > 1 else "c12e24bcc"))
