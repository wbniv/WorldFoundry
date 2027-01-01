"""Marigold kit: zForth text helpers for the villages' directors: number literals, scratch cells and the common words.

The director (marigold_director.py) poses everything from WALL_HOUR, WALL_MINUTE and WALL_SECOND each frame; scratch values
live in global user mailboxes CELL0 and up, rewritten every frame, so the director keeps no state (HOWTO T2).
"""
from __future__ import annotations

PREFIX = 'mc'
CELL0 = 600                    # scratch cells 600..699 (the global user mailboxes the clocks use for scratch)


def n(x: float) -> str:
    """A float literal zForth parses (strtof), without a trailing zero tail."""
    s = f'{x:.9f}'.rstrip('0').rstrip('.')
    return '0' if s in ('', '-0') else s


class Cells:
    """Named scratch cells: get('t') -> 'ic-t ic@', put('t') -> 'ic-t ic!'."""

    def __init__(self, names, words):
        clash = set(names) & set(words)
        assert not clash, f'scratch cells shadow words: {sorted(clash)}'
        assert len(set(names)) == len(names), 'a scratch cell is named twice'
        assert CELL0 + len(names) <= 700, 'out of scratch cells'
        self.names = list(names)

    def get(self, name):
        assert name in self.names, name
        return f'{PREFIX}-{name} {PREFIX}@'

    def put(self, name):
        assert name in self.names, name
        return f'{PREFIX}-{name} {PREFIX}!'

    def definitions(self):
        return [f': {PREFIX}-{name} {CELL0 + i} ;' for i, name in enumerate(self.names)]


def common(title):
    p = PREFIX
    return [
        f'\\ {title} (generated; do not edit)',
        f': {p}@ read-mailbox ; : {p}! write-mailbox ;',
        f': {p}-sm 0 max 1 min dup dup * swap 2 * 3 swap - * ;',
        f': {p}-frac dup floor - ;',
        f': {p}-mod ( a b -- r ) over over / floor * - ;',
        f': {p}-wx ( v actor -- ) INDEXOF_X_POS swap write-actor-mailbox ;',
        f': {p}-wy ( v actor -- ) INDEXOF_Y_POS swap write-actor-mailbox ;',
        f': {p}-wz ( v actor -- ) INDEXOF_Z_POS swap write-actor-mailbox ;',
        f': {p}-wa ( v actor -- ) INDEXOF_ROTATION_A swap write-actor-mailbox ;',
        f': {p}-wb ( v actor -- ) INDEXOF_ROTATION_B swap write-actor-mailbox ;',
        f': {p}-wc ( v actor -- ) INDEXOF_ROTATION_C swap write-actor-mailbox ;',
    ]


def window(var, start, length):
    """sm((var - start) / length), var already on the stack's text form."""
    return f'{var} {n(start)} - {n(length)} / {PREFIX}-sm'


def bump(var, a, la, b, lb):
    """sm((var - a) / la) * (1 - sm((var - b) / lb)): rises over [a, a + la], falls over [b, b + lb]."""
    return f'{window(var, a, la)} 1 {window(var, b, lb)} - *'
