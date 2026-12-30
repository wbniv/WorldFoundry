"""Generate the standalone Wind Orchard clock."""
import json
import math
import random
import subprocess
import sys
from pathlib import Path

import bpy

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path[:0] = [str(ROOT/'wftools'), str(ROOT/'wflevels/clock_common'), str(HERE)]
import wf_blender
import wf_core
from wf_blender.export_level import _seed_defaults
from clock_mesh import Mesh
import time_of_day as tod

OAS = ROOT/'wfsource/source/oas'
bpy.ops.wm.read_factory_settings(use_empty=True)
wf_blender.register()


COLORS = {
    'meadow': (.055,.26,.23), 'sage': (.08,.34,.27), 'pine': (.028,.13,.15),
    'brass': (.80,.46,.13), 'light': (1,.83,.45), 'ivory': (1,.94,.75),
    'ink': (.025,.065,.115), 'ember': (1,.19,.12), 'paper': (1,1,1),
    'path': (.74,.53,.31), 'shade': (.055,.22,.20),
    'haze': (.34,.58,.55), 'distant': (.18,.42,.40), 'ridge': (.10,.32,.29),
    'night': (.025,.05,.16), 'sun': (1,.91,.65), 'moon': (.88,.93,1.0),
    'star': (.65,.86,1), 'petal': (1,.72,.31), 'stone': (.32,.20,.13),
}
materials = {}
for key, rgb in COLORS.items():
    mat = bpy.data.materials.new(key)
    mat.use_nodes = True
    mat.diffuse_color = (*rgb, 1)
    mat.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value = (*rgb, 1)
    mat['wf_prelit'] = key in ('light', 'ivory', 'ember', 'paper', 'night', 'sun', 'moon', 'star')
    mat['wf_double_sided'] = True
    materials[key] = mat

materials["paper"]["wf_baked_vertex_color"] = True

def actor(name, cls, mesh=None, pos=(0,0,0), fields=None, bounds=None):
    data = None
    if isinstance(mesh, bpy.types.Mesh):
        data = mesh
    elif mesh is not None:
        data = bpy.data.meshes.new(name)
        data.from_pydata(mesh.vertices, [], mesh.faces)
        keys = list(dict.fromkeys(mesh.colors))
        for key in keys:
            data.materials.append(materials[key])
        for poly, key in zip(data.polygons, mesh.colors):
            poly.material_index = keys.index(key)
        data.update()
    obj = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = pos
    schema = OAS/(cls+'.oad')
    obj['wf_schema_path'] = str(schema)
    _seed_defaults(obj, wf_core.load_schema(str(schema)))
    values = {'Mobility':'Anchored', 'Mass':0.0, 'Model Type':'Mesh' if data else 'None',
              'Visibility Mailbox':1 if data else 0, 'Script':'', 'Script Controls Input':'False',
              'Moves Between Rooms':'False', 'Number Of Local Mailboxes':0}
    values.update(fields or {})
    for key, value in values.items():
        obj['wf_'+key] = value
    if data:
        obj['wf_Mesh Name'] = ''  # automatic mesh naming and content reuse
        if data.color_attributes:
            obj['wf_baked_vertex_color'] = 'shade'
    if bounds or not data:
        obj['wf_original_bbox'] = tuple(bounds or (-.05,-.05,-.05,.05,.05,.05))
        obj['wf_had_authored_bbox'] = True
    return obj


actor('Level','levelobj');actor('Room','room',bounds=(-50,-50,-25,50,50,40))
director=actor('Director','director')
actor('Player','player',pos=(0,15,0))
actor('Camera','camera',pos=(0,-13,6.8),fields={'Mobility':'Camera','Moves Between Rooms':'True','FoggingStartDistance':900.,'FoggingCompleteDistance':1000.})
actor('LookAt','target',pos=(0,0,2.45))
actor('cs_wide','camshot',pos=(0,-13,6.8),fields={'Follow':'LookAt','Target':'LookAt','Track Object':'LookAt','Rotation':'Fixed','Position X':'Absolute','Position Y':'Absolute','Position Z':'Absolute','Hither':1.,'Yon':200.,'FOV':50.,'Pan Time In Seconds':0.})
actor('Ambient','light',fields={'lightType':'Ambient','lightRed':1.,'lightGreen':1.,'lightBlue':1.})
actor('Sun','light',fields={'lightType':'Directional','lightRed':0.,'lightGreen':0.,'lightBlue':0.})
actor('Background','matte',fields={'Matte Type':'Color','Background Color':0x8acadb})
actor('WindOrchardSettings','windorchardsettings',fields={'Editor Label':'Wind Orchard'})

