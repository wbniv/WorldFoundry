"""Score the private ground layout comparison on Cast1."""

import json
import re
import sys
from itertools import groupby
from pathlib import Path
from statistics import mean

import numpy as np
from PIL import Image

OUT = Path(__file__).resolve().parent
sys.path.insert(0, str(OUT.parent))
from pacing import N, costs, frames  # noqa: E402

D = Path("build-docker/beech-ground")
SIZES = (482, 498, 546, 498)
FACES = (128548, 128672, 128960, 128672)
LABELS = ("Original", "Uniform 4 × 4", "Uniform 8 × 8", "Adaptive 4 × 4")


def image_pair(a, b):
    def rgb(name):
        im = Image.open(D / name).convert("RGB")
        assert im.size == (1920, 1080)
        return np.asarray(im, dtype=np.int16)

    left, right = rgb(a), rgb(b)
    delta = np.abs(left - right).max(axis=2)
    y, x = np.nonzero(delta > 1)
    # Test isolated differences against the original 3x3 neighbourhood.
    edge = 0
    for j, i in zip(y, x):
        near = left[max(0, j - 1) : j + 2, max(0, i - 1) : i + 2]
        edge += int(np.any(np.max(abs(near - left[j, i]), axis=2) > 1))
    return dict(
        changed=int((delta > 0).sum()),
        over_one=len(x),
        max_channel=int(delta.max()),
        on_edge=edge,
    )


def coverage():
    data = []
    for k, n in enumerate(SIZES):
        s = (D / f"late{k}.log").read_text()
        v = s.split("GT ")[94]
        assert v.startswith(f"{k} 100 ") and "capture frame 93" in v
        draws = [
            tuple(map(int, r)) for r in re.findall(r"^P (\d+) (\d+) (\d+)", v, re.M)
        ]
        assert len(draws) == n
        # Original includes snow decorations. In the split version the
        # decorations and tiles follow the woods, immediately before the sky.
        ground = draws[473:474] if k == 0 else draws[480:-1]
        assert len(ground) == 1 + n - 482
        assert draws[-1][0] == 8832
        assert ground[0][0] == (2076 if k == 0 else 2028)
        assert f"GT {k} 100 " in (D / f"probe{k}.log").read_text()
        data.append(
            dict(
                draws=n,
                full=sum(r[1] for r in draws),
                full_samples=sum(r[2] for r in draws),
                winter_samples=sum(r[2] for r in ground),
                winter_draws=ground,
                frame10=image_pair("fixed0.png", f"fixed{k}.png"),
                frame93=image_pair("late0.png", f"late{k}.png"),
            )
        )
    views = {
        name: image_pair(f"views/{i}-0.png", f"views/{i}-3.png")
        for i, name in enumerate(["Clock", "Burrow", "Lantern"], 1)
    }
    shared = D.with_name("beech-ground-common")
    assert image_pair("fixed0.png", shared.resolve() / "fixed0.png")["changed"] == 0

    def seam(p):
        with Image.open(p) as image:
            return image.convert("RGB").getpixel((1544, 466))

    check = dict(
        frame10=image_pair("fixed0.png", shared.resolve() / "fixed3.png"),
        original=seam(D / "fixed0.png"),
        individual=seam(D / "fixed3.png"),
        common=seam(shared / "fixed3.png"),
    )
    assert check["common"] == check["original"]
    return dict(coverage=data, views=views, shared_origin=check)


