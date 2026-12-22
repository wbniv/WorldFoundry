"""Summarize native controls without overwriting the historical runs."""

import json
import re
import sys
from statistics import mean

from pathlib import Path
from measure import OUT, profile

dest = OUT / "native"
dest.mkdir(exist_ok=True)


def costs(windows):
    assert windows
    return [
        round(mean(w["cpu_ms"][key] for w in windows) * 67.5)
        for key in ("total", "update", "render")
    ] + [
        round(mean(w["counts"][key] for w in windows))
        for key in ("draws", "faces-submitted")
    ]


for arg in sys.argv[1:]:
    root = Path(arg)
    assert root.name in ("release", "full", "stress")
    log = (root / "wf.log").read_text(errors="replace")
    assert re.findall(r"Scene lighting (\S+), (\d+) levels", log)[-1] == (
        "1920x1080",
        "3",
    )
    assert re.findall(r"surface=(\S+) viewport=(\S+)", log)[-1] == (
        "1920x1080",
        "0,0,1920x1080",
    )
    d = profile(root)
    d.update(resolution="1920x1080", surface="1920x1080", bloom_levels=3)
    print(root.name, round(d["run"]["fps"], 2), d["five_second_fps"], d["thermal"])
    if root.name == "full":
        for count in (0, 25, 50, 100):
            rows = [r for r in d["samples"] if r["houses"] == count]
            assert len(rows) >= 2
            windows = [d["windows"][i] for r in rows for i in r["cpu_windows"]]
            print(
                count,
                [round(r["fps"], 2) for r in rows],
                round(mean(r["fps"] for r in rows), 2),
                costs(windows),
            )
    if root.name == "stress":
        print(
            costs(
                [
                    w
                    for w in d["windows"]
                    if w["start_ns"] >= d["presents_ns"][0]
                    and w["end_ns"] <= d["presents_ns"][-1]
                ]
            )
        )
    (dest / (root.name + ".json")).write_text(json.dumps(d, indent=1) + "\n")
