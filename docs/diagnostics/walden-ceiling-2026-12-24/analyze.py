"""Validate the selected level, display, mirror buffer and presentation timeline."""

from collections import Counter
import csv
import json
import re
import runpy
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
measure = runpy.run_path(str(HERE.parent / "walden-pond-flock-2026-12-24/analyze.py"))[
    "measure"
]
QUALITIES = dict(low=[], medium=[(480, 270)], high=[(960, 540)], ultra=[(1920, 1080)])
MODES = dict(calm="Calm", rain="Rain", rail="Rain + train")


def inspect(folder, *, quality=None, crossing=None):
    r = measure(folder)
    assert r["level"] == "pond_" + folder.name[:-1]
    q = quality or folder.name[4:-1]
    # wf.log can contain launches from earlier sessions on this device.
    text = (
        (folder / "wf.log").read_text(errors="replace").rsplit("[Actor] idx=5 ", 1)[-1]
    )
    assert "surface=1920x1080 viewport=0,0,1920x1080" in text
    targets = sorted(
        {
            (int(w), int(h))
            for w, h in re.findall(r"Planar reflection target (\d+) x (\d+)", text)
        }
    )
    assert targets == QUALITIES[q], (folder, targets)
    r["targets"] = targets
    times = r["presents_ns"]
    r["refresh_counts"] = dict(
        sorted(
            Counter(
                round((b - a) * r["refresh_hz"] / 1e9) for a, b in zip(times, times[1:])
            ).items()
        )
    )
    meta = json.loads((folder / "run-1/summary.json").read_text())
    r["first_present_wall"] = (
        meta["measurement_start_wall_time"]
        + (times[0] - meta["measurement_anchor_ns"]) / 1e9
    )
    r["intervals_over_three"] = sum(
        n for gap, n in r["refresh_counts"].items() if gap > 3
    )
    if crossing is None:
        crossing = folder.name.startswith("rail")
    if crossing:
        # Offset the bins by the wall clock so passes in different runs line up.
        # Epoch seconds modulo 20 also match local seconds modulo 20.
        phase = r["first_present_wall"] % 20
        end = phase + (times[-1] - times[0]) / 1e9
        bins = {s: [] for s in range(20)}
        # Include only whole wall-clock seconds, even with a partial last refresh.
        counts = Counter(int(phase + (stamp - times[0]) / 1e9) for stamp in times[1:])
        for second in range(int(phase) + 1, int(end)):
            bins[second % 20].append(counts[second])
        assert all(len(b) >= 2 for b in bins.values())
        r["crossing_phase_samples"] = list(bins.values())
        r["crossing_phase_fps"] = [round(sum(b) / len(b), 2) for b in bins.values()]
    return r


def chart(data):
    # Each column is the measured FPS in one complete second.
    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 980 660" font-family="sans-serif" font-size="14" fill="#213042"><rect width="100%" height="100%" fill="white"/>',
        '<text x="20" y="30" font-size="20" font-weight="bold">Walden Pond · Cast1 · 16 ducks · 1080p</text>',
        '<text x="20" y="55">Presented FPS per second after warm-up · dashed guide at 30 FPS</text>',
    ]
    for i, (mode, label) in enumerate(MODES.items()):
        x = 108 + i * 290
        svg.append(
            f'<text x="{x + 126}" y="91" text-anchor="middle" font-weight="bold">{label}</text>'
        )
        for j, q in enumerate(QUALITIES):
            y = 110 + j * 133
            if i == 0:
                svg.append(
                    f'<text x="10" y="{y + 56}" font-weight="bold">{q.title()}</text>'
                )
            for tick in [10, 20, 30]:
                p = y + 92 - tick * 3
                svg.append(
                    f'<path d="M{x} {p}h252" stroke="#b6c3cf" stroke-dasharray="4 3"/><text x="{x - 6}" y="{p + 4}" text-anchor="end">{tick}</text>'
                )
            for n, color in enumerate(["#126580", "#c15426"], 1):
                r = data.get(mode + q + str(n))
                if not r:
                    continue
                path = " ".join(
                    f"L{x + (s + 0.5) * 4.2:.1f} {y + 92 - fps * 3}"
                    for s, fps in enumerate(r["fps"])
                )
                svg.append(
                    f'<path d="M{path[1:]}" stroke="{color}" stroke-width="1.6" fill="none"/>'
                )
                svg.append(
                    f'<text x="{x + (n - 1) * 130}" y="{y + 111}" fill="{color}">Run {n} · {r["average"]:.2f}</text>'
                )
        for s in [0, 15, 30, 45, 60]:
            svg.append(
                f'<text x="{x + s * 4.2}" y="650" text-anchor="middle">{s} s</text>'
            )
    (HERE / "fps.svg").write_text("\n".join(svg + ["</svg>"]) + "\n")


if __name__ == "__main__":
    base = Path(sys.argv[1])
    data = {}
    for mode in MODES:
        for quality in QUALITIES:
            for folder in sorted(base.glob(mode + quality + "[12]")):
                if not (folder / "summary.json").exists():
                    continue
                r = inspect(folder)
                data[folder.name] = r
                low, t = r["worst_five"]
                print(
                    f"| {MODES[mode]} | {quality.title()} {folder.name[-1]} | {r['average']:.2f} | {low:.1f} ({t}–{t + 5} s) | {r['lowest']} | {r['slower_than_two']} / {len(r['presents_ns']) - 1} | {r['intervals_over_three']} | {r['peak_scanlines']:,} | {r['job'].replace('-', '‑')} |"
                )
    assert len({v["sha256"] for v in data.values()}) == 1
    (HERE / "measurements.json").write_text(json.dumps(data, indent=1) + "\n")
    with (HERE / "fps.csv").open("w") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["second_start", *data])
        for s in range(60):
            writer.writerow(
                [s, *[r["fps"][s] if s < len(r["fps"]) else "" for r in data.values()]]
            )
    chart(data)
    with (HERE / "crossing.csv").open("w") as f:
        writer = csv.writer(f, lineterminator="\n")
        rail = {
            name: run["crossing_phase_fps"]
            for name, run in data.items()
            if name.startswith("rail")
        }
        writer.writerow(["second_in_crossing", *rail])
        for s in range(20):
            writer.writerow([s, *[values[s] for values in rail.values()]])
