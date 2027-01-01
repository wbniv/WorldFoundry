"""Desktop engine captures of Marigold Plaza, with the engine's camera and clock checked against timeline.py.

Each shot starts the engine with the wall clock frozen (WF_WALL_CLOCK=...THH:MM:SS@0), sets the desktop overrides
through the debug bridge (layout.VIEW_MAILBOX, layout.BACKDROP_MAILBOX), waits until the Camera actor's position
and every part of the clock equal timeline.frame's for that time and overrides, then takes the screenshot. Shots:

    performance, market-street, oblique, hillside   the plan's four grey-box review views (layout.REVIEW)
    still                                           Still (the front view)
    journey-<stop>                                  the Journey itself, frozen where it passes a plan stop
    backdrop-<trial>-<view>                         the Phase 1 backdrop trial (ridge, slope) in the held and oblique views
    one-*, twelve-*                                 a one-call and a twelve-call hour (Phase 2), at 1920 x 1080
    hour-*, solo-*                                  the promenade and the three solos (Phase 3), at 1920 x 1080
    dial-*                                          the dial by both halves of the day, in both numeral styles

Then it measures the dial's height in the held view (the dial face is prelit in an exact colour, materials.EXACT),
and writes compare-<view>.png sheets, the plan's scene3d grey-box PNG beside the engine capture, and summary.json.
Run in the linux-test container under Xvfb with the container-built engine (see README.md):

    scripts/in-linux-container.sh xvfb-run -a -s "-screen 0 1920x1080x24" \\
        python3 wflevels/mexican_cuckoo_village/capture.py OUT [SHOT ...]
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import math
import os
from pathlib import Path
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT / 'tests'), str(HERE)]
from debug_bridge_client import BridgeClient  # noqa: E402
import layout as L  # noqa: E402
import marigold_materials as M  # noqa: E402
import timeline as tl  # noqa: E402

AXES = {'x': 3009, 'y': 3010, 'z': 3011, 'a': 3012, 'b': 3013, 'c': 3014}
TIME = 1906
REVIEW = list(L.REVIEW)                       # performance, market-street, oblique, hillside
WIDTH, HEIGHT = 1280, 720
CLOSE = (1920, 1080)                          # the clock's shots, at the TV's size
# the hour: (name, second, what it shows). One o'clock calls once; noon twelve times.
HOURS = {'one': (1, [(0.25, 'the doors open'), (1.4, 'the only call'), (2.05, 'after the call'), (2.7, 'going in'), (4.1, 'the doors close'), (6.0, 'shut')]),
         'twelve': (12, [(0.25, 'the doors open'), (1.4, 'call 1'), (9.8, 'call 7'), (16.8, 'call 12'), (18.1, 'going in'), (21.0, 'shut')])}
SHOW = {'hour': [(2.0, 'out of the arches'), (4.3, 'the lap begins'), (7.2, ''), (9.2, 'she turns'), (12.6, ''), (16.0, ''), (19.0, 'a last turn'), (21.4, 'straight back')],
        'solo': [(15, 5.1, 'guitarist'), (30, 6.3, 'violinist'), (45, 5.2, 'trumpeter'), (45, 11.9, 'stepping back')]}
DIALS = [('10:08', 0), ('22:08', 0), ('10:08', 1), ('22:08', 1)]


def shots():
    out = {key: {'view': 2 + k} for k, key in enumerate(REVIEW)}
    out['still'] = {'view': 1}
    for stop in ('market street', 'lookout', 'fountain corner'):
        k = L.JOURNEY_NAMES.index(stop)
        t = tl.keyframe_time(k, 0)                 # first lap after the hour's hold
        out['journey-' + stop.replace(' ', '-')] = {'view': 0, 'clock': (10, int(t // 60), t % 60)}
    for b, trial in enumerate(L.BACKDROPS):
        if trial != 'none':
            for view in ('performance', 'oblique'):
                out[f'backdrop-{trial}-{view}'] = {'view': 2 + REVIEW.index(view), 'backdrop': b}
    for name, (hour, moments) in HOURS.items():
        for k, (second, _) in enumerate(moments):
            out[f'{name}-{k}'] = {'view': 1, 'clock': (hour, 0, second), 'size': CLOSE}
    for k, (second, _) in enumerate(SHOW['hour']):
        out[f'hour-{k}'] = {'view': 1, 'clock': (10, 0, second), 'size': CLOSE}
    for k, (minute, second, _) in enumerate(SHOW['solo']):
        out[f'solo-{k}'] = {'view': 1, 'clock': (10, minute, second), 'size': CLOSE}
    for stamp, numerals in DIALS:
        hour, minute = map(int, stamp.split(':'))
        out[f'dial-{hour}{minute:02}-{tl.CK.NUMERALS[numerals]}'] = {'view': 1, 'clock': (hour, minute, 0.0), 'size': CLOSE, 'numerals': numerals}
    return out


def run(engine, name, spec, out, port, indices):
    hour, minute, second = spec.get('clock', (10, 5, 0.0))     # 10:05:00: between shows, no hold
    view, backdrop, numerals = spec['view'], spec.get('backdrop', 0), spec.get('numerals', 0)
    width, height = spec.get('size', (WIDTH, HEIGHT))
    want, _ = tl.frame(hour, minute, second, view=view, backdrop=backdrop, numerals=numerals)
    path = out / f'{name}.png'
    stamp = f'{hour:02}:{minute:02}:{second:06.3f}'
    env = dict(os.environ, WF_WALL_CLOCK=f'2026-12-12T{stamp}@0', WF_REST_PORT='0')
    cmd = [str(engine), '-L' + str(ROOT / f'wflevels/{L.LEVEL}-standalone.iff'), '-rate20', f'-width={width}',
           f'-height={height}', '--no-fps', '--vram-width=4096', '--vram-height=2048', '--vram-slot-width=1024',
           '--vram-slot-height=1024', '--vram-perm-width=1024', '--vram-perm-height=1024',
           '--debug-bind', '127.0.0.1', '--debug-port', str(port)]
    poses = {(indices[a], AXES[axis]): v for (a, axis), v in want.items() if a not in ('cs_main', 'LookAt')}
    with path.with_suffix('.log').open('w') as log:
        proc = subprocess.Popen(cmd, cwd=ROOT / 'wfsource/source/game', env=env, stdout=log, stderr=subprocess.STDOUT)
        try:
            client = BridgeClient(port=port, timeout=45)
            try:
                client.set_mailbox(L.VIEW_MAILBOX, view)
                client.set_mailbox(L.BACKDROP_MAILBOX, backdrop)
                client.set_mailbox(L.NUMERALS_MAILBOX, numerals)
                watches = [*poses] + [(indices['Player'], TIME)]
                for idx, mbx in watches:
                    client.watch(idx, mbx)

                def error():
                    v = client.mailbox_values
                    if not all(w in v for w in watches):
                        return math.inf
                    return max(abs(v[k] - value) if k[1] < AXES['a'] else abs((v[k] - value + .5) % 1 - .5)
                               for k, value in poses.items())          # metres, or revolutions for a turn

                if not client.wait_for(lambda _: client.mailbox_values.get((indices['Player'], TIME), 0) > .5
                                       and error() < 0.01, timeout=40):
                    raise RuntimeError(f'{name}: the engine never matched timeline.py (worst {error():.3f}); '
                                       f'see {path.with_suffix(".log")}')
                settle = out / f'_settle-{name}.png'
                for target in (settle, path):       # one drawn frame at the pose, then the shot
                    client.send({'op': 'screenshot', 'filename': str(target)})
                    if not client.wait_for(lambda m: m.get('op') in ('screenshot_done', 'error'), timeout=30):
                        raise RuntimeError(f'{name}: capture timed out')
                worst = error()
            finally:
                client.close()
        finally:
            if proc.poll() is None:
                proc.terminate()
            proc.wait(timeout=15)
    settle.unlink(missing_ok=True)
    extrema = Image.open(path).convert('RGB').getextrema()
    if max(high - low for low, high in extrema) < 30:
        raise RuntimeError(f'{name}: no visible scene: {extrema}')
    print(f'{path}  engine vs timeline.py: {worst * 1000:.1f} mm or thousandths of a turn', flush=True)
    return {'png': path.name, 'clock': stamp, 'view': view, 'backdrop': L.BACKDROPS[backdrop],
            'numerals': tl.CK.NUMERALS[numerals], 'error_mm_or_mrev': round(worst * 1000, 2)}


def project(eye, look, point):
    """Pixel (x, y) of point in a WIDTH x HEIGHT frame at the engine's vertical field of view."""
    f = [b - a for a, b in zip(eye, look)]
    fl = math.sqrt(sum(c * c for c in f))
    f = [c / fl for c in f]
    r = [f[1], -f[0], 0.0]
    rl = math.hypot(r[0], r[1])
    r = [c / rl for c in r]
    up = [r[1] * f[2] - r[2] * f[1], r[2] * f[0] - r[0] * f[2], r[0] * f[1] - r[1] * f[0]]
    d = [b - a for a, b in zip(eye, point)]
    depth = sum(a * b for a, b in zip(d, f))
    focal = HEIGHT / 2 / math.tan(math.radians(L.FOV_V / 2))
    return (WIDTH / 2 + focal * sum(a * b for a, b in zip(d, r)) / depth,
            HEIGHT / 2 - focal * sum(a * b for a, b in zip(d, up)) / depth)


