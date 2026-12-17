"""Advent 24 Buildings: the set's numbers, shared by timeline.py, forth.py and generate.py.

docs/plans/2026-12-01-advent-24-buildings.md. Metres, WF axes (X right, Y depth away from the camera, Z up).
Door n (1-24): back terrace 1-8, middle 9-16, front 17-24, left to right (D1). Every plaque is on its building's
front (-Y) face, hinged on its left edge. Mailbox cells and the camera rig live here too, so the director and the
reference model can never disagree about them.
"""
from __future__ import annotations

import math
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from inspect_shots import SHOTS  # noqa: E402

# ---------------------------------------------------------------- the set
ROWS = ((26.0, 12.0), (13.0, 6.0), (0.0, 0.0))     # (y, ground z) of the back, middle and front terraces
COLW = 10.4                                         # column spacing
TERRACE_DEPTH = 9.0

# Grey-box building bodies (width, depth, height, plaque height above ground), one per door, after the mockup's
# 24 kinds; Phase 1 replaces the boxes with the modelled buildings at the same footprints and plaque points.
BODY = {
    1: (6.5, 5.0, 4.4, 2.5), 2: (8.4, 5.0, 6.0, 3.23), 3: (8.4, 5.0, 4.87, 4.06), 4: (7.6, 5.0, 6.61, 4.33),
    5: (5.0, 5.0, 10.0, 5.4), 6: (7.6, 5.0, 6.08, 4.07), 7: (6.6, 5.0, 4.72, 3.89), 8: (8.0, 6.0, 6.76, 4.16),
    9: (7.5, 5.0, 6.9, 4.65), 10: (7.0, 5.0, 6.0, 4.38), 11: (7.0, 5.0, 6.4, 2.43), 12: (8.0, 6.0, 6.82, 4.47),
    13: (6.4, 6.0, 5.86, 3.55), 14: (6.4, 5.0, 5.44, 3.01), 15: (6.0, 6.0, 5.0, 3.35), 16: (6.6, 5.0, 5.0, 2.6),
    17: (8.0, 6.0, 8.0, 5.04), 18: (6.2, 5.0, 4.6, 2.6), 19: (9.0, 6.0, 9.0, 6.62), 20: (4.4, 4.4, 7.5, 4.1),
    21: (9.0, 6.0, 6.8, 4.56), 22: (7.6, 5.0, 6.4, 3.2), 23: (3.8, 3.8, 11.0, 3.2), 24: (9.0, 6.0, 4.8, 3.26),
}
# Fitted fronts (fronts.py, plan 2026-12-03-advent-building-detail.md): BODY's h is the eave line for these doors, ROOF_RISE
# is how far the roof peaks above it, and ph puts the plaque on the painted medallion of the art.
ROOF_RISE = {1: 0.65, 2: 0.7, 3: 2.14, 4: 0.99, 6: 2.4, 7: 1.88, 8: 1.24, 9: 0.54, 10: 0.7, 11: 0.7, 12: 1.18, 13: 2.3, 14: 0.96, 15: 2.7, 17: 0.7, 19: 0.7, 21: 0.7, 22: 2.1, 24: 1.57}
CHIMNEY_DZ = {7: 2.7, 18: 3.6}    # a chimney's top above the eave line; the default 2.0 suits the flat-topped boxes (18's gable is 2.8 high and buried it)


def smoke_dz(n: int) -> float:
    """Where a chimney's smoke starts above the eave line."""
    return CHIMNEY_DZ.get(n, 2.0) + 0.2


PLAQUE_R = 0.85
OPEN_REV = -0.30                  # the plaque's heading when fully open: the free edge swings toward the camera (-Y)


def door_row_col(n: int):
    return (n - 1) // 8, (n - 1) % 8


def building_origin(n: int):
    """Ground centre of door n's building."""
    r, c = door_row_col(n)
    y, z = ROWS[r]
    return ((c - 3.5) * COLW, y, z)


