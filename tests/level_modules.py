"""Import one level's generator modules (timeline, parts, forth, ...) without clashing with another level's.

Every clock level has a timeline.py, a parts.py and a forth.py, imported by their plain names from the level's
directory. In one pytest process the first level's modules would stay in sys.modules and the second level's
tests would silently get them (found 2026-11-21: Minute Machine's parts tests failed when run after Tide
Harbour's). load() clears those names, imports the level's modules from its directory, and clears the names
again, so each caller keeps its own module objects and the next level imports its own.

    tl, parts, forth = level_modules.load("tide_harbour", "timeline", "parts", "forth")
"""
from __future__ import annotations

import importlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _forget(directory: str, names) -> None:
    """Drop the named modules and every module that came from the level's directory (a module imported by one of them,
    like Tide Harbour's panel and turns, would otherwise stay behind for the next level to find). Modules from docs/plans/
    go too: several villages' layouts import a layout_data from their own plan's folder, and the first one loaded used to
    answer for the next village (found 2027-01-02: Yule Lads' Cove got Marigold Plaza's)."""
    for name in names:
        sys.modules.pop(name, None)
    for name, module in list(sys.modules.items()):
        file = getattr(module, "__file__", None)
        if file and (Path(file).parent == Path(directory) or ROOT / "docs/plans" in Path(file).parents):
            sys.modules.pop(name, None)


def load(level: str, *names: str):
    directory = str(ROOT / "wflevels" / level)
    _forget(directory, names)
    sys.path.insert(0, directory)
    try:
        modules = [importlib.import_module(name) for name in names]
        for name, module in zip(names, modules):
            assert Path(module.__file__).parent == Path(directory), (name, module.__file__)
    finally:
        sys.path.remove(directory)
        _forget(directory, names)
    return modules[0] if len(modules) == 1 else modules
