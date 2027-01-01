"""Marigold kit: compile the camera (marigold_camera.py) to a village's zForth director, one for one.

Journey (the default) and Still, from local WALL_MINUTE and WALL_SECOND; the desktop override (layout.VIEW_MAILBOX)
picks Still or a review view. There is no settings holder yet: Camera motion arrives with the settings in Phase 6,
until then Still is reached through the override. The camera words are Yule Lads' Cove's
(wflevels/iceland_cuckoo_village/director.py, camera_words). A village adds its own cells and words:

    d = Director(layout, camera, cells=['b'], words=['backdrop'])
    d.script(ix, title, extra=[lines], calls=['mc-backdrop'])     ix: actor name -> runtime index
"""
from __future__ import annotations

from marigold_forth import CELL0, Cells, common, n

# The actors every director writes to (marigold_export.py asserts each exists).
ACTORS = ['Camera', 'cs_main', 'LookAt']


class Director:
    def __init__(self, layout, camera, cells=(), words=(), overrides=()):
        """overrides: the village's own override mailboxes, which the scratch cells must stay below."""
        self.L, self.camera = layout, camera
        names = ['t', 'sc', 'mi', 'tq', 'hold', 'gg', 'uu', 'u2', 'v', *cells]
        known = ['sm', 'frac', 'mod', 'wx', 'wy', 'wz', 'wa', 'wb', 'wc', 'front', 'cam', *words, 'tick'] + \
            [f'leg{i}' for i in range(len(layout.JOURNEY))] + [f'view{k}' for k in range(len(layout.REVIEW))]
        self.cells = Cells(names, known)
        self.get, self.put = self.cells.get, self.cells.put
        assert CELL0 + len(names) <= min(layout.VIEW_MAILBOX, *overrides, 700), 'scratch cells run into the override mailboxes'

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

    def script(self, ix, title, extra=(), calls=()):
        get, put, L = self.get, self.put, self.L
        out = common(title) + self.cells.definitions() + self.camera_words(ix) + list(extra)
        views = ' '.join(f'{get("v")} {k + 2} = if mc-view{k} then' for k in range(len(L.REVIEW)))
        out += [
            ': mc-tick',
            f'  INDEXOF_WALL_SECOND mc@ {put("sc")} INDEXOF_WALL_MINUTE mc@ {put("mi")}',
            f'  {L.VIEW_MAILBOX} mc@ {put("v")}',
            f'  {get("v")} 0 = if mc-cam then {get("v")} 1 = if mc-front then {views}',
            '  ' + ' '.join([*calls, ';']),
            'mc-tick',
        ]
        return '\n'.join(out) + '\n'
