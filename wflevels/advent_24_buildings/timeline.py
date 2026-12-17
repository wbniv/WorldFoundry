#!/usr/bin/env python3
"""Advent 24 Buildings: the reference model the zForth director (forth.py) is tested against.

docs/plans/2026-12-01-advent-24-buildings.md ("Time", "App mode", "Dream mode"). Everything the level shows is a
function of the local wall clock (WALL_DAY and the time of day) and, in the app, of the remote's button presses:

  - civil date from WALL_DAY (whole local days since 2000-01-01), December gate, eligible N = min(day, 24);
  - Dream: a pure function of the clock, one 20 s slot per eligible door in a cycle anchored at local midnight;
  - app: a small state machine (focus, fly-in, open, fly-out, shake) stepped once per frame.

poses() turns either into the actor writes the director makes, so the VM test compares them one for one.

    python3 wflevels/advent_24_buildings/timeline.py --selftest
"""
from __future__ import annotations

import math
import struct
import sys
from dataclasses import dataclass, field
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import layout as L  # noqa: E402


def f32(x: float) -> float:
    """x rounded to a float32, as a mailbox holds it: the app's timer accumulates in float32 in the director."""
    return struct.unpack('f', struct.pack('f', x))[0]


# ---------------------------------------------------------------- the calendar
def civil_from_day(day: int):
    """(year, month, day) of WALL_DAY `day` (days since 2000-01-01): Howard Hinnant's civil_from_days."""
    z = day + 10957 + 719468
    era = (z if z >= 0 else z - 146096) // 146097
    doe = z - era * 146097
    yoe = (doe - doe // 1460 + doe // 36524 - doe // 146096) // 365
    y = yoe + era * 400
    doy = doe - (365 * yoe + yoe // 4 - yoe // 100)
    mp = (5 * doy + 2) // 153
    d = doy - (153 * mp + 2) // 5 + 1
    m = mp + 3 if mp < 10 else mp - 9
    return (y + (1 if m <= 2 else 0), m, d)


def day_number(y: int, m: int, d: int) -> int:
    """WALL_DAY of a date (the engine's DayNumber)."""
    y -= m <= 2
    era = (y if y >= 0 else y - 399) // 400
    yoe = y - era * 400
    doy = (153 * (m + (-3 if m > 2 else 9)) + 2) // 5 + d - 1
    doe = yoe * 365 + yoe // 4 - yoe // 100 + doy
    return era * 146097 + doe - 719468 - 10957


def eligible(day: int) -> int:
    """Doors that may be open on WALL_DAY `day`: min(day, 24) in December, else none."""
    _, m, d = civil_from_day(day)
    return min(d, 24) if m == 12 else 0


# ---------------------------------------------------------------- the camera
def _arc(mode: int):
    """(amplitude in revolutions, period in seconds) of the wide shot's sweep for a Camera motion mode."""
    if mode == L.CAM_STILL:
        return 0.0, L.DRIFT_PX
    if mode == L.CAM_DRIFT:
        return L.DRIFT_DEG / 360.0, L.DRIFT_PX
    return L.ORBIT_DEG / 360.0, L.ORBIT_PERIOD


def tour_pass(sod: float):
    """(weight 0..1, eye, look) of the low pass along the front shelf at time sod: a pass every TOUR_PERIOD seconds."""
    t = math.fmod(sod, 3600.0)
    p = math.fmod(t, L.TOUR_PERIOD)
    u = min(p, L.TOUR_LEN) / L.TOUR_LEN              # after a pass the position rests at its end, so an easing-out blend glides
    x = -L.TOUR_X + 2 * L.TOUR_X * u                 # away from there and never jumps
    w = L.smooth(min(p, L.TOUR_LEN - p) / L.TOUR_RAMP) if p < L.TOUR_LEN else 0.0
    return w, (x, L.TOUR_EYE_Y, L.TOUR_EYE_Z), (x + L.TOUR_LOOK_DX, L.TOUR_LOOK_Y, L.TOUR_LOOK_Z)


def wide_cam(sod: float, still: bool = False, mode: int = L.CAM_TOUR, az_user: float = 0.0, d_user: float = 0.0,
             tour: float = -1.0):
    """The wide shot. The eye turns round the look point (az in revolutions: the sweep plus the user's), at the usual distance plus
    the user's dolly; Orbit, Drift and Still differ only in the sweep. tour: the blend towards the tour pass (-1: from the clock,
    the Dream's rule; the app passes its own eased weight)."""
    if still:
        mode = L.CAM_STILL
    amp, per = _arc(mode)
    t = math.fmod(sod, 3600.0) if mode != L.CAM_STILL else 0.0
    s = math.sin(2 * math.pi * t / per)
    az = amp * s + az_user
    r = L.ORBIT_R + d_user
    pivot = L.WIDE_LOOK                              # the eye turns round this; Drift also slides the look point a little
    look = (pivot[0] + (L.DRIFT_LOOK_X * s if mode == L.CAM_DRIFT else 0.0), pivot[1], pivot[2])
    bob = L.DRIFT_Z * math.sin(2 * math.pi * t / L.DRIFT_PZ) if mode != L.CAM_STILL else 0.0
    eye = (pivot[0] + r * math.sin(2 * math.pi * az), pivot[1] - r * math.cos(2 * math.pi * az),
           L.WIDE_EYE[2] + bob + L.STEER_TILT * d_user)
    if mode == L.CAM_TOUR:
        w, te, tl = tour_pass(sod) if tour < 0 else (tour, *tour_pass(sod)[1:])
        if w > 0:
            eye = tuple(eye[i] + (te[i] - eye[i]) * w for i in range(3))
            look = tuple(look[i] + (tl[i] - look[i]) * w for i in range(3))
    return eye, look


def close_cam(n: int, tau: float = 0.0, arc: float = 1.0):
    """The three-quarter close-up of door n, tau seconds into the open hold: the eye swings round the plaque from -CLOSE_ARC_DEG to
    +CLOSE_ARC_DEG and pushes in by CLOSE_PUSH over T_ARC seconds, eased (arc 0: the old fixed shot)."""
    c = L.plaque_centre(n)
    s = L.smooth(tau / L.T_ARC)
    th = (2 * s - 1) * L.CLOSE_ARC_DEG / 360.0 * arc
    scale = 1.0 - L.CLOSE_PUSH * s * arc
    ox, oy, oz = L.CLOSE_OFFSET
    cs, sn = math.sin(2 * math.pi * (th + 0.25)), math.sin(2 * math.pi * th)
    eye = (c[0] + (ox * cs - oy * sn) * scale, c[1] + (ox * sn + oy * cs) * scale, c[2] + oz * scale)
    return eye, tuple(c[i] + L.CLOSE_LOOK[i] for i in range(3))


def fly(u: float, a, b, arc: float):
    """Camera between shots a -> b at eased u, bowing `arc` metres sideways (and 0.3 of it up) mid-way."""
    s = L.smooth(u)
    bow = math.sin(math.pi * s) * arc
    eye = tuple(a[0][i] + (b[0][i] - a[0][i]) * s for i in range(3))
    look = tuple(a[1][i] + (b[1][i] - a[1][i]) * s for i in range(3))
    return (eye[0] + bow, eye[1], eye[2] + 0.3 * abs(bow)), look



# ---- Inspect houses (docs/plans/2026-12-17-advent-inspect-houses.md): a pose as the point looked at and the eye round it
def polar(eye, look):
    """(look x y z, revolutions round, revolutions up, metres): the flights blend these, so the eye swings round a house and not through it."""
    dx, dy, dz = (eye[i] - look[i] for i in range(3))
    flat = math.hypot(dx, dy)
    return (*look, math.atan2(dx, -dy) / math.tau, math.atan2(dz, flat) / math.tau, math.hypot(flat, dz))


def unpolar(p, lift: float = 0.0):
    az, el = p[3] * math.tau, p[4] * math.tau
    flat = math.cos(el) * p[5]
    return (p[0] + math.sin(az) * flat, p[1] - math.cos(az) * flat, p[2] + math.sin(el) * p[5] + lift), tuple(p[:3])


def inspect_pose(n: int, view: int, turn: float = 0.0, zoom: float = 0.0):
    """The polar pose of a view of house n, turned and zoomed by the held keys."""
    az, el, dist = L.SHOTS[n][1][L.INSPECT_VIEWS[view]][:3]
    return (*L.inspect_look(n, view), az / 360 + turn, el / 360, dist * (1 + zoom))


def hop(a, b):
    """(seconds, metres the eye rises) of a flight between two polar poses."""
    span = math.dist(a[:3], b[:3])
    return max(L.HOP_MIN, min(L.HOP_MAX, span / L.HOP_SPEED)), min(L.HOP_LIFT_MAX, L.HOP_LIFT0 + span * L.HOP_LIFT)


def hop_pose(a, b, u: float, lift: float):
    s = L.smooth(u)
    return unpolar(tuple(a[i] + (b[i] - a[i]) * s for i in range(6)), lift * math.sin(math.pi * s))


# ---------------------------------------------------------------- the frame state
@dataclass
class Frame:
    swing: dict = field(default_factory=dict)       # door -> 0..1
    windows: dict = field(default_factory=dict)     # door -> lit 0/1
    surprise: dict = field(default_factory=dict)    # door -> visible 0/1
    eye: tuple = L.WIDE_EYE
    look: tuple = L.WIDE_LOOK
    focus: int = 0                                   # 0 = no marker
    lock: int = 0
    shake: float = 0.0                               # extra heading on the focused plaque
    card: int = 0
    tree: int = 0


def _finish(f: Frame, n_elig: int, december: bool):
    for d in range(1, 25):
        s = f.swing.get(d, 0.0)
        f.swing[d] = s
        f.surprise[d] = 1 if s > 0.35 else 0
        f.windows[d] = 1 if (s > 0.5 or n_elig >= 24) and december else 0
    f.card = 0 if december else 1
    f.tree = 1 if n_elig >= 24 else 0
    return f


def dream(day: int, sod: float, still: bool = False, mode: int = L.CAM_TOUR, cam: float = None) -> Frame:
    """The Dream at WALL_DAY `day`, `sod` seconds after local midnight (plan: "Dream mode"); `cam` is the camera's clock (CameraClock.update), by
    default the wall clock itself."""
    n = eligible(day)
    f = Frame()
    wide = wide_cam(sod if cam is None else cam, still, mode)
    f.eye, f.look = wide
    if n == 0:
        return _finish(f, 0, False)
    cycle = n * L.PACE + L.HOLD_END
    offset = ((cam - sod % 3600 + 1800) % 3600 - 1800) if cam is not None else 0
    p = (sod + offset) % cycle
    k = int(p // L.PACE)                     # the slot: door k + 1 is revealed in it
    if k >= n:                               # the final hold: everything eligible open
        for d in range(1, n + 1):
            f.swing[d] = 1.0
        return _finish(f, n, True)
    u = p - k * L.PACE
    door = k + 1
    t0 = 0.0
    if k == 0:                               # the cycle's first slot starts by closing what the last cycle opened
        prev_n = eligible(day - 1) if sod < cycle else n
        close = 1.0 - L.smooth(u / L.T_CLOSE)
        for d in range(1, prev_n + 1):
            f.swing[d] = close
        t0 = L.T_CLOSE
    for d in range(1, door):
        f.swing[d] = 1.0
    arc = 1.0 if mode != L.CAM_STILL else 0.0
    tau = min(max(u - t0 - L.T_FLY, 0.0), L.PACE - 2 * L.T_FLY - t0)       # seconds into the hold, resting at its end through the fly-out
    shot = close_cam(door, tau, arc)
    if u < t0:
        pass
    elif u < t0 + L.T_FLY:
        f.eye, f.look = fly((u - t0) / L.T_FLY, wide, shot, L.ARC_IN)
        f.swing[door] = 0.0
    elif u < L.PACE - L.T_FLY:
        f.eye, f.look = shot
        f.swing[door] = L.smooth((u - t0 - L.T_FLY) / L.T_SWING)
    else:
        f.eye, f.look = fly((u - (L.PACE - L.T_FLY)) / L.T_FLY, shot, wide, L.ARC_OUT)
        f.swing[door] = 1.0
    return _finish(f, n, True)


class CameraClock:
    """The camera's clock (forth.py's av-cam-time): the wall clock is sampled when a frame starts but frames are shown at the display's steady
    pace, so a steady pan stepped unevenly (12, 15 and 23 ms between samples on the tablet, from its recording). The camera runs on a clock that
    moves CAM_SMOOTH of the way to the wall clock each frame (ct, a second of the hour), and the steering on a smoothed frame time (sdt); a gap of
    CAM_SNAP seconds snaps. Float32 at every store, as the director's cells are."""

    def __init__(self):
        self.ct = self.sdt = 0.0
        self.started = False

    def update(self, sod: float, dt: float) -> float:
        ms = f32(math.fmod(sod, 3600.0))
        err = f32(math.fmod(f32(ms - self.ct + 1800.0), 3600.0) - 1800.0)
        if not self.started or abs(err) > L.CAM_SNAP:
            self.ct, self.sdt, self.started = ms, f32(dt), True
        else:
            self.ct = f32(math.fmod(f32(self.ct + f32(err * f32(L.CAM_SMOOTH))), 3600.0))
            self.sdt = f32(self.sdt + f32(f32(f32(dt) - self.sdt) * f32(L.CAM_SMOOTH)))
        return self.ct


class App:
    """The remote-driven level (plan: "App mode"), stepped once per frame like the director."""

    def __init__(self, mode: int = L.CAM_TOUR, control: int = 1, inspect: int = 0):
        self.inspect = inspect                               # the Inspect houses setting
        self.view = 0
        self.turn = self.zoom = self.shut = self.lift = 0.0
        self.hop_t = L.HOP_MIN
        self.ihold = {L.BTN_LEFT: 0.0, L.BTN_RIGHT: 0.0, L.BTN_UP: 0.0, L.BTN_DOWN: 0.0}
        self.start = (0.0,) * 6
        self.eye, self.look = L.WIDE_EYE, L.WIDE_LOOK        # the last frame's camera
        self.mode, self.control = mode, control              # the Camera motion and Camera control settings
        self.az = self.dist = self.ret = self.idle = self.tw = self.open_end = 0.0     # steering offsets, release timer, idle seconds, tour weight
        self.clock = CameraClock()
        self.hold = {L.BTN_LEFT: 0.0, L.BTN_RIGHT: 0.0, L.BTN_UP: 0.0, L.BTN_DOWN: 0.0}
        self.started = False
        self.focus = 1
        self.prev = 0
        self.phase = L.PH_WIDE
        self.timer = 0.0
        self.active = 0
        self.ahold = 0.0
        self.opened = {d: 0 for d in range(1, 25)}

    def _steer(self, raw: int, dt: float, sod: float):
        """Holding a direction in the wide shot turns and dollies the camera; letting go glides it back after RETURN_DELAY; a long
        idle starts the tour pass. Float32 at every store, as the director's cells are."""
        dt, sdt = f32(dt), self.clock.sdt
        wide = self.phase in (L.PH_WIDE, L.PH_SHAKE)
        for bit, touch in L.TOUCH_STEER:             # a D-pad key or its touch twin (drag, pinch) holds the same timer; touch skips the wait
            if (raw & (bit | touch)) and wide and self.control:
                self.hold[bit] = f32(self.hold[bit] + dt)
                if raw & touch:
                    self.hold[bit] = max(self.hold[bit], f32(L.TOUCH_START))
            else:
                self.hold[bit] = 0.0
        on = {bit: L.smooth((h - L.HOLD_START) / L.HOLD_RAMP) for bit, h in self.hold.items()}     # eased in: no jerk when a hold starts
        for bit, touch in L.TOUCH_STEER:             # a touch steer is TOUCH_RATE times as fast: a short drag or pinch must show
            if raw & touch:
                on[bit] = f32(on[bit] * f32(L.TOUCH_RATE[bit]))
        self.az = f32(max(-L.STEER_AZ_MAX, min(L.STEER_AZ_MAX, self.az + (on[L.BTN_RIGHT] - on[L.BTN_LEFT]) * L.STEER_AZ_RATE * sdt)))
        self.dist = f32(max(L.STEER_D_MIN, min(L.STEER_D_MAX, self.dist + (on[L.BTN_DOWN] - on[L.BTN_UP]) * L.STEER_D_RATE * sdt)))
        steering = any(v > 0 for v in on.values())
        self.ret = 0.0 if (steering or not wide) else f32(self.ret + dt)
        g = L.smooth((self.ret - L.RETURN_DELAY) / L.RETURN_RAMP)                # the glide back eases in too
        if g > 0:
            self.az = f32(self.az - max(-L.RETURN_AZ_RATE * g * sdt, min(L.RETURN_AZ_RATE * g * sdt, self.az)))
            self.dist = f32(self.dist - max(-L.RETURN_D_RATE * g * sdt, min(L.RETURN_D_RATE * g * sdt, self.dist)))
        self.idle = 0.0 if (raw or not wide) else f32(self.idle + dt)
        active = math.fmod(self.clock.ct, L.TOUR_PERIOD) < L.TOUR_LEN
        target = 1.0 if (self.mode == L.CAM_TOUR and active and self.idle >= L.APP_IDLE and wide) else 0.0
        self.tw = f32(self.tw + max(-dt / L.TOUR_RAMP, min(dt / L.TOUR_RAMP, target - self.tw)))

    def _inspect_keys(self, raw: int, dt: float):
        """While a house is inspected: a tap of a direction, and what a held one (or its touch twin) turns and zooms. Returns the tapped key."""
        tap = 0
        dt, sdt = f32(dt), self.clock.sdt
        for bit, touch in L.TOUCH_STEER:
            if self.phase == L.PH_INSPECT and raw & (bit | touch):
                self.ihold[bit] = f32(self.ihold[bit] + dt)
                if raw & touch:
                    self.ihold[bit] = max(self.ihold[bit], f32(L.TOUCH_START))
            else:
                if self.phase == L.PH_INSPECT and 0 < self.ihold[bit] < L.HOLD_START:
                    tap = tap or bit
                self.ihold[bit] = 0.0
        on = {bit: L.smooth((self.ihold[bit] - L.HOLD_START) / L.HOLD_RAMP) * (L.TOUCH_RATE[bit] if raw & touch else 1) for bit, touch in L.TOUCH_STEER}
        if any(v > 0 for v in on.values()):
            base = L.SHOTS[self.active][1][L.INSPECT_VIEWS[self.view]][0] / 360
            self.turn = f32(max(-L.INSPECT_AZ_MAX - base, min(L.INSPECT_AZ_MAX - base, self.turn + (on[L.BTN_RIGHT] - on[L.BTN_LEFT]) * L.INSPECT_AZ_RATE * sdt)))
            self.zoom = f32(max(L.INSPECT_ZOOM_MIN, min(L.INSPECT_ZOOM_MAX, self.zoom + (on[L.BTN_DOWN] - on[L.BTN_UP]) * L.INSPECT_ZOOM_RATE * sdt)))
        return tap

    def _hop(self, phase: int, target):
        """Start a flight from wherever the camera is."""
        self.start = polar(self.eye, self.look)
        self.hop_t, self.lift = hop(self.start, target)
        self.phase, self.timer = phase, 0.0

    def _to_house(self):
        self.turn = self.zoom = 0.0
        self.focus = self.active
        self._hop(L.PH_INSPECT, inspect_pose(self.active, self.view))

    def step(self, day: int, sod: float, dt: float, raw: int, still: bool = False) -> Frame:
        n = eligible(day)
        if not self.started:                         # D6: doors before today already open, today's shut
            for d in range(1, 25):
                self.opened[d] = 1 if d < n else 0
            self.focus = max(1, n)
            self.started = True
        a_now, a_was = raw & L.BTN_A, self.prev & L.BTN_A
        select = 0
        if a_now:
            self.ahold = f32(self.ahold + f32(dt))
        else:
            select = L.BTN_A if (a_was and self.ahold < L.T_SETTINGS_HOLD) else 0
            self.ahold = 0.0
        edge = (raw & ~self.prev & ~L.BTN_A) | select     # Select acts on the release of a short press
        self.prev = raw
        self.clock.update(sod, dt)
        self._steer(raw, dt, sod)
        tap = self._inspect_keys(raw, dt)
        step = self.clock.sdt if self.phase in (L.PH_IN, L.PH_OUT, L.PH_INSPECT, L.PH_LEAVE) else dt
        self.timer = f32(self.timer + f32(step))
        if self.phase == L.PH_WIDE or self.phase == L.PH_SHAKE:
            if self.phase == L.PH_SHAKE and self.timer >= L.T_SHAKE:
                self.phase = L.PH_WIDE
            if self.phase == L.PH_WIDE:
                if edge & L.BTN_LEFT:
                    self.focus = max(1, self.focus - 1)
                elif edge & L.BTN_RIGHT:
                    self.focus = min(24, self.focus + 1)
                elif edge & L.BTN_UP:
                    self.focus = self.focus - 8 if self.focus > 8 else self.focus
                elif edge & L.BTN_DOWN:
                    self.focus = self.focus + 8 if self.focus <= 16 else self.focus
                elif edge & L.BTN_A and self.inspect:
                    self.active = self.focus
                    self._to_house()
                elif edge & L.BTN_A and n > 0:
                    if self.focus <= n:
                        self.phase, self.timer, self.active = L.PH_IN, 0.0, self.focus
                    else:
                        self.phase, self.timer = L.PH_SHAKE, 0.0
        elif self.phase == L.PH_IN:
            if self.timer >= L.T_FLY:
                self.phase, self.timer = L.PH_OPEN, 0.0
                self.opened[self.active] = 1
        elif self.phase == L.PH_OPEN:
            if self.timer >= L.T_SWING and (edge & L.BTN_A or self.timer >= L.T_SWING + L.T_HOLD_MAX):
                self.open_end = self.timer                # how far through the arc the camera is when it leaves
                self.phase, self.timer = L.PH_OUT, 0.0
        elif self.phase == L.PH_OUT:
            if self.timer >= L.T_FLY:
                self.phase, self.timer, self.active = L.PH_WIDE, 0.0, 0
        elif self.phase == L.PH_INSPECT:
            if edge & L.BTN_A or not self.inspect:
                self._hop(L.PH_LEAVE, polar(*wide_cam(self.clock.ct, still, self.mode, self.az, self.dist, L.smooth(self.tw))))
            elif tap:
                self.active = (self.active - 1 + {L.BTN_LEFT: -1, L.BTN_RIGHT: 1}.get(tap, 0)) % 24 + 1
                self.view = (self.view + {L.BTN_UP: 1, L.BTN_DOWN: -1}.get(tap, 0)) % len(L.INSPECT_VIEWS)
                self._to_house()
        elif self.phase == L.PH_LEAVE:
            if self.timer >= self.hop_t:
                self.phase, self.timer, self.active = L.PH_WIDE, 0.0, 0
        shut = 1.0 if self.phase == L.PH_INSPECT and self.view == L.VIEW_DOOR else 0.0
        self.shut = f32(self.shut + max(-f32(dt) / L.T_SHUT, min(f32(dt) / L.T_SHUT, shut - self.shut))) if self.active else 0.0
        # the frame
        december = n > 0
        f = Frame()
        wide = wide_cam(self.clock.ct, still, self.mode, self.az, self.dist, L.smooth(self.tw))
        f.eye, f.look = wide
        for d in range(1, 25):
            f.swing[d] = 1.0 if (self.opened[d] and d <= n) else 0.0
        arc = 1.0 if self.mode != L.CAM_STILL else 0.0
        if self.phase == L.PH_IN:
            f.eye, f.look = fly(self.timer / L.T_FLY, wide, close_cam(self.active, 0.0, arc), L.ARC_IN)
            f.swing[self.active] = 0.0
        elif self.phase == L.PH_OPEN:
            f.eye, f.look = close_cam(self.active, self.timer, arc)
            f.swing[self.active] = L.smooth(self.timer / L.T_SWING)
        elif self.phase == L.PH_OUT:
            f.eye, f.look = fly(self.timer / L.T_FLY, close_cam(self.active, self.open_end, arc), wide, L.ARC_OUT)
        elif self.phase in (L.PH_INSPECT, L.PH_LEAVE):
            target = inspect_pose(self.active, self.view, self.turn, self.zoom) if self.phase == L.PH_INSPECT else polar(*wide)
            f.eye, f.look = hop_pose(self.start, target, self.timer / self.hop_t, self.lift)
            f.swing[self.active] *= 1 - L.smooth(self.shut)
        self.eye, self.look = f.eye, f.look
        if (december or self.inspect) and self.phase in (L.PH_WIDE, L.PH_SHAKE):
            f.focus = self.focus
            f.lock = 1 if self.focus > n and not self.inspect else 0
        if self.phase == L.PH_SHAKE:
            f.shake = 0.02 * math.sin(2 * math.pi * 10 * self.timer) * (1 - self.timer / L.T_SHAKE)
        return _finish(f, n, december)


# ---- the candles' flames (docs/plans/2026-12-04-advent-candles-and-time-of-day.md): FLAME_CLASSES + 1 classes (the last is the finale tree's),
# each flickering between two built poses by the cuckoo village's rule: pose 1 while sin(2 pi (2.3 t + p)) + sin(2 pi (3.7 t + 2 p)) > 0,
# t the second of the minute and p = frac(class * 0.618034). The director's clock is float32, so the model leaves out a class's cells
# in the few frames where its sum is within FLAME_MARGIN of zero (the sign there is a rounding question, not a behaviour).
FLAME_MARGIN = 0.05


def flame_x(sod: float, cls: int) -> float:
    t = sod % 60.0
    p = (cls * L.FLAME_PHASE) % 1.0
    return (math.sin(math.tau * (L.FLAME_RATES[0] * t + p)) + math.sin(math.tau * (L.FLAME_RATES[1] * t + 2 * p)))


def flame_cells(sod: float, lit: int, lit_finale: int, flicker: int, lit_forest: int = 0, lit_many: int = 0):
    """cell -> 0/1 for the flame poses: lit, lit_finale and lit_forest reflect candle mode and season (the finale
    tree's also with its day, the forest trees' also with Forest and Forest candles); flicker holds pose 1 when off. Classes at a sign flip
    (|x| < FLAME_MARGIN) are left out."""
    out = {}
    for cls in range(L.FLAME_CLASS_COUNT):
        on = (lit if cls < L.FLAME_CLASSES else lit_finale if cls == L.FLAME_CLASSES else lit_forest if cls < L.MANY_CLASS0 else lit_many)
        x = flame_x(sod, cls)
        if flicker and abs(x) < FLAME_MARGIN:
            continue
        one = 1 if (x > 0 or not flicker) else 0
        out[L.FLAME0 + 2 * cls] = on * one
        out[L.FLAME0 + 2 * cls + 1] = on * (1 - one) * (1 if flicker else 0)
    return out


def candles_dark(sod: float, tod: int = L.TOD_DUSK) -> bool:
    """Whether Candles = Night lights them: the scene is dark, as the Time of day setting has it (Will, 2026-12-16). Dusk and Night are, Day is not,
    and Follow the clock is from 18:00 to 06:00."""
    return sod < 21600 or sod >= 64800 if tod == L.TOD_CLOCK else tod != L.TOD_DAY


def candle_cells(f: Frame, sod: float, candles: int = 1, flicker: int = 1, forest: int = 1, lights: int = 1, forest_candles: int = 1, many_candles: int = 1,
                 tod: int = L.TOD_DUSK):
    """The visibility cells of the forest and the candles for frame f: on in December, off, or on only in the dark according to Candles;
    the finale tree's candles also need its day, the forest trees' need Forest and Forest candles, and the
    many-candles trees' need Forest and More forest candles."""
    december = 1 if f.card == 0 else 0
    lit = int(candles == 1 or (candles == 2 and candles_dark(sod, tod))) * december
    lit_finale = lit * f.tree
    lit_forest = lit * forest * forest_candles
    lit_many = lit * forest * many_candles
    out = {L.VIS_FOREST: forest, L.VIS_CANDLES: lit, L.VIS_FIN_CANDLES: lit_finale, L.VIS_FOREST_CANDLES: lit_forest, L.VIS_MANY_CANDLES: lit_many}
    out.update(flame_cells(sod, lit, lit_finale, flicker, lit_forest, lit_many))
    return out


def haze_cells(haze: int = 1):
    """The camera's fog distances the director writes each frame (the Depth haze checkbox): the faint haze, or far out of sight."""
    near, far = L.HAZE_ON if haze else L.HAZE_OFF
    return {L.FOG_NEAR_MBX: near, L.FOG_FAR_MBX: far, L.C_FOGN: near, L.C_FOGF: far}      # the last two: read back from the engine


def _smooth(x: float) -> float:
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def tod_amounts(sod: float, mode: int = L.TOD_DUSK):
    """(day, night) amounts of the Time of day setting: light l is 0 at night and 1 by day (from the clock for Follow the clock), 0.5, the
    blue hour, for Dusk; day = max(0, 2 l - 1), night = max(0, 1 - 2 l)."""
    clock = _smooth((sod - L.TOD_RISE) / L.TOD_FADE) * (1 - _smooth((sod - L.TOD_FALL) / L.TOD_FADE))
    light = {L.TOD_CLOCK: clock, L.TOD_DAY: 1.0, L.TOD_NIGHT: 0.0}.get(mode, 0.5)
    return max(0.0, 2 * light - 1), max(0.0, 1 - 2 * light)


def tod_opacity(sod: float, mode: int = L.TOD_DUSK):
    """actor name -> the opacity the director writes for it."""
    d, n = tod_amounts(sod, mode)
    return {'TodSkyDay': d, 'TodSkyNight': n, 'TodVeilDay': d * L.VEIL_DAY_ALPHA, 'TodVeilNight': n * L.VEIL_NIGHT_ALPHA}


def tod_cells(sod: float, mode: int = L.TOD_DUSK):
    d, n = tod_amounts(sod, mode)
    return {L.VIS_TOD_SKY_DAY: int(d > 0), L.VIS_TOD_VEIL_DAY: int(d > 0), L.VIS_TOD_SKY_NIGHT: int(n > 0), L.VIS_TOD_VEIL_NIGHT: int(n > 0)}


def poses(f: Frame, sod: float):
    """The actor writes the director makes for frame f: name -> (x, y, z, heading_rev) or visibility cells."""
    out = {}
    for d in range(1, 25):
        hx, hy, hz = L.plaque_hinge(d)
        heading = L.OPEN_REV * f.swing[d] + (f.shake if d == f.focus else 0.0)
        out[f'Plaque{d:02}'] = (hx, hy, hz, heading)
        c = L.plaque_centre(d)
        out[f'Surprise{d:02}'] = (*L.surprise_pos(d), math.fmod(sod * 0.1, 1.0))
    fc = L.plaque_centre(f.focus if f.focus else 1)
    out['Focus'] = (fc[0], fc[1] - 0.2, fc[2] + 1.6, 0.0)
    out['Lock'] = (fc[0] + 0.8, fc[1] - 0.3, fc[2] + 0.8, 0.0)
    out['cs_wide'] = (*f.eye, 0.0)
    out['LookAt'] = (*f.look, 0.0)
    # The veils follow the engine's actual Camera actor, which can lag behind
    # f.eye (the requested shot); its position is not part of this model.
    cells = {}
    for d in range(1, 25):
        cells[L.VIS_SURPRISE0 + d - 1] = f.surprise[d]
        cells[L.VIS_WINDOWS0 + d - 1] = f.windows[d]
    cells[L.VIS_FOCUS] = 1 if f.focus else 0
    cells[L.VIS_LOCK] = f.lock
    cells[L.VIS_CARD] = f.card
    cells[L.VIS_TREE] = f.tree
    cells.update(candle_cells(f, sod))
    cells.update(tod_cells(sod))
    return out, cells


def screen(eye, look, p):
    """Normalised screen position (-1..1 across and up) of point p, at the engine's view: 60 degrees vertical, 16:9
    (the device logs VIEW hfov=91.5 vfov=60.0 surface=1920x1080, the same as the desktop)."""
    f = [look[i] - eye[i] for i in range(3)]
    n = math.sqrt(sum(v * v for v in f)); f = [v / n for v in f]
    r = [f[1], -f[0], 0.0]; rn = math.hypot(r[0], r[1]); r = [v / rn for v in r]
    u = [r[1] * f[2] - r[2] * f[1], r[2] * f[0] - r[0] * f[2], r[0] * f[1] - r[1] * f[0]]
    d = [p[i] - eye[i] for i in range(3)]
    z = sum(d[i] * f[i] for i in range(3))
    tv = math.tan(math.radians(30))
    return sum(d[i] * r[i] for i in range(3)) / (z * tv * 16 / 9), sum(d[i] * u[i] for i in range(3)) / (z * tv)


def wide_margin() -> float:
    """The largest |screen coordinate| of any building corner in the wide shot over a whole cycle of each automatic path (Still,
    Drift and Orbit; the tour pass and the user's steering leave the set on purpose)."""
    worst = 0.0
    for mode in (L.CAM_STILL, L.CAM_DRIFT, L.CAM_ORBIT):
        for k in range(361):
            eye, look = wide_cam(k * 0.2, mode=mode)
            for n in range(1, 25):
                x, y, z = L.building_origin(n)
                w, d, h, _ = L.BODY[n]
                for px in (x - w / 2, x + w / 2):
                    for pz in (z, z + h + L.ROOF_RISE.get(n, 0.0)):
                        a, b = screen(eye, look, (px, y - d / 2, pz))
                        worst = max(worst, abs(a), abs(b))
    return worst


# ---------------------------------------------------------------- self-test (plan Verification 2)
def selftest() -> int:
    fails = []

    def check(what, got, want):
        if got != want:
            fails.append(f'{what}: got {got!r}, want {want!r}')

    for (y, m, d) in ((2000, 1, 1), (2026, 11, 30), (2026, 12, 1), (2026, 12, 24), (2026, 12, 31), (2027, 1, 1), (2028, 2, 29), (2099, 12, 31)):
        check(f'round trip {y}-{m}-{d}', civil_from_day(day_number(y, m, d)), (y, m, d))
    check('2000-01-01 is day 0', day_number(2000, 1, 1), 0)
    check('2026-01-01 is 9497 (lava lamp CLOCK_SET_DAY)', day_number(2026, 1, 1), 9497)
    for (date, want) in (((2026, 11, 30), 0), ((2026, 12, 1), 1), ((2026, 12, 23), 23), ((2026, 12, 24), 24),
                         ((2026, 12, 25), 24), ((2026, 12, 31), 24), ((2027, 1, 1), 0), ((2028, 2, 29), 0), ((2028, 12, 9), 9)):
        check(f'eligible {date}', eligible(day_number(*date)), want)
    # A time-zone shift across midnight is a different WALL_DAY: the engine latches day and time together, so the
    # model only has to agree with whatever day it is given.
    # Dream: never a future door, and the new door is revealed in the first cycle after midnight.
    d8, d9 = day_number(2026, 12, 8), day_number(2026, 12, 9)
    for day, n in ((d8, 8), (d9, 9)):
        for t in range(0, 86400, 7):
            f = dream(day, t + 0.25)
            bad = [d for d in range(n + 1, 25) if f.swing[d] > 0 or f.surprise[d]]
            if bad:
                fails.append(f'dream day {n} t={t}: future doors {bad} shown')
                break
    revealed = any(dream(d9, t).swing[9] > 0.99 for t in range(0, int(9 * L.PACE + L.HOLD_END)))
    check('door 9 revealed in the first cycle of 9 Dec', revealed, True)
    f = dream(d9, 0.1)
    check('9 Dec 00:00:00.1: door 9 still shut', f.swing[9], 0.0)
    check('9 Dec 00:00:00.1: door 8 closing from open', f.swing[8] > 0.9, True)
    check('outside December: card shown', dream(day_number(2026, 11, 30), 100).card, 1)
    check('24 Dec: tree shown', dream(day_number(2026, 12, 24), 5000).tree, 1)
    # App: launch state, focus graph, open, close, shake
    def tap(app, day_, t_, bits):
        app.step(day_, t_, 1 / 60, bits)
        return app.step(day_, t_, 1 / 60, 0)

    a = App()
    day = day_number(2026, 12, 12)
    f = a.step(day, 64800, 1 / 60, 0)
    check('launch focus = today', f.focus, 12)
    check('D6: door 11 open at launch', f.swing[11], 1.0)
    check('D6: door 12 shut at launch', f.swing[12], 0.0)
    a.step(day, 64800, 1 / 60, L.BTN_A)
    check('Select acts on release, not on press', a.phase, L.PH_WIDE)
    f = a.step(day, 64800, 1 / 60, 0)
    check('Select on 12 starts the fly-in', a.phase, L.PH_IN)
    t = 0.0
    while a.phase != L.PH_OPEN and t < 5:
        a.step(day, 64800, 1 / 60, 0); t += 1 / 60
    for _ in range(120):
        f = a.step(day, 64800, 1 / 60, 0)
    check('door 12 swung open', f.swing[12], 1.0)
    check('surprise 12 visible', f.surprise[12], 1)
    tap(a, day, 64800, L.BTN_A)
    check('Select again closes the close-up', a.phase, L.PH_OUT)
    for _ in range(200):
        f = a.step(day, 64800, 1 / 60, 0)
    check('back in the wide shot', a.phase, L.PH_WIDE)
    check('door 12 stays open', f.swing[12], 1.0)
    a.step(day, 64800, 1 / 60, L.BTN_RIGHT); a.step(day, 64800, 1 / 60, 0)
    f = tap(a, day, 64800, L.BTN_A)
    check('Select on future door 13 shakes', a.phase, L.PH_SHAKE)
    check('lock shown on 13', f.lock, 1)
    for _ in range(40):
        a.step(day, 64800, 1 / 60, 0)
    check('shake ends', a.phase, L.PH_WIDE)
    a.step(day, 64800, 1 / 60, L.BTN_UP); a.step(day, 64800, 1 / 60, 0)
    check('Up from 13 goes to 5', a.focus, 5)
    a.step(day, 64800, 1 / 60, L.BTN_UP); a.step(day, 64800, 1 / 60, 0)
    check('Up from 5 stays', a.focus, 5)
    a.step(day, 64800, 1 / 60, L.BTN_LEFT | L.BTN_RIGHT)
    a.step(day, 64800, 1 / 60, L.BTN_LEFT)          # held: no new edge
    check('held button does not repeat', a.focus, 4)
    # auto close after 12 s
    b = App(); b.step(day, 0, 1 / 60, 0); tap(b, day, 0, L.BTN_A)
    for _ in range(int((L.T_FLY + L.T_SWING + L.T_HOLD_MAX + 0.5) * 60)):
        b.step(day, 0, 1 / 60, 0)
    check('close-up closes itself after 12 s', b.phase in (L.PH_OUT, L.PH_WIDE), True)
    c = App(); f = tap(c, day_number(2026, 11, 30), 0, L.BTN_A)
    check('outside December: Select does nothing', c.phase, L.PH_WIDE)
    check('outside December: no focus marker', f.focus, 0)
    m = wide_margin()
    check(f'wide shot keeps every building in frame over the drift (worst {m:.3f})', m <= 0.92, True)
    h = App(); h.step(day, 0, 1 / 60, 0)
    for _ in range(70):                                  # held 70 frames (> 1 s): the settings form's, not ours
        h.step(day, 0, 1 / 60, L.BTN_A)
    h.step(day, 0, 1 / 60, 0)
    check('a long press of OK does not open a door', h.phase, L.PH_WIDE)
    for line in fails:
        print('FAIL', line)
    print(f'timeline selftest: {"FAIL" if fails else "PASS"} ({len(fails)} failures)')
    return 1 if fails else 0


if __name__ == '__main__':
    if '-h' in sys.argv or '--help' in sys.argv:
        print(__doc__)
        sys.exit(0)
    if '--selftest' in sys.argv:
        sys.exit(selftest())
    print(__doc__)
