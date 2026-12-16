#!/usr/bin/env python3
"""What the stars, their settings, the moon and its halo each cost on a Chromecast, in one build and one run (docs/plans/2026-12-13-advent-night-sky.md).

  --set sky (the default)        each sky setting off and on again
  --set stars                    240 stars, 240 large ones, Sparkle, no stars at all, and snow with the moving camera, each against the defaults

  recipe                         prints the coordinator's `profile` recipe (submit it with APP=advent-calendar APK=/absolute/frozen.apk): the remote's keys set a still camera, no snow and Time of day = Night in
                                 the Level Settings form, then change one thing and put it back, with a window of steady frames each time
  windows                        prints the windows (seconds from the score's start)
  analyse EVIDENCE_DIR...        FPS of every window of those jobs (input-timeline.json and run-1/presents-ns.json), and each setting's cost:
                                 its window against the mean of the windows with everything on before and after it

The rows of the form are checked against the level by `check-advent-24-buildings.py --night-sky-live`, which drives the same form.
"""
import argparse
import json
import statistics
import sys
from pathlib import Path

# presses of Down from the top of the Advent Calendar sheet (the order of the fields in wfsource/source/oas/adventsettings.oas)
ROWS = {'Snowfall': 0, 'Camera motion': 14, 'Time of day': 21, 'Stars': 23, 'Stars twinkle': 24, 'Star count': 25, 'Star size': 26, 'Twinkle strength': 27,
        'Twinkle speed': 28, 'Twinkle style': 29, 'Moon': 30, 'Moon glow': 31}
SETUP = (('Snowfall', 'DPAD_LEFT', 1), ('Camera motion', 'DPAD_LEFT', 3), ('Time of day', 'DPAD_RIGHT', 3))       # off, Still, Night
OFF = (('Stars', ['Stars']), ('Stars twinkle', ['Stars twinkle']), ('Moon', ['Moon']), ('Moon glow', ['Moon glow']), ('All four', ['Stars', 'Moon']))
MORE = ('Star count', 'DPAD_RIGHT', 16)                                          # from 80 to 240, ten a press
CASES = {'sky': [(f'{label} off', [(f, 'DPAD_LEFT', 1) for f in fields]) for label, fields in OFF],
         'stars': [('240 stars', [MORE]), ('240 large stars', [MORE, ('Star size', 'DPAD_RIGHT', 1)]), ('Sparkle', [('Twinkle style', 'DPAD_RIGHT', 1)]),
                   ('No stars', [('Star count', 'DPAD_LEFT', 8)]), ('Snow and moving camera', [('Snowfall', 'DPAD_RIGHT', 1), ('Camera motion', 'DPAD_RIGHT', 3)])]}
BACK = {'DPAD_LEFT': 'DPAD_RIGHT', 'DPAD_RIGHT': 'DPAD_LEFT'}


def undo(changes):
    return [(field, BACK[key], presses) for field, key, presses in changes]

START, HOLD, OPEN, STEP, PRESS, SETTLE = 15.0, 1500, .7, .25, 80, 3.0      # s to the first key; ms of OK; s for the form; s between keys; ms a key; s after closing


def score(window: float, which: str = 'sky'):
    """(input_script, [(label, start, end)], duration)."""
    keys, windows, at = [], [], START

    def visit(changes):
        nonlocal at
        keys.append({'at': round(at, 3), 'key': 'DPAD_CENTER', 'action': 'hold', 'ms': HOLD})
        at += HOLD / 1000 + OPEN
        row = 0
        for field, key, presses in changes:
            for name in ['DPAD_DOWN'] * (ROWS[field] - row) + [key] * presses:
                keys.append({'at': round(at, 3), 'key': name, 'action': 'hold', 'ms': PRESS})
                at += STEP
            row = ROWS[field]
        keys.append({'at': round(at, 3), 'key': 'BACK', 'action': 'hold', 'ms': PRESS})
        at += SETTLE

    def measure(label):
        nonlocal at
        windows.append((label, round(at, 3), round(at + window, 3)))
        at += window

    visit(SETUP)
    measure('on')
    for label, changes in CASES[which]:
        visit(changes)
        measure(label)
        keys.append({'at': round(at, 3), 'capture': label.lower().replace(' ', '-')})       # after the window: a capture costs frames
        at += 4
        visit(undo(changes))
        measure('on')
    return keys, windows, int(at + 5)


def analyse(folder: Path, windows):
    timeline = json.loads((folder / 'input-timeline.json').read_text())
    frames = json.loads((folder / 'run-1/presents-ns.json').read_text())
    rejected = [e for e in timeline['events'] if not e.get('actual', {}).get('accepted')]
    if rejected:
        raise SystemExit(f'{folder}: {len(rejected)} key edges were not accepted: the settings are unknown')
    first = timeline['events'][0]                            # score time -> the device clock the frames are stamped with
    zero = first['actual']['device_uptime_ms'] - first['score_relative_ms']
    if frames[-1] / 1e6 < zero + windows[-1][2] * 1000:
        raise SystemExit(f'{folder}: the frames stop before the last window')
    fps = []
    for label, start, end in windows:
        inside = [f for f in frames if zero + start * 1000 <= f / 1e6 < zero + end * 1000]
        fps.append((label, (len(inside) - 1) * 1e9 / (inside[-1] - inside[0])))
    return fps


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--window', type=float, default=30.0)
    ap.add_argument('--set', choices=tuple(CASES), default='sky')
    sub = ap.add_subparsers(dest='cmd', required=True)
    sub.add_parser('recipe')
    sub.add_parser('windows')
    sub.add_parser('analyse').add_argument('folders', nargs='+', type=Path)
    args = ap.parse_args()
    keys, windows, duration = score(args.window, args.set)
    if args.cmd == 'recipe':
        json.dump({'workflow': 'profile', 'app': 'advent-calendar', 'duration': duration, 'runs': 1, 'panel': 'require-hidden', 'input_script': keys}, sys.stdout, indent=1)
        print()
    elif args.cmd == 'windows':
        for label, start, end in windows:
            print(f'{start:7.1f} {end:7.1f}  {label}')
    else:
        costs = {}
        for folder in args.folders:
            fps = analyse(folder, windows)
            print(folder, ' '.join(f'{label}={value:.1f}' for label, value in fps))
            for i in range(1, len(fps) - 1, 2):
                around = (fps[i - 1][1] + fps[i + 1][1]) / 2
                costs.setdefault(fps[i][0], []).append(1000 / around - 1000 / fps[i][1])
        for label, values in costs.items():
            print(f'{label}: {statistics.median(values):+.2f} ms a frame (median of {len(values)}: {", ".join(f"{v:+.2f}" for v in values)})')


if __name__ == '__main__':
    main()
