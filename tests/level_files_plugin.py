"""Pytest plugin: fail loudly when a level file a collected test names has not been built.

Levels are build output (docs/plans/2026-12-18-stop-tracking-built-levels.md, Phase 2): a fresh
clone has none until `task levels-build` runs. A test that opens a missing level used to fail with a
bare FileNotFoundError, or skip, and a skip is a failure (Will's rule). So:

- At collection, the source of every collected test module is searched for level file names:
  `wflevels/NAME.iff`, `NAME-standalone.iff`, `wflevels/NAME/NAME.iff` and the like, as literal
  text. A name counts only when it is a file `task levels-build` writes or one listed in
  wflevels/tracked-levels.txt; mesh pieces, bundles and fixtures are left alone. Names built at run
  time (f'{level}-standalone.iff') cannot be seen this way.
- An autouse session fixture then checks that each of those files exists. When any is missing,
  every test of the session errors with one message that lists the missing files, the modules that
  name them, and the command that makes them (`task levels-build`). Nothing is skipped.

The producer map is read only when some collected module names an .iff, so a run of tests that
name no level pays nothing.

Registered by tests/conftest.py. For its own tests: WF_LEVEL_FILES_ROOT replaces the repository
root and WF_LEVEL_FILES_EXPECTED (comma-separated paths) replaces the producer map.
"""
from __future__ import annotations

import os
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(os.environ.get("WF_LEVEL_FILES_ROOT") or Path(__file__).resolve().parents[1])
TOKEN = re.compile(r"[A-Za-z0-9_./-]*?([A-Za-z0-9_.-]+\.iff)\b")
_needs: dict[str, set[str]] = {}     # level file -> test modules that name it
_listed: set[str] = set()


def _known() -> tuple[set[str], set[str]]:
    """(files task levels-build writes, files wflevels/tracked-levels.txt lists)."""
    override = os.environ.get("WF_LEVEL_FILES_EXPECTED")
    if override is not None:
        return {p for p in override.split(",") if p}, set()
    sys.path.insert(0, str(ROOT / "scripts"))
    try:
        import level_producers
    finally:
        sys.path.pop(0)
    plan, _ = level_producers.build_plan(ROOT)
    return {o for p in plan for o in p["outputs"]}, set(level_producers.read_tracked_list(ROOT))


def _candidates(source: str) -> set[str]:
    out = set()
    for m in TOKEN.finditer(source):
        token = m.group(0)
        out.add(token[token.index("wflevels/"):] if "wflevels/" in token else f"wflevels/{m.group(1)}")
    return out


def pytest_collection_modifyitems(session, config, items):
    named: dict[str, set[str]] = {}
    for path in {Path(str(item.fspath)) for item in items}:
        try:
            source = path.read_text(errors="replace")
        except OSError:
            continue
        for candidate in _candidates(source):
            named.setdefault(candidate, set()).add(str(path.relative_to(ROOT)) if path.is_relative_to(ROOT) else str(path))
    if not named:
        return
    built, listed = _known()
    _listed.update(listed)
    for candidate, modules in named.items():
        if candidate in built or candidate in listed:
            _needs.setdefault(candidate, set()).update(modules)


@pytest.fixture(scope="session", autouse=True)
def wf_level_files_present():
    missing = sorted(p for p in _needs if not (ROOT / p).is_file())
    if missing:
        lines = []
        for p in missing:
            how = ("tracked (wflevels/tracked-levels.txt): git checkout -- " + p) if p in _listed else "task levels-build"
            lines.append(f"  {p}  (named by {', '.join(sorted(_needs[p]))}; make it with: {how})")
        pytest.fail(f"{len(missing)} level file(s) the collected tests need are missing; run `task levels-build` "
                    "first (levels are build output, not committed):\n" + "\n".join(lines), pytrace=False)
