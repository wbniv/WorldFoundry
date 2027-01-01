"""Marigold kit: compile the camera (marigold_camera.py), the clock (marigold_clock.py) and the troupe (marigold_troupe.py) to a village's zForth
director, one for one.

Journey (the default) and Still, from local WALL_MINUTE and WALL_SECOND; the desktop override (layout.VIEW_MAILBOX)
picks Still or a review view. There is no settings holder yet: Camera motion arrives with the settings in Phase 6,
until then Still is reached through the override. The camera words are Yule Lads' Cove's
(wflevels/iceland_cuckoo_village/director.py, camera_words). A village adds its own cells and words:

    d = Director(layout, camera, clock, troupe, cells=['b'], words=['backdrop'])
    d.script(ix, title, extra=[lines], calls=['mc-backdrop'])     ix: actor name -> runtime index
"""
from __future__ import annotations

import marigold_clock as CK
from marigold_forth import CELL0, Cells, common, n, window

# The actors every director writes to (marigold_export.py asserts each exists).
ACTORS = ['Camera', 'cs_main', 'LookAt', *CK.ACTORS, *(f'Performer{k}' for k in (1, 2, 3, 4))]


class Director:
    def __init__(self, layout, camera, clock, troupe, cells=(), words=(), overrides=()):
        """overrides: the village's own override mailboxes, which the scratch cells must stay below."""
        self.L, self.camera, self.clock, self.troupe = layout, camera, clock, troupe
        names = ['sc', 'mi', 'hr', 'nu', 'nc', 'end', 'door', 'out', 'k', 'bob', 'y', 'z', 'tq', 'hold', 'gg', 'uu', 'u2', 'v', *cells]
        names += [c for c in troupe.cells if c not in names]          # scratch: each word fills what it reads
        known = ['sm', 'frac', 'mod', 'wx', 'wy', 'wz', 'wa', 'wb', 'wc', 'front', 'cam', 'hands', 'dial', 'hatch', 'troupe', *words, 'tick'] + \
            [f'leg{i}' for i in range(len(layout.JOURNEY))] + [f'view{k}' for k in range(len(layout.REVIEW))]
        self.cells = Cells(names, known)
        self.get, self.put = self.cells.get, self.cells.put
        assert CELL0 + len(names) <= min(layout.VIEW_MAILBOX, layout.NUMERALS_MAILBOX, *overrides, 700), 'scratch cells run into the override mailboxes'

    def camera_words(self, ix):
        cam, shot, look = ix['Camera'], ix['cs_main'], ix['LookAt']

        def write(k):
            if k < 3:
                return f'dup {cam} mc-w{"xyz"[k]} {shot} mc-w{"xyz"[k]}'
            return f'{look} mc-w{"xyz"[k - 3]}'

        def pose(name, values):
            return f': mc-{name} ' + ' '.join(f'{n(v)} {write(k)}' for k, v in enumerate(values)) + ' ;'

        get, put = self.get, self.put
        out = [pose('front', self.L.FRONT)]
        out += [pose(f'view{k}', p) for k, p in enumerate(self.L.REVIEW.values())]
        tau = self.camera.knots()
        legs = len(self.L.JOURNEY)
        for i in range(legs):
            out.append(f': mc-leg{i} {get("uu")} {n(tau[i])} - {n(tau[i + 1] - tau[i])} / {put("u2")}')
            for k, (a, b, c, d) in enumerate(self.camera.coefficients(i)):
                u = get('u2')
                out.append(f'  {u} {n(a)} * {n(b)} + {u} * {n(c)} + {u} * {n(d)} + {write(k)}')
            out.append(' ;')
        e = self.L.LAP_EASE
        v = 1 / (1 - e)
        out += [
            ': mc-cam',
            f'  {get("mi")} 15 mc-mod 60 * {get("sc")} + {put("tq")}',
            f'  {get("mi")} 15 < if {n(self.L.HOLD_HOUR)} else {n(self.L.HOLD_QUARTER)} then {put("hold")}',
            f'  {get("tq")} {get("hold")} < if mc-front else',
            f'  {get("tq")} {get("hold")} - 900 {get("hold")} - / {self.L.LAPS_PER_QUARTER} * mc-frac {put("gg")}',
            f'  {get("gg")} {n(e)} < if {get("gg")} dup * {n(v / (2 * e))} * else',
            f'  {get("gg")} {n(1 - e)} > if 1 1 {get("gg")} - dup * {n(v / (2 * e))} * - else',
            f'  {get("gg")} {n(e / 2)} - {n(v)} * then then {put("uu")}',
        ]
        for i in range(legs - 1):
            out.append(f'  {get("uu")} {n(tau[i + 1])} < if mc-leg{i} else')
        out.append(f'  mc-leg{legs - 1} ' + 'then ' * (legs - 1))
        out.append('  then ;')
        return out

    def clock_words(self, ix):
        """marigold_clock.Clock.writes and cells. A zForth comparison gives a flag to use with & and if, never 1."""
        get, put, c = self.get, self.put, self.clock
        sc, since_end = get('sc'), f'{get("sc")} {get("end")} -'
        flag = 'if 1 else 0 then'
        roman, (early, late) = CK.RING_CELLS['roman'][0], CK.RING_CELLS['arabic']
        return [
            ': mc-hands',
            f'  {get("mi")} {sc} 60 / + 60 / {ix["DialMinuteHand"]} mc-wb',
            f'  {get("hr")} 12 mc-mod {get("mi")} 60 / + {sc} 3600 / + 12 / {ix["DialHourHand"]} mc-wb ;',
            ': mc-dial',
            f'  {get("hr")} 6 >= {get("hr")} 18 < & if 1 0 else 0 1 then {CK.MOON_CELL} mc! {CK.SUN_CELL} mc!',
            f'  {self.L.NUMERALS_MAILBOX} mc@ {put("nu")}',
            f'  {get("nu")} 0 = {flag} {roman} mc!',
            f'  {get("nu")} 1 = {get("hr")} 12 < & {flag} {early} mc!',
            f'  {get("nu")} 1 = {get("hr")} 12 >= & {flag} {late} mc! ;',
            ': mc-hatch',
            f'  0 {put("door")} 0 {put("out")} 0 {put("bob")}',
            f'  {get("mi")} 0 = {sc} {n(CK.SHOW_LEN)} < & if',
            f'    {get("hr")} 12 mc-mod dup 0 = if drop 12 then {put("nc")}',
            f'    {get("nc")} 1 - {n(CK.CALL_GAP)} * {n(CK.CALL_FIRST + CK.BOB_LEN)} + {put("end")}',
            f'    {window(sc, *CK.DOORS)} 1 {since_end} {n(CK.SHUT[0])} - {n(CK.SHUT[1])} / mc-sm - * {put("door")}',
            f'    {window(sc, *CK.OUT)} {since_end} {n(CK.IN[0])} - {n(CK.IN[1])} / mc-sm - {put("out")}',
            f'    {sc} {n(CK.CALL_FIRST)} - {n(CK.CALL_GAP)} / floor {put("k")}',
            f'    {sc} {n(CK.CALL_FIRST)} - {get("k")} {n(CK.CALL_GAP)} * - {n(CK.BOB_LEN)} / {put("u2")}',
            f'    {get("k")} 0 >= {get("k")} {get("nc")} < & {get("u2")} 1 < & if',
            f'      4 {get("u2")} * 1 {get("u2")} - * {put("bob")}',
            '    then',
            '  then',
            f'  {get("door")} {n(CK.DOOR_OPEN)} * dup {ix["HatchR"]} mc-wc negate {ix["HatchL"]} mc-wc',
            f'  {n(c.face + CK.XOLO_HIDDEN)} {get("out")} {n(CK.XOLO_READY - CK.XOLO_HIDDEN)} * + '
            f'{get("bob")} {n(CK.XOLO_LUNGE)} * - {put("y")}',
            f'  {n(c.floor)} {get("bob")} {n(CK.XOLO_RISE)} * + {put("z")}',
            f'  {get("y")} {ix["XoloBody"]} mc-wy {get("z")} {ix["XoloBody"]} mc-wz',
            f'  {get("y")} {n(CK.XOLO_NECK[0])} + {ix["XoloHead"]} mc-wy {get("z")} {n(CK.XOLO_NECK[1])} + {ix["XoloHead"]} mc-wz',
            f'  {get("bob")} {n(CK.XOLO_NOD)} * {ix["XoloHead"]} mc-wa ;',
        ]

    def script(self, ix, title, extra=(), calls=()):
        get, put, L = self.get, self.put, self.L
        out = common(title) + self.cells.definitions() + self.camera_words(ix) + self.clock_words(ix) + self.troupe.words(self.cells, ix) + list(extra)
        views = ' '.join(f'{get("v")} {k + 2} = if mc-view{k} then' for k in range(len(L.REVIEW)))
        out += [
            ': mc-tick',
            f'  INDEXOF_WALL_SECOND mc@ {put("sc")} INDEXOF_WALL_MINUTE mc@ {put("mi")} '
            f'INDEXOF_WALL_HOUR mc@ {put("hr")}',
            f'  {L.VIEW_MAILBOX} mc@ {put("v")}',
            f'  {get("v")} 0 = if mc-cam then {get("v")} 1 = if mc-front then {views}',
            '  ' + ' '.join(['mc-hands mc-dial mc-hatch mc-troupe', *calls, ';']),
            'mc-tick',
        ]
        return '\n'.join(out) + '\n'
