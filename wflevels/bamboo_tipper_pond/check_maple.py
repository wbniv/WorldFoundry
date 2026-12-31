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
    for m in (103,104,105,109,131,132,115,119,120,121,122,127,129,130,135):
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
    wait(lambda:layers()==(0,0,0),'tree hidden')
    snapshot('off')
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
        if season in (0,3):
            snapshot(name)
    change('Leaf colour',2)
    change('Leaves',0)
    wait(lambda:layers()==(1,0,0),'leaves hidden')
    change('Leaves',1)
    change('Wood',0)
    wait(lambda:layers()==(0,1,1),'wood hidden')
    change('Wood',1)
    change('Time of day',4)
    wait(lambda:abs(read(119)-.48)<.001,'moonlit maple')
    snapshot('night')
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
    print('Maple live settings passed',flush=True)
