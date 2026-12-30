import importlib.util
import json
import math
import sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]

spec=importlib.util.spec_from_file_location('tourbillon',Path(__file__).resolve().parents[1]/'wflevels/triple_axis_tourbillon/model.py')
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)


def test_dial_at_noon_and_ten_eight():
    assert m.phases(12,0,0)==dict(hour=0,minute=0,outer=0,middle=0,inner=0)
    p=m.phases(10,8,22)
    assert math.isclose(p['hour'],(10+8/60+22/3600)/12)
    assert math.isclose(p['minute'],(8+22/60)/60)


def test_cages_align_every_six_minutes_and_wrap_smoothly():
    for minute in (0,6,12,30,54):
        p=m.phases(0,minute,0)
        assert all(p[k]==0 for k in ('outer','middle','inner'))
    a=m.phases(0,5,59.999);b=m.phases(0,6,0)
    for key in ('outer','middle','inner'):
        assert abs((a[key]-b[key]+.5)%1-.5)<.0001


def test_camera_spline_is_closed_and_smooth():
    assert math.dist(m.camera_pose(0),m.camera_pose(60))<1e-9
    for t in range(0,60,10):
        a,b,c=(m.camera_pose(t-.001),m.camera_pose(t),m.camera_pose(t+.001))
        assert all(abs((y-x)-(z-y))<.00001 for x,y,z in zip(a,b,c))


def _level(name):
    return json.loads((ROOT/'wflevels/triple_axis_tourbillon'/name).read_text())


def _lighting():
    spec=importlib.util.spec_from_file_location('tourbillon_lighting',ROOT/'wflevels/triple_axis_tourbillon/lighting.py')
    sys.path[:0]=[str(ROOT/'wflevels'/d) for d in ('triple_axis_tourbillon','clock_common')]
    lighting=importlib.util.module_from_spec(spec);spec.loader.exec_module(lighting)
    return lighting


def test_lighting_and_form_rows_and_their_defaults():
    # docs/plans/2026-12-25-tourbillon-runtime-lighting.md, Phases 3 and 6: one lamp, over the painted pictures.
    rows=[s for s in _level('settings-capabilities.json')['objects'][0]['settings'] if s.get('group') in ('Lighting','Form')]
    assert {s['key']:(s['value'],s.get('minimum'),s.get('maximum')) for s in rows if s['type']=='integer'}=={
        'Turn':('0','-180','180'),'Raise':('0','-90','90'),'Brightness':('100','0','200'),'Night lamps':('45','0','100'),'Warmth':('0','-100','100'),
        'Room light':('100','0','100'),'Lamp distance':('100','0','100'),'Spread':('100','10','100'),'Form depth':('50','0','100'),'Form opacity':('70','0','100')}
    choices={s['key']:[o['label'] for o in s['options']] for s in rows if s['type']=='choice'}
    assert choices=={'Lighting':['As painted',*_lighting().SCENES],'Movement':['Still','Slow circle','Swing','Minute hand','Follow the day'],
                     'Lamp shape':['Point','Strip']}
    assert {s['key']:s['value'] for s in rows if s['type']=='choice'}=={'Lighting':'1','Movement':'0','Lamp shape':'0'}
    assert [s['key'] for s in rows if s['group']=='Lighting']==list(_lighting().ROWS)
    # Help wraps at 84 letters and only two lines fit; a longer one runs into the buttons' line.
    assert all(len(s['help'])<=88 for s in rows)


def test_lamps():
    lighting=_lighting();indices=_level('actor-map.json')['indices']
    # A room takes three directional lights. The two spare ones, the rings' shades, then the wheels that rock come after every older actor.
    assert len(lighting.LAMPS)==3
    assert [indices[n] for n in (*lighting.LAMPS[1:],'OuterCageShade','MiddleCageShade','InnerCageShade',*(f'Gear{n}' for n in range(1,7)))]==list(range(len(indices)-10,len(indices)+1))
    for room,lamps in lighting.SCENES.values():
        assert 0<room<.5 and 1<=len(lamps)<=3
        # Room for a highlight: with the room light on top, the strongest lamp still leaves something under 1.
        assert all(room+power<=1.0001 for _,_,_,power in lamps)
    # The director's scratch stays clear of the sky's and the rings'.
    cells={*lighting.CELLS.values(),*range(lighting.LAMP_CELLS,lighting.LAMP_CELLS+15)}
    assert len(cells)==len(lighting.CELLS)+15 and min(cells)>=4030 and max(cells)<=4099
