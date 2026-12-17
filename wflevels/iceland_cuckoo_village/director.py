"""Compile timeline.py's formulas to Yule Lads' Cove's zForth director, one for one.

The director poses moving pieces from local time and shows the Yule shoe from local WALL_DAY.
tests/verify_iceland_cuckoo_village_forth.py runs this script in the engine's VM and compares it with
timeline.frame. The solos take their time from the second of the minute, as Lantern Bridge's do.

Settings: the words ic-still, ic-houses, ic-lights and ic-numerals read Camera motion, Houses, Window lights and
Numerals from the IcelandVillageSettings holder with property@ ( actor field -- value valid ), field indices from the
catalog tool at export; an absent holder or field gives the .oas default (layout.SETTINGS).

    script(ix, fields) -> str     ix: actor name -> runtime index; fields: field label -> catalog index
"""
from __future__ import annotations

import layout as L
import numerals as N
import timeline as tl
from timeline import tod
from forth import Cells, bump, common, n, window

LANE_C0 = L.P.bay_y(0.0) - L.LANE_SETBACK          # lane_y(x) = LANE_C0 - LANE_A * x * x
LANE_A = L.P.bay_y(0.0) - L.P.bay_y(1.0)
assert all(abs(L.lane_y(x) - (LANE_C0 - LANE_A * x * x)) < 1e-12 for x in (-20.0, -3.3, 0.0, 7.7, 21.0)), \
    'the plan\'s bay arc is no longer a parabola about x = 0: update the lane words'

CELLS = ['t', 'sod', 'hr', 'mi', 'sc', 'mday', 'show', 'o1', 'o2', 'r1', 'r2', 'adv', 'env', 'walk', 'gate',
         'ct1', 'ct2', 'ct3', 'ct4', 'q', 'x', 'y', 'z', 'c', 'e', 'g', 'wk', 'ph', 'tb', 'w', 'cc', 'lx', 'ly',
         'sf', 'se', 'sw', 'sg', 'lid', 'py', 'pz', 'pa', 'nc', 'end', 'k', 'u', 'b', 'day', 'warm', 'tq', 'hold',
         'uu', 'u2', 'gg', 'nh', 'li', 'nu', 'civil', 'month', 'dom', 'smk', 'sea-on', 'boat-on', 'sky-low', 'tod',
         'wi', 'wt', 'wdx', 'wdy', 'wup', 'wsz', 'wgr', 'wfi', 'wfo', 'wop', 'wsp']
WORDS = (['sm', 'frac', 'mod', 'wx', 'wy', 'wz', 'wa', 'wb', 'wc', 'still', 'houses', 'lights', 'numerals', 'seasonal', 'smoke', 'surf', 'fall', 'grass', 'birds', 'sky-visible', 'clockwork', 'sea-motion', 'boat-motion', 'sky-detail', 'time-preview', 'civil-date', 'hands', 'show-words',
          'solo-words', 'puffin', 'wisp', 'life', 'sky', 'homes', 'front', 'cam', 'tick']
         + [f'lad{k + 1}' for k in range(L.N)] + [f'leg{i}' for i in range(len(L.JOURNEY))])
C = Cells(CELLS, WORDS)
get, put = C.get, C.put


def settings(ix, fields):
    """The level-building recipe's pattern: OWNER FIELD property@ if else drop DEFAULT then. Window lights is 0 or 1
    and only ever used through & and if."""
    who = ix[L.SETTINGS_TYPE]
    return [f': ic-{word} {who} {fields[label]} property@ if else drop {default} then ;' for word, label, default in L.SETTINGS]


