"""The review level's zForth director, and the mailbox map it shares with drive.py.

The level holds still until it is told otherwise. A driver writes the mailboxes below over the
debug bridge, then writes a new number to REQUEST. The director applies the ducks on every tick
and copies REQUEST to ACK once the new state has been drawn, so nobody has to guess a delay.

The camera waits for REQUEST. Its six cells can arrive on different ticks, and a camera caught
halfway, straight above the point it looks at, stops the engine: LookUp() cannot normalise.
"""

DUCKS = ("BlackDuck", "WoodDuckDrake", "WoodDuckHen", "MerganserDrake", "BlackDuckling")
JOINTS = (9, 9, 9, 9, 4)  # each duck's own rig

# Each duck has eight cells from 600: x, y, z, heading in turns, visible, and three spare.
DUCK, DUCK_STRIDE = 600, 8
X, Y, Z, HEADING, VISIBLE = range(5)
EYE, AIM = 640, 643  # x, y, z of the camera and of the point it looks at, as asked for
HELD = 660  # the same six cells, as last taken up
AMBIENT, SUN = 646, 647
WATER, SCREEN = 648, 649  # visibility of the pond and of the flat measuring backdrop
REQUEST, ACK, SETTLE, READY = 650, 651, 652, 653
POSE = 700  # three cells for each joint, duck after duck: 700 to 819
STATUS = 820  # 820 to 824, what deform-block returned, for each duck
SETTLED = 4  # ticks a request must stand before ACK, more than any swap chain holds


def duck_cell(i, field):
    return DUCK + DUCK_STRIDE * i + field


def pose_cell(i, joint, axis):
    return POSE + 3 * (sum(JOINTS[:i]) + joint) + axis


def script(indices, defaults):
    """defaults maps mailbox to its value at level start."""
    lines = [
        ": getc read-mailbox ;",
        ": putc write-mailbox ;",
        ": xyz ( x y z actor -- )",
        "  >r INDEXOF_Z_POS r@ write-actor-mailbox INDEXOF_Y_POS r@ write-actor-mailbox",
        "  INDEXOF_X_POS r> write-actor-mailbox ;",
        ": light ( level actor -- )",
        "  >r dup INDEXOF_LIGHT_RED r@ write-actor-mailbox dup INDEXOF_LIGHT_GREEN r@ write-actor-mailbox",
        "  INDEXOF_LIGHT_BLUE r> write-actor-mailbox ;",
        ": hold-camera",
        *(f"  {EYE + k} getc {HELD + k} putc" for k in range(6)),
        "  ;",
        ": defaults",
        *(f"  {v:g} {k} putc" for k, v in sorted(defaults.items())),
        f"  1 {READY} putc ;",
        ": pond-tick",
        f"  {READY} getc 0 = if defaults hold-camera then",
        f"  {REQUEST} getc {ACK} getc <> if hold-camera then",
    ]
    for i, name in enumerate(DUCKS):
        a = indices[name]
        x, y, z, heading = (duck_cell(i, f) for f in (X, Y, Z, HEADING))
        lines += [
            f"  {x} getc {y} getc {z} getc {a} xyz",
            f"  {heading} getc INDEXOF_ROTATION_C {a} write-actor-mailbox",
            f"  {pose_cell(i, 0, 0)} {3 * JOINTS[i]} 8 {a} deform-block {STATUS + i} putc",
        ]
    for name, cell in (("LookAt", HELD + 3), ("Camera", HELD), ("cs_wide", HELD)):
        lines.append(f"  {cell} getc {cell + 1} getc {cell + 2} getc {indices[name]} xyz")
    lines += [
        f"  {AMBIENT} getc {indices['Ambient']} light",
        f"  {SUN} getc {indices['Sun']} light",
        f"  {REQUEST} getc {ACK} getc <> if",
        f"    {SETTLE} getc 1 + {SETTLE} putc",
        f"    {SETTLE} getc {SETTLED} > if {REQUEST} getc {ACK} putc 0 {SETTLE} putc then",
        "  else",
        f"    0 {SETTLE} putc",
        "  then ;",
        "pond-tick",
    ]
    return "\n".join(lines) + "\n"
