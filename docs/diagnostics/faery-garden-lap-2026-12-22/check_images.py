"""Compare full desktop frame digests at one-second intervals on the moving lap."""

import hashlib
import json
from pathlib import Path
import sys

from PIL import Image

from analyze import START, END, OUT, check_camera


def read_frames(log, mode):
    markers = check_camera(log)
    images = {}
    draws, indices = {}, {}
    current = None
    for line in log.splitlines():
        if line.startswith("LAP "):
            values = line.split()
            assert values[-3:] == [str(hour), str(lit), str(mode)]
            current = int(values[1])
        if line.startswith("IMAGE ") and current is not None and START <= current < END:
            assert current not in images
            _, images[current], n, total = line.split()
            draws[current] = int(n)
            indices[current] = int(total)
            assert draws[current] > 0 and indices[current] > 0
    assert list(images) == list(range(START, END))
    assert len(set(images.values())) > 280
    return (
        images,
        [m[1:] for m in markers],
        list(draws.values()),
        list(indices.values()),
    )


d = Path(sys.argv[1])
hour, houses = map(int, sys.argv[2:])
lit = houses if hour == 22 else 0
log = (d / "pair.log").read_text(errors="replace")
# The game reads the same framebuffer into its PNG on frame 9.
with Image.open(d / "pair.png") as png:
    assert png.mode == "RGB" and png.size == (1920, 1080)
    pixels = png.tobytes("raw", "RGB", 0, -1)
    assert "IMAGE " + hashlib.sha256(pixels).hexdigest() in log
# Exercise the actual switch used by the device. Continue with the same
# animated level and the same camera, including both bench cutaways.
markers = [line.split() for line in log.splitlines() if line.startswith("LAP ")]
assert [(int(m[1]), int(m[-1])) for m in markers[324:326]] == [(610, 0), (313, 1)]
transition = log.index("LAP 313 ", log.index("LAP 610 "))
a, camera, original_draws, first_indices = read_frames(log[:transition], 0)
b, second_camera, grouped_draws, second_indices = read_frames(log[transition:], 1)
assert camera == second_camera
assert first_indices == second_indices


def digest(frames):
    return hashlib.sha256("".join(frames.values()).encode("ascii")).hexdigest()


result = dict(
    seconds=len(a),
    automatic_switch=True,
    hour=hour,
    houses=houses,
    lit=lit,
    resolution=[1920, 1080],
    scene=[800, 450],
    original=digest(a),
    grouped=digest(b),
    changed_seconds=[t - START for t in a if a[t] != b[t]],
)
print(result)
result.update(
    original_draws=original_draws, grouped_draws=grouped_draws, indices=first_indices
)
(OUT / f"image-check-{hour}-{houses}.json").write_text(
    json.dumps(result, indent=2) + "\n"
)
assert not result["changed_seconds"], result["changed_seconds"]
