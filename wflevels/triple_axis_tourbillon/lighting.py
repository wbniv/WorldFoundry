"""The clock's lamps under the viewer's control: the Lighting sheet's rows as director words (docs/howto/lighting.md).

Plan docs/plans/2026-12-25-tourbillon-runtime-lighting.md, Phase 3. The level has one ambient light (Room light) and three
lamps: `Sun`, the only one that shipped, then `Lamp2` and `Lamp3`, black until a scene lights them. A lamp has a bearing (0
from the viewer, 90 from the right, 180 from behind) and a height above level, both in degrees. The engine's light travels
along its actor's +X, so bearing b is a heading of b + 90 and height h a roll of h. The first lamp can also come close,
narrow to a spot and become a strip, and the rings can block the lamps (docs/plans/2026-12-25-engine-lighting.md).
Times come from the wall clock, and every movement and flicker fits a whole number of times into its minute, so none jumps.
"""
import joints

WARM, WHITE, COOL, FIRE = (1., .82, .58), (1., .95, .88), (.55, .70, 1.), (1., .60, .25)
LAMPS = ('Sun', 'Lamp2', 'Lamp3')
# Scene 0, As painted, is written out in words(): its lamp and room follow the time of day as they always have. The others:
# room light, then for each lamp its bearing, height, colour and power. The rows can double a power, but the engine's
# lights stop at 1, so a main lamp well under 1 leaves Brightness somewhere to go.
SCENES = {
    'One lamp': (.30, ((-40, 45, WARM, .70),)),
    'Two lamps': (.24, ((-55, 35, WARM, .75), (60, 25, COOL, .55))),
    'Showcase': (.34, ((-30, 55, WHITE, .42), (45, 50, WHITE, .32), (180, 30, WHITE, .45))),
    'From behind': (.15, ((150, 35, WARM, .85), (-120, 10, COOL, .55))),
    'Candlelight': (.16, ((-20, -25, FIRE, .75),)),
}
CANDLE = list(SCENES).index('Candlelight') + 1
CIRCLE, SWING, MINUTE_HAND, FOLLOW_DAY = 1, 2, 3, 4       # the Movement row; from MINUTE_HAND on, the time aims the first lamp
STEER = 60                                                # degrees a second while an arrow key is held
DIAL_SECONDS = 2
CENTRE = joints.CENTRE
CLOSEST, FARTHEST = 4.2, 23                               # from the rings' shared centre; their edge is at 3.17. The room ends at 24,
                                                          # and an actor that leaves its room is removed
FAR = 100                                                 # of the Distance row: a sun
POOL = 5.5                                                # the spot's radius at the centre as Spread nears 100
STRIP, STRIP_VIEW = 5.2, .433                             # a strip's length, and the least it may look for its distance
SHADOWED = LAMPS                                          # which lamps the rings block
SHADE_ROWS = 900                                          # rows an Android device draws while they do: a Chromecast HD holds
                                                          # 30 fps with one lamp at 900, and falls to 20 at 1080
UP, DOWN, RIGHT, LEFT = 1 << 11, 1 << 12, 1 << 13, 1 << 14
ROWS = ('Lighting', 'Turn', 'Raise', 'Brightness', 'Night lamps', 'Warmth', 'Room light', 'Movement',
        'Lamp distance', 'Spread', 'Lamp shape', 'Ring shadows')
# Scratch mailboxes. Turn and Raise with their fractions; seconds left of the dial; the first
# lamp's place for the dial (x right, y away, z up); this frame's movement, power, tint and room light; the last
# frame's scene, so the two spare lamps cost nothing while As painted leaves them dark; then five a lamp.
CELLS = {name: 4030 + n for n, name in enumerate(('turn', 'raise', 'dial', 'x', 'y', 'z', 'motion', 'power', 'tr', 'tg', 'tb', 'room', 'spare'))}
LAMP_CELLS = 4045         # bearing, height, red, green, blue


def get(name):
    return f'{CELLS[name] if isinstance(name, str) else name} read-mailbox'


def put(name):
    return f'{CELLS[name] if isinstance(name, str) else name} write-mailbox'


