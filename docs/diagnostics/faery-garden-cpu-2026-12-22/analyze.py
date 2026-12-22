"""python3 analyze.py ROOT, where ROOT/run-{pacing,render} hold cast1 evidence."""

from collections import Counter
import json
from pathlib import Path
import re
from statistics import mean
import sys

N = 10**9
SCAN = 60 * 1125 / N
STAGES = (
    "setup update begin scene overlay before_swap swap after_swap between total".split()
)


def analyze(folder):
    def read(name):
        return json.loads((folder / name).read_text())

    receipt = read("receipt.json")
    assert (
        receipt["status"] == "succeeded" and receipt["device"] == "chromecast-test-01"
    )
    assert (
        read("launch-intent.json")["intent"]["extras"][
            "org.worldfoundry.screensaver.LEVEL"
        ]
        == "fg_third"
    )
    apk = read("apk-installations.json")[0]
    assert (
        apk["status"] == "verified" and apk["input"] == apk["installed_sha256"] + ".apk"
    )
    run = read("summary.json")["runs"][0]
    assert not run["sampling_holes"] and not run["empty_sample_indices"]
    stamps = read("run-1/presents-ns.json")
    assert (
        sorted(set(stamps)) == stamps
        and stamps[-1] - stamps[0] >= (run["duration_seconds"] - 1) * N
    )
    log = (
        (folder / "wf.log")
        .read_text(errors="replace")
        .rsplit("=== wf_dream start level ", 1)[-1]
    )
    assert "surface=1920x1080" in log and "Lighting targets unavailable" not in log
    frames = [
        [list(map(int, row.split(","))) for row in pair]
        for pair in re.findall(r"frame-pacing: wall-ns=([0-9,]+) cpu-ns=([0-9,]+)", log)
    ]
    windows = []
    for part in log.split("frame-window: ")[1:]:
        lo, hi = map(int, re.match(r"start-ns=(\d+) end-ns=(\d+)", part).groups())
        if stamps[0] <= lo < hi <= stamps[-1]:
            windows.append((lo, hi, part))

    def analyze_windows(parts):
        sums = Counter()
        nums = Counter()
        counts = Counter()
        stages = Counter()
        n = ctrl = time = ct = gpu = 0
        for part in parts:
            counters = {
                k: float(v)
                for k, v in re.findall(
                    r"frame-count: ([\w-]+) frames=\d+ mean=([\d.]+)", part
                )
            }
            assert counters["static-bakes"] == 0
            counts.update(counters)
            for k, frames_seen, avg in re.findall(
                r"frame-profile: (update|actors|director) frames=(\d+) mean=([\d.]+)",
                part,
            ):
                sums[k] += int(frames_seen) * float(avg) * 67.5
                nums[k] += int(frames_seen)
            samples = re.search(
                r"render-samples: cpu=(\d+) cpu-ms=([\d.]+) control=(\d+) control-ms=([\d.]+) gpu=(\d+)",
                part,
            )
            if samples:
                x, t, y, c, g = map(float, samples.groups())
                costs = {
                    k: float(v)
                    for k, v in re.findall(r"render-cpu: (\w+) sum-ms=([\d.]+)", part)
                }
                assert abs(sum(costs.values()) - t) < 0.00002
                stages.update(costs)
                n += x
                time += t
                ctrl += y
                ct += c
                gpu += g
        result = dict(
            windows=len(parts),
            counts={k: round(v / len(parts), 2) for k, v in counts.items()},
        )
        result["update_samples"] = {k: round(v / nums[k], 1) for k, v in sums.items()}
        if n:
            result.update(
                samples=int(n),
                controls=int(ctrl),
                gpu_excluded=int(gpu),
                detailed=round(time * 67.5 / n, 1),
                control=round(ct * 67.5 / ctrl, 1),
                stages={k: round(v * 67.5 / n, 1) for k, v in stages.most_common()},
            )
        return result

    changes = [
        (int(t), size)
        for t, size in re.findall(
            r"scene-size: start-ns=(\d+) requested=\S+ actual=(\S+) output=1920x1080",
            log,
        )
    ]
    visits = []
    for t, size in changes:
        lo, hi = t + 2 * N, t + 13 * N
        if (
            lo < stamps[0]
            or hi > stamps[-1]
            or sum(v["size"] == size for v in visits) >= 2
        ):
            continue
        fps = [sum(s <= p < s + N for p in stamps) for s in range(lo, hi, N)]
        v = dict(size=size, start_ns=lo, fps=fps, mean_fps=round(mean(fps), 2))
        if frames:
            rows = [
                i
                for i in range(len(frames) - 1)
                if lo <= frames[i][0][0] < frames[i + 1][0][0] <= hi
            ]
            assert abs(len(rows) - sum(fps)) <= 4
            v["frames"] = len(rows)
            for key, label in enumerate(("wall", "cpu")):
                intervals = []
                for i in rows:
                    f = frames[i][key] + [frames[i + 1][key][0]]
                    assert len(f) == 10 and f == sorted(f)
                    intervals.append([b - a for a, b in zip(f, f[1:])] + [f[-1] - f[0]])
                v[label + "_within_30fps"] = sum(
                    row[-1] * SCAN <= 2250 for row in intervals
                )
                v[label] = {
                    k: round(mean(vals) * SCAN, 1)
                    for k, vals in zip(STAGES, zip(*intervals), strict=True)
                }
        visits.append(v)
    details = {}
    for size in sorted({v["size"] for v in visits}):
        parts = [
            p
            for x, y, p in windows
            if any(
                v["size"] == size
                and v["start_ns"] - N <= x < y <= v["start_ns"] + 12 * N
                for v in visits
            )
        ]
        assert parts
        stats = analyze_windows(parts)
        same = [v for v in visits if v["size"] == size]
        stats["fps"] = round(mean(f for v in same for f in v["fps"]), 2)
        if frames:
            total = sum(v["frames"] for v in same)
            stats["frames"] = total
            for key in ("cpu", "wall"):
                stats[key] = {
                    stage: round(
                        sum(v[key][stage] * v["frames"] for v in same) / total, 1
                    )
                    for stage in STAGES
                }
                stats[key + "_within_30fps"] = sum(
                    v[key + "_within_30fps"] for v in same
                )
        details[size] = stats
    return dict(
        job=receipt["job"],
        refresh_hz=round(1000 / run["refresh_ms"], 2),
        apk=apk["installed_sha256"],
        thermal=re.findall(
            r"Thermal Status: (\d+)", (folder / "thermal.txt").read_text()
        ),
        visits=visits,
        details=details or analyze_windows([p for x, y, p in windows]),
    )


if __name__ == "__main__":
    root = Path(sys.argv[1])
    results = {mode: analyze(root / ("run-" + mode)) for mode in ("pacing", "render")}
    for mode, r in results.items():
        assert Counter(v["size"] for v in r["visits"]) == {"800x450": 2, "320x240": 2}
        assert ("cpu" in r["visits"][0]) == (mode == "pacing")
        assert ("control" in r["details"]["800x450"]) == (mode == "render")
    Path(__file__).with_name("summary.json").write_text(
        json.dumps(results, indent=2) + "\n"
    )