def plaque_hinge(n: int):
    """The plaque actor's origin: its hinge, on the left edge of the plaque, just proud of the front face."""
    x, y, z = building_origin(n)
    w, d, h, ph = BODY[n]
    return (x - PLAQUE_R, y - d / 2 - 0.08, z + ph)


def plaque_centre(n: int):
    hx, hy, hz = plaque_hinge(n)
    return (hx + PLAQUE_R, hy, hz)


def surprise_pos(n: int):
    """The placeholder surprise: centred in the niche, in front of the wall, behind where the shut plaque hangs."""
    cx, cy, cz = plaque_centre(n)
    return (cx, cy - 0.30, cz)


# ---------------------------------------------------------------- the camera rig
# The engine draws every view at 60 degrees vertical (gfx/authored_view.hp; a camshot's FOV is not read), so
# 16:9 is about 91.5 degrees across. The wide shot looks down about 25 degrees from 46 m in front of the front row,
# far enough that the front row's 92 m fits across with the drift (first engine capture, 2026-12-02: from 31 m the
# outer columns were cut off).
WIDE_EYE = (0.0, -46.0, 30.0)
WIDE_LOOK = (0.0, 12.0, 5.0)
DRIFT_X, DRIFT_Z, DRIFT_LOOK_X = 4.0, 1.5, 3.0        # metres
HAZE_ON, HAZE_OFF = (110.0, 250.0), (900.0, 1000.0)    # the camera's fog near and far (m): the faint depth haze, and none (Depth haze checkbox)
FOG_NEAR_MBX, FOG_FAR_MBX = 1937, 1938
C_FOGN, C_FOGF = 596, 597                             # director cells: the fog distances read back from the engine after they are written (the proof they took effect)                # the system mailboxes (mailbox.inc) the director writes them to
WINDMILL_PERIOD = 10                                   # seconds a turn of the windmill's sails (it was 30: slow enough to look stuck; Will, 2026-12-04); divides 3600
DRIFT_PX, DRIFT_PZ = 30.0, 36.0                       # periods, seconds: both divide 3600, so the director can use
                                                      # the second of the hour (exact in float32) instead of the second of the day
CLOSE_OFFSET = (3.6, -8.2, 1.6)                       # three-quarter close-up eye, from the plaque centre (front right)
CLOSE_LOOK = (-0.4, 0.0, 0.3)
ARC_IN, ARC_OUT = 10.0, -8.0                          # sideways bow of the fly-in and fly-out, metres
T_FLY, T_SWING, T_HOLD_MAX, T_SHAKE = 2.5, 1.5, 12.0, 0.4
# Holding OK for 1 s opens the engine's Level Settings form (engine/runtime_property_host.cpp, Host::gesture), so the
# level acts on Select only when a press is released sooner: a long press stays the form's. The form stops the level on
# the very frame that completes its second, so the level has counted one frame less, and a frame counts for 0.2 s at most:
# it must give up by 0.8 s. At 1.0 it took the OK that opened the form for a short press and flew to a door on closing it.
T_SETTINGS_HOLD = 0.75
PACE, HOLD_END, T_CLOSE = 20.0, 60.0, 2.0             # Dream: one slot per door, the final hold, the cycle's close

