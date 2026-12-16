#!/usr/bin/env python3
"""Capture one desktop frame of every level that has a Color matte, and compare two such sets.

Mesh mattes plan, Verification 2 (docs/plans/2026-12-16-mesh-mattes.md). Runs inside the
linux-test container (scripts/in-linux-container.sh), repo at /src.

  capture_backgrounds.py capture ENGINE OUTDIR [--frame N] [--clock HH:MM:SS]
      ENGINE must be built with WF_DESIGNER_CHEATS (the GL --capture-frame). Runs ENGINE on each wflevels/<level>-standalone.iff under xvfb-run, with the wall clock
      frozen, and writes OUTDIR/<level>.png from --capture-frame (engine frame N). Waits for the
      engine's own "capture frame" line, then stops it; a level that never prints it fails.
  capture_backgrounds.py compare BEFORE AFTER [--md FILE]
      For each level: the pixels that differ, how many of them changed from black to the level's
      Background Color (expected), and how many changed some other way (unexpected).

Levels are found from generate.py files that declare a Color matte; the colour is read there too.
"""
import argparse, os, queue, re, subprocess, sys, threading, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
VRAM = ['--vram-slot-width=2048', '--vram-slot-height=1024', '--vram-perm-width=4096',
        '--vram-perm-height=2048', '--vram-width=8192', '--vram-height=4096']


def levels():
    """[(level, (r, g, b))] for each level whose generate.py declares a Color matte and is built."""
    out = []
    for gen in sorted((ROOT / 'wflevels').glob('*/generate.py')):
        m = re.search(r"'Matte Type':\s*'Color',\s*'Background Color':\s*(0x[0-9a-fA-F]+|\d+)", gen.read_text())
        name = gen.parent.name
        if m and (ROOT / 'wflevels' / f'{name}-standalone.iff').exists():
            v = int(m.group(1), 0)
            out.append((name, (v >> 16 & 255, v >> 8 & 255, v & 255)))
    return out


def capture_one(engine, level, png, frame, clock, timeout, extra=()):
    """Run ENGINE on LEVEL until it writes frame FRAME to PNG; True when the engine says it was written."""
    png.unlink(missing_ok=True)
    cmd = ['xvfb-run', '-a', '-s', '-screen 0 1280x720x24', str(engine),
           '-L' + str(level), '-width=640', '-height=360', f'--capture-frame={frame}={png}'] + VRAM + list(extra)
    env = dict(os.environ, WF_WALL_CLOCK=f'{clock}@0', WF_REST_PORT='0')
    log = png.with_suffix('.log').open('w')
    proc = subprocess.Popen(cmd, cwd=ROOT / 'wfsource/source/game', env=env, stdout=subprocess.PIPE,
                            stderr=log, text=True)
    lines = queue.Queue()
    threading.Thread(target=lambda: [lines.put(l) for l in proc.stdout] + [lines.put(None)], daemon=True).start()
    deadline, ok = time.monotonic() + timeout, False
    while True:                                    # the engine's own line says the PNG is written
        try:
            line = lines.get(timeout=max(0.0, deadline - time.monotonic()))
        except queue.Empty:                        # failure guard only: no capture line in time
            break
        if line is None:                           # the engine exited first
            break
        log.write(line)
        if 'capture frame' in line:
            ok = 'written' in line
            break
    proc.terminate()
    try:
        proc.wait(timeout=15)
    except subprocess.TimeoutExpired:
        proc.kill()
    log.close()
    return ok


def capture(engine, outdir, frame, clock, timeout):
    outdir.mkdir(parents=True, exist_ok=True)
    failed = []
    for name, _ in levels():
        png = outdir / f'{name}.png'
        ok = capture_one(engine, ROOT / 'wflevels' / f'{name}-standalone.iff', png, frame, clock, timeout)
        print(f'{name}: {"ok" if ok else "FAILED (see " + str(png.with_suffix(".log")) + ")"}', flush=True)
        if not ok:
            failed.append(name)
    return failed


def baseline_sky(engine, outdir, frame, timeout):
    """Verification 9: Baseline at 06:00, 12:00, 18:00 and 00:00 with Time of day Local, and at 12:00 with each override."""
    outdir.mkdir(parents=True, exist_ok=True)
    runs = [(f'local-{c[:2]}', c, None) for c in ('06:00:00', '12:00:00', '18:00:00', '00:00:00')]
    runs += [(f'{name.lower()}-12', '12:00:00', i) for i, name in enumerate(('Local', 'Dawn', 'Day', 'Dusk', 'Night')) if i]
    failed = []
    for name, clock, choice in runs:
        png = outdir / f'baseline-{name}.png'
        extra = [] if choice is None else [f'--property=BaselineSettings.Time of day={choice}']
        ok = capture_one(engine, ROOT / 'wflevels/baseline-standalone.iff', png, frame, clock, timeout, extra)
        print(f'{png.name}: {"ok" if ok else "FAILED"}', flush=True)
        if not ok:
            failed.append(png.name)
    return failed


