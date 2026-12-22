"""Generate coordinator input for the live Sea Stars water checkboxes."""

import json
from pathlib import Path

KEYS = {
    "O": "DPAD_CENTER",
    "U": "DPAD_UP",
    "D": "DPAD_DOWN",
    "L": "DPAD_LEFT",
    "R": "DPAD_RIGHT",
    "B": "BACK",
}
FOG, ABSORPTION, CAUSTICS = 1, 2, 3


def make(pilot):
    events = []

    def tap(t, keys):
        for i, key in enumerate(keys):
            events.append(
                dict(
                    at=t + 0.5 * i,
                    key=KEYS[key],
                    action="hold",
                    ms=1900 if key == "O" else 175,
                )
            )

    def set_water(at, field, on):
        # Hold OK for the settings form. Move from Residents to the fourth sheet,
        # then from Diagnostic override to the chosen checkbox. Back commits.
        tap(float(at), "O")
        tap(at + 2.5, "UDDDR" + "D" * field + ("R" if on else "L"))
        if pilot:
            events.append(dict(at=at + 7.5, capture="form-" + str(at)))
        tap(at + 9 if pilot else at + 7.5, "B")

    if pilot:
        set_water(2, ABSORPTION, True)
        set_water(16, CAUSTICS, True)
        set_water(30, ABSORPTION, False)
    else:
        changes = [
            (FOG, True),
            (FOG, False),
            (ABSORPTION, True),
            (CAUSTICS, True),
            (CAUSTICS, False),
            (ABSORPTION, False),
            (CAUSTICS, True),
            (ABSORPTION, True),
            (ABSORPTION, False),
            (CAUSTICS, False),
        ]
        for i, (row, on) in enumerate(changes):
            set_water(39 + 56 * i, row, on)
    return dict(input_script=events)


if __name__ == "__main__":
    for kind in ["pilot", "matrix"]:
        Path("celbench-" + kind + ".json").write_text(
            json.dumps(make(kind == "pilot"), indent=1)
        )
