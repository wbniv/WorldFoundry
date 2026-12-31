"""Compile actor ids and the settings catalog into a zForth growth director."""
from tree import AGES
import tour


def growth_words(ids, owner, fields, layers, on_entry='', light='1'):
    # Visibility 103..105 controls the garden actors, 106..108 the full set.
    # 110..119 hold morph channels and 120..130 hold shared playback state.
    def prop(name):
        return f'{owner} {fields[name]} property@ drop'

    words = [
        ': m-speed ' + prop('Growth speed') + ' '.join(
            f' dup {i} = if drop {rate} else' for i,rate in enumerate([0,.25,.5,1,2,4])) +
        ' drop 8 then then then then then then ;',
        # Read exact seed bytes: ordinary property@ only accepts signed 16-bit values.
        f': m-seed {owner} {fields["Seed"]} property-int-bytes@ drop drop drop '
        'dup 125 read-mailbox <> if 1 126 write-mailbox then 125 write-mailbox '
        'dup 124 read-mailbox <> if 1 126 write-mailbox then 124 write-mailbox ;',
        ': m-start 124 read-mailbox 73 * 125 read-mailbox 151 * + 256 mod 256 / '
        f'120 read-mailbox 0 = if {prop("Random seed on entry")} if drop random 255 & 256 / then '
        f'{on_entry} 1 120 write-mailbox then 127 write-mailbox '
        '0 122 write-mailbox 0 126 write-mailbox 123 read-mailbox 121 write-mailbox ;',
        f': m-clock m-seed {prop("Initial age")} dup 123 read-mailbox <> '
        'if 1 126 write-mailbox then 123 write-mailbox '
        '120 read-mailbox 0 = 126 read-mailbox | if m-start then '
        'INDEXOF_DELTA_TIME read-mailbox 0 max .1 min m-speed * '
        'dup 121 read-mailbox + 120 min 121 write-mailbox '
        '.25 * 122 read-mailbox + dup floor - 122 write-mailbox ;',

        f': m-visible {prop("Wood")} {prop("Leaf colour")} dup 129 write-mailbox '
        f'3 = if 0 else {prop("Leaves")} then dup {prop("Leaf sprays")} * ;',
        ': m-ramp 121 read-mailbox swap - swap / 0 max 1 min ;',
    ]

    # Consume wood, foliage and spray flags in reverse stack order. Skip all
    # morph calls for hidden layers, including the inactive detail level.
    def show(first):
        return ' '.join(f'{m} write-mailbox' for m in range(first+2,first-1,-1))

    if 'Tree detail' in fields:
        words.append(f': m-layers {prop("Tree detail")} if 0 0 0 {show(103)} m-visible {show(106)} '
                     f'else 0 0 0 {show(106)} m-visible {show(103)} then ;')
    else:
        words.append(f': m-layers {prop("Japanese maple")} if m-visible else 0 0 0 then {show(103)} ;')
    # Coefficients are differences of successive ramps. The residual
    # weight belongs to the mature basis. All groups use the same clock.
    previous = '1'
    ramps = []
    for i,(a,b) in enumerate(zip(AGES,AGES[1:])):
        current = f'{b-a} {a} m-ramp'
        ramps.append(f'{previous} {current} - {110+i} write-mailbox')
        previous = current
    words += [
        ': m-weights ' + ' '.join(ramps) +
        f' {prop("Sway")} if 122 read-mailbox 127 read-mailbox + sin-rev '
        '121 read-mailbox 120 / * else 0 then 115 write-mailbox ;',
        f': m-tint 118 write-mailbox 117 write-mailbox 116 write-mailbox {light} 119 write-mailbox ;',
        ': m-show dup 127 read-mailbox .9765625 - INDEXOF_ROTATION_C rot write-actor-mailbox '
        '>r 110 10 7 r> deform-block 130 read-mailbox max 130 write-mailbox ;',
    ]
    tick = ['m-layers','m-weights']
    # Each set visits wood, leaves and then extra sprays, which share leaf tint.
    for mailbox in sorted(set(layers.values())):
        tint = ('1 1 1 m-tint',
                '129 read-mailbox 1 = if .74 .94 .36 else '
                '129 read-mailbox 2 = if 1 .28 .10 else .39 .82 .35 then then m-tint',
                '')[(mailbox-103)%3]
        calls = ' '.join(f'{ids[name]} m-show' for name,m in layers.items() if m==mailbox)
        word = f'm-layer-{mailbox}'
        words.append(f': {word} {mailbox} read-mailbox if {tint} {calls} then ;')
        tick.append(word)
    words.append(': m-tree '+' '.join(tick)+' ;')
    return words


