"""Score the Cast1 comparison and update the standalone investigation."""

import json
import re
import shutil
import sys
from itertools import groupby
from statistics import mean

from desktop import OUT, D, desktop

sys.path.insert(0, str(OUT.parent))
from pacing import N, costs, frames


def device(directory):
    def read(name):
        return json.loads((directory / name).read_text())

    receipt = read("receipt.json")
    assert (
        receipt["status"] == "succeeded" and receipt["device"] == "chromecast-test-01"
    )
    install = read("apk-installations.json")[0]
    assert install["status"] == "verified"
    assert (
        read("launch-intent.json")["intent"]["extras"][
            "org.worldfoundry.screensaver.LEVEL"
        ]
        == "beech_spill"
    )
    stats = read("summary.json")["runs"][0]
    assert not stats["sampling_holes"] and stats["duration_seconds"] == 255
    presents = read("run-1/presents-ns.json")
    assert presents == sorted(set(presents))
    log = (directory / "wf.log").read_text(errors="replace")
    log = log[log.rindex("VIEW authored=") :]
    assert not re.search("zforth (compile )?error|Scene lighting shader:", log)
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
    assert {float(x) for x in re.findall(r"BH [\d.]+ ([\d.]+)", log)} == {100}
    windows = 0
    for row in log.split("frame-window: ")[1:]:
        start, end = map(int, re.match(r"start-ns=(\d+) end-ns=(\d+)", row).groups())
        if start >= presents[0] and end <= presents[-1]:
            counts = {
                k: float(v)
                for k, v in re.findall(
                    r"frame-count: ([\w-]+) frames=\d+ mean=([\d.]+)", row
                )
            }
            assert counts["frustum-meshes"] == counts["batched-meshes"] == 0
            assert counts["faces-submitted"] == 128548 and counts["draws"] == 483
            windows += 1
    assert windows >= 45
    modes = {}
    mode = None
    for entry in re.finditer(r"^SP ([0-7])\b|frame-pacing: wall-ns=(\d+)", log, re.M):
        if entry[1]:
            mode = int(entry[1])
        elif mode is not None:
            modes[int(entry[2])] = mode
            mode = None
    rows = [(modes[w[0]], w, c) for w, c in frames(log) if w[0] in modes]
    assert rows[0][1][0] < presents[0]
    visits = []
    metrics = [[] for _ in range(8)]
    for k, g in groupby(rows, lambda r: r[0]):
        visit = list(g)
        start = visit[0][1][0]
        lo, hi = start + 2 * N, start + 13 * N
        if lo < presents[0] or hi > presents[-1] or visit[-1][1][-1] < hi:
            continue
        scored = [(w, c) for _, w, c in visit if lo <= w[0] and w[-1] <= hi]
        fps = [
            sum(lo + i * N <= t < lo + (i + 1) * N for t in presents) for i in range(11)
        ]
        assert abs(sum(fps) - len(scored)) <= 3
        visits.append(
            dict(
                k=k,
                start=round((lo - presents[0]) / N, 3),
                seconds=fps,
                fps=round(mean(fps), 3),
                elapsed=costs(w for w, c in scored)["total"],
                cpu=costs(c for w, c in scored)["total"],
            )
        )
        metrics[k].extend(scored)
    assert all(b["k"] == (a["k"] + 1) % 8 for a, b in zip(visits, visits[1:]))
    results = []
    for k, pairs in enumerate(metrics):
        v = [r for r in visits if r["k"] == k]
        assert len(v) >= 2
        results.append(
            dict(
                fps=round(mean(x for r in v for x in r["seconds"]), 5),
                wall=costs(w for w, c in pairs),
                cpu=costs(c for w, c in pairs),
                frames=len(pairs),
            )
        )
        print(
            k,
            [r["fps"] for r in v],
            results[-1]["fps"],
            results[-1]["wall"]["total"],
            results[-1]["cpu"]["total"],
        )
    return dict(
        job=receipt["job"],
        apk=install["installed_sha256"],
        windows=windows,
        visits=visits,
        timings=results,
        thermal=re.findall(
            r"Thermal Status: (\d+)", (directory / "thermal.txt").read_text()
        ),
    )


if __name__ == "__main__":
    data = device(D / "cast1/spill") | desktop()
    for k, group in enumerate(data["groups"]):
        if k and not group["changed"]:
            continue
        shutil.copyfile(D / f"fixed{k}.png", OUT / f"fixed{k}.png")
    (OUT / "results.json").write_text(json.dumps(data, indent=2) + "\n")
    report = OUT.parents[2] / "investigations/2026-12-22-beech-light-coverage.html"
    html = report.read_text()
    report.write_text(
        re.sub(
            r'(<script id="results" type="application/json">).*?(</script>)',
            lambda m: m[1] + json.dumps(data, separators=(",", ":")) + m[2],
            html,
            flags=re.S,
        )
    )
