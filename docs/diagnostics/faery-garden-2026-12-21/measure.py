"""Read coordinator presentation timestamps around the garden's diagnostic markers."""
import argparse
import json
import re
from pathlib import Path

BASE = ("All", "No bloom", "No cottage spill", "No lamp", "No bake",
        "No reflection", "No shadow", "No local lights", "One blur level",
        "Half resolution", "No emission", "Bypass at native resolution")
OPT = ("All", "No compact composite", "No culling", "Neither optimization",
       "No bloom", "No cottage spill", "No lamp", "No local lights",
       "One blur level", "Half resolution", "No bake", "No reflection")


def measure(directory, names, partial_log=None):
    def read(name):
        return json.loads((directory / name).read_text())

    installed = read("apk-installations.json")[0]
    assert installed["status"] == "verified"
    if partial_log:
        # Failed foreground check. Only use logged presentations while the
        # target existed. SurfaceFlinger samples overlap, so deduplicate.
        stamps = sorted({
            int(row.split()[1])
            for s in read("run-1/samples.json")
            for row in s["raw"].splitlines()[1:]
            if len(row.split()) == 3 and 0 < int(row.split()[1]) < 2**63 - 1
        })
        if any(b - a > 250_000_000 for a, b in zip(stamps, stamps[1:])):
            raise ValueError("Interrupted presentation stream")
    else:
        run = read("summary.json")["runs"][0]
        assert not run["sampling_holes"]
        stamps = read("run-1/presents-ns.json")
    log = (partial_log or directory / "wf.log").read_text(errors="replace")
    markers = list(dict.fromkeys(
        (int(t), int(i)) for t, i in re.findall(r"GardenProfile (\d+) (\d+) ", log)
    ))
    rows = []
    for t, phase in markers:
        # Omit the transition frames and the end of each five-second phase.
        lo, hi = t + 750_000_000, t + 4_750_000_000
        if lo < stamps[0] or hi > stamps[-1]:
            continue
        count = sum(lo < n <= hi for n in stamps)
        rows.append(dict(phase=names[phase], start_ns=lo, frames=count, fps=count / 4))
    if set(r["phase"] for r in rows) != set(names):
        raise ValueError(f"Not enough complete windows in {directory}")
    return dict(partial=bool(partial_log), sha256=installed["installed_sha256"], windows=rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("evidence", type=Path)
    parser.add_argument("--baseline", action="store_true")
    parser.add_argument("--partial-log", type=Path, help="Recover partial data using retained markers")
    args = parser.parse_args()
    print(json.dumps(measure(args.evidence, BASE if args.baseline else OPT, args.partial_log), indent=2))
