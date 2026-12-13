#!/usr/bin/env python3
"""Summarize presented FPS over five-second windows for the Clocks roster."""
from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROFILES = HERE / "cast1-roster-profiles"
WINDOW_NS = 5_000_000_000


def main() -> int:
    results = json.loads((PROFILES / "results.json").read_text())
    rows = []
    for result in results:
        if result.get("status") != "succeeded":
            continue
        folder = PROFILES / result["level"]
        summary = json.loads((folder / "summary.json").read_text())["runs"][0]
        times = json.loads((folder / "run-1/presents-ns.json").read_text())
        anchor = summary["measurement_anchor_ns"]
        duration = summary["duration_seconds"]
        windows = []
        for index in range(int(duration // 5)):
            lower = anchor + index * WINDOW_NS
            upper = lower + WINDOW_NS
            frames = sum(lower < stamp <= upper for stamp in times)
            windows.append(round(frames / 5, 2))
        rows.append({"level": result["level"], "job": result["job"],
                     "fps": round(result["fps"], 2),
                     "missed_refresh_percent": round(result["missed_refresh_percent"], 2),
                     "fps_5s": windows, "status": result["status"],
                     "health": result["health"], "unrestored": result["unrestored"]})
    rows.sort(key=lambda row: row["fps"])
    (PROFILES / "fps-windows.json").write_text(json.dumps({
        "apk_sha256": "9771efa09d373292ed4a945800eed6a9a9265d95f261cb17370688143f53eee5",
        "device": "chromecast-test-01", "refresh_hz": 59.94,
        "warmup_seconds": 10, "measurement_seconds": 30,
        "fps_window_seconds": 5, "levels": rows}, indent=2) + "\n")
    print(f"{len(rows)} levels; {sum(bool(row['unrestored']) for row in rows)} unrestored")
    for row in rows:
        print(f"{row['level']:<27} {row['fps']:>5.2f} FPS  "
              f"five-second {row['fps_5s']}")
    return int(len(rows) != 19 or any(row["unrestored"] or row["health"] != "ready" for row in rows))


if __name__ == "__main__":
    raise SystemExit(main())
