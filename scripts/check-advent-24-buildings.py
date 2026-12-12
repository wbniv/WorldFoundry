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
        # One frame: Select acts only on a press shorter than 1 s (layout.T_SETTINGS_HOLD) and the software renderer takes
        # 0.3 s a frame on a full level, so two frames came close to the long press that opens the settings form.
        self.c.inject_input('joystick1_raw', bits, duration_frames=1)

    def shot(self, tag: str) -> Path:
        path = self.out / f'{self.name}-{tag}.png'
        self.c.send({'op': 'screenshot', 'filename': str(path)})
        msg = self.c.wait_for(lambda m: m.get('op') in ('screenshot_done', 'error') and
                              (m.get('filename') == str(path) or m.get('what') == 'screenshot'), timeout=60)
        if not msg or msg.get('op') != 'screenshot_done':
            raise SystemExit(f'screenshot failed: {msg}')
        print(f'  captured {path}')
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
    if args.app:
        app_run(args, fails)
    if args.looks is not None:
        looks_run(args, fails)
    if args.probe:
        probe_run(args, fails)
    print('PASS' if not fails else f'FAIL ({len(fails)}): ' + ', '.join(fails))
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(main())
