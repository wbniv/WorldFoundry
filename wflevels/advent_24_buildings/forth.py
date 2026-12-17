"""Advent 24 Buildings: the zForth director, written by this generator.

docs/plans/2026-12-01-advent-24-buildings.md. Every word mirrors timeline.py (Dream: `dream`, app: `App.step`, both
then `_finish` and `poses`), so tests/verify_advent_24_buildings_forth.py can run the script in the real zForth VM
and compare its writes with the reference frame by frame.

Guides (docs/level-design-troubleshooting.md): ASCII only, one backslash comment on the first line, no and/or (use
& and |), no <= (use > not), definitions first and the call last. A zForth comparison pushes -1 for true, so flags
are turned into 1/0 with if/else before they are stored or multiplied. The 24 doors are unrolled, their cell
numbers written in. State lives in the level's user mailboxes (layout.py, "mailbox cells").
"""
from __future__ import annotations

import math
import os
import sys
from pathlib import Path
from typing import Dict, List

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'clock_common'))
import layout as L  # noqa: E402
import moon_forth  # noqa: E402
import night_sky  # noqa: E402
import smoke  # noqa: E402

# scratch cells
T0, T1, T2, T3, T4, T5, T6, T7, T8, T9 = range(L.C_TMP0, L.C_TMP0 + 10)
E_A, E_L, E_R, E_U, E_D, RAW = range(L.C_TMP0 + 10, L.C_TMP0 + 16)
C_SOD, C_N, C_DT, C_FOCVIS, C_SHAKE = range(L.C_TMP0 + 20, L.C_TMP0 + 25)
F_VAL, F_LIM = L.C_TMP0 + 30, L.C_TMP0 + 31     # av-fill's own scratch
C_MS, C_H = L.C_TMP0 + 32, L.C_TMP0 + 33        # second of the hour, and the hour in seconds: both exact in float32,
                                                # where the second of the day (to 86400) keeps only about 1/128 s
C_AMBIENT, C_DRIFT, C_LIGHTS, C_PACE = range(L.C_TMP0 + 34, L.C_TMP0 + 38)
C_MODE, C_CTRL = L.C_TMP0 + 38, L.C_TMP0 + 39      # the Camera motion and Camera control settings
CL0, CL1, CL2, CL3 = range(L.C_TMP0 + 40, L.C_TMP0 + 44)   # av-close's scratch
# The texture checkboxes, in layout.LOOKS order, and their defaults (the plain stone fronts ship by default: the textured
# ones hold the Chromecast at 30 fps, docs/plans/2026-12-01-advent-24-buildings.md, "Which ground part").
LOOK_FIELDS = ('Terrace snow texture', 'Terrace stone texture', 'River ice texture', 'Bank snow texture', 'Roof texture',
               'Wood side texture', 'Plaster side texture', 'Painted facades')
LOOK_DEFAULTS = (1, 0, 1, 1, 1, 1, 1, 1)
CAMERA_FIELDS = (('Camera motion', 3, C_MODE), ('Camera control', 1, C_CTRL), ('Inspect houses', 0, L.C_INSP))
DETAIL_FIELD = 'Building detail'      # one checkbox for every modelled extra (window relief and, later, the awning and the pagoda skirts)
FOREST_FIELD, CANDLES_FIELD, FOREST_CANDLES_FIELD, FLICKER_FIELD, TIME_FIELD = 'Forest', 'Candles', 'Forest candles', 'Flicker', 'Time of day'
HAZE_FIELD = 'Depth haze'
STARS_FIELD, TWINKLE_FIELD, MOON_FIELD, GLOW_FIELD = 'Stars', 'Stars twinkle', 'Moon', 'Moon glow'
COUNT_FIELD, SIZE_FIELD, STRENGTH_FIELD, SPEED_FIELD, STYLE_FIELD = 'Star count', 'Star size', 'Twinkle strength', 'Twinkle speed', 'Twinkle style'
STAR_FIELDS = {COUNT_FIELD: L.SKY_STARS_DEFAULT, SIZE_FIELD: 1, STRENGTH_FIELD: L.SKY_TWINKLE_STRENGTH, SPEED_FIELD: L.SKY_TWINKLE_SPEED, STYLE_FIELD: L.STYLE_NATURAL}      # and their defaults
DETAIL_LOD_FIELD = 'Detail LOD'
MANY_CANDLES_FIELD = 'Candles on every forest tree'     # the forest and the candles (candle_words)
# Each setting's number, for the tests and the defaults; the generator reads them from adventsettings.oad.
DEFAULT_FIELDS = {'Time of day': 129, 'Snowfall': 130, 'Ambient motion': 131, 'Depth haze': 132, 'Forest': 133, 'Stars': 136, 'Star count': 137,
                  'Star size': 138, 'Stars twinkle': 139, 'Twinkle strength': 140, 'Twinkle speed': 141, 'Twinkle style': 142, 'Moon': 145,
                  'Moon glow': 146, 'Window lights': 149, 'Candles': 150, 'Forest candles': 151, 'Candles on every forest tree': 152,
                  'Flicker': 153, 'Camera motion': 155, 'Camera drift': 156, 'Camera control': 157, 'Reveal pace': 158, 'Inspect houses': 159, 'Painted facades': 162,
                  'Building detail': 163, 'Detail LOD': 164, 'Roof texture': 165, 'Wood side texture': 166, 'Plaster side texture': 167,
                  'Terrace snow texture': 170, 'Terrace stone texture': 171, 'River ice texture': 172, 'Bank snow texture': 173}
OUT_E, OUT_L = 614, 617          # the camera this frame: eye 614..616, look 617..619
W_E, W_L = 620, 623              # the wide shot
K_E, K_L = 626, 629              # the close-up of the door being revealed
CENTRE0 = 800                    # 800..871: the 24 plaque centres, x y z


def lit(v: float) -> str:
    s = f"{v:.6f}".rstrip('0').rstrip('.')
    return s if s not in ('', '-0') else '0'


def base_words() -> List[str]:
    return [
        ": av@ read-mailbox ;",
        ": av! write-mailbox ;",
        ": av-sm 0 max 1 min dup dup * swap 2 * 3 swap - * ;",
        ": av-mod over over / floor * - ;",
        ": av-b & 0 = if 0 else 1 then ;",
        # ( day -- m d ): civil_from_days, as timeline.civil_from_day (the year is not needed)
        f": av-civil 730425 + dup 146097 / floor 146097 * - dup {T0} av! "
        f"dup 1460 / floor - {T0} av@ 36524 / floor + {T0} av@ 146096 / floor - 365 / floor "
        f"dup 365 * over 4 / floor + swap 100 / floor - {T0} av@ swap - "
        f"dup 5 * 2 + 153 / floor dup 153 * 2 + 5 / floor rot swap - 1 + "
        f"swap dup 10 < if 3 + else 9 - then swap ;",
        ": av-elig av-civil swap 12 = if 24 min else drop 0 then ;",
        # ( val limit -- ): swing of doors 1..limit = val
        ": av-fill " + f"{F_LIM} av! {F_VAL} av! " +
        " ".join(f"{d} {F_LIM} av@ > not if {F_VAL} av@ {L.C_SWING0 + d - 1} av! then" for d in range(1, 25)) + " ;",
        ": av-zero " + " ".join(f"0 {L.C_SWING0 + d - 1} av!" for d in range(1, 25)) + " ;",
    ]