# ---------------------------------------------------------------- camera motion and steering (plan 2026-12-03-advent-camera.md)
# Camera motion setting: 0 Still, 1 Drift (the old slide, now an arc of 8 m), 2 Orbit, 3 Orbit and tour (the default).
CAM_STILL, CAM_DRIFT, CAM_ORBIT, CAM_TOUR = 0, 1, 2, 3
ORBIT_R = WIDE_EYE[1] and (WIDE_LOOK[1] - WIDE_EYE[1])  # metres from the look point to the eye across the ground: 58
ORBIT_DEG, ORBIT_PERIOD = 30.0, 72.0                  # the orbit sweeps +-30 degrees over 72 s (divides 3600: exact in float32)
DRIFT_DEG = math.degrees(math.asin(DRIFT_X / ORBIT_R))  # Drift is the same arc, 4 m either side (3.95 degrees), over DRIFT_PX
TOUR_PERIOD, TOUR_LEN, TOUR_RAMP = 90.0, 26.0, 4.0    # a pass every 90 s (divides 3600), 26 s long, eased in and out over 4 s
TOUR_X, TOUR_EYE_Y, TOUR_EYE_Z = 52.0, -17.0, 7.0     # the pass runs along the front shelf, low and close
TOUR_LOOK_DX, TOUR_LOOK_Y, TOUR_LOOK_Z = 10.0, 8.0, 5.0
APP_IDLE = 60.0                                       # the app starts a tour pass after 60 s without a key
# Holding a direction steers the wide shot: the camera turns round the look point and moves in and out.
HOLD_START = 0.5                                      # seconds before a hold steers (a tap still moves the door focus)
STEER_AZ_MAX = 40.0 / 360.0                           # revolutions
STEER_AZ_RATE = 15.0 / 360.0                          # revolutions a second
STEER_D_MIN, STEER_D_MAX, STEER_D_RATE = -36.0, 12.0, 9.0   # metres from the usual distance (22 m to 70 m), metres a second
STEER_TILT = 0.3                                      # metres of eye height per metre of dolly: coming in lowers the eye
RETURN_DELAY, RETURN_AZ_RATE, RETURN_D_RATE = 4.0, 12.0 / 360.0, 7.0   # after release: seconds, then the glide back
CLOSE_ARC_DEG, CLOSE_PUSH, T_ARC = 12.0, 0.12, 14.0    # the close-up swings +-12 degrees round the plaque and pushes in 12 % over 14 s (eased)
HOLD_RAMP, RETURN_RAMP = 0.6, 1.0                     # the steer and the glide back ease in over these many seconds (no jerk at the start)


# ---------------------------------------------------------------- Inspect houses (plan 2026-12-17-advent-inspect-houses.md)
# With the setting on, OK flies to a house and stays there. inspect_shots.py, written by find_inspect_shots.py, has the clear camera place of
# every view of every house: degrees round to the right, degrees up and metres from the point it looks at.
INSPECT_VIEWS = ('whole', 'door', 'left', 'right', 'roof')
VIEW_DOOR, VIEW_ROOF = 1, 4
INSPECT_LOOK = 0.5, 0.8                               # how far up the house a view looks, and the roof view (the door view looks at the plaque)
HOP_MIN, HOP_MAX, HOP_SPEED = 1.2, 2.5, 20.0          # seconds a flight takes, at least and at most, and metres a second between them
HOP_LIFT0, HOP_LIFT, HOP_LIFT_MAX = 2.0, 0.35, 14.0   # the eye rises over what is between: metres, metres more per metre between the two points looked at, and the most
INSPECT_AZ_MAX, INSPECT_AZ_RATE = 110.0 / 360.0, 40.0 / 360.0          # a held Left or Right: revolutions from straight on, and a second
INSPECT_ZOOM_MIN, INSPECT_ZOOM_MAX, INSPECT_ZOOM_RATE = -0.6, 0.8, 0.5  # a held Up or Down: parts of the view's distance, and a second
T_SHUT = 1.0                                          # the door view shuts the door, so it shows on its painted ring


def inspect_top(n: int) -> float:
    """The height of house n's top above its ground."""
    return SHOTS[n][0]


def inspect_look(n: int, view: int):
    """The point a view of house n looks at."""
    if view == VIEW_DOOR:
        return plaque_centre(n)
    x, y, z = building_origin(n)
    return (x, y, z + INSPECT_LOOK[view == VIEW_ROOF] * inspect_top(n))


