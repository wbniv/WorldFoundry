"""Score downloaded coordinator runs under ROOT/cast{1,2}/run-{cycle,third,half,full,dark}."""

from pathlib import Path
import json
import re
import sys
import collections
from statistics import mean, median

base = Path(sys.argv[1])
out = Path(__file__).parent
out.mkdir(exist_ok=True)
N = 10**9


def read(p):
    return json.loads(p.read_text())


def run(folder):
    dev = folder.parent.name
    mode = folder.name.removeprefix("run-")
    job = read(folder / "receipt.json")
    assert (
        job["status"] == "succeeded" and job["device"] == "chromecast-test-0" + dev[-1]
    )
    apk = read(folder / "apk-installations.json")[0]
    assert (
        apk["status"] == "verified" and apk["input"] == apk["installed_sha256"] + ".apk"
    )
    summary = read(folder / "summary.json")["runs"][0]
    assert not summary["sampling_holes"] and not summary["empty_sample_indices"]
    stamps = read(folder / "run-1/presents-ns.json")
    assert stamps == sorted(set(stamps)) and stamps[-1] - stamps[0] > N * (
        summary["duration_seconds"] - 1
    )
    log = (
        (folder / "wf.log")
        .read_text(errors="replace")
        .rsplit("=== wf_dream start level ", 1)[-1]
    )
    surface = "1920x1080" if dev == "cast1" else "3840x2160"
    assert "surface=" + surface in log and "Lighting targets unavailable" not in log
    assert "zforth compile error" not in log
    fps5 = [
        sum(t + i * N < s <= t + (i + 5) * N for s in stamps) / 5
        for t in [stamps[0]]
        for i in range(0, int((stamps[-1] - t) / N) - 4, 5)
    ]
    result = dict(
        job=job["job"],
        device=dev,
        mode=mode,
        sha256=apk["installed_sha256"],
        surface=surface,
        refresh_hz=round(1000 / summary["refresh_ms"], 2),
        fps=summary["fps"],
        fps5=fps5,
        presents=stamps,
        thermal=re.findall(
            r"Thermal Status: (\d+)", (folder / "thermal.txt").read_text()
        ),
    )
    windows = []
    for line in log.split("frame-window: ")[1:]:
        a, b = map(int, re.match(r"start-ns=(\d+) end-ns=(\d+)", line).groups())
        if not stamps[0] <= a < b <= stamps[-1]:
            continue
        values = {
            k: float(v)
            for k, v in re.findall(
                r"frame-count: ([\w-]+) frames=\d+ mean=([\d.]+)", line
            )
        }
        if values["static-bakes"]:
            continue
        windows.append((a, b, values, line))
    assert windows
    result["workload"] = {
        k: round(mean(w[2][k] for w in windows), 2)
        for k in ("draws", "faces-submitted", "frustum-meshes", "batched-meshes")
    }
    if mode == "cycle":
        changes = [
            (int(t), size)
            for t, size in re.findall(
                r"scene-size: start-ns=(\d+) requested=\S+ actual=(\S+) output=", log
            )
        ]
        visits = []
        for t, size in changes:
            a, b = t + 2 * N, t + 13 * N
            if (
                a < stamps[0]
                or b > stamps[-1]
                or sum(v["size"] == size for v in visits) >= 2
            ):
                continue
            counts = [
                sum(a + i * N < s <= a + (i + 1) * N for s in stamps) for i in range(11)
            ]
            visits.append(
                dict(size=size, start_ns=a, seconds=counts, fps=sum(counts) / 11)
            )
        assert collections.Counter(v["size"] for v in visits) == {
            key: 2
            for key in [
                "320x240",
                "640x360",
                "640x540",
                "800x450",
                "960x540",
                "1280x720",
            ]
        }
        assert all(
            ("Scene lighting " + size + ", 3 levels") in log for _, size in changes
        )
        result["visits"] = visits
        print(
            dev,
            collections.Counter(v["size"] for v in visits),
            [(v["size"], round(v["fps"], 2)) for v in visits],
        )
    else:
        assert (
            "lighting-profile: view=0 size="
            + surface
            + " bloom="
            + ("0" if mode == "dark" else "1")
            in log
        )
        size = re.findall("Scene lighting (\\d+x\\d+), 3 levels", log)[-1]
        result["size"] = size
        result["bloom"] = mode != "dark"
        assert result["workload"]["draws"] == 149
        assert (
            int(size.split("x")[0])
            == int(surface.split("x")[0])
            // {"third": 3, "half": 2, "full": 1, "dark": 1}[mode]
        )
        matches = re.findall(
            r"render-gpu: start-ns=(\d+) scene-ns=(\d+) bloom-ns=(\d+) composite-ns=(\d+)",
            log,
        )
        q = [
            [round(int(v) * 67500 / N, 2) for v in row]
            for start, *row in matches
            if any(a <= int(start) < b for a, b, *_ in windows)
        ]
        result["queries_scanlines"] = q
        result["disjoint_messages"] = log.count("render-gpu: discarded disjoint")
        result["medians"] = [round(median(x), 1) for x in zip(*q)]
        print(
            dev,
            mode,
            size,
            round(summary["fps"], 2),
            min(fps5),
            max(fps5),
            len(q),
            result["medians"],
            result["disjoint_messages"],
            result["workload"]["draws"],
        )
    (out / (dev + "-" + mode + ".json")).write_text(json.dumps(result, indent=1) + "\n")


for f in sorted(base.glob("cast*/run-*/receipt.json")):
    if "restore" not in str(f):
        run(f.parent)
