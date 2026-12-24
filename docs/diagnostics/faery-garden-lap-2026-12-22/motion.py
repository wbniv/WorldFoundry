"""Review the paired cast1 recordings. This is a picture check, never a timing source."""

from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
import tempfile

import numpy as np

from analyze import OUT, check_camera, read

root = Path(sys.argv[1])
modes = ("off", "on")
build = read(OUT / "builds.json")["fixtures"]["apk"]


def capture(mode):
    p = root / ("motion-" + mode) / "run-motion"
    receipt = read(p / "receipt.json")
    assert receipt["device"] == "chromecast-test-01" and receipt["status"] == "succeeded"
    install = read(p / "apk-installations.json")[0]
    assert install["status"] == "verified" and install["installed_sha256"] == build
    extras = read(p / "launch-intent.json")["intent"]["extras"]
    assert extras["org.worldfoundry.screensaver.LEVEL"] == "fg_" + mode
    log = (p / "wf.log").read_text(errors="replace").rsplit("=== wf_dream start level ", 1)[-1]
    check_camera(log, True, int(mode == "on"))
    segments = read(p / "recording-manifest.json")["segments"]
    assert len(segments) == 2
    frames, files, sources = [], [], []
    for seg in segments:
        file = p / seg["file"]
        assert sha256(file.read_bytes()).hexdigest() == seg["sha256"]
        files.append(file)
        video = seg["video"]
        sources.append(dict(sha256=seg["sha256"], frames=video["frames"],
                            capture_fps=video["observed_fps"], seconds=video["duration_seconds"]))
        pixels = subprocess.check_output([
            "ffmpeg", "-v", "error", "-threads", "3", "-filter_threads", "1", "-i", str(file),
            "-an", "-vf", "fps=4,scale=96:54:flags=fast_bilinear,format=rgb24",
            "-f", "rawvideo", "-",
        ])
        frames.append(np.frombuffer(pixels, np.uint8).reshape(-1, 54, 96, 3).astype(np.float32))
    # Locate the cuts into and out of both bench close-ups with quarter-second resolution.
    step = np.abs(np.diff(frames[0], axis=0)).mean(axis=(1, 2, 3))
    cuts = np.sort(np.argsort(step)[-4:] + 1)
    assert np.allclose((cuts - cuts[0]) / 4, [0, 12, 120, 132], atol=0.75), cuts
    info = dict(job=receipt["job"], sources=sources, bench_cuts_s=(cuts / 4).tolist())
    print(mode, info, flush=True)
    return files, frames, info


def offset(a, b, shift):
    # Median per-frame absolute RGB error, for alignment only. Avoid recorder boundaries.
    x = a[20:-20:2]
    y = b[20 + shift:len(a) - 20 + shift:2]
    if len(y) != len(x):
        return float("inf")
    return float(np.median(np.abs(x - y).mean(axis=(1, 2, 3))))


def excerpt(part, starts, duration, path):
    command = ["ffmpeg", "-v", "error", "-y", "-filter_complex_threads", "1"]
    for mode, start in zip(modes, starts):
        command += ["-ss", str(start), "-t", str(duration), "-threads", "2", "-i", str(files[mode][part])]
    # Silent clips at normal speed. Five output frames per second suit the sparse TV capture.
    prepare = "setpts=PTS-STARTPTS,fps=5,scale=544:306:flags=area,setsar=1"
    command += ["-filter_complex", f"[0:v]{prepare}[a];[1:v]{prepare}[b];[a][b]hstack=shortest=1",
                "-an", "-c:v", "libx264", "-threads", "2", "-preset", "veryfast",
                "-pix_fmt", "yuv420p", "-crf", "18", str(path)]
    subprocess.run(command, check=True)


files, frames, records = {}, {}, {}
for mode in modes:
    files[mode], frames[mode], records[mode] = capture(mode)
shifts = [
    min(range(-16, 17), key=lambda x: offset(frames["off"][i], frames["on"][i], x)) / 4
    for i in (0, 1)
]
for a, b in zip(records["off"]["bench_cuts_s"], records["on"]["bench_cuts_s"]):
    assert abs(b - a - shifts[0]) <= 0.75
first = records["off"]["bench_cuts_s"][0]
shots = []
with tempfile.TemporaryDirectory() as temp:
    listing = Path(temp) / "clips.txt"
    for i, (label, part, start, duration) in enumerate([
        ("First bench", 0, first + 1, 9),
        ("Bridge", 0, first + 52, 10),
        ("Cottages", 0, first + 80, 10),
        ("Second bench", 0, first + 121, 9),
        ("River", 1, 20, 14),
    ]):
        starts = [start, start + shifts[part]]
        shots.append(dict(shot=label, segment=part + 1, starts_off_on_s=starts, seconds=duration))
        excerpt(part, starts, duration, Path(temp) / f"{i}.mp4")
    listing.write_text("".join(f"file '{n}.mp4'\n" for n in range(len(shots))))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-i", str(listing),
                    "-c", "copy", "-movflags", "+faststart", str(OUT / "fixture-motion.mp4")], check=True)
(OUT / "fixture-motion.json").write_text(json.dumps(
    dict(apk=build, captures=records, on_offset_s=shifts, clips=shots), indent=2
) + "\n")
