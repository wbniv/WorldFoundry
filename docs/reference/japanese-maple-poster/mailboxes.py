"""Symbolic names for the maple director's mailboxes shown on the poster."""
TREE_AGE = 121
POSE_AGE = 136
BRANCH_WEIGHT = 112
NAMES = {POSE_AGE: 'POSE_AGE', TREE_AGE: 'TREE_AGE', BRANCH_WEIGHT: 'BRANCH_WEIGHT'}


def named(tokens):
    """Replace mailbox addresses only, preserving durations and starting ages."""
    result = tokens.copy()
    for i,op in enumerate(tokens):
        if op in ('read-mailbox','write-mailbox'):
            result[i-1] = NAMES[int(tokens[i-1])]
    return result