def inspect_packed(n: int, view: int) -> int:
    """A view's place as one whole number the director can hold: degrees round + 180, degrees up (7 bits), decimetres away (8 bits)."""
    az, el, dist = SHOTS[n][1][INSPECT_VIEWS[view]][:3]
    tenths = round(dist * 10)
    assert -180 <= az < 180 and 0 <= el < 90 and 0 < tenths < 256 and az == int(az) and el == int(el)
    return ((az + 180) * 128 + el) * 256 + tenths


# ---------------------------------------------------------------- mailbox cells (the level's user mailboxes)
VIS_SURPRISE0 = 300            # 300..323: door n's surprise is visible
VIS_WINDOWS0 = 330             # 330..353: door n's building windows are lit
VIS_FOCUS, VIS_LOCK, VIS_CARD, VIS_TREE = 360, 361, 362, 363
SNOW_CELL0, SNOW_GROUPS = 370, 8  # Cloudgate Gompa's eight drifting flake groups
SMOKE_DOORS = (1, 7, 18, 24)
VIS_TRAIN = 378
# The texture settings (Level Settings checkboxes): each look has a textured actor shown while its checkbox is on and a
# plain twin shown while it is off. The director writes both cells every frame (forth.look_words). The painted facades
# also need their lit layer and the plain lit windows, per door, because those follow the door's own window light.
LOOKS = ('terrace_snow', 'terrace_stone', 'river_ice', 'bank_snow', 'roofs', 'wood_sides', 'plaster_sides', 'facades')
VIS_LOOK0 = 380                # 380..387: the textured actor of each look is visible
VIS_LOOK_PLAIN0 = 390          # 390..397: its plain twin is visible
VIS_FACADE_LIT0 = 1020         # 1020..1043: door n's painted lit facade (its window light, with the facades on). It was 400..423, and the desktop
                               # engine's arcade HUD reads mailbox 420 as GAME OVER: door 21's lit windows drew it over the level
VIS_PLAIN_WIN0 = 430           # 430..453: door n's plain lit windows (its window light, with the facades off)
VIS_DETAIL = 398               # the Building detail checkbox: the window relief and the other modelled extras are drawn
VIS_DETAIL0 = 980              # 980..1003: per-building detail, controlled by distance LOD
VIS_SIDE0, VIS_SIDE_LIT0 = 1068, 1092    # 1068..1091: door n's painted side walls (its detail, with the painted facades on); 1092..1115: their lit windows
DETAIL_LOD_DISTANCE = 97.0     # keep full detail wherever the camera goes at its usual distance, to both ends of the steering (94.4 m); it was 90,
                               # and the houses at the far end lost their side walls and frames while the orbit passed
