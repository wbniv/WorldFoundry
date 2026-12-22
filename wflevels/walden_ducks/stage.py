"""Walden Ducks: the level's Forth around the director: where its outputs go, the camera, the wakes, the sky and lights.

    script(ix, fields) -> str     the whole Director script. ix: actor name -> engine index; fields: setting -> property index
    camera(clock, settings, view) the same camera in Python, for the test: ((eye), (aim)) in level units

director.py writes the ducks' part from timeline.py and touches the engine only through its binding words. This file binds
them: the wall clock mailboxes, the WaldenDucksSettings actor, the sixteen duck actors and deform-block. It adds words that
run after wd-tick. Like the director it remembers nothing: every value is worked out again from the clock each tick.

MAILBOXES (the director keeps 1000 to 1149):
    1150-1165  whether duck 0 to 15 is drawn (timeline.ACTORS order)
    1166-1169  whether the wake of adult 0 to 3 is drawn (timeline.ADULTS order)
    1170-1172  sky: night, day and warm domes drawn
    1173-1179  scenery drawn: spring, summer and autumn leaves, green rushes, dry rushes, ice and snow, open water and bare ground
    1180-1182  second of the day shown, daylight, warmth (day_night.py)
    1190-1199  scratch of the output words
    1200-1215  each adult's x, y, heading and drawn, in level units: what the follow shots look at
    1220-1237  the camera: from, to, and the two mixed; eye x y z and aim x y z each
    1240       how often deform-block has refused a pose since the level began; 0 is right
    1241       dictionary bytes in use, all scripts and the engine's own words
    1242       ticks run, up to 1000: a test waits on it
"""
from __future__ import annotations

import importlib.util
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import director  # noqa: E402
import timeline as tl  # noqa: E402