def dial_height(path, pose, tolerance=10):
    """The dial face's height in the frame: the bounding box of pixels within tolerance of the dial's exact colour,
    inside a window round where the dial projects (twice its radius each way)."""
    C = L.D.CLOCK
    im = Image.open(path).convert('RGB')
    cx, cy = project(pose[:3], pose[3:], (C['x'], C['face_y'], C['dial_z']))
    _, top = project(pose[:3], pose[3:], (C['x'], C['face_y'], C['dial_z'] + C['dial_r']))
    reach = 2 * (cy - top)
    key = M.COLORS['dial']
    rows, cols = [], []
    px = im.load()
    for y in range(max(0, int(cy - reach)), min(HEIGHT, int(cy + reach))):
        for x in range(max(0, int(cx - reach)), min(WIDTH, int(cx + reach))):
            if all(abs(a - b) <= tolerance for a, b in zip(px[x, y], key)):
                rows.append(y)
                cols.append(x)
    assert rows, f'no dial-coloured pixels round ({cx:.0f}, {cy:.0f}) in {path}'
    h = max(rows) - min(rows) + 1
    return {'pixels': len(rows), 'height_px': h, 'width_px': max(cols) - min(cols) + 1, 'frame_px': HEIGHT,
            'fraction': round(h / HEIGHT, 4), 'expected_fraction': round(L.dial_fraction(), 4),
            'projected_centre': (round(cx), round(cy))}


