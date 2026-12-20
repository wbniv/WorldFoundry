"""Read complete five-second windows from the coordinator's frozen-show check."""
import csv
import json
from pathlib import Path
import statistics
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "howto/cuckoo-clock-village/measuring-on-cast1"))
import frame_profile


def measure(folder):
    timeline = json.loads((folder / "input-timeline.json").read_text())
    anchor = timeline["device_anchor"]["device_uptime_ms"] / 1000
    events = timeline["events"]
    assert all(e["outcome"] == "applied" for e in events if e.get("key"))
    releases = [e["score_relative_ms"]/1000 for e in events if e.get("key") == "BACK" and e["edge"] == "up"]
    starts = [e["score_relative_ms"]/1000 for e in events if e.get("key") == "DPAD_CENTER" and e["edge"] == "down"]
    assert len(releases) == len(starts) == 3
    log = (folder / "wf.log").read_text(errors="replace")
    windows = frame_profile.windows(log.rsplit("=== wf_dream start level", 1)[-1])
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow("leg,window,start_s,end_s,frames,fps,draws,triangles".split(","))
    for leg, release, end in zip(("Original", "Split", "Restored"), releases, starts[1:] + [237]):
        rates = []
        for index, window in enumerate(windows, 1):
            a, b = (window[key]/1e9-anchor for key in ("start_ns", "end_ns"))
            if a < release+20 or b > end or b-a < 4.95:
                continue
            writer.writerow([leg, index, round(a, 3), round(b, 3), window["frames"], window["fps"],
                             *(window["counts"][k]["mean"] for k in ("draws", "triangles"))])
            rates.append(window["fps"])
            if len(rates) == 6:
                break
        assert len(rates) == 6, (leg, rates)
        print(leg, release, statistics.median(rates), file=sys.stderr)


if __name__ == "__main__":
    measure(Path(sys.argv[1]))
