"""Use presented intervals, with complete-second bins for matched train phases."""

import csv
import json
from pathlib import Path
import runpy
from statistics import mean
import sys

HERE = Path(__file__).resolve().parent
measure = runpy.run_path(str(HERE.parent / "walden-train-2026-12-24/analyze.py"))[
    "measure"
]


def chart(runs):
    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 980 490" font-family="sans-serif" font-size="14" fill="midnightblue">',
        '<rect width="100%" height="100%" fill="white"/>',
        '<text x="24" y="33" font-weight="bold" font-size="21">Mirror Cove · Cast1 · 1920 × 1080</text>',
        '<text x="24" y="59">Presented FPS per whole second from the start of each measurement · Dusk, rain, Low reflections</text>',
    ]
    labels = ("Autumn, on", "Autumn, off", "Autumn, repeat", "Summer", "Winter")
    floor = min(20, min(min(r["fps"]) for r in runs.values()))
    for row, (label, r) in enumerate(zip(labels, runs.values())):
        top = 83 + 77 * row

        def y(rate):
            return top + (30 - rate) * 54 / (30 - floor)

        svg.append(
            f'<text x="24" y="{top + 18}" font-weight="bold">{label}</text><text x="24" y="{top + 39}">{r["average"]:.2f} FPS</text>'
        )
        for value in (floor, 30):
            svg.append(
                f'<text x="160" y="{y(value) + 4}" text-anchor="end">{value}</text><path d="M168 {y(value)}h780" stroke="silver"/>'
            )
        t = r["worst_five"][1]
        svg.append(
            f'<rect x="{168 + t * 13}" y="{top}" width="65" height="54" fill="bisque"/>'
        )
        for t in range(0, 61, 10):
            svg.append(f'<path d="M{168 + t * 13} {top}v54" stroke="lightgray"/>')
        pts = " ".join(
            f"{174.5 + 13 * i},{y(rate):.1f}" for i, rate in enumerate(r["fps"])
        )
        svg.append(
            f'<polyline points="{pts}" fill="none" stroke="teal" stroke-width="2.3"/>'
        )
    for t in range(0, 61, 10):
        svg.append(
            f'<text x="{168 + t * 13}" y="467" text-anchor="middle">{t} s</text>'
        )
    svg.append(
        '<text x="24" y="486">Shading marks the slowest five consecutive whole seconds in each run.</text></svg>'
    )
    (HERE / "fps.svg").write_text("\n".join(svg) + "\n")


def main(root):
    runs = {}
    for key in ("fall1", "bare1", "fall2", "summer1", "winter1"):
        path = root / key
        if not (path / "summary.json").exists():
            continue
        run = runs[key] = measure(path)
        log = (
            (path / "wf.log")
            .read_text(errors="replace")
            .rsplit("[Actor] idx=5 ", 1)[-1]
            .lower()
        )
        assert "zforth error" not in log and "zforth compile error" not in log
        print(
            key,
            run["job"].replace("-", "‑"),
            run["average"],
            run["worst_five"],
            run["peak_scanlines"],
            run["spike_at"],
            run["thermal"],
            run["crossing_phase_fps"],
        )
    if len(runs) < 5:
        return
    chart(runs)
    (HERE / "measurements.json").write_text(
        json.dumps(
            {
                name: {
                    k: v
                    for k, v in run.items()
                    if k not in ("late_offsets", "fps", "crossing_phase_fps")
                }
                for name, run in runs.items()
            },
            separators=(",", ":"),
        )
        + "\n"
    )
    assert len({run["sha256"] for run in runs.values()}) == 1
    for key, filename in (("fps", "fps.csv"), ("crossing_phase_fps", "phase.csv")):
        with (HERE / filename).open("w") as f:
            writer = csv.writer(f, lineterminator="\n")
            writer.writerow(["second", *runs])
            for i in range(max(len(r[key]) for r in runs.values())):
                writer.writerow(
                    [i, *(r[key][i] if i < len(r[key]) else "" for r in runs.values())]
                )

    def window(run, t):
        return mean(
            v for i in range(t, t + 5) for v in run["crossing_phase_samples"][i % 20]
        )

    # Minimize the faster of the two repeats to avoid selecting a lone stall.
    slow = min(
        range(20), key=lambda t: max(window(runs[k], t) for k in ("fall1", "fall2"))
    )
    print("Matched phase", slow)
    for key, r in runs.items():
        print(
            key,
            round(window(r, slow), 2),
            round(r["crossing"], 2),
            [round(mean(r["fps"][i : i + 10]), 1) for i in range(0, 60, 10)],
        )


if __name__ == "__main__":
    main(Path(sys.argv[1]))
