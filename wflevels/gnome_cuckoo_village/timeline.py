"""The daily schedule is sampled from local time on every frame, including resume."""

from math import floor

SLOT = 240
START = 30
HOME = START + 3 * SLOT
END = 870
CALL = 1.4


def schedule(hour, minute, second):
    quarter, offset = divmod(minute, 15)
    t = offset * 60 + second
    slot, phase = divmod(t - START, SLOT)
    route = (3 * quarter + int(slot)) % 4 if START <= t < HOME else None
    calls = hour % 12 or 12
    beat = (t - 1) / CALL
    return route, phase, floor(beat) + 1 if not quarter and 0 <= beat < calls else 0


def shots(layout):
    """Use the route's plan coordinates and lift over the roofs between stops."""
    eye = layout["eye"]
    clock = [*eye, 0, 0, eye[2]]
    for i, path in enumerate(layout["trips"].values()):
        view, focus = layout["cameras"][i]
        near, far = layout["districts"][2 * i : 2 * i + 2]
        frames = [(0, clock)]
        for t, x, y, z in path[1:-1]:
            if t == 48:
                frames.append((t, [x, y, 4, *near, 1.7]))
            elif t == 100:
                frames.extend([(t, view + focus), (108, view + focus)])
            else:
                # Keep the angle of view within a forward hemisphere on each leg.
                target = far if t == 128 else near if t < 100 or t == 171 else (0, 0)
                frames.append((t, [x, y, max(z, 7), *target, 2 if t < 216 else 8.75]))
        frames.append((SLOT, clock))
        yield frames
    b = layout["burrow"]
    door, room = (sum(b[k], []) for k in ("door", "section"))
    yield [
        (0, clock),
        (20, door),
        (30, door),
        (45, room),
        (75, room),
        (90, door),
        (100, door),
        (END - HOME, clock),
    ]
