"""Pair complete StepFrame and SurfaceFlinger intervals inside steady Beech visits."""

from collections import Counter
from pathlib import Path
from statistics import mean
from math import ceil
import json
import re
import sys

from measure import N, OUT, profile

STAGES = (
    "setup",
    "update",
    "begin",
    "scene",
    "overlay",
    "before_egl",
    "egl",
    "after_egl",
    "between",
)
STATES = {
    "empty": (0, 67, 77276),
    "single": (100, 483, 128548),
    "grouped": (100, 181, 128548),
}
UNIT = 60 * 1125 / N


def frames(log):
    prev = None
    for row in re.finditer(r"frame-pacing: wall-ns=([0-9,]+) cpu-ns=([0-9,]+)", log):
        wall, cpu = [list(map(int, chunk.split(","))) for chunk in row.groups()]
        if len(wall) != 9 or len(cpu) != 9 or not wall[6]:
            prev = None
            continue
        assert wall == sorted(wall) and cpu == sorted(cpu)
        if prev:
            w, c = prev
            w.append(wall[0])
            c.append(cpu[0])
            assert w[-1] >= w[-2] and c[-1] >= c[-2]
            yield w, c
        prev = wall, cpu


def costs(values):
    vectors = []
    for stamps in values:
        parts = [b - a for a, b in zip(stamps, stamps[1:])]
        vectors.append(parts + [sum(parts)])
    return {
        part: round(mean(series) * UNIT, 1)
        for part, series in zip((*STAGES, "total"), zip(*vectors), strict=True)
    }


def verified_run(path, device, *, duration=135, fixed_100=False, floor_sequence=None):
    def read(name):
        return json.loads((path / name).read_text())

    receipt = read("receipt.json")
    assert receipt["device"] == device and receipt["status"] == "succeeded"
    assert (
        read("launch-intent.json")["intent"]["extras"][
            "org.worldfoundry.screensaver.LEVEL"
        ]
        == "beech_" + path.name
    )
    raw = path.name == "raw"
    log = (path / "wf.log").read_text(errors="replace")
    modes = list(
        re.finditer(r"lighting-profile: view=(\d+) size=(\S+) bloom=(\d+)", log)
    )
    # The mode log is emitted once. Android may then resize a 4K surface
    # during warmup without changing modes. Require the last viewport AND
    # the last allocation to be native before the first scored presentation.
    mode = modes[-1]
    bloom = "0" if raw or (floor_sequence and path.name == "resolve") else "1"
    assert (mode[1], mode[3]) == ("5" if raw else "0", bloom)
    view = list(re.finditer(r"surface=(\S+) viewport=(\S+)", log))[-1]
    assert view.groups() == ("1920x1080", "0,0,1920x1080")
    ready = max(mode.end(), view.end())
    if mode[2] != "1920x1080":
        assert view.start() > mode.end()
    if not raw:
        target = list(re.finditer(r"Scene lighting (\S+), (\d+) levels", log))[-1]
        assert target.groups() == ("1920x1080", "3")
        ready = max(ready, target.end())
    trial = path.name == "clear"
    sequence = (100,) * 4 if trial else (0, 100, 100, 100)
    if path.name == "bench":
        sequence = (0, 1, 3, 7)
    run = profile(
        path,
        sequence=floor_sequence or sequence,
        direct=raw,
        fixed_100=fixed_100,
        floor_probe=floor_sequence is not None,
    )
    assert run["run"]["duration_seconds"] == duration
    points = list(frames(log[ready:]))
    stamps = run["presents_ns"]
    assert points[0][0][-1] < stamps[0]
    periods = {
        int(s["raw"].splitlines()[0])
        for s in read("run-1/samples.json")
        if s.get("raw")
    }
    assert len(periods) == 1
    period = periods.pop()
    out = dict(
        native_lead_seconds=round((stamps[0] - points[0][0][-1]) / N, 2),
        job=receipt["job"],
        apk=run["sha256"],
        thermal=run["thermal"],
        refresh_ns=period,
        series=run["five_second_fps"],
        views={},
    )
    return out, run, points, log[ready:]