DETAIL_LOD_HYSTERESIS = 2.0    # metres either side of the cutoff
# The forest and the candles (docs/plans/2026-12-04-advent-candles-and-time-of-day.md): three visibility cells for the static meshes
# and one cell for each pose of each flame class. The flames of every tree are split over FLAME_CLASSES classes, a candle k in
# class k % FLAME_CLASSES, and each class flickers on its own phase; the finale tree's flames are one more class.
VIS_CANDLES, VIS_FOREST, VIS_FIN_CANDLES, VIS_FOREST_CANDLES, VIS_MANY_CANDLES = 455, 456, 457, 458, 459
FLAME0 = 500                   # 500 + 2 c + (pose - 1) for class c: 0..FLAME_CLASSES - 1 the hero trees', FLAME_CLASSES the finale tree's, and
FLAME_CLASSES = 8              # FOREST_CLASS0 .. FLAME_CLASS_COUNT - 1 the forest trees' (their own Forest candles checkbox)
FOREST_FLAME_CLASSES = 4
FOREST_CLASS0 = FLAME_CLASSES + 1
MANY_FLAME_CLASSES = 4        # the many-candles trees' flames (More forest candles, their own checkbox)
MANY_CLASS0 = FOREST_CLASS0 + FOREST_FLAME_CLASSES
FLAME_CLASS_COUNT = MANY_CLASS0 + MANY_FLAME_CLASSES
FLAME_RATES = (2.3, 3.7)       # revolutions a second: whole cycles in a minute (138 and 222), so the flicker is continuous at the wrap
FLAME_PHASE = 0.618034         # class c has phase frac(c * FLAME_PHASE)
# Time of day (docs/plans/2026-12-04-advent-candles-and-time-of-day.md): a day and a night sky layer over the blue-hour sky, blended by the
# engine's per-actor opacity (mailbox OPACITY_CELL, as the cuckoo village's sky), and a day and a night veil, small cubes that follow the
# camera, which lighten or darken everything it sees. A layer is only drawn (its visibility cell) while its opacity is above zero.
VIS_TOD_SKY_DAY, VIS_TOD_SKY_NIGHT, VIS_TOD_VEIL_DAY, VIS_TOD_VEIL_NIGHT = 490, 491, 492, 493
VIS_SKY_STARS, VIS_SKY_MOON_GLOW = 928, 929
# Every star is an actor of its own, Star000 to Star239, in the order the Star count setting adds them; night_sky.py places them, the moon and the halo.
VIS_STAR_TENS0 = 1044          # 1044..1067: ten stars each
SKY_STARS_MAX, SKY_STARS_DEFAULT, SKY_STARS_PER_CELL = 240, 80, 10
SKY_STAR_SIZES = (0.65, 1.0, 1.6)                       # Star size: Small, Medium, Large
STAR_BRIGHT_R, STAR_FAINT_R = (0.7, 0.35), (0.2, 0.1)   # metres from the centre to a point: the least, and the spread above it
SKY_TWINKLE_STRENGTH, SKY_TWINKLE_SPEED = 100, 3        # per cent of the real amount (Natural) or of full brightness a star dims by (Breathe, Sparkle); seconds a twinkle takes
STYLE_NATURAL, STYLE_BREATHE, STYLE_SPARKLE = 0, 1, 2
SKY_TWINKLE_SPREAD = (0.72, 1.28)                       # the quickest and the slowest star's period against that
STAR_RADIUS_K, STAR_RATE_K, STAR_PHASE_K = 0.754878, 0.618034, 0.56984      # star i's share of a range is frac(i * K): spread evenly, unlike its neighbours'
# Natural twinkle: the scintillation that Dravins et al. measured (docs/plans/2026-12-13-advent-night-sky.md, "Natural twinkle", has the sources).
SCINT_POWER = 0.002            # relative intensity variance per Hz below about 30 Hz, for apertures of 2.5 to 5 cm and less, 45 degrees from the zenith
SCINT_EYE_HZ = 15.0            # the naked eye sees nothing faster
SCINT_SATURATES = 70.0         # degrees from the zenith: past this it grows no more
DISPLAY_GAMMA = 2.2            # opacity is blended in display values, and light goes with their 2.2th power
STAR_SINES = 4                 # a star's log brightness is a sum of this many sines of equal size
STAR_SINE_K = (0.618034, 0.754878, 0.56984, 0.819173)         # star i's rate and phase in sine j are frac(i * K[j]) and frac(i * P[j]) of their ranges
STAR_SINE_P = (0.414214, 0.236068, 0.302776, 0.645751)
STAR_SWAY0 = 1200              # 1200..1439: each star's rms in log opacity (star_sway), written at the start
C_STAR_BAND, C_STAR_GAIN, C_STAR_HOUR = 1440, 1441, 1442
SKY_STARS_FLOOR, SKY_MOON_FLOOR = 0.75, 0.95            # Follow the clock: their least opacity from 18:00 to 06:00, while the night sky layer is still fading in or out
SKY_EDGE = 10.0                # seconds they take to appear from 18:00 and to go before 06:00 (Follow the clock), so nothing pops
SKY_GLOW_ALPHA = 0.042         # the opacity of one halo disc under a full moon; it falls with the square root of the lit part
OPACITY_CELL = 3051            # the engine's per-actor material opacity mailbox (actor.cc)
TOD_DUSK, TOD_CLOCK, TOD_DAY, TOD_NIGHT = 0, 1, 2, 3
TOD_RISE, TOD_FALL, TOD_FADE = 19800, 63000, 3600       # light rises 05:30 to 06:30 and falls 17:30 to 18:30 (seconds of the day)
VEIL_DAY_ALPHA, VEIL_NIGHT_ALPHA = 0.25, 0.55
C_CAND, C_FLK, C_FT, C_FX, C_FOR, C_MANY = 900, 901, 902, 903, 904, 905     # director scratch: candles lit, flicker on, second of the minute, a class's x, forest candles lit
C_STARTED, C_FOCUS, C_PREV, C_PHASE, C_TIMER, C_ACTIVE, C_DAY = 600, 601, 602, 603, 604, 605, 606
C_AHOLD = 607                  # seconds Select (OK) has been held: it acts on release of a press under T_SETTINGS_HOLD
C_OPEN0 = 640                  # 640..663: door n has been opened (app)
C_SWING0 = 670                 # 670..693: door n's swing 0..1 this frame (scratch)
C_AZU, C_DSU, C_HL, C_HR, C_HU, C_HD, C_RET, C_IDLE, C_TOURW, C_TWE, C_OPENEND = range(880, 891)   # steering: azimuth and distance offsets, the four holds, release timer, idle, tour weight
C_CT, C_CTI, C_SDT, C_CE = range(891, 895)           # the camera's clock: its smoothed second of the hour, whether it has started, the smoothed frame time, scratch
CAM_SMOOTH, CAM_SNAP = 0.1, 1.0                       # per frame: how far the camera's clock moves towards the wall clock; the gap (s) past which it jumps there
C_TMP0 = 700                   # 700..: scratch

