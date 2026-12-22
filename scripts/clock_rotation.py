"""Validate the WF Clocks direct build convention and standalone timer markers."""
import argparse
from pathlib import Path
import subprocess
import sys

import level_manifest

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "wflevels/clocks-menu.manifest"


def read_bytes(path, staged):
    if staged:
        return subprocess.check_output(["git", "show", ":" + path.relative_to(ROOT).as_posix()], cwd=ROOT)
    return path.read_bytes()


def check(manifest=MANIFEST, *, staged=False, scripts_only=False):
    roster = level_manifest.parse(read_bytes(manifest, staged).decode(), manifest)
    errors = []
    for entry in roster.entries:
        if manifest == MANIFEST:
            script = manifest.parent / entry.id / "build.sh"
            lines = read_bytes(script, staged).decode().splitlines()
            compiler = "bash wftools/wf_blender/build_level_binary.sh"
            calls = [line.strip() for line in lines
                     if compiler in line and not line.lstrip().startswith("#")]
            expected = 'WF_ROTATION_TIMER="${WF_ROTATION_TIMER:-1}" ' + compiler + " " + entry.id
            if calls != [expected]:
                errors.append(f"{script}: expected {expected}")
        if not scripts_only:
            data = read_bytes(manifest.parent / entry.file, staged)
            if data.count(b"wf-rotation-tick") < 2:
                errors.append(f"{entry.file}: rotation timer missing. Run bash scripts/clocks-levels.sh update {entry.id}")
    if errors:
        raise ValueError("\n".join(errors))
    return len(roster.entries)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--staged", action="store_true", help="read the Git index")
    parser.add_argument("--scripts-only", action="store_true", help="preflight before building outputs")
    args = parser.parse_args()
    try:
        count = check(staged=args.staged, scripts_only=args.scripts_only)
    except (ValueError, OSError, subprocess.CalledProcessError) as error:
        sys.exit(f"Clock rotation check failed: {error}")
    print(f"Verified rotation defaults for {count} clocks" + ("" if args.scripts_only else " and their standalone timers"))
