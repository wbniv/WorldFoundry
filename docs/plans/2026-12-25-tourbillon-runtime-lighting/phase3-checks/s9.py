"""Step 9: the open form, desktop. In the linux-test container: python3 s9.py. BEFORE = a folder with the engine of Phase 2.

solid   depth 0 and opacity 100 against the earlier engine's form, driven by the same buttons over the same level
depth   where the rings cover the form at half depth, and that they never cover the focused row or its help
others  other levels' forms against the earlier engine, and that they still pause their level
live    the clock turns behind the open form, a changed lamp shows at once, and closing keeps it
"""
import concurrent.futures as cf, os, subprocess, sys
from pathlib import Path
import numpy as np
from PIL import Image
from form import end, frames, out, root, session, settled, shot
BEFORE = os.environ.get('BEFORE', '/src/build-docker/before2')
A, UP, DOWN, RIGHT, LEFT = 1, 1 << 11, 1 << 12, 1 << 13, 1 << 14
BIG = ('--vram-width=8192', '--vram-height=4096', '--vram-slot-width=2048', '--vram-slot-height=2048', '--vram-perm-width=4096', '--vram-perm-height=2048')
load = lambda name: np.asarray(Image.open(out / f'{name}.png').convert('RGB')).astype(int)
STAMP, DAY = '10:08:27.0', ['Time of day=2', 'Lighting=1']


def press(c, bits, n=2):
    # One frame: the form repeats a held key by the real clock, and two frames of a busy machine can be long enough.
    c.inject_input('joystick1_raw', bits, duration_frames=1); frames(c, n)


def solid(which):
    # Eleven presses: rows, the list of a menu row, the sections, a slider in its changing state.
    p, c = session(f'solid-{which}', STAMP, DAY + ['Form depth=0', 'Form opacity=100'], engine=f'{BEFORE}/wf_game' if which != 'new' else '', extra=())
    try:
        frames(c, 10)
        c.inject_input('joystick1_raw', A, duration_frames=60); frames(c, 14)
        shot(c, f'solid-{which}-0')
        for n, bits in enumerate((DOWN, A, DOWN, A, LEFT, DOWN, DOWN, DOWN, RIGHT, DOWN, RIGHT), 1):
            press(c, bits); shot(c, f'solid-{which}-{n}')
    finally:
        end(p, c)


def depth(value, opacity):
    p, c = session(f'depth-{value}-{opacity}', STAMP, DAY + [f'Form depth={value}', f'Form opacity={opacity}'])
    try:
        frames(c, 10); settled(c, f'depth-{value}-{opacity}')
        if opacity == 70:
            for n in range(1, 6):
                press(c, DOWN); settled(c, f'depth-{value}-{opacity}-row{n}')
    finally:
        end(p, c)


def others(which, level):
    p, c = session(f'{level}-{which}', STAMP, [], engine=f'{BEFORE}/wf_game' if which != 'new' else '', level=f'/src/build-docker/before/{level}-standalone.iff', extra=BIG)
    try:
        frames(c, 10)
        times = lambda: [m['value'] for m in list(c._inbox) if m.get('op') == 'mailbox' and m.get('mailbox') == 1906]
        for actor in range(2, 9):
            c.watch(actor, 1906)
        frames(c, 4); running = times()
        c.inject_input('joystick1_raw', A, duration_frames=60); frames(c, 16)
        shot(c, f'{level}-{which}-0'); start = len(times()); at = max(times())
        for n, bits in enumerate((DOWN, A, DOWN, LEFT), 1):
            press(c, bits); shot(c, f'{level}-{which}-{n}')
        frames(c, 20)
        print(f'{level} {which} clock {running[0]:.2f} to {running[-1]:.2f} before, {max(times()) - at:.2f} more behind the open form')
        assert running[-1] > running[0] and max(times()) == at, 'the level did not pause'
    finally:
        end(p, c)


def live(_):
    p, c = session('live-turning', '10:08:27.0', DAY, speed='')
    try:
        frames(c, 10); shot(c, 'live-0'); frames(c, 6); shot(c, 'live-1')
    finally:
        end(p, c)
    p, c = session('live-lamp', STAMP, DAY)
    try:
        frames(c, 10); settled(c, 'lamp-0'); press(c, DOWN); settled(c, 'lamp-1')
        press(c, A)
        for _ in range(8):
            press(c, RIGHT)
        settled(c, 'lamp-2')
    finally:
        end(p, c)
    # From three lamps back to As now, in the open form's list: the spare lamps go out.
    for name, scene in (('asnow-back', 3), ('asnow-fresh', 0)):
        p, c = session(f'live-{name}', STAMP, ['Time of day=2', f'Lighting={scene}'])
        try:
            frames(c, 10); settled(c, f'{name}-0')
            if scene:
                press(c, A)
                for _ in range(scene):
                    press(c, UP)
                press(c, A)
            settled(c, name)
        finally:
            end(p, c)


