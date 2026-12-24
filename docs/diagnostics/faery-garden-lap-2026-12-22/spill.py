"""Score the middle five seconds of twelve 15-second moving replays on cast1."""

from bisect import bisect_right
import json
from pathlib import Path
import re
from statistics import mean, median
import sys

from analyze import OUT, N, RATE, START, check_camera, gpu_windows, read

p = Path(sys.argv[1])
receipt = read(p / "receipt.json")
assert receipt["device"] == "chromecast-test-01" and receipt["status"] == "succeeded"
install = read(p / "apk-installations.json")[0]
builds = read(OUT / "builds.json")
assert install["status"] == "verified"
assert builds["spill-loop"]["apk"] == install["installed_sha256"]
lib = "lib/armeabi-v7a/libwf_dream.so"
assert builds["spill-loop"]["digest"][lib] == builds["interpolated"]["digest"][lib]
assert (
    read(p / "launch-intent.json")["intent"]["extras"][
        "org.worldfoundry.screensaver.LEVEL"
    ]
    == "fg_on"
)
info = read(p / "summary.json")["runs"][0]
assert not info["sampling_holes"] and not info["empty_sample_indices"]
stamps = read(p / "run-1/presents-ns.json")
assert stamps == sorted(set(stamps))
log = (
    (p / "wf.log")
    .read_text(errors="replace")
    .rsplit("=== wf_dream start level ", 1)[-1]
)
assert "zforth compile error" not in log and "Lighting targets unavailable" not in log
assert "Scene lighting 800x450, 3 levels" in log
sizes = re.findall(
    r"scene-size: start-ns=\d+ requested=(\S+) actual=(\S+) output=(\S+)", log
)
assert len(sizes) >= 12 and set(sizes) == {("800x450", "800x450", "1920x1080")}
assert "linked=0" not in log
assert "lighting: interpolated variant=" in log
timings = [
    (m.start(), list(map(int, m[1].split(","))), list(map(int, m[2].split(","))))
    for m in re.finditer(r"frame-pacing: wall-ns=([0-9,]+) cpu-ns=([0-9,]+)", log)
]
positions = [row[0] for row in timings]
first = START + 165
passes = range(2, 14)  # Discard the first two loops and the incomplete tail.
epochs = []
powers = {}
observed = []
for m in re.finditer(r"^LAP [^\n]+", log, re.M):
    fields = m[0].split()
    lap, enabled, power, setting = map(float, fields[-4:])
    if lap not in passes:
        continue
    sec = float(fields[1])
    assert setting == 1 and enabled == (lap % 4 in (0, 3))
    assert power > 0 if enabled else power == 0, fields
    assert first <= sec < first + 15
    if first + 5 <= sec < first + 10:
        powers.setdefault(lap, []).append(power)
    frame = timings[bisect_right(positions, m.start())][1]
    epochs.append(frame[0] - round((15 * lap + sec - first) * N))
    observed.append(m[0])
assert len(observed) == 15 * len(passes)
markers = check_camera(
    "\n".join(observed), True, 1, list(range(first, first + 15)) * len(passes)
)
assert not any(m[-1] for m in markers)
origin = round(median(epochs))
error = max(abs(t - origin) for t in epochs)
assert error < N / 10
gpu = gpu_windows(log)
windows = []
for part in log.split("frame-window: ")[1:]:
    start, end = map(int, re.match(r"start-ns=(\d+) end-ns=(\d+)", part).groups())
    if start not in gpu:
        continue
    director = float(
        re.search(r"frame-profile: director frames=\d+ mean=([\d.]+)", part)[1]
    )
    windows.append((start, end, director * 67.5, gpu[start]))

rows = []
for lap in passes:
    a = origin + (15 * lap + 5) * N
    b = a + 5 * N
    assert stamps[0] < a < b < stamps[-1]
    frames = [
        (c2[0] - c[0], w[7] - w[6] - (c[7] - c[6]))
        for (_, w, c), (_, next_w, c2) in zip(timings, timings[1:])
        if a <= w[0] < next_w[0] <= b
    ]
    lo, hi, director, g = min(windows, key=lambda win: abs(win[0] + win[1] - a - b))
    assert a - 5 * N < lo < hi < b + 5 * N
    assert g["mean_scanlines"] and len(powers[lap]) == 5
    n = bisect_right(stamps, b) - bisect_right(stamps, a)
    assert abs(n - len(frames)) <= 5
    rows.append(
        dict(
            lap=lap,
            on=bool(powers[lap][0]),
            power=round(mean(powers[lap]), 3),
            fps=n / 5,
            cpu=round(mean(v[0] for v in frames) * RATE / N, 1),
            swap_off_cpu=round(mean(v[1] for v in frames) * RATE / N, 1),
            window=[round(170 + (t - a) / N, 3) for t in (lo, hi)],
            director=round(director, 1),
            gpu=g["mean_scanlines"],
            samples=g["samples"],
        )
    )
result = dict(
    job=receipt["job"],
    apk=install["installed_sha256"],
    rows=rows,
    thermal=re.findall(r"Thermal Status: (\d+)", (p / "thermal.txt").read_text()),
)
for state in (True, False):
    group = [row for row in rows if row["on"] == state]
    assert len(group) == 6
    result["on" if state else "off"] = {
        k: round(mean(r[k] for r in group), 2)
        for k in ("fps", "cpu", "swap_off_cpu", "director", "gpu")
    }
print(result)
(OUT / "spill.json").write_text(json.dumps(result, indent=2) + "\n")
