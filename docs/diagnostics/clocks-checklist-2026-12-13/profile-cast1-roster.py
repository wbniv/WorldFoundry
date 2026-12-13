#!/usr/bin/env python3
"""Profile the frozen Clocks APK one level at a time through coordinator Tasks."""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
APK = HERE / "clocks-fps-load-fix.apk"
EXPECTED_SHA = "9771efa09d373292ed4a945800eed6a9a9265d95f261cb17370688143f53eee5"
OUT = HERE / "cast1-roster-profiles"
DURATION = 30
WARMUP = 10


def run(*args: str) -> str:
    env = dict(os.environ)
    if args[0] == "chromecast:profile":
        env["WF_CC_LARGE_APK"] = str(APK.stat().st_size)
    result = subprocess.run(["task", *args], cwd=ROOT, env=env,
                            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    if result.returncode:
        raise RuntimeError(f"{' '.join(args)} failed ({result.returncode}): {result.stdout[-1500:]}")
    return result.stdout


def main() -> int:
    if hashlib.sha256(APK.read_bytes()).hexdigest() != EXPECTED_SHA:
        raise RuntimeError("Frozen APK SHA-256 mismatch")
    levels = re.findall(r"(?m)^level\s+([a-z0-9_]+)-standalone\.iff\s*\|",
                        (ROOT / "wflevels/clocks-menu.manifest").read_text())
    selected = set(sys.argv[1:])
    if selected:
        unknown = selected.difference(levels)
        if unknown:
            raise RuntimeError(f"Unknown levels: {sorted(unknown)}")
        levels = [level for level in levels if level in selected]
    OUT.mkdir(exist_ok=True)
    results_path = OUT / "results.json"
    rows = json.loads(results_path.read_text()) if results_path.exists() else []
    completed = {row["level"] for row in rows if row.get("status") == "succeeded"}
    for level in levels:
        if level in completed:
            continue
        recipe = OUT / f"{level}-recipe.json"
        recipe.write_text(json.dumps({"app": "clocks", "workflow": "profile", "apk": str(APK),
                                      "duration": DURATION, "warmup": WARMUP, "runs": 1,
                                      "intent": {"extras": {"org.worldfoundry.screensaver.LEVEL": level}}},
                                     indent=2) + "\n")
        row = next((old for old in reversed(rows)
                    if old["level"] == level and old.get("job") and old.get("status") != "succeeded"),
                   None)
        if row is None:
            row = {"level": level, "duration": DURATION, "warmup": WARMUP}
            rows.append(row)
        try:
            if "job" not in row:
                answer = run("chromecast:profile", "DEVICE=chromecast-test-01",
                             f"RECIPE={recipe.relative_to(ROOT)}", "ASYNC=true")
                job = re.search(r"Accepted (J-[a-f0-9]+):", answer)
                if not job:
                    raise RuntimeError(f"No accepted job in: {answer[-1000:]}")
                row["job"] = job.group(1)
                print(f"{level}: {row['job']} submitted", flush=True)
            run("chromecast:watch", f"JOB={row['job']}")
            evidence = OUT / level
            run("chromecast:evidence", f"JOB={row['job']}", f"OUT={evidence.relative_to(ROOT)}")
            receipt = json.loads((evidence / "receipt.json").read_text())
            row["status"] = receipt["status"]
            row["health"] = receipt.get("health")
            row["unrestored"] = [x.get("key") for x in receipt.get("journal", [])
                                 if x.get("restored") != 1]
            if row["status"] == "succeeded":
                summary = json.loads((evidence / "summary.json").read_text())["runs"][0]
                row.update({key: summary[key] for key in
                            ("fps", "refresh_ms", "p50_ms", "p95_ms", "p99_ms",
                             "worst_ms", "missed_refresh_percent", "frames", "duration_seconds")})
                row.pop("error", None)
        except Exception as exc:
            row["status"] = "error"
            row["error"] = str(exc)
        results_path.write_text(json.dumps(rows, indent=2) + "\n")
        print(f"{level}: {row['status']} {row.get('fps', '')}", flush=True)
        if row["status"] != "succeeded" or row.get("unrestored") or row.get("health") != "ready":
            return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