def camera_words() -> List[str]:
    e, k = L.WIDE_EYE, L.WIDE_LOOK
    out = [
        # the wide shot (timeline.wide_cam): the eye turns round the look point; the tour blends towards the front-shelf pass
        f": av-wide {C_DRIFT} av@ if {C_MODE} av@ else 0 then {T0} av! "
        f"{T0} av@ 0 > if {L.C_CT} av@ else 0 then {T1} av! "
        f"{T0} av@ 1 = if {lit(L.DRIFT_DEG / 360.0)} else {T0} av@ 1 > if {lit(L.ORBIT_DEG / 360.0)} else 0 then then {T2} av! "
        f"{T0} av@ 1 > if {lit(L.ORBIT_PERIOD)} else {lit(L.DRIFT_PX)} then {T3} av! "
        f"{T1} av@ {T3} av@ / sin-rev {T4} av! "
        f"{T2} av@ {T4} av@ * {L.C_AZU} av@ + {T5} av! {lit(L.ORBIT_R)} {L.C_DSU} av@ + {T6} av! "
        f"{T5} av@ sin-rev {T6} av@ * {lit(k[0])} + {W_E} av! "
        f"{lit(k[1])} {T5} av@ .25 + sin-rev {T6} av@ * - {W_E + 1} av! "
        f"{T0} av@ 0 > if {T1} av@ {lit(L.DRIFT_PZ)} / sin-rev {lit(L.DRIFT_Z)} * else 0 then {lit(e[2])} + {L.C_DSU} av@ {lit(L.STEER_TILT)} * + {W_E + 2} av! "
        f"{T0} av@ 1 = if {T4} av@ {lit(L.DRIFT_LOOK_X)} * else 0 then {lit(k[0])} + {W_L} av! {lit(k[1])} {W_L + 1} av! {lit(k[2])} {W_L + 2} av! "
        f"{L.C_TWE} av@ 0 > if "
        f"{L.C_CT} av@ {lit(L.TOUR_PERIOD)} av-mod {lit(L.TOUR_LEN)} min {lit(L.TOUR_LEN)} / {T7} av! "
        f"{T7} av@ {lit(2 * L.TOUR_X)} * {lit(-L.TOUR_X)} + {T0} av! "
        f"{W_E} av@ {T0} av@ {W_E} av@ - {L.C_TWE} av@ * + {W_E} av! "
        f"{W_E + 1} av@ {lit(L.TOUR_EYE_Y)} {W_E + 1} av@ - {L.C_TWE} av@ * + {W_E + 1} av! "
        f"{W_E + 2} av@ {lit(L.TOUR_EYE_Z)} {W_E + 2} av@ - {L.C_TWE} av@ * + {W_E + 2} av! "
        f"{W_L} av@ {T0} av@ {lit(L.TOUR_LOOK_DX)} + {W_L} av@ - {L.C_TWE} av@ * + {W_L} av! "
        f"{W_L + 1} av@ {lit(L.TOUR_LOOK_Y)} {W_L + 1} av@ - {L.C_TWE} av@ * + {W_L + 1} av! "
        f"{W_L + 2} av@ {lit(L.TOUR_LOOK_Z)} {W_L + 2} av@ - {L.C_TWE} av@ * + {W_L + 2} av! then ;",
        # the Dream's tour weight comes from the clock: a pass every TOUR_PERIOD seconds, eased in and out
        f": av-tourw-dream {C_DRIFT} av@ if {C_MODE} av@ else 0 then 3 = if "
        f"{L.C_CT} av@ {lit(L.TOUR_PERIOD)} av-mod {T0} av! "
        f"{T0} av@ {lit(L.TOUR_LEN)} < if {T0} av@ {lit(L.TOUR_LEN)} {T0} av@ - min {lit(L.TOUR_RAMP)} / av-sm else 0 then "
        f"else 0 then {L.C_TWE} av! ;",
        # the app's tour weight is the eased state kept by av-steer, and only in the tour mode
        f": av-tourw-app {C_DRIFT} av@ if {C_MODE} av@ else 0 then 3 = if {L.C_TOURW} av@ av-sm else 0 then {L.C_TWE} av! ;",
        # holding a direction in the wide shot turns and dollies the camera; letting go glides back; idle starts the tour
        f": av-steer {L.C_PHASE} av@ {L.PH_WIDE} = {L.C_PHASE} av@ {L.PH_SHAKE} = | if 1 else 0 then {T0} av! "
        + " ".join(f"{RAW} av@ {bit} av-b {RAW} av@ {touch} av-b | {T0} av@ * {C_CTRL} av@ * if {cell} av@ {C_DT} av@ + else 0 then {cell} av! "
                   f"{RAW} av@ {touch} av-b {T0} av@ * {C_CTRL} av@ * if {cell} av@ {lit(L.TOUCH_START)} max {cell} av! then"
                   for (bit, touch), cell in zip(L.TOUCH_STEER, (L.C_HL, L.C_HR, L.C_HU, L.C_HD))) + " "
        + " ".join(f"{cell} av@ {lit(L.HOLD_START)} - {lit(L.HOLD_RAMP)} / av-sm {t} av!"
                   for cell, t in ((L.C_HL, T1), (L.C_HR, T2), (L.C_HU, T3), (L.C_HD, T4))) + " "
        + " ".join(f"{RAW} av@ {touch} av-b if {t} av@ {lit(L.TOUCH_RATE[bit])} * {t} av! then"
                   for (bit, touch), t in zip(L.TOUCH_STEER, (T1, T2, T3, T4))) + " "
        f"{L.C_AZU} av@ {T2} av@ {T1} av@ - {lit(L.STEER_AZ_RATE)} * {L.C_SDT} av@ * + {lit(-L.STEER_AZ_MAX)} max {lit(L.STEER_AZ_MAX)} min {L.C_AZU} av! "
        f"{L.C_DSU} av@ {T4} av@ {T3} av@ - {lit(L.STEER_D_RATE)} * {L.C_SDT} av@ * + {lit(L.STEER_D_MIN)} max {lit(L.STEER_D_MAX)} min {L.C_DSU} av! "
        f"{T1} av@ {T2} av@ + {T3} av@ + {T4} av@ + 0 > if 0 else {T0} av@ 0 = if 0 else {L.C_RET} av@ {C_DT} av@ + then then {L.C_RET} av! "
        f"{L.C_RET} av@ {lit(L.RETURN_DELAY)} - {lit(L.RETURN_RAMP)} / av-sm {T6} av! "
        f"{T6} av@ 0 > if "
        f"{L.C_AZU} av@ {L.C_AZU} av@ 0 {lit(L.RETURN_AZ_RATE)} {T6} av@ * {L.C_SDT} av@ * - max {lit(L.RETURN_AZ_RATE)} {T6} av@ * {L.C_SDT} av@ * min - {L.C_AZU} av! "
        f"{L.C_DSU} av@ {L.C_DSU} av@ 0 {lit(L.RETURN_D_RATE)} {T6} av@ * {L.C_SDT} av@ * - max {lit(L.RETURN_D_RATE)} {T6} av@ * {L.C_SDT} av@ * min - {L.C_DSU} av! then "
        f"{RAW} av@ 0 > {T0} av@ 0 = | if 0 else {L.C_IDLE} av@ {C_DT} av@ + then {L.C_IDLE} av! "
        f"{C_DRIFT} av@ if {C_MODE} av@ else 0 then 3 = {L.C_CT} av@ {lit(L.TOUR_PERIOD)} av-mod {lit(L.TOUR_LEN)} < & "
        f"{L.C_IDLE} av@ {lit(L.APP_IDLE)} < not & {T0} av@ 0 > & if 1 else 0 then {T5} av! "
        f"{T5} av@ {L.C_TOURW} av@ - 0 {C_DT} av@ {lit(L.TOUR_RAMP)} / - max {C_DT} av@ {lit(L.TOUR_RAMP)} / min {L.C_TOURW} av@ + {L.C_TOURW} av! ;",
        # ( n tau -- ): the close-up of door n into K, tau seconds into the hold (timeline.close_cam): the eye swings round the plaque
        # and pushes in, eased; no swing when Camera motion is Still
        f": av-close {CL0} av! 1 - 3 * {CENTRE0} + {CL1} av! "
        f"{C_DRIFT} av@ if {C_MODE} av@ else 0 then 0 > if 1 else 0 then {CL2} av! "
        f"{CL0} av@ {lit(L.T_ARC)} / av-sm {CL0} av! "
        f"{CL0} av@ 2 * 1 - {lit(L.CLOSE_ARC_DEG / 360.0)} * {CL2} av@ * {CL3} av! "
        f"1 {lit(L.CLOSE_PUSH)} {CL0} av@ * {CL2} av@ * - {CL0} av! "
        f"{CL1} av@ av@ {lit(L.CLOSE_OFFSET[0])} {CL3} av@ .25 + sin-rev * {lit(L.CLOSE_OFFSET[1])} {CL3} av@ sin-rev * - {CL0} av@ * + {K_E} av! "
        f"{CL1} av@ 1 + av@ {lit(L.CLOSE_OFFSET[0])} {CL3} av@ sin-rev * {lit(L.CLOSE_OFFSET[1])} {CL3} av@ .25 + sin-rev * + {CL0} av@ * + {K_E + 1} av! "
        f"{CL1} av@ 2 + av@ {lit(L.CLOSE_OFFSET[2])} {CL0} av@ * + {K_E + 2} av! "
        f"{CL1} av@ av@ {lit(L.CLOSE_LOOK[0])} + {K_L} av! {CL1} av@ 1 + av@ {lit(L.CLOSE_LOOK[1])} + {K_L + 1} av! "
        f"{CL1} av@ 2 + av@ {lit(L.CLOSE_LOOK[2])} + {K_L + 2} av! ;",
        ": av-cam-w " + " ".join(f"{W_E + i} av@ {OUT_E + i} av!" for i in range(6)) + " ;",
        ": av-cam-k " + " ".join(f"{K_E + i} av@ {OUT_E + i} av!" for i in range(6)) + " ;",
    ]
    for name, src, dst, arc in (("av-fly-in", W_E, K_E, L.ARC_IN), ("av-fly-out", K_E, W_E, L.ARC_OUT)):
        parts = [f": {name} av-sm {T1} av! {T1} av@ .5 * sin-rev {lit(arc)} * {T2} av!"]
        for i in range(6):
            parts.append(f"{src + i} av@ {dst + i} av@ {src + i} av@ - {T1} av@ * +")
            if i == 0:
                parts.append(f"{T2} av@ +")
            if i == 2:
                parts.append(f"{T2} av@ abs .3 * +")
            parts.append(f"{OUT_E + i} av!")
        out.append(" ".join(parts) + " ;")
    return out