if __name__ == '__main__':
    parts = {'solid': [(solid, w) for w in ('old', 'rep', 'new')], 'live': [(live, 0)], 'others': [(others, w, l) for l in ('baseline', 'faery_garden') for w in ('old', 'new')],
             'depth': [(depth, *v) for v in ((0, 70), (50, 70), (50, 100), (100, 70), (100, 100), (0, 100))]}
    wanted = sys.argv[1:] or list(parts)
    if len(sys.argv) == 3 and sys.argv[1] == 'one':
        f, *args = eval(sys.argv[2]); globals()[f](*args); sys.exit()
    jobs = [(f.__name__, *a) for name in wanted for f, *a in parts[name]]
    with cf.ThreadPoolExecutor(5) as pool:
        for r in pool.map(lambda j: subprocess.run(['xvfb-run', '-a', sys.executable, __file__, 'one', repr(j)], capture_output=True, text=True), jobs):
            assert r.returncode == 0, r.stderr[-2000:]
            print(r.stdout, end='')
    bad = []
    def check(ok, text):
        print('ok  ' if ok else 'FAIL', text); ok or bad.append(text)
    count = lambda a, b: int((np.abs(load(a) - load(b)).max(-1) > 0).sum())
    if 'solid' in wanted:
        for n in range(12):
            check(count(f'solid-old-{n}', f'solid-new-{n}') == 0 == count(f'solid-old-{n}', f'solid-rep-{n}'),
                  f'solid, press {n}: {count(f"solid-old-{n}", f"solid-new-{n}")} pixels differ from the earlier form')
        different = len({load(f'solid-new-{n}').tobytes() for n in range(12)})
        check(different >= 7, f'the presses move the form: {different} different pictures')
    if 'others' in wanted:
        for level in ('baseline', 'faery_garden'):
            for n in range(5):
                check(count(f'{level}-old-{n}', f'{level}-new-{n}') == 0, f'{level}, press {n}: {count(f"{level}-old-{n}", f"{level}-new-{n}")} pixels differ from the earlier form')
            check(count(f'{level}-new-0', f'{level}-new-1') > 0, f'{level}: the form is open')
    if 'depth' in wanted:
        front, half, back = (load(f'depth-{d}-70') for d in (0, 50, 100))
        covered = np.abs(front - half).max(-1) > 8; more = np.abs(front - back).max(-1) > 8
        check(covered.sum() > 20000, f'at half depth the clock stands in front of {covered.sum()} pixels of the form')
        check(more.sum() > covered.sum(), f'at full depth, of {more.sum()}')
        for n in range(6):
            suffix = f'-row{n}' if n else ''
            a, b = load(f'depth-0-70{suffix}'), load(f'depth-50-70{suffix}')
            # The focused row is the solid green of the form's focus; find its rows in the picture with nothing in front.
            row = (np.abs(a[:, 400:1120] - (73, 123, 81)).max(-1) < 3).sum(-1) > 200
            check(row.sum() >= 30 and np.array_equal(a[row, 400:1120], b[row, 400:1120]), f'focused row {n + 1}: {row.sum()} lines of it, none covered at half depth')
            words = np.abs(a[522:548, 395:1000] - (182, 199, 186)).max(-1) < 3
            check(words.sum() > 100 and np.array_equal(a[522:548, 395:1000][words], b[522:548, 395:1000][words]), f'its help: {words.sum()} pixels of words, none covered')
    if 'live' in wanted:
        moved = (np.abs(load('live-0') - load('live-1')).max(-1) > 8).sum()
        check(moved > 5000, f'the clock turns behind the open form: {moved} pixels change')
        lamp = np.abs(load('lamp-1') - load('lamp-2')).max(-1) > 2; lamp[72:620, 120:1160] = False
        check(count('asnow-back', 'asnow-fresh') == 0 < count('asnow-back-0', 'asnow-back'), f'back to As now in the form: {count("asnow-back", "asnow-fresh")} pixels differ from never having left it')
        check(lamp.sum() > 3000, f'the lamp turned from the form: {lamp.sum()} pixels change outside the panel')
    print('PASS' if not bad else f'FAIL: {len(bad)}'); sys.exit(bool(bad))
