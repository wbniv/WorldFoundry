#!/usr/bin/env python3
"""Run the Advent 24 Buildings levels in the desktop engine (inside the Linux container, under xvfb-run).

docs/plans/2026-12-01-advent-24-buildings.md, Phase 0 and Verification 5-6. Each run starts the standalone level
with WF_WALL_CLOCK set, waits on the engine's own mailboxes (never on a fixed delay) and captures frames:

  --capture-set   the dates that matter: 1, 12 and 24 December and 15 November (app), and the Dream on 12 December
                  in its final hold and mid-reveal; checks the director's cells (eligible doors open, card, tree)
  --app           12 December, a scripted remote through the bridge's joystick injection: Select on today's door
                  (fly-in, swing, hold), Select to close, Right to a future door and Select (shake and padlock)
  --looks N       the review level built with ADVENT_LOOKS=all=N (every Level Settings texture checkbox starting at N): the
                  director's cells for the textured actors and their plain twins (layout.LOOKS), the lit windows following the
                  painted-facades checkbox, a wide capture and door 12 open
  --night-sky [NAME ...]  the stars, the moon and the halo (docs/plans/2026-12-13-advent-night-sky.md): the still wide shot in Follow the
                  clock at each time of SKY_TIMES, the lunar phases of SKY_PHASES at 23:00, the moving camera's views (SKY_VIEWS), the
                  Dusk, Day and Night settings, and each sky setting off; all of them, or only the named captures
  --inspect [N ...]  Inspect houses (docs/plans/2026-12-17-advent-inspect-houses.md): walks the remote through every view of every house (or
                  of houses N) on 17 December, checks where the camera asked to be, and captures each
  --probe N       the texture-budget probe level (probe_build.sh N) with N-sized room slots: one capture of the
                  wide shot, to see the N x N test card at full resolution

    scripts/in-linux-container.sh bash -c 'timeout 900 xvfb-run -a -s "-screen 0 1920x1080x24" python3 scripts/check-advent-24-buildings.py --capture-set --app'

Captures go to /build/advent-24/captures (build-docker/advent-24/captures on the host), or --out DIR.
Exit status 0 only when every check passes.
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'tests'), str(ROOT / 'wflevels/advent_24_buildings')]
from debug_bridge_client import BridgeClient  # noqa: E402
import layout as L  # noqa: E402
import timeline as tl  # noqa: E402

ENGINE = os.environ.get('WF_GAME') or '/build/wf-game/src/engine/wf_game'
PORT = 17821
WALL = {'WALL_HOUR': 1922, 'WALL_MINUTE': 1923, 'WALL_SECOND': 1924, 'WALL_DAY': 1925}
LEVELS = {'app': 'advent_24_buildings', 'dream': 'advent_24_buildings_screensaver', 'looks': 'advent_24_buildings_looks'}


class Run:
    def __init__(self, mode: str, clock: str, out: Path, name: str, size: str, extra=()):
        self.out, self.name = out, name
        level = LEVELS.get(mode, mode)
        self.ids = json.loads((ROOT / f'wflevels/{level}/actor-map.json').read_text())['indices']
        self.director = self.ids['Director']
        self.log = (out / f'{name}.log').open('w')
        env = dict(os.environ, WF_REST_PORT='0', WF_WALL_CLOCK=clock)
        w, h = size.split('x')
        # The app's wf_args.txt (scripts/advent-levels.sh): only the room slot; perm and ceiling are engine defaults.
        slot = ['--vram-slot-width=2048', '--vram-slot-height=2048'] if mode in LEVELS else []
        cmd = [ENGINE, '-L' + str(ROOT / f'wflevels/{level}-standalone.iff'), '--debug-port', str(PORT),
               '--debug-bind', '127.0.0.1', f'-width={w}', f'-height={h}', '--no-fps', *slot, *extra]
        self.proc = subprocess.Popen(cmd, env=env, stdout=self.log, stderr=subprocess.STDOUT, cwd=str(ROOT / 'wfsource/source/game'))
        self.c = BridgeClient(port=PORT, timeout=90)
        self.watched = set()

    def value(self, mailbox: int, timeout: float = 60.0) -> float:
        if mailbox not in self.watched:
            self.c.watch(self.director, mailbox)
            self.watched.add(mailbox)
        deadline = time.time() + timeout
        while (self.director, mailbox) not in self.c.mailbox_values:
            if self.proc.poll() is not None:
                raise SystemExit(f'the engine exited ({self.proc.returncode}); see {self.log.name}')
            if time.time() > deadline:
                raise SystemExit(f'no value for mailbox {mailbox}')
            self.c.wait_for(lambda m: m.get('op') == 'mailbox', timeout=1.0)
        return self.c.mailbox_values[(self.director, mailbox)]

    def until(self, mailbox: int, pred, what: str, timeout: float = 60.0) -> float:
        """Wait for a mailbox update that satisfies pred (an engine signal; the deadline only guards a failure)."""
        deadline = time.time() + timeout
        v = self.value(mailbox, timeout)
        while not pred(v):
            if self.proc.poll() is not None:
                raise SystemExit(f'the engine exited ({self.proc.returncode}) waiting for {what}; see {self.log.name}')
            if time.time() > deadline:
                raise SystemExit(f'timed out waiting for {what} (last {v})')
            self.c.wait_for(lambda m: m.get('op') == 'mailbox' and m.get('mailbox') == mailbox, timeout=1.0)
            v = self.c.mailbox_values[(self.director, mailbox)]
        return v

    def wall(self) -> float:
        return self.value(WALL['WALL_HOUR']) * 3600 + self.value(WALL['WALL_MINUTE']) * 60 + self.value(WALL['WALL_SECOND'])

    def wait_wall(self, seconds: float, what: str):
        """Let the level's own clock advance by `seconds` (wall-clock seconds, read from the engine)."""
        start = self.wall()
        self.until(WALL['WALL_SECOND'], lambda _v: self.wall() - start >= seconds or self.wall() < start, what, timeout=seconds + 60)

    def press(self, bits: int):
        # One frame: Select acts only on a press shorter than layout.T_SETTINGS_HOLD and the software renderer takes
        # 0.3 s a frame on a full level, so two frames came close to the long press that opens the settings form.
        self.c.inject_input('joystick1_raw', bits, duration_frames=1)

    def shot(self, tag: str) -> Path:
        path = self.out / f'{self.name}-{tag}.png'
        self.c.send({'op': 'screenshot', 'filename': str(path)})
        msg = self.c.wait_for(lambda m: m.get('op') in ('screenshot_done', 'error') and
                              (m.get('filename') == str(path) or m.get('what') == 'screenshot'), timeout=60)
        if not msg or msg.get('op') != 'screenshot_done':
            raise SystemExit(f'screenshot failed: {msg}')
        print(f'  captured {path}', flush=True)
        return path

    def close(self):
        self.c.close()
        if self.proc.poll() is None:
            self.proc.terminate()
        try:
            self.proc.wait(timeout=30)
        except subprocess.TimeoutExpired:
            self.proc.kill()


