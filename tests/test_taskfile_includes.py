"""The shared tasks (task md and others) must be there in a worktree too.

Until 2026-12-31 the include was ../python-tui-lib/..., which from .worktrees/<slug> names a folder that does not exist;
being optional, it dropped every shared task without a word.
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_no_include_depends_on_how_deep_the_checkout_is():
    includes = re.search(r"^includes:\n(.*?)^\S", (ROOT / "Taskfile.yml").read_text(), re.S | re.M).group(1)
    paths = re.findall(r"taskfile:\s*\"?([^\"\s]+)", includes)
    assert any(p.endswith("python-tui-lib/Taskfile.shared.yml") for p in paths)
    assert not [p for p in paths if p.startswith("..")]