def start_words() -> List[str]:
    centres = " ".join(f"{lit(v)} {CENTRE0 + 3 * (d - 1) + i} av!" for d in range(1, 25) for i, v in enumerate(L.plaque_centre(d)))
    opens = " ".join(f"{d} {C_N} av@ < if 1 else 0 then {L.C_OPEN0 + d - 1} av!" for d in range(1, 25))
    shots = " ".join(f"{L.inspect_packed(d, v)} {L.C_SHOT0 + 5 * (d - 1) + v} av!" for d in range(1, 25) for v in range(len(L.INSPECT_VIEWS)))
    tops = " ".join(f"{lit(L.inspect_top(d))} {L.C_TOP0 + d - 1} av!" for d in range(1, 25))
    return [f": av-start-inspect {shots} {tops} ;",
            f": av-start av-start-inspect {centres} {opens} {C_N} av@ 1 max {L.C_FOCUS} av! 0 {L.C_PHASE} av! 0 {L.C_TIMER} av! "
            f"0 {L.C_ACTIVE} av! 0 {L.C_PREV} av! 0 {L.C_AHOLD} av! 1 {L.C_STARTED} av! ;"]


def clock_words(ix: Dict[str, int], fields: Dict[str, int]) -> List[str]:
    settings = ' '.join(f"{ix['AdventSettings']} {fields[name]} property@ if else drop {default} then {cell} av!"
                        for name, default, cell in (('Ambient motion', 1, C_AMBIENT), ('Camera drift', 1, C_DRIFT),
                                                    ('Window lights', 1, C_LIGHTS), ('Reveal pace', 20, C_PACE)) + CAMERA_FIELDS)
    return [
            # The camera's clock (timeline.App._camclock): the wall clock is sampled when each frame starts, but frames are shown at the display's
            # steady pace, so the samples are unevenly spaced against it (12, 15 and 23 ms apart on the tablet, measured from its recording) and
            # a steady pan steps unevenly. The camera runs on a clock that moves a tenth of the way to the wall clock each frame, and the
            # steering on a smoothed frame time; a jump of more than a second (start, a clock change) snaps.
            f": av-cam-time {C_MS} av@ {L.C_CT} av@ - 1800 + 3600 av-mod 1800 - {L.C_CE} av! "
            f"{L.C_CTI} av@ 0 = {L.C_CE} av@ dup 0 < if negate then {lit(L.CAM_SNAP)} > | if "
            f"{C_MS} av@ {L.C_CT} av! {C_DT} av@ {L.C_SDT} av! 1 {L.C_CTI} av! "
            f"else {L.C_CT} av@ {L.C_CE} av@ {lit(L.CAM_SMOOTH)} * + 3600 av-mod {L.C_CT} av! "
            f"{L.C_SDT} av@ {C_DT} av@ {L.C_SDT} av@ - {lit(L.CAM_SMOOTH)} * + {L.C_SDT} av! then ;",
            f": av-clock INDEXOF_WALL_HOUR av@ 3600 * {C_H} av! INDEXOF_WALL_MINUTE av@ 60 * INDEXOF_WALL_SECOND av@ + {C_MS} av! "
            f"{C_H} av@ {C_MS} av@ + {C_SOD} av! "
            f"INDEXOF_WALL_DAY av@ av-elig {C_N} av! INDEXOF_DELTA_TIME av@ {C_DT} av! av-cam-time 0 {C_FOCVIS} av! 0 {C_SHAKE} av! {settings} ;"]


def look_words(ix: Dict[str, int], fields: Dict[str, int]) -> List[str]:
    """Show each look's textured actor while its checkbox is on and its plain twin while it is off (layout.LOOKS)."""
    assert len(L.LOOKS) == len(LOOK_FIELDS) == len(LOOK_DEFAULTS)
    steps = [f"{ix['AdventSettings']} {fields[name]} property@ if else drop {default} then "
             f"dup {L.VIS_LOOK0 + i} av! 1 swap - {L.VIS_LOOK_PLAIN0 + i} av!"
             for i, (name, default) in enumerate(zip(LOOK_FIELDS, LOOK_DEFAULTS))]
    steps.append(f"{ix['AdventSettings']} {fields[DETAIL_FIELD]} property@ if else drop 1 then {L.VIS_DETAIL} av!")
    face = L.LOOKS.index('facades')
    for d in range(1, 25):      # a door's lit windows are the painted lit layer with the facades on, the plain windows off
        lit = L.VIS_WINDOWS0 + d - 1
        steps.append(f"{lit} av@ {L.VIS_LOOK0 + face} av@ * {L.VIS_FACADE_LIT0 + d - 1} av! "
                     f"{lit} av@ {L.VIS_LOOK_PLAIN0 + face} av@ * {L.VIS_PLAIN_WIN0 + d - 1} av!")
    return [": av-looks " + " ".join(steps) + " ;"]


def dream_words() -> List[str]:
    P, HE, TC, TF = L.PACE, L.HOLD_END, L.T_CLOSE, L.T_FLY
    return [
        # slot k of cycle T3 at phase T4; u = T6, door = T7, t0 = T8
        f": av-dream-slot {T4} av@ {T5} av@ {C_PACE} av@ * - {T6} av! {T5} av@ 1 + {T7} av! 0 {T8} av! "
        f"{T5} av@ 0 = if "
        f"  {C_SOD} av@ {T3} av@ < if INDEXOF_WALL_DAY av@ 1 - av-elig else {C_N} av@ then {T0} av! "
        f"  1 {T6} av@ {lit(TC)} / av-sm - {T0} av@ av-fill {lit(TC)} {T8} av! "
        f"then "
        f"1 {T7} av@ 1 - av-fill "
        f"{T7} av@ {T6} av@ {T8} av@ - {lit(TF)} - 0 max {C_PACE} av@ {lit(2 * TF)} - {T8} av@ - min av-close "
        f"{T6} av@ {T8} av@ < if else "
        f"{T6} av@ {T8} av@ {lit(TF)} + < if {T6} av@ {T8} av@ - {lit(TF)} / av-fly-in 0 {T7} av@ 1 - {L.C_SWING0} + av! else "
        f"{T6} av@ {C_PACE} av@ {lit(TF)} - < if av-cam-k {T6} av@ {T8} av@ - {lit(TF)} - {lit(L.T_SWING)} / av-sm {T7} av@ 1 - {L.C_SWING0} + av! else "
        f"{T6} av@ {C_PACE} av@ {lit(TF)} - - {lit(TF)} / av-fly-out 1 {T7} av@ 1 - {L.C_SWING0} + av! "
        f"then then then ;",
        f": av-dream av-tourw-dream av-wide av-cam-w av-zero {C_N} av@ 0 = if else "
        f"{C_N} av@ {C_PACE} av@ * {lit(HE)} + {T3} av! {C_H} av@ {T3} av@ av-mod {C_MS} av@ + "
        f"{L.C_CT} av@ {C_MS} av@ - 1800 + 3600 av-mod 1800 - + "
        f"{T3} av@ av-mod {T4} av! {T4} av@ {C_PACE} av@ / floor {T5} av! "
        f"{T5} av@ {C_N} av@ < if av-dream-slot else 1 {C_N} av@ av-fill then then ;",
    ]


