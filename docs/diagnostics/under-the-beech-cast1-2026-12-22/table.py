"""Summarise each house count with equal-duration FPS and per-window CPU means."""

import csv
import json
from pathlib import Path
from statistics import mean

root = Path(__file__).resolve().parent
for mode in ("full", "auto"):
    if not (root / (mode + ".json")).is_file():
        continue
    data = json.loads((root / (mode + ".json")).read_text())
    rows = []
    for h in (0, 25, 50, 100):
        samples = [s for s in data["samples"] if s["houses"] == h]
        windows = [data["windows"][i] for s in samples for i in s["cpu_windows"]]
        assert samples and windows
        row = {
            "houses": h,
            "seconds": len(samples) * 11,
            "fps": round(mean(s["fps"] for s in samples), 2),
            "passes": " / ".join(f"{s['fps']:.2f}" for s in samples),
            "cpu_windows": len(windows),
        }
        for key in [
            "render-actors",
            "draws",
            "triangles",
            "faces-submitted",
            "uploads",
            "upload-bytes",
            "actor-mailbox-writes",
            "static-draws",
            "static-cull-exact-faces",
            "static-cull-off-faces",
        ]:
            row[key] = round(mean(w["counts"][key] for w in windows), 1)
        for key in ["update", "director", "render", "total"]:
            row[key + "_scanlines"] = round(
                1125 * 60 / 1000 * mean(w["cpu_ms"][key] for w in windows)
            )
        rows.append(row)
    with (root / (mode + ".csv")).open("w") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print((root / (mode + ".csv")).read_text())

# The chart keeps the actual order of the samples and a common vertical scale.
if (root / "auto.json").exists():
    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 484" role="img">',
        "<title>Cast1 presentations over time, Full and Auto</title>",
        '<rect width="1000" height="484" rx="16" fill="#102637"/>',
        '<g font-family="system-ui,sans-serif" fill="#f1f7fc">',
    ]

    def label(x, y, text, size=14, color="#dae6ec", anchor="start"):
        svg.append(
            f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" fill="{color}">{text}</text>'
        )

    label(30, 37, "Under the Beech   /   Cast1", 23, "white")
    label(965, 36, "FPS by second   ·   fixed wide view", 16, "#bed4df", "end")
    for k, (name, color) in enumerate([("full", "#ffc37a"), ("auto", "#7ce2d0")]):
        data = json.loads((root / (name + ".json")).read_text())
        y = 214 + k * 198
        label(
            30,
            y - 140,
            name.title() + "   ·   " + data["resolution"].replace("x", " × "),
            16,
            color,
        )
        ts = data["presents_ns"]
        zero = ts[0]

        def x(sec):
            return 74 + sec * 6.55

        for n in range(0, 41, 10):
            label(57, y - 3 * n + 5, n, 13, "#b9d2db", "end")
            svg.append(f'<path d="M74 {y - 3 * n}h884" stroke="#365265"/>')
        for row in data["samples"]:
            sec = (row["start_ns"] - zero) / 1e9
            svg.append(
                f'<rect x="{x(sec)}" y="{y - 120}" width="{11 * 6.55}" height="120" fill="{color}" opacity=".10"/>'
            )
            label(x(sec + 5.5), y + 19, row["houses"], 14, color, "middle")
        label(18, y + 19, "Homes", 13)
        for sec in range(135):
            count = sum(zero + sec * 1e9 < t <= zero + (sec + 1) * 1e9 for t in ts)
            svg.append(
                f'<rect x="{x(sec)}" y="{y - count * 3}" width="5" height="{count * 3}" fill="{color}"><title>{sec} s · {count} FPS</title></rect>'
            )
        for sec in range(0, 136, 15):
            label(x(sec), y + 39, str(sec) + "s", 13, "#b9d2db", "middle")
    label(
        30,
        474,
        "Shaded bands show scored windows. Both runs start after warm-up. Count changes follow the device clock.",
        14,
    )
    svg.append("</g></svg>")
    (root / "fps.svg").write_text("\n".join(svg) + "\n")
