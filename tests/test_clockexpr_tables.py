"""clockexpr's tables and cell ranges, run in the engine's real zForth VM against the Python reference.

The Cloudgate Gompa director (layout 2, docs/plans/2026-12-03-gompa-layout-and-paths.md) walks its walkers along long
polylines kept as tables in the dictionary, and switches its 500 prayer-wheel and 24 house cells with one loop each.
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
from clockexpr import Program, X, ite, tseg, tval  # noqa: E402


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
    return P


def test_tables_and_cell_ranges_match_the_reference_in_the_vm():
    P = program()
    actors = ['W0', 'W1', 'MonasterySettings']
    ix = {name: 100 + i for i, name in enumerate(actors)}
    script = P.forth(ix, V.INPUTS if hasattr(V, 'INPUTS') else {'hr': 'INDEXOF_WALL_HOUR', 'mi': 'INDEXOF_WALL_MINUTE',
                     'sc': 'INDEXOF_WALL_SECOND', 'day': 'INDEXOF_WALL_DAY'}, ix['MonasterySettings'], 'tables test', {})
    shim = types.SimpleNamespace(definitions=lambda ix: script, default_indices=lambda: ix)
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        ids, ix = mm.build_with(tmp, V.HOST, V.CONSTANTS, shim)
        with (tmp / "bootstrap.fth").open("a") as f:
            f.write(": property@ 178 sys ; : fin-deform drop drop drop drop drop ;\n")
        host = V.Host(tmp, ids, ix)
        checked = 0
        try:
            for i in range(0, 130):
                sc = i * .1
                r, dsp, rsp, writes, cells = host.frame(0, 0, sc)
                assert (r, dsp, rsp) == (0, 0, 0), (sc, r, dsp, rsp)
                want, wcells = P.run({'hr': 0, 'mi': 0, 'sc': sc, 'day': 0}, {})
                for (name, axis), v in want.items():
                    got = writes[(ix[name], ids[V.AXES[axis]])]
                    assert abs(got - v) < 1e-4, (sc, name, axis, got, v)
                    checked += 1
                for c, v in wcells.items():
                    assert abs(cells.get(c, -1) - v) < 1e-6, (sc, c, cells.get(c), v)
                    checked += 1
        finally:
            host.close()
    assert checked > 4000


if __name__ == '__main__':
    test_tables_and_cell_ranges_match_the_reference_in_the_vm()
    print('clockexpr tables: OK')
