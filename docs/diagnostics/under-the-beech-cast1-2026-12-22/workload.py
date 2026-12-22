"""Compare live Beech scene workloads against presented frames on two Chromecasts."""

from collections import Counter, defaultdict
from itertools import groupby
from pathlib import Path
from statistics import mean
import json
import re
import sys

from measure import N
from pacing import costs, publish, verified_run

MODES = (
    "Normal",
    "No local",
    "No vertex",
    "Unlit",
    "No texture",
    "No blend",
    "Minimal",
    "Depth only",
    "Discard",
    "Overdraw",
)


def analyze(path, device):
    maps = path.name == "sampling"
    duration, span = (75, 15) if maps else (225, 10)
    out, run, points, log = verified_run(
        path, device, duration=duration, fixed_100=True
    )
    stamps = run["presents_ns"]
    records = {
        int(m[1]): tuple(map(int, m.groups()[1:]))
        for m in re.finditer(
            r"gpu-workload: start-ns=(\d+) mode=(\d+) draws=(\d+) textured=(\d+) blended=(\d+) cutouts=(\d+) triangles=(\d+)",
            log,
        )
    }
    expected = {0, 4} if maps else set(range(10)) - {4}
    actual = defaultdict(list)
    out["timeline"] = []
    for mode, group in groupby(points, key=lambda p: records[p[0][0]][0]):
        frames = list(group)
        # Derive boundaries from the actual program selection. The first and
        # last visit may be partial. Leave two seconds for transitions.
        a = frames[0][0][0]
        length = span - 4
        lo, hi = a + 2 * N, a + (span - 2) * N
        if lo < stamps[0] or hi > stamps[-1] or hi > frames[-1][0][-1]:
            continue
        assert mode in expected
        middle = [(w, c) for w, c in frames if lo <= w[0] and w[-1] <= hi]
        assert all(b[0][-1] - b[0][0] < N for b in middle)
        by_second = [
            sum(lo + i * N < s <= lo + (i + 1) * N for s in stamps)
            for i in range(length)
        ]
        assert abs(len(middle) - sum(by_second)) <= 5
        visits = actual[mode]
        visits.append((middle, by_second))
        out["timeline"].append(
            dict(
                start=round((lo - stamps[0]) / N, 2),
                mode=MODES[mode],
                fps=round(mean(by_second), 2),
                seconds=by_second,
            )
        )
    assert actual.keys() == expected, actual.keys()
    draws = 878 if maps else 483
    windows = [
        w["counts"]
        for w in run["windows"]
        if stamps[0] <= w["start_ns"] and w["end_ns"] <= stamps[-1]
    ]
    assert windows and all(
        w["draws"] == draws and w["faces-submitted"] == 128548 and w["matte-draws"] == 1
        for w in windows
    )
    out["draws"] = draws
    for mode in sorted(actual):
        visits = actual[mode]
        assert len(visits) >= 2, (mode, len(visits))
        entries = [point for group, _ in visits for point in group]
        counts = Counter(records[w[0]][1:-1] for w, c in entries)
        assert len(counts) == 1, counts
        scene, textured, blended, cutouts = next(iter(counts))
        assert scene == draws - 1 and textured == (305 if maps else 0) and not cutouts
        triangles = [records[w[0]][-1] for w, c in entries]
        assert min(triangles) > 65000 and max(triangles) < 65500
        fps = [mean(values) for _, values in visits]
        wall = costs(w for w, c in entries)
        cpu = costs(c for w, c in entries)
        out["views"][MODES[mode]] = dict(
            fps=round(mean(fps), 3),
            visits=[round(x, 2) for x in fps],
            frames=len(entries),
            scene_draws=scene,
            textured=textured,
            blended=blended,
            cutouts=cutouts,
            triangles=[min(triangles), max(triangles)],
            wall=wall,
            cpu=cpu,
        )
        print(
            device[-1],
            path.name,
            MODES[mode],
            round(mean(fps), 2),
            [round(x, 2) for x in fps],
            "cpu",
            cpu["total"],
            "scene",
            cpu["scene"],
            "off",
            round(wall["total"] - cpu["total"]),
            "blended",
            blended,
        )
    return out


if __name__ == "__main__":
    root = Path(sys.argv[1])
    data = {}
    for i in (1, 2):
        for name in ("workload", "sampling"):
            path = root / f"cast{i}" / name
            if (path / "receipt.json").exists():
                data[f"cast{i}_{name}"] = analyze(path, f"chromecast-test-0{i}")
    if data:
        assert len({v["apk"] for v in data.values()}) == 1
        (root / "results.json").write_text(json.dumps(data, indent=2) + "\n")
    if len(data) == 4:
        publish("workload", "workload", data, "workload.html")