def shared():
    """The hour show's and the solo's shared timing, once a frame (timeline.lad's o1 ... r2, advance, envelopes)."""
    t, sc = get('t'), get('sc')
    return [
        ': ic-show-words',
        f'  {window(t, 0.6, 1.0)} {put("o1")} {window(t, 1.3, 1.7)} {put("o2")}',
        f'  {window(t, 16.4, 3.0)} {put("r1")} {window(t, 19.8, 2.1)} {put("r2")}',
        f'  {t} 3.5 - 3 / 0 max 4 min {put("q")}',
        f'  {get("q")} floor {get("q")} ic-frac .5 / ic-sm + {n(L.ADVANCE / 4)} * {put("adv")}',
        f'  {bump(t, 3.2, 0.6, 15.6, 0.4)} {put("env")}',
        f'  {bump(t, 0.6, 0.3, 2.8, 0.3)} {bump(t, 16.4, 0.3, 21.7, 0.3)} + {put("walk")}',
        f'  {bump(t, 0.0, 0.8, 22.0, 1.5)} {put("gate")}',
        f'  {window(t, 1.4, 1.2)} {put("ct1")} {window(t, 3.2, 0.6)} {put("ct2")}',
        f'  {window(t, 16.0, 1.0)} {put("ct3")} {window(t, 19.0, 1.0)} {put("ct4")} ;',
        ': ic-solo-words',
        f'  {bump(sc, 0.4, 1.5, 5.6, 1.5)} {put("sf")} {bump(sc, 1.6, 0.5, 5.4, 0.4)} {put("se")}',
        f'  {bump(sc, 0.4, 0.3, 1.9, 0.3)} {bump(sc, 5.6, 0.3, 7.1, 0.3)} + {put("sw")}',
        f'  {bump(sc, 0.0, 0.6, 7.1, 0.8)} {put("sg")} ;',
    ]


def wave(kind):
    ph = get('ph')
    return {'sin': f'{ph} sin-rev', 'pos': f'{ph} sin-rev 0 max', 'abs': f'{ph} sin-rev abs',
            'lift': f'.5 .5 {ph} cos-rev * -'}[kind]


def term(coef, var):
    """`coef * var +` for an accumulating expression, nothing when coef is 0."""
    return '' if coef == 0 else f' {n(coef)} {get(var)} * +'


def lad_word(k, ix):
    cast, bay = L.CAST[k], L.BAYS[k]
    num = k + 1
    hx, hy = L.HOME[k]
    px, py = L.STEP[k]
    ax, ay = L.APPROACH[k]
    mx, my = L.MARKS[k]
    ex = mx - L.ADVANCE
    ch = bay['c']
    body, prop, gl, gr = ix[f'Lad{num}'], ix[f'Prop{num}'], ix[f'GateL{num}'], ix[f'GateR{num}']
    out = [f': ic-lad{num}',
           f'  {n(hx)} {put("x")} {n(hy)} {put("y")} {n(ch)} {put("c")} 0 {put("e")} 0 {put("g")} 0 {put("wk")} '
           f'0 {put("ph")} 0 {put("tb")}',
           f'  {get("show")} if',
           f'    {n(hx)}{term(px - hx, "o1")}{term(mx - px, "o2")} {get("adv")} -{term(ax - ex, "r1")}{term(hx - ax, "r2")} '
           f'{put("x")}',
           f'    {n(mx)} {get("adv")} - dup * {n(-LANE_A)} * {n(LANE_C0 - my)} + {n(hy)} +'
           f'{term(py - hy, "o1")}{term(my - py, "o2")}{term(ay - L.lane_y(ex), "r1")}{term(hy - ay, "r2")} {put("y")}',
           f'    {n(ch)}{term(-ch, "ct1")} .125 {get("ct2")} * - .375 {get("ct3")} * -{term(0.5 + ch, "ct4")} {put("c")}',
           f'    {get("env")} {put("e")} {get("t")} {n(3.2 + L.STAGGER * k)} - {n(cast["period"])} / {put("ph")}',
           f'    {get("walk")} {put("wk")} {get("gate")} {put("g")} {get("t")} {put("tb")}']
    solo = [m for m, j in L.SOLOS.items() if j == k]
    if solo:
        out += [f'  else {get("mi")} {solo[0]} = {get("sc")} {n(tl.SOLO_LEN)} < & if',
                f'    {n(bay["nx"] * L.SOLO_STEP)} {get("sf")} * {n(hx)} + {put("x")}',
                f'    {n(bay["ny"] * L.SOLO_STEP)} {get("sf")} * {n(hy)} + {put("y")}',
                f'    {get("se")} {put("e")} {get("sc")} 1.6 - {n(cast["period"])} / {put("ph")}',
                f'    {get("sw")} {put("wk")} {get("sg")} {put("g")} {get("sc")} {put("tb")}',
                '  then then']
    else:
        out.append('  then')
    bdz, bda, bdc = cast['body_g']
    bx, by, bz = cast['prop_base']
    gdx, gdy, gdz, gda, gdb, gdc = cast['prop_g']
    w = get('w')
    out += [
        f'  {get("e")} {wave(cast["wave"])} * {put("w")}',
        f'  {get("c")}{term(bdc, "w")} {put("cc")}',
        f'  {n(0.05 * L.CAST_SCALE)} {get("wk")} * {get("tb")} .4 / sin-rev abs *{term(bdz, "w")} {put("z")}',
        f'  {get("x")} {body} ic-wx {get("y")} {body} ic-wy {get("z")} {body} ic-wz '
        f'{n(bda)} {w} * {body} ic-wa {get("cc")} {body} ic-wc',
        f'  {n(bx)}{term(gdx, "w")} {put("lx")} {n(by)}{term(gdy, "w")} {put("ly")}',
        f'  {get("lx")} {get("cc")} cos-rev * {get("ly")} {get("cc")} sin-rev * - {get("x")} + {prop} ic-wx',
        f'  {get("lx")} {get("cc")} sin-rev * {get("ly")} {get("cc")} cos-rev * + {get("y")} + {prop} ic-wy',
        f'  {get("z")} {n(bz)} +{term(gdz, "w")} {prop} ic-wz',
        f'  {n(gda)} {w} * {prop} ic-wa {n(gdb)} {w} * {prop} ic-wb {get("cc")}{term(gdc, "w")} {prop} ic-wc',
        f'  {n(ch)} .25 {get("g")} * - {gl} ic-wc {n(ch)} .25 {get("g")} * + {gr} ic-wc ;',
    ]
    return out


