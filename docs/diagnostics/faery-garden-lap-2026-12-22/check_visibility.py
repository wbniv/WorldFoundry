"""Check full desktop RGB and the actual GL program used for indexed triangles."""

from hashlib import sha256
import json
import os
from pathlib import Path
import sys

from PIL import Image

from analyze import OUT, START, END, section_output, check_camera


def capture(work, mode):
    log = (work / f"{mode}.log").read_text(errors="replace")
    markers = check_camera(log, night=True, variant=mode)
    with Image.open(work / f"{mode}.png") as image:
        assert image.size == (1920, 1080) and image.mode == "RGB"
        assert "IMAGE " + sha256(image.tobytes("raw", "RGB", 0, -1)).hexdigest() in log
    sec = None
    frames = {}
    for line in log.splitlines():
        if line.startswith("LAP "):
            sec = int(line.split()[1])
        if sec is None or not START <= sec < END:
            continue
        if line.startswith("IMAGE "):
            _, digest, draws, indices = line.split()
            assert sec not in frames
            frames[sec] = dict(rgb=digest, draws=int(draws), indices=int(indices))
        if line.startswith("SKIP "):
            _, draws, indices = line.split()
            frames[sec].update(skip_draws=int(draws), skip_indices=int(indices))
    assert list(frames) == list(range(START, END))
    assert len(set(x["rgb"] for x in frames.values())) > 280
    return [m[1:] for m in markers], list(frames.values())


work = Path(sys.argv[1])
camera, off = capture(work, 0)
repeat, on = capture(work, 1)
assert camera == repeat
oak = os.environ.get("OAK") == "1"
split = oak or os.environ.get("BANKS") == "1"
if split:
    assert any(v["skip_draws"] for v in off)
elif os.environ.get("FIXTURES") == "1":
    assert off == on, "fixture selection changed RGB, geometry or shader routing"
else:
    assert not any(v["skip_draws"] for v in off)
assert any(v["skip_draws"] for v in on)
if not split:
    assert all(a["indices"] == b["indices"] for a, b in zip(off, on, strict=True))
out = dict(
    seconds=len(on),
    scene=[800, 450],
    output=[1920, 1080],
    changed_seconds=[
        t for t, (a, b) in enumerate(zip(off, on)) if a["rgb"] != b["rgb"]
    ],
)
for label, frames in (("off", off), ("on", on)):
    out[label] = dict(
        digest=sha256("".join(x["rgb"] for x in frames).encode()).hexdigest(),
        **{
            k: [v[k] for v in frames]
            for k in ("draws", "indices", "skip_draws", "skip_indices")
        },
    )
    print(
        label,
        out[label]["digest"],
        sum(out[label]["skip_draws"]),
        sum(out[label]["skip_indices"]),
    )
dest = section_output(work, "images", oak) if split else OUT / "visibility-images.json"
(Path(sys.argv[2]) if len(sys.argv) > 2 else dest).write_text(
    json.dumps(out, indent=1) + "\n"
)
print("Changed views", len(out["changed_seconds"]))
if split:
    expected = json.loads((OUT / "fixture-images.json").read_text())["on"]["digest"]
    assert out["off"]["digest"] == expected, "control differs from original night lap"
    assert not out["changed_seconds"], out["changed_seconds"]
