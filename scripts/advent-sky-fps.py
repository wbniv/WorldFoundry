#!/usr/bin/env python3
"""What the stars, their settings, the moon and its halo each cost on a Chromecast, in one build and one run (docs/plans/2026-12-13-advent-night-sky.md).

  --set sky (the default)        each sky setting off and on again
  --set stars                    240 stars, 240 large ones, Sparkle, no stars at all, and snow with the moving camera, each against the defaults
  --set candles                  Candles Off and Night (lit: the score sets Time of day to Night, which the candles follow), Window lights off (the candles
                                 stay), and the forest and flicker checkboxes off (docs/plans/2026-12-04-advent-candles-and-time-of-day.md)

  --set detail                   Building detail off and on again, with everything else at its default: the snow falls and the camera moves. Give it
                                 --window 72, one whole swing of the camera (docs/plans/2026-12-03-advent-building-detail.md)

  --set night                    Time of day = Night and back, with everything else at its default: stars, snow and the moving camera. --window 72 too

  recipe                         prints the coordinator's `profile` recipe (submit it with APP=advent-calendar APK=/absolute/frozen.apk): the remote's keys set a still camera, no snow and Time of day = Night in
                                 the Level Settings form, then change one thing and put it back, with a window of steady frames each time
  windows                        prints the windows (seconds from the score's start)
  analyse EVIDENCE_DIR...        FPS of every window of those jobs (input-timeline.json and run-1/presents-ns.json), and each setting's cost:
                                 its window against the mean of the windows with everything on before and after it

The way through the form's pages is read from adventsettings.oas and checked against the level by `check-advent-24-buildings.py --night-sky-live`, which drives the same form.
"""
import argparse
import json
import re
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def pages(oas: Path = ROOT / 'wfsource/source/oas/adventsettings.oas'):
    """[(page title, [setting, ...])] of the Level Settings form: every sheet of the .oas is a page, in this order."""
    out = []
    for line in oas.read_text(encoding='utf-8').splitlines():
        if found := re.match(r'\s*PROPERTY_SHEET_HEADER\(([^,)]+)', line):
            out.append((found[1], []))
        elif (found := re.match(r'\s*TYPEENTRY\w+\(([^,]+),', line)) and 'SHOW_AS_HIDDEN' not in line:
            out[-1][1].append(found[1])
        elif re.match(r'\s*@include global_settings\.inc', line):
            out += pages(oas.with_name('global_settings.inc'))
    return out


def route(changes, sheets=None):
    """The remote's keys for [(setting, key, presses)] in a form that has just opened (first page, first row). Up on a page's first row goes to the list
    of pages, Up and Down choose one there, and Right enters it at its first row."""
    place = {name: (page, row) for page, (_, names) in enumerate(sheets or pages()) for row, name in enumerate(names)}
    keys, page, row = [], 0, 0
    for field, key, presses in changes:
        to_page, to_row = place[field]
        if to_page != page:
            keys += ['DPAD_UP'] * (row + 1) + ['DPAD_DOWN' if to_page > page else 'DPAD_UP'] * abs(to_page - page) + ['DPAD_RIGHT']
            page, row = to_page, 0
        keys += ['DPAD_DOWN' if to_row > row else 'DPAD_UP'] * abs(to_row - row) + [key] * presses
        row = to_row
    return keys


SETUP = (('Snowfall', 'DPAD_LEFT', 1), ('Camera motion', 'DPAD_LEFT', 3), ('Time of day', 'DPAD_RIGHT', 3))       # off, Still, Night
OFF = (('Stars', ['Stars']), ('Stars twinkle', ['Stars twinkle']), ('Moon', ['Moon']), ('Moon glow', ['Moon glow']), ('All four', ['Stars', 'Moon']))
MORE = ('Star count', 'DPAD_RIGHT', 16)                                          # from 80 to 240, ten a press
CASES = {'sky': [(f'{label} off', [(f, 'DPAD_LEFT', 1) for f in fields]) for label, fields in OFF],
         'stars': [('240 stars', [MORE]), ('240 large stars', [MORE, ('Star size', 'DPAD_RIGHT', 1)]), ('Sparkle', [('Twinkle style', 'DPAD_RIGHT', 2)]),
                   ('No stars', [('Star count', 'DPAD_LEFT', 8)]), ('Snow and moving camera', [('Snowfall', 'DPAD_RIGHT', 1), ('Camera motion', 'DPAD_RIGHT', 3)])],
         'candles': [('Candles Off', [('Candles', 'DPAD_LEFT', 1)]), ('Candles Night', [('Candles', 'DPAD_RIGHT', 1)]), ('Window lights off', [('Window lights', 'DPAD_LEFT', 1)]),
                     ('Forest candles off', [('Forest candles', 'DPAD_LEFT', 1)]), ('Every forest tree off', [('Candles on every forest tree', 'DPAD_LEFT', 1)]),
                     ('Flicker off', [('Flicker', 'DPAD_LEFT', 1)])],
         'detail': [('Building detail off', [('Building detail', 'DPAD_LEFT', 1)])],
         'night': [('Night', [('Time of day', 'DPAD_RIGHT', 3)])]}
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
        for name in route(changes):
            keys.append({'at': round(at, 3), 'key': name, 'action': 'hold', 'ms': PRESS})
            at += STEP
        keys.append({'at': round(at, 3), 'key': 'BACK', 'action': 'hold', 'ms': PRESS})
        at += SETTLE

    def measure(label):
        nonlocal at
        windows.append((label, round(at, 3), round(at + window, 3)))
        at += window

    if which not in ('detail', 'night'):                      # those sets are about the defaults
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