def rotor():
    """Folded paper vanes with a raised diagonal ridge and a closed back."""
    m = Mesh('paper')
    shades = []
    for k, color in enumerate(((1,.28,.19), (1,.74,.17), (.15,.81,.91), (.98,.90,.69))):
        def point(x, y, z):
            for _ in range(k):
                x, z = z, -x
            return x, y, z

        a, b, c, d = (point(*p) for p in ((0,0,.015),(.255,0,.37),(-.14,0,.414),(-.12,0,.18)))
        ridge = point(.058,-.105,.235)
        for face, gain in (([a,b,ridge],.73),([b,c,ridge],1),([c,d,ridge],.52),
                           ([d,a,ridge],.9),([d,c,b,a],.62)):
            m.face(face,'paper')
            shades.append(tuple(ch*gain for ch in color))
    m.cylinder_y(0,0,.063,-.09,.065,'paper',8)
    data = bpy.data.meshes.new('Rotor')
    data.from_pydata(m.vertices, [], m.faces)
    data.materials.append(materials['paper'])
    layer = data.color_attributes.new(name='shade', type='BYTE_COLOR', domain='CORNER')
    for poly in data.polygons:
        rgb = shades[poly.index] if poly.index < len(shades) else (1,.72,.25)
        for loop in poly.loop_indices:
            layer.data[loop].color_srgb = (*rgb,1)
    data.update()
    return data


def post(m, x=0, y=0, z=0):
    m.column_z(x,y+.09,z-.14,z+1.12,.035,'brass',6)


# Beyond the last posts, layered ridges cover the far edge of the field.
sky = Mesh('night')
# The camera turns with its glide: at 16:9 it sees out to |x| = 91 at this depth (tests/test_wind_orchard_night.py).
sky.quad_y(-104, -15, 104, 39, 34, 'night')
stars = random.Random(312)
for _ in range(225):
    x, z = stars.uniform(-48,48), stars.uniform(0,29)
    sky.disc_y(x,z,stars.uniform(.03,.09),33,'star',5)
sky.disc_y(12,8,2.1,31,'moon',48)
sky.disc_y(12.8,8.55,1.95,30.9,'night',48)
# Stars for the sides the glide turns to, from their own generator: `stars` goes on to place the buttercups.
outer = random.Random(313)
for _ in range(200):
    x, z = outer.choice((-1,1))*outer.uniform(48,92), outer.uniform(0,29)
    sky.disc_y(x,z,outer.uniform(.03,.09),33,'star',5)
actor('Moonlight','platform',sky,fields={'Visibility Mailbox':850})
day = Mesh('day')
day.disc_y(12,8,2.1,31,'sun',64)
actor('Sunrise','platform',day,fields={'Visibility Mailbox':851})
ridges = Mesh('ridges')
# As wide as the glide sees at their depth: a strip that stops short ends in a straight edge against the sky.
for k,key in enumerate(('haze','distant','ridge')):
    y = 29-3*k
    def skyline(x):
        return 5.5-1.5*k + 1.65*math.sin(.22*x+2*k) + .85*math.sin(.38*x+k)
    for x in range(-92,92):
        ridges.face([(x,y,-12),(x+1,y,-12),(x+1,y,skyline(x+1)),(x,y,skyline(x))],key)
actor('Foothills','platform',ridges)


def height(x, y):
    return .34*math.sin(.47*x+.24*y) + .24*math.sin(.63*y) + .095*y


