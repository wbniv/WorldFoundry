"""Pass the downloaded run-motion folder for J-8cc1d8903f7d."""

from pathlib import Path
from statistics import mean
import json
import re
import sys

p = Path(sys.argv[1])
ref = json.loads(
    (
        Path(__file__).parent.parent / "static-mesh-cast1-2026-12-22/motion.json"
    ).read_text()
)
assert json.loads((p / "receipt.json").read_text())["job"] == ref["job"]
stamps = json.loads((p / "run-1/presents-ns.json").read_text())
assert stamps == ref["presents_ns"]
log = (
    (p / "wf.log")
    .read_text(errors="replace")
    .rsplit("=== wf_dream start level ", 1)[-1]
)
assert "Scene lighting 640x360, 3 levels" in log
frames = [
    (int(w.split(",")[0]), list(map(int, c.split(","))))
    for w, c in re.findall(r"frame-pacing: wall-ns=([0-9,]+) cpu-ns=([0-9,]+)", log)
]
rows = []
for (t, c), (u, d) in zip(frames, frames[1:]):
    if stamps[0] <= t < u <= stamps[-1]:
        assert c == sorted(c) and c[-1] <= d[0]
        rows.append(
            (
                t,
                u,
                (d[0] - c[0]) * 67500 / 1e9,
                (c[4] - c[3]) * 67500 / 1e9,
                (c[2] - c[1]) * 67500 / 1e9,
            )
        )
assert abs(len(rows) - len(stamps)) <= 5


def score(rows):
    return dict(
        frames=len(rows),
        cpu=round(mean(r[2] for r in rows), 1),
        scene=round(mean(r[3] for r in rows), 1),
        update=round(mean(r[4] for r in rows), 1),
        above_budget=sum(r[2] > 2250 for r in rows),
    )


results = score(rows)
results["job"] = ref["job"]
results["profile_windows"] = []
results["profile_samples"] = {}
for part in log.split("frame-window: ")[1:]:
    lo, hi = map(int, re.match(r"start-ns=(\d+) end-ns=(\d+)", part).groups())
    if stamps[0] <= lo < hi <= stamps[-1]:
        # The engine starts its counters before the coordinator starts recording.
        # Match the CPU and presentation samples to those actual counter windows.
        window = score([r for r in rows if lo <= r[0] and r[1] <= hi])
        counts = {
            key: float(value)
            for key, value in re.findall(
                r"frame-count: ([\w-]+) frames=\d+ mean=([\d.]+)", part
            )
        }
        assert counts["static-bakes"] == 0
        window.update(
            start_s=round((lo - stamps[0]) / 1e9, 3),
            end_s=round((hi - stamps[0]) / 1e9, 3),
            fps=round(sum(lo < t <= hi for t in stamps) * 1e9 / (hi - lo), 2),
            counts={
                key: counts[key]
                for key in (
                    "draws",
                    "static-draws",
                    "frustum-meshes",
                    "batched-meshes",
                    "static-cull-exact-faces",
                    "static-index-bytes",
                    "upload-bytes",
                )
            },
        )
        results["profile_windows"].append(window)
        for key, n, t in re.findall(
            r"frame-profile: (update|actors|director) frames=(\d+) mean=([\d.]+)", part
        ):
            results["profile_samples"].setdefault(key, []).append((int(n), float(t)))
for key, pairs in results["profile_samples"].items():
    results["profile_samples"][key] = round(
        67.5 * sum(n * t for n, t in pairs) / sum(n for n, t in pairs), 1
    )
results["windows"] = []
for start in range(stamps[0], stamps[-1] - 5 * 10**9 + 1, 5 * 10**9):
    end = start + 5 * 10**9
    result = score([r for r in rows if r[0] >= start and r[1] <= end])
    # The first presentation anchors the measurement, so count subsequent ones.
    result["fps"] = sum(start < t <= end for t in stamps) / 5
    results["windows"].append(result)
assert [w["fps"] for w in results["windows"]] == ref["fps5"]
Path(__file__).with_name("motion.json").write_text(json.dumps(results, indent=2) + "\n")
print(score(rows))
for x in results["windows"]:
    print(x["fps"], x["cpu"], x["scene"])
