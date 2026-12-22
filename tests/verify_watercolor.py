"""Capture matched Under the Beech views from the engine on a desktop GL display."""
import argparse
import os
from pathlib import Path
import subprocess

from PIL import Image, ImageChops

ROOT = Path(__file__).resolve().parents[1]
LEVEL = ROOT / "wflevels/gnome_cuckoo_village-standalone.iff"
VIEWS = {
    "tree": (1, "2026-06-21T10:08:00"),
    "winter": (1, "2026-12-22T10:08:00"),
    "hearth": (2, "2026-12-22T22:13:30"),
    "lantern": (3, "2026-12-22T22:13:30"),
}


def capture(binary, out, name, camera, time, wash, **controls):
    image = out / (name + ".png")
    properties = {"Camera": camera, "Show framerate": 0, "Wash": wash, **controls}
    args = [str(binary.resolve()), "-L" + str(LEVEL), "-width=960", "-height=540",
            "--vram-width=4096", "--vram-height=2048", "--vram-slot-width=2048",
            "--vram-slot-height=1024", "--vram-perm-width=2048", "--vram-perm-height=2048",
            "--frame-step-smoke=25", "--cycles=1", "-rate20", "--capture-frame=20=" + str(image)]
    args.extend(f"--property=BeechSettings.{key}={value}" for key, value in properties.items())
    env = dict(os.environ, WF_WALL_CLOCK=time + "@0", WF_REST_PORT="0")
    with image.with_suffix(".log").open("w") as log:
        print(name, time, properties, flush=True)
        subprocess.run(args, env=env, cwd=ROOT / "wfsource/source/game", stdout=log,
                       stderr=subprocess.STDOUT, check=True, timeout=180)
    with Image.open(image) as frame:
        return frame.convert("RGB")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--binary", type=Path, default=ROOT / "engine/wf_game")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    out = args.out.resolve()
    out.mkdir(exist_ok=True, parents=True)
    for name, (camera, time) in VIEWS.items():
        standard = capture(args.binary, out, name + "-standard", camera, time, 0)
        wash = capture(args.binary, out, name + "-wash", camera, time, 100)
        delta = ImageChops.difference(standard, wash)
        assert max(channel[1] for channel in delta.getextrema()) > 10, name
        if camera == 1:
            # At 960 × 540 this square lies within the face, including the
            # hub, hands, hour labels and clear paper between the strokes.
            assert delta.crop((373, 120, 587, 334)).getbbox() is None, name
        if name in ("lantern", "hearth"):
            # Isolate emission. Painting the boards must leave the bloom source untouched.
            a, b = [capture(args.binary, out, f"{name}-emission-{strength}", camera, time,
                            strength, **{"Lighting view": 1}) for strength in (0, 100)]
            assert a.getbbox() and not ImageChops.difference(a, b).getbbox(), name
            bare = capture(args.binary, out, name + "-no-bloom", camera, time, 100, Bloom=0)
            assert ImageChops.difference(wash, bare).getbbox(), name
            unlit = capture(args.binary, out, name + "-no-spill", camera, time, 100,
                            Bloom=0, **{"Lantern light" if name == "lantern" else "Firelight": 0})
            assert ImageChops.difference(unlit, bare).getbbox(), name


if __name__ == "__main__":
    main()
