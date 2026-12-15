"""Application CD bundles are local build products, not repository inputs."""
from pathlib import Path
import subprocess

import pytest

ROOT = Path(__file__).resolve().parents[1]
BUNDLES = (
    'wflevels/cd.iff', 'wflevels/condo-cd.iff', 'wflevels/qbert-cd.iff',
    'wflevels/smb-cd.iff', 'wflevels/smb-menu-cd.iff', 'wflevels/snowgoons-cd.iff',
    'wflevels/clocks-cd.iff', 'wflevels/aquarium-cd.iff', 'wflevels/aquarium-menu-cd.iff',
    'wfsource/source/game/cd.iff',
)


def test_generated_bundles_are_ignored_and_untracked():
    if not (ROOT / '.git').exists():
        pytest.skip('requires a Git checkout')
    tracked = subprocess.check_output(['git', 'ls-files', '--', *BUNDLES], cwd=ROOT, text=True)
    assert not tracked, f'generated bundles are tracked:\n{tracked}'
    ignored = subprocess.check_output(['git', 'check-ignore', '--', *BUNDLES], cwd=ROOT, text=True)
    assert set(ignored.splitlines()) == set(BUNDLES)
