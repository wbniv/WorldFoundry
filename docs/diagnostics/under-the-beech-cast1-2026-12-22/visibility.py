"""Compare normal lighting and conservative rejection in the same Cast1 run."""

from itertools import groupby
import json
from pathlib import Path
import re
from statistics import mean
import sys

from measure import N
from pacing import costs, frames, publish

NAMES = ("town", "plane", "townbase", "planebase")


def analyze(path):
    def read(name):
        return json.loads((path / name).read_text())

    name = path.name
    baseline = name.endswith("base")
    town = name.startswith("town")
    receipt = read("receipt.json")
    assert (
        receipt["status"] == "succeeded" and receipt["device"] == "chromecast-test-01"
    )
    install = read("apk-installations.json")[0]
    assert install["status"] == "verified"
    launch = read("launch-intent.json")["intent"]["extras"]
    assert launch["org.worldfoundry.screensaver.LEVEL"] == "beech_" + name
    stats = read("summary.json")["runs"][0]
    assert not stats["sampling_holes"]
    assert stats["duration_seconds"] == (35 if baseline else 135)
    presents = read("run-1/presents-ns.json")
    assert presents == sorted(set(presents))
    log = (path / "wf.log").read_text(errors="replace")
    # The device log may retain the previous process. Its thread CPU clock
    # starts at a different epoch, even if it used the same package name.
    log = log[log.rindex("VIEW authored=") :]
    assert "zforth error" not in log and "zforth compile error" not in log
    assert "Scene lighting shader:" not in log
    assert re.findall(r"surface=(\S+) viewport=(\S+)", log)[-1] == (
        "1920x1080",
        "0,0,1920x1080",
    )
    assert re.findall(r"Scene lighting (\S+), (\d+) levels", log)[-1] == (
        "1920x1080",
        "3",
    )
    assert re.findall(r"lighting-profile: view=(\d+) size=(\S+) bloom=(\d+)", log)[
        -1
    ] == ("0", "1920x1080", "1")
    if town:
        assert {float(x) for x in re.findall(r"BH [\d.]+ ([\d.]+)", log)} == {100}
    memory = (path / "meminfo.txt").read_text()
    pss, rss = map(
        int, re.search(r"TOTAL PSS:\s+(\d+)\s+TOTAL RSS:\s+(\d+)", memory).groups()
    )
    gl = int(re.search(r"GL mtrack\s+(\d+)", memory)[1])
    windows = []
    for row in log.split("frame-window: ")[1:]:
        start, end = map(int, re.match(r"start-ns=(\d+) end-ns=(\d+)", row).groups())
        if start >= presents[0] and end <= presents[-1]:
            counts = {
                key: float(v)
                for key, v in re.findall(
                    r"frame-count: ([\w-]+) frames=\d+ mean=([\d.]+)", row
                )
            }
            assert counts["frustum-meshes"] == counts["batched-meshes"] == 0
            assert counts["faces-submitted"] == (128548 if town else 4)
            windows.append((start, end, counts))
    assert len(windows) >= (4 if baseline else 23)
    out = dict(
        job=receipt["job"],
        apk=install["installed_sha256"],
        pss_kib=pss,
        rss_kib=rss,
        swap_pss_kib=int(re.search(r"TOTAL SWAP PSS:\s+(\d+)", memory)[1]),
        gl_kib=gl,
        thermal=re.findall(
            r"Thermal Status: (\d+)", (path / "thermal.txt").read_text()
        ),
        static_bytes={
            key: sorted({i[2][key] for i in windows})
            for key in (
                "static-cpu-bytes",
                "static-gpu-vertex-bytes",
                "static-gpu-index-bytes",
            )
        },
    )
    if baseline:
        assert "light-visibility: start-ns" not in log
        print(name, "PSS, RSS, GL (KiB)", pss, rss, gl)
        return out
    programs = re.findall(
        r"light-program: variant=(\d+) binary-bytes=(\d+) visibility-bytes=(\d+)", log
    )
    out["program_bytes"] = {variant: int(size) for variant, size, _ in programs}
    out["visibility_bytes"] = sorted({int(size) for _, _, size in programs})
    print(name, "PSS, RSS, GL (KiB)", pss, rss, gl, "programs", programs[:5])
    events = {
        int(m[1]): tuple(map(int, m.groups()[1:]))
        for m in re.finditer(
            r"light-visibility: start-ns=(\d+) mode=(\d+) draws=(\d+) skipped=(\d+) triangles=(\d+) skipped-triangles=(\d+)",
            log,
        )
    }
    data = [(w, c, events[w[0]]) for w, c in frames(log) if w[0] in events]
    assert data[0][0][-1] < presents[0]
    out["timeline"] = []
    out["views"] = {}
    groups = [[], []]
    # Use the actual mode recorded in BeginSceneLighting. Reject partial visits.
    for mode, g in groupby(data, lambda r: r[2][0]):
        visit = list(g)
        start = visit[0][0][0]
        lo, hi = start + 2 * N, start + 13 * N
        if lo < presents[0] or hi > presents[-1] or visit[-1][0][-1] < hi:
            continue
        middle = [(w, c, v) for w, c, v in visit if lo <= w[0] and w[-1] <= hi]
        seconds = [
            sum(lo + i * N < t <= lo + (i + 1) * N for t in presents) for i in range(11)
        ]
        assert abs(sum(seconds) - len(middle)) <= 6
        for _, _, (_, draws, skipped, triangles, skipped_triangles) in middle:
            assert 0 <= skipped <= draws and 0 <= skipped_triangles <= triangles
            if not mode:
                assert skipped == skipped_triangles == 0
            if not town:
                assert (draws, skipped, triangles, skipped_triangles) == (
                    1,
                    mode,
                    2,
                    2 * mode,
                )
        groups[mode].extend(middle)
        fps = mean(seconds)
        out["timeline"].append(
            dict(
                start=round((lo - presents[0]) / N, 2),
                mode=mode,
                seconds=seconds,
                fps=round(fps, 6),
                wall=costs(w for w, _, _ in middle)["total"],
                cpu=costs(c for _, c, _ in middle)["total"],
            )
        )
    assert len(out["timeline"]) >= 8
    for mode, group in enumerate(groups):
        rates = [v["fps"] for v in out["timeline"] if v["mode"] == mode]
        assert len(rates) >= 4
        view = out["views"][str(mode)] = dict(
            fps=round(mean(rates), 6),
            visits=rates,
            frames=len(group),
            wall=costs(w for w, _, _ in group),
            cpu=costs(c for _, c, _ in group),
        )
        for i, k in enumerate(
            ("draws", "skipped", "triangles", "skipped_triangles"), 1
        ):
            view[k] = round(mean(v[i] for _, _, v in group), 1)
        print(
            "on" if mode else "off",
            view["fps"],
            rates,
            "normalized scanlines",
            view["wall"]["total"],
            "cpu",
            view["cpu"]["total"],
            "skipped",
            view["skipped"],
            "of",
            view["draws"],
        )
    return out


if __name__ == "__main__":
    root = Path(sys.argv[1])
    results = {}
    for name in NAMES:
        d = root / "cast1" / name
        if (d / "run-1/presents-ns.json").exists() and (d / "wf.log").exists():
            results[name] = analyze(d)
    if results:
        assert len({v["apk"] for v in results.values()}) == 1
        (root / "results.json").write_text(json.dumps(results, indent=2) + "\n")
    if len(results) == len(NAMES):
        assert all(
            results[key]["static_bytes"] == results[key + "base"]["static_bytes"]
            for key in ("town", "plane")
        )
        publish("visibility", "lightingReport", results, "floor.html")
