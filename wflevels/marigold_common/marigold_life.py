"""Marigold kit: the village's life outside the show, as a pure function of the local clock and the settings: day and
night, the sky, the windows, the candles, the papel picado, the fountain, the lake, the houses in their order and the
seasonal sets. Both villages use it; the director's zForth (`words`) is compiled from the same formulas, and
tests/verify_marigold_forth.py compares the two in the engine's VM.

    life = Life(houses=35, strings=[...])
    life.frame(hour, minute, second, day, settings) -> (writes, cells, fins)
        writes: (actor, axis or mailbox) -> value;  cells: visibility mailbox -> 0 or 1;  fins: string -> (phase, amplitude)

Plan docs/plans/2026-12-12-mexican-cuckoo-village.md, "World and life" and "Settings" (Phases 4 to 6).
"""
from __future__ import annotations

import datetime as dt
from pathlib import Path
import sys

HOWTO = Path(__file__).resolve().parents[2] / 'docs/howto/cuckoo-clock-village'
COMMON = Path(__file__).resolve().parents[1] / 'clock_common'
for _p in ('day-night-and-sky', 'seasonal-events', 'cloth', 'water'):
    if str(HOWTO / _p) not in sys.path:
        sys.path.insert(0, str(HOWTO / _p))
if str(COMMON) not in sys.path:
    sys.path.insert(0, str(COMMON))
import cloth_strings as CS  # noqa: E402
import day_night as DNS  # noqa: E402
import season_calendar as SC  # noqa: E402
import time_of_day as TOD  # noqa: E402
import water as W  # noqa: E402
from marigold_expr import bump, compiled, forth, frac, less, let, sin, sm, var, write  # noqa: E402
from marigold_forth import n  # noqa: E402
from marigold_troupe import LAP  # noqa: E402
from season_calendar import Annual, Event  # noqa: E402

# (cell, field of MexicanVillageSettings, its default when there is no holder)
SETTINGS = [('tod', 'Time of day', 0), ('still', 'Camera motion', 0), ('parade', 'Parade', 1), ('houses', 'Houses', 18),
            ('nu', 'Numerals', 0), ('season', 'Seasonal events', 1), ('density', 'Marigold density', 0), ('glow', 'Candle glow', 1),
            ('windows', 'Window lights', 1), ('falls', 'Fountain', 1), ('paper', 'Papel picado', 1)]
DEFAULTS = {name: default for name, _, default in SETTINGS}
SETTINGS_TYPE = 'MexicanVillageSettings'

# Visibility mailboxes, the same in both villages.
SKY_CELLS = (740, 741, 742)                      # night, day, twilight
FLAME_CELLS = ((743, 744), (745, 746))           # two groups of candles, each with two flame shapes
GLOW_CELL, PAPER_CELL, FIESTA_CELL, BUNTING_CELL = 747, 748, 749, 750
NEAR_CELL, FAR_CELL, FALLS_CELL = 751, 752, 753  # marigold beds: always with Reduced, and only with Full
MUERTOS_CELL, POSADAS_CELL = 754, 755
HOUSE_CELL, LIT_CELL = 860, 900                  # + the house's index: the house, its lit windows

LIGHTS = DNS.LIGHTS_DUTCH
CANDLES_ON = 0.6                                 # lit while daylight is below this
SPRAY = ((0.70, 0.0), (0.84, 0.45))              # the falling drops' two layers: seconds a spacing (both divide 42), and start
DROP = 0.53                                      # metres from one drop to the next

SEASONAL_EVENTS = (
    Event('Día de Muertos', Annual((10, 31), (11, 3)), 'source read', ('UNESCO', 'México Desconocido (Pátzcuaro)'),
          'Two ofrendas beside the square and a marigold-petal path from the stair', (MUERTOS_CELL,), region='both',
          window_text='31 Oct 00:00 up to 3 Nov 00:00'),
    Event('Independence (the Grito)', Annual((9, 15, 18, 0), (9, 17)), 'source read', ('México Desconocido (the parade)',),
          'Green, white and red bunting in place of the outer strings; no flag or coat of arms', (BUNTING_CELL,), hides=(FIESTA_CELL,),
          region='both', window_text='15 Sep 18:00 up to 17 Sep 00:00'),
    Event('The posadas season', Annual((12, 16), (12, 25)), 'source read', ('Mexico News Daily',),
          'Star lanterns under the arcades and one piñata by the fountain', (POSADAS_CELL,), region='both',
          window_text='16 Dec 00:00 up to 25 Dec 00:00'),
)
assert not SC.problems(SEASONAL_EVENTS), SC.problems(SEASONAL_EVENTS)


