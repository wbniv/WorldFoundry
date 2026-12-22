"""Bake the shared Three.js layout for the Node-free Blender container."""

import gzip
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile

here = Path(__file__).resolve().parent
root = here.parents[1]
study = root / "docs/plans/2026-12-22-gnome-cuckoo-village"
inputs = {
    str((study / name).relative_to(root)): hashlib.sha256(
        (study / name).read_bytes()
    ).hexdigest()
    for name in ("layout.json", "geometry.js", "vendor/three.min.js", "export.cjs")
}
with tempfile.TemporaryDirectory() as tmp:
    path = Path(tmp) / "parts.json"
    subprocess.run(["node", study / "export.cjs", path], check=True)
    source = json.dumps(
        {"inputs": inputs, "groups": json.loads(path.read_text())},
        separators=(",", ":"),
    )
    (here / "woodland.json.gz").write_bytes(gzip.compress(source.encode(), mtime=0))
