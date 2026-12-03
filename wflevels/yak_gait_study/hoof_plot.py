#!/usr/bin/env python3
"""Plot the yak gait study's hooves over the ground, before and after the planted-hoof fix, from the reference model.

"Before" is the gait as committed at BEFORE (the sinusoidal hip swing, read from git into a scratch tree, so this script
never carries a copy of it); "after" is the working tree's. Top row: each hoof's position along the ground against time,
thick while it is on the ground. Bottom row: how far each planted hoof has moved since it landed. Same axes in both
columns, so the slide (24 cm a step before, none after) reads directly.

    python3 wflevels/yak_gait_study/hoof_plot.py [--out PNG]       # host: needs git and matplotlib
"""
from __future__ import annotations

import argparse
import importlib.util
from pathlib import Path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BEFORE = '2197f72b2'                     # the last commit with the sliding gait
FILES = ('wflevels/yak_gait_study/gait.py', 'wflevels/monastery_village/timeline.py',
         'wflevels/monastery_village/layout.py', 'wflevels/clock_common/clockexpr.py')
SECONDS = 7.2                            # two of the old 3.6 s cycles, four and a half of the new 1.6 s ones
COLOURS = {'RL': '#257de0', 'FL': '#f47230', 'RR': '#00b894', 'FR': '#f2a600'}        # categorical slots 1-4, fixed order
LABELS = {'RL': 'left hind', 'FL': 'left fore', 'RR': 'right hind', 'FR': 'right fore'}


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def tracks(gait, planted, samples=1440):
    """{tag: [(t, x, down)]} of each hoof's sole along the walk over SECONDS, from 1 s past 10:00."""
    out = {}
    for name in gait.LEGS:
        tag = name[-2:]
        rows = []
        for i in range(samples + 1):
            t = SECONDS * i / samples
            p = gait.at(1.0 + t)
            rows.append((t, gait.hooves(p)[name][0], planted(gait, p, name)))
        out[tag] = rows
    return out


def planted_moves(rows):
    """[(touchdown x, x)] for every planted sample of a hoof's track."""
    out, land = [], None
    for _, x, down in rows:
        land = (x if land is None else land) if down else None
        if down:
            out.append((land, x))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--out', type=Path,
                    default=ROOT / 'docs/plans/2026-12-02-himalayan-monastery-cuckoo-village/yaks/gait-study-hoof-slide.png')
    args = ap.parse_args()
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt

    with tempfile.TemporaryDirectory() as tmp:
        for f in FILES:
            dest = Path(tmp) / f
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(subprocess.run(['git', '-C', str(ROOT), 'show', f'{BEFORE}:{f}'], check=True,
                                           capture_output=True, text=True).stdout)
        old = load(Path(tmp) / FILES[0], 'gait_before')
        # the old legs lifted only in swing, riding on the body: planted = no lift above the body's hip line
        before = tracks(old, lambda g, p, n: p[n, 'z'] - p[g.YAK, 'z'] - g.L.YAK_HIP < 1e-9)
        for mod in [m for m in sys.modules if m in ('layout', 'timeline', 'clockexpr')]:
            sys.modules.pop(mod)
    sys.path.insert(0, str(HERE))
    new = load(HERE / 'gait.py', 'gait_after')
    after = tracks(new, lambda g, p, n: g.hooves(p)[n][1] < 1e-9)               # planted = the sole on the ground

    fig, axes = plt.subplots(2, 2, figsize=(12, 7), sharex=True, sharey='row', dpi=120,
                             gridspec_kw={'height_ratios': [3, 2]})
    for col, (title, data) in enumerate(((f'Before ({BEFORE}): 1.5 m stride, sinusoidal swing', before),
                                         ('After: 0.70 m stride, duty factor 0.75, linear stance', after))):
        top, bottom = axes[0][col], axes[1][col]
        top.set_title(title, fontsize=11, color='#191919', loc='left')
        for tag in ('RL', 'FL', 'RR', 'FR'):
            rows = data[tag]
            t = [r[0] for r in rows]
            x = [r[1] for r in rows]
            top.plot(t, x, color=COLOURS[tag], lw=1, alpha=.45)
            # thick while planted; slide since touchdown below
            seg_t, seg_x, slide_t, slide = [], [], [], []
            land = None
            for (ti, xi, down) in rows:
                if down:
                    land = xi if land is None else land
                    seg_t.append(ti); seg_x.append(xi)
                    slide_t.append(ti); slide.append((xi - land) * 100)
                else:
                    if seg_t:
                        top.plot(seg_t, seg_x, color=COLOURS[tag], lw=3, solid_capstyle='round')
                        bottom.plot(slide_t, slide, color=COLOURS[tag], lw=2, solid_capstyle='round')
                    seg_t, seg_x, slide_t, slide, land = [], [], [], [], None
            if seg_t:
                top.plot(seg_t, seg_x, color=COLOURS[tag], lw=3, solid_capstyle='round')
                bottom.plot(slide_t, slide, color=COLOURS[tag], lw=2, solid_capstyle='round')
        worst = max(max(abs(xi - land) for land, xi in planted_moves(data[tag])) for tag in data) * 100
        bottom.text(.98, .92, f'largest: {worst:.4f} cm', transform=bottom.transAxes, ha='right', va='top',
                    fontsize=10, color='#191919')
        for ax in (top, bottom):
            ax.grid(True, color='#e6e6e6', lw=.8)
            ax.set_axisbelow(True)
            for side in ('top', 'right'):
                ax.spines[side].set_visible(False)
            for side in ('left', 'bottom'):
                ax.spines[side].set_color('#999999')
            ax.tick_params(colors='#666666', labelsize=9)
        bottom.set_xlabel('time (s)', color='#666666')
        bottom.axhline(0, color='#999999', lw=.8)
    axes[0][0].set_ylabel('hoof along the ground (m)', color='#666666')
    axes[1][0].set_ylabel('planted hoof moved\nsince touchdown (cm)', color='#666666')
    handles = [plt.Line2D([], [], color=COLOURS[tag], lw=3, label=LABELS[tag]) for tag in ('RL', 'FL', 'RR', 'FR')]
    axes[0][0].legend(handles=handles, loc='upper left', frameon=False, fontsize=9, title='thick: on the ground',
                      title_fontsize=9)
    fig.suptitle('Yak gait study: a planted hoof should not move (reference model, CaravanYak0, the study\'s walk)',
                 fontsize=12, color='#191919', x=.01, ha='left')
    fig.tight_layout()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(args.out, facecolor='#ffffff')
    print(args.out, f'{args.out.stat().st_size / 1e3:.0f} kB')


if __name__ == '__main__':
    main()