def inspect_words() -> List[str]:
    """Inspect houses (timeline.py: polar, inspect_pose, hop, hop_pose, App._inspect_keys): the camera flies from house to house and view to view."""
    names = {'IN-VIEW': L.C_VIEW, 'IN-TURN': L.C_IAZ, 'IN-ZOOM': L.C_IZOOM, 'IN-SECONDS': L.C_HOPT, 'IN-LIFT': L.C_LIFT, 'IN-SHUT': L.C_SHUT, 'IN-FROM': L.C_FROM,
             'IN-TO': L.C_TO, 'IN-A': L.C_ACTIVE, 'IN-T': L.C_TIMER, 'IN-PACKED': L.C_ITMP, 'IN-S': L.C_ITMP + 1, 'IN-SRC': L.C_ITMP + 2, 'IN-DST': L.C_ITMP + 3,
             'IN-DX': L.C_ITMP + 4, 'IN-DY': L.C_ITMP + 5, 'IN-DZ': L.C_ITMP + 6, 'IN-FLAT': L.C_ITMP + 7}
    out = [f': {name} {cell} ;' for name, cell in names.items()]
    inspecting = f"{L.C_PHASE} av@ {L.PH_INSPECT} ="
    keys = []
    for (bit, touch), hold, tap in zip(L.TOUCH_STEER, range(L.C_IHOLD, L.C_IHOLD + 4), range(L.C_ITAP, L.C_ITAP + 4)):
        keys.append(f"0 {tap} av! {inspecting} {RAW} av@ {bit} av-b {RAW} av@ {touch} av-b | * if {hold} av@ {C_DT} av@ + {hold} av! "
                    f"{RAW} av@ {touch} av-b if {hold} av@ {lit(L.TOUCH_START)} max {hold} av! then "
                    f"else {inspecting} {hold} av@ 0 > * {hold} av@ {lit(L.HOLD_START)} < * if 1 {tap} av! then 0 {hold} av! then")
    turn = [f"{hold} av@ {lit(L.HOLD_START)} - {lit(L.HOLD_RAMP)} / av-sm {RAW} av@ {touch} av-b if {lit(L.TOUCH_RATE[bit])} * then {t} av!"
            for (bit, touch), hold, t in zip(L.TOUCH_STEER, range(L.C_IHOLD, L.C_IHOLD + 4), (T1, T2, T3, T4))]
    base = "in-unpack IN-PACKED av@ 32768 / floor 180 - 360 /"
    out += [
        f": in-unpack IN-A av@ 1 - 5 * IN-VIEW av@ + {L.C_SHOT0} + av@ IN-PACKED av! ;",
        ": in-keys " + " ".join(keys) + " " + " ".join(turn) + " "
        f"{T1} av@ {T2} av@ + {T3} av@ + {T4} av@ + 0 > if {base} {T5} av! "
        f"IN-TURN av@ {T2} av@ {T1} av@ - {lit(L.INSPECT_AZ_RATE)} * {L.C_SDT} av@ * + {lit(-L.INSPECT_AZ_MAX)} {T5} av@ - max {lit(L.INSPECT_AZ_MAX)} {T5} av@ - min IN-TURN av! "
        f"IN-ZOOM av@ {T4} av@ {T3} av@ - {lit(L.INSPECT_ZOOM_RATE)} * {L.C_SDT} av@ * + {lit(L.INSPECT_ZOOM_MIN)} max {lit(L.INSPECT_ZOOM_MAX)} min IN-ZOOM av! then ;",
        # ( from to -- ): six cells of eye and look point as look point, revolutions round, revolutions up and metres
        ": in-polar IN-DST av! IN-SRC av! "
        + " ".join(f"IN-SRC av@ {3 + i} + av@ IN-DST av@ {i} + av!" for i in range(3)) + " "
        + " ".join(f"IN-SRC av@ {i} + av@ IN-SRC av@ {3 + i} + av@ - {cell} av!" for i, cell in enumerate(('IN-DX', 'IN-DY', 'IN-DZ'))) + " "
        "IN-DX av@ dup * IN-DY av@ dup * + sqrt IN-FLAT av! "
        "IN-DX av@ IN-DY av@ negate atan2-rev IN-DST av@ 3 + av! IN-DZ av@ IN-FLAT av@ atan2-rev IN-DST av@ 4 + av! "
        "IN-FLAT av@ dup * IN-DZ av@ dup * + sqrt IN-DST av@ 5 + av! ;",
        # the pose of the view of the house, with the held turn and zoom, into IN-TO
        f": in-pose in-unpack IN-VIEW av@ {L.VIEW_DOOR} = if "
        + " ".join(f"IN-A av@ 1 - 3 * {CENTRE0 + i} + av@ IN-TO {i} + av!" for i in range(3)) + " else "
        f"IN-A av@ 1 - 8 av-mod 3.5 - {lit(L.COLW)} * IN-TO av! IN-A av@ 1 - 8 / floor dup {lit(L.ROWS[0][0] - L.ROWS[1][0])} * {lit(L.ROWS[0][0])} swap - IN-TO 1 + av! "
        f"{lit(L.ROWS[0][1] - L.ROWS[1][1])} * {lit(L.ROWS[0][1])} swap - IN-A av@ 1 - {L.C_TOP0} + av@ IN-VIEW av@ {L.VIEW_ROOF} = if {lit(L.INSPECT_LOOK[1])} else {lit(L.INSPECT_LOOK[0])} then * + IN-TO 2 + av! then "
        "IN-PACKED av@ 32768 / floor 180 - 360 / IN-TURN av@ + IN-TO 3 + av! IN-PACKED av@ 256 / floor 128 av-mod 360 / IN-TO 4 + av! "
        "IN-PACKED av@ 256 av-mod 10 / 1 IN-ZOOM av@ + * IN-TO 5 + av! ;",
        # ( phase -- ): start a flight from wherever the camera is to IN-TO
        f": in-hop {L.C_PHASE} av! 0 IN-T av! {OUT_E} IN-FROM in-polar "
        + " ".join(f"IN-TO {i} + av@ IN-FROM {i} + av@ - dup *" + (" +" if i else "") for i in range(3)) + " sqrt "
        f"dup {lit(L.HOP_SPEED)} / {lit(L.HOP_MAX)} min {lit(L.HOP_MIN)} max IN-SECONDS av! {lit(L.HOP_LIFT)} * {lit(L.HOP_LIFT0)} + {lit(L.HOP_LIFT_MAX)} min IN-LIFT av! ;",
        f": in-go 0 IN-TURN av! 0 IN-ZOOM av! IN-A av@ {L.C_FOCUS} av! in-pose {L.PH_INSPECT} in-hop ;",
        f": in-logic {E_A} av@ {L.C_INSP} av@ 0 = if 1 else 0 then | if av-wide {W_E} IN-TO in-polar {L.PH_LEAVE} in-hop else "
        f"{L.C_ITAP} av@ {L.C_ITAP + 1} av@ {L.C_ITAP + 2} av@ {L.C_ITAP + 3} av@ | | | if "
        # one key a frame: the first of left, right, up and down
        f"{L.C_ITAP} av@ if IN-A av@ 22 + 24 av-mod 1 + IN-A av! else {L.C_ITAP + 1} av@ if IN-A av@ 24 av-mod 1 + IN-A av! else "
        f"{L.C_ITAP + 2} av@ if IN-VIEW av@ 1 + 5 av-mod IN-VIEW av! else IN-VIEW av@ 4 + 5 av-mod IN-VIEW av! then then then in-go then then ;",
        f": in-shut IN-A av@ 0 > if {inspecting} IN-VIEW av@ {L.VIEW_DOOR} = * if 1 else 0 then IN-SHUT av@ - "
        f"{C_DT} av@ {lit(L.T_SHUT)} / negate max {C_DT} av@ {lit(L.T_SHUT)} / min IN-SHUT av@ + else 0 then IN-SHUT av! ;",
        # the frame: the flight, or the pose it ended in
        f": in-frame {inspecting} if in-pose else {W_E} IN-TO in-polar then IN-T av@ IN-SECONDS av@ / av-sm IN-S av! "
        + " ".join(f"IN-FROM {i} + av@ IN-TO {i} + av@ IN-FROM {i} + av@ - IN-S av@ * + IN-TO {i} + av!" for i in range(6)) + " "
        + " ".join(f"IN-TO {i} + av@ {OUT_L + i} av!" for i in range(3)) + " "
        "IN-TO 4 + av@ .25 + sin-rev IN-TO 5 + av@ * IN-FLAT av! "
        f"{OUT_L} av@ IN-TO 3 + av@ sin-rev IN-FLAT av@ * + {OUT_E} av! {OUT_L + 1} av@ IN-TO 3 + av@ .25 + sin-rev IN-FLAT av@ * - {OUT_E + 1} av! "
        f"{OUT_L + 2} av@ IN-TO 4 + av@ sin-rev IN-TO 5 + av@ * + IN-S av@ .5 * sin-rev IN-LIFT av@ * + {OUT_E + 2} av! "
        f"IN-A av@ 1 - {L.C_SWING0} + dup av@ 1 IN-SHUT av@ av-sm - * swap av! ;",
    ]
    return out