def puffin_word(ix):
    t = get('t')
    return [
        ': ic-puffin',
        f'  0 {put("lid")} {n(L.PUFFIN_HIDDEN_Y)} {put("py")} {n(L.SHELF_Z)} {put("pz")} 0 {put("pa")}',
        f'  {get("hr")} 12 ic-mod dup 0 = if drop 12 then {put("nc")}',
        f'  {get("show")} if',
        f'    .3 {bump(t, 0.0, 0.6, 22.2, 1.3)} * {put("lid")}',
        f'    {get("nc")} 1 - {n(L.CALL_GAP)} * {n(L.CALL_FIRST + L.BOB_LEN)} + {put("end")}',
        f'    {window(t, 0.2, 0.7)} {t} {get("end")} - .4 - 1.2 / ic-sm - '
        f'{n(L.PUFFIN_READY_Y - L.PUFFIN_HIDDEN_Y)} * {n(L.PUFFIN_HIDDEN_Y)} + {put("py")}',
        f'    {t} {n(L.CALL_FIRST)} - {n(L.CALL_GAP)} / floor {put("k")}',
        f'    {t} {n(L.CALL_FIRST)} - {get("k")} {n(L.CALL_GAP)} * - {n(L.BOB_LEN)} / {put("u")}',
        f'    {get("k")} 0 >= {get("k")} {get("nc")} < & {get("u")} 1 < & if',
        f'      4 {get("u")} * 1 {get("u")} - * {put("b")}',
        f'      {get("py")} {n(0.12 * L.PUFFIN_SCALE)} {get("b")} * - {put("py")} {get("pz")} {n(0.08 * L.PUFFIN_SCALE)} {get("b")} * + {put("pz")} '
        f'.1 {get("b")} * {put("pa")}',
        '    then',
        '  then',
        f'  {get("lid")} negate {ix["Hatch"]} ic-wa',
        f'  {get("py")} {ix["Puffin"]} ic-wy {get("pz")} {ix["Puffin"]} ic-wz {get("pa")} {ix["Puffin"]} ic-wa ;',
    ]


