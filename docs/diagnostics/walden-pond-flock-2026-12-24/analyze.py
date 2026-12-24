"""Extract matched 60-second presentation windows from coordinator evidence."""

from datetime import datetime, timezone, timedelta
import csv
import json
import re
import statistics
import sys
from bisect import bisect_right
from pathlib import Path

SECOND = 1_000_000_000


def measure(folder):
    def read(name):
        return json.loads((folder / name).read_text())

    job = read("receipt.json")
    assert job["device"] == "chromecast-test-01" and job["status"] == "succeeded"
    receipt = read("apk-installations.json")[0]
    assert receipt["status"] == "verified"
    launch = read("launch-intent.json")
    assert launch["foreground_verified"]
    level = launch["intent"]["extras"]["org.worldfoundry.screensaver.LEVEL"]
    run = read("summary.json")["runs"][0]
    assert run["duration_seconds"] == 60 and not run["sampling_holes"]
    times = read("run-1/presents-ns.json")
    assert times == sorted(set(times))
    assert len(times) - 1 == run["interval_count"]
    rate = (len(times) - 1) * SECOND / (times[-1] - times[0])
    assert abs(rate - run["fps"]) < 0.001
    assert not run["latency_statistics_may_include_unobserved_bridges"]
    start = times[0]
    # A final timestamp may precede the stop by part of a display refresh.
    # Use only whole seconds for bins, and the entire observed span for FPS.
    seconds = min(60, (times[-1] - start) // SECOND)
    assert seconds >= 59

    borders = [bisect_right(times, start + i * SECOND) for i in range(seconds + 1)]
    fps = [b - a for a, b in zip(borders, borders[1:])]
    window = times
    gaps = [b - a for a, b in zip(window, window[1:])]
    period = run["refresh_ms"] * 1_000_000
    thermal = re.findall(r"Thermal Status: (\d+)", (folder / "thermal.txt").read_text())
    log = (folder / "wf.log").read_text(errors="replace")
    assert re.findall(r"surface=(\d+x\d+) viewport=", log)[-1] == "1920x1080"
    return dict(
        job=job["job"],
        start_local=datetime.fromtimestamp(
            run["measurement_start_wall_time"], timezone(timedelta(hours=7))
        ).isoformat(timespec="seconds"),
        pss_kib=int(
            re.findall(r"TOTAL PSS:\s*(\d+)", (folder / "meminfo.txt").read_text())[-1]
        ),
        swap_pss_kib=int(
            re.findall(
                r"TOTAL SWAP PSS:\s*(\d+)", (folder / "meminfo.txt").read_text()
            )[-1]
        ),
        level=level,
        sha256=receipt["installed_sha256"],
        thermal=thermal,
        refresh_hz=round(SECOND / period, 3),
        fps=fps,
        average=round(run["fps"], 3),
        median=statistics.median(fps),
        lowest=min(fps),
        worst_five=min((sum(fps[i : i + 5]) / 5, i) for i in range(seconds - 4)),
        peak_scanlines=round(max(gaps) / period * 1125),
        spike_at=round((window[gaps.index(max(gaps))] - start) / SECOND, 3),
        slower_than_two=sum(g > 2.5 * period for g in gaps),
        late_offsets=[
            round((t - start) / SECOND, 3)
            for t, g in zip(window, gaps)
            if g > 2.5 * period
        ],
        coordinator_fps=run["fps"],
        presents_ns=window,
    )


if __name__ == "__main__":
    data = {}
    for arg in sys.argv[1:]:
        path = Path(arg)
        result = measure(next(path.rglob("summary.json")).parent)
        assert result["level"] == "pond_" + path.name[:-1]
        data[path.name] = result
        print(
            path.name,
            {
                k: v
                for k, v in result.items()
                if k not in ("presents_ns", "fps", "late_offsets")
            },
        )
        print(
            [
                sum(result["fps"][i : i + 5]) / 5
                for i in range(0, len(result["fps"]) - 4, 5)
            ]
        )
    assert len(set(r["sha256"] for r in data.values())) == 1
    out = Path(__file__).parent
    (out / "measurements.json").write_text(json.dumps(data, indent=1) + "\n")
    with (out / "fps.csv").open("w") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["second_start", *data])
        for i in range(60):
            w.writerow(
                [i, *[r["fps"][i] if i < len(r["fps"]) else "" for r in data.values()]]
            )

    # Overlay both passes without aggregating away the worst seconds.
    low = min(26, min(r["lowest"] for r in data.values()) - 1)
    high = max(31, max(max(r["fps"]) for r in data.values()))
    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 558" font-family="sans-serif" font-size="14" fill="#16323a">',
        "<title>Walden Pond on Cast1 at 1080p, one-second FPS by elapsed time</title>",
        '<rect width="960" height="558" fill="#f6f7f2"/>',
        '<text x="28" y="36" font-size="23" font-weight="bold">Walden Pond · Cast1 · 1080p</text>',
        '<text x="28" y="62">Presented FPS in each second after warm-up</text>',
    ]
    for i, colour in enumerate(("#0b6483", "#bc4d24")):
        x = 640 + i * 145
        svg.append(
            f'<path d="M{x} 40h32" stroke="{colour}" stroke-width="3"/><text x="{x + 39}" y="45">Pass {i + 1}</text>'
        )
    for j, (key, label) in enumerate(
        (("full", "4 + 12"), ("normal", "4 + 7"), ("empty", "Ducks off"))
    ):
        top = 92 + j * 147

        def y(fps):
            return top + 112 * (high - fps) / (high - low)

        svg.append(
            f'<text x="28" y="{top + 53}" font-size="17" font-weight="bold">{label}</text>'
        )
        for tick in sorted(set([low, (low + 30) // 2, 30])):
            svg.append(
                f'<path d="M154 {y(tick)}h780" stroke="#bdccc8"/><text x="145" text-anchor="end" y="{y(tick) + 5}">{tick}</text>'
            )
        for i, colour in enumerate(("#0b6483", "#bc4d24")):
            r = data.get(key + str(i + 1))
            if not r:
                continue
            for t, v in enumerate(r["fps"]):
                x = 154 + 13 * t + 2 + 6 * i
                svg.append(
                    f'<path d="M{x} {y(30)}V{y(v)}h4" fill="none" stroke="{colour}" stroke-width="2"><title>{t}–{t + 1} s · {v} FPS</title></path>'
                )
    for t in range(0, 61, 10):
        svg.append(
            f'<text x="{154 + t * 13}" y="535" text-anchor="middle">{t} s</text>'
        )
    (out / "fps.svg").write_text("\n".join(svg + ["</svg>"]) + "\n")

    table = [
        "| Run | Start (UTC+7) | Mean FPS | Median second | Lowest second | Slowest 5 s | Late frames | Peak scanlines | Swap PSS (MiB) | Job |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|---|",
    ]
    for key, r in data.items():
        label = {"full": "4 + 12", "normal": "4 + 7", "empty": "Off"}[key[:-1]]
        low, start = r["worst_five"]
        job = r["job"].replace("-", "‑")
        table.append(
            f"| {label} · {key[-1]} | {r['start_local'][11:19]} | {r['average']:.2f} | {r['median']:g} | {r['lowest']} | "
            f"{low:.1f} ({start}–{start + 5} s) | {r['slower_than_two']} | {r['peak_scanlines']:,} | {r['swap_pss_kib'] / 1024:.1f} | {job} |"
        )
    print("\n".join(table))
