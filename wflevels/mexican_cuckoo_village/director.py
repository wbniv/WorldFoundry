"""Compile timeline.py's formulas to Marigold Plaza's zForth director, one for one (Phase 1: the cameras).

Journey (the default) and Still, from local WALL_MINUTE and WALL_SECOND; the desktop overrides (layout.VIEW_MAILBOX,
layout.BACKDROP_MAILBOX) pick Still, a review view or a backdrop trial. Phase 1 has no settings holder: Camera
motion arrives with the settings in Phase 6, until then Still is reached through the override. The camera words are
Yule Lads' Cove's (wflevels/iceland_cuckoo_village/director.py, camera_words).

    script(ix) -> str     ix: actor name -> runtime index (generate.py, in the order it creates the actors)
"""
from __future__ import annotations

import layout as L
import timeline as tl
from forth import CELL0, Cells, common, n

CELLS = ['t', 'sc', 'mi', 'tq', 'hold', 'gg', 'uu', 'u2', 'v', 'b']
WORDS = ['sm', 'frac', 'mod', 'wx', 'wy', 'wz', 'wa', 'wb', 'wc', 'front', 'cam', 'backdrop', 'tick'] + \
    [f'leg{i}' for i in range(len(L.JOURNEY))] + [f'view{k}' for k in range(len(L.REVIEW))]
C = Cells(CELLS, WORDS)
get, put = C.get, C.put
assert CELL0 + len(CELLS) <= min(L.VIEW_MAILBOX, L.BACKDROP_MAILBOX), 'scratch cells run into the override mailboxes'


def camera_words(ix):
    cam, shot, look = ix['Camera'], ix['cs_main'], ix['LookAt']

    def write(k):
        if k < 3:
            return f'dup {cam} mc-w{"xyz"[k]} {shot} mc-w{"xyz"[k]}'
        return f'{look} mc-w{"xyz"[k - 3]}'

    def pose(name, values):
        return f': mc-{name} ' + ' '.join(f'{n(v)} {write(k)}' for k, v in enumerate(values)) + ' ;'

    out = [pose('front', L.FRONT)]
    out += [pose(f'view{k}', p) for k, p in enumerate(L.REVIEW.values())]
    tau = tl.knots()
    legs = len(L.JOURNEY)
    for i in range(legs):
        out.append(f': mc-leg{i} {get("uu")} {n(tau[i])} - {n(tau[i + 1] - tau[i])} / {put("u2")}')
        for k, (a, b, c, d) in enumerate(tl.coefficients(i)):
            u = get('u2')
            out.append(f'  {u} {n(a)} * {n(b)} + {u} * {n(c)} + {u} * {n(d)} + {write(k)}')
        out.append(' ;')
    e = L.LAP_EASE
    v = 1 / (1 - e)
    out += [
        ': mc-cam',
        f'  {get("mi")} 15 mc-mod 60 * {get("sc")} + {put("tq")}',
        f'  {get("mi")} 15 < if {n(L.HOLD_HOUR)} else {n(L.HOLD_QUARTER)} then {put("hold")}',
        f'  {get("tq")} {get("hold")} < if mc-front else',
        f'  {get("tq")} {get("hold")} - 900 {get("hold")} - / {L.LAPS_PER_QUARTER} * mc-frac {put("gg")}',
        f'  {get("gg")} {n(e)} < if {get("gg")} dup * {n(v / (2 * e))} * else',
        f'  {get("gg")} {n(1 - e)} > if 1 1 {get("gg")} - dup * {n(v / (2 * e))} * - else',
        f'  {get("gg")} {n(e / 2)} - {n(v)} * then then {put("uu")}',
    ]
    for i in range(legs - 1):
        out.append(f'  {get("uu")} {n(tau[i + 1])} < if mc-leg{i} else')
    out.append(f'  mc-leg{legs - 1} ' + 'then ' * (legs - 1))
    out.append('  then ;')
    return out


def backdrop_words():
    out = [': mc-backdrop', f'  {L.BACKDROP_MAILBOX} mc@ {put("b")}']
    for k, key in enumerate(L.BACKDROPS):
        if key in L.BACKDROP_CELLS:
            out.append(f'  {get("b")} {k} = if 1 else 0 then {L.BACKDROP_CELLS[key]} mc!')
    out[-1] += ' ;'
    return out


def script(ix):
    out = common('Marigold Plaza director (wflevels/mexican_cuckoo_village/director.py)') + C.definitions()
    out += camera_words(ix) + backdrop_words()
    views = ' '.join(f'{get("v")} {k + 2} = if mc-view{k} then' for k in range(len(L.REVIEW)))
    out += [
        ': mc-tick',
        f'  INDEXOF_WALL_SECOND mc@ {put("sc")} INDEXOF_WALL_MINUTE mc@ {put("mi")}',
        f'  {L.VIEW_MAILBOX} mc@ {put("v")}',
        f'  {get("v")} 0 = if mc-cam then {get("v")} 1 = if mc-front then {views}',
        '  mc-backdrop ;',
        'mc-tick',
    ]
    return '\n'.join(out) + '\n'


# The actors the director writes to (generate.py asserts each exists).
ACTORS = ['Camera', 'cs_main', 'LookAt']
