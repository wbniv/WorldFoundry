"""Summarize foreground Beech switch profiles from the shared coordinator."""

import argparse
import json
import re
from pathlib import Path
from statistics import mean

from measure import OUT, profile


def analyze(root, session):
    path = root / session
    name = {"repeat": "reference", "linear2": "linear", "mips2": "mips"}.get(
        session, session
    )
    intent = json.loads((path / "launch-intent.json").read_text())
    assert (
        intent["intent"]["extras"]["org.worldfoundry.screensaver.LEVEL"]
        == "beech_" + name
    )
    log = (path / "wf.log").read_text(errors="replace")
    levels = 1 if name == "oneblur" else 3
    assert re.findall(r"Scene lighting (\S+), (\d+) levels", log)[-1] == (
        "1920x1080",
        str(levels),
    )
    assert re.findall(r"surface=(\S+) viewport=(\S+)", log)[-1] == (
        "1920x1080",
        "0,0,1920x1080",
    )
    d = profile(path, fixed_100=True)
    assert d["run"]["duration_seconds"] == 60
    stamps = d["presents_ns"]
    windows = [
        w
        for w in d["windows"]
        if w["start_ns"] >= stamps[0] and w["end_ns"] <= stamps[-1]
    ]
    assert windows and all(w["houses"] == 100 for w in windows)
    return dict(
        session=session,
        fps=round(d["run"]["fps"], 3),
        series=d["five_second_fps"],
        thermal=d["thermal"],
        apk=d["sha256"],
        windows=len(windows),
        cpu={
            k: round(mean(w["cpu_ms"][k] for w in windows) * 67.5, 1)
            for k in ("total", "render", "update", "director", "actors", "animation")
        },
        counts={
            k: round(mean(w["counts"][k] for w in windows), 1)
            for k in windows[0]["counts"]
        },
        levels=levels,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--mips", action="store_true")
    args = parser.parse_args()
    root = args.root
    data = []
    for line in (root / "jobs").read_text().splitlines():
        session, job = line.split()
        if session == "restore" or not (root / session / "summary.json").exists():
            continue
        if (session in ("plain", "linear", "mips", "mips2", "linear2")) != args.mips:
            raise ValueError("Use --mips only for the texture comparison")
        row = analyze(root, session)
        row["job"] = job
        data.append(row)
        print(
            session,
            row["fps"],
            min(row["series"]),
            row["cpu"]["render"],
            row["counts"]["draws"],
            row["thermal"],
        )
    assert len({r["apk"] for r in data}) == 1
    filename = "mips.json" if args.mips else "switches.json"
    (OUT / "native" / filename).write_text(json.dumps(data, indent=2) + "\n")