# Inspect houses: the packed places, the tops, the state, and the two ends of the flight (look point, then revolutions round, up, and metres)
C_SHOT0, C_TOP0 = 1450, 1570   # 1450..1569: five views a house; 1570..1593
C_INSP, C_VIEW, C_IAZ, C_IZOOM, C_HOPT, C_LIFT, C_SHUT = range(1594, 1601)     # the setting, the view, the held turn and zoom, a flight's seconds and lift, the door's shutting
C_FROM, C_TO, C_IHOLD, C_ITAP, C_ITMP = 1602, 1608, 1614, 1618, 1622           # 6, 6, 4 (left right up down), 4 and 8 cells

PH_WIDE, PH_IN, PH_OPEN, PH_OUT, PH_SHAKE, PH_INSPECT, PH_LEAVE = range(7)

# Joystick bits (wfsource/source/hal/sjoystic.h): EJ_BUTTONB_A 0, UP 11, DOWN 12, RIGHT 13, LEFT 14
BTN_A, BTN_UP, BTN_DOWN, BTN_RIGHT, BTN_LEFT = 1, 0x0800, 0x1000, 0x2000, 0x4000
# Touch gestures (the phone and tablet host, android/screensaver/src/main/cpp/level_gestures.h) arrive as four spare joystick bits,
# EJ_BUTTONB_E..H: a one-finger drag turns the camera (the scene follows the finger), a two-finger spread or pinch dollies in or out.
# They steer like the held D-pad keys but start at once and ease in over TOUCH_EASE; they never move the door focus.
BTN_TURN_L, BTN_TURN_R, BTN_IN, BTN_OUT = 0x10, 0x20, 0x40, 0x80
TOUCH_EASE = 0.2                                      # seconds a touch steer eases in over (a held D-pad key waits HOLD_START, then HOLD_RAMP)
TOUCH_START = HOLD_START + HOLD_RAMP - TOUCH_EASE     # a touch hold timer starts here: the ramp has TOUCH_EASE left
TOUCH_GAIN = 3.0                                      # a touch dolly is this many times as fast as a held key (Will: "too much motion for too little change")
TOUCH_AZ_GAIN = 6.0                                   # a touch turn is this many times as fast (90 degrees a second; Will: "zoom is ok on both; rotate is too slow on both with touch")
TOUCH_STEER = ((BTN_LEFT, BTN_TURN_L), (BTN_RIGHT, BTN_TURN_R), (BTN_UP, BTN_IN), (BTN_DOWN, BTN_OUT))   # (D-pad key, its touch twin)
TOUCH_RATE = {BTN_LEFT: TOUCH_AZ_GAIN, BTN_RIGHT: TOUCH_AZ_GAIN, BTN_UP: TOUCH_GAIN, BTN_DOWN: TOUCH_GAIN}   # a touch twin's speed against its key


