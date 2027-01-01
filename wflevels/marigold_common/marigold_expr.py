"""Marigold kit: motion written once. A formula is an E; compiled() makes a Python function of a list of
statements and forth() a zForth word of the same list, so the reference model and the director cannot drift apart. What they can still get
wrong together is the choreography itself: tests/test_marigold_troupe.py checks that on the posed figures.

    t = var('sc') - 3
    program = [let('g', clamp(t / 10)), write('Performer1', 'y', var('g') * 2), bone(5, sin(var('g')))]
    compiled(program)({'sc': 7.0}) -> (cells, {('Performer1', 'y'): ...}, {5: ...})
"""
from __future__ import annotations

import math

from marigold_forth import PREFIX, n

AXES = 'xyzabc'


class E:
    def __init__(self, op, *args):
        self.op, self.args = op, args

    def __add__(self, o): return binary('+', self, o)
    def __radd__(self, o): return binary('+', o, self)
    def __sub__(self, o): return binary('-', self, o)
    def __rsub__(self, o): return binary('-', o, self)
    def __mul__(self, o): return binary('*', self, o)
    def __rmul__(self, o): return binary('*', o, self)
    def __truediv__(self, o): return binary('/', self, o)
    def __rtruediv__(self, o): return binary('/', o, self)
    def __neg__(self): return binary('*', self, -1)


def e(x):
    return x if isinstance(x, E) else E('num', float(x))


OPS = {'+': lambda a, b: a + b, '-': lambda a, b: a - b, '*': lambda a, b: a * b, '/': lambda a, b: a / b,
       'max': max, 'min': min}


def binary(op, a, b):
    a, b = e(a), e(b)
    if a.op == b.op == 'num':                    # folded here, so the script holds one literal
        return e(OPS[op](a.args[0], b.args[0]))
    return E(op, a, b)


def smooth(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def _acos(x):
    return math.acos(min(1.0, max(-1.0, x))) / math.tau


# name -> (Python, zForth words). Angles are turns, as the engine's words have them.
CALLS = {'sin': (lambda a: math.sin(math.tau * a), 'sin-rev'), 'cos': (lambda a: math.cos(math.tau * a), 'cos-rev'),
         'acos': (_acos, 'acos-rev'), 'sqrt': (math.sqrt, 'sqrt'), 'floor': (math.floor, 'floor'),
         'sm': (smooth, f'{PREFIX}-sm'), 'frac': (lambda a: a - math.floor(a), f'{PREFIX}-frac'),
         'atan2': (lambda y, x: math.atan2(y, x) / math.tau, 'atan2-rev')}


def var(name): return E('var', name)
def lower(a, b): return binary('min', a, b)
def higher(a, b): return binary('max', a, b)
def sin(a): return E('sin', e(a))
def cos(a): return E('cos', e(a))
def acos(a): return E('acos', e(a))
def sqrt(a): return E('sqrt', e(a))
def floor(a): return E('floor', e(a))
def sm(a): return E('sm', e(a))
def frac(a): return E('frac', e(a))
def atan2(y, x): return E('atan2', e(y), e(x))


def less(a, b, yes, no):
    """yes when a < b, else no."""
    return E('less', e(a), e(b), e(yes), e(no))


def rise(t, start, length):
    return sm((t - start) / length)


def bump(t, a, la, b, lb):
    """Up over [a, a + la], down over [b, b + lb]."""
    return rise(t, a, la) * (1 - rise(t, b, lb))


def let(cell, value): return ('let', cell, e(value))
def write(actor, axis, value): return ('write', actor, axis, e(value))
def bone(channel, value): return ('bone', channel, e(value))


def python(x):
    """The formula as Python source; `c` is the cells."""
    if x.op == 'num':
        return repr(x.args[0])
    if x.op == 'var':
        return f'c[{x.args[0]!r}]'
    args = [python(a) for a in x.args]
    if x.op == 'less':
        return '({2} if {0} < {1} else {3})'.format(*args)
    if x.op in '+-*/':
        return f'({args[0]} {x.op} {args[1]})'
    return f'_{x.op}({", ".join(args)})'


def compiled(program):
    """The program as a Python function of its cells: cells -> (cells, {(actor, axis): value}, {channel: value})."""
    out = ['def program(c):', '  c, w, b = dict(c), {}, {}']
    for kind, *rest in program:
        at = {'let': 'c[{0!r}]', 'write': 'w[{0!r}, {1!r}]', 'bone': 'b[{0}]'}[kind].format(*rest[:-1])
        out.append(f'  {at} = {python(rest[-1])}')
    names = {'_' + k: f for k, (f, _) in CALLS.items()} | {'_max': max, '_min': min}
    exec('\n'.join([*out, '  return c, w, b']), names)
    return names['program']


def text(x, get):
    if x.op == 'num':
        return n(x.args[0])
    if x.op == 'var':
        return get(x.args[0])
    if x.op == 'less':
        a, b, yes, no = (text(a, get) for a in x.args)
        return f'{a} {b} < if {yes} else {no} then'
    return ' '.join([*(text(a, get) for a in x.args), x.op if x.op in OPS else CALLS[x.op][1]])


def forth(name, program, get, put, ix, block):
    """One word. Bones go to the mailboxes from `block` up."""
    out = [f': {PREFIX}-{name}']
    for kind, *rest in program:
        v = text(rest[-1], get)
        if kind == 'let':
            out.append(f'  {v} {put(rest[0])}')
        elif kind == 'write':
            if isinstance(rest[1], int):             # an actor's own mailbox: a light's colour, a dome's opacity
                out.append(f'  {v} {rest[1]} {ix[rest[0]]} write-actor-mailbox')
            else:
                assert rest[1] in AXES
                out.append(f'  {v} {ix[rest[0]]} {PREFIX}-w{rest[1]}')
        else:
            out.append(f'  {v} {block + rest[0]} {PREFIX}!')
    return [*out, ' ;']


def cells_of(*programs):
    return list(dict.fromkeys(s[1] for p in programs for s in p if s[0] == 'let'))
