"""Generate the paired suits' distance-based foot targets and local POSE channels."""

# Global mailboxes 700..744 are completely refilled per actor. 800/801 report
# the last POSE status. The clock uses 750..759 and status 802.
BASE = 700
CELLS = [
    "active",
    "animate",
    "dir",
    "q",
    "k",
    "u",
    "eased",
    "wave",
    "walk",
    "advance",
    "plant",
    "swingfoot",
    "liftfoot",
    "dy",
    "dz",
    "bend",
    "pitch",
    "yaw",
    "arm",
    "lead",
]


def words(ix, bones, setting):
    def channel(name, axis=0):
        return BASE + 3 * bones.index(name) + axis

    def write(name, expr, axis=0):
        return f"{expr} {channel(name, axis)} mc!"

    # 53 transfers of weight. First and last transfers start/end with
    # the boots together. Ease the first and last quarter metre.
    out = [
        ": eva-square dup * ;",
        ": eva-route ( half-cycle signed-side -- )",
        "mc-dir mc! dup floor 1 = if mc-dir mc@ -1 * mc-dir mc! then",
        "mc-frac 62 * dup mc-q mc! dup floor mc-k mc! mc-frac mc-u mc!",
        "mc-u mc@ mc-sm mc-eased mc!",
        "mc-u mc@ .5 * sin-rev eva-square mc-wave mc!",
        "mc-k mc@ 53 < if",
        "mc-q mc@ .5 - .5 * mc-advance mc!",
        "mc-k mc@ 0 = if mc-u mc@ eva-square .25 * mc-advance mc! then",
        "mc-k mc@ 52 = if 26 1 mc-u mc@ - eva-square .25 * - mc-advance mc! then",
        "mc-k mc@ .5 * mc-plant mc!",
        "mc-plant mc@ .5 - 0 max dup mc-plant mc@ .5 + 26 min swap - mc-eased mc@ * + mc-swingfoot mc!",
        "mc-dir mc@ .25 * mc-turn mc! 0 mc-lead mc!",
        "else",
        # Nine pivot steps. Swing foot advances to the next bearing, support
        # stays at the old one. The body bisects their headings.
        "26 mc-advance mc! mc-k mc@ 53 - mc-plant mc!",
        "mc-plant mc@ 1 - 0 max dup mc-plant mc@ 1 + 8 min swap - mc-eased mc@ * + mc-swingfoot mc!",
        ".25 mc-plant mc@ mc-swingfoot mc@ + 32 / - mc-dir mc@ * mc-turn mc!",
        "mc-plant mc@ mc-swingfoot mc@ + 32 / sin-rev -.065 * mc-dir mc@ * mc-lead mc!",
        "then",
        "mc-k mc@ 2 mc-mod mc-walk mc!",
        "mc-wave mc@ .025 * .066 - mc-animate mc@ * mc-bob mc! ;",
        ": eva-leg ( swing side -- )",
        "mc-arm mc! dup mc-wave mc@ * mc-liftfoot mc!",
        "if mc-swingfoot mc@ else mc-plant mc@ then",
        "mc-k mc@ 53 < if",
        "mc-advance mc@ swap - mc-dy mc! 0 mc-yaw mc!",
        "else",
        ".0625 * .25 swap - mc-dir mc@ * mc-turn mc@ - dup mc-yaw mc!",
        "sin-rev mc-arm mc@ * .2 * mc-dy mc!",
        "then",
        # Aligned bind axes, equal 34 cm links. Positive thigh X swings
        # toward +Y. Bend the knee forward and cancel both rotations at ankle.
        ".68 mc-bob mc@ + mc-liftfoot mc@ .102 * - mc-dz mc!",
        "mc-dy mc@ eva-square mc-dz mc@ eva-square + .2312 / 1 - -1 max 1 min acos-rev mc-bend mc!",
        "mc-dy mc@ mc-dz mc@ atan2-rev mc-bend mc@ .5 * - mc-pitch mc! ;",
        ": eva-pose",
        *[f"0 {BASE + i} mc!" for i in range(len(bones) * 3)],
        "mc-animate mc@ if",
        write("Chest", "-.016"),
        write("Chest", "mc-lead mc@ .4 *", 2),
        write("Helmet", ".016 mc-wave mc@ .003 * -"),
        write("Helmet", "mc-lead mc@", 2),
    ]
    for side, suffix in [(-1, "L"), (1, "R")]:
        swing = "1 mc-walk mc@ -" if side == -1 else "mc-walk mc@"
        out += [
            f"{swing} {side} eva-leg",
            write("Thigh" + suffix, "mc-pitch mc@"),
            write("Shin" + suffix, "mc-bend mc@"),
            write("Boot" + suffix, "mc-pitch mc@ mc-bend mc@ + -1 *"),
            write("Boot" + suffix, "mc-yaw mc@", 2),
            write("Arm" + suffix, ".021 mc-dy mc@ .155 * -"),
            write("Arm" + suffix, str(-side * 0.019), 1),
            write("Forearm" + suffix, "-.046 mc-liftfoot mc@ .012 * -"),
            write("Glove" + suffix, ".014"),
        ]
    out += [
        "then ;",
        ": eva-crew",
        f"{setting('EVA crew')} mc-active mc!",
        f"{setting('Suit animation')} mc-active mc@ * mc-animate mc!",
    ]
    for i, side in enumerate((-1, 1)):
        actor = ix[f"Suit{i}"]
        out += [
            f"mc-now mc@ {72 + 18 * i} mc-mod {36 + 9 * i} / {i * 0.5} + 2 mc-mod {side} eva-route",
            f"mc-dir mc@ {side} = if mc-advance mc@ else 26 mc-advance mc@ - then",
            f"mc-active mc@ * 14 + {side} * dup {actor} mc-wx {ix[f'Shade{i}']} mc-wx",
            f"mc-turn mc@ mc-active mc@ * {actor} mc-wc mc-bob mc@ {actor} mc-wz",
            f"eva-pose {BASE} 45 8 {actor} deform-block {800 + i} mc!",
        ]
    return out + [";"]