def _day_night():
    """Our own copy of the clock villages' module, so that this level's hours do not reach another's."""
    path = ROOT / "docs/howto/cuckoo-clock-village/day-night-and-sky/day_night.py"
    spec = importlib.util.spec_from_file_location("walden_ducks_day_night", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    # A summer pond: the evening feed is at 18:00 to 21:00 and the Dusk setting holds 19:30. The villages are dark by 18:30.
    module.DAWN, module.DUSK, module.FADE = 17100.0, 68400.0, 5400.0            # 04:45 and 19:00, 90 minutes each
    return module


DNS = _day_night()
LIGHTS = DNS.LIGHTS_GOMPA
WARM_OPACITY = 0.85

VISIBLE, WAKES, SKY_CELLS = 1150, 1166, (1170, 1171, 1172)
SEASON_CELLS = {"LeavesSpring": 1173, "LeavesSummer": 1174, "LeavesAutumn": 1175, "Rushes": 1176, "RushesDry": 1177, "Ice": 1178, "Snow": 1178,
                "Land": 1179, "Pads": 1179, "Shade": 1179, "Glints0": 1179, "Glints1": 1179}
SEASON_SHOWS = {"Spring": ("LeavesSpring", "Rushes", "Land"), "Summer": ("LeavesSummer", "Rushes", "Land"), "Autumn": ("LeavesAutumn", "RushesDry", "Land"),
                "Winter": ("RushesDry", "Ice")}
SEEN = 1200                      # 4 cells an adult
SHOT_A, SHOT_B, SHOT = 1220, 1226, 1232
REFUSED, DICTIONARY, TICKS = 1240, 1241, 1242
SETTINGS = {"Time of day": 0, "Fast day": 1, "Season": 0, "Ducklings": 7, "Camera motion": 0, "Paddle": 1, "Wakes": 1}     # as in waldenduckssettings.oas
VIEWS = ("Journey", "Still", "Brood", "Wood ducks", "Merganser")     # Camera motion: the tour, the wide view, then one group

# ---- The camera, in life metres. The engine's lens is 60 degrees high and draws nothing nearer than 0.25 m of life. --------
WIDE_EYE, WIDE_AIM = (0.5, -6.3, 1.3), (-0.1, 2.0, 0.1)
DRIFT = 0.25                     # m the wide shot slides east and west over the four minutes
BROOD_EYE, WOOD_EYE, MERGANSER_EYE = (0.35, -1.25, 0.50), (0.95, -1.05, 0.46), (-0.35, -1.45, 0.52)      # from the aim
AIM_Z = 0.07
FILE_MIDDLE = 0.5                # m behind the hen: the middle of a file of up to seven
LONG_FILE = 0.10                 # each duckling past the seventh moves the aim that many m back, and the eye that share further off
OPEN = 1.5                       # m from the rushes over which the aim moves back to it
HOME_BACK = 1.3                  # at the rushes the eye stands this share further off, or their front row fills the picture
EASE = 8.0                       # s from one shot to the next
WIDE, BROOD, WOOD, MERGANSER = range(4)
# The tour, by the four-minute beat. In Fast day the beat is also the time of day: 0 the whistle at 16:00, 66 the evening
# feed, 127 night, 134 the morning feed, 185 the loaf, 200 the midday rest, 207 the crossing. The merganser comes up at
# 52. In summer, without it, its two shots are wide ones. The brood's begins early enough to be still when the whistle blows.
TOUR = ((0, BROOD), (46, MERGANSER), (70, WOOD), (90, BROOD), (122, WIDE), (141, BROOD), (190, WOOD), (210, MERGANSER), (230, BROOD))


def sees(shot, season, tour, fast, hen_shown):
    """The shot, or the wide one when there would be nothing in it."""
    if season == "Winter" or shot == MERGANSER and season == "Summer":
        return WIDE
    if tour and shot == BROOD and not hen_shown and not fast:
        return WIDE              # hidden for hours, not for seconds
    return shot


def framed(shot, seen, beat, ducklings):
    """(eye, aim) of a shot, in life metres. seen: adult -> (x, y, heading in turns, shown)."""
    if shot == WIDE:
        slide = DRIFT * math.sin(math.tau * beat / tl.LOOP)
        return (WIDE_EYE[0] + slide, *WIDE_EYE[1:]), WIDE_AIM
    if shot == BROOD:
        x, y, h, shown = seen["hen"]
        if not shown:
            x, y = tl.HOME
        more = LONG_FILE * max(0, ducklings - 7)
        out = tl.sm(math.dist((x, y), tl.HOME) / OPEN)
        back, further = (FILE_MIDDLE + more) * out, 1 + more + HOME_BACK * (1 - out)
        x, y, off = x - back * math.cos(math.tau * h), y - back * math.sin(math.tau * h), [v * further for v in BROOD_EYE]
    elif shot == WOOD:
        (x, y), off = [(a + b) / 2 for a, b in zip(seen["wood_drake"][:2], seen["wood_hen"][:2])], WOOD_EYE
    else:
        (x, y), off = seen["merganser"][:2], MERGANSER_EYE
    return (x + off[0], y + off[1], AIM_Z + off[2]), (x, y, AIM_Z)


def camera(clock, settings=tl.Settings(), view="Journey"):
    m, poses = tl.resolve(clock, settings), tl.frame(clock, settings)
    seen = {a: (poses[a].x, poses[a].y, poses[a].heading, poses[a].visible) for a in tl.ADULTS}

    def shot(n, tour):
        return framed(sees(n, m.season, tour, m.mode == "Fast day", poses["hen"].visible), seen, m.beat, settings.ducklings)

    if view != "Journey":
        eye, aim = shot(VIEWS.index(view) - 1, False)
    else:
        i = max(i for i, (start, _) in enumerate(TOUR) if start <= m.beat)
        w = tl.sm((m.beat - TOUR[i][0]) / EASE)
        eye, aim = [tuple(tl.mix(p, q, w) for p, q in zip(a, b)) for a, b in zip(shot(TOUR[i - 1][1], True), shot(TOUR[i][1], True))]
    return tuple(v * tl.SCALE for v in eye), tuple(v * tl.SCALE for v in aim)


# ---- The Forth ----------------------------------------------------------------------------------------------------------
def season_cells():
    """Scenery cell -> the seasons (as numbers) that show it."""
    return {cell: [i for i, name in enumerate(tl.SEASONS) if any(SEASON_CELLS[a] == cell for a in SEASON_SHOWS.get(name, ()))]
            for cell in SEASON_CELLS.values()}


def cells():
    return director.expand(director.WORDS)[1]


def prelude(ix, wake_opacity):
    """Words the bindings use."""
    c, s = cells(), tl.SCALE
    ducks, wakes = ix["Hen"], ix["Wake0"]
    return rf"""\ Walden Ducks: written by wflevels/walden_ducks/stage.py and director.py. Do not edit.
: wdl@ read-mailbox ; : wdl! write-mailbox ;
: wdl-put write-actor-mailbox ;
: wdl-xyz ( x y z index -- ) >r INDEXOF_Z_POS r@ wdl-put INDEXOF_Y_POS r@ wdl-put INDEXOF_X_POS r> wdl-put ;
: wdl-holder {ix['WaldenDucksSettings']} ;
: wdl-setting ( default field -- v ) wdl-holder swap property@ if nip else drop then ;
\ Output scratch: 1190 x, 1191 y, 1192 z, 1193 heading, 1194 drawn, 1195 duck, 1196 adult, 1197 wake strength.
: wdl-adult ( -- )
  1190 wdl@ {SEEN} 1196 wdl@ 4 * + wdl! 1191 wdl@ {SEEN + 1} 1196 wdl@ 4 * + wdl!
  1193 wdl@ {SEEN + 2} 1196 wdl@ 4 * + wdl! 1194 wdl@ {SEEN + 3} 1196 wdl@ 4 * + wdl!
  1194 wdl@ {c['wakes']} wdl@ 0 <> if else drop 0 then
  {c['v']} wdl@ {tl.CRUISE:g} / 0 max 1 min * 1192 wdl@ {0.1 * s:g} / 1 + 0 max 1 min * 1197 wdl!
  1197 wdl@ .02 > if 1 else 0 then {WAKES} 1196 wdl@ + wdl!
  1190 wdl@ 1191 wdl@ 0 {wakes} 1196 wdl@ + wdl-xyz
  1193 wdl@ INDEXOF_ROTATION_C {wakes} 1196 wdl@ + wdl-put
  1197 wdl@ {wake_opacity:g} * INDEXOF_MATERIAL_OPACITY {wakes} 1196 wdl@ + wdl-put ;
: wdl-place ( x y z heading drawn duck -- )
  1195 wdl! 1194 wdl! 1193 wdl! 1192 wdl! 1191 wdl! 1190 wdl!
  1194 wdl@ {VISIBLE} 1195 wdl@ + wdl!
  1190 wdl@ 1191 wdl@ 1192 wdl@ {ducks} 1195 wdl@ + wdl-xyz
  1193 wdl@ INDEXOF_ROTATION_C {ducks} 1195 wdl@ + wdl-put
  1195 wdl@ 0 = if 0 1196 wdl! wdl-adult then
  1195 wdl@ {tl.MAX_DUCKLINGS} > if 1195 wdl@ {tl.MAX_DUCKLINGS} - 1196 wdl! wdl-adult then ;
: wdl-pose ( block cells duck -- ) {ducks} + 8 swap deform-block if {REFUSED} wdl@ 1 + {REFUSED} wdl! then ;
"""


def time_index(numbers):
    """timeline.TIMES index for the settings' numbers: what the wd-in-time binding works out."""
    return numbers["Time of day"] + 1 if numbers["Time of day"] else 0 if numbers["Fast day"] else 1


def bindings(fields):
    def read(name):
        return f"{SETTINGS[name]} {fields[name]} wdl-setting"

    b = {f"wd-in-{name.lower()}": read(name) for name in ("Season", "Ducklings", "Paddle", "Wakes")}
    # The Clocks standard's two fields. scripts/audit-level-settings.py looks for a field's number right before property@.
    # Time of day Local is Fast day (0) or the real time (1); Dawn to Night are 2 to 5. See time_index().
    who = "wdl-holder"
    b["wd-in-time"] = (f"{who} {fields['Time of day']} property@ if else drop 0 then "
                       f"dup if 1 + else drop {read('Fast day')} if 0 else 1 then then")
    b["wd-in-view"] = f"{who} {fields['Camera motion']} property@ if else drop 0 then"
    return b | {"wd-out-place": "wdl-place", "wd-out-pose": "wdl-pose"}


def after(ix):
    """What runs once the ducks are placed."""
    c, s = cells(), tl.SCALE
    n = {a: SEEN + 4 * k for k, a in enumerate(tl.ADULTS)}
    seasons = {name: i for i, name in enumerate(tl.SEASONS)}

    def eye_aim(off, x, y):
        """Six numbers left on the stack, from an aim point in the level."""
        return (f"{x} {off[0] * s:g} + {y} {off[1] * s:g} + {(AIM_Z + off[2]) * s:g} {x} {y} {AIM_Z * s:g}")

    slots, ends = "", [start for start, _ in TOUR[1:]]
    for i, end in enumerate(ends):
        slots += f"  dup {end} < if {TOUR[i][0]} - {TOUR[i - 1][1]} {TOUR[i][1]} else\n"
    slots += f"  {TOUR[-1][0]} - {TOUR[-2][1]} {TOUR[-1][1]} " + "then " * len(ends)
    scene = "\n".join("  " + " ".join(f"wd-season@ {i} =" for i in when) + " |" * (len(when) - 1) + f" if 1 else 0 then {cell} wdl!"
                      for cell, when in season_cells().items())
    sky = "\n".join(DNS.sky_forth("wdl-sky", "wds", ix, "Sky", LIGHTS, SKY_CELLS, warm_opacity=WARM_OPACITY, sod="wd-look@"))
    return rf"""
\ The camera. A shot leaves eye x y z and aim x y z; the tour eases from one to the next.
: wdl-wide
  {c['beat']} wdl@ {tl.LOOP:g} / sin-rev {DRIFT * s:g} * {WIDE_EYE[0] * s:g} + {WIDE_EYE[1] * s:g} {WIDE_EYE[2] * s:g}
  {WIDE_AIM[0] * s:g} {WIDE_AIM[1] * s:g} {WIDE_AIM[2] * s:g} ;
: wdl-brood
  {c['brood']} wdl@ 7 - 0 max {LONG_FILE:g} * 1198 wdl!
  {n['hen'] + 3} wdl@ if {n['hen']} wdl@ 1190 wdl! {n['hen'] + 1} wdl@ 1191 wdl! else {tl.HOME[0] * s:g} 1190 wdl! {tl.HOME[1] * s:g} 1191 wdl! then
  1190 wdl@ {-tl.HOME[0] * s:g} + dup * 1191 wdl@ {-tl.HOME[1] * s:g} + dup * + sqrt {OPEN * s:g} / wd-sm
  dup 1 swap - {HOME_BACK:g} * 1198 wdl@ + 1 + 1199 wdl! {FILE_MIDDLE * s:g} 1198 wdl@ {s:g} * + * 1192 wdl!
  {n['hen'] + 2} wdl@ sincos-rev 1192 wdl@ * negate 1190 wdl@ + 1190 wdl! 1192 wdl@ * negate 1191 wdl@ + 1191 wdl!
  1190 wdl@ 1199 wdl@ {BROOD_EYE[0] * s:g} * + 1191 wdl@ 1199 wdl@ {BROOD_EYE[1] * s:g} * + 1199 wdl@ {BROOD_EYE[2] * s:g} * {AIM_Z * s:g} +
  1190 wdl@ 1191 wdl@ {AIM_Z * s:g} ;
: wdl-wood
  {n['wood_drake']} wdl@ {n['wood_hen']} wdl@ + 2 / 1190 wdl! {n['wood_drake'] + 1} wdl@ {n['wood_hen'] + 1} wdl@ + 2 / 1191 wdl!
  {eye_aim(WOOD_EYE, '1190 wdl@', '1191 wdl@')} ;
: wdl-merganser
  {eye_aim(MERGANSER_EYE, f"{n['merganser']} wdl@", f"{n['merganser'] + 1} wdl@")} ;
: wdl-touring wd-view@ 0 = ;
: wdl-sees ( shot -- shot ) \ the wide shot when there would be nothing in this one
  wd-season@ {seasons['Winter']} = if drop {WIDE} then
  dup {MERGANSER} = wd-season@ {seasons['Summer']} = & if drop {WIDE} then
  dup {BROOD} = wdl-touring & {n['hen'] + 3} wdl@ 0 = & {c['mode']} wdl@ {tl.TIMES.index('Fast day')} <> & if drop {WIDE} then ;
: wdl-shot ( shot base -- )
  >r wdl-sees
  dup {BROOD} = if drop wdl-brood else dup {WOOD} = if drop wdl-wood else {MERGANSER} = if wdl-merganser else wdl-wide then then then
  r@ 5 + wdl! r@ 4 + wdl! r@ 3 + wdl! r@ 2 + wdl! r@ 1 + wdl! r> wdl! ;
: wdl-slot ( beat -- since from to )
{slots};
: wdl-aimed ( index -- ) >r {SHOT + 3} wdl@ {SHOT + 4} wdl@ {SHOT + 5} wdl@ r> wdl-xyz ;
: wdl-stands ( index -- ) >r {SHOT} wdl@ {SHOT + 1} wdl@ {SHOT + 2} wdl@ r> wdl-xyz ;
: wdl-camera
  wdl-touring if
    {c['beat']} wdl@ wdl-slot {SHOT_B} wdl-shot {SHOT_A} wdl-shot {EASE:g} / wd-sm 1197 wdl!
    6 0 do i {SHOT_A} + wdl@ i {SHOT_B} + wdl@ 1197 wdl@ wd-mix i {SHOT} + wdl! loop
  else wd-view@ 1 - {SHOT} wdl-shot then
  {ix['LookAt']} wdl-aimed {ix['Camera']} wdl-stands {ix['cs_wide']} wdl-stands ;
\ The light and the sky, from the clock villages' day_night.py with this level's hours.
: wds! write-mailbox ; : wds@ read-mailbox ; : wds-sm wd-sm ; : wds-s 1180 ; : wds-f 1181 ; : wds-w 1182 ;
{sky}
: wdl-scene
{scene} ;
: wdl-count here {DICTIONARY} wdl! {TICKS} wdl@ 1 + 1000 min {TICKS} wdl! ;
: wdl-tick wd-tick wdl-camera wdl-sky wdl-scene wdl-count ;
wdl-tick
"""


def script(ix, fields, wake_opacity):
    text = director.script(bindings(fields))
    last = "wd-tick\n"
    assert text.endswith("\n" + last)
    out = prelude(ix, wake_opacity) + text[: -len(last)] + after(ix)
    assert out.isascii()
    return out