def app_words() -> List[str]:
    PH = L
    edges = " ".join(
        f"{RAW} av@ {bit} av-b {L.C_PREV} av@ {bit} av-b 0 = if 1 else 0 then * {cell} av!"
        for bit, cell in ((L.BTN_LEFT, E_L), (L.BTN_RIGHT, E_R), (L.BTN_UP, E_U), (L.BTN_DOWN, E_D)))
    # Select: on the release of a press shorter than T_SETTINGS_HOLD (a longer hold opens the Level Settings form)
    edges += (f" {RAW} av@ {L.BTN_A} av-b if {L.C_AHOLD} av@ {C_DT} av@ + {L.C_AHOLD} av! 0 {E_A} av! "
              f"else {L.C_PREV} av@ {L.BTN_A} av-b {L.C_AHOLD} av@ {lit(L.T_SETTINGS_HOLD)} < * if 1 else 0 then {E_A} av! "
              f"0 {L.C_AHOLD} av! then")
    phase = f"{L.C_PHASE} av@"
    timer = f"{L.C_TIMER} av@"
    focus = f"{L.C_FOCUS} av@"
    nav = (f"{E_L} av@ if {focus} 1 - 1 max {L.C_FOCUS} av! else "
           f"{E_R} av@ if {focus} 1 + 24 min {L.C_FOCUS} av! else "
           f"{E_U} av@ if {focus} 8 > if {focus} 8 - {L.C_FOCUS} av! then else "
           f"{E_D} av@ if {focus} 17 < if {focus} 8 + {L.C_FOCUS} av! then else "
           f"{E_A} av@ {L.C_INSP} av@ * if {focus} {L.C_ACTIVE} av! in-go else "
           f"{E_A} av@ {C_N} av@ 0 > * if "
           f"  {focus} {C_N} av@ > if {PH.PH_SHAKE} {L.C_PHASE} av! 0 {L.C_TIMER} av! "
           f"  else {PH.PH_IN} {L.C_PHASE} av! 0 {L.C_TIMER} av! {focus} {L.C_ACTIVE} av! then "
           f"then then then then then then")
    logic = (
        f"{phase} {PH.PH_WIDE} = {phase} {PH.PH_SHAKE} = | if "
        f"  {phase} {PH.PH_SHAKE} = if {timer} {lit(L.T_SHAKE)} < not if {PH.PH_WIDE} {L.C_PHASE} av! then then "
        f"  {phase} {PH.PH_WIDE} = if {nav} then "
        f"else {phase} {PH.PH_IN} = if "
        f"  {timer} {lit(L.T_FLY)} < not if {PH.PH_OPEN} {L.C_PHASE} av! 0 {L.C_TIMER} av! 1 {L.C_ACTIVE} av@ 1 - {L.C_OPEN0} + av! then "
        f"else {phase} {PH.PH_OPEN} = if "
        f"  {timer} {lit(L.T_SWING)} < not if {E_A} av@ {timer} {lit(L.T_SWING + L.T_HOLD_MAX)} < not if 1 else 0 then | if "
        f"    {timer} {L.C_OPENEND} av! {PH.PH_OUT} {L.C_PHASE} av! 0 {L.C_TIMER} av! then then "
        f"else {phase} {PH.PH_OUT} = if "
        f"  {timer} {lit(L.T_FLY)} < not if {PH.PH_WIDE} {L.C_PHASE} av! 0 {L.C_TIMER} av! 0 {L.C_ACTIVE} av! then "
        f"else {phase} {PH.PH_INSPECT} = if in-logic "
        f"else {phase} {PH.PH_LEAVE} = if "
        f"  {timer} IN-SECONDS av@ < not if {PH.PH_WIDE} {L.C_PHASE} av! 0 {L.C_TIMER} av! 0 {L.C_ACTIVE} av! then "
        f"then then then then then then in-shut")
    base_swing = " ".join(f"{L.C_OPEN0 + d - 1} av@ {d} {C_N} av@ > not if else drop 0 then {L.C_SWING0 + d - 1} av!"
                          for d in range(1, 25))
    act = f"{L.C_ACTIVE} av@"
    frame = (
        f"av-wide av-cam-w {base_swing} "
        f"{phase} {PH.PH_IN} = if {act} 0 av-close {timer} {lit(L.T_FLY)} / av-fly-in 0 {act} 1 - {L.C_SWING0} + av! then "
        f"{phase} {PH.PH_OPEN} = if {act} {timer} av-close av-cam-k {timer} {lit(L.T_SWING)} / av-sm {act} 1 - {L.C_SWING0} + av! then "
        f"{phase} {PH.PH_OUT} = if {act} {L.C_OPENEND} av@ av-close {timer} {lit(L.T_FLY)} / av-fly-out then "
        f"{phase} {PH.PH_SHAKE} > if in-frame then "
        f"{C_N} av@ {L.C_INSP} av@ + 0 > {phase} {PH.PH_WIDE} = {phase} {PH.PH_SHAKE} = | * if 1 {C_FOCVIS} av! then "
        f"{phase} {PH.PH_SHAKE} = if {timer} 10 * sin-rev .02 * 1 {timer} {lit(L.T_SHAKE)} / - * {C_SHAKE} av! then")
    return inspect_words() + [
        f": av-edges INDEXOF_HARDWARE_JOYSTICK1_RAW av@ {RAW} av! {edges} {RAW} av@ {L.C_PREV} av! ;",
        f": av-logic {logic} ;",
        f": av-app av-edges in-keys {timer} {phase} {PH.PH_IN} = {phase} {PH.PH_OUT} = | {phase} {PH.PH_SHAKE} > | "
        f"if {L.C_SDT} av@ else {C_DT} av@ then + {L.C_TIMER} av! "
        f"av-steer av-tourw-app av-logic {frame} ;",
    ]


def tod_words(ix: Dict[str, int], fields: Dict[str, int]) -> List[str]:
    """The Time of day setting. Light l is 0 at night and 1 by day: from the local clock (rising 05:30 to 06:30, falling 17:30 to 18:30) for
    Follow the clock, fixed 1 for Day and 0 for Night, and 0.5, today's blue hour, for Dusk. The day amount d = max(0, 2 l - 1) and the night
    amount n = max(0, 1 - 2 l) are the opacities of the day and night sky layers, and the day and night veils take VEIL_DAY_ALPHA d and
    VEIL_NIGHT_ALPHA n. A layer is drawn only while its amount is above zero, so Dusk costs nothing."""
    steps = [f"{ix['AdventSettings']} {fields[TIME_FIELD]} property@ if else drop 0 then {L.C_FT} av!",
             f"{C_SOD} av@ {L.TOD_RISE} - {L.TOD_FADE} / av-sm {C_SOD} av@ {L.TOD_FALL} - {L.TOD_FADE} / av-sm 1 swap - * {L.C_FX} av!",
             f"{L.C_FT} av@ {L.TOD_CLOCK} = if {L.C_FX} av@ else {L.C_FT} av@ {L.TOD_DAY} = if 1 else {L.C_FT} av@ {L.TOD_NIGHT} = if 0 else .5 then then then {L.C_FX} av!",
             f"{L.C_FX} av@ 2 * 1 - 0 max {L.C_FT} av!",
             f"1 {L.C_FX} av@ 2 * - 0 max {L.C_FLK} av!"]
    for amount, alpha, sky_cell, veil_cell, sky, veil in (
            (L.C_FT, L.VEIL_DAY_ALPHA, L.VIS_TOD_SKY_DAY, L.VIS_TOD_VEIL_DAY, 'TodSkyDay', 'TodVeilDay'),
            (L.C_FLK, L.VEIL_NIGHT_ALPHA, L.VIS_TOD_SKY_NIGHT, L.VIS_TOD_VEIL_NIGHT, 'TodSkyNight', 'TodVeilNight')):
        steps += [f"{amount} av@ {L.OPACITY_CELL} {ix[sky]} write-actor-mailbox",
                  f"{amount} av@ {lit(alpha)} * {L.OPACITY_CELL} {ix[veil]} write-actor-mailbox",
                  f"{amount} av@ 0 > if 1 else 0 then dup {sky_cell} av! {veil_cell} av!"]
    # The camera eases towards the requested shot, so OUT_E is not necessarily
    # where it is being rendered. Follow the camera actor itself during fly-ins.
    for veil in ('TodVeilDay', 'TodVeilNight'):
        for axis in ('X_POS', 'Y_POS', 'Z_POS'):
            steps.append(f"INDEXOF_{axis} {ix['Camera']} read-actor-mailbox INDEXOF_{axis} {ix[veil]} write-actor-mailbox")
    return [": av-tod " + " ".join(steps) + " ;"]


def haze_words(ix: Dict[str, int], fields: Dict[str, int]) -> List[str]:
    """The Depth haze checkbox: each frame the camera's fog distances (the FOG_NEAR and FOG_FAR system mailboxes, which move the fog the Camera
    object set; its colour stays) are the faint haze, or far out of sight when the box is ticked off."""
    get = f"{ix['AdventSettings']} {fields[HAZE_FIELD]} property@ if else drop 1 then"
    on, off = L.HAZE_ON, L.HAZE_OFF
    return [f": av-haze {get} if {lit(on[0])} {L.FOG_NEAR_MBX} av! {lit(on[1])} {L.FOG_FAR_MBX} av! "
            f"else {lit(off[1])} {L.FOG_FAR_MBX} av! {lit(off[0])} {L.FOG_NEAR_MBX} av! then "
            f"{L.FOG_NEAR_MBX} av@ {L.C_FOGN} av! {L.FOG_FAR_MBX} av@ {L.C_FOGF} av! ;"]


