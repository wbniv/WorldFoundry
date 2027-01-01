"""Desktop engine captures of Marigold Plaza's grey-box (Phase 1 gate), with the engine's camera checked against timeline.py.

Each shot starts the engine with the wall clock frozen (WF_WALL_CLOCK=...THH:MM:SS@0), sets the desktop overrides
through the debug bridge (layout.VIEW_MAILBOX, layout.BACKDROP_MAILBOX), waits until the Camera actor's position
equals timeline.frame's for that clock and overrides, then takes the screenshot. Shots:

    performance, market-street, oblique, hillside   the plan's four grey-box review views (layout.REVIEW)
    still                                           Still (the front view)
    journey-<stop>                                  the Journey itself, frozen where it passes a plan stop
    backdrop-<trial>-<view>                         the Phase 1 backdrop trial (ridge, slope) in the held and oblique views

Then it measures the dial's height in the held view (the dial face is prelit in an exact colour, materials.EXACT),
and writes compare-<view>.png sheets, the plan's scene3d grey-box PNG beside the engine capture, and summary.json.
Run in the linux-test container under Xvfb with the container-built engine (see README.md):

    scripts/in-linux-container.sh xvfb-run -a -s "-screen 0 1280x720x24" \\
        python3 wflevels/mexican_cuckoo_village/capture.py OUT [SHOT ...]
"""
import argparse
import json
import math
import os
from pathlib import Path
import subprocess
import sys

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT / 'tests'), str(HERE)]
from debug_bridge_client import BridgeClient  # noqa: E402
import layout as L  # noqa: E402
import marigold_materials as M  # noqa: E402
import timeline as tl  # noqa: E402

AXES = {'x': 3009, 'y': 3010, 'z': 3011}
TIME = 1906
REVIEW = list(L.REVIEW)                       # performance, market-street, oblique, hillside
WIDTH, HEIGHT = 1280, 720


def shots():
    out = {key: {'view': 2 + k} for k, key in enumerate(REVIEW)}
    out['still'] = {'view': 1}
    for stop in ('market street', 'lookout'):
        k = L.JOURNEY_NAMES.index(stop)
        t = tl.keyframe_time(k, 0)                 # first lap after the hour's hold
        out['journey-' + stop.replace(' ', '-')] = {'view': 0, 'clock': (10, int(t // 60), t % 60)}
    for b, trial in enumerate(L.BACKDROPS):
        if trial != 'none':
            for view in ('performance', 'oblique'):
                out[f'backdrop-{trial}-{view}'] = {'view': 2 + REVIEW.index(view), 'backdrop': b}
    return out


def run(engine, name, spec, out, port, indices):
    hour, minute, second = spec.get('clock', (10, 5, 0.0))     # 10:05:00: between shows, no hold
    view, backdrop = spec['view'], spec.get('backdrop', 0)
    want, _ = tl.frame(hour, minute, second, view=view, backdrop=backdrop)
    path = out / f'{name}.png'
    stamp = f'{hour:02}:{minute:02}:{second:06.3f}'
    env = dict(os.environ, WF_WALL_CLOCK=f'2026-12-12T{stamp}@0', WF_REST_PORT='0')
    cmd = [str(engine), '-L' + str(ROOT / f'wflevels/{L.LEVEL}-standalone.iff'), '-rate20', f'-width={WIDTH}',
           f'-height={HEIGHT}', '--no-fps', '--vram-width=4096', '--vram-height=2048', '--vram-slot-width=1024',
           '--vram-slot-height=1024', '--vram-perm-width=1024', '--vram-perm-height=1024',
           '--debug-bind', '127.0.0.1', '--debug-port', str(port)]
    cam = indices['Camera']
    with path.with_suffix('.log').open('w') as log:
        proc = subprocess.Popen(cmd, cwd=ROOT / 'wfsource/source/game', env=env, stdout=log, stderr=subprocess.STDOUT)
        try:
            client = BridgeClient(port=port, timeout=45)
            try:
                client.set_mailbox(L.VIEW_MAILBOX, view)
                client.set_mailbox(L.BACKDROP_MAILBOX, backdrop)
                watches = [(cam, AXES[a]) for a in 'xyz'] + [(indices['Player'], TIME)]
                for idx, mbx in watches:
                    client.watch(idx, mbx)

                def error():
                    v = client.mailbox_values
                    if not all(w in v for w in watches):
                        return math.inf
                    return max(abs(v[cam, AXES[a]] - want['Camera', a]) for a in 'xyz')

                if not client.wait_for(lambda _: client.mailbox_values.get((indices['Player'], TIME), 0) > .5
                                       and error() < 0.01, timeout=40):
                    raise RuntimeError(f'{name}: the engine camera never matched timeline.py (worst {error():.3f} m); '
                                       f'see {path.with_suffix(".log")}')
                for target in (out / '_settle.png', path):       # one drawn frame at the pose, then the shot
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
    (out / '_settle.png').unlink(missing_ok=True)
    extrema = Image.open(path).convert('RGB').getextrema()
    if max(high - low for low, high in extrema) < 30:
        raise RuntimeError(f'{name}: no visible scene: {extrema}')
    print(f'{path}  camera vs timeline.py: {worst * 1000:.1f} mm', flush=True)
    return {'png': path.name, 'clock': stamp, 'view': view, 'backdrop': L.BACKDROPS[backdrop],
            'camera_error_mm': round(worst * 1000, 2)}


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


def main():
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    parser.add_argument('out', type=Path)
    parser.add_argument('shots', nargs='*', help='shot names (default: all)')
    parser.add_argument('--engine', type=Path, default=Path('/build/wf-game/src/engine/wf_game'))
    parser.add_argument('--port', type=int, default=17960)
    args = parser.parse_args()
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=True)
    indices = json.loads((HERE / 'actor-map.json').read_text())['indices']
    table = shots()
    names = args.shots or list(table)
    summary_path = out / 'summary.json'
    summary = json.loads(summary_path.read_text()) if summary_path.exists() else {}
    for i, name in enumerate(names):
        summary.setdefault('shots', {})[name] = run(args.engine, name, table[name], out, args.port + i, indices)
        summary_path.write_text(json.dumps(summary, indent=1) + '\n')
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
    summary_path.write_text(json.dumps(summary, indent=1) + '\n')


if __name__ == '__main__':
    main()
