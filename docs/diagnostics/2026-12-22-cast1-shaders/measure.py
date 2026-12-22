"""Extract full engine windows from coordinator profile evidence. Use one run-N/wf.log per launch."""

import argparse
import csv
import json
import re
import sys
from bisect import bisect_right
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "wflevels/baseline"))
from read_android_profile import intervals, summary

POTS = ("flat", "phong", "flat", "cel", "flat")
WATER = (
    "clear",
    "fog",
    "clear",
    "absorb",
    "both",
    "absorb",
    "clear",
    "web",
    "both",
    "web",
    "clear",
)
FLAG = re.compile(
    r"water-profile: quality=(\d+) diagnostic=(\d+) fog=(\d+) absorption=([\d.,]+) web=([\d.]+) cell=([\d.]+) animate=(\d+) pixel=(\d+)"
)


def water_state(match):
    quality, diagnostic, fog, k, web, cell, animate, pixel = match.groups()
    if (quality, diagnostic, cell, animate, pixel) != ("2", "1", "5", "1", "0"):
        raise ValueError("Unexpected diagnostic state: " + match.group())
    if k not in ("0,0,0", "0.0159912,0.00898743,0.0039978") or web not in ("0", "0.22"):
        raise ValueError("Unexpected water coefficients: " + match.group())
    return {
        ("0", False, False): "clear",
        ("1", False, False): "fog",
        ("0", True, False): "absorb",
        ("0", True, True): "both",
        ("0", False, True): "web",
    }[fog, k != "0,0,0", web != "0"]


def groups(log, water):
    # A marker precedes the first window end that can include the new state.
    markers = []
    i = 0
    for line in log.splitlines():
        if line.startswith("frame-window:"):
            i += 1
        if water:
            m = FLAG.search(line)
            if not m:
                continue
            state = water_state(m)
        else:
            m = re.fullmatch(r"872([012])(?:\.0+)?", line.strip())
            if not m:
                continue
            state = ["flat", "phong", "cel"][int(m[1])]
        if markers and markers[-1][0] == state:
            continue
        markers.append((state, i))
    return markers


FIXED = ("clear", "fog", "absorb", "both", "web")


def extract(log, water, times=(), fixed=None):
    log = log.rsplit("=== wf_game android_main", 1)[-1]
    markers = groups(log, water)
    rows = list(intervals(log))
    expected = (fixed,) if fixed else (WATER if water else POTS)
    if tuple(name for name, _ in markers) != expected:
        raise ValueError(f"Unexpected state sequence {markers}")
    if len(rows) != log.count("frame-window:"):
        raise ValueError("Missing profile data")
    if fixed:
        # Active deformers change backface rejection even with the director clock held.
        # Require the same source faces and account for every culled triangle.
        counts = [
            dict(
                re.findall(
                    r"frame-count: (faces-submitted|faces-culled|render-actors) frames=\d+ mean=([\d.]+)",
                    w,
                )
            )
            for w in log.split("frame-window:")[1:]
        ]
        for row, counters in zip(rows, counts):
            for k in ("faces-submitted", "faces-culled", "render-actors"):
                row[k.replace("-", "_")] = float(counters[k])
    result = []
    for pos, (state, start) in enumerate(markers):
        stop = markers[pos + 1][1] if pos + 1 < len(markers) else len(rows)
        # Exclude switch/loading and two full warmup intervals. Disallow the
        # final two intervals before the next water edit because they can contain UI.
        end = stop - (2 if water and pos + 1 < len(markers) else 0)
        usable = rows[start + 3 : end]
        if len(usable) < 6:
            raise ValueError(
                f"Short {state} window, markers={markers}, intervals={len(rows)}"
            )
        block = usable[-6:] if fixed else usable[:6]
        for a, b in zip(block, block[1:]):
            if a["end_ns"] != b["start_ns"]:
                raise ValueError("Gap in profile")
        for r in block:
            if not 5e9 <= r["end_ns"] - r["start_ns"] < 5.5e9:
                raise ValueError("Short or stalled window")
            if r["phong_draws"] != (8 if state in ("phong", "cel") else 0):
                raise ValueError(f"Draw mode mismatch in {state}: {r}")
            if fixed and (
                r["faces_submitted"] != 54292
                or r["render_actors"] != 14
                or abs(r["triangles"] + r["faces_culled"] - r["faces_submitted"])
                > 0.002
            ):
                raise ValueError("Sea Stars geometry or culling mismatch")
            # SurfaceFlinger and engine windows use device monotonic time.
            # Keep only fully covered intervals in the presentation trace.
            count = ""
            if times and times[0] <= r["start_ns"] < r["end_ns"] <= times[-1]:
                count = bisect_right(times, r["end_ns"]) - bisect_right(
                    times, r["start_ns"]
                )
            r.update(mode=state, window=pos + 1, presents=count)
            result.append(r)
    for col in ("draws", "faces_submitted" if fixed else "triangles", "static_draws"):
        values = {r[col] for r in result}
        if len(values) != 1:
            raise ValueError(f"Changed {col}: {sorted(values)}")
    return result


def check_inputs(path, rows):
    # Coordinator and engine timestamps both use device uptime. Reject a score
    # overlapping a settings edit, including the hold before the form appears.
    with (path.parent / "input-timeline.csv").open() as f:
        events = [e for e in csv.reader(f) if len(e) == 6]
    starts = [int(e[2]) * 10**6 for e in events if e[3:5] == ["23", "0"]]
    ends = [int(e[2]) * 10**6 for e in events if e[3:5] == ["4", "1"]]
    if len(starts) != len(WATER) - 1 or len(ends) != len(starts):
        raise ValueError("Incomplete settings input sequence")
    for n, (start, end) in enumerate(zip(starts, ends)):
        if (
            not rows[n * 6 + 5]["end_ns"]
            < start
            < end
            <= rows[n * 6 + 6]["start_ns"] - 10**10
        ):
            raise ValueError(f"Input or warmup overlap around edit {n + 1}")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--water", action="store_true")
    ap.add_argument(
        "--fixed",
        action="store_true",
        help="Sea Stars, three runs for each mode in FIXED order",
    )
    ap.add_argument("csv", type=Path)
    ap.add_argument(
        "runs", type=Path, nargs="+", help="Coordinator run-N directories in run order"
    )
    args = ap.parse_args()
    if args.fixed and len(args.runs) != 3 * len(FIXED):
        ap.error(
            "Expected three launch directories each for Clear, Fog, Absorb, Both and Web"
        )
    all_rows = []
    for run, path in enumerate(args.runs, 1):
        log = (path / "wf.log").read_text(errors="replace")
        report = json.loads((path / "summary.json").read_text())
        times = (
            []
            if report.get("sampling_holes")
            else json.loads((path / "presents-ns.json").read_text())
        )
        fixed = FIXED[(run - 1) // 3] if args.fixed else None
        rows = extract(log, args.water or args.fixed, times, fixed)
        if fixed:
            for r in rows:
                r["window"] = FIXED.index(fixed) + 1
            run = (run - 1) % 3 + 1
        if args.water:
            check_inputs(path, rows)
        for i in range(0, len(rows), 6):
            block = rows[i : i + 6]
            print(run, block[0]["mode"], summary(block))
        all_rows.extend(dict(run=run, **r) for r in rows)
    with args.csv.open("w", newline="") as out:
        writer = csv.DictWriter(out, fieldnames=list(all_rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(all_rows)


if __name__ == "__main__":
    main()
