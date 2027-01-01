"""A reed per Homeboard channel. No synthetic fallback when playback is silent."""

from scene import Shape, material, start


def build():
    start(eye=(0, -8, 1), target=(0, 0, 1), ambient=(0.36, 0.49, 0.67))
    colors = [
        (0.95, 0.15, 0.16),
        (0.99, 0.45, 0.1),
        (0.98, 0.74, 0.18),
        (0.25, 0.92, 0.56),
        (0.045, 0.8, 0.74),
        (0.15, 0.51, 1),
        (0.65, 0.21, 0.95),
        (0.98, 0.15, 0.52),
    ]
    pond = material("Water", (0.05, 0.21, 0.31))
    Shape().box(pond, (0, 0, -2.4), (22, 11, 0.22)).place("Water")
    lines = [": reduce-motion 608 read-mailbox if .25 else 1 then ;"]
    for i, c in enumerate(colors):
        tint = material("Tip" + str(i), c, flat=True)
        x = 1.82 * (i - 3.5)
        reed = Shape().disc(tint, (0, 0, 1.09), 0.061, 2.18, n=10)
        reed.ball(tint, (0, 0, 2.25), (0.37, 0.37, 0.76), 16)
        reed.ball(tint, (-0.28, 0, 1.12), (0.14, 0.22, 0.59), 12, (0, -0.53, 0))
        reed.place(f"Reed{i}", (x, 0, -2.2))
        lines.append(
            f"{600 + i} read-mailbox 0 max 1 min {730 + i} read-mailbox - dt 9 * 1 min * {730 + i} read-mailbox + dup {730 + i} write-mailbox reduce-motion * dup .05 * INDEXOF_ROTATION_B {{Reed{i}}} write-actor-mailbox 1.41 * 1 + INDEXOF_Z_SCALE {{Reed{i}}} write-actor-mailbox"
        )
    return "\n".join(lines)