def compare(out, key):
    """The plan's scene3d grey-box PNG beside the engine capture, at the same height."""
    plan = Image.open(L.PLAN / f'greybox-{key}.png').convert('RGB')
    eng = Image.open(out / f'{key}.png').convert('RGB')
    h = 540
    plan = plan.resize((round(plan.width * h / plan.height), h), Image.LANCZOS)
    eng = eng.resize((round(eng.width * h / eng.height), h), Image.LANCZOS)
    sheet = Image.new('RGB', (plan.width + eng.width + 30, h + 40), (250, 250, 248))
    sheet.paste(plan, (10, 30))
    sheet.paste(eng, (plan.width + 20, 30))
    d = ImageDraw.Draw(sheet)
    d.text((10, 8), f'plan grey-box (scene3d.js, every effect at its fullest): greybox-{key}.png', fill=(40, 40, 48))
    d.text((plan.width + 20, 8), f'engine capture, Phase 1 grey-box (no effects yet), desktop Mesa: {key}.png',
           fill=(40, 40, 48))
    sheet.save(out / f'compare-{key}.png')


def backdrop_sheet(out):
    """The Phase 1 backdrop trial for Will: the held and oblique views with none, the ridge and the slope."""
    w, h = 640, 360
    sheet = Image.new('RGB', (3 * w + 40, 2 * h + 70), (250, 250, 248))
    d = ImageDraw.Draw(sheet)
    for col, trial in enumerate(L.BACKDROPS):
        d.text((10 + col * (w + 10), 8), {'none': 'none (the layout of record, the default)', 'ridge': 'ridge (a low far ridge)',
                                          'slope': 'slope (a gentle slope behind the north lanes)'}[trial], fill=(40, 40, 48))
        for row, view in enumerate(('performance', 'oblique')):
            name = view if trial == 'none' else f'backdrop-{trial}-{view}'
            im = Image.open(out / f'{name}.png').convert('RGB').resize((w, h), Image.LANCZOS)
            sheet.paste(im, (10 + col * (w + 10), 30 + row * (h + 10)))
    sheet.save(out / 'backdrop-trial.png')


