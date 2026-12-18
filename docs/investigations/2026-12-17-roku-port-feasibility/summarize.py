#!/usr/bin/env python3
"""Summarise run.sh's raw output: best and median time per test, and Hermes-to-native ratios.

Usage: summarize.py OUTPUT.txt
"""
import collections
import re
import statistics
import sys

if len(sys.argv) != 2 or sys.argv[1] in ("-h", "--help"):
    print(__doc__.strip())
    sys.exit(0 if len(sys.argv) == 2 else 2)

TESTS = ["geom 3286", "geom 25000", "split", "fill ns/px"]
times = collections.defaultdict(lambda: collections.defaultdict(list))
pixels = {}
header = []
build = None
for line in open(sys.argv[1]):
    m = re.match(r"== (\S+) \d+", line)
    if m:
        build = m.group(1)
    elif build is None or line.startswith("load after"):
        header.append(line.rstrip())
    elif m := re.match(r"(geom \d+): ([\d.]+) ms", line):
        times[build][m.group(1)].append(float(m.group(2)))
    elif m := re.match(r"split \d+ tris: ([\d.]+) ms", line):
        times[build]["split"].append(float(m.group(1)))
    elif m := re.match(r"raster (\d+) px ([\d.]+) ns/px", line):
        times[build]["fill ns/px"].append(float(m.group(2)))
        pixels[build] = int(m.group(1))

if "hermes-O" not in times or "native-O2" not in times:
    sys.exit("no hermes-O or native-O2 results in " + sys.argv[1])

print("\n".join(header))
runs = len(times["hermes-O"][TESTS[0]])
print(f"\n{runs} runs each. Best / median. geom and split in ms per pass, fill in ns per pixel.")
print(f"{'':20}" + "".join(f"{t:>22}" for t in TESTS))
for build, by_test in times.items():
    cells = "".join(f"{min(by_test[t]):>12.3f} /{statistics.median(by_test[t]):>8.3f}" for t in TESTS)
    print(f"{build:20}{cells}")
print("pixels filled per run: " + ", ".join(f"{b} {n}" for b, n in pixels.items()))

print("\nHermes time divided by the other build's time. Best over best / median over median.")
print(f"{'':20}" + "".join(f"{t:>22}" for t in TESTS))
for build in times:
    if build == "hermes-O":
        continue
    cells = "".join(
        f"{min(times['hermes-O'][t]) / min(times[build][t]):>12.1f} /"
        f"{statistics.median(times['hermes-O'][t]) / statistics.median(times[build][t]):>8.1f}"
        for t in TESTS
    )
    print(f"{build:20}{cells}")
