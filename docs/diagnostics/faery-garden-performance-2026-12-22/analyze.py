"""Extract complete detailed-render and live pacing samples from coordinator evidence."""

from pathlib import Path
from statistics import mean, median
from collections import Counter
import json
import re
import sys

N = 10**9
SCAN = 60 * 1125 / N
OUT = Path(__file__).parent
STAGES = (
    "setup update begin scene overlay before_swap swap after_swap between total".split()
)
PHASES = {
    "batch": ["all", "bounds", "grouped", "both"],
    "groups": ["all", "no plants", "neither", "no residents"],
    "beds": ["all", "no trios", "no oak flowers", "no houses"],
}


def measured(folder):
    def read(name):
        return json.loads((folder / name).read_text())

    receipt = read("receipt.json")
    assert (
        receipt["status"] == "succeeded" and receipt["device"] == "chromecast-test-01"
    )
    name = folder.name.removeprefix("run-")
    assert read("launch-intent.json")["intent"]["extras"][
        "org.worldfoundry.screensaver.LEVEL"
    ] == ("faery_garden" if name == "walk" else "fg_" + name)
    run = read("summary.json")["runs"][0]
    assert not run["sampling_holes"] and not run["empty_sample_indices"]
    apk = read("apk-installations.json")[0]
    assert apk["status"] == "verified"
    assert apk["input"] == apk["installed_sha256"] + ".apk"
    stamps = read("run-1/presents-ns.json")
    assert (
        sorted(set(stamps)) == stamps
        and stamps[-1] - stamps[0] >= (int(run["duration_seconds"]) - 1) * N
    )
    log = (folder / "wf.log").read_text(errors="replace")
    # The shared log includes earlier games. The release build omits profiler
    # banners. Færy Garden is zero-based entry 23 in this 25-level manifest.
    log = log.rsplit("=== wf_dream start level ", 1)[-1]
    if name == "walk":
        assert log.startswith("23 of 25 ===") and 'texture="garden.tga"' in log
        assert "frame-pacing:" not in log and "render-samples:" not in log
    else:
        assert "type=FaerySettings" in log
        assert "lighting-profile: view=0 size=1920x1080 bloom=1" in log
    assert re.findall(r"Scene lighting (\S+), (\d+) levels", log)[-1] == (
        "640x360",
        "3",
    )
    assert "zforth compile error" not in log

    def count(a, b):
        return sum(a < t <= b for t in stamps)

    fps5 = [
        count(stamps[0] + i * N, stamps[0] + (i + 5) * N) / 5
        for i in range(0, int(run["duration_seconds"]), 5)
        if stamps[0] + (i + 5) * N <= stamps[-1]
    ]
    result = dict(
        job=receipt["job"],
        sha256=apk["installed_sha256"],
        window_seconds=run["duration_seconds"],
        refresh_hz=round(1000 / run["refresh_ms"], 2),
        thermal=re.findall(
            r"Thermal Status: (\d+)", (folder / "thermal.txt").read_text()
        ),
        presents_ns=stamps,
        fps5=fps5,
        overall_fps=run["fps"],
    )
    windows = []
    for part in log.split("frame-window: ")[1:]:
        a, b = map(int, re.match(r"start-ns=(\d+) end-ns=(\d+)", part).groups())
        if not stamps[0] <= a < b <= stamps[-1]:
            continue
        counters = {
            k: float(v)
            for k, v in re.findall(
                r"frame-count: ([\w-]+) frames=\d+ mean=([\d.]+)", part
            )
        }
        assert counters
        if counters["static-bakes"]:
            continue
        windows.append((a, b, counters, part))

    def workload(rows):
        assert rows
        return {
            k: round(mean(r[2][k] for r in rows), 2)
            for k in (
                "render-actors",
                "draws",
                "static-draws",
                "faces-submitted",
                "triangles",
                "uploads",
                "upload-bytes",
                "static-index-bytes",
                "static-cull-exact-faces",
                "fish-deformations",
            )
        }

    if name == "fixed":
        result["workload"] = workload(windows)
        totals = Counter()
        stages = Counter()
        for a, b, c, part in windows:
            m = re.search(
                r"render-samples: cpu=(\d+) cpu-ms=([\d.]+) control=(\d+) control-ms=([\d.]+) gpu=(\d+) gpu-frame-ms=([\d.]+)",
                part,
            )
            n, time, ctrl, ct, gpu, gt = map(float, m.groups())
            totals.update(dict(n=n, time=time, ctrl=ctrl, ct=ct, gpu=gpu, gt=gt))
            values = {
                k: float(v)
                for k, v in re.findall(r"render-cpu: (\w+) sum-ms=([\d.]+)", part)
            }
            assert abs(sum(values.values()) - time) < 0.00002
            stages.update(values)
        # Elapsed query intervals probe different GPU passes on the same frame.
        # Keep separate from each other and from main-thread CPU attribution.
        queries = [
            [int(t) * SCAN for t in times]
            for start, *times in re.findall(
                r"render-gpu: start-ns=(\d+) scene-ns=(\d+) bloom-ns=(\d+) composite-ns=(\d+)",
                log,
            )
            if any(a <= int(start) < b for a, b, *_ in windows)
        ]
        result["detail"] = dict(
            windows=len(windows),
            detailed=int(totals["n"]),
            controls=int(totals["ctrl"]),
            probes=int(totals["gpu"]),
            recorded_queries=len(queries),
            gpu_medians=dict(
                zip(
                    ("scene", "bloom", "composite"),
                    (round(median(q), 1) for q in zip(*queries)),
                )
            ),
            normal=round(67.5 * totals["ct"] / totals["ctrl"], 1),
            instrumented=round(67.5 * totals["time"] / totals["n"], 1),
            sections={
                k: round(t * 67.5 / totals["n"], 1) for k, t in stages.most_common()
            },
        )
        print(name, run["fps"], fps5, result["detail"], result["workload"])
    elif name in PHASES:
        result["visits"] = visits(log, stamps, windows, count, workload, PHASES[name])
    elif name == "walk":
        print(name, run["fps"], fps5)
    else:
        raise ValueError(name)
    (OUT / (name + ".json")).write_text(json.dumps(result, indent=1) + "\n")


