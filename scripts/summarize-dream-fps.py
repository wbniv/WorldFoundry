#!/usr/bin/env python3
"""Summarize five-second engine frame windows collected during an Android Dream."""

import argparse
import re
from pathlib import Path

WINDOW = re.compile(r"^frame-window: start-ns=(\d+) end-ns=(\d+)$")
TOTAL = re.compile(r"^frame-profile: total frames=(\d+)\b")


def frame_rates(path):
    window = None
    for line in path.read_text(errors="replace").splitlines():
        match = WINDOW.match(line)
        if match:
            window = tuple(map(int, match.groups()))
            continue
        match = TOTAL.match(line)
        if match and window:
            start, end = window
            if end > start:
                yield int(match.group(1)) * 1_000_000_000 / (end - start)
            window = None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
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
