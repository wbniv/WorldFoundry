"""Score passing desktop GL samples at the same route positions as the image check."""

import json
from pathlib import Path
import sys

from analyze import OUT, START, END, check_camera, read

log = (Path(sys.argv[1]) / "1.log").read_text(errors="replace")
check_camera(log, night=True, variant=1)
buckets = ["no_local", "local_static", "local_stream"]
frames = {}
second = None
for line in log.splitlines():
    if line.startswith("LAP "):
        second = int(line.split()[1])
    if second is None or not START <= second < END:
        continue
    if line.startswith("COVERAGE "):
        assert second not in frames
        values = list(map(int, line.split()[1:]))
        assert len(values) == len(buckets) * 3
        frames[second] = {
            key: dict(draws=d, samples=n, blended=b)
            for key, d, n, b in zip(
                buckets, values[::3], values[1::3], values[2::3], strict=True
            )
        }
    if line.startswith("IMAGE "):
        _, digest, draws, _ = line.split()
        counts = frames[second]
        assert sum(row["draws"] for row in counts.values()) >= int(draws)
        assert all(row["blended"] <= row["samples"] for row in counts.values())
        assert sum(row["samples"] for row in counts.values()) >= 800 * 450
assert list(frames) == list(range(START, END))
assert read(Path(sys.argv[2])) == read(OUT / "interpolated-images.json")
data = dict(scene=[800, 450], views=len(frames), frames=list(frames.values()))
(OUT / "coverage.json").write_text(json.dumps(data, separators=(",", ":")) + "\n")