def device(directory=D):
    path = directory / "cast1/ground"

    def read(f):
        return json.loads((path / f).read_text())

    receipt = read("receipt.json")
    assert (
        receipt["status"] == "succeeded" and receipt["device"] == "chromecast-test-01"
    )
    installation = read("apk-installations.json")[0]
    assert installation["status"] == "verified"
    assert (
        read("launch-intent.json")["intent"]["extras"][
            "org.worldfoundry.screensaver.LEVEL"
        ]
        == "beech_ground"
    )
    run = read("summary.json")["runs"][0]
    assert run["duration_seconds"] == 195 and not run["sampling_holes"]
    presents = read("run-1/presents-ns.json")
    assert presents == sorted(set(presents))
    log = (path / "wf.log").read_text(errors="replace")
    log = log[log.rindex("VIEW authored=") :]
    assert not re.search("zforth (compile )?error|Scene lighting shader:", log)
    assert "surface=1920x1080 viewport=0,0,1920x1080" in log
    assert "Scene lighting 1920x1080, 3 levels" in log
    assert "lighting-profile: view=0 size=1920x1080 bloom=1" in log
    counts = []
    for row in log.split("frame-window: ")[1:]:
        start, end = map(int, re.match(r"start-ns=(\d+) end-ns=(\d+)", row).groups())
        if presents[0] <= start < end <= presents[-1]:
            c = {
                k: float(v)
                for k, v in re.findall(
                    r"frame-count: ([\w-]+) frames=\d+ mean=([\d.]+)", row
                )
            }
            assert c["frustum-meshes"] == c["batched-meshes"] == 0
            counts.append((start, end, c))
    modes = {}
    k = None
    for match in re.finditer(r"^GT (\d+) (\d+)|frame-pacing: wall-ns=(\d+)", log, re.M):
        if match[1]:
            assert match[2] == "100"
            k = int(match[1])
        elif k is not None:
            modes[int(match[3])] = k
            k = None
    rows = [(modes[w[0]], w, c) for w, c in frames(log) if w[0] in modes]
    assert rows[0][1][0] < presents[0]
    visits = []
    matrices = [[] for _ in LABELS]
    for k, g in groupby(rows, lambda r: r[0]):
        visit = list(g)
        start = visit[0][1][0]
        lo, hi = start + 2 * N, start + 13 * N
        if lo < presents[0] or hi > presents[-1] or visit[-1][1][-1] < hi:
            continue
        check = [c for a, b, c in counts if a >= lo and b <= hi]
        assert check and all(
            c["draws"] == SIZES[k] + 1 and c["faces-submitted"] == FACES[k]
            for c in check
        ), (k, [(c["draws"], c["faces-submitted"]) for c in check])
        steady = [(w, c) for _, w, c in visit if lo <= w[0] and w[-1] <= hi]
        bins = [
            sum(lo + i * N <= t < lo + (i + 1) * N for t in presents) for i in range(11)
        ]
        assert abs(len(steady) - sum(bins)) <= 3
        visits.append(
            dict(
                layout=k,
                start=round((lo - presents[0]) / N, 3),
                fps=round(mean(bins), 5),
                bins=bins,
                wall=costs(w for w, c in steady)["total"],
                cpu=costs(c for w, c in steady)["total"],
            )
        )
        matrices[k].extend(steady)
    assert all(b["layout"] == (a["layout"] + 1) % 4 for a, b in zip(visits, visits[1:]))
    scores = []
    for k, pairs in enumerate(matrices):
        v = [r for r in visits if r["layout"] == k]
        assert len(v) >= 3
        scores.append(
            dict(
                layout=LABELS[k],
                fps=round(mean(x for r in v for x in r["bins"]), 6),
                frames=len(pairs),
                wall=costs(w for w, c in pairs),
                cpu=costs(c for w, c in pairs),
            )
        )
        print(
            LABELS[k],
            [r["fps"] for r in v],
            scores[-1]["fps"],
            scores[-1]["wall"]["total"],
            scores[-1]["cpu"]["total"],
        )
    return dict(
        job=receipt["job"],
        apk=installation["installed_sha256"],
        visits=visits,
        scores=scores,
        thermal=re.findall(
            r"Thermal Status: (\d+)", (path / "thermal.txt").read_text()
        ),
    )


if __name__ == "__main__":
    if sys.argv[1:] == ["--shared"]:
        shared = device(D.with_name("beech-ground-common"))
        (OUT / "shared.json").write_text(json.dumps(shared, indent=2) + "\n")
        sys.exit(0)
    results = device() | coverage()
    (OUT / "results.json").write_text(json.dumps(results, indent=2) + "\n")
