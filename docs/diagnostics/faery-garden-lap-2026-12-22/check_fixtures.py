"""Check actual GL uniform counts and passing samples for the fixture-list pair."""

import json
from pathlib import Path
from statistics import mean
import sys

from analyze import OUT, START, END, section_output, check_camera

oak = sys.argv[2:] == ["--oak"]
split = oak or sys.argv[2:] == ["--banks"]


def capture(path, mode):
    log = path.read_text(errors="replace")
    check_camera(log, True, mode)
    frames = {}
    sec = None
    for line in log.splitlines():
        if line.startswith("LAP "):
            sec = int(line.split()[1])
            live = int(line.split()[-2 if split else -1])
            if split:
                assert live == mode and line.split()[-1] == "1"
        if sec is None or not START <= sec < END:
            continue
        if line.startswith("FIXTURES "):
            assert sec not in frames
            uploads, *values = map(int, line.split()[1:])
            assert len(values) == 27
            frames[sec] = dict(
                live=live,
                uploads=uploads,
                draws=values[::3],
                passing=values[1::3],
                streamed=values[2::3],
            )
        elif line.startswith("COVERAGE "):
            frames[sec]["coverage"] = list(map(int, line.split()[1:]))
        elif line.startswith("IMAGE "):
            frames[sec]["image"] = line.split()[1:]
    assert list(frames) == list(range(START, END))
    return list(frames.values())


def summary(frames):
    def total(key):
        return [sum(values) for values in zip(*(f[key] for f in frames), strict=True)]

    def weighted(histogram):
        return round(sum(i * n for i, n in enumerate(histogram)) / sum(histogram), 3)

    draws, passing = total("draws"), total("passing")
    return dict(
        views=len(frames),
        static_draws_by_fixture_count=draws,
        static_samples_by_fixture_count=passing,
        mean_per_static_draw=weighted(draws),
        mean_per_passing_static_sample=weighted(passing),
        count_uniform_writes_per_view=round(mean(f["uploads"] for f in frames), 2),
    )


work = Path(sys.argv[1])
off, on = [capture(work / f"{mode}.log", mode) for mode in (0, 1)]
for a, b in zip(off, on, strict=True):
    for f in (a, b):
        assert sum(f["draws"]) == f["coverage"][3]
        assert sum(f["passing"]) == f["coverage"][4]
        assert sum(f["streamed"]) == f["coverage"][7]
    if split:
        # Retain the workload evidence even when the picture check fails.
        continue
    assert a["image"] == b["image"]
    assert a["coverage"] == b["coverage"] and a["streamed"] == b["streamed"]
    # Fades can reduce the original scene list below eight. Every full
    # program sees one common list in the control view.
    active, = (i for i, n in enumerate(a["draws"]) if n)
    assert not any(b["draws"][active + 1:])
assert any(sum(f["passing"][:-1]) for f in on)
if split:
    out = {}
    for lo, hi in [(0, END - START)] + [(s, s + 5) for s in (120, 170, 215, 225, 255)]:
        row = out[f"{lo}-{hi}"] = {}
        for label, frames in (("whole", off[lo:hi]), ("split", on[lo:hi])):
            stats = row[label] = summary(frames)
            # A proxy for fixture list work, independent of the changing
            # number of draws routed to the simpler program.
            hist = stats["static_samples_by_fixture_count"]
            stats["candidate_lights_per_view"] = round(
                sum(i * n for i, n in enumerate(hist)) / len(frames)
            )
            stats["draws_per_view"] = round(mean(int(f["image"][1]) for f in frames), 2)
        print(lo, [s["candidate_lights_per_view"] for s in row.values()])
    section_output(work, "counts", oak).write_text(json.dumps(out, indent=2) + "\n")
    assert all(a["image"][0] == b["image"][0] for a, b in zip(off, on, strict=True)), (
        "RGB changed. Inspect the mismatched views before interpreting the counts."
    )
    sys.exit(0)
if sys.argv[2:] == ["--toggle"]:
    mixed = capture(work / "toggle-live.log", None)
    for offset, frame in enumerate(mixed):
        mode = frame["live"]
        assert mode in (0, 1)
        assert not offset or mode != mixed[offset - 1]["live"], offset
        assert frame == (off, on)[mode][offset], (offset, mode)
    print(f"All {len(mixed)} alternating views matched their fixed controls.")
    sys.exit(0)
out = {}
for label, lo, hi in (("lap", 0, END - START), ("170-175", 170, 175), ("255-260", 255, 260)):
    out[label] = {"off": summary(off[lo:hi]), "on": summary(on[lo:hi])}
    print(label, out[label]["on"])
(OUT / "fixture-counts.json").write_text(json.dumps(out, indent=2) + "\n")

# One draw can cover the entire viewport. Show both denominators explicitly.
svg = ['''<svg xmlns="http://www.w3.org/2000/svg" width="960" height="432" viewBox="0 0 960 432" role="img" aria-labelledby="title desc">
<title id="title">How many lights remain in the filtered list?</title>
<desc id="desc">Seven or eight lights remain on just 6.3 percent of draws but 39.1 percent of passing samples.</desc>
<rect width="960" height="432" rx="12" fill="#f3f6f8"/>
<g font-family="sans-serif" font-size="15" fill="#163343">
<text x="26" y="36" font-size="23" font-weight="bold">Lights per static draw · filtering enabled</text>
<text x="932" y="36" text-anchor="end">Færy Garden · 292 desktop views</text>
<rect x="80" y="58" width="18" height="15" rx="2" fill="#254c89"/>
<text x="106" y="71">Share of draws</text>
<rect x="275" y="58" width="18" height="15" rx="2" fill="#096557"/>
<text x="301" y="71">Share of passing samples</text>''']
for tick in range(0, 41, 10):
    y = 344 - tick * 6
    svg.append(f'<path d="M73 {y}H931" stroke="#c5d3d9"/><text x="62" y="{y+5}" text-anchor="end">{tick}%</text>')
for n in range(9):
    x = 120 + 95 * n
    svg.append(f'<text x="{x}" y="370" text-anchor="middle" font-weight="bold">{n}</text>')
    for dx, key, color in [(-19, "static_draws", "#254c89"), (19, "static_samples", "#096557")]:
        hist = out["lap"]["on"][key + "_by_fixture_count"]
        pct = 100 * hist[n] / sum(hist)
        h = pct * 6
        svg.append(f'<rect x="{x+dx-16}" y="{344-h:.2f}" width="32" height="{h:.2f}" rx="2" fill="{color}"/>')
        svg.append(f'<text x="{x+dx}" y="{336-h:.2f}" font-size="13" text-anchor="middle" fill="{color}">{pct:.1f}</text>')
svg.append('''<text x="480" y="406" text-anchor="middle">Secondary lights in the shader list · static draws using the local-light program only</text></g></svg>''')
(OUT / "fixture-counts.svg").write_text("\n".join(svg) + "\n")
