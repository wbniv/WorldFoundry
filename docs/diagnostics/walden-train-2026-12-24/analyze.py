"""Measure the complete run and the same portion of each 20-second pass."""

import csv
import json
from pathlib import Path
import runpy
from statistics import mean
import sys

HERE = Path(__file__).resolve().parent
inspect = runpy.run_path(str(HERE.parent / "walden-ceiling-2026-12-24/analyze.py"))[
    "inspect"
]
LABELS = {
    "all": "Full train",
    "nomirror": "No reflection",
    "nosmoke": "No smoke",
    "nosteam": "No steam",
    "bare": "Bare train",
    "mirror": "Reflection only",
    "smoke": "Smoke only",
    "steam": "Steam only",
    "off": "No train",
}


def measure(folder):
    r = inspect(folder, quality="low", crossing=True)
    assert r["refresh_hz"] == 59.94
    for key, start in (("crossing", 3), ("exit", 12)):
        bins = r["crossing_phase_samples"][start : start + 5]
        r[key] = mean(v for b in bins for v in b)
    return r


def plot(data):
    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 980 610" font-family="sans-serif" fill="#183044" font-size="14"><rect width="100%" height="100%" fill="white"/>',
        '<text x="24" y="34" font-size="21" font-weight="bold">Walden Pond · Cast1 · Low · Rain · 16 ducks</text>',
        '<text x="24" y="61">Presented FPS by second of the train cycle. Shading marks the 3–8 second comparison.</text>',
    ]
    for index, (title, names) in enumerate(
        [
            ("Train reflection", ["all", "nomirror"]),
            ("Stack smoke", ["all", "nosmoke"]),
            ("Cylinder steam", ["all", "nosteam"]),
            ("Train without effects", ["bare", "off"]),
        ]
    ):
        x = 60 + 475 * (index % 2)
        y = 126 + 252 * (index // 2)
        svg.append(
            f'<text x="{x}" y="{y - 25}" font-size="18" font-weight="bold">{title}</text><rect x="{x + 60}" y="{y}" width="100" height="144" fill="#eef2f6"/>'
        )
        for tick in (18, 21, 24, 27, 30):
            py = y + (30 - tick) * 12
            svg.append(
                f'<path d="M{x} {py}h400" stroke="#ccd5db"/><text text-anchor="end" x="{x - 8}" y="{py + 5}">{tick}</text>'
            )
        for sec in range(0, 21, 5):
            svg.append(
                f'<text x="{x + sec * 20}" y="{y + 168}" text-anchor="middle">{sec} s</text>'
            )
        for j, name in enumerate(names):
            color = ["#ad4612", "#06687e"][j]
            rows = [r["crossing_phase_fps"] for k, r in data.items() if k[:-1] == name]
            if not rows:
                continue
            points = " ".join(
                f"{x + 10 + t * 20},{y + 12 * (30 - mean(v)):.1f}"
                for t, v in enumerate(zip(*rows))
            )
            dash = 'stroke-dasharray="6 4"' if not j else ""
            left = x + 202 * j
            svg.append(
                f'<polyline points="{points}" stroke="{color}" {dash} stroke-width="2.5" fill="none"/><path d="M{left} {y + 193}h28" stroke="{color}" {dash} stroke-width="3"/><text x="{left + 36}" y="{y + 198}">{LABELS[name]}</text>'
            )
    (HERE / "crossing.svg").write_text("\n".join(svg + ["</svg>"]) + "\n")


def contrasts(data):
    # Equal weight per configuration, averaging any repeated launch first.
    pairs = {
        "reflection": [
            ("nomirror", "all"),
            ("bare", "mirror"),
            ("smoke", "nosteam"),
            ("steam", "nosmoke"),
        ],
        "smoke": [
            ("nosmoke", "all"),
            ("bare", "smoke"),
            ("mirror", "nosteam"),
            ("steam", "nomirror"),
        ],
        "steam": [
            ("nosteam", "all"),
            ("bare", "steam"),
            ("mirror", "nosmoke"),
            ("smoke", "nomirror"),
        ],
    }
    with (HERE / "effects.csv").open("w") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(
            ["effect", "without", "with", "full_fps_cost", "crossing_fps_cost"]
        )
        for effect, group in pairs.items():
            costs = []
            for off, on in group:

                def value(key, field):
                    return mean(
                        r[field] for name, r in data.items() if name[:-1] == key
                    )

                cost = [
                    value(off, k) - value(on, k)
                    for k in ("coordinator_fps", "crossing")
                ]
                costs.append(cost)
                writer.writerow([effect, off, on, *[round(v, 3) for v in cost]])
            writer.writerow(
                [effect, "mean", "mean", *[round(mean(v), 3) for v in zip(*costs)]]
            )


def main(base):
    paths = [
        p.parent
        for p in base.glob("*[12]/summary.json")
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
    if {name[:-1] for name in data} == LABELS.keys():
        contrasts(data)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
