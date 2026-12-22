"""Read verified coordinator profiles and pair device markers with SurfaceFlinger presents."""

import json
import re
import sys
from pathlib import Path

OUT = Path(__file__).resolve().parent
N = 1_000_000_000
COUNTS = [0, 25, 50, 100]


def profile(
    directory, *, fixed_100=False, sequence=COUNTS, direct=False, floor_probe=False
):
    fixed_100 = fixed_100 or directory.name == "stress"
    marker, field = ("BL", "mask") if directory.name == "bench" else ("BH", "houses")

    if floor_probe:
        marker, field = "BF", "floor_test"

    def read(name):
        return json.loads((directory / name).read_text())

    install = read("apk-installations.json")[0]
    assert install["status"] == "verified"
    summary = read("summary.json")["runs"][0]
    assert not summary["sampling_holes"]
    stamps = read("run-1/presents-ns.json")
    assert sorted(set(stamps)) == stamps
    start = stamps[0]

    def frames(a, b):
        return sum(a < x <= b for x in stamps)

    data = dict(
        sha256=install["installed_sha256"],
        run=summary,
        thermal=re.findall(
            r"Thermal Status: (\d+)", (directory / "thermal.txt").read_text()
        ),
        five_second_fps=[
            frames(start + i * N, start + (i + 5) * N) / 5
            for i in range(0, summary["duration_seconds"] - 4, 5)
        ],
        presents_ns=stamps,
    )
    if directory.name in ("base", "release"):
        return data
    log = (directory / "wf.log").read_text(errors="replace")
    pattern = (
        r"surface=(\d+x\d+) viewport="
        if direct
        else r"Scene lighting (\d+x\d+), (\d+) levels"
    )
    lighting = list(re.finditer(pattern, log))[-1]
    data["resolution"] = lighting[1]
    log = log[lighting.end() :]
    # Match the last wall-second marker before each monotonic CPU window end.
    # Reject the first window crossing load and keep a margin around phase changes.
    windows = []
    for part in log.split("frame-window: ")[1:]:
        a, b = map(int, re.match(r"start-ns=(\d+) end-ns=(\d+)", part).groups())
        if a < stamps[0] - 6 * N or b > stamps[-1] + 6 * N:
            continue
        counts = {
            k: float(v)
            for k, v in re.findall(
                r"frame-count: ([\w-]+) frames=\d+ mean=([\d.]+)", part
            )
        }
        cpu = {
            k: float(v)
            for k, v in re.findall(
                r"frame-profile: (\w+) frames=\d+ mean=([\d.]+)", part
            )
        }
        markers = re.findall(
            marker + r" ([\d.]+) ([\d.]+)",
            log[: log.index(f"frame-window: start-ns={a} ")],
        )
        if markers and counts and cpu:
            sec, value = map(float, markers[-1])
            assert value == (100 if fixed_100 else sequence[int(sec // 15)])
            windows.append(
                dict(
                    start_ns=a,
                    end_ns=b,
                    second=sec,
                    **{field: int(value)},
                    cpu_ms=cpu,
                    counts=counts,
                )
            )
    assert len(windows) > 10
    data["windows"] = windows

    if floor_probe and directory.name == "floor":
        # Use exact per-frame shader records for the 10-second GPU cycle.
        return data
    if fixed_100:
        assert all(float(x) == 100 for x in re.findall(r"BH [\d.]+ ([\d.]+)", log))
        return data

    def wrap(t):
        return (t + 30) % 60 - 30

    offsets = [wrap(w["second"] - w["end_ns"] / N) for w in windows]
    # A marker is emitted on the first frame of each second. The newest marker
    # may be almost a second old. Check the spread before centering this range.
    lows = [wrap(v - offsets[0]) for v in offsets]
    assert max(lows) - min(lows) < 1.4, lows
    offset = offsets[0] + (max(lows) + min(lows)) / 2 + 0.45
    data["offset_seconds"] = offset
    rows = []
    for i in range(
        int(stamps[0] / N + offset) // 15, int(stamps[-1] / N + offset) // 15 + 1
    ):
        edge = round((15 * i - offset) * N)
        lo, hi = edge + 2 * N, edge + 13 * N
        if lo < stamps[0] or hi > stamps[-1]:
            continue
        clean = [
            w
            for w in windows
            if w["start_ns"] >= edge + N and w["end_ns"] <= edge + 14 * N
        ]
        assert all(w[field] == sequence[i % 4] for w in clean)
        rows.append(
            dict(
                **{field: sequence[i % 4]},
                start_ns=lo,
                frames=frames(lo, hi),
                fps=frames(lo, hi) / 11,
                fps_by_second=[frames(lo + j * N, lo + (j + 1) * N) for j in range(11)],
                cpu_windows=[windows.index(w) for w in clean],
            )
        )
    data["samples"] = rows
    return data


if __name__ == "__main__":
    for name in sys.argv[1:]:
        d = Path(name)
        data = profile(d)
        (OUT / (d.name + ".json")).write_text(json.dumps(data, indent=1) + "\n")
        print(d.name, data.get("resolution"), data["run"]["fps"])
        for row in data.get("samples", []):
            print(row["houses"], round(row["fps"], 2), row["cpu_windows"])