def smoke_words(ix: Dict[str, int]) -> List[str]:
    """The chimneys' puffs: smoke.puff() for every one, its discs turned to the camera's heading. Ambient motion off holds them where they are at second 0."""
    out = [': PUFF_U 906 ; : PUFF_ACTOR 907 ; : PUFF_REACH 908 ; : PUFF_TURN 909 ; : PUFF_LIFE 910 ;',
           ': av-puff! PUFF_ACTOR av@ write-actor-mailbox ;',
           # ( x y z offset actor -- )
           ': av-puff PUFF_ACTOR av! PUFF_LIFE av@ + dup floor - PUFF_U av! '
           f'PUFF_U av@ {lit(smoke.RISE)} * + INDEXOF_Z_POS av-puff! INDEXOF_Y_POS av-puff! '
           'PUFF_U av@ dup * PUFF_REACH av@ * + INDEXOF_X_POS av-puff! PUFF_TURN av@ INDEXOF_ROTATION_C av-puff! '
           f'PUFF_U av@ {lit(smoke.GROWTH)} * {lit(smoke.SIZE0)} + dup INDEXOF_X_SCALE av-puff! dup INDEXOF_Y_SCALE av-puff! INDEXOF_Z_SCALE av-puff! '
           f'1 PUFF_U av@ - dup sqrt * PUFF_U av@ {lit(smoke.FADE_IN)} / 1 min * {lit(smoke.ALPHA)} * INDEXOF_MATERIAL_OPACITY av-puff! ;']
    steps = [f'{C_AMBIENT} av@ if {C_MS} av@ else 0 then dup {lit(smoke.PERIOD)} / PUFF_LIFE av! '
             f'{lit(smoke.SWAY_PERIOD)} / sin-rev {lit(smoke.SWAY)} * {lit(smoke.WIND)} + PUFF_REACH av! '
             f'{OUT_E} av@ {OUT_L} av@ - {OUT_L + 1} av@ {OUT_E + 1} av@ - atan2-rev PUFF_TURN av!']
    for door in L.SMOKE_DOORS:
        x, y, z = (lit(v) for v in smoke.chimney(door))
        steps += [f"{x} {y} {z} {lit(smoke.offset(door, k))} {ix[f'Smoke{door:02}' + 'abcde'[k]]} av-puff" for k in range(smoke.PUFFS)]
    return out + [': av-smoke ' + ' '.join(steps) + ' ;']


def sky_words(ix: Dict[str, int], fields: Dict[str, int]) -> List[str]:
    """Night sky gates and opacity; the lunar calculation runs on clock changes."""
    for i in range(moon_forth.MOON_PHASE_COUNT):
        if ix[f'NightMoon{i:02}'] != ix['NightMoon00'] + i:
            raise ValueError('moon actors must have consecutive indices')
    for i in range(L.SKY_STARS_MAX):
        if ix[f'Star{i:03}'] != ix['Star000'] + i:
            raise ValueError('star actors must have consecutive indices')

    def get(name, default=1):
        return f"{ix['AdventSettings']} {fields[name]} property@ if else drop {default} then"

    bindings = {'SKY_LAST_GATE': 972, 'SKY_LAST_INDEX': 973, 'SKY_INITIALIZED': 974,
                'SKY_AMOUNT': 975, 'SKY_GATE': 976, 'SKY_NIGHT_AMOUNT': L.C_FLK,
                'SKY_CLOCK_SECONDS': C_SOD, 'SKY_EDGE_AMOUNT': 978, 'SKY_STARS_AMOUNT': 979, 'SKY_STARS_VISIBLE': L.VIS_SKY_STARS,
                'SKY_TWINKLE': 930, 'SKY_SPEED': 931, 'SKY_STYLE': 932, 'SKY_COUNT': 933, 'SKY_LAST_COUNT': 934, 'SKY_LAST_SIZE': 935, 'SKY_SCALE': 936,
                'SKY_DAY_PART': 937, 'SKY_TMP': 938, 'STAR_FIRST': ix['Star000'], 'STAR_TENS': L.VIS_STAR_TENS0,
                'SKY_GLOW_VISIBLE': L.VIS_SKY_MOON_GLOW, 'STAR_SWAY': L.STAR_SWAY0, 'STAR_BAND': L.C_STAR_BAND, 'STAR_GAIN': L.C_STAR_GAIN, 'STAR_HOUR': L.C_STAR_HOUR,
                'SKY_NIGHT_END': 6 * 3600, 'SKY_NIGHT_START': 18 * 3600}
    names = [f': {name} {number} ;' for name, number in bindings.items()]
    clock_mode = f"{get(TIME_FIELD, L.TOD_DUSK)} {L.TOD_CLOCK} ="
    steps = ['moon-tick', 'SKY_INITIALIZED av@ 0 = if star-sways then',
             # The night sky layer is still clear at 18:00 and 06:00, the middle of the blue hour. Follow the clock keeps the stars and the
             # moon up from 18:00 to 06:00 at no less than their floors, so they tell evening from morning; SKY_EDGE_AMOUNT eases them in and out.
             f"{clock_mode} if SKY_CLOCK_SECONDS av@ SKY_NIGHT_START < if SKY_NIGHT_END SKY_CLOCK_SECONDS av@ - "
             f"else SKY_CLOCK_SECONDS av@ SKY_NIGHT_START - 1 + then {lit(L.SKY_EDGE)} / 0 max 1 min else 1 then SKY_EDGE_AMOUNT av!",
             f"SKY_NIGHT_AMOUNT av@ {clock_mode} if {lit(L.SKY_STARS_FLOOR)} max then SKY_EDGE_AMOUNT av@ * SKY_STARS_AMOUNT av!",
             f"SKY_NIGHT_AMOUNT av@ {clock_mode} if {lit(L.SKY_MOON_FLOOR)} max then SKY_EDGE_AMOUNT av@ * SKY_AMOUNT av!",
             f"{get(STARS_FIELD)} SKY_STARS_AMOUNT av@ 0 > * if {get(COUNT_FIELD, L.SKY_STARS_DEFAULT)} 0 max {L.SKY_STARS_MAX} min else 0 then SKY_COUNT av!",
             "SKY_COUNT av@ SKY_LAST_COUNT av@ = not if stars-show SKY_COUNT av@ SKY_LAST_COUNT av! then",
             "SKY_COUNT av@ 0 > if 1 else 0 then SKY_STARS_VISIBLE av!",
             "SKY_STARS_VISIBLE av@ if",
             # SKY_LAST_SIZE holds the size plus one: 0 is "never set"
             f"{get(SIZE_FIELD)} 1 + dup SKY_LAST_SIZE av@ = not if dup SKY_LAST_SIZE av! "
             f"dup 1 = if {lit(L.SKY_STAR_SIZES[0])} else dup 2 = if {lit(L.SKY_STAR_SIZES[1])} else {lit(L.SKY_STAR_SIZES[2])} then then SKY_SCALE av! stars-size then drop",
             f"{get(TWINKLE_FIELD)} if {get(STRENGTH_FIELD, L.SKY_TWINKLE_STRENGTH)} 100 / else 0 then SKY_TWINKLE av!",
             f"{get(SPEED_FIELD, L.SKY_TWINKLE_SPEED)} 1 max SKY_SPEED av! {get(STYLE_FIELD, L.STYLE_NATURAL)} SKY_STYLE av! SKY_CLOCK_SECONDS av@ 86400 / SKY_DAY_PART av!",
             f"{lit(math.sqrt(3) * 3600 / L.STAR_SINES)} SKY_SPEED av@ / STAR_BAND av! SKY_TWINKLE av@ {lit(math.sqrt(2 / L.STAR_SINES))} * STAR_GAIN av! {C_MS} av@ 3600 / STAR_HOUR av!",
             "SKY_COUNT av@ 0 do i star-opacity loop then"]
    steps += [
        f"{get(MOON_FIELD)} SKY_AMOUNT av@ 0 > * if 1 else 0 then SKY_GATE av!",
        f"SKY_INITIALIZED av@ 0 = SKY_GATE av@ SKY_LAST_GATE av@ = not | MOON_INDEX moon@ SKY_LAST_INDEX av@ = not | if "
        f"SKY_GATE av@ MOON_VISIBILITY_BASE MOON_INDEX moon@ + av! "
        f"SKY_GATE av@ SKY_LAST_GATE av! MOON_INDEX moon@ SKY_LAST_INDEX av! 1 SKY_INITIALIZED av! then",
        # the moon and its halo turn with the camera's heading: their disc stays parallel with the picture (night_sky.moon_point)
        f"SKY_GATE av@ if SKY_AMOUNT av@ INDEXOF_MATERIAL_OPACITY {ix['NightMoon00']} MOON_INDEX moon@ + write-actor-mailbox "
        f"{OUT_E} av@ {OUT_L} av@ - {OUT_L + 1} av@ {OUT_E + 1} av@ - atan2-rev dup INDEXOF_ROTATION_C {ix['NightMoon00']} MOON_INDEX moon@ + write-actor-mailbox "
        f"INDEXOF_ROTATION_C {ix['NightMoonGlow']} write-actor-mailbox then",
        # no halo round the new moon: its disc is not drawn either
        f"{get(GLOW_FIELD)} SKY_GATE av@ * MOON_INDEX moon@ 0 > * if 1 else 0 then SKY_GLOW_VISIBLE av!",
        f"SKY_GLOW_VISIBLE av@ if MOON_ILLUMINATION moon@ sqrt SKY_AMOUNT av@ * {lit(L.SKY_GLOW_ALPHA)} * "
        f"INDEXOF_MATERIAL_OPACITY {ix['NightMoonGlow']} write-actor-mailbox then",
    ]
    slow, fast = (86400 / k for k in reversed(L.SKY_TWINKLE_SPREAD))                       # twinkles a day at a speed of 1 s
    (bright, bright_more), (faint, faint_more) = L.STAR_BRIGHT_R, L.STAR_FAINT_R
    # ( sum i -- sum i ): one of the sines of layout.star_natural
    sines = ' '.join(f'dup {k} star-part {j} + STAR_BAND av@ * floor 1 + STAR_HOUR av@ * over {p} star-part + dup floor - sin-rev rot + swap'
                     for j, (k, p) in enumerate(zip(L.STAR_SINE_K, L.STAR_SINE_P)))
    sways = ' '.join(f'{lit(L.star_sway(night_sky.star_elevation(s)))} {L.STAR_SWAY0 + i} av!' for i, s in enumerate(night_sky.stars()))
    # i is a star's number, as in layout.star_bright, star_radius, star_twinkles and star_natural
    stars = [': star-part * dup floor - ;',                                                # ( i k -- 0..1 )
             f': star-bright dup 5 av-mod dup 0 = swap 2 = rot {L.SKY_STARS_DEFAULT} < & | ;',
             f': star-radius dup star-bright if {lit(bright)} {lit(bright_more)} else {lit(faint)} {lit(faint_more)} then rot {L.STAR_RADIUS_K} star-part * + ;',
             ': star-scale! swap STAR_FIRST + SKY_TMP av@ rot rot write-actor-mailbox ;',  # ( i mailbox -- )
             ': star-size dup star-radius SKY_SCALE av@ * SKY_TMP av! dup INDEXOF_X_SCALE star-scale! dup INDEXOF_Y_SCALE star-scale! INDEXOF_Z_SCALE star-scale! ;',
             f': stars-size {L.SKY_STARS_MAX} 0 do i star-size loop ;',
             ': star-off 0 INDEXOF_MATERIAL_OPACITY rot STAR_FIRST + write-actor-mailbox ;',
             # Star count: ten stars share a visibility cell, and the ones past the count in the last ten are not drawn at opacity 0
             f': stars-show {L.SKY_STARS_MAX // L.SKY_STARS_PER_CELL} 0 do SKY_COUNT av@ i {L.SKY_STARS_PER_CELL} * > if 1 else 0 then STAR_TENS i + av! loop '
             f'{L.SKY_STARS_MAX} 0 do i SKY_COUNT av@ < if else i star-off then loop ;',
             f': star-twinkles {L.STAR_RATE_K} star-part {lit(fast - slow)} * {lit(slow)} + SKY_SPEED av@ / floor ;',
             f': star-wave dup star-twinkles SKY_DAY_PART av@ * swap {L.STAR_PHASE_K} star-part + sin-rev 1 + .5 * SKY_STYLE av@ {L.STYLE_BREATHE} > if dup * dup * dup * dup * then ;',
             f': star-sways {sways} ;',
             f': star-natural dup STAR_SWAY + av@ STAR_GAIN av@ * swap 0 swap {sines} drop {L.STAR_SINES} - * exp ;',
             f': star-opacity dup SKY_STYLE av@ {L.STYLE_NATURAL} = if star-natural else star-wave 1 - SKY_TWINKLE av@ 1 min * 1 + then SKY_STARS_AMOUNT av@ * INDEXOF_MATERIAL_OPACITY rot STAR_FIRST + write-actor-mailbox ;']
    return names + stars + [': av-sky ' + ' '.join(steps) + ' ;']


