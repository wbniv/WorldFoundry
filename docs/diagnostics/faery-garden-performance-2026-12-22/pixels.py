"""Compare original device captures, ignoring only the changing FPS overlay."""

import json
from pathlib import Path
import re
import sys

from PIL import Image
import numpy as np

from analyze import N, OUT, PHASES


def diff(a, b):
    with Image.open(a) as left, Image.open(b) as right:
        assert left.size == right.size == (1920, 1080)
        delta = np.abs(
            np.asarray(left.convert("RGB"), np.int16)
            - np.asarray(right.convert("RGB"), np.int16)
        )
    # Leave the whole scene in the comparison, except the small FPS counter.
    keep = np.ones((1080, 1920), dtype=bool)
    keep[1016:1050, 1778:1866] = False
    y, x = np.where((delta.max(axis=2) > 8) & keep)
    delta = delta[keep]
    worst = delta.max(axis=1)
    return dict(
        pixels=len(worst),
        changed=int((worst > 0).sum()),
        above8=int((worst > 8).sum()),
        above8_xyxy=[int(x.min()), int(y.min()), int(x.max() + 1), int(y.max() + 1)]
        if len(x)
        else None,
        largest=int(worst.max()),
        mean_absolute_channel_difference=round(float(delta.mean()), 7),
    )


def frames(folder):
    captures = json.loads((folder / "input-captures.json").read_text())
    run = json.loads((folder / "summary.json").read_text())["runs"][0]
    assert abs(captures["host_start_wall"] - run["measurement_start_wall_time"]) < 0.1
    anchor = run["measurement_anchor_ns"] / N
    log = (
        (folder / "wf.log")
        .read_text(errors="replace")
        .rsplit("type=FaerySettings", 1)[1]
    )
    markers = []
    for sec, phase, start in re.findall(
        r"FG ([\d.]+) ([\d.]+)[^\n]*\n(?:[^\n]*\n)*?[^\n]*?frame-pacing: wall-ns=(\d+),",
        log,
    ):
        if not markers or int(phase) != markers[-1][1]:
            markers.append((int(start) / N, int(phase)))
    selected = {}
    for cap in captures["captures"]:
        t = anchor + (cap["started"] - run["measurement_start_wall_time"])
        end = t + cap["ended"] - cap["started"]
        start, phase = max(m for m in markers if m[0] <= t)
        # Require the entire extraction to stay in a phase with a safety margin.
        margin = min(t - start, start + 15 - end)
        label = PHASES["batch"][phase]
        print(cap["file"], label, round(t - start, 2), round(margin, 2))
        if margin > 1.0 and margin > selected.get(label, (0,))[0]:
            selected[label] = margin, cap["file"]
    assert set(selected) == set(PHASES["batch"])
    return {label: selected[label][1] for label in PHASES["batch"]}


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    chosen = frames(folder)
    pairs = [
        ("all", "bounds"),
        ("all", "grouped"),
        ("all", "both"),
        ("grouped", "both"),
    ]
    report = dict(
        files=chosen,
        excluded_xyxy=[1778, 1016, 1866, 1050],
        comparisons={
            f"{a} vs {b}": diff(folder / chosen[a], folder / chosen[b])
            for a, b in pairs
        },
    )
    text = json.dumps(report, indent=2)
    print(text)
    (OUT / "pixels.json").write_text(text + "\n")