def world_words(ix):
    t = get('t')
    smoke_period = 'ic-smoke-cycle 0 = if 6 else ic-smoke-cycle 1 = if 9 else ic-smoke-cycle 2 = if 12 else 18 then then then'
    wind_period = 'ic-wind-cycle 0 = if 60 else ic-wind-cycle 1 = if 120 else ic-wind-cycle 2 = if 300 else 600 then then then'
    # Gregorian conversion shared with Advent's civil_from_days: (WALL_DAY -- month day).
    out = [
        f': ic-civil-date 730425 + dup 146097 / floor 146097 * - dup {put("civil")} '
        f'dup 1460 / floor - {get("civil")} 36524 / floor + {get("civil")} 146096 / floor - 365 / floor '
        f'dup 365 * over 4 / floor + swap 100 / floor - {get("civil")} swap - '
        'dup 5 * 2 + 153 / floor dup 153 * 2 + 5 / floor rot swap - 1 + '
        'swap dup 10 < if 3 + else 9 - then swap ;',
        ': ic-hands',
        f'  {get("mi")} {get("sc")} 60 / + 60 / {ix["minute_hand"]} ic-wb',
        f'  {get("hr")} 12 ic-mod {get("mi")} 60 / + {get("sc")} 3600 / + 12 / {ix["hour_hand"]} ic-wb ;',
        # One wisp of chimney smoke: ( x y z phase actor -- ), from the frame's shared values set at the end of ic-life.
        ': ic-wisp',
        f'  {put("wi")} {get("wt")} + ic-frac {put("u")}',
        f'  {get("u")} {get("wup")} * + {get("wi")} ic-wz {get("u")} {get("wdy")} * + {get("wi")} ic-wy '
        f'{get("u")} {get("wdx")} * + {get("wi")} ic-wx',
        f'  0 {get("wdy")} 40 / - {get("wi")} ic-wa {get("wdx")} 40 / {get("wi")} ic-wb',
        f'  {get("u")} 100 * {get("wfi")} / ic-sm 1 {get("u")} 100 * {get("wfo")} - 100 {get("wfo")} - / ic-sm - * {get("wop")} * '
        f'3051 {get("wi")} write-actor-mailbox',
        f'  {get("u")} {get("wgr")} * {get("wsz")} + {put("u")}',
        *[f'  {get("u")} {axis} {get("wi")} write-actor-mailbox' for axis in (3040, 3041, 3042)],
        '  ;',
        ': ic-life',
        f'  ic-sea-motion {put("sea-on")} ic-boat-motion {put("boat-on")}',
        f'  {t} {n(L.BOAT_ROCK)} / sin-rev .04 * {get("boat-on")} * {n(L.SEA_Z)} + {ix["Boat"]} ic-wz',
        f'  {t} {n(L.BOAT_ROCK)} / .25 + sin-rev .012 * {get("boat-on")} * {ix["Boat"]} ic-wb',
        f'  {t} {n(L.SEA_SWELL)} / sin-rev .05 * {get("sea-on")} * {n(L.SEA_Z)} + {ix["Sea"]} ic-wz',
    ]
    for i in range(L.WAVES_N):
        out += [f'  {t} {n(L.SEA_SWELL)} / {n(i / 3)} + sin-rev .45 * {get("sea-on")} * {n(L.WAVE_Y)} + {ix[f"Wave{i}"]} ic-wy',
                f'  {t} {n(L.SEA_SWELL)} / sin-rev .05 * {get("sea-on")} * {n(L.SEA_Z + 0.06)} + {ix[f"Wave{i}"]} ic-wz']
    out.append(f'  {n(L.FALL_TOP)} {t} {n(L.FALL_PERIOD)} / ic-frac {n(L.FALL_STEP)} * - {ix["FallStreaks"]} ic-wz')
    for i in range(len(L.GRASS)):
        out += [f'  {t} {n(L.GRASS_PERIODS[0])} / {n(i * 0.17)} + sin-rev .025 * {ix[f"Grass{i}"]} ic-wa',
                f'  {t} {n(L.GRASS_PERIODS[1])} / {n(i * 0.29)} + cos-rev .02 * {ix[f"Grass{i}"]} ic-wb']
    for i in range(L.LEDGE_BIRDS):
        out.append(f'  {t} {n(L.LEDGE_PERIOD)} / {n(i * 0.37)} + sin-rev .12 * {ix[f"LedgePuffin{i}"]} ic-wc')
    out.append(f'  {t} {smoke_period} / {put("wt")} {t} ic-wind * {wind_period} / {put("u")}')
    out += [f'  {get("u")} cos-rev ic-smoke-drift * 100 / {put("wdx")} {get("u")} sin-rev ic-smoke-drift * 100 / {put("wdy")}',
            f'  ic-smoke-rise 100 / {put("wup")} ic-smoke-size 100 / {put("wsz")} ic-smoke-growth 100 / {put("wgr")}',
            f'  ic-smoke-fade-in {put("wfi")} ic-smoke-fade-out {put("wfo")} ic-smoke-opacity 100 / {put("wop")}',
            f'  ic-smoke-spacing 100 / {put("wsp")}']
    for i in L.SMOKES:
        x, y, z = L.chimney(i)
        for wisp, phase in L.WISPS:
            out.append(f'  {n(x)} {n(y)} {n(z)} {i} {get("wsp")} * {n(phase)} + {ix[f"{wisp}{i + 1:02}"]} ic-wisp')
    out[-1] += ' ;'
    out += [
        ': ic-sky',
        f'  {get("sod")} {n(L.DAWN)} - 3600 / ic-sm 1 {get("sod")} {n(L.DUSK)} - 3600 / ic-sm - * {put("day")}',
        f'  {get("day")} 1 {get("day")} - * 4 * {put("warm")}',
        f'  {get("day")} 3051 {ix["IcelandSkyDay"]} write-actor-mailbox',
        f'  {get("warm")} .45 * 3051 {ix["IcelandSkyWarm"]} write-actor-mailbox',
        f'  {get("day")} 3051 {ix["IcelandSkyLowDay"]} write-actor-mailbox',
        f'  {get("warm")} .45 * 3051 {ix["IcelandSkyLowWarm"]} write-actor-mailbox',
        f'  ic-sky-detail {put("sky-low")}',
    ]
    for detail, cells in enumerate((L.SKY_CELLS, L.LOW_SKY_CELLS)):
        night_cell, day_cell, warm_cell = cells
        enabled = f'ic-sky-visible {get("sky-low")} {detail} = &'
        out += [f'  {get("day")} .999 < {enabled} & if 1 else 0 then {night_cell} ic!',
                f'  {get("day")} .001 > {enabled} & if 1 else 0 then {day_cell} ic!',
                f'  {get("warm")} .005 > {enabled} & if 1 else 0 then {warm_cell} ic!']
    for actor, night, full, glow in L.LIGHTS:
        for cell, a, b, g in zip((3048, 3049, 3050), night, full, glow):
            out.append(f'  {n(a)} {get("day")} {n(b - a)} * + {get("warm")} {n(g)} * + {cell} {ix[actor]} '
                       'write-actor-mailbox')
    out[-1] += ' ;'
    out += [': ic-homes', f'  ic-houses {put("nh")} ic-lights {put("li")} ic-smoke {put("smk")}']
    for i in range(L.MAX_HOUSES):
        stagger = (i * 5 % 8) * 7.5
        out.append(f'  {i} {get("nh")} < if 1 else 0 then dup {L.HOUSE_CELL0 + i} ic! {get("li")} & {get("mday")} {n(1050 + stagger)} >= '
                   f'{get("mday")} {n(330 + stagger)} < | & if 1 else 0 then {L.LIT_CELL0 + i} ic!')
        out.append(f'  {i} {get("nh")} < {get("smk")} & if 1 else 0 then {L.SMOKE_CELL0 + i} ic!')
    for word, cell in (('surf', L.SURF_CELL), ('fall', L.FALL_CELL), ('grass', L.GRASS_CELL), ('birds', L.BIRDS_CELL)):
        out.append(f'  ic-{word} if 1 else 0 then {cell} ic!')
    out.append(f'  INDEXOF_WALL_DAY ic@ ic-civil-date {put("dom")} {put("month")} '
               f'{get("month")} 12 = {get("dom")} 11 >= & {get("dom")} 24 <= & ic-seasonal & '
               f'if 1 else 0 then {L.YULE_SHOE_CELL} ic!')
    out.append(f'  {get("li")} {get("mday")} 1040 >= {get("mday")} 345 < | & if 1 else 0 then {L.LAMP_CELL} ic!')
    # the dial's label rings: the Numerals style's own ring for this half of the day, the other five hidden
    out.append(f'  ic-numerals {put("nu")}')
    for k, style in enumerate(N.STYLES):
        if style == 'roman':
            out.append(f'  {get("nu")} {k} = if 1 else 0 then {L.DIAL_CELLS[style]} ic!')
        else:
            early, late = L.DIAL_CELLS[style]
            out.append(f'  {get("nu")} {k} = {get("hr")} 12 < & if 1 else 0 then {early} ic! '
                       f'{get("nu")} {k} = {get("hr")} 12 >= & if 1 else 0 then {late} ic!')
    out[-1] += ' ;'
    return out


