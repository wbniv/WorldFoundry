"""Validate the native GL pass ladder from coordinator profiles on Cast1."""

from collections import Counter
import json
from pathlib import Path
import re
from statistics import mean
import sys
from measure import profile, OUT

MODES = {"filters": (0, 1), "resolve": (0, 0), "color": (4, 0), "direct": (5, 0)}


def analyze(path):
    mode = path.name
    view, bloom = MODES[mode]
    receipt = json.loads((path / "receipt.json").read_text())
    assert (
        receipt["device"] == "chromecast-test-01" and receipt["status"] == "succeeded"
    )
    launch = json.loads((path / "launch-intent.json").read_text())
    assert (
        launch["intent"]["extras"]["org.worldfoundry.screensaver.LEVEL"]
        == "beech_" + mode
    )
    log = (path / "wf.log").read_text(errors="replace")
    assert re.findall(r"surface=(\S+) viewport=(\S+)", log)[-1] == (
        "1920x1080",
        "0,0,1920x1080",
    )
    assert re.findall(r"lighting-profile: view=(\d+) size=(\S+) bloom=(\d+)", log)[
        -1
    ] == (str(view), "1920x1080", str(bloom))
    if mode != "direct":
        assert re.findall(r"Scene lighting (\S+), (\d+) levels", log)[-1] == (
            "1920x1080",
            "3",
        )
    run = profile(path, sequence=(0, 100, 0, 100), direct=mode == "direct")
    assert run["resolution"] == "1920x1080" and run["run"]["duration_seconds"] == 75
    samples = json.loads((path / "run-1/samples.json").read_text())
    periods = {int(x["raw"].splitlines()[0]) for x in samples if x.get("raw")}
    assert len(periods) == 1
    period = periods.pop()
    stamps = run["presents_ns"]
    result = dict(
        refresh_ns=period,
        job=receipt["job"],
        apk=run["sha256"],
        thermal=run["thermal"],
        fps_windows=run["five_second_fps"],
        visits=run["samples"],
        views={},
    )
    for houses in (0, 100):
        visits = [r for r in run["samples"] if r["houses"] == houses]
        assert len(visits) >= 2
        windows = [run["windows"][i] for r in visits for i in r["cpu_windows"]]
        assert windows
        # Discard gaps touching a visit boundary. Use the actual refresh
        # reported by SurfaceFlinger, separate from normalized CPU scanlines.
        gaps = Counter(
            round((b - a) / period)
            for v in visits
            for a, b in zip(stamps, stamps[1:])
            if v["start_ns"] <= a < b <= v["start_ns"] + 11_000_000_000
        )
        stats = dict(
            refresh_gaps=dict(sorted(gaps.items())),
            fps=mean(v["fps"] for v in visits),
            scanlines={
                k: round(67.5 * mean(w["cpu_ms"][k] for w in windows), 1)
                for k in ("render", "update")
            },
            counts={
                k: round(mean(w["counts"][k] for w in windows), 1)
                for k in ("draws", "faces-submitted")
            },
        )
        result["views"][houses] = stats
        print(mode, houses, [round(v["fps"], 2) for v in visits], stats)
    return result


if __name__ == "__main__":
    root = Path(sys.argv[1])
    data = {
        k: analyze(root / k) for k in MODES if (root / k / "receipt.json").is_file()
    }
    assert len({r["apk"] for r in data.values()}) == 1
    if data.keys() == MODES.keys():
        (OUT / "native" / "passes.json").write_text(json.dumps(data, indent=2) + "\n")
        page = OUT / "native" / "frame.html"
        html, n = re.subn(
            r"^showPasses\(.*\);$",
            "showPasses(" + json.dumps(data, separators=(",", ":")) + ");",
            page.read_text(),
            flags=re.MULTILINE,
        )
        assert n == 1
        page.write_text(html)
