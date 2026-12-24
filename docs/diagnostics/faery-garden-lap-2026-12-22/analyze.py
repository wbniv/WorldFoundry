"""Score an exact Cottage Walk lap. Usage: python3 analyze.py ROOT [--garden|--night|--materials|--visibility] [render|pacing]
ROOT contains run-render/ and run-pacing/ from coordinator evidence downloads.
"""

import argparse
from bisect import bisect_right
from collections import Counter
from pathlib import Path
from statistics import mean, median
import json
import math
import re
import sys

OUT = Path(__file__).resolve().parent
sys.path.insert(0, str(OUT.parents[2] / "wflevels/faery_garden"))
import timeline as route  # noqa: E402
import layout as layout  # noqa: E402

N = 10**9
RATE = 60 * 1125
BUDGET = RATE / 30
START = 316
LENGTH = 292
END = START + LENGTH
assert (900 - layout.HOLD_HOUR) / layout.LAPS_PER_QUARTER == LENGTH
assert START == layout.HOLD_HOUR + LENGTH
COUNTERS = "draws static-draws static-cull-exact-faces faces-submitted static-index-bytes uploads upload-bytes frustum-meshes batched-meshes".split()


def read(path):
    return json.loads(path.read_text())


def bank_models(work):
    # Old model files may still exist in a local export directory. Use only
    # actors in this build to identify the layout and its visible sections.
    level = (work / "level/faery_garden.lev").read_text()
    names = re.findall(r'"(Bank(?:East|West)(?:South|Middle|North)(?:Inner|Outer)?)"', level)
    assert len(names) in (6, 12) and len(names) == len(set(names))
    return {name.lower() for name in names}


def section_output(work, kind, oak):
    if oak:
        level = (work / "level/faery_garden.lev").read_text()
        assert all(f'"{name}"' in level for name in ("OakTrunk", "OakRoots", "OakBranches"))
        return OUT / f"oak-{kind}.json"
    prefix = "six" if len(bank_models(work)) == 6 else "bank"
    return OUT / f"{prefix}-{kind}.json"


