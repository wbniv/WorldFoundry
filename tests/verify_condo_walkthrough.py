#!/usr/bin/env python3
"""Exercise live profile changes and interrupt/restart the route on one player."""
import json
import subprocess
import tempfile
import time
from pathlib import Path

import verify_condo_camera_controls as camera

h = camera.h
h.WORK = h.SHOTS = Path(tempfile.mkdtemp(prefix='wf-walkthrough-'))
h.PORT = 7794
print('Evidence:', h.WORK, flush=True)
catalog = json.loads(subprocess.check_output([
    h.REPO/'wftools/wf_attr_edit/target/release/catalog',
    h.REPO/'wfsource/source/oas/condosettings.oad']))
fields = {f['key']: f['index'] for f in catalog['fields']}
owner = camera.actor('CondoSettings')

with h.game('walkthrough') as (cli, player):
    def value(m):
        return h.value(cli, player, m)

    for m in (93, 94, 110, 112, 119, 121, 143, 144, 150, 151, 152, 153, 154,
              160, 162, 500, 502, 503):
        cli.watch(player, m)
    assert h.wait(lambda: value(110) == 1), 'walkthrough did not start'
    # Inject only the setter. Use the original compiled control words each tick.
    cli.send(dict(op='reload_script', idx=player, source=(
        f'160 read-mailbox if 161 read-mailbox {owner} 160 read-mailbox property! '
        '162 write-mailbox 0 160 write-mailbox then walkthrough')))

    def change(field, n):
        cli.set_mailbox(162, -1, player)
        assert h.wait(lambda: value(162) == -1)
        cli.set_mailbox(161, n, player)
        cli.set_mailbox(160, fields[field], player)
        assert h.wait(lambda: value(162) == 1), (field, n, value(162))

    def visible():
        return tuple(bool(value(m)) for m in range(150, 155))

    assert visible() == (1, 0, 0, 0, 0)
    h.place(cli, player, (4.15, -1.05, 16.05))
    for mode, expected in [(1, (0,1,1,0,0)), (2, (0,1,1,1,0)),
                           (3, (0,1,0,0,1)), (0, (1,0,0,0,0))]:
        change('Balcony', mode)
        assert h.wait(lambda: visible() == expected), (mode, visible())
        time.sleep(.3)
        h.screenshot(cli, f'balcony-{mode}.png')
    cli.inject_input('joystick1_raw', camera.B, duration_frames=-1)
    change('Controls', 1)
    assert h.wait(lambda: value(143) == 1 and value(144) == 1)
    h.release(cli)
    assert h.wait(lambda: value(144) == 0)
    assert value(119) == 0
    camera.hold(cli, camera.A, .12)
    assert h.wait(lambda: value(112) == 1)
    change('Controls', 0)
    assert h.wait(lambda: value(112) == 0 and value(143) == 0)
    change('Guided tour', 1)
    assert h.wait(lambda: value(503) == 1 and value(94) == 1)
    assert h.wait(lambda: 0 < value(94) < 1, timeout=45), value(500)
    change('Guided tour', 0)
    assert h.wait(lambda: value(503) == 0 and value(144) == 0)
    assert value(502) == 0
    # Back away from the moving door, not into its collider.
    start = value(h.POS[1])
    cli.inject_input("joystick1_raw", camera.DOWN, duration_frames=-1)
    assert h.wait(lambda: value(h.POS[1]) < start - .4), (start, value(h.POS[1]))
    h.release(cli)
    change('Guided tour', 1)
    assert h.wait(lambda: value(503) == 1 and value(500) == 0)
    assert h.wait(lambda: value(502) == 1 and value(503) == 0, timeout=130), value(500)
    assert value(94) == 0
    time.sleep(.3)
    assert value(503) == 0
    h.switch(cli, 640)
assert not h.failures, h.failures
print('PASS: controls, fittings, tour cancellation, restart and manual control')
