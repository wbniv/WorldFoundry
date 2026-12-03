"""Inject the optional host-controlled rotation timer into an exported director."""
import json
import re

SCRIPT = re.compile(r"(\{ 'STR' \{ 'NAME' \"Script\" \} \{ 'STR' )(\"(?:\\.|[^\"\\])*\")", re.S)
# The read-only engine mailbox is zero except in an opted-in rotating Dream.
TIMER = (": wf-rotation-tick 1935 read-mailbox dup 0 > if 1936 read-mailbox <= if "
         "1 INDEXOF_END_OF_LEVEL write-mailbox then else drop then ;\nwf-rotation-tick")


def inject(level_text: str) -> str:
    blocks = level_text.split("\t{ 'OBJ'")
    matches = [i for i, block in enumerate(blocks) if re.search(r"\{ 'NAME' \"Director\" \}", block)]
    if len(matches) != 1:
        raise ValueError(f"expected one Director, found {len(matches)}")
    index = matches[0]
    match = SCRIPT.search(blocks[index])
    if not match:
        raise ValueError("Director has no Script field")
    script = json.loads(match.group(2))
    if TIMER in script:
        raise ValueError("rotation timer already present")
    replacement = json.dumps(script.rstrip() + "\n" + TIMER + "\n")
    blocks[index] = blocks[index][:match.start(2)] + replacement + blocks[index][match.end(2):]
    return "\t{ 'OBJ'".join(blocks)


if __name__ == "__main__":
    import pathlib
    import sys
    if len(sys.argv) != 3:
        raise SystemExit("usage: rotation_timer.py SOURCE.lev OUTPUT.lev")
    source, output = (pathlib.Path(value) for value in sys.argv[1:])
    output.write_text(inject(source.read_text()))
