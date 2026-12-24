"""Require actual simulator draws and foreground recovery for the opt-in Metal suite."""

from pathlib import Path
import re
import sys

CASES = (
    "walden_pond",
    "walden_pond-ipad",
    "midnight_painters",
    "baseline",
    "faery_garden",
    "aquarium_sea_stars",
)
ERRORS = re.compile(
    r"shader compile failed|pipeline(?: creation| create)? failed|Metal lighting unavailable|"
    r"Metal WF_\w+ unavailable|launch-override rejected|zforth (?:compile )?error|"
    r"texture .*alloc failed",
    re.I,
)


def check(root):
    rows = {
        v[0]: v
        for v in (
            line.split("|")
            for line in (root / "ios-verdict.txt").read_text().splitlines()
        )
    }
    failures = []
    for scene in CASES:
        key = "level-" + scene
        row = rows.get(key, [])
        log = root / f"ios-{key}-launch.log"
        shot = root / f"ios-{key}-screenshot.png"
        if not (
            len(row) == 8
            and row[2:5] == ["yes"] * 3
            and row[5].isdigit()
            and int(row[5]) > 50
            and row[7] == "ok"
        ):
            failures.append(f"{key} failed simulator verdict {row}")
        if not shot.is_file() or shot.stat().st_size == 0:
            failures.append(f"{key} missing screenshot")
        text = log.read_text(errors="replace") if log.exists() else ""
        # Unified logs can include other apps and previous runs on the same device.
        process = text.split("=== unified log")[0]
        if (
            not process
            or "FPS CHECK PASS backend=" not in process
            or "MetalBackend ready" not in process
        ):
            failures.append(f"{key} missing Metal frame check")
        if error := ERRORS.search(process):
            failures.append(f"{key} reported {error.group()}")
        if scene == "midnight_painters":
            for code in ("IMPA", "SKYI"):
                if f"Metal material {code} bound for draw" not in process:
                    failures.append(f"{key} missing {code} draw")
        print(key, row, flush=True)
    if failures:
        raise SystemExit("\n".join(failures))
    print("iOS Metal suite passed")


if __name__ == "__main__":
    check(Path(sys.argv[1]))