def check_camera(log, night=False, variant=None, expected_seconds=range(START - 2, END + 2)):
    pattern = r"LAP " + " ".join([r"([-+0-9.eE]+)"] * 6)
    markers = []
    for m in re.finditer(pattern, log):
        sec, phase, u, *eye = map(float, m.groups())
        if not START - 2 <= sec < END + 2:
            continue
        if night:
            extra = log[m.end() :].split("\n", 1)[0].split()
            expected = ["22", "12"]
            if variant is not None:
                expected.append(str(variant))
            assert extra[: len(expected)] == expected, (sec, extra)
        assert abs(math.remainder(phase - (sec - START) / LENGTH, 1)) < 1e-5
        assert abs(route.ease(phase) - u) < 1e-5
        normal, bench = (
            route.camera(int(sec // 60), sec % 60, False, layout.WALK, bench_active=v)[
                :3
            ]
            for v in (False, True)
        )
        error = min(math.dist(eye, normal), math.dist(eye, bench))
        assert error < 0.01, (sec, eye, normal, bench, error)
        markers.append(
            (
                m.start(),
                sec,
                phase,
                u,
                eye,
                math.dist(eye, bench) < math.dist(eye, normal),
            )
        )
    observed = [int(m[1]) for m in markers]
    assert observed == list(expected_seconds), (
        len(observed),
        sorted(set(expected_seconds) - set(observed))[:5],
    )
    return markers


def align(log, markers, frames):
    # The game samples the shifted wall clock at frame start. Bracket every
    # engine window boundary by the preceding and following one-second log.
    positions = [m[0] for m in markers]
    lo, hi = [], []
    for m in re.finditer(r"frame-window: start-ns=\d+ end-ns=(\d+)", log):
        i = bisect_right(positions, m.start())
        if 0 < i < len(markers):
            t = int(m[1])
            lo.append(t - round((markers[i][1] - START) * N))
            hi.append(t - round((markers[i - 1][1] - START) * N))
    assert len(lo) > 54
    lower, upper = max(lo), min(hi)
    if frames:
        pos = [f[0] for f in frames]
        epochs = [
            frames[bisect_right(pos, m[0])][1][0] - round((m[1] - START) * N)
            for m in markers
        ]
        anchor = round(median(epochs))
        assert max(abs(a - anchor) for a in epochs) < N / 10
    else:
        anchor = round((lower + upper) / 2)
    assert lower - N / 10 <= anchor <= upper + N / 10
    assert upper - lower < N / 3
    return anchor, [round((t - anchor) / N, 4) for t in (lower, upper)]


def worst_sections(samples, start, end):
    # Score every one-second offset so a slow stretch spanning a chart
    # boundary cannot be diluted by the two adjacent five-second windows.
    edges = [bisect_right(samples, t) for t in range(start, end + N, N)]
    per_second = [b - a for a, b in zip(edges, edges[1:])]
    assert sum(per_second) == len(samples)
    slow = {}
    for duration in (1, 5, 15):
        values = [b - a for a, b in zip(edges, edges[duration:])]
        slow[str(duration)] = dict(
            fps=round(min(values) / duration, 3),
            starts=[i for i, value in enumerate(values) if value == min(values)],
        )
    gaps = sorted((b - a, a) for a, b in zip(samples, samples[1:]))
    dt, at = gaps[-1]
    return dict(
        fps1=per_second,
        slowest=slow,
        p99_present_scanlines=round(
            gaps[math.ceil(len(gaps) * 0.99) - 1][0] * RATE / N
        ),
        max_present_scanlines=round(dt * RATE / N),
        max_present_at=round((at - start) / N, 3),
    )


def summarize_frames(rows):
    return dict(
        frames=len(rows),
        cpu=round(mean(r[2] for r in rows), 1),
        scene=round(mean(r[3] for r in rows), 1),
        update=round(mean(r[4] for r in rows), 1),
        swap=round(mean(r[5] for r in rows), 1),
        wall=round(mean(r[1] - r[0] for r in rows) * RATE / N, 1),
        # Subtract thread CPU from elapsed time within each pair of markers.
        # Scheduling and driver waits both contribute to the remainder.
        scene_off_cpu=round(mean(r[6] for r in rows), 1),
        update_off_cpu=round(mean(r[7] for r in rows), 1),
        swap_off_cpu=round(mean(r[8] for r in rows), 1),
        above_budget=sum(r[2] > BUDGET for r in rows),
    )


def gpu_windows(log):
    gpu = {}
    for record in re.finditer(
        r"gpu-window: start-ns=(\d+) samples=(\d+) sum-ns=(\d+) "
        r"issued=(\d+) skipped=(\d+) disjoint=(\d+)", log
    ):
        t, n, total, issued, skipped, disjoint = map(int, record.groups())
        assert n <= issued
        gpu[t] = dict(
            samples=n, issued=issued, skipped=skipped, disjoint=disjoint,
            mean_scanlines=round(total * RATE / (n * N), 1) if n and not disjoint else None,
        )
    return gpu


def gpu_intervals(log, start, end):
    # Use the frame's issue time, independent of when GL returns a query.
    rows = [
        (int(t), int(scene), int(bloom), int(composite))
        for t, scene, bloom, composite in re.findall(
            r"render-gpu: start-ns=(\d+) scene-ns=(\d+) bloom-ns=(\d+) composite-ns=(\d+)",
            log,
        )
        if start <= int(t) < end
    ]

    def summarize(a, b):
        values = [v for t, *v in rows if start + a * N <= t < start + b * N]
        return {
            "lo": a,
            "hi": b,
            "queries": len(values),
            **{
                k: round(median(v) * RATE / N, 1)
                for k, v in zip(("scene", "bloom", "composite"), zip(*values))
            },
        }

    return dict(
        lap=summarize(0, LENGTH),
        windows=[summarize(t, min(t + 5, LENGTH)) for t in range(0, LENGTH, 5)],
        disjoint_messages_in_launch=log.count("render-gpu: discarded disjoint"),
    )


def summarize_windows(windows):
    def weighted(field, weight, values):
        n = sum(w[weight] for w in windows)
        return {
            k: round(sum(w[field][k] * w[weight] for w in windows) / n, 2)
            for k in values
        }

    result = dict(
        windows=len(windows),
        frames=sum(w["frames"] for w in windows),
        sections=weighted("sections", "frames", windows[0]["sections"]),
        counts=weighted("counts", "frames", COUNTERS),
    )
    if "stages" in windows[0]:
        result.update(stages=weighted("stages", "samples", windows[0]["stages"]))
        for n, k in [("samples", "detailed"), ("controls", "control")]:
            result[n] = sum(w[n] for w in windows)
            result[k] = round(sum(w[k] * w[n] for w in windows) / result[n], 2)
        result["overhead_pct"] = round(
            100 * (result["detailed"] / result["control"] - 1), 2
        )
        result["shares_pct"] = {
            k: round(100 * v / result["detailed"], 2)
            for k, v in result["stages"].items()
        }
    return result


# Replacement builds and repeat runs share the original scoring rules.
SHADERS = {
    "oak-first-off": ("oak-first", "off"),
    "oak-first-on": ("oak-first", "on"),
    "oak-off": ("oak", "off"),
    "oak-on": ("oak", "on"),
    "six-off": ("six", "off"),
    "six-on": ("six", "on"),
    "banks-off": ("banks", "off"),
    "banks-on": ("banks", "on"),
    "fixtures-off": ("fixtures", "off"),
    "fixtures-on": ("fixtures", "on"),
    "fixtures-back-on": ("fixtures", "on"),
    "fixtures-back-off": ("fixtures", "off"),
    "fixtures-off-render": ("fixtures-render", "off"),
    "fixtures-on-render": ("fixtures-render", "on"),
    "timer-render": ("timer-render", "on"),
    "shader-render": ("shader-render", "on"),
    "quarter-pacing": ("quarter-pacing", "on"),
    "shader-on": ("interpolated", "on"),
    "shader-off": ("interpolated", "off"),
}
REPLAYS = {
    "reverse-on": ("visibility-pacing", "on"),
    "reverse-off": ("visibility-pacing", "off"),
    "old": ("night-pacing", None),
    "cross": ("cross", None),
    "pre": ("pre", None),
    "cross-render": ("cross-render", None),
    "retry-render": ("cross-render", None),
    "combined": ("combined", "on"),
    "lit-solid": ("wings-skip", "off"),
    "lit-glass": ("wings-skip", "on"),
    "glass": ("wings", "on"),
    "solid": ("wings", "off"),
    "solid2": ("wings", "off"),
    "glass2": ("wings", "on"),
}


def analyze(
    root, mode, garden=False, night=False, variant=None, visibility=None, replay=None
):
    pair = variant is not None
    name = (
        "pair-frame"
        if pair
        else ("night-" if night else "garden-" if garden else "") + mode
    )
    level = "fg_lap"
    if visibility is not None:
        level = "fg_" + visibility
        name = "visibility-pacing"
    if replay:
        name, visibility = (REPLAYS | SHADERS)[replay]
        if visibility:
            level = "fg_" + visibility
    p = root / ("run-" + mode)
    receipt = read(p / "receipt.json")
    assert (
        receipt["device"] == "chromecast-test-01" and receipt["status"] == "succeeded"
    )
    install = read(p / "apk-installations.json")[0]
    assert (
        install["status"] == "verified"
        and install["input"] == install["installed_sha256"] + ".apk"
    )
    assert (
        read(p / "launch-intent.json")["intent"]["extras"][
            "org.worldfoundry.screensaver.LEVEL"
        ]
        == level
    )
    assert read(OUT / "builds.json")[name]["apk"] == install["installed_sha256"]
    info = read(p / "summary.json")["runs"][0]
    assert not info["sampling_holes"] and not info["empty_sample_indices"]
    stamps = read(p / "run-1/presents-ns.json")
    assert stamps == sorted(set(stamps))
    log = (
        (p / "wf.log")
        .read_text(errors="replace")
        .rsplit("=== wf_dream start level ", 1)[-1]
    )
    assert (
        "zforth compile error" not in log and "Lighting targets unavailable" not in log
    )
    sizes = re.findall(
        r"scene-size: start-ns=(\d+) requested=(\S+) actual=(\S+) output=(\S+)", log
    )
    scene = "400x225" if replay == "quarter-pacing" else "800x450"
    assert len(sizes) >= 19 and all(
        s[1:] == (scene, scene, "1920x1080") for s in sizes
    )
    assert f"Scene lighting {scene}, 3 levels" in log
    timer_trial = replay in ("timer-render", "fixtures-off-render", "fixtures-on-render")
    section_trial = name in ("banks", "six", "oak", "oak-first")
    specialized_trial = False
    if replay in SHADERS:
        links = re.findall(r"lighting: interpolated variant=(\d+) linked=(\d+)", log)
        specialized_trial = visibility == "on" or section_trial or name in ("fixtures", "fixtures-render")
        expected = {(str(i), "1") for i in range(6, 10)} if specialized_trial else set()
        # Newer builds print successful links only under --pacing-profile.
        # The lap markers still verify the live setting under comparison.
        if timer_trial:
            assert not links or set(links) == expected, links
        else:
            assert set(links) == expected, links
    if pair:
        name = "grouped" if variant else "ungrouped"
        # The in-level switch changes during the six seconds between laps.
        starts = list(re.finditer(r"LAP [^\n]+ 22 12 1 *\r?\n", log))
        assert starts, "no grouped pass"
        boundary = starts[0].start()
        log = log[boundary:] if variant else log[:boundary]
    if visibility is not None:
        name = "visibility-" + visibility
        variant = int(visibility == "on")
    if replay:
        name = "repeat-" + replay
    markers = check_camera(log, night, variant)
    if section_trial:
        assert all(log[pos:].split("\n", 1)[0].split()[-1] == "1" for pos, *_ in markers)
    frames = [
        (m.start(), *[list(map(int, q.split(","))) for q in m.groups()])
        for m in re.finditer(r"frame-pacing: wall-ns=([0-9,]+) cpu-ns=([0-9,]+)", log)
    ]
    assert bool(frames) == (mode == "pacing")
    start, bracket = align(log, markers, frames)
    end = start + LENGTH * N
    assert stamps[0] < start < end < stamps[-1]

    def count(a, b):
        return bisect_right(stamps, b) - bisect_right(stamps, a)

    samples = [t for t in stamps if start < t <= end]
    fps5 = [
        round(
            count(start + i * N, start + min(i + 5, LENGTH) * N) / min(5, LENGTH - i), 2
        )
        for i in range(0, LENGTH, 5)
    ]
    assert abs(sum(fps5[:-1]) * 5 + fps5[-1] * 2 - len(samples)) < 1e-5
    hist = Counter(
        round((b - a) / (info["refresh_ms"] * 1e6))
        for a, b in zip(samples, samples[1:])
    )
    active = markers[2:-2]
    result = dict(
        job=receipt["job"],
        apk=install["installed_sha256"],
        refresh_hz=round(1000 / info["refresh_ms"], 2),
        thermal=re.findall(r"Thermal Status: (\d+)", (p / "thermal.txt").read_text()),
        lap_start_ns=start,
        lap_seconds=LENGTH,
        clock_bracket_relative_s=bracket,
        checked_positions=len(active),
        bench_seconds=[int(m[1]) - START for m in active if m[-1]],
        presents=len(samples),
        fps=round(len(samples) / LENGTH, 3),
        fps5_then_final_2s=fps5,
        **worst_sections(samples, start, end),
        intervals_refreshes=dict(sorted(hist.items())),
        over_two=sum(n for k, n in hist.items() if k > 2),
    )
    if mode == "render":
        result["gpu_median_scanlines"] = gpu_intervals(log, start, end)
    rows = []
    if frames:
        for (_, w, c), (_, w2, c2) in zip(frames, frames[1:]):
            if start <= w[0] < w2[0] <= end:
                assert c == sorted(c) and c2[0] >= c[-1] and len(c) == 9
                rows.append(
                    (
                        w[0],
                        w2[0],
                        *(
                            dt * RATE / N
                            for dt in (
                                c2[0] - c[0],
                                c[4] - c[3],
                                c[2] - c[1],
                                c[7] - c[6],
                                (w[4] - w[3]) - (c[4] - c[3]),
                                (w[2] - w[1]) - (c[2] - c[1]),
                                (w[7] - w[6]) - (c[7] - c[6]),
                            )
                        ),
                    )
                )
        assert abs(len(rows) - len(samples)) <= 5
        result["thread"] = summarize_frames(rows)
        # Keep the same offsets in both runs, including both five-second minima.
        result["matched_thread"] = {
            str(i): summarize_frames(
                [
                    row
                    for row in rows
                    if start + i * N <= row[0] < row[1] <= start + (i + 5) * N
                ]
            )
            for i in (
                (50, 85, 113, 120, 170, 215, 217, 225, 255)
                if specialized_trial
                else (85, 113, 215, 217, 225)
                if visibility or replay
                else (85, 113, 215, 225)
            )
        }
        by_cpu = sorted(rows, key=lambda row: row[2])
        peak = by_cpu[-1]
        result["thread"].update(
            p99_cpu=round(by_cpu[math.ceil(len(by_cpu) * 0.99) - 1][2]),
            max_cpu=round(peak[2]),
            max_cpu_at=round((peak[0] - start) / N, 3),
        )
    # The repaired render profiler reserves one in five frames for pass queries.
    whole_frames = {}
    if timer_trial or (specialized_trial and mode == "pacing"):
        whole_frames = gpu_windows(log)
        assert whole_frames
    windows = []
    for part in log.split("frame-window: ")[1:]:
        a, b = map(int, re.match(r"start-ns=(\d+) end-ns=(\d+)", part).groups())
        if not start <= a < b <= end:
            continue
        sections = {
            k: float(v) * 67.5
            for k, v in re.findall(
                r"frame-profile: (\w+) frames=\d+ mean=([\d.]+)", part
            )
        }
        n = int(re.search(r"frame-profile: render frames=(\d+)", part)[1])
        assert abs(count(a, b) - n) < 6
        counters = {
            k: float(v)
            for k, v in re.findall(
                r"frame-count: ([\w-]+) frames=\d+ mean=([\d.]+)", part
            )
        }
        assert counters["static-bakes"] == 0
        win = dict(
            lo=round((a - start) / N, 3),
            hi=round((b - start) / N, 3),
            frames=n,
            fps=round(count(a, b) * N / (b - a), 3),
            sections={
                k: round(sections[k], 3)
                for k in ["render", "director", "actors", "update"]
            },
            counts={k: counters[k] for k in COUNTERS},
        )
        if whole_frames:
            win["gpu"] = whole_frames[a]
        if frames:
            win["thread"] = summarize_frames(
                [r for r in rows if r[0] >= a and r[1] <= b]
            )
        elif mode == "render":
            m = re.search(
                r"render-samples: cpu=(\d+) cpu-ms=([\d.]+) control=(\d+) control-ms=([\d.]+) gpu=(\d+)",
                part,
            )
            sampled, ctrl, gpu = map(int, [m[1], m[3], m[5]])
            assert sampled + ctrl + gpu == n
            stages = {
                k: float(v)
                for k, v in re.findall(r"render-cpu: (\w+) sum-ms=([\d.]+)", part)
            }
            assert abs(sum(stages.values()) - float(m[2])) < 0.00003
            win.update(
                samples=sampled,
                controls=ctrl,
                gpu_excluded=gpu,
                detailed=round(float(m[2]) * 67.5 / sampled, 3),
                control=round(float(m[4]) * 67.5 / ctrl, 3),
                stages={k: round(v * 67.5 / sampled, 3) for k, v in stages.items()},
            )
        windows.append(win)
    assert len(windows) >= 56 and all(
        a["hi"] == b["lo"] for a, b in zip(windows, windows[1:])
    )
    if timer_trial:
        passes = result["gpu_median_scanlines"]
        assert all(w["queries"] > 0 for w in passes["windows"])
        assert all(w["gpu"]["samples"] > 0 for w in windows)
        result["timer_check"] = dict(
            pending_in_launch=log.count("render-gpu: skipped (all queries pending)"),
            zero_in_launch=log.count("render-gpu: discarded zero duration"),
            whole_frame_samples=sum(w["gpu"]["samples"] for w in windows),
            scheduled_pass_frames=sum(w["gpu_excluded"] for w in windows),
            whole_frame_issued=sum(w["gpu"]["issued"] for w in windows),
            whole_frame_skipped=sum(w["gpu"]["skipped"] for w in windows),
            max_window_count_error=max(
                abs(w["frames"] - w["gpu_excluded"] - w["gpu"]["issued"] - w["gpu"]["skipped"])
                for w in windows
            ),
        )
    result["profile"] = summarize_windows(windows)
    print(mode, json.dumps(result, indent=1))
    result["windows"] = windows
    result["camera"] = [
        [round(sec - START, 3), round(phase, 6), *(round(v, 3) for v in eye)]
        for _, sec, phase, u, eye, bench in active
    ]
    (OUT / (name + ".json")).write_text(json.dumps(result, indent=1) + "\n")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    trial = parser.add_mutually_exclusive_group()
    trial.add_argument("--night", action="store_true", help="use the night garden")
    trial.add_argument(
        "--materials", action="store_true", help="split the two-lap export test"
    )
    trial.add_argument(
        "--garden", action="store_true", help="use the five-resident garden"
    )
    trial.add_argument(
        "--visibility", action="store_true", help="score the off and on night walks"
    )
    trial.add_argument(
        "--repeat", action="store_true", help="Rescore named runs"
    )
    parser.add_argument("modes", nargs="*")
    args = parser.parse_intermixed_args()
    if args.repeat:
        for tag in args.modes or REPLAYS:
            analyze(
                args.root / tag,
                "render" if tag.endswith("-render") else "pacing",
                night=True,
                replay=tag,
            )
        sys.exit(0)
    if args.visibility:
        a, b = [
            analyze(args.root / label, "pacing", night=True, visibility=label)
            for label in ("off", "on")
        ]
        assert a["apk"] == b["apk"] and a["bench_seconds"] == b["bench_seconds"]
        sys.exit(0)
    if args.materials:
        a, b = [analyze(args.root, "frame", night=True, variant=i) for i in (0, 1)]
        assert abs((b["lap_start_ns"] - a["lap_start_ns"]) / N - 298) < 0.25
        assert a["bench_seconds"] == b["bench_seconds"]
        sys.exit(0)
    for mode in args.modes or ("pacing", "render"):
        if mode not in ("pacing", "render"):
            parser.error("expected pacing or render")
        analyze(args.root, mode, args.garden, args.night)
