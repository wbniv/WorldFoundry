"""clockexpr's tables and cell ranges, run in the engine's real zForth VM against the Python reference.

The Cloudgate Gompa director (layout 2, docs/plans/2026-12-03-gompa-layout-and-paths.md) walks its walkers along long
polylines kept as tables in the dictionary, and switches its prayer-wheel and house cells with one loop each. The cost
cut (same plan, "Cost cut") added exact row reads (trow, also on a keyless array), a bisecting tseg (checked here on a
70-row table), cells_range, and `when` blocks: skipped statements (no writes), and rest=True blocks whose writes hold
the at-rest values Program.finish() takes from the reference. A `fin` statement's fin-deform arguments, which the VM
host records, match the reference too.
"""
import sys
import tempfile
import types
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tests"))
sys.path.insert(0, str(ROOT / "wflevels" / "clock_common"))
import verify_monastery_village_forth as V  # noqa: E402
import verify_minute_machine_forth as mm  # noqa: E402
from clockexpr import Program, X, floor, ite, mn, mx, trow, tseg, tval  # noqa: E402


def program():
    P = Program('mg', cells_max=20)
    P.set('s', X('v', 'sc') - 3)
    s = P.var('s')
    a = P.table([(0, 0, 10), (2, 4, 10), (5, 4, 16), (5.5, -1.25, 16.5)])
    b = P.table([(-10, 100), (10, 300)])
    P.set('k', tseg(a, s))
    P.write('W0', 'x', tval(a, P.var('k'), s, 0))
    P.write('W0', 'y', tval(a, P.var('k'), s, 1))
    P.set('kb', tseg(ite(s > 1, b, a), s))           # the table chosen at run time
    P.write('W1', 'x', tval(ite(s > 1, b, a), P.var('kb'), s, 0))
    P.write('W1', 'z', P.var('k'))
    P.cells_below(1000, 30, s * 3)
    P.cell(200, P.var('k'))
    long = P.table([(i * .25, .3 * ((i * 7) % 11) - 1.5, i) for i in range(70)])      # bisection over many rows
    P.set('kl', tseg(long, s * 1.3))
    P.write('W2', 'x', tval(long, P.var('kl'), s * 1.3, 0))
    P.write('W2', 'y', trow(long, P.var('kl'), -1))              # the row's key, exactly
    P.write('W2', 'z', trow(long, P.var('kl'), 1))
    arr = P.table([(5, 6, 7), (1, 2, 3), (9, 8, 7)], keyed=False)  # keys need not increase
    with P.when(s > 4):                                          # skipped below s 4: no write at all
        P.set('m', s * 2)
        P.write('W3', 'x', trow(arr, mn(floor(s / 4), 2), 0) + P.var('m'))
    with P.when((s > 2) & (s < 6), rest=True, rest_at=s < 1.9):   # at rest: the value at s <= 2, as a constant
        P.write('W3', 'y', mx(s - 2, 0) * 1.5)
    P.cells_range(1520, 10, floor(s), floor(s) + 3)
    with P.when(s > 1.05):                                       # fin-deform, recorded by the host: none below s 1.05
        P.fin('W0', s * .9 + .19, .16 + .1 * mn(mx(s - 3, 0), 1))
    P.finish([{'hr': 0, 'mi': 0, 'sc': v, 'day': 0} for v in (0, 1, 2, 3, 4, 8, 9, 12)])
    return P


def test_tables_and_cell_ranges_match_the_reference_in_the_vm():
    P = program()
    actors = ['W0', 'W1', 'W2', 'W3', 'MonasterySettings']
    ix = {name: 100 + i for i, name in enumerate(actors)}
    script = P.forth(ix, V.INPUTS if hasattr(V, 'INPUTS') else {'hr': 'INDEXOF_WALL_HOUR', 'mi': 'INDEXOF_WALL_MINUTE',
                     'sc': 'INDEXOF_WALL_SECOND', 'day': 'INDEXOF_WALL_DAY'}, ix['MonasterySettings'], 'tables test', {})
    shim = types.SimpleNamespace(definitions=lambda ix: script, default_indices=lambda: ix)
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        ids, ix = mm.build_with(tmp, V.HOST, V.CONSTANTS, shim)
        with (tmp / "bootstrap.fth").open("a") as f:
            f.write(": property@ 178 sys ;\n")
        host = V.Host(tmp, ids, ix)
        checked = 0
        try:
            for i in range(0, 130):
                sc = i * .1
                r, dsp, rsp, writes, cells = host.frame(0, 0, sc)
                assert (r, dsp, rsp) == (0, 0, 0), (sc, r, dsp, rsp)
                want, wcells = P.run({'hr': 0, 'mi': 0, 'sc': sc, 'day': 0}, {})
                assert ((ix["W0"], "fin") in writes) == (sc - 3 > 1.05), sc
                for (name, axis), v in want.items():
                    if axis in ('fin_phase', 'fin_amp'):
                        phase, amplitude, sweep, spread = writes[(ix[name], 'fin')]
                        assert abs(sweep - .03) < 1e-6 and spread == 1, (sc, sweep, spread)
                        got = phase if axis == 'fin_phase' else amplitude
                        assert abs(got - v) < 1e-4, (sc, name, axis, got, v)
                        checked += 1
                        continue
                    got = writes[(ix[name], ids[V.AXES[axis]])]
                    assert abs(got - v) < 1e-4, (sc, name, axis, got, v)
                    checked += 1
                for c, v in wcells.items():
                    assert abs(cells.get(c, -1) - v) < 1e-6, (sc, c, cells.get(c), v)
                    checked += 1
        finally:
            host.close()
    assert checked > 4000
    # the blocks: W3.x only once s > 4; W3.y the at-rest constant 0 outside 2 < s < 6
    assert ('W3', 'x') not in P.run({'hr': 0, 'mi': 0, 'sc': 5, 'day': 0}, {})[0]
    assert P.run({'hr': 0, 'mi': 0, 'sc': 12, 'day': 0}, {})[0][('W3', 'y')] == 0.0
    assert P.run({'hr': 0, 'mi': 0, 'sc': 7, 'day': 0}, {})[0][('W3', 'y')] == 3.0


def test_a_rest_block_that_moves_at_rest_is_refused():
    P = Program('mg', cells_max=20)
    P.set('s', X('v', 'sc'))
    with P.when(P.var('s') > 5, rest=True):
        P.write('W0', 'x', P.var('s'))                           # not constant while s <= 5
    try:
        P.finish([{'hr': 0, 'mi': 0, 'sc': v, 'day': 0} for v in (0, 1, 2)])
    except AssertionError as e:
        assert 'moves at rest' in str(e)
    else:
        raise AssertionError('finish() accepted a block that moves at rest')


if __name__ == '__main__':
    test_tables_and_cell_ranges_match_the_reference_in_the_vm()
    print('clockexpr tables: OK')