def words(idx, owner, fields):
    """Lines that define tb-visual-lights. They need tb-tod, tb-vsod, tb-vday, tb-vwarm and tb-minute."""
    def row(word, key):
        return f': {word} {owner} {fields[key]["index"]} property@ if else drop {fields[key]["default"]} then ;'
    lines = [row(word, key) for word, key in zip(('tl-scene', 'tl-turn', 'tl-raise', 'tl-bright', 'tl-dark', 'tl-warm', 'tl-room', 'tl-move',
                                              'tl-near', 'tl-spread', 'tl-strip', 'tl-shade'), ROWS)]
    lines += [
        # Steering: the arrows move Turn and Raise, the same rows as the sliders. The fraction lives here while a key is held.
        f': tl-turn! dup tl-turn = if drop else {owner} {fields["Turn"]["index"]} property! drop then ;',
        f': tl-raise! dup tl-raise = if drop else {owner} {fields["Raise"]["index"]} property! drop then ;',
        ': tl-key INDEXOF_HARDWARE_JOYSTICK1_RAW read-mailbox & if 1 else 0 then ;',
        f': tl-step INDEXOF_DELTA_TIME read-mailbox {STEER} * * ;',
        ': tl-wrap dup 180 > if 360 - then dup -180 < if 360 + then ;',
        ': tl-steer',
        f' {UP | DOWN | RIGHT | LEFT} tl-key if',
        f'  {DIAL_SECONDS} {put("dial")}',
        f'  tl-move {MINUTE_HAND} < if',
        f'   {get("turn")} {RIGHT} tl-key {LEFT} tl-key - tl-step + tl-wrap dup {put("turn")} round tl-turn!',
        f'   {get("raise")} {UP} tl-key {DOWN} tl-key - tl-step + -90 max 90 min dup {put("raise")} round tl-raise!',
        '  then',
        ' else',
        f'  {get("dial")} INDEXOF_DELTA_TIME read-mailbox - 0 max {put("dial")}',
        f'  tl-turn {put("turn")} tl-raise {put("raise")}',
        ' then ;',
    ]

    def lamp(n, bearing, height, *colour):
        base = LAMP_CELLS + 5 * n
        return [f'  {value} {put(base + i)}' for i, value in enumerate((bearing, height, *colour))]
    dark = [lamp(n, 0, 0, 0, 0, 0) for n in range(3)]
    lines += [': tl-as-painted', *lamp(0, -90, 0, 'tb-vday .90 * .10 + tb-vwarm .22 * +', 'tb-vday .76 * .14 + tb-vwarm .06 * +',
                                   'tb-vday .50 * .25 + tb-vwarm .10 * -'), *dark[1], *dark[2], f'  1 {put("room")} ;']
    for n, (name, (room, lamps)) in enumerate(SCENES.items(), 1):
        lines.append(f': tl-scene{n}')
        for k in range(3):
            if k < len(lamps):
                bearing, height, colour, power = lamps[k]
                lines += lamp(k, bearing, height, *(f'{c * power:.4f}' for c in colour))
            else:
                lines += dark[k]
        lines.append(f'  {room} {put("room")} ;')
    lines += [
        ': tl-set tl-scene ' + ' '.join(f'dup {n} = if drop tl-scene{n} else' for n in range(1, len(SCENES) + 1))
        + ' drop tl-as-painted' + ' then' * len(SCENES) + ' ;',
        # Warmth: up to a third off the blue one way and more red the other, never more than the lamp can give.
        ': tl-tint tl-warm 100 /',
        f' dup .22 * 1 + {put("tr")} dup 0 < if dup negate else dup then .02 * 1 swap - {put("tg")} -.38 * 1 + 1.25 min {put("tb")} ;',
        ': tl-second INDEXOF_WALL_SECOND read-mailbox ;',
        f': tl-flicker tl-scene {CANDLE} = if tl-second 87 * 60 / sin-rev .07 * .9 + tl-second 226 * 60 / sin-rev .05 * + else 1 then ;',
        f': tl-motion tl-move dup {CIRCLE} = if drop tl-second 6 * else {SWING} = if tl-second 20 / sin-rev 50 * else 0 then then {put("motion")} ;',
        # The first lamp's place when the time aims it. Follow the day crosses from left to right, 06:00 to 18:00, and goes
        # back by night; the previews of Time of day stand at 06:00, 12:00, 18:00 and 00:00.
        ': tl-hour tb-tod dup 0 = if drop tb-vsod 3600 / else dup 4 = if drop 0 else 6 * then then ;',
        f': tl-minute-hand tb-minute sincos-rev {put("z")} {put("x")} -.55 {put("y")} ;',
        f': tl-follow tl-hour 6 - 24 / sincos-rev negate {put("x")} dup 0 < if negate then .9 * .08 + {put("z")} -.45 {put("y")} ;',
        # Night lamps: the lamps' share of their power at Night, all of it by Dawn and Dusk. As painted has a night of its own.
        ': tl-night tl-scene if 1 1 tl-dark 100 / - 1 tb-vday 2 * 1 min - * - else 1 then ;',
        f': tl-hypot {get("x")} dup * {get("y")} dup * + {get("z")} dup * + sqrt ;',
    ]
    turned = lambda n: f'{get(LAMP_CELLS + 5 * n)} {get("turn")} + {get("motion")} +'
    raised = lambda n: f'{get(LAMP_CELLS + 5 * n + 1)} {get("raise")} +'
    aim = lambda n, heading, roll: [f'  {heading} INDEXOF_ROTATION_C {idx[LAMPS[n]]} write-actor-mailbox',
                                    f'  {roll} INDEXOF_ROTATION_B {idx[LAMPS[n]]} write-actor-mailbox']
    by_rows = lambda n: aim(n, f'{turned(n)} 90 + 360 /', f'{raised(n)} 360 /')
    lines += [
        ': tl-aim-first', f' tl-move {MINUTE_HAND} < if', *by_rows(0),
        f'  {raised(0)} 360 / sincos-rev {turned(0)} 360 / sincos-rev',      # sin h, cos h, sin b, cos b
        f'  2 pick * negate {put("y")} * {put("x")} {put("z")}',
        ' else', f'  tl-move {MINUTE_HAND} = if tl-minute-hand else tl-follow then',
        *aim(0, f'{get("y")} negate {get("x")} negate atan2-rev', f'{get("z")} tl-hypot / asin-rev'), ' then ;',
        ': tl-aim-rest', *by_rows(1), *by_rows(2), ' ;',
    ]
    for n, name in enumerate(LAMPS):
        base = LAMP_CELLS + 5 * n
        channel = [f'{get(base + 2 + i)} {get("power")} * {get(tint)} *' for i, tint in enumerate(('tr', 'tg', 'tb'))]
        lines += [f': tl-colour{n}'] + (['  tl-bright 100 / tl-flicker * tl-night * ' + put('power')] if n < 2 else [])
        # A light stops at 1. Past that all three colours stop together, so a bright lamp keeps its colour.
        lines += [f'  {" ".join(channel)}', '  2 pick 2 pick max over max 1 max',
                  *(f'  swap over / {3050 - i} {idx[name]} write-actor-mailbox' for i in range(3)), '  drop ;']
    # Where the first lamp stands. The row runs evenly in 1 / distance, as its light does. A power of 3 d^2 with the limit
    # of 1.5 keeps the light at the rings' centre what the sun's was, 3 d^2 / (d^2 + 2 d^2), so only the difference
    # between near and far parts grows as the lamp comes closer.
    sun = idx[LAMPS[0]]
    lines += [
        f': tl-far? tl-near {FAR} = ;',
        f': tl-distance 1 {1 / CLOSEST:.6f} tl-near 100 / {1 / CLOSEST - 1 / FARTHEST:.6f} * - / ;',
        ': tl-stand', f'  tl-distance tl-hypot /',          # d / |xyz|
        *(f'  dup {get(axis)} * {centre} + INDEXOF_{axis.upper()}_POS {sun} write-actor-mailbox' for axis, centre in zip('xyz', CENTRE)),
        '  drop', f'  tl-distance dup * 3 * INDEXOF_POINT_POWER {sun} write-actor-mailbox ;',
        f': tl-beam tl-far? tl-spread 100 = | if 0 else {POOL} tl-spread * 100 / tl-distance atan2-rev 720 * then INDEXOF_LAMP_CONE {sun} write-actor-mailbox ;',
        f': tl-length tl-strip if tl-far? if 10 else tl-distance then {STRIP_VIEW} * tl-far? 0 = if {STRIP} max then else 0 then INDEXOF_LAMP_LENGTH {sun} write-actor-mailbox ;',
        f': tl-lamp tl-far? if 0 else tl-stand 1000 then INDEXOF_POINT_RANGE {sun} write-actor-mailbox tl-beam tl-length',
        *(f'  tl-shade INDEXOF_POINT_SHADOW {idx[name]} write-actor-mailbox' for name in SHADOWED), ' ;',
    ]
    lines.append(f': tl-rows tl-shade if {SHADE_ROWS} else 0 then INDEXOF_DISPLAY_HEIGHT write-mailbox ;')
    room = f'{get("room")} * tl-room 100 / *'
    lines += [
        f': tl-dial {get("dial")} dup 0 > if 2 * 1 min >r tl-hypot {get("x")} over / swap {get("y")} over / swap {get("z")} swap / r> aim-dial else drop then ;',
        ': tb-visual-lights tl-steer tl-set tl-tint tl-motion tl-aim-first tl-lamp tl-colour0',
        f' tl-scene {get("spare")} + if tl-aim-rest tl-colour1 tl-colour2 then tl-scene {put("spare")}',
        f' tb-vday .72 * .28 + tb-vwarm .08 * + {room} 3048 {idx["Ambient"]} write-actor-mailbox',
        f' tb-vday .67 * .33 + tb-vwarm .03 * - {room} 3049 {idx["Ambient"]} write-actor-mailbox',
        f' tb-vday .55 * .45 + tb-vwarm .08 * - {room} tl-scene if 1.08 * then 3050 {idx["Ambient"]} write-actor-mailbox',
        ' tl-dial tl-rows ;',
    ]
    return lines