def lap_passes(x):
    """When the dancer, who leads the promenade's lap, is nearest a string at x: seconds after the hour."""
    return LAP[0] + (LAP[1] - LAP[0]) * (0.25 if x > 4 else 0.75 if x < -4 else 0.5)


class Life:
    def __init__(self, houses, lit, strings, drift=None, glints='LakeGlints', drops=('FountainDrops1', 'FountainDrops2'), drops_z=0.0):
        """lit: the indices of the houses with windows; strings: (actor, x of its middle); drift: (actor, x) of the canoe
        that drifts; drops_z: the height of the drops' layers at the top of their fall."""
        self.houses, self.lit, self.strings, self.drift = houses, list(lit), list(strings), drift
        self.actors = ['Sun', 'Ambient', 'MarigoldSkyDay', 'MarigoldSkyWarm', glints, *drops, *([drift[0]] if drift else [])]
        sc, day = var('sc'), var('day')
        look = var('real')
        for k in (TOD.DAWN, TOD.DAY, TOD.DUSK, TOD.NIGHT):
            look = less((var('tod') - k) * (var('tod') - k), .25, TOD.SECONDS[k], look)
        P = [let('show', less(var('mi'), .5, less(sc, 24, var('parade'), 0), 0)), let('real', var('hr') * 3600 + var('mi') * 60 + sc), let('look', look),
             let('day', sm((var('look') - DNS.DAWN) / DNS.FADE) * (1 - sm((var('look') - DNS.DUSK) / DNS.FADE))),
             let('warm', 4 * day * (1 - day)),
             write('MarigoldSkyDay', DNS.OPACITY, day), write('MarigoldSkyWarm', DNS.OPACITY, .45 * var('warm'))]
        for actor, night, full, glow in LIGHTS:
            P += [write(actor, cell, a + day * (b - a) + var('warm') * g) for cell, a, b, g in zip(DNS.RGB, night, full, glow)]
        P += [write(glints, 'x', .13 * sin(sc / 12))]
        for actor, (period, start) in zip(drops, SPRAY):
            P.append(write(actor, 'z', drops_z - DROP * frac(sc / period + start)))
        if drift:
            actor, x = drift
            P += [write(actor, 'x', x + .45 * sin(sc / 60)), write(actor, 'b', .006 * sin(sc / 5))]
        # one number a flame group: its two shapes swap at irregular moments that repeat each minute (Cuckoo Village's rule)
        P += [let('fl0', sin(2.3 * sc + .0713) + sin(3.7 * sc + .2087)), let('fl1', sin(2.9 * sc + .3019) + sin(4.3 * sc + .1157))]
        P += [let('gust' + str(k), .10 * var('show') * bump(sc, lap_passes(x) - 2, 1.5, lap_passes(x) + .5, 1.5)) for k, (_, x) in enumerate(self.strings)]
        self.program = P
        self.model = compiled(P)
        self.cells = [s[1] for s in P if s[0] == 'let'] + [name for name, _, _ in SETTINGS] + ['dy', 'on'] + [f'st{k}' for k in range(8)]

    def frame(self, hour, minute, second, day, settings):
        s = {**DEFAULTS, **settings}
        c, writes, _ = self.model({'sc': second, 'mi': minute, 'hr': hour, 'tod': s['tod'], 'parade': s['parade']})
        d, warm = c['day'], c['warm']
        cells = dict(zip(SKY_CELLS, (int(d < .999), int(d > .001), int(warm > .005))))
        on = int(bool(s['glow']) and d < CANDLES_ON)
        for (a, b), f in zip(FLAME_CELLS, (c['fl0'], c['fl1'])):
            cells[a], cells[b] = int(on and f > 0), int(on and f <= 0)
        cells[GLOW_CELL] = on
        cells[PAPER_CELL] = int(bool(s['paper']))
        cells[NEAR_CELL], cells[FAR_CELL] = int(s['density'] < 2), int(s['density'] < 1)
        cells[FALLS_CELL] = int(bool(s['falls']))
        events = SC.cells(SEASONAL_EVENTS, day, c['real'], enabled=bool(s['season']))
        cells.update(events)
        cells[FIESTA_CELL] = int(events[FIESTA_CELL] and s['paper'])
        cells[BUNTING_CELL] = int(events[BUNTING_CELL] and s['paper'])
        mod = c['look'] / 60
        for i in range(self.houses):
            cells[HOUSE_CELL + i] = int(i < s['houses'])
            stagger = (i * 5 % 8) * 7.5
            cells[LIT_CELL + i] = int(i < s['houses'] and bool(s['windows']) and (mod >= 1050 + stagger or mod < 330 + stagger))
        fins = {name: (second * CS.WAVE_RATE + CS.WAVE_STEP * k, CS.WAVE_REST + c[f'gust{k}'])
                for k, (name, _) in enumerate(self.strings)} if s['paper'] else {}
        return writes, cells, fins

    def words(self, get, put, ix, fields):
        """mc-settings (the fields into cells), mc-life (everything above)."""
        who = ix[SETTINGS_TYPE]
        flag = 'if 1 else 0 then'
        out = [': mc-settings']
        for name, label, default in SETTINGS:
            out.append(f'  {who} {fields[label]} property@ if else drop {default} then {put(name)}')
        out.append(' ;')
        body = forth('air', self.program, get, put, ix, 0)
        day, warm = get('day'), get('warm')
        out += body
        out += [': mc-sky', f'  {day} .999 < {flag} {SKY_CELLS[0]} mc! {day} .001 > {flag} {SKY_CELLS[1]} mc! {warm} .005 > {flag} {SKY_CELLS[2]} mc! ;']
        out += [': mc-lit', f'  {get("glow")} {day} {n(CANDLES_ON)} < & {flag} dup {put("on")} {GLOW_CELL} mc!']
        for (a, b), f in zip(FLAME_CELLS, ('fl0', 'fl1')):
            out.append(f'  {get("on")} {get(f)} 0 > & {flag} {a} mc! {get("on")} {get(f)} 0 > if 0 else 1 then & {flag} {b} mc!')
        out.append(f'  {get("paper")} {PAPER_CELL} mc! {get("density")} 2 < {flag} {NEAR_CELL} mc! {get("density")} 1 < {flag} {FAR_CELL} mc! {get("falls")} {FALLS_CELL} mc! ;')
        # the date as a day of a common year (1 March on), from WALL_DAY: 2000 to 2099, every fourth year a leap year
        doy = lambda m, d: (dt.date(2001, m, d) - dt.date(2001, 1, 1)).days  # noqa: E731
        assert all(min(e.window.start[0], e.window.end[0]) > 2 for e in SEASONAL_EVENTS)
        dy, real = get('dy'), get('real')
        out += [': mc-dates',
                f'  INDEXOF_WALL_DAY mc@ 1461 mc-mod dup 366 < if 1 - else 366 - 365 mc-mod then {put("dy")}',
                f'  {get("season")} {dy} {doy(10, 31)} >= {dy} {doy(11, 3)} < & & {flag} {MUERTOS_CELL} mc!',
                f'  {get("season")} {dy} {doy(12, 16)} >= {dy} {doy(12, 25)} < & & {flag} {POSADAS_CELL} mc!',
                f'  {get("season")} {dy} {doy(9, 15)} = {real} 64800 >= & {dy} {doy(9, 16)} = | & {flag} {put("on")}',
                f'  {get("paper")} {get("on")} & {flag} {BUNTING_CELL} mc! {get("paper")} {get("on")} 0 = & {flag} {FIESTA_CELL} mc! ;']
        out += [': mc-houses-show']
        for k in range(8):
            out.append(f'  {get("look")} 60 / dup {n(1050 + 7.5 * k)} >= swap {n(330 + 7.5 * k)} < | {get("windows")} & {flag} {put(f"st{k}")}')
        out += [f'  {self.houses} 0 do i {get("houses")} < if 1 {HOUSE_CELL} i + mc! i 5 * 8 mc-mod mc-st0 + mc@ else 0 {HOUSE_CELL} i + mc! 0 then {LIT_CELL} i + mc! loop ;']
        out += [': mc-paper-wave', f'  {get("paper")} if']
        for k, (name, _) in enumerate(self.strings):
            out.append('    ' + CS.fin_deform_forth(f'{get("sc")} {n(CS.WAVE_RATE)} * {n(CS.WAVE_STEP * k)} +', f'{get(f"gust{k}")} {n(CS.WAVE_REST)} +', ix[name]))
        out += ['  then ;', ': mc-life', '  mc-air mc-sky mc-lit mc-dates mc-houses-show mc-paper-wave ;']
        return out
