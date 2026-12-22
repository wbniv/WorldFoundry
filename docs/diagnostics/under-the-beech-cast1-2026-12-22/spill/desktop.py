"""Join the desktop GL sample queries with the matched image comparisons."""

import json
import re
from pathlib import Path

import numpy as np
from PIL import Image
from probe import D
from rect import box

OUT = Path(__file__).resolve().parent
LABELS = [
    "Normal",
    "All local off",
    "Winter ground",
    "Woods",
    "Day sky",
    "Clock core",
    "Snow detail",
    "Other",
]


def queries(path):
    return [
        tuple(map(int, r))
        for r in re.findall(r"^P (\d+) (\d+) (\d+)", (D / path).read_text(), re.M)
    ]


def desktop():
    x, b, w, h = box()
    y = 1080 - b - h
    draws = json.loads((D / "draws.json").read_text())
    groups = json.loads((D / "groups.json").read_text())
    which = {a: int(k) for k, actors in groups.items() for a in actors}
    full, clip = [queries(t + ".log") for t in ["full", "clip"]]
    assert len(clip) == len(full)
    assert all(a[:2] == b[:2] and b[2] <= a[2] for a, b in zip(full, clip))
    # Match frame 94 to the probe by anchoring to the end of the trace.
    sample = full[-13 * 482 : -12 * 482]
    clipped = clip[-13 * 482 : -12 * 482]
    assert sum(r[1] for r in sample) == len(draws) == 43
    for row in draws:
        i, a, name, n, s = row
        assert sample[i] == (n * 3, 1, s)
        row.extend([clipped[i][2], which[a]])

    def image(i, stem="fixed"):
        return np.array(Image.open(D / f"{stem}{i}.png").convert("RGB"))

    normal = image(0)
    late = image(0, "late")
    results = []
    for k, label in enumerate(LABELS):
        active = [r for r in draws if k < 2 or r[-1] == k]
        skip = {r[0] for r in active} if k else set()
        trace = queries(f"group{k}.log")
        # Last simulated frame 95, use the preceding 482 draws.
        check = trace[-2 * 482 : -482]
        assert len(check) == 482
        assert all(
            n == m and actual == (lit and i not in skip)
            for i, ((n, actual, _), (m, lit, _)) in enumerate(zip(check, sample))
        ), k
        diff = (image(k) != normal).any(axis=-1)
        changed = int(diff.sum())
        assert diff[y : y + h, x : x + w].sum() == changed
        later = (image(k, "late") != late).any(axis=-1)
        assert later.sum() == later[y : y + h, x : x + w].sum()
        results.append(
            dict(
                label=label,
                late_changed=int(later.sum()),
                draws=len(active),
                triangles=sum(r[3] for r in active),
                samples=sum(r[4] for r in active),
                inside=sum(r[5] for r in active),
                changed=changed,
            )
        )
    return dict(
        rect=[x, y, w, h], groups=results, draws=sorted(draws, key=lambda r: -r[4])
    )


if __name__ == "__main__":
    print(desktop()["groups"])
