#!/usr/bin/env python3
"""Draw the brightness of one high and one low Advent star over half a minute, the twinkle of 2026-12-16 against Natural.

  advent-star-chart.py OUT.png

The curves are layout.star_natural and the Breathe formula, which tests/test_advent_sky_forth.py holds the director's Forth to. Needs matplotlib.
"""
import math
import sys
from pathlib import Path

if len(sys.argv) != 2 or sys.argv[1] in ('-h', '--help'):
    print(__doc__)
    raise SystemExit(0 if len(sys.argv) == 2 else 2)
ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'wflevels/advent_24_buildings'), str(ROOT / 'wflevels/clock_common')]
import matplotlib  # noqa: E402
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
import layout as L  # noqa: E402
import night_sky as N  # noqa: E402

INK, SOFT, GRID, OLD, NEW = '#191919', '#666666', '#e4e4e4', '#f47230', '#257de0'
START, SPAN = 22 * 3600 + 600, 30                                             # 22:10:00, seconds shown
up = [N.star_elevation(s) for s in N.stars()[:L.SKY_STARS_DEFAULT]]
high, low = max(range(len(up)), key=up.__getitem__), min(range(len(up)), key=up.__getitem__)


def before(i, sod):
    """Breathe at 80 per cent and 3 s, the default until 2026-12-17."""
    return 1 - .8 * (1 - (math.sin(math.tau * (L.star_twinkles(i, 3) * sod / 86400 + i * L.STAR_PHASE_K)) + 1) / 2)


plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 11, 'text.color': INK, 'axes.labelcolor': SOFT, 'xtick.color': SOFT, 'ytick.color': SOFT})
fig, axes = plt.subplots(2, 1, figsize=(11, 6.6), dpi=150, sharex=True, sharey=True)
t = [k / 30 for k in range(SPAN * 30 + 1)]
for ax, i, name in ((axes[0], high, 'High star'), (axes[1], low, 'Low star')):
    ax.plot(t, [100 * before(i, START + s) for s in t], color=OLD, lw=2, label='Before: Breathe, 80%, 3 s')
    ax.plot(t, [100 * L.star_natural(i, (START + s) % 3600, L.star_sway(up[i])) for s in t], color=NEW, lw=2, label='Now: Natural, 100%, 3 s')
    ax.set_title(f'{name}, {up[i]:.0f}° up', loc='left', fontsize=12, color=INK)
    ax.grid(axis='y', color=GRID, lw=1)
    ax.set_axisbelow(True)
    for side in ('top', 'right', 'left'):
        ax.spines[side].set_visible(False)
    ax.spines['bottom'].set_color('#bbbbbb')
    ax.tick_params(length=0)
    ax.set(ylim=(0, 104), xlim=(0, SPAN), yticks=(0, 25, 50, 75, 100))
    ax.yaxis.set_major_formatter(lambda v, _: f'{v:.0f}%')
fig.supylabel('Brightness on screen (opacity)', fontsize=11, color=SOFT)
axes[1].set_xlabel('Seconds from 22:10:00')
fig.legend(*axes[0].get_legend_handles_labels(), loc='upper right', ncols=2, frameon=False, bbox_to_anchor=(.985, .995))
fig.tight_layout(rect=(0, 0, 1, .96))
fig.savefig(sys.argv[1])
print(f'high star {high} ({up[high]:.1f} deg), low star {low} ({up[low]:.1f} deg)')
