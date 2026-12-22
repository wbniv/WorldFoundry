"""Summarize complete Cast1 trials from measure.py CSV files, in measurement order."""

import sys
from collections import defaultdict
from csv import DictReader
from math import ceil
from pathlib import Path
from statistics import median

from measure import FIXED, POTS, WATER, summary


def table(path):
    groups = defaultdict(list)
    with path.open() as fp:
        for r in DictReader(fp):
            for key, value in r.items():
                if value and key != "mode":
                    r[key] = float(value) if "." in value else int(value)
            groups[r["window"]].append(r)
    sequence = WATER if len(groups) > len(POTS) else POTS
    if groups[1][0]["mode"] == "clear" and len(groups) == len(FIXED):
        sequence = FIXED
    runs = {r["run"] for g in groups.values() for r in g}
    print(
        f"\n{path.name} · {len(runs)} launches per condition · 60 Hz, 1,125 normalized scanlines per frame"
    )
    print(
        "| Window | Engine FPS | Median | P05 | Presented FPS | CPU scanlines | GPU scanlines | GPU coverage |"
    )
    print("|---|---:|---:|---:|---:|---:|---:|---:|")
    result = {}
    total_samples = total_frames = 0
    rows = [r for g in groups.values() for r in g]
    for col in (
        "draws",
        "faces_submitted" if sequence == FIXED else "triangles",
        "static_draws",
    ):
        if len({r[col] for r in rows}) != 1:
            raise ValueError("Mismatched geometry across trials")
    for i, mode in enumerate(sequence, 1):
        block = groups[i]
        if {r["mode"] for r in block} != {mode} or any(
            sum(r["run"] == j for r in block) != 6 for j in runs
        ):
            raise ValueError(f"Missing or mislabelled intervals at {mode} {i}")
        fps, cpu, gpu, valid, frames = summary(block)
        total_samples += valid
        total_frames += frames
        rates = sorted(r["frames"] * 1e9 / (r["end_ns"] - r["start_ns"]) for r in block)
        p05 = rates[ceil(0.05 * len(rates)) - 1]
        sf = [r for r in block if r["presents"] != ""]
        observed = sum(r["end_ns"] - r["start_ns"] for r in sf)
        present = (
            f"{sum(r['presents'] for r in sf) * 1e9 / observed:.2f}"
            if observed
            else "—"
        )
        gpu_label = f"{gpu:.1f}" if gpu is not None else "—"
        print(
            f"| {i} {mode.title()} | {fps:.2f} | {median(rates):.2f} | {p05:.2f} | {present} | {cpu:.1f} | {gpu_label} | {valid / frames:.2%} |"
        )
        result[i] = fps, cpu, gpu
    print(
        f"\n{total_samples:,} valid GPU samples in {total_frames:,} frames ({total_samples / total_frames:.2%})"
    )
    print(
        f"{sum(r['presents'] != '' for r in rows)} of {len(rows)} intervals with presentation coverage"
    )
    triples = (
        [(1, 2, 3), (3, 4, 5)]
        if sequence == POTS
        else [
            (1, 2, 3),
            (3, 4, 7),
            (4, 5, 6),
            (7, 8, 11),
            (8, 9, 10),
            (3, 5, 7),
            (7, 9, 11),
        ]
    )
    if sequence == FIXED:
        print("Separate launches relative to Clear · FPS, CPU, GPU")
        for i in range(2, len(FIXED) + 1):
            print(
                FIXED[i - 1],
                *[
                    "—" if None in (x, y) else f"{y / x - 1:+.2%}"
                    for x, y in zip(result[1], result[i])
                ],
            )
        return
    print("\nControl, trial, control · change in FPS, CPU, GPU")
    for a, b, c in triples:
        changes = [
            "—" if None in (x, y, z) else f"{2 * y / (x + z) - 1:+.2%}"
            for x, y, z in zip(result[a], result[b], result[c])
        ]
        print(f"{a} → {b} → {c}", *changes)


if __name__ == "__main__":
    for name in sys.argv[1:]:
        table(Path(name))
