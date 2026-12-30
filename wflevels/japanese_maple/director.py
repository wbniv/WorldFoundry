"""Compile actor ids and the settings catalog into a zForth growth director."""
from tree import AGES
import tour


def script(ids, fields, groups, spawn):
    # User mailboxes 100..105 hold visibility. 110..119 are shared morph
    # channels. 120..132 keep playback state, including both seed bytes.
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
        ': m-speed ' + prop('Growth speed') + ' '.join(
            f' dup {i} = if drop {rate} else' for i,rate in enumerate([0,.25,.5,1,2,4])) +
        ' drop 8 then then then then then then ;',
        # Read exact seed bytes: ordinary property@ only accepts signed 16-bit values.
        f': m-seed {owner} {fields["Seed"]} property-int-bytes@ drop drop drop '
        'dup 125 read-mailbox <> if 1 126 write-mailbox then 125 write-mailbox '
        'dup 124 read-mailbox <> if 1 126 write-mailbox then 124 write-mailbox ;',
        ': m-start 124 read-mailbox 73 * 125 read-mailbox 151 * + 256 mod 256 / '
        f'120 read-mailbox 0 = if {prop("Random seed on entry")} if drop random 255 & 256 / then '
        'm-reset 1 120 write-mailbox then 127 write-mailbox '
        '0 122 write-mailbox 0 126 write-mailbox 123 read-mailbox 121 write-mailbox ;',
        f': m-clock m-seed {prop("Initial age")} dup 123 read-mailbox <> '
        'if 1 126 write-mailbox then 123 write-mailbox '
        '120 read-mailbox 0 = 126 read-mailbox | if m-start then '
        'INDEXOF_DELTA_TIME read-mailbox 0 max .1 min m-speed * '
        'dup 121 read-mailbox + 120 min 121 write-mailbox '
        '.25 * 122 read-mailbox + dup floor - 122 write-mailbox ;',
        f': m-layers {prop("Grid")} 100 write-mailbox {prop("Player visible")} 101 write-mailbox '
        f'{prop("Rulers")} 102 write-mailbox {prop("Wood")} 103 write-mailbox '
        f'{prop("Leaf colour")} dup 129 write-mailbox 3 = if 0 else {prop("Leaves")} then '
        f'dup 104 write-mailbox {prop("Leaf sprays")} * 105 write-mailbox ;',
        ': m-ramp 121 read-mailbox swap - swap / 0 max 1 min ;',
    ]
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
        ': m-tint 118 write-mailbox 117 write-mailbox 116 write-mailbox 1 119 write-mailbox ;',
        ': m-show dup 127 read-mailbox .9765625 - INDEXOF_ROTATION_C rot write-actor-mailbox '
        '>r 110 10 7 r> deform-block 130 read-mailbox max 130 write-mailbox ;',
    ]
    for name,prefix,mailbox,tint in [
            ('wood','Wood',103,'1 1 1'),
            ('leaves','Foliage',104,'129 read-mailbox 1 = if .74 .94 .36 else '
             '129 read-mailbox 2 = if 1 .28 .10 else .39 .82 .35 then then')]:
        calls = ' '.join(f'{ids[n]} m-show' for n in groups if n.startswith(prefix) and not n.startswith('FoliageSpray'))
        words.append(f': m-{name} {mailbox} read-mailbox if {tint} m-tint {calls} then ;')
    sprays = ' '.join(f'{ids[n]} m-show' for n in groups if n.startswith('FoliageSpray'))
    # Spray cards inherit the tint from the leaves and share their growth clock.
    words.append(f': m-sprays 105 read-mailbox if {sprays} then ;')
    words.append(': m-tick m-clock m-keys m-view m-layers m-weights m-wood m-leaves m-sprays ;')
    words.append('m-tick')
    return '\n'.join(words)