def analyze(path, device):
    out, run, points, log = verified_run(path, device)
    period = out["refresh_ns"]
    stamps = run["presents_ns"]
    trial = path.name == "clear"
    if trial:
        intervals = {
            int(row[1]): tuple(map(int, row.groups()[1:]))
            for row in re.finditer(
                r"window-profile: start-ns=(\d+) deferred=([01]) clear=(\d+),(\d+) bind=(\d+),(\d+) draw=(\d+),(\d+)",
                log,
            )
        }
        schedule = ("early", "deferred") * 2
        states = {k: STATES["single"] for k in schedule}
    else:
        schedule = ("empty", "single", "grouped", "single")
        states = STATES
    visits = run["samples"]
    for v in visits:
        phase = int((v["start_ns"] / N + run["offset_seconds"]) // 15) % 4
        v["state"] = schedule[phase]
    if trial:
        assert len(visits) >= 8
        assert all(a["state"] != b["state"] for a, b in zip(visits, visits[1:]))
        out["timeline"] = [
            dict(
                start=round((v["start_ns"] - stamps[0]) / N, 2),
                state=v["state"],
                fps=round(v["fps"], 2),
            )
            for v in visits
        ]
    for state, (houses, draws, faces) in states.items():
        rows = [v for v in visits if v["state"] == state]
        assert len(rows) >= 2 and all(v["houses"] == houses for v in rows)
        windows = [run["windows"][i] for r in rows for i in r["cpu_windows"]]
        assert windows
        for w in windows:
            counts = w["counts"]
            assert counts["draws"] == draws and counts["faces-submitted"] == faces, (
                state,
                counts,
            )
        selected = []
        gaps = Counter()
        for r in rows:
            lo = r["start_ns"]
            hi = lo + 11 * N
            group = [(w, c) for w, c in points if lo <= w[0] and w[-1] <= hi]
            assert group and abs(len(group) - r["frames"]) <= 5, (
                len(group),
                r["frames"],
            )
            selected.extend(group)
            gaps.update(
                round((b - a) / period)
                for a, b in zip(stamps, stamps[1:])
                if lo <= a < b <= hi
            )
        wall = costs(w for w, c in selected)
        cpu = costs(c for w, c in selected)
        swap = sorted((w[7] - w[6] - (c[7] - c[6])) * UNIT for w, c in selected)
        summary = dict(
            fps=mean(r["fps"] for r in rows),
            visits=[r["fps_by_second"] for r in rows],
            draws=draws,
            faces=faces,
            frames=len(selected),
            wall=wall,
            cpu=cpu,
            egl_non_cpu_p95=round(swap[ceil(0.95 * len(swap)) - 1], 1),
            gaps=dict(sorted(gaps.items())),
        )
        if trial:
            observed = [intervals[w[0]] for w, c in selected]
            assert all(
                x[0] == int(state == "deferred") and min(x[1::2]) > 0 for x in observed
            )
            for (w, c), x in zip(selected, observed, strict=True):
                # Clear is inside render setup for the control, inside scene otherwise.
                assert x[1] <= (w[4] - w[3] if x[0] else w[3] - w[2])
                assert x[3] + x[5] + x[0] * x[1] <= w[4] - w[3]
            for j, key in enumerate(("window_clear", "window_bind", "composite_draw")):
                wall[key] = round(mean(x[1 + 2 * j] for x in observed) * UNIT, 1)
                cpu[key] = round(mean(x[2 + 2 * j] for x in observed) * UNIT, 1)
            waits = sorted((x[1] - x[2]) * UNIT for x in observed)
            summary["clear_non_cpu_p50"] = round(waits[ceil(0.5 * len(waits)) - 1], 1)
            summary["clear_non_cpu_p95"] = round(waits[ceil(0.95 * len(waits)) - 1], 1)
        print(device, path.name, state, round(summary["fps"], 2), wall, cpu)
        out["views"][state] = summary
    return out


def publish(name, function, data, page_name="pacing.html"):
    folder = OUT / "native"
    page = folder / page_name
    html, count = re.subn(
        rf"^{function}\(.*\);$",
        function + "(" + json.dumps(data, separators=(",", ":")) + ");",
        page.read_text(),
        flags=re.MULTILINE,
    )
    assert count == 1
    (folder / (name + ".json")).write_text(json.dumps(data, indent=2) + "\n")
    page.write_text(html)


if __name__ == "__main__":
    root = Path(sys.argv[1])
    data = {}
    if (root / "cast1/clear").is_dir() or (root / "cast2/clear").is_dir():
        for i in (1, 2):
            path = root / f"cast{i}/clear"
            if (path / "receipt.json").exists():
                data[f"cast{i}"] = analyze(path, f"chromecast-test-0{i}")
        assert len({r["apk"] for r in data.values()}) == 1
        if len(data) == 2:
            publish("clear", "compareClear", data)
        sys.exit()
    for i in (1, 2):
        for mode in ("pace", "raw"):
            path = root / f"cast{i}" / mode
            if (path / "receipt.json").exists():
                data[f"cast{i}_{mode}"] = analyze(path, f"chromecast-test-0{i}")
    assert len({r["apk"] for r in data.values()}) == 1
    if len(data) == 4:
        publish("pacing", "compare", data)