def camera_words(ix):
    cam, shot, look = ix['Camera'], ix['cs_wide'], ix['LookAt']

    def write(k):
        if k < 3:
            return f'dup {cam} ic-w{"xyz"[k]} {shot} ic-w{"xyz"[k]}'
        return f'{look} ic-w{"xyz"[k - 3]}'

    out = [': ic-front ' + ' '.join(f'{n(v)} {write(k)}' for k, v in enumerate(L.FRONT)) + ' ;']
    tau = tl.knots()
    legs = len(L.JOURNEY)
    for i in range(legs):
        out.append(f': ic-leg{i} {get("uu")} {n(tau[i])} - {n(tau[i + 1] - tau[i])} / {put("u2")}')
        for k, (a, b, c, d) in enumerate(tl.coefficients(i)):
            u = get('u2')
            out.append(f'  {u} {n(a)} * {n(b)} + {u} * {n(c)} + {u} * {n(d)} + {write(k)}')
        out.append(' ;')
    e = L.LAP_EASE
    v = 1 / (1 - e)
    out += [
        ': ic-cam',
        '  ic-still if ic-front else',
        f'  {get("mi")} 15 ic-mod 60 * {get("sc")} + {put("tq")}',
        f'  {get("mi")} 15 < if {n(L.HOLD_HOUR)} else {n(L.HOLD_QUARTER)} then {put("hold")}',
        f'  {get("tq")} {get("hold")} < if ic-front else',
        f'  {get("tq")} {get("hold")} - 900 {get("hold")} - / {L.LAPS_PER_QUARTER} * ic-frac {put("gg")}',
        f'  {get("gg")} {n(e)} < if {get("gg")} dup * {n(v / (2 * e))} * else',
        f'  {get("gg")} {n(1 - e)} > if 1 1 {get("gg")} - dup * {n(v / (2 * e))} * - else',
        f'  {get("gg")} {n(e / 2)} - {n(v)} * then then {put("uu")}',
    ]
    for i in range(legs - 1):
        out.append(f'  {get("uu")} {n(tau[i + 1])} < if ic-leg{i} else')
    out.append(f'  ic-leg{legs - 1} ' + 'then ' * (legs - 1))
    out.append('  then then ;')
    return out