def smooth(u: float) -> float:
    u = max(0.0, min(1.0, u))
    return u * u * (3 - 2 * u)


def star_bright(i: int) -> bool:
    """Whether star i has four points: 32 of the first 80, and one in five of the others (forth.sky_words works it out the same way)."""
    return i % 5 == 0 or (i < SKY_STARS_DEFAULT and i % 5 == 2)


def star_radius(i: int) -> float:
    """Star i's radius in metres at the Medium size."""
    least, spread = STAR_BRIGHT_R if star_bright(i) else STAR_FAINT_R
    return least + spread * (i * STAR_RADIUS_K % 1)


def star_twinkles(i: int, speed: float = SKY_TWINKLE_SPEED) -> int:
    """Star i's twinkles a day. A whole number, so nothing jumps at midnight."""
    slow, fast = (86400 / (SKY_TWINKLE_SPEED * k) for k in reversed(SKY_TWINKLE_SPREAD))
    return int((slow + (fast - slow) * (i * STAR_RATE_K % 1)) * SKY_TWINKLE_SPEED / speed)


def eye_rms(elevation: float) -> float:
    """The rms brightness change the naked eye sees in a star this many degrees up, as a part of its mean. Variance goes as sec(Z)^(11/6) and the
    scintillation slows as sec(Z), which brings that much more of it under the eye's limit."""
    zenith = min(90.0 - elevation, SCINT_SATURATES)
    return math.sqrt(SCINT_POWER * SCINT_EYE_HZ * (math.cos(math.radians(45)) / math.cos(math.radians(zenith))) ** (11 / 6 + 1))


def star_sway(elevation: float) -> float:
    """The same as the standard deviation of the logarithm of a star's opacity (a log-normal factor)."""
    return math.sqrt(math.log(1 + eye_rms(elevation) ** 2)) / DISPLAY_GAMMA


def f32(value: float) -> float:
    return struct.unpack('f', struct.pack('f', value))[0]


def star_cycles(i: int, j: int, speed: float = SKY_TWINKLE_SPEED) -> int:
    """Sine j's cycles an hour in star i. Whole numbers, so nothing jumps at the hour (or at midnight). The sines share out a flat band from 0 to
    sqrt(3) / speed Hz: its rms frequency is one cycle in speed seconds."""
    share = f32(i * f32(STAR_SINE_K[j]))                              # rounded at each step as the director's cells are: a whole number either side of
    share = f32(j + f32(share - math.floor(share)))                   # a step would put a star a full turn out by the end of the hour
    return math.floor(f32(share * f32(f32(round(math.sqrt(3) * 3600 / STAR_SINES, 6)) / speed))) + 1


def star_natural(i: int, second: float, sway: float, strength: float = SKY_TWINKLE_STRENGTH, speed: float = SKY_TWINKLE_SPEED) -> float:
    """Star i's opacity at this second of the hour. A steady value times a log-normal factor, where the steady value is as high as it can be with
    the brightest moment still at 1."""
    total = sum(math.sin(math.tau * (star_cycles(i, j, speed) * second / 3600 + i * STAR_SINE_P[j])) for j in range(STAR_SINES))
    return math.exp(strength / 100 * sway * math.sqrt(2 / STAR_SINES) * (total - STAR_SINES))