def visits(log, stamps, windows, count, workload, labels):
    frames = []
    if labels == PHASES["batch"]:
        stamps = [t for t in stamps if t <= stamps[0] + 136 * N]
    changes = []
    pending = None
    for line in log.splitlines():
        marker = re.search(r"FG ([\d.]+) ([\d.]+)", line)
        if marker:
            sec, phase = map(float, marker.groups())
            assert int(sec // 15) == phase
            pending = (sec, int(phase))
        m = re.search(r"frame-pacing: wall-ns=([0-9,]+) cpu-ns=([0-9,]+)", line)
        if not m:
            continue
        w, c = [list(map(int, row.split(","))) for row in m.groups()]
        assert len(w) == len(c) == 9 and w == sorted(w) and c == sorted(c)
        if pending is not None:
            sec, phase = pending
            if not changes or changes[-1][1] != phase:
                changes.append((w[0], phase, sec))
            pending = None
        frames.append((w, c))

    def costs(rows, key):
        intervals = []
        for i in rows:
            v = frames[i][key] + [frames[i + 1][key][0]]
            assert v == sorted(v)
            intervals.append([b - a for a, b in zip(v, v[1:])] + [v[-1] - v[0]])
        return {
            k: round(mean(s) * SCAN, 1)
            for k, s in zip(STAGES, zip(*intervals), strict=True)
        }

    result = []
    for (lo, phase, sec), (hi, next_phase, _) in zip(changes, changes[1:]):
        start, end = lo + 2 * N, lo + 13 * N
        if start < stamps[0] or end > stamps[-1] or sec % 15 > 0.5:
            continue
        assert (phase + 1) % 4 == next_phase and abs((hi - lo) / N - 15) < 0.5
        rows = [
            i
            for i in range(len(frames) - 1)
            if frames[i][0][0] >= start and frames[i + 1][0][0] <= end
        ]
        assert abs(count(start, end) - len(rows)) <= 4
        cpu, wall = costs(rows, 1), costs(rows, 0)
        clean = [w for w in windows if lo + N <= w[0] and w[1] <= hi - N]
        counts = workload(clean)
        h = Counter(
            round((b - a) * 59.94 / N)
            for a, b in zip(stamps, stamps[1:])
            if start <= a < b <= end
        )
        result.append(
            dict(
                label=labels[phase],
                start_ns=start,
                frames=len(rows),
                fps=count(start, end) / 11,
                fps_by_second=[
                    count(start + j * N, start + (j + 1) * N) for j in range(11)
                ],
                cpu=cpu,
                wall=wall,
                refresh_intervals=h,
                workload=counts,
            )
        )
        print(
            labels[phase],
            round(count(start, end) / 11, 2),
            cpu["total"],
            wall["total"],
            counts["draws"],
            counts["faces-submitted"],
        )
    assert all(sum(v["label"] == label for v in result) >= 2 for label in labels)
    return result


if __name__ == "__main__":
    for arg in sys.argv[1:]:
        measured(Path(arg))
