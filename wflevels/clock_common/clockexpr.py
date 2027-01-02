"""A tiny expression language that is both the reference model and the zForth director.

A village's clock programme is written once, as statements over named scratch cells and actor writes. The
same list is evaluated in Python (the reference: `run`) and compiled to zForth (`forth`), so the two cannot
differ except in float32 rounding, which tests/verify_*_forth.py bounds by running the compiled script in the
engine's real VM.

    P = Program(prefix='mg')
    t = P.var('t');  P.set('t', minute * 60 + second)
    P.write('Dial', 'b', sm(t / 10))            # actor axis x y z a b c, or a mailbox number
    P.cell(200, ite(t < 5, 1, 0))               # a global user mailbox (visibility cells)
    P.cells_below(1000, 500, n)                 # mailboxes 1000..1499: 1 while their index is below n (settings counts)
    P.cells_range(1520, 24, lo, hi)             # mailboxes 1520..1543: 1 while lo <= index < hi
    T = P.table([(0, 0, 0), (2, 4, 1)])         # a piecewise-linear table: key, then columns (keys strictly increasing)
    k = P.var('k');  P.set('k', tseg(T, s))     # the segment holding s (clamped to the first and last)
    P.write('Walker', 'x', tval(T, k, s, 0))    # column 0 interpolated (extrapolated past the ends) at s
    P.write('Wheel', 'x', trow(T, k, 0))        # column 0 of row k exactly (col -1: the row's key)
    with P.routine('leg'): ...                  # `set` statements kept as one zForth word; P.call('leg') runs them
    with P.when(moving, rest=True):             # statements run only while `moving` (a zForth if); their writes
        ...                                     #   hold their at-rest values otherwise (rest=False: no writes at all)

Tables live in the zForth dictionary as fixed 5-byte cells (`,j`), found through a directory whose address the
script stores in a mailbox (`table_cell`) when it is loaded; they let a walker follow a long polyline for a few
bytes a vertex instead of an `ite` chain per axis.
"""
from __future__ import annotations

import math

TAU = math.tau


def _x(v):
    return v if isinstance(v, X) else X('c', v)


class X:
    def __init__(self, op, *args):
        self.op, self.args = op, args

    # arithmetic
    def __add__(s, o): return X('+', s, _x(o))
    def __radd__(s, o): return X('+', _x(o), s)
    def __sub__(s, o): return X('-', s, _x(o))
    def __rsub__(s, o): return X('-', _x(o), s)
    def __mul__(s, o): return X('*', s, _x(o))
    def __rmul__(s, o): return X('*', _x(o), s)
    def __truediv__(s, o): return X('/', s, _x(o))
    def __rtruediv__(s, o): return X('/', _x(o), s)
    def __neg__(s): return X('neg', s)
    # comparisons give conditions
    def __lt__(s, o): return X('<', s, _x(o))
    def __gt__(s, o): return X('>', s, _x(o))
    def __ge__(s, o): return X('>=', s, _x(o))
    def __le__(s, o): return X('<=', s, _x(o))
    def __and__(s, o): return X('&', s, _x(o))
    def __or__(s, o): return X('|', s, _x(o))


def sm(a): return X('sm', _x(a))
def sinr(a): return X('sin', _x(a))
def cosr(a): return X('cos', _x(a))
def asinr(a): return X('asin', _x(a))      # arcsine in revolutions, -1/4 to 1/4 (zForth asin-rev)
def sqrtx(a): return X('sqrt', _x(a))      # square root (zForth sqrt)
def absx(a): return X('abs', _x(a))
def floor(a): return X('floor', _x(a))
def frac(a): return X('frac', _x(a))
def fmod(a, b): return X('mod', _x(a), _x(b))
def mn(a, b): return X('min', _x(a), _x(b))
def mx(a, b): return X('max', _x(a), _x(b))
def ite(c, a, b): return X('ite', c, _x(a), _x(b))
def prop(who, field, default): return X('prop', who, field, default)
def tseg(table, s): return X('tseg', _x(table), _x(s))                  # segment index of s in a table (see Program.table)
def tval(table, k, s, col): return X('tval', _x(table), _x(k), _x(s), col)   # column col at s, on segment k
def trow(table, k, col): return X('trow', _x(table), _x(k), col)          # column col of row k exactly (-1: its key)


