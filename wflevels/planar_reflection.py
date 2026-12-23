"""Emit the shared planar reflection mailbox interface for a level director."""

from math import isfinite


def planar_pass(
    ids,
    *,
    quality,
    plane,
    sources,
    receivers,
    proxies=(),
    masks=(),
    fallback=(),
    coverage="0",
    conditional=None,
):
    """Return zForth for a single plane. Expressions must leave one number.

    'conditional' maps additional source names to 0/1 expressions. The
    explicit groups address actors, so identical mesh instances can differ.
    """
    if len(plane) != 4 or not all(map(isfinite, plane)) or not any(plane[:3]):
        raise ValueError("expected a nonzero plane normal and offset")
    roles = {}

    def tag(name, value):
        index = ids[name]
        if not 1 <= index <= 1090 or index in roles:
            raise ValueError(f"invalid or repeated planar actor {name} ({index})")
        roles[index] = value

    for role, group in enumerate((sources, receivers, proxies, masks, fallback), 1):
        for name in group:
            tag(name, str(role))
    for name, word in (conditional or {}).items():
        tag(name, word)

    cells = {800: quality, 805: coverage}
    cells.update({801 + i: str(value) for i, value in enumerate(plane)})
    cells.update({810 + index: role for index, role in roles.items()})
    return "".join(
        f"    {expr} {cell} write-mailbox\n" for cell, expr in sorted(cells.items())
    )
