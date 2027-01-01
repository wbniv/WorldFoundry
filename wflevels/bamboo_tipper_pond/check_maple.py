"""Live setting checks for capture_pc.py --test-maple at a frozen wall clock."""
import json
from pathlib import Path
import time


def exercise(client,idx,path):
    catalog = json.loads(Path(__file__).with_name('settings-capabilities.json').read_text())
    owner = idx['BambooPondSettings']
    fields = {item['key']:int(item['id']) for obj in catalog['objects'] if obj['owner']==owner
              for item in obj['settings']}
    director = idx['Director']
    channels = (103,104,105,109,131,132,*range(150,158))
    channels += tuple(m+100 for m in channels)
    for m in (*channels,115,119,120,121,122,127,129,130,135,136):
        client.watch(director,m)

    def read(m):
        return client.mailbox_values.get((director,m))

    def wait(test,description):
        end = time.monotonic()+15
        while not test():
            if time.monotonic()>end:
                raise AssertionError((description,client.mailbox_values))
            time.sleep(.05)

    def layers():
        return tuple(read(m) for m in (103,104,105))

    def hidden():
        return all(read(m)==0 for m in channels)

    # capture_pc has already checked these positions against the frozen clock.
    clock = {(idx[name],m):client.mailbox_values[idx[name],m]
             for name in ('FloatingLantern','Koi') for m in (3009,3010)}

    def check_clock():
        for key,expected in clock.items():
            assert abs(client.mailbox_values[key]-expected)<.001,(key,expected,client.mailbox_values[key])

    def snapshot(name):
        filename = str(path.with_name(path.stem+'-'+name+'.png'))
        client.send(dict(op='screenshot',filename=filename))
        assert client.wait_for(lambda m:m.get('op')=='screenshot_done' and
                               m.get('filename')==filename,timeout=30),name

    def change(key,value):
        client.set_mailbox(135,-1,director)
        wait(lambda:read(135)==-1,'ready for '+key)
        client.set_mailbox(134,value,director)
        client.set_mailbox(133,fields[key],director)
        wait(lambda:read(135)==1,key)

    wait(lambda:read(120)==1 and read(121)==120 and read(129)==2,'autumn at maturity')
    assert layers()==(1,1,1)
    # A test-only write before the existing tick exercises the real property setter.
    client.send(dict(op='reload_script',idx=director,source=(
        f'133 read-mailbox if 134 read-mailbox {owner} 133 read-mailbox property! '
        '135 write-mailbox 0 133 write-mailbox then bp-tick')))
    change('Growth speed',0)
    change('Japanese maple',0)
    wait(hidden,'tree hidden')
    snapshot('off')
    change('Initial age',60)
    wait(lambda:read(121)==60,'seek while hidden')
    change('Growth speed',3)
    wait(lambda:read(121)>60.25,'growth while hidden')
    change('Growth speed',0)
    assert hidden()
    paused_age = read(121)
    change('Japanese maple',1)
    wait(lambda:layers()==(1,1,1),'restore growing maple')
    assert read(121)==paused_age
    check_clock()
    change('Japanese maple',0)
    wait(hidden,'hide before seeking')
    change('Initial age',45)
    change('Japanese maple',1)
    wait(lambda:layers()==(1,1,1) and read(121)==45,'seek while hidden')
    snapshot('young')
    change('Initial age',120)
    wait(lambda:read(121)==120,'mature again')

    def foliage(expected):
        wait(lambda:tuple(read(m) for m in (104,109,105,131,132))==expected, str(expected))
        assert read(121)==120 and read(130)==0

    foliage((1,1,1,0,0))
    def visible(*expected):
        wait(lambda:all(read(m)==int(m in expected) for m in channels),str(expected))
        assert read(130)==0

    for density in (1,2):
        first = 150+4*(density-1)
        change('Shoot density',density)
        visible(103,104,first,first+1)
        snapshot('density-'+str(100-density*25))
        change('Leaf cards',1)
        visible(103,104,first+2,first+3)
        change('Seed',43)
        visible(203,204,first+102,first+103)
        change('Japanese maple',0)
        wait(hidden,'hide alternate specimen')
        change('Japanese maple',1)
        change('Seed',42)
        change('Leaf cards',0)
    change('Shoot density',0)
    visible(103,104,109,105)
    change('Seed',43)
    visible(203,204,209,205)
    snapshot('seed-43')
    change('Seed',42)
    visible(103,104,109,105)
    change('Early leaves',0)
    foliage((0,1,1,0,0))
    change('Tip leaves',0)
    foliage((0,0,1,0,0))
    change('Leaf cards',1)
    foliage((0,0,0,0,1))
    change('Tip leaves',1)
    change('Early leaves',1)
    foliage((1,0,0,1,1))
    snapshot('trimmed')
    change('Leaf colour',3)
    foliage((0,0,0,0,0))
    change('Leaf colour',2)
    change('Leaf sprays',0)
    foliage((1,0,0,1,0))
    change('Leaves',0)
    foliage((0,0,0,0,0))
    change('Leaves',1)
    change('Japanese maple',0)
    foliage((0,0,0,0,0))
    change('Japanese maple',1)
    change('Leaf cards',0)
    foliage((1,1,0,0,0))
    wait(lambda:layers()==(1,1,0),'shoot fill off')
    change('Leaf sprays',1)
    for season,name in enumerate(('summer','spring','autumn','winter')):
        change('Leaf colour',season)
        wait(lambda:read(129)==season,name)
        assert layers()==((1,0,0) if season==3 else (1,1,1))
        if season!=2:
            snapshot(name)
    change('Leaf colour',2)
    change('Leaves',0)
    wait(lambda:layers()==(1,0,0),'leaves hidden')
    change('Leaves',1)
    change('Wood',0)
    wait(lambda:layers()==(0,1,1),'wood hidden')
    change('Wood',1)
    lamp = idx['LanternLamp']
    for mb in (3048,3055,3057):
        client.watch(lamp,mb)
    def light(power):
        target = (1,3.2,power) if power else (0,0,0)
        wait(lambda:all(abs(client.mailbox_values.get((lamp,m),-1)-expected)<.002
                        for m,expected in zip((3048,3055,3057),target)), 'lamp '+str(target))

    change('Time of day',2)
    light(0)
    change('Time of day',3)
    light(.45)
    snapshot('dusk')
    change('Time of day',4)
    wait(lambda:abs(read(119)-.48)<.001,'moonlit maple')
    light(1)
    snapshot('night')
    change('Lantern light',0)
    light(0)
    assert abs(read(119)-.48)<.001
    snapshot('night-off')
    change('Lantern light',1)
    light(1)
    angle = read(127)
    change('Seed',43)
    wait(lambda:read(127)!=angle,'new orientation')
    change('Sway',0)
    change('Initial age',10)
    change('Growth speed',3)
    wait(lambda:read(121)>10.25 and read(121)<20,'growth resumed')
    assert read(115)==0
    change('Sway',1)
    wait(lambda:abs(read(115))>.001,'wind resumed')
    assert read(130)==0
    check_clock()
    print('Maple live settings passed',flush=True)