def _f32(v):
    import struct
    return struct.unpack('<f', struct.pack('<f', float(v)))[0]


def _tseg(rows, s):
    """The segment k (0 .. n-2) holding s: the last row k >= 1 whose key is not above s, else 0. The zForth word finds
    the same k by bisection (keys strictly increase), so a long table costs log2(n) probes, not n."""
    k, n = 0, len(rows)
    while k < n - 2 and not rows[k + 1][0] > s:
        k += 1
    return float(k)


def _trow(rows, k, col):
    return rows[int(k)][1 + col]


def _tval(rows, k, s, col):
    a, b = rows[int(k)], rows[int(k) + 1]
    return a[1 + col] + (s - a[0]) * (b[1 + col] - a[1 + col]) / (b[0] - a[0])


def n(v):
    s = f'{v:.9f}'.rstrip('0').rstrip('.')
    return '0' if s in ('', '-0') else s


class Program:
    def __init__(self, prefix, cell0=600, cells_max=99, table_cell=599, extra_inputs=()):
        self.prefix, self.cell0, self.cells_max, self.table_cell = prefix, cell0, cells_max, table_cell
        self.extra_inputs = tuple(extra_inputs)
        self.stmts = []                       # ('set', name, expr) | ('write', actor, axis, expr) | ('cell', id, expr)
        self.names = []                       #   | ('cells_below', first, count, expr) | ('when', cond, body, rest)
        self.tables = []                      # rows [key, v0, slope0, v1, slope1, ...], float32-rounded
        self._rest = []                       # the rest=True blocks still waiting for their at-rest values (finish())
        self._blocks = []
        self.routines = {}                    # name -> statements (routine())

    def walk(self, stmts=None):
        """Every statement, those inside `when` blocks included, in program order."""
        for st in self.stmts if stmts is None else stmts:
            if st[0] in ('when', 'call'):
                yield from self.walk(st[2])
            else:
                yield st

    def when(self, cond, rest=False, rest_at=None):
        """A block of statements that runs only while cond holds (a zForth `if`, so its work is skipped otherwise).
        Cells may not be set inside one (a skipped cell would keep a stale value); a variable set inside may be read
        outside only under an `ite` on the same condition. Otherwise its writes are not made: rest=False, for actors
        that are hidden whenever cond is false; or rest=True: they write constants, the values the block writes at rest,
        which finish() takes from the reference with every block forced on, and checks are the same at every rest time
        (where rest_at holds, if given: elsewhere the constants are written too, so the actors must be hidden there)."""
        P, body = self, []
        st = ['when', _x(cond), body, None, None if rest_at is None else _x(rest_at), len(self._blocks)]
        self._blocks.append(st)
        self.stmts.append(st)

        class _Block:
            def __enter__(self_):
                self_.saved = P.stmts
                P.stmts = body

            def __exit__(self_, *exc):
                P.stmts = self_.saved
                assert not any(s[0] in ('cell', 'cells_below', 'cells_range') for s in P.walk(body)), 'no cells inside a when block'
                if rest:
                    assert not any(s[0] == 'fin' or (s[0] == 'when' and any(q[0] != 'set' for q in P.walk(s[2]))) for s in body), \
                        'in a rest=True block: no fin, and a nested block may only set variables'
                    P._rest.append(st)
                return False
        return _Block()

    def routine(self, name):
        """A block of `set` statements kept as one zForth word, however often it runs: `with P.routine('leg'): ...`, then
        P.call('leg') wherever it is wanted. Its parameters are variables set before each call."""
        P, body = self, []
        assert name not in self.routines, name

        class _Routine:
            def __enter__(self_):
                self_.saved = P.stmts
                P.stmts = body

            def __exit__(self_, *exc):
                P.stmts = self_.saved
                assert all(s[0] == 'set' for s in P.walk(body)), 'a routine only sets variables'
                P.routines[name] = body
                return False
        return _Routine()

    def call(self, name):
        self.stmts.append(('call', name, self.routines[name]))

    def finish(self, rest_samples, settings=None):
        """Fill in every rest=True block's at-rest writes. rest_samples: clock inputs ({'hr', 'mi', 'sc', 'day'}). The
        reference runs with every block forced on; at each sample where a rest block's condition is false (and its
        rest_at true) its writes must agree, and they become the block's constants."""
        if not self._rest:
            return
        run = self._compile(force=True)
        got = {st[5]: None for st in self._rest}
        for inp in rest_samples:
            W, C, CND, RAT = run(inp, settings or {})
            for st in self._rest:
                b = st[5]
                if CND[b] or not RAT.get(b, True):
                    continue
                vals = {(s2[1], s2[2]): W[(s2[1], s2[2])] for s2 in st[2] if s2[0] == 'write'}
                if got[b] is None:
                    got[b] = vals
                bad = [k for k in vals if abs(got[b][k] - vals[k]) > 1e-6]
                assert not bad, f'a rest=True block moves at rest: {bad[:4]} at {inp}'
        for st in self._rest:
            assert got[st[5]] is not None, 'no rest sample for a rest=True block'
            st[3] = [('write', a, ax, X('c', v)) for (a, ax), v in got[st[5]].items()]
        self._rest = []
        self._compiled_len = None

    def table(self, rows, keyed=True):
        """Register a piecewise-linear table: rows of (key, value, value, ...), keys strictly increasing. Returns its id.
        Values are kept as float32, as the dictionary holds them; past either end the end segment carries on (callers
        clamp the key). keyed=False: a plain array of rows, read only with trow (its first value is column -1)."""
        rows = [[_f32(v) for v in r] for r in rows]
        assert len(rows) >= 2 and (not keyed or all(b[0] > a[0] for a, b in zip(rows, rows[1:]))), 'table keys must increase'
        self.tables.append(rows)
        return len(self.tables) - 1

    def cells_below(self, first, count, expr):
        """Mailboxes first .. first + count - 1 are 1 while their offset is below expr, else 0 (a zForth loop)."""
        self.stmts.append(('cells_below', first, count, _x(expr)))

    def cells_range(self, first, count, lo, hi):
        """Mailboxes first .. first + count - 1 are 1 while their offset k has lo <= k < hi (whole numbers), else 0."""
        self.stmts.append(('cells_range', first, count, _x(lo), _x(hi)))

    def var(self, name):
        if name not in self.names:
            self.names.append(name)
            assert len(self.names) <= self.cells_max, 'too many scratch cells'
        return X('v', name)

    def set(self, name, expr):
        self.stmts.append(('set', self.var(name).args[0], _x(expr)))

    def write(self, actor, axis, expr):
        self.stmts.append(('write', actor, axis, _x(expr)))

    def fin(self, actor, phase, amplitude):
        """The engine's fin deformer: phase amplitude sweep spread actor fin-deform (sweep .03, spread 1)."""
        self.stmts.append(('fin', actor, _x(phase), _x(amplitude)))

    def morph(self, actor, block):
        """The engine's morph deformer on ten cells from block: six weights, tint R G B, glow (morph_deform.h)."""
        self.stmts.append(('morph', actor, block))

    def cell(self, cell, expr):
        self.stmts.append(('cell', cell, _x(expr)))

    # ---- reference evaluation ------------------------------------------------------------------------------
    def run(self, inputs, settings):
        """inputs: {'hr','mi','sc','day'}; settings: {field label: value} (a missing one answers its default).
        The statements are compiled once to a Python function (same arithmetic as `_ev`, about 50 times faster)."""
        if getattr(self, '_compiled_len', None) != len(self.stmts):
            self._compile()
        return self._compiled(inputs, settings)

    def _py(self, e):
        op, a = e.op, e.args
        if op == 'c': return repr(float(a[0]))
        if op == 'v': return f'v_{a[0]}'
        if op == 'prop': return f'float(S.get({a[1]!r}, {float(a[2])!r}))'
        if op == 'ite': return f'({self._py(a[1])} if {self._py(a[0])} else {self._py(a[2])})'
        if op == 'tseg': return f'_tseg(TB[int({self._py(a[0])})], {self._py(a[1])})'
        if op == 'tval': return f'_tval(TB[int({self._py(a[0])})], {self._py(a[1])}, {self._py(a[2])}, {a[3]})'
        if op == 'trow': return f'_trow(TB[int({self._py(a[0])})], {self._py(a[1])}, {a[2]})'
        v = [self._py(x) for x in a]
        if op in ('+', '-', '*'): return f'({v[0]} {op} {v[1]})'
        if op == '/': return f'({v[0]} / {v[1]})'
        if op == 'neg': return f'(-{v[0]})'
        if op in ('<', '>', '>=', '<='): return f'({v[0]} {op} {v[1]})'
        if op == '&': return f'(bool({v[0]}) and bool({v[1]}))'
        if op == '|': return f'(bool({v[0]}) or bool({v[1]}))'
        if op == 'sm': return f'_sm({v[0]})'
        if op == 'sin': return f'_sin(TAU * {v[0]})'
        if op == 'cos': return f'_cos(TAU * {v[0]})'
        if op == 'asin': return f'(_asin({v[0]}) / TAU)'
        if op == 'sqrt': return f'_sqrt({v[0]})'
        if op == 'abs': return f'abs({v[0]})'
        if op == 'floor': return f'float(_floor({v[0]}))'
        if op == 'frac': return f'({v[0]} - _floor({v[0]}))'
        if op == 'mod': return f'_mod({v[0]}, {v[1]})'
        if op == 'min': return f'min({v[0]}, {v[1]})'
        if op == 'max': return f'max({v[0]}, {v[1]})'
        raise ValueError(op)

    def _compile(self, force=False):
        """The reference as one Python function. force (for finish()): every block runs, its exceptions swallowed, and
        the function also returns each block's condition and rest_at."""
        assert force or not self._rest, 'finish() the rest=True blocks first'
        lines = ['def run(I, S):', '    W = {}', '    C = {}', '    CND = {}', '    RAT = {}']
        lines += [f'    v_{k} = I[{k!r}]' for k in ('hr', 'mi', 'sc', 'day') + self.extra_inputs]

        def emit(stmts, ind):
            for st in stmts:
                if st[0] == 'set':
                    lines.append(f'{ind}v_{st[1]} = {self._py(st[2])}')
                elif st[0] == 'write':
                    lines.append(f'{ind}W[({st[1]!r}, {st[2]!r})] = {self._py(st[3])}')
                elif st[0] == 'fin':
                    lines.append(f'{ind}W[({st[1]!r}, "fin_phase")] = {self._py(st[2])}')
                    lines.append(f'{ind}W[({st[1]!r}, "fin_amp")] = {self._py(st[3])}')
                elif st[0] == 'morph':
                    lines.append(f'{ind}W[({st[1]!r}, "morph")] = {float(st[2])}')
                elif st[0] == 'cells_below':
                    lines.append(f'{ind}_n = {self._py(st[3])}')
                    lines.append(f'{ind}for _k in range({st[2]}): C[{st[1]} + _k] = 1.0 if _n > _k else 0.0')
                elif st[0] == 'cells_range':
                    lines.append(f'{ind}_lo, _hi = {self._py(st[3])}, {self._py(st[4])}')
                    lines.append(f'{ind}for _k in range({st[2]}): C[{st[1]} + _k] = 1.0 if _k > _lo - .5 and _k < _hi - .5 else 0.0')
                elif st[0] == 'call':
                    emit(st[2], ind)
                elif st[0] == 'when' and force:
                    if st[4] is not None:
                        lines.append(f'{ind}RAT[{st[5]}] = bool({self._py(st[4])})')
                    lines.append(f'{ind}CND[{st[5]}] = bool({self._py(st[1])})')
                    lines.append(f'{ind}try:')
                    lines.append(f'{ind}    pass')
                    emit(st[2], ind + '    ')
                    lines.append(f'{ind}except (ArithmeticError, ValueError, NameError):')
                    lines.append(f'{ind}    pass')
                elif st[0] == 'when':
                    lines.append(f'{ind}if {self._py(st[1])}:')
                    lines.append(f'{ind}    pass')
                    emit(st[2], ind + '    ')
                    if st[3]:
                        lines.append(f'{ind}else:')
                        emit(st[3], ind + '    ')
                else:
                    lines.append(f'{ind}C[{st[1]!r}] = {self._py(st[2])}')
        emit(self.stmts, '    ')
        lines.append('    return (W, C, CND, RAT)' if force else '    return W, C')

        def _sm(x):
            u = min(1.0, max(0.0, x))
            return u * u * (3 - 2 * u)
        scope = {'TAU': TAU, '_sm': _sm, 'TB': self.tables, '_tseg': _tseg, '_tval': _tval, '_trow': _trow, '_sin': math.sin, '_cos': math.cos, '_asin': math.asin, '_sqrt': math.sqrt,
                 '_floor': math.floor,
                 '_mod': lambda a, b: a - b * math.floor(a / b)}
        exec('\n'.join(lines), scope)
        if force:
            return scope['run']
        self._compiled, self._compiled_len = scope['run'], len(self.stmts)

    def run_interpreted(self, inputs, settings):
        env = dict(inputs)
        writes, cells = {}, {}

        def run(stmts):
            for st in stmts:
                if st[0] == 'set':
                    env[st[1]] = self._ev(st[2], env, settings)
                elif st[0] == 'write':
                    writes[(st[1], st[2])] = self._ev(st[3], env, settings)
                elif st[0] == 'fin':
                    writes[(st[1], 'fin_phase')] = self._ev(st[2], env, settings)
                    writes[(st[1], 'fin_amp')] = self._ev(st[3], env, settings)
                elif st[0] == 'morph':
                    writes[(st[1], 'morph')] = float(st[2])
                elif st[0] == 'cells_below':
                    n_ = self._ev(st[3], env, settings)
                    for k in range(st[2]):
                        cells[st[1] + k] = 1.0 if n_ > k else 0.0
                elif st[0] == 'cells_range':
                    lo, hi = self._ev(st[3], env, settings), self._ev(st[4], env, settings)
                    for k in range(st[2]):
                        cells[st[1] + k] = 1.0 if lo - .5 < k < hi - .5 else 0.0
                elif st[0] == 'call':
                    run(st[2])
                elif st[0] == 'when':
                    if self._ev(st[1], env, settings):
                        run(st[2])
                    elif st[3]:
                        run(st[3])
                else:
                    cells[st[1]] = self._ev(st[2], env, settings)
        run(self.stmts)
        return writes, cells

    def _ev(self, e, env, settings):
        op, a = e.op, e.args
        if op == 'c':
            return float(a[0])
        if op == 'v':
            return env[a[0]]
        if op == 'prop':
            return float(settings.get(a[1], a[2]))
        if op == 'ite':
            return self._ev(a[1], env, settings) if self._ev(a[0], env, settings) else self._ev(a[2], env, settings)
        if op == 'tseg':
            return _tseg(self.tables[int(self._ev(a[0], env, settings))], self._ev(a[1], env, settings))
        if op == 'tval':
            return _tval(self.tables[int(self._ev(a[0], env, settings))], self._ev(a[1], env, settings),
                         self._ev(a[2], env, settings), a[3])
        if op == 'trow':
            return _trow(self.tables[int(self._ev(a[0], env, settings))], self._ev(a[1], env, settings), a[2])
        v = [self._ev(x, env, settings) for x in a]
        if op == '+': return v[0] + v[1]
        if op == '-': return v[0] - v[1]
        if op == '*': return v[0] * v[1]
        if op == '/': return v[0] / v[1]
        if op == 'neg': return -v[0]
        if op == '<': return v[0] < v[1]
        if op == '>': return v[0] > v[1]
        if op == '>=': return v[0] >= v[1]
        if op == '<=': return v[0] <= v[1]
        if op == '&': return bool(v[0]) and bool(v[1])
        if op == '|': return bool(v[0]) or bool(v[1])
        if op == 'sm':
            u = min(1.0, max(0.0, v[0]))
            return u * u * (3 - 2 * u)
        if op == 'sin': return math.sin(TAU * v[0])
        if op == 'cos': return math.cos(TAU * v[0])
        if op == 'asin': return math.asin(v[0]) / TAU
        if op == 'sqrt': return math.sqrt(v[0])
        if op == 'abs': return abs(v[0])
        if op == 'floor': return float(math.floor(v[0]))
        if op == 'frac': return v[0] - math.floor(v[0])
        if op == 'mod': return v[0] - v[1] * math.floor(v[0] / v[1])
        if op == 'min': return min(v)
        if op == 'max': return max(v)
        raise ValueError(op)

    # ---- zForth ---------------------------------------------------------------------------------------------
    def _f(self, e, ix):
        op, a = e.op, e.args
        p = self.prefix
        if op == 'c': return n(a[0])
        if op == 'v':
            return f'{self.cell0 + self.names.index(a[0])} {p}@' if a[0] in self.names else f'{p}-in-{a[0]}'
        if op == 'prop': return f'{p}-who {self.fields[a[1]]} property@ if else drop {n(a[2])} then'
        if op == 'ite': return f'{self._f(a[0], ix)} if {self._f(a[1], ix)} else {self._f(a[2], ix)} then'
        if op == 'tseg': return f'{self._f(a[1], ix)} {self._f(a[0], ix)} {p}-seg'
        if op == 'tval': return f'{self._f(a[2], ix)} {self._f(a[0], ix)} {self._f(a[1], ix)} {a[3]} {p}-lerp'
        if op == 'trow': return f'{self._f(a[0], ix)} {self._f(a[1], ix)} {p}-row {(a[2] + 1) * 5} + @'
        words = {'+': '+', '-': '-', '*': '*', '/': '/', 'neg': 'negate', '<': '<', '>': '>', '>=': '>=', '&': '&',
                 '|': '|', 'sm': f'{p}-sm', 'sin': 'sin-rev', 'cos': 'cos-rev', 'asin': 'asin-rev', 'sqrt': 'sqrt', 'abs': 'abs', 'floor': 'floor',
                 'frac': f'{p}-frac', 'mod': f'{p}-mod', 'min': 'min', 'max': 'max'}
        if op == '<=':                                     # a <= b  is  not (a > b): b a >=
            return f'{self._f(a[1], ix)} {self._f(a[0], ix)} >='
        return ' '.join(self._f(x, ix) for x in a) + ' ' + words[op]

    def forth(self, ix, inputs, settings_who, header, fields, chunk=40):
        """ix: actor name -> index. inputs: {name: mailbox constant word}. Returns the whole script."""
        p = self.prefix
        self.fields = fields
        out = [f'\\ {header}', f': {p}@ read-mailbox ; : {p}! write-mailbox ;',
               f': {p}-who {settings_who} ;']
        out += [f': {p}-in-{k} {v} read-mailbox ;' for k, v in inputs.items()]
        out += [f': {p}-sm 0 max 1 min dup dup * swap 2 * 3 swap - * ;', f': {p}-frac dup floor - ;',
                f': {p}-mod ( a b -- r ) over over / floor * - ;']
        for axis, word in zip('xyzabc', ('X_POS', 'Y_POS', 'Z_POS', 'ROTATION_A', 'ROTATION_B', 'ROTATION_C')):
            out.append(f': {p}-w{axis} ( v actor -- ) INDEXOF_{word} swap write-actor-mailbox ;')
        if self.tables:
            out += self._forth_tables()
        # variables live in scratch cells; `set` of an input name shadows nothing because inputs are words
        names = list(self.names)
        assert not self._rest, 'finish() the rest=True blocks first'
        called = {}                      # routine -> its word(s), defined at the first call
        blocks = []                      # a when block's body (and its else) become words of their own, defined first

        def lines_of(stmts):
            lines = []
            for st in stmts:
                if st[0] == 'set':
                    lines.append(f'{self._f(st[2], ix)} {self.cell0 + names.index(st[1])} {p}!')
                elif st[0] == 'write':
                    actor, axis = st[1], st[2]
                    if isinstance(axis, str):
                        lines.append(f'{self._f(st[3], ix)} {ix[actor]} {p}-w{axis}')
                    else:
                        lines.append(f'{self._f(st[3], ix)} {axis} {ix[actor]} write-actor-mailbox')
                elif st[0] == 'fin':
                    lines.append(f'{self._f(st[2], ix)} {self._f(st[3], ix)} .03 1 {ix[st[1]]} fin-deform')
                elif st[0] == 'morph':
                    lines.append(f'{st[2]} 10 7 {ix[st[1]]} deform-block drop')
                elif st[0] == 'cells_below':
                    lines.append(f'{self._f(st[3], ix)} {st[2]} 0 do dup i > if 1 else 0 then i {st[1]} + {p}! loop drop')
                elif st[0] == 'cells_range':
                    lines.append(f'{self._f(st[3], ix)} {self._f(st[4], ix)} {st[2]} 0 do over i swap .5 - > over i swap .5 - < & '
                                 f'if 1 else 0 then i {st[1]} + {p}! loop drop drop')
                elif st[0] == 'call':
                    if st[1] not in called:
                        called[st[1]] = ' '.join(words_of(lines_of(st[2]), f'{p}-r{st[1]}'))
                    lines.append(called[st[1]])
                elif st[0] == 'when':
                    yes = words_of(lines_of(st[2]), f'{p}-b{len(blocks)}')
                    no = words_of(lines_of(st[3]), f'{p}-b{len(blocks)}e') if st[3] else []
                    blocks.append(1)
                    line = f'{self._f(st[1], ix)} if ' + ' '.join(yes)
                    lines.append(line + (' else ' + ' '.join(no) if no else '') + ' then')
                else:
                    lines.append(f'{self._f(st[2], ix)} {st[1]} {p}!')
            return lines

        def words_of(lines, stem):
            words = []
            for i in range(0, len(lines), chunk):
                words.append(f'{stem}-{i // chunk}' if stem != f'{p}-s' else f'{stem}{i // chunk}')
                out.append(f': {words[-1]}')
                out.extend('  ' + line for line in lines[i:i + chunk])
                out.append(' ;')
            return words
        words = words_of(lines_of(self.stmts), f'{p}-s')
        out.append(f': {p}-tick ' + ' '.join(words) + ' ;')
        out.append(f'{p}-tick')
        return '\n'.join(out) + '\n'

    def _forth_tables(self):
        """The tables in the dictionary: at load, `here` (the directory's address) goes to the table cell; then a
        directory entry per table (data offset from the directory, values per row, rows) and the rows, every value a
        fixed 5-byte cell (`,j`) so that row k of table t is at base_t + 5 * k * values_t."""
        p, cell = self.prefix, self.table_cell
        out = [f': {p}-B {cell} {p}@ ;',
               f': {p}-te ( id -- a ) 15 * {p}-B + ;',
               f': {p}-tb ( id -- base ) {p}-te @ {p}-B + ;',
               f': {p}-tc ( id -- cols ) {p}-te 5 + @ ;',
               f': {p}-tn ( id -- n ) {p}-te 10 + @ ;',
               f': {p}-row ( id k -- a ) over {p}-tc * 5 * swap {p}-tb + ;',
               # the segment k (0 .. n-2) whose next key is the first above s, by bisection: lo 0, hi n-2; while
               # lo < hi, mid = (lo + hi + 1) / 2 and lo = mid if key[mid] is not above s, else hi = mid - 1
               f': {p}-seg ( s id -- k ) dup {p}-tn 2 - 0 begin over over > if over over + 1 + 2 / floor '
               f'3 pick over {p}-row @ 5 pick > if 1 - rot drop swap else swap drop then 0 else 1 then until '
               f'swap drop swap drop swap drop ;',
               # column c between rows k and k + 1: V0 + (s - S0) (V1 - V0) / (S1 - S0)
               f': {p}-lerp ( s id k c -- v ) 1 + 5 * >r over over {p}-row >r 1 + {p}-row r> r> '
               f'over over + @ >r rot dup >r + @ r> @ rot @ dup >r - rot r> - swap / swap r> dup >r - * r> + ;']
        offset = 15 * len(self.tables)
        words = ['here', str(cell), f'{p}!']
        for rows in self.tables:
            words += [n(offset), ',j', n(len(rows[0])), ',j', n(len(rows)), ',j']
            offset += 5 * len(rows[0]) * len(rows)
        out.append(' '.join(words))
        for rows in self.tables:
            for r in rows:
                out.append(' '.join(f'{n(v)} ,j' for v in r))
        return out