def detail_lod_words(ix: Dict[str, int], fields: Dict[str, int]) -> List[str]:
    """Hide distant relief; recompute only after a setting or camera change."""
    bindings = {'LOD_VIS_BASE': L.VIS_DETAIL0, 'LOD_CENTRES': CENTRE0,
                'LOD_EYE': OUT_E, 'LOD_MASTER': L.VIS_DETAIL,
                'LOD_LAST_X': 1004, 'LOD_LAST_Y': 1005, 'LOD_LAST_Z': 1006,
                'LOD_LAST_MASTER': 1007, 'LOD_LAST_SETTING': 1008, 'LOD_STARTED': 1009,
                'LOD_POINT': 1010, 'LOD_CELL': 1011, 'LOD_SETTING': 1012}
    words = [f': {name} {number} ;' for name, number in bindings.items()]
    near = lit(L.DETAIL_LOD_DISTANCE - L.DETAIL_LOD_HYSTERESIS)
    far = lit(L.DETAIL_LOD_DISTANCE + L.DETAIL_LOD_HYSTERESIS)
    words += [
        ': lod-square dup * ;',
        ': lod-camera-moved LOD_EYE av@ LOD_LAST_X av@ - lod-square '
        'LOD_EYE 1 + av@ LOD_LAST_Y av@ - lod-square + '
        'LOD_EYE 2 + av@ LOD_LAST_Z av@ - lod-square + 1 > ;',
        ': lod-distance LOD_EYE av@ LOD_POINT av@ av@ - lod-square '
        'LOD_EYE 1 + av@ LOD_POINT av@ 1 + av@ - lod-square + '
        'LOD_EYE 2 + av@ LOD_POINT av@ 2 + av@ - lod-square + ;',
        ': lod-one dup 3 * LOD_CENTRES + LOD_POINT av! LOD_VIS_BASE + LOD_CELL av! '
        'LOD_MASTER av@ if LOD_SETTING av@ if lod-distance '
        f'LOD_CELL av@ av@ if {far} else {near} then dup * < if 1 else 0 then '
        'else 1 then else 0 then LOD_CELL av@ av! ;',
        f": av-detail-lod {ix['AdventSettings']} {fields[DETAIL_LOD_FIELD]} property@ if else drop 1 then LOD_SETTING av! "
        'LOD_STARTED av@ 0 = LOD_SETTING av@ LOD_LAST_SETTING av@ = not | '
        'LOD_MASTER av@ LOD_LAST_MASTER av@ = not | lod-camera-moved | if '
        '24 0 do i lod-one loop '
        'LOD_EYE av@ LOD_LAST_X av! LOD_EYE 1 + av@ LOD_LAST_Y av! LOD_EYE 2 + av@ LOD_LAST_Z av! '
        'LOD_SETTING av@ LOD_LAST_SETTING av! LOD_MASTER av@ LOD_LAST_MASTER av! 1 LOD_STARTED av! then ;',
    ]
    return words


def side_words() -> List[str]:
    """The painted side walls (sides.py) are part of a building's detail and follow its front: they show with the painted facades, and their lit
    windows with the front's."""
    return [f": av-sides 24 0 do {L.VIS_DETAIL0} i + av@ {L.VIS_LOOK0 + L.LOOKS.index('facades')} av@ * {L.VIS_SIDE0} i + av! "
            f"{L.VIS_DETAIL0} i + av@ {L.VIS_FACADE_LIT0} i + av@ * {L.VIS_SIDE_LIT0} i + av! loop ;"]


def candle_words(ix: Dict[str, int], fields: Dict[str, int]) -> List[str]:
    """Candles are off, on in December, or (Night) on in December while the scene is dark, as the Time of day setting has it: at Dusk and Night, not
    by Day, and from 18:00 to 06:00 with Follow the clock (timeline.candles_dark). The finale tree's candles also need its day. Each flame class
    shows pose 1 while sin(2 pi (2.3 t + p)) + sin(2 pi (3.7 t + 2 p)) > 0 and pose 2 otherwise (Flicker off holds pose 1)."""
    settings = ix['AdventSettings']

    def get(name: str) -> str:
        return f"{settings} {fields[name]} property@ if else drop 1 then"

    time_of_day = f"{settings} {fields[TIME_FIELD]} property@ if else drop {L.TOD_DUSK} then"
    dark = f"{time_of_day} dup {L.TOD_CLOCK} = if drop {C_SOD} av@ 21600 < {C_SOD} av@ 64800 >= | if 1 else 0 then else {L.TOD_DAY} = if 0 else 1 then then"
    steps = [f"{get(CANDLES_FIELD)} dup 1 = if drop 1 else 2 = if {dark} else 0 then then {C_N} av@ 0 > if 1 else 0 then * {L.C_CAND} av!",
             f"{get(FLICKER_FIELD)} {L.C_FLK} av!",
             f"{C_MS} av@ 60 av-mod {L.C_FT} av!"]
    steps.insert(2, f"{L.C_CAND} av@ {get(FOREST_FIELD)} * {get(FOREST_CANDLES_FIELD)} * {L.C_FOR} av!")
    steps.insert(3, f"{L.C_CAND} av@ {get(FOREST_FIELD)} * {get(MANY_CANDLES_FIELD)} * {L.C_MANY} av!")
    for cls in range(L.FLAME_CLASS_COUNT):
        phase = (cls * L.FLAME_PHASE) % 1.0
        on = (f"{L.C_CAND} av@" if cls < L.FLAME_CLASSES else f"{L.C_CAND} av@ {C_N} av@ 23 > if 1 else 0 then *" if cls == L.FLAME_CLASSES
              else f"{L.C_FOR} av@" if cls < L.MANY_CLASS0 else f"{L.C_MANY} av@")
        steps.append(f"{L.C_FT} av@ {lit(L.FLAME_RATES[0])} * {lit(phase)} + dup floor - sin-rev "
                     f"{L.C_FT} av@ {lit(L.FLAME_RATES[1])} * {lit((2 * phase) % 1.0)} + dup floor - sin-rev + 0 > if 1 else 0 then {L.C_FX} av!")
        steps.append(f"{on} {L.C_FLK} av@ {L.C_FX} av@ * 1 {L.C_FLK} av@ - + * {L.FLAME0 + 2 * cls} av!")
        steps.append(f"{on} {L.C_FLK} av@ * 1 {L.C_FX} av@ - * {L.FLAME0 + 2 * cls + 1} av!")
    steps.append(f"{L.C_CAND} av@ {L.VIS_CANDLES} av!")
    steps.append(f"{L.C_CAND} av@ {C_N} av@ 23 > if 1 else 0 then * {L.VIS_FIN_CANDLES} av!")
    steps.append(f"{L.C_FOR} av@ {L.VIS_FOREST_CANDLES} av!")
    steps.append(f"{L.C_MANY} av@ {L.VIS_MANY_CANDLES} av!")
    steps.append(f"{get(FOREST_FIELD)} {L.VIS_FOREST} av!")
    return [": av-candles " + " ".join(steps) + " ;"]


