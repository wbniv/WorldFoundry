#!/usr/bin/env python3
"""Open each Aquarium tank's settings form and capture Display, About and the full artwork.

Plan docs/plans/2026-12-15-aquarium-about.md. For each tank the engine runs under a display, the script holds OK
to open the form, walks the section rail to Display and to About, opens the artwork and closes it again:

  scripts/in-linux-container.sh xvfb-run -a -s "-screen 0 1920x1080x24" python3 tests/capture_aquarium_about.py \
      --binary /build/wf_game --out /build/about aquarium_blue_shrimp [TANK ...]

Writes TANK-display.png, TANK-about.png, TANK-artwork.png and TANK.log. Exits 1 if a form, the card or the
artwork never shows, if the artwork on screen is not the card's picture, or if the log has an ABOUT_CARD error.
Each arrow is held for one frame, and the section rail is read back from the picture, so a slow host cannot skip a sheet.
"""
import argparse
from pathlib import Path
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "tests"), str(ROOT / "scripts")]
from debug_bridge_client import BridgeClient  # noqa: E402
import aquarium_about  # noqa: E402

from PIL import Image, ImageChops, ImageStat  # noqa: E402

OK, UP, DOWN, RIGHT = 1, 1 << 11, 1 << 12, 1 << 13
PANEL = (0x14, 0x2d, 0x25)                  # the form's panel colour


def picture_difference(screen, art_path):
    """Mean difference between the artwork and the middle of the screen, where the viewer fits it."""
    art = Image.open(art_path).convert("RGB")
    best = 255.0
    for scale in [s / 200 for s in range(170, 201)]:     # the viewer leaves a border; find its size
        fit = min(screen.width * scale / art.width, screen.height * scale / art.height)
        size = (round(art.width * fit), round(art.height * fit))
        left, top = (screen.width - size[0]) // 2, (screen.height - size[1]) // 2
        crop = screen.crop((left, top, left + size[0], top + size[1])).resize((320, 180), Image.BOX)
        diff = ImageStat.Stat(ImageChops.difference(crop, art.resize((320, 180), Image.BOX))).mean
        best = min(best, sum(diff) / 3)
    return best


def capture(tank, args):
    level = ROOT / "wflevels" / (tank + "-standalone.iff")
    log_path = args.out / (tank + ".log")
    with log_path.open("w") as log:
        proc = subprocess.Popen([str(args.binary.resolve()), "-L" + str(level), "--debug-port", str(args.port),
                                 "--debug-bind", "127.0.0.1", "-width=1920", "-height=1080",
                                 # room for the tanks' largest textures, as the device has
                                 "--vram-width=4096", "--vram-height=2048", "--vram-slot-width=1024",
                                 "--vram-slot-height=1024", "--vram-perm-width=1024", "--vram-perm-height=1024"],
                                cwd=ROOT / "wfsource/source/game", stdout=log, stderr=subprocess.STDOUT)
        bridge = None
        try:
            bridge = BridgeClient("127.0.0.1", args.port, timeout=60)
            bridge.watch(idx=4, mailbox=1906)        # level time: the level is running once it reports
            deadline = time.monotonic() + 120
            while (4, 1906) not in bridge.mailbox_values:
                if proc.poll() is not None or time.monotonic() > deadline:
                    raise RuntimeError(f"{tank}: the level never reported; see {log_path}")
                time.sleep(.05)

            def shot(name="about"):
                path = (args.out / f"{tank}-{name}.png").resolve()
                path.unlink(missing_ok=True)
                bridge.send(dict(op="screenshot", filename=str(path)))
                if not bridge.wait_for(lambda m: m.get("op") == "screenshot_done", timeout=30) or not path.exists():
                    raise RuntimeError(f"{tank}: no screenshot")
                return Image.open(path).convert("RGB")

            def press(bits):
                # One frame only: the form repeats a key held for 350 ms of real time, which one slow frame exceeds.
                bridge.inject_input("joystick1_raw", bits, 1)
                shot()
                return shot()

            def has_card(im):
                return len({im.getpixel((x, y)) for x in range(1280, 1600, 40) for y in range(300, 440, 20)}) > 8

            def rail(im):
                """The highlighted row of the section rail, or None while the focus is elsewhere."""
                rows = [n for n in range(8) if im.getpixel((540, round((273 + 84 * n) * im.height / 1080)))[1] > 100]
                return rows[0] if len(rows) == 1 else None

            def rail_moves_to(row, name="about"):
                for _ in range(60):     # the picture can lag the key by a frame or more
                    im = shot(name)
                    if rail(im) == row:
                        return im
                raise RuntimeError(f"{tank}: the section rail never reached row {row}")

            bridge.inject_input("joystick1_raw", OK, -1)
            for _ in range(600):
                if shot().getpixel((200, 500)) == PANEL:
                    break
            else:
                raise RuntimeError(f"{tank}: the settings form never opened")
            bridge.inject_input("joystick1_raw", 0, -1)
            shot()
            press(UP)                       # from the first row to the section rail (Left would change a setting)
            rail_moves_to(0)
            for row in range(1, 8):         # Display is the sheet before About
                rail_moves_to(row - 1, "display")
                press(DOWN)
                if has_card(rail_moves_to(row)):
                    break
            else:
                raise RuntimeError(f"{tank}: never saw the About card")
            press(RIGHT)
            shot("about")
            bridge.inject_input("joystick1_raw", OK, -1)
            shot("artwork")
            bridge.inject_input("joystick1_raw", 0, -1)
            difference = picture_difference(shot("artwork"), ROOT / aquarium_about.CARDS[tank][2])
            if difference > 6:
                raise RuntimeError(f"{tank}: the full artwork is not the card's picture (mean difference {difference:.1f})")
        finally:
            if bridge:
                bridge.close()
            proc.terminate()
            try:
                proc.wait(timeout=10)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.wait()
    errors = [line for line in log_path.read_text(errors="replace").splitlines() if "ABOUT_CARD" in line]
    if errors:
        raise RuntimeError(f"{tank}: {errors[0]}")
    print(f"{tank}: ok, artwork difference {difference:.2f}, no ABOUT_CARD line", flush=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("tanks", nargs="*", default=list(aquarium_about.CARDS), metavar="TANK")
    ap.add_argument("--binary", required=True, type=Path)
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--port", type=int, default=7797)
    args = ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    failed = 0
    for tank in args.tanks:
        try:
            capture(tank, args)
        except RuntimeError as error:
            failed = 1
            print("FAIL", error, flush=True)
    return failed


if __name__ == "__main__":
    sys.exit(main())
