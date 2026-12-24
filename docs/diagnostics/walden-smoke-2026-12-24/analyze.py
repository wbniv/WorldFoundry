"""Score smoke variants using the train study's matched 20-second cycle."""

import csv
import json
from pathlib import Path
import runpy
import sys

HERE = Path(__file__).resolve().parent
measure = runpy.run_path(str(HERE.parent / "walden-train-2026-12-24/analyze.py"))[
    "measure"
]
LABELS = dict(
    full="Full",
    hidden="Full hidden",
    off="Off",
    balanced="Balanced",
    soft="Soft",
    light="Light",
)


def plot(data):
    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 980 620" font-family="sans-serif" fill="#183044" font-size="14"><rect width="100%" height="100%" fill="white"/>',
        '<text x="24" y="34" font-size="21" font-weight="bold">Stack smoke · Cast1 · 1080p · Low reflections · Rain · 16 ducks</text>',
        '<text x="24" y="61">Presented FPS by second of the train cycle. Shading marks the 3–8 second comparison.</text>',
    ]
    for i, (name, title) in enumerate(LABELS.items()):
        x = 46 + 320 * (i % 3)
        y = 123 + 260 * (i // 3)
        svg.append(
            f'<text x="{x}" y="{y - 24}" font-size="18" font-weight="bold">{title}</text><rect x="{x + 39}" y="{y}" width="65" height="144" fill="#eef2f6"/>'
        )
        for tick in (18, 21, 24, 27, 30):
            py = y + (30 - tick) * 12
            svg.append(
                f'<path d="M{x} {py}h260" stroke="#ccd5db"/><text text-anchor="end" x="{x - 8}" y="{py + 5}">{tick}</text>'
            )
        for sec in range(0, 21, 5):
            svg.append(
                f'<text x="{x + sec * 13}" y="{y + 166}" text-anchor="middle">{sec} s</text>'
            )
        for j, color in enumerate(["#06687e", "#ad4612"]):
            r = data.get(name + str(j + 1))
            if not r:
                continue
            points = " ".join(
                f"{x + 6.5 + t * 13},{y + 12 * (30 - v):.1f}"
                for t, v in enumerate(r["crossing_phase_fps"])
            )
            dash = 'stroke-dasharray="5 4"' if j else ""
            svg.append(
                f'<polyline points="{points}" stroke="{color}" {dash} stroke-width="2.5" fill="none"/><text x="{x + 130 * j}" y="{y + 190}" fill="{color}">Run {j + 1} · {r["crossing"]:.2f}</text>'
            )
    (HERE / "crossing.svg").write_text("\n".join(svg + ["</svg>"]) + "\n")


def main(base):
    paths = [
        p.parent
        for p in base.glob("*[123]/summary.json")
        if p.parent.name[:-1] in LABELS
    ]
    data = dict(
        sorted(
            ((p.name, measure(p)) for p in paths),
            key=lambda item: item[1]["first_present_wall"],
        )
    )
    assert len({r["sha256"] for r in data.values()}) == 1
    for key, r in data.items():
        worst, t = r["worst_five"]
        print(
            f"| {LABELS[key[:-1]]} {key[-1]} | {r['average']:.2f} | {r['crossing']:.2f} | {r['exit']:.2f} | {worst:.1f} ({t}–{t + 5} s) | {r['lowest']} | {r['peak_scanlines']:,} | {r['job'].replace('-', '‑')} |"
        )
    (HERE / "measurements.json").write_text(json.dumps(data, indent=1) + "\n")
    for key, name, n in (
        ("fps", "fps.csv", 60),
        ("crossing_phase_fps", "crossing.csv", 20),
    ):
        with (HERE / name).open("w") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(["second_start", *data])
            for s in range(n):
                w.writerow(
                    [s, *[r[key][s] if s < len(r[key]) else "" for r in data.values()]]
                )
    plot(data)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