def pairs(before_engine, before_dir, after_engine, outdir, names, clocks, frame, timeout):
    """Each level in NAMES at each clock: BEFORE_ENGINE on BEFORE_DIR/<name>-before-standalone.iff, and AFTER_ENGINE on the
    tree's level, written as <name>-<HH>-before.png and <name>-<HH>-after.png (verification 6's side by side)."""
    outdir.mkdir(parents=True, exist_ok=True)
    failed = []
    for name in names:
        for clock in clocks:
            for side, engine, level in (('before', before_engine, before_dir / f'{name}-before-standalone.iff'),
                                        ('after', after_engine, ROOT / 'wflevels' / f'{name}-standalone.iff')):
                png = outdir / f'{name}-{clock[:2]}-{side}.png'
                ok = capture_one(engine, level, png, frame, clock, timeout)
                print(f'{png.name}: {"ok" if ok else "FAILED"}', flush=True)
                if not ok:
                    failed.append(png.name)
    return failed


def compare(before, after, md):
    from PIL import Image
    rows, bad = [], 0
    for name, colour in levels():
        a, b = before / f'{name}.png', after / f'{name}.png'
        if not (a.exists() and b.exists()):
            rows.append((name, colour, None)); bad += 1; continue
        pa, pb = Image.open(a).convert('RGB'), Image.open(b).convert('RGB')
        da, db = pa.getdata(), pb.getdata()
        diff = expected = 0
        for x, y in zip(da, db):
            if x != y:
                diff += 1
                if x == (0, 0, 0) and y == colour:
                    expected += 1
        shows = sum(1 for y in db if y == colour)
        rows.append((name, colour, (len(da), diff, expected, diff - expected, shows)))
        if diff - expected:
            bad += 1
    lines = ['| Level | Background Color | pixels changed | black → colour | other changes | colour on screen after |',
             '|---|---|---:|---:|---:|---:|']
    for name, c, r in rows:
        hexc = '#%02X%02X%02X' % c
        if r is None:
            lines.append(f'| {name} | {hexc} | missing | | | |')
        else:
            n, diff, exp, other, shows = r
            lines.append(f'| {name} | {hexc} | {diff} | {exp} | {other} | {100 * shows / n:.1f} % |')
    text = '\n'.join(lines)
    print(text)
    if md:
        Path(md).write_text(text + '\n')
    return bad


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    c = sub.add_parser('capture')
    c.add_argument('engine', type=Path)
    c.add_argument('outdir', type=Path)
    c.add_argument('--frame', type=int, default=120)
    c.add_argument('--clock', default='12:00:00')
    c.add_argument('--timeout', type=float, default=240)
    d = sub.add_parser('compare')
    d.add_argument('before', type=Path)
    d.add_argument('after', type=Path)
    d.add_argument('--md')
    q = sub.add_parser('pairs', help="the sky levels before and after, side by side (verification 6)")
    q.add_argument('before_engine', type=Path)
    q.add_argument('before_dir', type=Path, help='holds <name>-before-standalone.iff')
    q.add_argument('after_engine', type=Path)
    q.add_argument('outdir', type=Path)
    q.add_argument('--levels', default='monastery_village,iceland_cuckoo_village,dutch_cuckoo_village,lantern_bridge')
    q.add_argument('--clocks', default='12:00:00,18:40:00')
    q.add_argument('--frame', type=int, default=240)
    q.add_argument('--timeout', type=float, default=240)
    b = sub.add_parser('baseline', help='the Baseline sky at four clock times and each Time of day (verification 9)')
    b.add_argument('engine', type=Path)
    b.add_argument('outdir', type=Path)
    b.add_argument('--frame', type=int, default=120)
    b.add_argument('--timeout', type=float, default=240)
    a = ap.parse_args()
    if a.cmd == 'baseline':
        sys.exit(1 if baseline_sky(a.engine.resolve(), a.outdir.resolve(), a.frame, a.timeout) else 0)
    if a.cmd == 'pairs':
        sys.exit(1 if pairs(a.before_engine.resolve(), a.before_dir.resolve(), a.after_engine.resolve(), a.outdir.resolve(),
                            a.levels.split(','), a.clocks.split(','), a.frame, a.timeout) else 0)
    if a.cmd == 'capture':
        sys.exit(1 if capture(a.engine.resolve(), a.outdir.resolve(), a.frame, a.clock, a.timeout) else 0)
    sys.exit(1 if compare(a.before, a.after, a.md) else 0)


if __name__ == '__main__':
    main()
