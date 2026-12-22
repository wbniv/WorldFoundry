"""Check actual changes in geometry and score 11 seconds per steady visit."""

from pathlib import Path
from statistics import mean
import json
import sys

from measure import N, OUT
from pacing import costs, verified_run

# Totals include the constant two-triangle overlay draw.
CASES = {
    0: ("Empty", 1, 2, 0),
    1: ("Floor", 2, 4, 0),
    3: ("Floor + gnome", 3, 1424, 0),
    7: ("Floor + gnome + sky", 4, 4368, 1),
}


def analyze(path, device, objects=15):
    out, run, points, _ = verified_run(path, device)
    stamps = run["presents_ns"]
    out["timeline"] = [
        dict(
            start=round((s["start_ns"] - stamps[0]) / N, 2),
            mask=s["mask"],
            fps=round(s["fps"], 2),
            seconds=s["fps_by_second"],
        )
        for s in run["samples"]
    ]
    for mask, (name, draws, faces, mattes) in CASES.items():
        visits = [s for s in run["samples"] if s["mask"] == mask]
        assert len(visits) >= 2
        entries = []
        for v in visits:
            assert v["cpu_windows"]
            for i in v["cpu_windows"]:
                c = run["windows"][i]["counts"]
                assert (
                    c["draws"],
                    c["faces-submitted"],
                    c["matte-draws"],
                    c["level-objects"],
                ) == (draws, faces, mattes, objects), (mask, c)
            lo = v["start_ns"]
            frames = [(w, c) for w, c in points if lo <= w[0] and w[-1] <= lo + 11 * N]
            assert frames and abs(len(frames) - v["frames"]) <= 6
            entries.extend(frames)
        rows = [round(v["fps"], 2) for v in visits]
        fps = mean(v["fps"] for v in visits)
        cpu = costs(c for w, c in entries)
        wall = costs(w for w, c in entries)
        out["views"][name] = dict(
            mask=mask,
            fps=round(fps, 3),
            visits=rows,
            draws=draws,
            faces=faces,
            frames=len(entries),
            cpu=cpu,
            wall=wall,
        )
        print(
            device,
            name,
            round(fps, 2),
            rows,
            "CPU",
            cpu["total"],
            "scene",
            cpu["scene"],
            "off",
            round(wall["total"] - cpu["total"]),
        )
    return out


if __name__ == "__main__":
    root = Path(sys.argv[1])
    idle = root.name.endswith("-idle")
    data = {}
    for i in (1, 2):
        path = root / f"cast{i}" / "bench"
        if (path / "receipt.json").exists():
            data[f"cast{i}"] = analyze(
                path, f"chromecast-test-0{i}", 4014 if idle else 15
            )
    if len(data) == 2:
        assert len({v["apk"] for v in data.values()}) == 1
        (OUT / ("native/idle.json" if idle else "native/bench.json")).write_text(
            json.dumps(data, indent=2) + "\n"
        )