def finish_words(ix: Dict[str, int], snow_field: int) -> List[str]:
    out = []
    per_door = []
    for d in range(1, 25):
        s = f"{L.C_SWING0 + d - 1} av@"
        plaque, surprise = ix[f'Plaque{d:02}'], ix[f'Surprise{d:02}']
        per_door.append(
            f"{s} .35 > if 1 else 0 then {L.VIS_SURPRISE0 + d - 1} av! "
            f"{s} .5 > {C_N} av@ 23 > | {C_N} av@ 0 > * {C_LIGHTS} av@ * if 1 else 0 then {L.VIS_WINDOWS0 + d - 1} av! "
            f"{lit(L.OPEN_REV)} {s} * {C_FOCVIS} av@ {L.C_FOCUS} av@ {d} = * if {C_SHAKE} av@ + then INDEXOF_ROTATION_C {plaque} write-actor-mailbox "
            f"{C_AMBIENT} av@ if {C_MS} av@ else 0 then .1 * dup floor - INDEXOF_ROTATION_C {surprise} write-actor-mailbox")
    per_door.append(f"{C_SOD} av@ 43200 av-mod 43200 / INDEXOF_ROTATION_B {ix['StationHour']} write-actor-mailbox "
                    f"{C_MS} av@ 3600 av-mod 3600 / INDEXOF_ROTATION_B {ix['StationMinute']} write-actor-mailbox")
    per_door.append(f"{C_AMBIENT} av@ if {C_MS} av@ else 0 then 20 av-mod 20 / INDEXOF_ROTATION_B {ix['WatermillWheel']} write-actor-mailbox "
                    f"{C_AMBIENT} av@ if {C_MS} av@ else 0 then {L.WINDMILL_PERIOD} av-mod {L.WINDMILL_PERIOD} / INDEXOF_ROTATION_B {ix['WindmillSails']} write-actor-mailbox")
    station_x, station_y, station_z = L.building_origin(12)
    per_door.append(f"{C_AMBIENT} av@ if {C_MS} av@ 30 av-mod else 0 then dup 8 < if 1 else 0 then {L.VIS_TRAIN} av! "
                    f"8 min {lit(station_x-4)} + INDEXOF_X_POS {ix['StationTrain']} write-actor-mailbox")
    out.append(": av-doors " + " ".join(per_door) + " ;")
    flakes = [f"{ix['AdventSettings']} {snow_field} property@ if else drop 1 then {T9} av!"]
    for g in range(L.SNOW_GROUPS):
        phase = f"{C_AMBIENT} av@ if {C_MS} av@ else 0 then 20 av-mod 20 / {lit(g / L.SNOW_GROUPS)} + dup floor -"
        flakes.append(f"{phase} dup 40 * 36 swap - INDEXOF_Z_POS {ix[f'SnowFlight{g:02}']} write-actor-mailbox "
                      f"8 * negate {C_AMBIENT} av@ if {C_SOD} av@ else 0 then 17 av-mod 17 / {lit(g * .13)} + sin-rev 3 * + INDEXOF_X_POS {ix[f'SnowFlight{g:02}']} write-actor-mailbox "
                      f"{T9} av@ .5 > if 1 else 0 then {L.SNOW_CELL0 + g} av!")
    out.append(": av-snow " + " ".join(flakes) + " ;")
    foc, lock, shot, look = ix['Focus'], ix['Lock'], ix['cs_wide'], ix['LookAt']
    out.append(
        f": av-marks {C_FOCVIS} av@ if {L.C_FOCUS} av@ else 1 then 1 - 3 * {CENTRE0} + {T0} av! "
        f"{T0} av@ av@ INDEXOF_X_POS {foc} write-actor-mailbox {T0} av@ 1 + av@ -.2 + INDEXOF_Y_POS {foc} write-actor-mailbox "
        f"{T0} av@ 2 + av@ 1.6 + INDEXOF_Z_POS {foc} write-actor-mailbox "
        f"{T0} av@ av@ .8 + INDEXOF_X_POS {lock} write-actor-mailbox {T0} av@ 1 + av@ -.3 + INDEXOF_Y_POS {lock} write-actor-mailbox "
        f"{T0} av@ 2 + av@ .8 + INDEXOF_Z_POS {lock} write-actor-mailbox "
        f"{C_FOCVIS} av@ {L.VIS_FOCUS} av! {C_FOCVIS} av@ {L.C_FOCUS} av@ {C_N} av@ > * {L.C_INSP} av@ 0 = * if 1 else 0 then {L.VIS_LOCK} av! "
        f"{C_N} av@ 0 = if 1 else 0 then {L.VIS_CARD} av! {C_N} av@ 23 > if 1 else 0 then {L.VIS_TREE} av! "
        f"{OUT_E} av@ INDEXOF_X_POS {shot} write-actor-mailbox {OUT_E + 1} av@ INDEXOF_Y_POS {shot} write-actor-mailbox "
        f"{OUT_E + 2} av@ INDEXOF_Z_POS {shot} write-actor-mailbox "
        f"{OUT_L} av@ INDEXOF_X_POS {look} write-actor-mailbox {OUT_L + 1} av@ INDEXOF_Y_POS {look} write-actor-mailbox "
        f"{OUT_L + 2} av@ INDEXOF_Z_POS {look} write-actor-mailbox ;")
    return out


def definitions(ix: Dict[str, int], mode: str, fields: Dict[str, int] = DEFAULT_FIELDS) -> str:
    assert mode in ('app', 'dream')
    lines = [f"\\ Advent 24 Buildings director ({mode}; generated by wflevels/advent_24_buildings/forth.py; do not edit)"]
    lines += base_words() + [moon_forth.definitions(nearest=True)] + camera_words() + start_words() + clock_words(ix, fields) + finish_words(ix, fields['Snowfall']) + look_words(ix, fields) + detail_lod_words(ix, fields) + side_words() + candle_words(ix, fields) + smoke_words(ix) + haze_words(ix, fields) + tod_words(ix, fields) + sky_words(ix, fields)
    lines += dream_words() if mode == 'dream' else app_words()
    body = "av-dream" if mode == 'dream' else "av-app"
    lines.append(f": av-tick av-clock {L.C_STARTED} av@ 0 = if av-start then {body} av-doors av-marks av-smoke av-snow av-looks av-detail-lod av-sides av-candles av-tod av-sky av-haze ;")
    return "\n".join(lines)


def director_script(ix: Dict[str, int], mode: str, fields: Dict[str, int] = DEFAULT_FIELDS) -> str:
    return definitions(ix, mode, fields) + "\nav-tick\n"


def default_indices() -> Dict[str, int]:
    """Actor indices for tests run without a generated level (the generator passes the real map)."""
    names = ['cs_wide', 'Camera', 'LookAt', 'Focus', 'Lock', 'TodSkyDay', 'TodSkyNight', 'TodVeilDay', 'TodVeilNight'] + [f'Plaque{d:02}' for d in range(1, 25)] + [f'Surprise{d:02}' for d in range(1, 25)] + ['StationHour', 'StationMinute', 'WatermillWheel', 'WindmillSails', 'StationTrain', 'AdventSettings'] + smoke.names() + [f'SnowFlight{g:02}' for g in range(L.SNOW_GROUPS)]
    names += [f'NightMoon{i:02}' for i in range(moon_forth.MOON_PHASE_COUNT)] + [f'Star{i:03}' for i in range(L.SKY_STARS_MAX)] + ['NightMoonGlow']
    return {n: 10 + k for k, n in enumerate(names)}


if __name__ == '__main__':
    print(director_script(default_indices(), sys.argv[1] if len(sys.argv) > 1 else 'app'))
