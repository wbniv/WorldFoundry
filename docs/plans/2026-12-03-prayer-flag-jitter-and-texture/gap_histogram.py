"""Gap distribution of the prayer-flag strings: the grid, the first jitter (b6c2dbe97: ±25 % shifts, 3 cm minimum, no
cap), and the capped jitter at 12 % and 20 % of the narrower flag's width (20 % ships). Writes gap-histogram.png and
prints the numbers the plan quotes.

    python3 gap_histogram.py
"""
import importlib.util
from pathlib import Path
import subprocess
import sys

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
LEVEL = ROOT / 'wflevels/monastery_village'
sys.path.insert(0, str(LEVEL))


def load(name, source=None):
    spec = importlib.util.spec_from_file_location(name, source or LEVEL / 'flags.py')
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module            # dataclasses look their module up
    spec.loader.exec_module(module)
    return module


def ratios(flags, variant):
    """Cord gaps as a share of the narrower neighbour's width, prayer strings only."""
    out = []
    for s in flags.strands(variant):
        if s.kind != 'prayer':
            continue
        for a, b in zip(s.pieces, s.pieces[1:]):
            out.append((b.left - a.right) / min(a.right - a.left, b.right - b.left))
    return out


first = HERE / '.flags_b6c2dbe97.py'
first.write_text(subprocess.check_output(['git', '-C', str(ROOT), 'show', 'b6c2dbe97:wflevels/monastery_village/flags.py'],
                                         text=True))
try:
    sets = [('grid (before)', ratios(load('flags_now'), 'grid')),
            ('first jitter, no cap', ratios(load('flags_v1', first), 'jitter'))]
finally:
    first.unlink()
for cap in (.12, .20):
    module = load(f'flags_cap{cap}')
    module.GAP_MAX = cap
    sets.append((f'capped at {round(cap * 100)} %' + (' (ships)' if cap == .20 else ''), ratios(module, 'jitter')))
fig, axes = plt.subplots(len(sets), 1, figsize=(9, 7.2), sharex=True)
for ax, (name, data) in zip(axes, sets):
    ax.hist([100 * r for r in data], bins=[x / 2 for x in range(0, 81)], color='#4a7bd0' if 'ships' in name else '#8a8f98')
    ax.set_ylabel('gaps')
    ax.set_title(f'{name}: {len(data)} gaps, {100 * min(data):.0f} to {100 * max(data):.0f} % of the flag width, '
                 f'mean {100 * sum(data) / len(data):.0f} %', fontsize=10, loc='left')
    ax.spines[['top', 'right']].set_visible(False)
axes[-1].set_xlabel('gap between neighbouring flags, % of the narrower flag\'s width (at the cord)')
fig.tight_layout()
fig.savefig(HERE / 'gap-histogram.png', dpi=110)
for name, data in sets:
    print(f'{name}: n {len(data)}, min {100 * min(data):.1f} %, max {100 * max(data):.1f} %, mean {100 * sum(data) / len(data):.1f} %')
