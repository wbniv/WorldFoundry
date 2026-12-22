"""Isolate the cost of two ground triangles using real Cast1 presents."""

from collections import Counter, defaultdict
from itertools import groupby
import json
from pathlib import Path
import re
from statistics import mean
import sys

from measure import N
from pacing import costs, publish, verified_run
from workload import MODES

# The first Normal slot hides the floor. The second keeps it visible.
CYCLE = (
    "Empty",
    "No local",
    "No vertex",
    "Unlit",
    "Depth only",
    "Normal",
    "No blend",
    "Minimal",
    "Discard",
    "Overdraw",
)
SURFACE = ("Normal", "Short", "Lamps off", "Receive off")
OUTPUT = ("Empty", "Normal")
TESTS = {
    "floor": (225, (5,) * 4, CYCLE),
    "surface": (135, (0, 1, 2, 3), SURFACE),
    "resolve": (75, (0, 1, 0, 1), OUTPUT),
    "raw": (75, (0, 1, 0, 1), OUTPUT),
}


def shader_windows(points, records):
    def label(point):
        mode, draws, *_ = records[point[0][0]]
        if mode == 0 and draws == 0:
            return "Empty"
        return MODES[mode]

    for name, group in groupby(points, label):
        frames = list(group)
        start = frames[0][0][0]
        # Only complete, stationary visits are scored. Trim two seconds at each end.
        if frames[-1][0][-1] >= start + 8 * N:
            yield name, start + 2 * N, 6


def analyze(path):
    key = path.name
    duration, sequence, expected = TESTS[key]
    out, run, points, log = verified_run(
        path, "chromecast-test-01", duration=duration, floor_sequence=sequence
    )
    assert "zforth compile error" not in log and "zforth error" not in log
    stamps = run["presents_ns"]
    records = {
        int(m[1]): tuple(map(int, m.groups()[1:]))
        for m in re.finditer(
            r"gpu-workload: start-ns=(\d+) mode=(\d+) draws=(\d+) textured=(\d+) blended=(\d+) cutouts=(\d+) triangles=(\d+)",
            log,
        )
    }
    windows = [
        w["counts"]
        for w in run["windows"]
        if stamps[0] <= w["start_ns"] and w["end_ns"] <= stamps[-1]
    ]
    assert windows and all(
        w["level-objects"] == 15 and w["matte-draws"] == 0 for w in windows
    )
    for counter in ("frustum-meshes", "frustum-faces", "batched-meshes"):
        assert all(w[counter] == 0 for w in windows), counter
    if key == "floor":
        visits = shader_windows(points, records)
    else:
        visits = (
            (expected[v["floor_test"]], v["start_ns"], 11) for v in run["samples"]
        )
    out["timeline"] = []
    grouped = defaultdict(list)
    for name, lo, length in visits:
        hi = lo + length * N
        if lo < stamps[0] or hi > stamps[-1]:
            continue
        active = int(name != "Empty")
        wanted = (
            MODES.index(name) if key == "floor" and active else 0,
            active,
            0,
            0,
            0,
            active * 2,
        )
        middle = [(w, c) for w, c in points if lo <= w[0] and w[-1] <= hi]
        actual = Counter(records[w[0]] for w, c in middle)
        assert set(actual) == {wanted}, (name, actual)
        seconds = [
            sum(lo + i * N < stamp <= lo + (i + 1) * N for stamp in stamps)
            for i in range(length)
        ]
        assert abs(sum(seconds) - len(middle)) <= 6, (name, sum(seconds), len(middle))
        assert all(w[-1] - w[0] < N for w, c in middle)
        grouped[name].append((mean(seconds), middle))
        out["timeline"].append(
            dict(
                name=name,
                start=round((lo - stamps[0]) / N, 2),
                fps=round(mean(seconds), 3),
                seconds=seconds,
            )
        )
    assert set(expected) == set(grouped)
    for name in expected:
        values = grouped[name]
        assert len(values) >= 2, (name, len(values))
        samples = [f for _, visit in values for f in visit]
        rates = [fps for fps, _ in values]
        wall = costs(w for w, c in samples)
        cpu = costs(c for w, c in samples)
        out["views"][name] = dict(
            fps=round(mean(rates), 3),
            visits=[round(v, 2) for v in rates],
            frames=len(samples),
            scene_draws=int(name != "Empty"),
            triangles=2 * int(name != "Empty"),
            wall=wall,
            cpu=cpu,
        )
        print(
            key,
            name,
            round(mean(rates), 2),
            [round(v, 2) for v in rates],
            "normalized scanlines",
            wall["total"],
            "cpu",
            cpu["total"],
            "setup",
            wall["begin"],
            "swap",
            wall["egl"],
        )
    return out


if __name__ == "__main__":
    root = Path(sys.argv[1])
    results = {}
    for test in TESTS:
        directory = root / "cast1" / test
        if (directory / "receipt.json").exists():
            results[test] = analyze(directory)
    if results:
        assert len({r["apk"] for r in results.values()}) == 1
        (root / "results.json").write_text(json.dumps(results, indent=2) + "\n")
    if len(results) == len(TESTS):
        publish("floor", "floorReport", results, "floor.html")