def script(ix, fields):
    out = common("Yule Lads' Cove director (wflevels/iceland_cuckoo_village/director.py)") + C.definitions()
    out += settings(ix, fields) + shared()
    for k in range(L.N):
        out += lad_word(k, ix)
    out += puffin_word(ix) + world_words(ix) + camera_words(ix)
    out += [
        ': ic-tick',
        f'  INDEXOF_WALL_SECOND ic@ {put("sc")} INDEXOF_WALL_MINUTE ic@ {put("mi")} INDEXOF_WALL_HOUR ic@ {put("hr")}',
        f'  {get("mi")} 60 * {get("sc")} + {put("t")}',
        f'  {get("hr")} 3600 * {get("t")} + {put("sod")}',
        f'  ic-time-preview {put("tod")}',
        *[f'  {get("tod")} {mode} = if {seconds} {put("sod")} then'
          for mode, seconds in enumerate(tod.SECONDS) if seconds],
        f'  {get("sod")} 60 / floor {put("mday")}',
        f'  {get("t")} 24 < {put("show")}',
        '  ic-show-words ic-solo-words ic-hands ic-clockwork if '
        + ' '.join(f'ic-lad{k + 1}' for k in range(L.N)) + ' ic-puffin then ic-life ic-sky ic-homes ic-cam ;',
        'ic-tick',
    ]
    return '\n'.join(out) + '\n'


# The actors the director writes to, in the order generate.py creates them (the VM test fakes these indices).
ACTORS = (['minute_hand', 'hour_hand']
          + [f'{kind}{k + 1}' for k in range(L.N) for kind in ('Lad', 'Prop', 'GateL', 'GateR')]
          + ['Hatch', 'Puffin', 'Boat', 'Sea'] + [f'Wave{i}' for i in range(L.WAVES_N)] + ['FallStreaks']
          + [f'Grass{i}' for i in range(len(L.GRASS))] + [f'LedgePuffin{i}' for i in range(L.LEDGE_BIRDS)]
          + [f'{wisp}{i + 1:02}' for i in L.SMOKES for wisp, _ in L.WISPS]
          + ['IcelandSkyNight', 'IcelandSkyDay', 'IcelandSkyWarm', 'IcelandSkyLowNight', 'IcelandSkyLowDay',
             'IcelandSkyLowWarm', 'Sun', 'Ambient', 'Camera', 'cs_wide', 'LookAt',
             L.SETTINGS_TYPE])
