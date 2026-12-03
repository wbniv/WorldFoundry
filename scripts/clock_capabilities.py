#!/usr/bin/env python3
"""Update a clock's generated settings independently of its Blender scene."""
from pathlib import Path
import shlex
import subprocess
import sys


def main(clock: str) -> None:
    build = Path("wflevels") / clock / "build.sh"
    logical = build.read_text().replace("\\\n", " ")
    commands = [shlex.split(line) for line in logical.splitlines()
                if line.lstrip().startswith("python3 scripts/gen-settings-capabilities.py ")]
    if len(commands) != 1:
        raise ValueError(f"{build}: expected one static settings generator command")
    command = commands[0]
    def option(name: str) -> str:
        if command.count(name) != 1:
            raise ValueError(f"{build}: expected one {name}")
        return command[command.index(name) + 1]
    inputs = [build, Path(command[1]), Path("wftools/wf_attr_edit/target/release/catalog")]
    inputs.extend(Path(option(name)) for name in ("--oad", "--inherited-oad", "--actor-map"))
    node = [sys.executable, "scripts/build_node.py", "--state",
            f"build-docker/build-nodes/clock-{clock}-capabilities.json"]
    for path in inputs:
        node.extend(("--input", str(path)))
    node.extend(("--output", option("--out"), "--", *command))
    subprocess.run(node, check=True)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: clock_capabilities.py CLOCK")
    main(sys.argv[1])
