"""Mirror Cove's fixed-eye routes. Share the study's actors, joints and visibility gates."""

SIZE = 0.49


def wakes(batch, material, birds):
    """Use the study's crest geometry in the smaller clock coordinate system."""
    shape = birds.cove.wake()
    foam = material("FeatherWake", tuple(bytes.fromhex(shape.colours[0])))
    foam["wf_opacity"] = birds.cove.WAKE_OPACITY
    for i in range(4):
        mesh = batch()
        for face in shape.faces:
            # The close-up study uses a long, straight wake. Keep the near
            # crests here so the tangent never extends across the clock rim.
            if min(shape.points[j][0] for j in face) < -0.61:
                continue
            mesh.face(foam, [tuple(SIZE * x for x in shape.points[j]) for j in face])
        mesh.emit(f"FeatherWake{i}", gate=1147)


def words(ids, fields, units, birds):
    tl = birds.tl
    first = ids["Hen"]
    for i, key in enumerate(tl.ACTORS):
        assert ids[birds.CAST[key][0]] == first + i
    wake = ids["FeatherWake0"]
    assert all(ids[f"FeatherWake{i}"] == wake + i for i in range(4))
    visible = birds.stage.VISIBLE
    assert visible == 1150 and tl.MAX_DUCKLINGS == 12

    # Separate pose blocks, in exporter joint order. Unused rotations stay at zero.
    def joint(name, axis, chick=False):
        base, order = (1135, tl.DUCKLING_JOINTS) if chick else (1170, tl.ADULT_JOINTS)
        return base + 3 * order.index(name) + "xyz".index(axis)

    return f"""
: bird 1166 read-mailbox ;
: bird-id bird {first} + ;
: bird-time INDEXOF_TIME read-mailbox ;
: bird-phase 1167 read-mailbox ;
: chick bird 0 > bird 13 < & ;
: bird-put ( value field -- )
  chick 0 = if
    over over bird 12 - 0 max {wake} + write-actor-mailbox
  then bird-id write-actor-mailbox ;
: bird-joints
  {fields["Paddle"]} setting if
    bird-time 1.3 * bird .37 * + sin-rev 1168 write-mailbox
    bird-time .13 * bird .26 * + sin-rev 1169 write-mailbox
  else 0 1168 write-mailbox 0 1169 write-mailbox then
  chick if
    1168 read-mailbox .085 * dup {joint("leg_l","y",True)} write-mailbox
    negate {joint("leg_r","y",True)} write-mailbox
    1169 read-mailbox .09 * {joint("head","z",True)} write-mailbox
    1135 12
  else
    1168 read-mailbox .09 * dup {joint("leg_l","y")} write-mailbox
    negate {joint("leg_r","y")} write-mailbox
    1168 read-mailbox .08 * dup 0 max {joint("foot_l","y")} write-mailbox
    negate 0 max {joint("foot_r","y")} write-mailbox
    1169 read-mailbox .10 * {joint("head","z")} write-mailbox
    1169 read-mailbox .025 * {joint("neck","y")} write-mailbox
    1170 27
  then 8 bird-id deform-block drop ;
: bird-circle ( x y radius phase -- )
  fraction 1167 write-mailbox
  dup bird-phase sin-rev * rot + {units} * INDEXOF_Y_POS bird-put
  bird-phase cos-rev * + {units} * INDEXOF_X_POS bird-put
  bird-phase .25 + fraction INDEXOF_ROTATION_C bird-put
  bird-time .7 * bird .31 * + sin-rev {units * .004} * INDEXOF_Z_POS bird-id write-actor-mailbox ;
: bird-swim
  bird 13 < if
    .94 -1.59 .49 bird-time 36 / .42 + bird .037 * -
    chick if .041 - then
  else bird 15 = if
    2.45 1.74 .84 bird-time 63 / .14 +
  else
    1.55 .02 .60 bird-time 49 / .52 + bird 14 = if .156 - then
  then then bird-circle
  bird-joints ;
: flock-tick
  {fields["Ducks"]} setting ice 0 = & if 1 else 0 then 1148 write-mailbox
  1148 read-mailbox {fields["Wakes"]} setting * 1147 write-mailbox
  0 1166 write-mailbox
  begin
    1148 read-mailbox
    chick if bird {fields["Ducklings"]} setting <= & then
    dup if bird-swim then
    if 1 else 0 then {visible} bird + write-mailbox
    bird 1 + dup 1166 write-mailbox 16 =
  until ;
"""