def script(ids, fields, layers, spawn):
    owner = ids['MapleSettings']
    player = ids['Player']
    cam = ids['TreeView']

    def prop(name):
        return f'{owner} {fields[name]} property@ drop'

    def reset(axis, value):
        return f'{value} INDEXOF_{axis} {player} write-actor-mailbox'

    def move(actor):
        # Consume an XYZ triplet in reverse stack order.
        return ' '.join(f'INDEXOF_{axis}_POS {actor} write-actor-mailbox' for axis in 'ZYX')

    eye,target = tour.pose(120)
    words = [
        ': m-reset ' + ' '.join(reset(k+'_POS',v) for k,v in zip('XYZ',spawn)) +
        ' ' + ' '.join(reset(k+'SPEED',0) for k in 'XYZ') + ' ' + reset('ROTATION_C',.25) + ' ;',
        ': m-keys INDEXOF_HARDWARE_JOYSTICK1_RAW read-mailbox dup JOYSTICK_BUTTON_B & '
        'if m-reset then drop ;',

        f': m-guides {prop("Grid")} 100 write-mailbox {prop("Player visible")} 101 write-mailbox '
        f'{prop("Rulers")} 102 write-mailbox ;',
    ]
    words += growth_words(ids,owner,fields,layers,on_entry='m-reset')
    words += tour.script()
    # Rotate both focus and camera around the trunk by the tree's seed angle.
    words += [
        f': m-aim {move(ids["TreeTarget"])} ;',
        f': m-eye {move(cam)} ;',
        ': m-tour m-track 127 read-mailbox .9765625 - dup sin-rev 147 write-mailbox '
        'dup cos-rev 148 write-mailbox 140 read-mailbox + 140 write-mailbox '
        '143 read-mailbox 148 read-mailbox * 144 read-mailbox 147 read-mailbox * - '
        '143 read-mailbox 147 read-mailbox * 144 read-mailbox 148 read-mailbox * + '
        '144 write-mailbox 143 write-mailbox '
        '143 read-mailbox 144 read-mailbox 145 read-mailbox m-aim '
        '143 read-mailbox 140 read-mailbox sin-rev 141 read-mailbox * + '
        '144 read-mailbox 140 read-mailbox cos-rev 141 read-mailbox * - '
        '142 read-mailbox m-eye ;',
        ': m-orbit INDEXOF_DELTA_TIME read-mailbox 0 max .1 min 30 / 128 read-mailbox + '
        'dup floor - 128 write-mailbox '
        f'128 read-mailbox sin-rev {-eye[1]} * 128 read-mailbox cos-rev {eye[1]} * {eye[2]} m-eye ;',
        f': m-view {prop("Camera view")} dup 1 = if drop {ids["Follow"]} else '
        f'dup 0 = if drop m-tour else 0 0 {target[2]} m-aim '
        f'2 = if m-orbit else 0 {eye[1]} {eye[2]} m-eye then then '
        f'{cam} then INDEXOF_CAMSHOT write-mailbox ;',
    ]
    words.append(': m-tick m-clock m-keys m-view m-guides m-tree ;')
    words.append('m-tick')
    return '\n'.join(words)