def clock_sheet(out):
    """The two hours for Will's review: the clock house cut from each 1920 x 1080 capture, a row an hour, then the dials."""
    w, h, top = 620, 620, 34
    font = ImageFont.load_default(size=17)
    rows = [[(f'{name}-{k}', f'{hour:02}:00:{second:05.2f}  {what}') for k, (second, what) in enumerate(moments)]
            for name, (hour, moments) in HOURS.items()]
    for name, row in zip([*HOURS, 'dials'], [*rows, [(f'dial-{t.replace(":", "")}-{tl.CK.NUMERALS[n]}', f'{t}, {tl.CK.NUMERALS[n].title()}') for t, n in DIALS]]):
        cols = 3 if name != 'dials' else 4
        lines = -(-len(row) // cols)
        sheet = Image.new('RGB', (cols * (w + 10) + 10, lines * (h + top + 6) + 6), (250, 250, 248))
        d = ImageDraw.Draw(sheet)
        for i, (shot, text) in enumerate(row):
            im = Image.open(out / f'{shot}.png').convert('RGB')
            x, y = project(L.FRONT[:3], L.FRONT[3:], (0, L.D.CLOCK['face_y'], L.D.CLOCK['dial_z']))
            x, y = x * im.width / WIDTH, y * im.height / HEIGHT
            box = (x - 250, y - 165, x + 250, y + 335) if name != 'dials' else (x - 85, y - 85, x + 85, y + 85)
            at = (10 + i % cols * (w + 10), 6 + i // cols * (h + top + 6))
            d.text((at[0], at[1] + 6), text, fill=(40, 40, 48), font=font)
            sheet.paste(im.crop(tuple(map(round, box))).resize((w, h), Image.LANCZOS), (at[0], at[1] + top))
        sheet.save(out / f'clock-{name}.png')


def show_sheets(out):
    """The promenade and the solos: the square cut from each capture."""
    w, h, top = 900, 450, 30
    font = ImageFont.load_default(size=17)
    hours = [(f'hour-{k}', f'10:00:{s:04.1f}  {what}') for k, (s, what) in enumerate(SHOW['hour'])]
    solos = [(f'solo-{k}', f'10:{m}:{s:04.1f}  {what}') for k, (m, s, what) in enumerate(SHOW['solo'])]
    for name, group in (('hour', hours), ('solos', solos)):
        sheet = Image.new('RGB', (2 * (w + 10) + 10, len(group) // 2 * (h + top + 6) + 6), (250, 250, 248))
        d = ImageDraw.Draw(sheet)
        for i, (shot, text) in enumerate(group):
            at = (10 + i % 2 * (w + 10), 6 + i // 2 * (h + top + 6))
            d.text((at[0], at[1] + 6), text, fill=(40, 40, 48), font=font)
            sheet.paste(Image.open(out / f'{shot}.png').convert('RGB').crop((510, 600, 1410, 1050)), (at[0], at[1] + top))
        sheet.save(out / f'show-{name}.png')


def main():
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    parser.add_argument('out', type=Path)
    parser.add_argument('shots', nargs='*', help='shot names, or starts of names such as one- (default: all)')
    parser.add_argument('--engine', type=Path, default=Path('/build/wf-game/src/engine/wf_game'))
    parser.add_argument('--port', type=int, default=17960)
    parser.add_argument('--jobs', type=int, default=4, help='engines at once (default 4)')
    args = parser.parse_args()
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=True)
    indices = json.loads((HERE / 'actor-map.json').read_text())['indices']
    table = shots()
    names = [n for n in table if not args.shots or any(n == a or a.endswith('-') and n.startswith(a) for a in args.shots)]
    assert names, f'no such shot: {args.shots}'
    summary_path = out / 'summary.json'
    summary = json.loads(summary_path.read_text()) if summary_path.exists() else {}
    with ThreadPoolExecutor(args.jobs) as pool:
        done = pool.map(lambda job: run(args.engine, job[1], table[job[1]], out, args.port + job[0], indices), enumerate(names))
        summary.setdefault('shots', {}).update(zip(names, done))
    if 'performance' in names:
        summary['dial'] = dial_height(out / 'performance.png', L.REVIEW['performance'])
        print(f"dial: {summary['dial']['height_px']} px of {HEIGHT} = {summary['dial']['fraction'] * 100:.1f} % of frame "
              f"height (plan {summary['dial']['expected_fraction'] * 100:.1f} %)")
    if 'still' in names:
        summary['dial_still'] = dial_height(out / 'still.png', L.FRONT)
    for key in REVIEW:
        if key in names:
            compare(out, key)
    if all((out / f'{n}.png').exists() for n in [*table, *REVIEW]):
        backdrop_sheet(out)
    if all((out / f'{n}.png').exists() for n in table if n.startswith((*HOURS, 'dial-'))):
        clock_sheet(out)
    if all((out / f'{n}.png').exists() for n in table if n.startswith(('hour-', 'solo-'))):
        show_sheets(out)
    summary_path.write_text(json.dumps(summary, indent=1) + '\n')


if __name__ == '__main__':
    main()
