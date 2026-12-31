"""Symbolic names for the maple director's two mailboxes shown on the poster."""
TREE_AGE = 121
POSE_30S_WEIGHT = 112
NAMES = {TREE_AGE: 'TREE_AGE', POSE_30S_WEIGHT: 'POSE_30S_WEIGHT'}


def named(tokens):
    """Replace mailbox addresses only, preserving durations and starting ages."""
    result = tokens.copy()
    for i,op in enumerate(tokens):
        if op in ('read-mailbox','write-mailbox'):
            result[i-1] = NAMES[int(tokens[i-1])]
    return result
