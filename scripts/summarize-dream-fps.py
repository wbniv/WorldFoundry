#!/usr/bin/env python3
"""Summarize five-second engine frame windows collected during an Android Dream.

Reads the windows with the shared cast1 measurement module, `frame_profile.py`
(docs/howto/cuckoo-clock-village/measuring-on-cast1/): engine frames divided by the
window's steady-clock length. A logcat's repeated lines are merged and its prefixes
are ignored, so a coordinator log can be given as it is. For the CPU time of those
frames, or an A/B/A comparison, use `frame_profile.py` itself.
"""

import argparse
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _frame_profile():
    path = ROOT / "docs/howto/cuckoo-clock-village/measuring-on-cast1/frame_profile.py"
    spec = importlib.util.spec_from_file_location("measuring_frame_profile", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


frame_profile = _frame_profile()


def frame_rates(path):
    for window in frame_profile.windows(path.read_text(errors="replace")):
        if window["seconds"] > 0:
            yield window["fps"]


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("logs", nargs="+", type=Path)
    args = parser.parse_args()
    print("| Engine log | Windows | Min FPS | Max FPS |")
    print("| --- | ---: | ---: | ---: |")
    missing = False
    for path in args.logs:
        values = list(frame_rates(path))
        if not values:
            print(f"| {path} | 0 | — | — |")
            missing = True
            continue
        print(f"| {path} | {len(values)} | {min(values):.2f} | {max(values):.2f} |")
    return int(missing)


if __name__ == "__main__":
    raise SystemExit(main())
