"""Two fans of vanes. Only the right fan has reverse triangles."""

import math
from scene import Shape, start, material, pi, tau


def build():
    start(eye=(0, -7, 0), ambient=(0.6, 0.65, 0.75))
    copper = material("Copper", (1, 0.39, 0.11), single=True)
    ochre = material("Honey", (1, 0.76, 0.22), single=True)
    teal = material("Viridian", (0.035, 0.8, 0.72), single=True)
    back = material("Reverse", (0.19, 0.52, 0.91), single=True)
    ivory = material("Arrow", (0.92, 0.99, 0.96), flat=True)
    base = material("Dial", (0.035, 0.11, 0.19))
    script = []
    for k, x in enumerate([-3.26, 3.26]):
        dial = Shape().disc(base, (x, 0.35, 0), 2.94, 0.14, (pi / 2, 0, 0), 64, 2.81)
        dial.disc(ivory, (x, 0.265, 0), 2.76, 0.02, (pi / 2, 0, 0), 64, 2.732)
        dial.ball(teal, (x, -0.3, 0), 0.32)
        for i in range(12):
            a = tau * i / 12
            points = [(0.32, 0, 0), (1.84, 0, -0.44), (2.52, 0, 0), (1.91, 0, 0.41)]
            verts = [
                (
                    u * math.cos(a) - v * math.sin(a),
                    0,
                    u * math.sin(a) + v * math.cos(a),
                )
                for u, _, v in points
            ]
            leaf = Shape().add(
                [copper, ochre, teal][i % 3], verts, [(0, 1, 2), (0, 2, 3)]
            )
            if k:
                leaf.add(back, verts, [(2, 1, 0), (3, 2, 0)])
            name = f"Petal{k}_{i}"
            leaf.place(name, (x, 0, 0))
            script.append(
                f"phase {i * 0.006 + math.atan2(-x, 7) / tau:.4f} + INDEXOF_ROTATION_C {{{name}}} write-actor-mailbox"
            )
        # A separate normal pointer tracks the first petal.
        arrow = Shape().disc(ivory, (0, -0.54, 0), 0.038, 1.08, (pi / 2, 0, 0), 10)
        arrow.lathe(
            ivory, (0, -1.16, 0), [(0.15, -0.16), (0.002, 0.16)], 10, (pi / 2, 0, 0)
        )
        arrow.place(f"Arrow{k}", (x, -0.43, 0))
        script += [
            f"phase {math.atan2(-x, 7) / tau:.4f} + INDEXOF_ROTATION_C {{Arrow{k}}} write-actor-mailbox",
            f"enabled .001 max dup INDEXOF_X_SCALE {{Arrow{k}}} write-actor-mailbox dup INDEXOF_Y_SCALE {{Arrow{k}}} write-actor-mailbox INDEXOF_Z_SCALE {{Arrow{k}}} write-actor-mailbox",
        ]
        dial.place("Dial" + str(k))
    return "\n".join(script)
