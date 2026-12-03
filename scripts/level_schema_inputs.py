#!/usr/bin/env python3
"""Files read by levcomp from the OAD directory when compiling a level."""
from pathlib import Path
import json
import re

ROOT = Path(__file__).resolve().parent.parent
CLASS_FIELD = re.compile(r'''\{\s*'STR'\s*\{\s*'NAME'\s*"Class Name"\s*\}\s*\{\s*'DATA'\s*("(?:\\.|[^"\\])*")\s*\}''')
OBJECT = re.compile(r"\{\s*'OBJ'")


def schema_inputs(root: Path = ROOT) -> list[Path]:
    directory = root / "wfsource/source/oas"
    # An incomplete export cannot identify the selected classes. Track the
    # complete roster conservatively until a valid export is available.
    schemas = {p for p in directory.glob("*.oad") if p.stem.lower() != "common"}
    return sorted(schemas | {directory / "objects.lc", directory / "global_settings.inc"})


def level_schema_inputs(level: Path, root: Path = ROOT) -> list[Path]:
    """Candidate output-relevant schemas; fall back to all for unknown levels.

    Callers must also account for generator reads and refresh the list after a
    level changes its set of classes. Incomplete exports use the broad set.
    """
    try:
        text = level.read_text()
        values = CLASS_FIELD.findall(text)
        if not values or len(values) != len(OBJECT.findall(text)):
            return schema_inputs(root)
        names = {json.loads(value).lower() for value in values}
    except (OSError, ValueError):
        return schema_inputs(root)
    if not names or any(not name or Path(name).name != name for name in names):
        return schema_inputs(root)
    directory = root / "wfsource/source/oas"
    names.update({"actor", "levelobj", "levelsettings"})
    return sorted({directory / f"{name}.oad" for name in names} |
                  {directory / "objects.lc", directory / "global_settings.inc"})


if __name__ == "__main__":
    for path in schema_inputs():
        print(path.relative_to(ROOT))
