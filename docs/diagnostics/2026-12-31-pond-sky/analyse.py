"""Keep the interval archive small and reuse the mature maple reduction."""

import gzip
import json
from pathlib import Path
import sys

from profile_pond import HERE, MODES, OUT
from measure import extract, reduce

archive = HERE / "presents.json.gz"
if len(sys.argv) == 2:
    folder = Path(sys.argv[1])
    receipt = json.loads((folder / "receipt.json").read_text())
    assert receipt["status"] == "succeeded"
    (app,) = json.loads((folder / "apk-installations.json").read_text())
    assert app["status"] == "verified"
    assert (
        app["installed_sha256"]
        == Path((OUT / "pondfoliage.path").read_text().strip()).stem
    )
    samples = [
        extract(folder / f"run-{n}", "org.worldfoundry.wf_game.pondfoliage")
        for n in (1, 2)
    ]
    archive.write_bytes(gzip.compress(json.dumps(samples).encode(), mtime=0))
else:
    samples = json.loads(gzip.decompress(archive.read_bytes()))
summary = reduce(samples, names=list(MODES))
original = json.loads(gzip.decompress((HERE / "first.json.gz").read_bytes()))
summary["first"] = reduce(
    original, names=["Original row" if key == "No shrubs" else key for key in MODES]
)
for name, mode in summary["modes"].items():
    print(
        name,
        round(mode["fps"], 2),
        mode["low"],
        mode["at"],
        mode["worst"],
        mode["long"],
        [round(r["fps"], 2) for r in mode["runs"]],
        sum(mode["counts"][9:14]) / 5,
    )
for run in summary["full"]:
    print({k: v for k, v in run.items() if k != "counts"})
(HERE / "rates.js").write_text("const rates = " + json.dumps(summary) + "\n")