ground = Mesh('hills')
for i in range(-32,32):
    for j in range(-10,17):
        x, y = i*1.3, j*1.3
        key = 'path' if i in (-1,0) else ('meadow','sage','shade','meadow')[i//3%4]
        def ground_point(u,v):
            offset = .55*math.sin(.59*v)*max(0,1-abs(u)*.20)
            return u+offset,v,height(u+offset,v)
        ground.face([ground_point(u,v) for u,v in ((x,y),(x+1.3,y),(x+1.3,y+1.3),(x,y+1.3))], key)
actor('Hills','platform',ground)
foot = Mesh('plinth')
foot.column_z(0,0,-.45,.18,1.88,'stone',48)
foot.column_z(0,0,.18,.26,1.72,'brass',48)
foot.column_z(0,0,.26,.54,1.53,'ink',48)
foot.column_z(0,0,.54,.63,1.56,'brass',48)
foot.column_z(0,0,.63,.96,1.19,'pine',48)
actor('Plinth','platform',foot)
flowers = Mesh('flowers')
for side in (-1,1):
    for j in range(65):
        y = -10 + j*.134
        x = side*stars.uniform(1.46,1.84)+.4*math.sin(.59*y)
        z = height(x,y)
        flowers.disc_y(x,z+.14,stars.uniform(.035,.083),y,'petal' if j%3 else 'ivory',6)
actor('Buttercups','platform',flowers)
dial = Mesh('dial')
dial.cylinder_y(0,0,2.44,-.11,.33,'brass',96)
dial.cylinder_y(0,0,2.33,-.14,-.10,'ink',96)
dial.cylinder_y(0,0,2.02,-.16,-.13,'brass',96)
dial.cylinder_y(0,0,1.99,-.18,-.15,'pine',96)
for i in range(60):
    a = math.tau*i/60
    unit = math.sin(a),math.cos(a)
    def radial(r):
        return tuple(v*r for v in unit)
    if i%5:
        dial.beam(radial(2.12),radial(2.24),.035,-.19,-.15,'ivory')
    else:
        dial.beam(radial(1.80),radial(2.27),.13,-.24,-.19,'brass')
        dial.beam(radial(1.85),radial(2.25),.073,-.26,-.23,'light')
dial.cylinder_y(0,0,.16,-.54,-.46,'light',24)
center = (0,0,2.85)
actor('Dial','platform',dial,center)
spark = Mesh('marker')
spark.disc_y(0,0,.082,-.28,'ivory',12)
for k in range(12):
    a = math.tau*k/12
    actor('Marker'+str(k),'platform',spark,(2.17*math.sin(a),0,center[2]+2.17*math.cos(a)),
          {'Visibility Mailbox':860+k})
for name, length, width, y, color in (('Hour',1.32,.16,-.32,'light'),
                                      ('Minute',1.84,.10,-.39,'ivory'),
                                      ('Second',2.13,.038,-.46,'ember')):
    hand = Mesh(name)
    hand.beam((0,-.35),(0,length),width,y,y+.045,color)
    actor(name,'platform',hand,center)

# Prefixes keep exactly the same coordinates when the count changes.
rng = random.Random(729)
sites = [(i,j) for i in range(-15,16) for j in range(-9,16)
         if abs(i)>=2 and (abs(i)>=4 or j>=2)]
rng.shuffle(sites)
blade = rotor()
stem = Mesh('post')
post(stem)
cells = {}
phases = []
for n,(i,j) in enumerate(sites[:512]):
    x,y = 1.14*i+rng.uniform(-.08,.08), 1.14*j+rng.uniform(-.08,.08)
    z = height(x,y)
    group = sum(n >= threshold for threshold in (64,128,256))
    cell = cells.setdefault((group,i//6,j//6), Mesh('cell'))
    post(cell,x,y,z)
    actor('Post'+str(n),'platform',stem,(x,y,z),{'Visibility Mailbox':810+group})
    actor('Wheel'+str(n),'platform',blade,(x,y,z+1.10),{'Visibility Mailbox':800+group})
    phases.append((math.atan2(x,y)/math.tau, .043*x+.029*y))
for n, ((group,_,_),cell) in enumerate(cells.items()):
    actor('Cell'+str(n),'platform',cell,fields={'Visibility Mailbox':820+group})

bpy.context.view_layer.update()
idx = {o.name:i+1 for i,o in enumerate(bpy.context.scene.objects) if o.get('wf_schema_path')}
catalog = json.loads(subprocess.check_output([str(ROOT/'wftools/wf_attr_edit/target/release/catalog'),
                                             str(OAS/'windorchardsettings.oad')],text=True))
fields = {f['key']:f['index'] for f in catalog['fields']}
owner = idx['WindOrchardSettings']
lines = tod.choice_word('wo',owner,fields[tod.FIELD]) + tod.dark_word('wo')
lines += tod.light_words('wo',{idx['Ambient']:tod.AMBIENT,idx['Sun']:tod.SUN})
for key, word in [('Camera motion','still'),('Pinwheels','count'),('Wind','wind'),('Posts','cells')]:
    lines.append(f': wo-{word} {owner} {fields[key]} property@ if else drop 0 then ;')
lines += [
    ': wo-sec INDEXOF_WALL_SECOND read-mailbox 60 / ;',
    ': wo-minute INDEXOF_WALL_MINUTE read-mailbox wo-sec + 60 / ;',
    ': wo-hour INDEXOF_WALL_HOUR read-mailbox 12 mod wo-minute + 12 / ;',
    ': wo-roll INDEXOF_ROTATION_B swap write-actor-mailbox ;',
    # Angle follows the minute sector. A phase offset along the slope adds a moving front.
    ': wo-turn 841 read-mailbox + sin-rev 842 read-mailbox * over 843 read-mailbox - .25 + sin-rev 1 + .5 * * + 840 read-mailbox + swap wo-roll ;',
]
for first in range(0,len(phases),32):
    lines.append(f': wo-row{first}')
    for n in range(first,first+32):
        sector,wave = phases[n]
        lines.append(f' {idx["Wheel"+str(n)]} {sector:.5f} {wave:.5f} wo-turn')
    lines.append(';')
# Local's night by the clock is lit like Time of day: Night, as its sky already shows.
lines.append(': wo-shade wo-tod 0 = wo-dark & if wo-look-4 else wo-lights then ;')
lines += [': wo-tick wo-shade wo-dark dup 850 write-mailbox 0 = 851 write-mailbox',
          f' wo-hour {idx["Hour"]} wo-roll wo-minute {idx["Minute"]} wo-roll wo-sec {idx["Second"]} wo-roll',
          ' wo-wind if wo-sec 9 * else 0 then 840 write-mailbox',
          ' wo-sec 3 * wo-minute + 841 write-mailbox',
          ' wo-wind 2 = if .15 else 0 then 842 write-mailbox wo-minute 843 write-mailbox']
# At the hour, a pair of lights fans out from twelve and returns in six seconds.
for k in range(12):
    delay = min(k,12-k)*.35
    lines.append(f' INDEXOF_WALL_MINUTE read-mailbox 0 = if INDEXOF_WALL_SECOND read-mailbox dup {delay:.2f} >= swap {6-delay:.2f} < & else 0 then {860+k} write-mailbox')
for g in range(4):
    lines += [f' wo-count {g} < 0 = dup {800+g} write-mailbox if',
              f' wo-cells dup {820+g} write-mailbox 0 = {810+g} write-mailbox']
    lines += [f' wo-row{n}' for n in range((0,64,128,256)[g],(64,128,256,512)[g],32)]
    lines.append(f' else 0 {810+g} write-mailbox 0 {820+g} write-mailbox then')
for axis,expr in zip('XYZ',('sin-rev 4 *','0.25 + sin-rev 2 * -13 +','0.25 + sin-rev 2.8 * 6.8 +')):
    lines.append(f' wo-still if {dict(X=0,Y=-13,Z=6.8)[axis]} else wo-sec {expr} then INDEXOF_{axis}_POS {idx["cs_wide"]} write-actor-mailbox')
lines += [';', 'wo-tick']
director['wf_Script'] = '\n'.join(lines)
(HERE/'actor-map.json').write_text(json.dumps({'indices':idx},indent=2)+'\n')
bpy.ops.wm.save_as_mainfile(filepath=str(HERE/'wind_orchard.blend'))
assert 'FINISHED' in bpy.ops.wf.export_level(filepath=str(HERE/'wind_orchard.lev'))
