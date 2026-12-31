"""In the Linux test container, check the six APK modes then sample the camera track."""

from pathlib import Path
import sys
import time
import struct

from PIL import Image
import json
import os
import math
import subprocess

root = Path(__file__).resolve().parents[3]
d = root / "build-docker/pond-sky"
sys.path[:0] = [str(root / "tests"), str(root / "wflevels/bamboo_tipper_pond")]
from debug_bridge_client import BridgeClient
import profile_pond as b
import model

idx = json.loads((b.SOURCE / "actor-map.json").read_text())["indices"]
director = idx["Director"]


def check_sky():
    data = (b.SOURCE / "Perm.ruv").read_bytes()
    mipmaps = {
        data[i : i + 32].split(b"\0")[0].decode(): struct.unpack_from(
            "<H", data, i + 46
        )[0]
        & 1
        for i in range(12, len(data), 48)
    }
    for layer in ("pondday.tga", "pondwarm.tga", "pondnight.tga"):
        assert mipmaps[layer], layer
        with Image.open(b.SOURCE / layer) as image:
            assert image.size == (1024, 256)
            assert all(
                image.getpixel((0, y)) == image.getpixel((1023, y))
                for y in range(image.height)
            ), layer
    assert not mipmaps["spray.tga"] and not mipmaps["thicket.tga"]


def run(mode, width):
    bench = mode < len(b.MODES)
    level = (d if bench else root / "wflevels") / "bamboo_tipper_pond-standalone.iff"
    name = f"mode{mode}" if bench else f"route{width}"
    stamp = f"18:{12 + mode:02}:11@0"
    cmd = [
        "/build/maple-engine/src/engine/wf_game",
        "-L" + str(level),
        "--debug-port",
        "17871",
        "--debug-bind",
        "127.0.0.1",
        f"-width={width}",
        "-height=720",
    ]
    with (d / (name + ".log")).open("w") as log:
        p = subprocess.Popen(
            cmd,
            env=dict(os.environ, WF_WALL_CLOCK=stamp, WF_REST_PORT="0"),
            stdout=log,
            stderr=subprocess.STDOUT,
        )
        try:
            c = BridgeClient(port=17871, timeout=60)

            def capture(label):
                c.send(dict(op="screenshot", filename=str(d / (label + ".png"))))
                assert c.wait_for(
                    lambda msg: msg.get("op") == "screenshot_done", timeout=40
                )

            if bench:
                sky, rim, row, n, k = list(b.MODES.values())[mode]
                wanted = {
                    704: sky,
                    706: rim,
                    708: 0,
                    709: sky * (1 - row),
                    760: n,
                    761: k,
                    121: 120,
                    780: 1,
                }
                for m in wanted:
                    c.watch(director, m)
                for _ in range(300):
                    if all(
                        c.mailbox_values.get((director, m)) == v
                        for m, v in wanted.items()
                    ):
                        break
                    time.sleep(0.1)
                else:
                    raise RuntimeError((wanted, c.mailbox_values))
                capture(name)
            else:
                for m in [3009, 3010, 3011]:
                    c.watch(idx["Camera"], m)
                c.watch(director, 160)
                time.sleep(2)
                # Move only the camera. Keep the hands at a fixed reading for all frames.
                source = (
                    "bp-tick "
                    + " ".join(
                        f"{150 + i} read-mailbox {3009 + i % 3} {idx['cs_wide' if i < 3 else 'LookAt']} write-actor-mailbox"
                        for i in range(6)
                    )
                    + " 156 read-mailbox 160 write-mailbox"
                )
                c.send(dict(op="reload_script", idx=director, source=source))
                poses = [model.camera_pose(i) for i in range(0, 60, 3)]
                if width == 1280:
                    poses.extend(
                        (
                            0,
                            0,
                            14,
                            10 * math.cos(i * math.pi / 6),
                            10 * math.sin(i * math.pi / 6),
                            14,
                        )
                        for i in range(12)
                    )
                    poses.extend([(0, 0, 14, 0.1, 0, 25), (0, 0, 28, 0.1, 0, 0)])
                for j, pose in enumerate(poses):
                    for i, v in enumerate((*pose, j + 1)):
                        c.set_mailbox(150 + i, v, director)
                    for _ in range(180):
                        if c.mailbox_values.get((director, 160)) == j + 1 and all(
                            abs(
                                c.mailbox_values.get((idx["Camera"], 3009 + i), 100) - v
                            )
                            < 0.02
                            for i, v in enumerate(pose[:3])
                        ):
                            break
                        time.sleep(0.1)
                    else:
                        raise RuntimeError((pose, c.mailbox_values))
                    time.sleep(0.25)
                    capture(f"{name}-{j:02}")
            print(name, "OK", flush=True)
            c.close()
        finally:
            p.terminate()
            p.wait(timeout=20)


if __name__ == "__main__":
    check_sky()
    for i in range(len(b.MODES)):
        run(i, 1280)
    for width in [1280, 960]:
        run(len(b.MODES), width)
