"""Reconcile render timers with the original CPU profile and actual presentations."""

from pathlib import Path
from statistics import mean
import json
import re
import sys

from measure import OUT, profile

SCANLINES = 60 * 1125 / 1000
PARTS = "traversal lighting actor transform static_mesh faces indices stream state index_upload vertex_upload draw bloom composite".split()


def cpu_windows(log):
    windows = {}
    for block in log.split("frame-window: ")[1:]:
        start, end = map(int, re.match(r"start-ns=(\d+) end-ns=(\d+)", block).groups())
        match = re.search(
            r"render-samples: cpu=(\d+) cpu-ms=([\d.]+) control=(\d+) control-ms=([\d.]+) gpu=(\d+) gpu-frame-ms=([\d.]+)",
            block,
        )
        if not match:
            continue
        n, sampled, ref, control, probes, probe = map(float, match.groups())
        sections = {
            name: float(value)
            for name, value in re.findall(r"render-cpu: (\w+) sum-ms=([\d.]+)", block)
        }
        assert set(sections) == set(PARTS)
        assert all(value >= 0 for value in sections.values())
        assert abs(sum(sections.values()) - sampled) < 0.00001
        frames, milliseconds = map(
            float,
            re.search(
                r"frame-profile: render frames=(\d+) mean=([\d.]+)", block
            ).groups(),
        )
        assert n + ref + probes == frames
        assert abs((sampled + control + probe) / frames - milliseconds) < 0.00006
        windows[start] = dict(
            end=end,
            n=int(n),
            sampled=sampled,
            ref=int(ref),
            control=control,
            probes=int(probes),
            probe=probe,
            parts=sections,
        )
    return windows


def summarize(directory):
    receipt = json.loads((directory / "receipt.json").read_text())
    assert receipt["device"] == "chromecast-test-01"
    assert receipt["status"] == "succeeded"
    full = directory.name == "full"
    data = profile(directory, fixed_100=not full)
    assert data["resolution"] == "1920x1080"
    log = (directory / "wf.log").read_text(errors="replace")
    assert re.findall(r"surface=(\S+) viewport=(\S+)", log)[-1] == (
        "1920x1080",
        "0,0,1920x1080",
    )
    assert re.findall(r"Scene lighting (\S+), (\d+) levels", log)[-1] == (
        "1920x1080",
        "3",
    )
    intent = json.loads((directory / "launch-intent.json").read_text())
    assert (
        intent["intent"]["extras"]["org.worldfoundry.screensaver.LEVEL"]
        == "beech_" + directory.name
    )
    windows = cpu_windows(log)
    gpu = [
        tuple(map(int, g))
        for g in re.findall(
            r"render-gpu: start-ns=(\d+) scene-ns=(\d+) bloom-ns=(\d+) composite-ns=(\d+)",
            log,
        )
    ]
    counts = (0, 25, 50, 100) if full else (100,)
    output = dict(
        job=receipt["job"],
        device=receipt["device"],
        resolution=data["resolution"],
        apk=data["sha256"],
        thermal=data["thermal"],
        fps=data["run"]["fps"],
        fps_windows=data["five_second_fps"],
        views={},
    )
    stamps = data["presents_ns"]
    for count in counts:
        if full:
            samples = [r for r in data["samples"] if r["houses"] == count]
            selected = [data["windows"][i] for r in samples for i in r["cpu_windows"]]
            fps = mean(r["fps"] for r in samples)
        else:
            selected = [
                w
                for w in data["windows"]
                if w["start_ns"] >= stamps[0] and w["end_ns"] <= stamps[-1]
            ]
            fps = output["fps"]
        assert selected
        rows = [windows[w["start_ns"]] for w in selected]

        def total(k):
            return sum(r[k] for r in rows)

        parts = {
            k: round(SCANLINES * sum(r["parts"][k] for r in rows) / total("n"), 2)
            for k in PARTS
        }
        # Attribute delayed queries to their submission window, never their readback.
        probes = [
            t for t in gpu if any(w["start_ns"] <= t[0] < w["end_ns"] for w in selected)
        ]
        if probes:
            assert all((t[2] == 0) == (directory.name == "nobloom") for t in probes)
        stats = dict(
            fps=round(fps, 6),
            intervals=(
                [round(r["fps"], 2) for r in samples] if full else output["fps_windows"]
            ),
            cpu_windows=[w["start_ns"] for w in selected],
            samples=total("n"),
            controls=total("ref"),
            gpu_frames=total("probes"),
            sampled=round(SCANLINES * total("sampled") / total("n"), 2),
            control=round(SCANLINES * total("control") / total("ref"), 2),
            probe=round(SCANLINES * total("probe") / total("probes"), 2),
            parts=parts,
            gpu_samples=len(probes),
            gpu={
                k: round(mean(t[i] for t in probes) * SCANLINES / 1e6, 2)
                for i, k in enumerate(("scene", "bloom", "composite"), 1)
            }
            if probes
            else None,
            draws=round(mean(w["counts"]["draws"] for w in selected)),
            submitted=round(mean(w["counts"]["faces-submitted"] for w in selected)),
        )
        output["views"][count] = stats
        print(
            directory.name,
            count,
            stats["fps"],
            stats["sampled"],
            stats["control"],
            stats["gpu_samples"],
            stats["gpu"],
        )
    return output


if __name__ == "__main__":
    results = {Path(p).name: summarize(Path(p)) for p in sys.argv[1:]}
    assert len({r["apk"] for r in results.values()}) == 1
    (OUT / "native" / "render.json").write_text(json.dumps(results, indent=2) + "\n")
    page = OUT / "native" / "frame.html"
    if set(results) == {"reference", "nobloom", "full"} and page.exists():
        html, count = re.subn(
            r"^showRender\(.*\);$",
            "showRender(" + json.dumps(results, separators=(",", ":")) + ");",
            page.read_text(),
            flags=re.MULTILINE,
        )
        assert count == 1
        page.write_text(html)