def expect(fails, what, got, want):
    ok = got == want
    print(f'  {"ok  " if ok else "FAIL"} {what}: {got} (want {want})')
    if not ok:
        fails.append(what)


def capture_set(args, fails):
    for date, tag in (('2026-12-01', 'dec01'), ('2026-12-12', 'dec12'), ('2026-12-24', 'dec24'), ('2026-11-15', 'nov15')):
        y, m, d = (int(v) for v in date.split('-'))
        n = tl.eligible(tl.day_number(y, m, d))
        r = Run('app', f'{date}T18:00:00', args.out, f'app-{tag}', args.size)
        try:
            r.until(L.C_STARTED, lambda v: v == 1, 'the director to start')
            r.wait_wall(2.0, 'two seconds of drift')
            opened = [int(r.value(L.VIS_SURPRISE0 + k)) for k in range(24)]
            expect(fails, f'{date}: doors shown open', sum(opened), max(0, n - 1))
            expect(fails, f'{date}: closed card', int(r.value(L.VIS_CARD)), 0 if n else 1)
            expect(fails, f'{date}: finale tree', int(r.value(L.VIS_TREE)), 1 if n >= 24 else 0)
            expect(fails, f'{date}: focus on today', int(r.value(L.C_FOCUS)), max(1, n))
            r.shot('wide')
        finally:
            r.close()
    # the Dream on 12 December: the final hold (all twelve open), then the middle of a reveal (door 5, close-up)
    cyc = 12 * L.PACE + L.HOLD_END
    base = 18 * 3600 - (18 * 3600) % cyc + cyc                      # a cycle start after 18:00
    for tag, t, want_open in (('hold', base + 12 * L.PACE + 20, 12), ('reveal5', base + 4 * L.PACE + 8, 5)):
        hh, mm, ss = int(t // 3600), int(t % 3600 // 60), t % 60
        r = Run('dream', f'2026-12-12T{hh:02}:{mm:02}:{ss:06.3f}', args.out, f'dream-{tag}', args.size)
        try:
            r.until(L.C_STARTED, lambda v: v == 1, 'the director to start')
            r.wait_wall(0.5, 'half a second')
            opened = sum(int(r.value(L.VIS_SURPRISE0 + k)) for k in range(24))
            expect(fails, f'dream {tag}: doors shown open', opened, want_open)
            r.shot('frame')
        finally:
            r.close()


def app_run(args, fails):
    # The scripted remote runs at 1280x720: on the software renderer a full level at 1920x1080 takes over 0.3 s a frame, and a
    # press then no longer lands as the short press Select needs (2026-12-03: it passed at 13 000 triangles, failed at 22 000).
    r = Run('app', '2026-12-12T18:00:00', args.out, 'app-keys', '1280x720')
    try:
        r.until(L.C_STARTED, lambda v: v == 1, 'the director to start')
        r.shot('0-launch')
        r.press(L.BTN_A)
        r.until(L.C_PHASE, lambda v: v == L.PH_OPEN, 'the fly-in to end')
        r.wait_wall(L.T_SWING + 1.0, 'the swing')
        expect(fails, 'door 12 surprise visible', int(r.value(L.VIS_SURPRISE0 + 11)), 1)
        r.shot('1-door12-open')
        r.press(L.BTN_A)
        r.until(L.C_PHASE, lambda v: v == L.PH_WIDE, 'the fly-out to end', timeout=30)
        r.wait_wall(0.5, 'settle')
        expect(fails, 'door 12 stays open', int(r.value(L.VIS_SURPRISE0 + 11)), 1)
        r.shot('2-back-wide')
        r.press(L.BTN_RIGHT)
        r.until(L.C_FOCUS, lambda v: v == 13, 'focus to move to 13')
        r.press(L.BTN_A)
        r.until(L.C_PHASE, lambda v: v == L.PH_SHAKE, 'the shake on future door 13')
        expect(fails, 'padlock shown on 13', int(r.value(L.VIS_LOCK)), 1)
        r.shot('3-future13-shake')
        r.until(L.C_PHASE, lambda v: v == L.PH_WIDE, 'the shake to end')
        expect(fails, 'door 13 still shut', int(r.value(L.VIS_SURPRISE0 + 12)), 0)
    finally:
        r.close()


def looks_run(args, fails):
    """A review level whose texture checkboxes all start at args.looks (0 or 1): the director's cells follow them."""
    import forth
    want = args.looks
    r = Run('looks', f'2026-12-12T{os.environ.get("ADVENT_CLOCK", "18:00:00")}', args.out, f'looks-{want}', args.size)   # ADVENT_CLOCK=18:00:54 puts the orbit on the other side
    try:
        r.until(L.C_STARTED, lambda v: v == 1, 'the director to start')
        r.wait_wall(1.0, 'a second')
        for i, name in enumerate(forth.LOOK_FIELDS):
            got = (int(r.value(L.VIS_LOOK0 + i)), int(r.value(L.VIS_LOOK_PLAIN0 + i)))
            expect(fails, f'{name} = {want}: (textured, plain)', got, (want, 1 - want))
        expect(fails, f'{forth.DETAIL_FIELD} = {want}: cell', int(r.value(L.VIS_DETAIL)), want)
        lit = [d for d in range(24) if int(r.value(L.VIS_WINDOWS0 + d)) == 1]
        expect(fails, 'some building has its windows lit on 12 December', bool(lit), True)
        for d in lit[:3]:
            expect(fails, f'door {d + 1}: (painted lit facade, plain lit windows)',
                   (int(r.value(L.VIS_FACADE_LIT0 + d)), int(r.value(L.VIS_PLAIN_WIN0 + d))), (want, 1 - want))
        r.shot('wide')
        r.press(L.BTN_A)
        r.until(L.C_PHASE, lambda v: v == L.PH_OPEN, 'the fly-in to end')
        r.wait_wall(L.T_SWING + 1.0, 'the swing')
        r.shot('door12')
    finally:
        r.close()


def inspect_run(args, fails):
    """Inspect houses, by the remote's own presses: every house in the first view, then in the next."""
    want = args.inspect or list(range(1, 25))
    r = Run('app', '2026-12-17T18:00:00', args.out, 'inspect', '1280x720', ['--property=AdventSettings.Show framerate=0', '--property=AdventSettings.Inspect houses=1'])

    camera = r.ids['Camera']
    for i in range(3):
        r.c.watch(camera, 3009 + i)

    def arrive(house, view):
        r.until(L.C_FOCUS, lambda v: v == house, f'house {house}')
        r.until(L.C_VIEW, lambda v: v == view, f'view {view}')
        # the engine's camera covers a tenth of what is left each frame, and this renderer draws few: wait for the camera itself
        eye, _ = tl.unpolar(tl.inspect_pose(house, view))
        cells = [(camera, 3009 + i) for i in range(3)]
        deadline = time.time() + 180
        while max(abs(r.c.mailbox_values.get(c, 1e9) - e) for c, e in zip(cells, eye)) > .05:
            if time.time() > deadline or r.proc.poll() is not None:
                raise SystemExit(f'the camera did not reach day {house} view {view}: {[r.c.mailbox_values.get(c) for c in cells]}, want {eye}')
            r.c.wait_for(lambda m: m.get('op') == 'mailbox' and m.get('mailbox') in (3009, 3010, 3011), timeout=1.0)
        r.until(L.C_SHUT, lambda v: v == (1 if view == L.VIEW_DOOR else 0), 'the door to finish')

    try:
        r.until(L.C_STARTED, lambda v: v == 1, 'the director to start')
        r.press(L.BTN_A)
        house = 17
        for view, name in enumerate(L.INSPECT_VIEWS):
            arrive(house, view)
            for _ in range(24):
                if house in want:
                    r.shot(f'{house:02}-{view}-{name}')
                house = house % 24 + 1
                r.press(L.BTN_RIGHT)
                arrive(house, view)
            r.press(L.BTN_UP)
        r.until(L.C_VIEW, lambda v: v == 0, 'the first view again')
        r.press(L.BTN_A)
        r.until(L.C_PHASE, lambda v: v == L.PH_WIDE, 'the way back')
        expect(fails, 'back in the wide view, marker on', int(r.value(L.VIS_FOCUS)), 1)
    finally:
        r.close()


# Night sky: capture name -> (date and time, the settings that differ from the defaults, seconds of the level's clock to wait)
CLOCK, STILL = {'Time of day': 1}, {'Camera motion': 0}
SKY_DATE = '2026-12-12'                                  # a waxing crescent
SKY_TIMES = {f'clock-{t}': (f'{SKY_DATE}T{t[:2]}:{t[2:]}:00', {**CLOCK, **STILL}, 11.0 if t == '1800' else 2.0)      # 18:00 eases in over ten seconds
             for t in ('0529', '0559', '0600', '0601', '0630', '1200', '1729', '1759', '1800', '1801', '1830', '0000')}
SKY_PHASES = {f'phase-{name}': (f'{date}T23:00:00', {**CLOCK, **STILL}, 2.0) for name, date in (
    ('new', '2026-12-09'), ('near-new', '2026-12-10'), ('waxing-crescent', '2026-12-12'), ('first-quarter', '2026-12-17'), ('waxing-gibbous', '2026-12-20'),
    ('full', '2026-12-24'), ('waning-gibbous', '2026-12-27'), ('last-quarter', '2026-12-30'), ('waning-crescent', '2027-01-04'))}
SKY_VIEWS = {f'view-{name}': (f'2026-12-20T{t}', CLOCK, 1.0) for name, t in (      # the orbit's sweep of 72 s (layout.py), and in the Dream, where the
    ('orbit-right', '23:00:54'), ('orbit-left', '23:01:30'),                          # tour needs no idle minute, the tour pass of every 90 s and a door
    ('dream-tour-start', '23:15:05'), ('dream-tour-middle', '23:15:12'), ('dream-tour-end', '23:15:18'), ('dream-door', '23:07:48'))}
SKY_SETTINGS = {
    'setting-dusk': (f'{SKY_DATE}T23:00:00', STILL, 2.0), 'setting-day': (f'{SKY_DATE}T23:00:00', {**STILL, 'Time of day': 2}, 2.0),
    'setting-night': (f'{SKY_DATE}T12:00:00', {**STILL, 'Time of day': 3}, 2.0),
    **{f"off-{name.lower().replace(' ', '-')}": ('2026-12-20T23:00:00', {**CLOCK, **STILL, name: 0}, 2.0)
       for name in ('Stars', 'Stars twinkle', 'Moon', 'Moon glow')},
    **{f'stars-{name}': ('2026-12-20T23:00:00', {**CLOCK, **STILL, **change}, 2.0) for name, change in (
        ('default', {}), ('0', {'Star count': 0}), ('10', {'Star count': 10}), ('240', {'Star count': 240}), ('small', {'Star size': 0}), ('large', {'Star size': 2}),
        ('sparkle', {'Twinkle style': 2, 'Star count': 240}), ('most', {'Star count': 240, 'Star size': 2, 'Twinkle strength': 200}))},
    # the same view at 1.5 s steps: the stars twinkle and the smoke rises
    **{f'motion-{k}': (f'2026-12-20T23:00:{10 + 1.5 * k:04.1f}', {**CLOCK, **STILL, 'Snowfall': 0}, 1.0) for k in range(5)}}
SKY = {**SKY_TIMES, **SKY_PHASES, **SKY_VIEWS, **SKY_SETTINGS}


def sky_want(clock, settings):
    """(stars shown, the moon's shape or None, glow shown): what the director should show, from the settings and the lunar model."""
    sys.path.insert(0, str(ROOT / 'wflevels/clock_common'))
    import datetime as dt
    import moon_phase
    t = dt.datetime.fromisoformat(clock)
    mode = settings.get('Time of day', 0)
    night = mode == 3 or (mode == 1 and not 6 <= t.hour < 18)
    days = (t - dt.datetime(2000, 1, 1)).days
    shape = moon_phase.nearest_index(moon_phase.phase(days, t.hour, t.minute, 0, 0)) if night and settings.get('Moon', 1) else None
    return int(bool(night and settings.get('Stars', 1) and settings.get('Star count', 80))), shape, int(bool(shape) and settings.get('Moon glow', 1))


def sky_run(args, fails):
    import forth
    base = forth.moon_forth.MOON_VISIBILITY_BASE
    for name in args.night_sky or SKY:
        clock, settings, wait = SKY[name]
        # the clock is UTC (Z), so the phase does not depend on the machine's time zone
        r = Run('dream' if name.startswith('view-dream') else args.level, clock + 'Z', args.out, name, args.size, [f'--property=AdventSettings.{k}={v}' for k, v in {'Show framerate': 0, **settings}.items()])
        try:
            r.until(L.C_STARTED, lambda v: v == 1, 'the director to start')
            r.wait_wall(wait, f'{wait} seconds')
            shown = [i for i in range(32) if int(r.value(base + i))]
            got = (int(r.value(L.VIS_SKY_STARS)), shown[0] if len(shown) == 1 else shown or None, int(r.value(L.VIS_SKY_MOON_GLOW)))
            expect(fails, f'{name}: (stars, moon shape, halo)', got, sky_want(clock, settings))
            r.shot('sky')
        finally:
            r.close()


def press_back():
    """Backspace, the desktop's Back, as an X key event: it closes the settings form, and no joystick bit of the bridge does."""
    import ctypes as C

    class KeyEvent(C.Structure):
        _fields_ = [('type', C.c_int), ('serial', C.c_ulong), ('send_event', C.c_int), ('display', C.c_void_p), ('window', C.c_ulong), ('root', C.c_ulong),
                    ('subwindow', C.c_ulong), ('time', C.c_ulong), ('x', C.c_int), ('y', C.c_int), ('x_root', C.c_int), ('y_root', C.c_int), ('state', C.c_uint),
                    ('keycode', C.c_uint), ('same_screen', C.c_int), ('padding', C.c_long * 24)]

    x = C.CDLL('libX11.so.6')
    x.XOpenDisplay.restype, x.XDefaultRootWindow.restype = C.c_void_p, C.c_ulong
    display = C.c_void_p(x.XOpenDisplay(None))
    root = C.c_ulong(x.XDefaultRootWindow(display))
    ignored, windows, count = C.c_ulong(), C.POINTER(C.c_ulong)(), C.c_uint()
    x.XQueryTree(display, root, C.byref(ignored), C.byref(ignored), C.byref(windows), C.byref(count))
    keycode = x.XKeysymToKeycode(display, C.c_ulong(0xff08)) & 0xff
    for window in windows[:count.value]:
        for kind, mask in ((2, 1), (3, 2)):                  # KeyPress, KeyRelease
            event = KeyEvent(type=kind, display=display, window=window, root=root, keycode=keycode, same_screen=1)
            x.XSendEvent(display, C.c_ulong(window), 0, C.c_long(mask), C.byref(event))
    x.XSync(display, 0)
    x.XCloseDisplay(display)


def sky_recipe():
    """scripts/advent-sky-fps.py: the Chromecast recipe, its settings and the remote's way through the form's pages."""
    import importlib.util
    spec = importlib.util.spec_from_file_location('advent_sky_fps', Path(__file__).with_name('advent-sky-fps.py'))
    recipe = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(recipe)
    return recipe


def change_settings(r, recipe, changes):
    """Open the Level Settings form, make the changes [(setting, key, presses)] with the recipe's keys, and close it."""
    button = {'DPAD_LEFT': L.BTN_LEFT, 'DPAD_RIGHT': L.BTN_RIGHT, 'DPAD_UP': L.BTN_UP, 'DPAD_DOWN': L.BTN_DOWN}
    r.c.inject_input('joystick1_raw', L.BTN_A, duration_frames=-1)
    time.sleep(3)                                            # the hold itself: the form opens after a second of frames counted for 0.2 s at most
    r.c.inject_input('joystick1_raw', 0, duration_frames=1)
    time.sleep(1)
    for key in recipe.route(changes):
        r.press(button[key])
        time.sleep(.7)                                       # two software-rendered frames between presses: the form shows no state on the bridge
    press_back()
    time.sleep(1)
    r.wait_wall(1.0, 'the level to run again')


def candles_live_run(args, fails):
    """The candle settings through the form's pages, on 16 December: each choice and checkbox from the director's own cells, then Night against each
    Time of day, and, with Follow the clock, across 18:00 and 06:00 on the desktop level's own clock (WF_WALL_CLOCK: no device's or computer's clock is touched).
    docs/plans/2026-12-04-advent-candles-and-time-of-day.md, Planned candle choices."""
    recipe = sky_recipe()
    cells = lambda r: tuple(int(r.value(c)) for c in (L.VIS_CANDLES, L.VIS_FOREST, L.VIS_FOREST_CANDLES, L.VIS_MANY_CANDLES))
    want = {'Candles Off': (0, 1, 0, 0), 'Candles Night': (1, 1, 1, 1), 'Window lights off': (1, 1, 1, 1), 'Forest candles off': (1, 1, 0, 1),
            'Every forest tree off': (1, 1, 1, 0), 'Flicker off': (1, 1, 1, 1)}
    r = Run('app', '2026-12-16T12:00:00', args.out, 'candles', args.size, ['--property=AdventSettings.Show framerate=0'])
    try:
        r.until(L.C_STARTED, lambda v: v == 1, 'the director to start')
        expect(fails, 'candles, the defaults at 12:00: (candles, forest, forest candles, every forest tree)', cells(r), (1, 1, 1, 1))
        r.shot('on-1200')
        for label, changes in recipe.CASES['candles']:
            change_settings(r, recipe, changes)
            expect(fails, f'candles, {label} at 12:00', cells(r), want[label])
            r.shot(label.lower().replace(' ', '-'))
            change_settings(r, recipe, recipe.undo(changes))
            expect(fails, f'candles, {label} undone', cells(r), (1, 1, 1, 1))
        expect(fails, 'candles: the app is still in the wide shot', int(r.value(L.C_PHASE)), L.PH_WIDE)
    finally:
        r.close()
    r = Run('app', '2026-12-16T12:00:00', args.out, 'candles-tod', args.size, ['--property=AdventSettings.Show framerate=0', '--property=AdventSettings.Candles=2'])
    try:
        r.until(L.C_STARTED, lambda v: v == 1, 'the director to start')
        expect(fails, 'candles, Night with Time of day Dusk at 12:00', int(r.value(L.VIS_CANDLES)), 1)
        for label, lit in (('Follow the clock', 0), ('Day', 0), ('Night', 1)):
            change_settings(r, recipe, [('Time of day', 'DPAD_RIGHT', 1)])
            expect(fails, f'candles, Night with Time of day {label} at 12:00', int(r.value(L.VIS_CANDLES)), lit)
            r.shot(label.lower().replace(' ', '-'))
    finally:
        r.close()
    for clock, hour, before, after in (('17:59:30', 18, 0, 1), ('05:59:30', 6, 1, 0)):
        r = Run('app', f'2026-12-16T{clock}', args.out, f'candles-night-{hour:02}', args.size, ['--property=AdventSettings.Show framerate=0', '--property=AdventSettings.Candles=2', '--property=AdventSettings.Time of day=1'])
        try:
            r.until(L.C_STARTED, lambda v: v == 1, 'the director to start')
            expect(fails, f'candles, Night at {clock}: (lit, still before {hour:02}:00)', (int(r.value(L.VIS_CANDLES)), r.wall() < hour * 3600), (before, True))
            r.shot('before')
            r.until(L.VIS_CANDLES, lambda v: int(v) == after, f'the candles to change at {hour:02}:00', timeout=180)
            late = r.wall() - hour * 3600
            expect(fails, f'candles, Night changes at {hour:02}:00 and not before (seen {late:.2f} s after)', late >= 0, True)
            r.wait_wall(1.0, 'a second')
            r.shot('after')
        finally:
            r.close()


def sky_live_run(args, fails):
    """One run from the level's defaults: the form's keys of the Chromecast recipe (advent-sky-fps.py) set the scene, then switch each sky setting
    off and on again. The app must stay in the wide shot throughout: the hold that opens the form is not a press of OK."""
    import forth
    recipe = sky_recipe()
    base = forth.moon_forth.MOON_VISIBILITY_BASE
    r = Run('app', '2026-12-20T12:00:00Z', args.out, 'live', args.size, ['--property=AdventSettings.Show framerate=0'])

    def visit(changes):
        change_settings(r, recipe, changes)

    def check(label, want):
        shown = [i for i in range(32) if int(r.value(base + i))]
        expect(fails, f'live, {label}: (stars, moon, halo, phase of the app)',
               (int(r.value(L.VIS_SKY_STARS)), len(shown), int(r.value(L.VIS_SKY_MOON_GLOW)), int(r.value(L.C_PHASE))), (*want, L.PH_WIDE))
        r.shot(label.lower().replace(' ', '-'))

    try:
        r.until(L.C_STARTED, lambda v: v == 1, 'the director to start')
        check('0 defaults', (0, 0, 0))
        visit(recipe.SETUP)
        check('1 Night', (1, 1, 1))
        want = {'Stars': (0, 1, 1), 'Stars twinkle': (1, 1, 1), 'Moon': (1, 0, 0), 'Moon glow': (1, 1, 0), 'All four': (0, 0, 0)}
        for i, (label, fields) in enumerate(recipe.OFF):
            visit([(field, 'DPAD_LEFT', 1) for field in fields])
            check(f'{i + 2} {label} off', want[label])
            visit([(field, 'DPAD_RIGHT', 1) for field in fields])
            check(f'{i + 2} {label} on', (1, 1, 1))
        # the five star settings, from the director's own cells (forth.sky_words)
        cells = lambda: tuple(round(float(r.value(c)), 3) for c in (933, 936, 930, 931, 932))                  # count, size, strength, seconds, style
        rest = (L.SKY_STARS_DEFAULT, 1.0, L.SKY_TWINKLE_STRENGTH / 100, L.SKY_TWINKLE_SPEED, 0)
        expect(fails, 'live, the star settings start at their defaults', cells(), rest)
        for i, (label, changes) in enumerate([c for c in recipe.CASES['stars'] if 'Snow' not in c[0]]
                                             + [('Twice the strength', [('Twinkle strength', 'DPAD_RIGHT', 10)]), ('Slowest', [('Twinkle speed', 'DPAD_RIGHT', 7)])]):
            visit(changes)
            now = {'240 stars': (240, *rest[1:]), '240 large stars': (240, L.SKY_STAR_SIZES[2], *rest[2:]), 'Sparkle': (*rest[:4], 2), 'Twice the strength': (*rest[:2], 2.0, *rest[3:]),
                   'Slowest': (*rest[:3], 10, 0), 'No stars': (0, *rest[1:])}[label]
            expect(fails, f'live, {label}: (count, size, strength, seconds, style)', cells(), now)
            check(f'{i + 7} {label}', (int(label != 'No stars'), 1, 1))
            visit(recipe.undo(changes))
            expect(fails, f'live, {label} undone', cells(), rest)
    finally:
        r.close()


def settings_pages_run(args, fails):
    """The Level Settings form, page by page (advent-sky-fps.py's pages()): one picture of each page's top and, where it is longer than the screen, its end."""
    recipe = sky_recipe()
    button = {'DPAD_RIGHT': L.BTN_RIGHT, 'DPAD_UP': L.BTN_UP, 'DPAD_DOWN': L.BTN_DOWN}
    r = Run('app', '2026-12-20T12:00:00Z', args.out, 'form', args.size, ['--property=AdventSettings.Show framerate=0'])
    try:
        r.until(L.C_STARTED, lambda v: v == 1, 'the director to start')
        for title, names in recipe.pages():
            for at, name in (('top', names[0]), ('end', names[-1])) if len(names) > 5 else (('top', names[0]),):
                r.c.inject_input('joystick1_raw', L.BTN_A, duration_frames=-1)
                time.sleep(3)                                # as in sky_live_run: the hold opens the form
                r.c.inject_input('joystick1_raw', 0, duration_frames=1)
                time.sleep(1)
                for key in recipe.route([(name, '', 0)]):
                    r.press(button[key])
                    time.sleep(.7)
                r.shot(f"{title.lower().replace(' ', '-')}-{at}")
                press_back()
                time.sleep(1)
                r.wait_wall(1.0, 'the level to run again')
                expect(fails, f'{title}, {at}: the app is still in the wide shot', int(r.value(L.C_PHASE)), L.PH_WIDE)
    finally:
        r.close()


def probe_run(args, fails):
    n = args.probe
    extra = [f'--vram-slot-width={n}', f'--vram-slot-height={n}', '--vram-perm-width=1024', '--vram-perm-height=1024',
             f'--vram-width={2 * n}', f'--vram-height={n}']      # the box must be wider than a page, and as tall
    if args.halmem:                 # desktop only (DESIGNER_CHEATS): the engine heap Android fixes at 64 MB
        extra.append(f'-halmem={args.halmem}')
    r = Run(f'advent_24_buildings_probe{n}', '2026-12-12T18:04:10', args.out, f'probe{n}', args.size, extra)
    try:
        r.until(L.C_STARTED, lambda v: v == 1, 'the director to start')
        r.wait_wall(1.0, 'a second')
        r.shot('wide')
    finally:
        r.close()


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('--capture-set', action='store_true')
    ap.add_argument('--app', action='store_true')
    ap.add_argument('--looks', type=int, choices=(0, 1), default=None,
                    help='the review level built with ADVENT_LOOKS=all=N (wflevels/advent_24_buildings/build.sh)')
    ap.add_argument('--night-sky', nargs='*', choices=tuple(SKY), default=None, metavar='NAME', help='the night-sky captures, all or the named: ' + ', '.join(SKY))
    ap.add_argument('--level', default='app', help='with --night-sky: app, dream or a level name')
    ap.add_argument('--night-sky-live', action='store_true', help='one run: the Chromecast recipe\'s keys (advent-sky-fps.py) in the Level Settings form, each sky setting off and on again')
    ap.add_argument('--candles-live', action='store_true', help='the candle settings through the form with the same keys, and Night across 18:00 and 06:00')
    ap.add_argument('--settings-pages', action='store_true', help='one picture of each page of the Level Settings form (two of a long one)')
    ap.add_argument('--inspect', nargs='*', type=int, default=None, metavar='N', help='Inspect houses: every view of every house, or of houses N')
    ap.add_argument('--probe', type=int, default=0, metavar='N')
    ap.add_argument('--halmem', type=int, default=0, metavar='BYTES', help='with --probe: the engine heap (desktop only)')
    ap.add_argument('--out', type=Path, default=Path('/build/advent-24/captures') if Path('/build').is_dir()
                    else ROOT / 'build-docker/advent-24/captures')
    ap.add_argument('--size', default='1920x1080')
    args = ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    fails: list[str] = []
    if args.capture_set:
        capture_set(args, fails)
    if args.inspect is not None:
        inspect_run(args, fails)
    if args.app:
        app_run(args, fails)
    if args.looks is not None:
        looks_run(args, fails)
    if args.night_sky is not None:
        sky_run(args, fails)
    if args.settings_pages:
        settings_pages_run(args, fails)
    elif args.night_sky_live:
        sky_live_run(args, fails)
    if args.candles_live:
        candles_live_run(args, fails)
    if args.probe:
        probe_run(args, fails)
    print('PASS' if not fails else f'FAIL ({len(fails)}): ' + ', '.join(fails))
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(main())
