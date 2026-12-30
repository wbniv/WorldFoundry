"""Generate a live miniature railway clock using only existing level features."""
import json
import math
import os
import random
import subprocess
import sys
from pathlib import Path

import bpy
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path[:0] = [str(ROOT/'wftools'), str(ROOT/'wflevels/clock_common'), str(HERE)]
import wf_blender
import wf_core
from wf_blender.export_level import _seed_defaults
from clock_mesh import Mesh
from sky_dome import _dome
import joints
import lighting
import model
import sky
import textures

OAS = ROOT/'wfsource/source/oas'
bpy.ops.wm.read_factory_settings(use_empty=True)
wf_blender.register()

COLORS = {
    'grass': (.12,.29,.16), 'rim': (.20,.095,.045), 'rim_gold': (.64,.39,.12),
    'ballast': (.22,.24,.23), 'sleeper': (.31,.19,.10), 'rail': (.75,.68,.49),
    'red': (.66,.10,.085), 'red_trim': (.94,.37,.13), 'teal': (.055,.35,.36),
    'cream': (.90,.82,.59), 'roof': (.19,.18,.18), 'black': (.045,.055,.06),
    'window': (1.0,.73,.25), 'station': (.66,.55,.38), 'station_roof': (.42,.15,.11),
    'tree': (.055,.22,.12), 'tree_light': (.09,.32,.16), 'trunk': (.23,.12,.055),
    'white': (.90,.93,.88), 'express': (.72,.80,.78), 'express_trim': (.13,.42,.62),
}
COLORS.update({'gold':(.85,.57,.22),'goldlight':(1.,.80,.40),'goldshade':(.43,.24,.07),'steel':(.65,.69,.68),'steelshade':(.25,.30,.32),'ivory':(.95,.87,.69),'base':(.12,.08,.06),'ruby':(.8,.12,.17),'bead':(.30,1.,.75),'wood':(.30,.16,.09),'dark':(.08,.06,.04),'backdrop':(.09,.07,.065)})
COLORS['night_glow']=(1.,.78,.32)
materials = {}
for key, rgb in COLORS.items():
    mat = bpy.data.materials.new(key)
    mat.use_nodes = True
    mat.diffuse_color = (*rgb, 1)
    mat.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value = (*rgb, 1)
    # The metal needs to respond to the Time of day light colours. Keep only
    # the tiny night-lamp glow emissive; it is artwork, not a light source.
    mat['wf_prelit'] = key == 'night_glow'
    mat['wf_double_sided'] = True
    materials[key] = mat

# The painted surfaces (textures.py): one material a texture, white so the picture shows as painted. The slots
# in the bands and the gaps in the wheels are holes in the pictures, cut out when drawn.
painted=textures.build(radii=(joints.R_OUTER,joints.R_MIDDLE,joints.R_INNER),top=joints.TOP,arm_length=joints.ARM_LENGTH)
# A second set of the same textures, painted by Codex's image generator: <name>-source.png beside this file, the
# same size and layout as the code's. The holes stay the code's own, so the cut-outs still fit the faces.
def source_pixels(path,width,height):
    image=bpy.data.images.load(str(path))
    assert tuple(image.size)==(width,height),(path.name,tuple(image.size),(width,height))
    data=np.empty(width*height*4,np.float32);image.pixels.foreach_get(data)
    return np.rint(data.reshape(height,width,4)[::-1,:,:3]*255).astype(np.uint8)
# The light is painted into these pictures, and the lamps add their own on top (shader METL, docs/howto/shaders.md): plan
# docs/plans/2026-12-25-tourbillon-runtime-lighting.md, Phase 6.
for key,pixels in painted.items():
    solid=pixels[...,3]==255                # a missing picture stops the build: it used to fall back to the painted one
    pixels[...,:3][solid]=np.maximum(source_pixels(HERE/(key+'-source.png'),pixels.shape[1],pixels.shape[0])[solid],9)
WHEEL_KEYS=('geara','gearb','gearc','geard','balwheel')
# Which way each part is brushed: round its picture's centre, up the picture, round the ring
# it is on (smooth, where the picture's own long side would turn 7.5 degrees at every facet), otherwise along it.
GRAIN={**dict.fromkeys((*WHEEL_KEYS,'dialface','bearcap'),'centre'),'armface':'up',**dict.fromkeys(('bandout','bandmid','bandin'),'ring')}
SHINE={'leather':.2,'dialface':.5}
def save_texture(name,pixels):
    image=bpy.data.images.new(name,width=pixels.shape[1],height=pixels.shape[0],alpha=True)
    image.pixels.foreach_set((pixels[::-1].astype(np.float32)/255).ravel())
    image.filepath_raw=str(HERE/(name+'.tga'));image.file_format='TARGA';image.save()
    return image
for key,pixels in painted.items():
    image=save_texture(key,pixels)
    mat=bpy.data.materials.new(key)
    mat.use_nodes=True
    mat.diffuse_color=(1,1,1,1)
    mat['wf_prelit']=False
    mat['wf_double_sided']=True
    if key in textures.CUTOUT:
        mat['wf_alpha_cutout']=True
    tex=mat.node_tree.nodes.new('ShaderNodeTexImage');tex.image=image
    mat.node_tree.links.new(tex.outputs['Color'],mat.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
    materials[key]=mat

# Which group of parts each mesh belongs to: the Metal sheet's rows, in order. The hands, the seconds bead and the
# night lamps are not metal and stay out of it.
RINGS,WHEELS,BASE,DIAL=range(4)
metals={}
def metal_material(key,group):
    """The ordinary material as METL, one for each group that uses it: plain while its setting says Plain."""
    if (key,group) not in metals:
        mat=materials[key].copy();mat.name=f'{key}.{group}'
        mat['wf_shader']='METL';mat['wf_GRUP']=group;mat['wf_SHIN']=SHINE.get(key,1.)
        metals[key,group]=mat
    return metals[key,group]
def smooth_normals(data,colors,limit=40):
    """One normal a corner for the shaders that light by it: round parts are shaded round, edges stay sharp. A corner
    takes the area-weighted mean of the faces that meet there in the same material within `limit` degrees."""
    at={}
    for poly,key in zip(data.polygons,colors):
        for v in poly.vertices:
            at.setdefault((key,tuple(round(c,5) for c in data.vertices[v].co)),{})[poly.index]=poly.normal*poly.area
    attribute=data.attributes.new('wf_normal','FLOAT_VECTOR','CORNER')
    cosine=math.cos(math.radians(limit))
    for poly,key in zip(data.polygons,colors):
        for loop,v in zip(poly.loop_indices,poly.vertices):
            faces=at[key,tuple(round(c,5) for c in data.vertices[v].co)]
            total=sum((n for n in faces.values() if n.normalized().dot(poly.normal)>=cosine),poly.normal*1e-9)
            attribute.data[loop].vector=total.normalized()
def grain(data,colors,uvs):
    """One direction a corner for Brushed, along the metal's scratches. Parts with no picture have none and shine round."""
    attribute=data.attributes.new('wf_grain','FLOAT_VECTOR','CORNER')
    for poly,key,corners in zip(data.polygons,colors,uvs):
        if key not in painted:
            continue
        points=[data.vertices[v].co for v in poly.vertices]
        way=GRAIN.get(key,'along');along=None
        if corners and way!='ring':     # where the picture's axes and its middle lie on this face
            a,b=points[1]-points[0],points[2]-points[0]
            (u0,v0),(u1,v1),(u2,v2)=corners[:3]
            det=(u1-u0)*(v2-v0)-(u2-u0)*(v1-v0)
            if abs(det)>1e-9:
                across=(a*(v2-v0)-b*(v1-v0))/det;up=(b*(u1-u0)-a*(u2-u0))/det
                along={'centre':points[0]+across*(.5-u0)+up*(.5-v0),'up':poly.normal.cross(across),'along':poly.normal.cross(up)}[way]
        middle=sum(points,points[0]*0)/len(points)
        edge=max((q-p for p,q in zip(points,points[1:]+points[:1])),key=lambda e:e.length)
        for loop,p in zip(poly.loop_indices,points):
            if way=='ring' or (along and way=='centre'):
                centre=along if way=='centre' else p*0
                g=poly.normal.cross(p-centre)
                if g.length<1e-4:
                    g=poly.normal.cross(middle-centre)      # the very middle of a wheel
            else:
                g=along or edge
            attribute.data[loop].vector=(g if g.length>1e-6 else edge).normalized()


def actor(name, cls, mesh=None, pos=(0,0,0), fields=None, bounds=None, group=None):
    data = None
    if mesh is not None:
        data = bpy.data.meshes.new(name)
        data.from_pydata(mesh.vertices, [], mesh.faces)
        keys = list(dict.fromkeys(mesh.colors))
        for key in keys:
            part=WHEELS if key in WHEEL_KEYS else group
            data.materials.append(materials[key] if group is None else metal_material(key,part))
        for poly, key in zip(data.polygons, mesh.colors):
            poly.material_index = keys.index(key)
        data.update()
        if any(key in painted for key in keys):
            uv=data.uv_layers.new(name='UVMap')
            for poly,key,corners in zip(data.polygons,mesh.colors,mesh.uvs):
                if key not in painted:
                    continue
                # One texel in from each side: the textures share an atlas, and a corner at 0 or 1 blends with
                # whatever lies beside it. A face with no corners of its own takes the texture's middle.
                w,h=textures.SIZES[key]
                for n,loop in enumerate(poly.loop_indices):
                    u,v=corners[n] if corners else (.5,.5)
                    uv.data[loop].uv=((1+u*(w-2))/w,1-(1+v*(h-2))/h)
        if group is not None:
            smooth_normals(data,mesh.colors)
            grain(data,mesh.colors,mesh.uvs)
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
        obj['wf_Mesh Name'] = name+'.iff'
        obj['wf_original_mesh_name'] = name+'.iff'
    if bounds or not data:
        obj['wf_original_bbox'] = tuple(bounds or (-.05,-.05,-.05,.05,.05,.05))
        obj['wf_had_authored_bbox'] = True
    return obj


actor('Level','levelobj');actor('Room','room',bounds=(-40,-40,-20,40,40,30))
director=actor('Director','director')
actor('Player','player',pos=(0,15,0))
actor('Camera','camera',pos=(0,-11,6),fields={'Watercolor':'True','Mobility':'Camera','Moves Between Rooms':'True','FoggingStartDistance':900.,'FoggingCompleteDistance':1000.})
actor('LookAt','target',pos=(0,0,3.3))
actor('cs_wide','camshot',pos=(0,-11,6),fields={'Follow':'LookAt','Target':'LookAt','Track Object':'LookAt','Rotation':'Fixed','Position X':'Absolute','Position Y':'Absolute','Position Z':'Absolute','Hither':1.,'Yon':200.,'FOV':50.,'Pan Time In Seconds':0.})
actor('Ambient','light',fields={'lightType':'Ambient','lightRed':1.,'lightGreen':1.,'lightBlue':1.})
actor('Sun','light',fields={'lightType':'Lamp','lightRed':1.,'lightGreen':.9,'lightBlue':.75,'Lamp shadows':'False'})
actor('Background','matte',fields={'Matte Type':'Color','Background Color':0x21180f})
# TOURBILLON_SETTINGS='Rings=GGX,Lighting=Showcase' bakes other defaults, for measuring; do not commit that build.
baked=dict(pair.split('=') for pair in os.environ.get('TOURBILLON_SETTINGS','').split(',') if pair)
settings=actor('TourbillonSettings','tourbillonsettings',fields={'Editor Label':'Triple-axis Tourbillon'})
if 'Maximum surface height' in baked:
    settings['wf_Maximum surface height']=0       # hidden, so not on the object until it is set
for key,value in baked.items():
    assert 'wf_'+key in settings,key
    settings['wf_'+key]=type(settings['wf_'+key])(value)

actor('Pedestal','platform',joints.pedestal(),group=BASE)
actor('NightLamps','platform',joints.night_lamps(),fields={'Visibility Mailbox':780})
# Each ring hangs from the one outside it, by pins in bearings (joints.py).
parts=joints.parts()
moving={}                      # director pose -> the actors that take it
for name,(body,pins) in parts.items():
    pieces=joints.split(joints.merge(name,body,pins))
    moving[name]=[name if n==1 else f'{name}{n}' for n in range(1,len(pieces)+1)]
    for actor_name,piece in zip(moving[name],pieces):
        actor(actor_name,'platform',piece,pos=joints.CENTRE,group=WHEELS if name=='Balance' else RINGS)
pieces=joints.split(joints.movement())
movement_names=['Movement' if n==1 else f'Movement{n}' for n in range(1,len(pieces)+1)]
for actor_name,piece in zip(movement_names,pieces):
    actor(actor_name,'platform',piece,pos=joints.CENTRE,group=WHEELS)
moving['InnerCage']+=movement_names   # the bar and the wheels' axles turn with the inner ring
actor('SecondBead','platform',joints.bead(),pos=joints.bead_position(0))

actor('Dial','platform',joints.dial(),pos=joints.DIAL_POS,group=DIAL)
for name,length,width in (('HourHand',.51,.07),('MinuteHand',.78,.045)):
    actor(name,'platform',joints.hand(name,length,width),pos=(0,-3.10,1.25))

# --- The sky (plan docs/plans/2026-12-24-tourbillon-starry-sky.md): Mesh mattes, after every other actor so no number moves.

def sky_image(name, pixels):
    """pixels: (rows, columns, 3) uint8, top row first."""
    height, width = pixels.shape[:2]
    image = bpy.data.images.new(name, width=width, height=height, alpha=True)
    rgba = np.ones((height, width, 4), dtype=np.float32)
    rgba[..., :3] = pixels[::-1] / 255.0
    image.pixels.foreach_set(rgba.ravel())
    image.filepath_raw = str(HERE/(name.lower() + '.tga'));image.file_format = 'TARGA';image.save()
    return image


def sky_material(name, colour=(1.0, 1.0, 1.0), image=None, fades=True):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat.diffuse_color = (*colour, 1)
    mat['wf_prelit'] = True
    mat['wf_double_sided'] = False
    if fades:
        mat['wf_opacity'] = .999          # authored translucent, so MATERIAL_OPACITY can fade it
    base = mat.node_tree.nodes.get('Principled BSDF').inputs['Base Color']
    base.default_value = (*colour, 1)
    if image:
        tex = mat.node_tree.nodes.new('ShaderNodeTexImage');tex.image = image
        mat.node_tree.links.new(tex.outputs['Color'], base)
    return mat


def matte(name, data, mat, distance, cell):
    data.materials.append(mat)
    obj = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(obj)
    obj['wf_schema_path'] = str(OAS/'matte.oad')
    _seed_defaults(obj, wf_core.load_schema(str(OAS/'matte.oad')))
    for key, value in {'Mobility':'Anchored', 'Mass':0.0, 'Model Type':'Matte', 'Matte Type':'Mesh', 'Distance':distance,
                       'Moves Between Rooms':'True', 'Visibility Mailbox':cell,
                       'Mesh Name':name + '.iff'}.items():
        obj['wf_' + key] = value
    obj['wf_original_mesh_name'] = name + '.iff'
    # A box round the eye: the mesh is drawn there, and the shooting star's own bounds would put it outside the room.
    obj['wf_original_bbox'] = (-distance, -distance, -distance, distance, distance, distance)
    obj['wf_had_authored_bbox'] = True
    return obj


def polygons(name, faces):
    data = bpy.data.meshes.new(name)
    vertices = [v for face in faces for v in face]
    indices, start = [], 0
    for face in faces:
        indices.append(tuple(range(start, start + len(face))));start += len(face)
    data.from_pydata(vertices, [], indices)
    data.update()
    return data


def dome(name, radius, image, column=None):
    data = _dome(name, radius, 0, radius, sky.HORIZON_V, 32, 16)
    if column is not None:               # a plain gradient: every corner in the same column, away from the edges
        for loop in data.uv_layers['UVMap'].data:
            loop.uv.x = column
    return data


matte('SkyNight', dome('SkyNight', sky.R_NIGHT, None), sky_material('SkyNight', image=sky_image('SkyNight', sky.night_texture()), fades=False),
      sky.R_NIGHT, sky.CELLS['night'])
for name, stops, radius, cell in (('SkyDay', sky.DAY_STOPS, sky.R_DAY, 'day'), ('SkyWarm', sky.WARM_STOPS, sky.R_WARM, 'warm')):
    matte(name, dome(name, radius, None, column=.5), sky_material(name, image=sky_image(name, sky.gradient_texture(stops))),
          radius, sky.CELLS[cell])
faint = sky.faint_stars()
for tone, (name, colour) in enumerate(zip(sky.FAINT_NAMES, ((.42, .47, .64), (.74, .78, .90)))):
    matte(name, polygons(name, [sky.square(sky.R_FAINT, star) for star in faint if star['tone'] == tone]),
          sky_material(name, colour), sky.R_FAINT, sky.CELLS['stars'])
bright = sky.bright_stars()
for group, name in enumerate(sky.GROUP_NAMES):
    matte(name, polygons(name, [face for star in bright if star['group'] == group for face in sky.diamond(sky.R_TWINKLE, star)]),
          sky_material(name, sky.group_colour(group)), sky.R_TWINKLE, sky.CELLS['stars'])
matte('ShootingStar', polygons('ShootingStar', sky.streak()), sky_material('ShootingStar', (1.0, .97, .90)),
      sky.R_SHOOT, sky.CELLS['shoot'])

# The other two lamps of the Lighting sheet's scenes (lighting.py), black until one lights them. After the sky, for the same reason.
for name in lighting.LAMPS[1:]:
    actor(name,'light',fields={'lightType':'Lamp','lightRed':0.,'lightGreen':0.,'lightBlue':0.,'Lamp shadows':'False'})
# What each ring blocks for Ring shadows: a plain washer, so the slots in its picture let nothing through.
for name,(r,plane) in {'OuterCage':(joints.R_OUTER,'xz'),'MiddleCage':(joints.R_MIDDLE,'xz'),'InnerCage':(joints.R_INNER,'xy')}.items():
    washer=actor(name+'Shade','light',fields={'lightType':'Blocker','Light parent':name,'Blocker shape':'Ring','Blocker radius':r+joints.HALF,
                                              'Blocker inner radius':r-joints.HALF,'Blocker length':2*joints.THICK})
    washer.rotation_euler[0]=math.pi/2 if plane=='xz' else 0        # it faces along its own Z
# The six small wheels that rock against the one on the balance. Last, so that no older actor's number moves.
for n,name in enumerate(joints.GEARS):
    actor(name,'platform',joints.gear(n),pos=joints.gear_position(0,n),group=WHEELS)
    moving[name]=[name]

bpy.context.view_layer.update();objects=[o for o in bpy.context.scene.objects if o.get('wf_schema_path')]
idx={o.name:i+1 for i,o in enumerate(objects)}
# The clock goes on behind its open form, which stands among the rings (tourbillonsettings.oas, Form).
settings['wf_Form keeps running']=1;settings['wf_Form depth actor']=idx['OuterCage']
catalog=json.loads(subprocess.check_output([str(ROOT/'wftools/wf_attr_edit/target/release/catalog'),str(OAS/'tourbillonsettings.oad')],text=True))
fields={f['key']:f for f in catalog['fields']};drift=fields['Camera drift']['index'];tod=fields['Time of day']['index']
lines=[r'\ Triple-axis tourbillon: cage periods are 60 120 and 180 seconds.',
       ': tb-time INDEXOF_WALL_MINUTE read-mailbox 6 mod 60 * INDEXOF_WALL_SECOND read-mailbox + ;',
       ': tb-hour INDEXOF_WALL_HOUR read-mailbox 12 / INDEXOF_WALL_MINUTE read-mailbox 720 / + INDEXOF_WALL_SECOND read-mailbox 43200 / + ;',
       ': tb-minute INDEXOF_WALL_MINUTE read-mailbox 60 / INDEXOF_WALL_SECOND read-mailbox 3600 / + ;',
       f': tb-tod {idx["TourbillonSettings"]} {tod} property@ if else drop 0 then ;',
       ': tb-vsod INDEXOF_WALL_HOUR read-mailbox 3600 * INDEXOF_WALL_MINUTE read-mailbox 60 * + INDEXOF_WALL_SECOND read-mailbox + ;',
       ': tb-clamp 0 max 1 min ;',
       ': tb-vday tb-tod dup 0 = if drop tb-vsod 19800 - 3600 / tb-clamp 1 tb-vsod 63000 - 3600 / tb-clamp - * else dup 2 = if drop 1 else 4 = if 0 else .5 then then then ;',
       ': tb-vwarm tb-vday dup 1 swap - * 4 * ;',
       ': tb-lamps tb-tod 0 = if INDEXOF_WALL_HOUR read-mailbox dup 6 < swap 18 >= | else tb-tod 4 = then ;',
       *lighting.words(idx,idx['TourbillonSettings'],fields)]
def spline_words(component):
    def polynomial(segment):
        a,b,c,d=model.spline_coefficients(segment,component)
        local=f'{segment} - ' if segment else ''
        return f'{local}dup dup {a:.7f} * {b:.7f} + * {c:.7f} + * {d:.7f} +'
    branches=' '.join(f'dup {i+1} < if {polynomial(i)} else' for i in range(5))
    # tb-csN ( second -- value ) is also how the sky finds the camera's heading when a shooting star starts.
    return (f': tb-cs{component} 10 / {branches} {polynomial(5)} '+'then '*5+';',
            f': tb-c{component} INDEXOF_WALL_SECOND read-mailbox tb-cs{component} ;')
for i in range(6):
    lines.extend(spline_words(i))
sky_fields={key:fields[key]['index'] for key in ('Sky','Twinkle','Shooting stars')}
lines.extend(sky.forth(idx, idx['TourbillonSettings'], sky_fields, drift))
# The rings' rotations. The engine builds an actor's matrix as Rz(c).Ry(b).Rx(a), and a ring hung inside
# another needs the product down the chain, so the director turns that product back into a, b and c
# (joints.pose and joints.euler are the same maths in Python). Revolutions throughout.
SCRATCH=4020   # cos and sin of the outer, middle and inner turns, then of the swing of the balance, or of the small wheel in hand
for n,word in enumerate(('co1','si1','co2','si2','co3','si3','cof','sif')):
    lines.append(f': tb-{word} {SCRATCH+n} read-mailbox ;')
def keep(n):   # ( sin cos -- ) into the pair of scratch mailboxes n
    return f' {SCRATCH+2*n} write-mailbox {SCRATCH+2*n+1} write-mailbox'
lines += [': tb-trig',
          f' tb-time 60 / sincos-rev{keep(0)}',
          f' tb-time 120 / sincos-rev{keep(1)}',
          f' tb-time 180 / sincos-rev{keep(2)}',
          ' ;',
          f': tb-swing INDEXOF_WALL_SECOND read-mailbox 2 / sin-rev {joints.SWING} * * sincos-rev{keep(3)} ;',   # ( turns for one of the balance's -- )
          ': tb-v tb-si1 tb-co2 * tb-co3 * tb-co1 tb-si3 * + ;',
          ': tb-w tb-co1 tb-co3 * tb-si1 tb-co2 * tb-si3 * - ;',
          ': tb-u tb-co1 tb-co2 * tb-si3 * tb-si1 tb-co3 * + ;',
          ': tb-p tb-co1 tb-co2 * tb-co3 * tb-si1 tb-si3 * - ;',
          ': tb-mid-a tb-si1 tb-co2 * tb-co1 atan2-rev ;',
          ': tb-nest-b tb-si1 tb-si2 * negate asin-rev ;',
          ': tb-nest-c tb-co1 tb-si2 * tb-co2 atan2-rev ;',
          ': tb-inner-a tb-v tb-w atan2-rev ;',
          ': tb-bal-a tb-v tb-sif tb-si1 * tb-si2 * tb-cof tb-w * + atan2-rev ;',
          ': tb-bal-b tb-sif tb-w * tb-cof tb-si1 * tb-si2 * - asin-rev ;',
          ': tb-bal-c tb-cof tb-co1 * tb-si2 * tb-sif tb-u * + tb-cof tb-co2 * tb-sif tb-si2 * tb-si3 * - atan2-rev ;']
def turn(actor_name, a, b, c):
    return [f' {value} INDEXOF_ROTATION_{axis} {idx[actor_name]} write-actor-mailbox' for value,axis in ((a,'A'),(b,'B'),(c,'C'))]
lines += [': tb-tick',
          ' tb-lamps 780 write-mailbox',
          ' tb-trig',
          f' tb-time 60 / INDEXOF_ROTATION_A {idx["OuterCage"]} write-actor-mailbox']
for name in moving['MiddleCage']:
    lines += turn(name,'tb-mid-a','tb-nest-b','tb-nest-c')
for name in moving['InnerCage']:
    lines += turn(name,'tb-inner-a','tb-nest-b','tb-nest-c')
lines.append(' 1 tb-swing')
for name in moving['Balance']:
    lines += turn(name,'tb-bal-a','tb-bal-b','tb-bal-c')
# The small wheels: each turns as the balance does, by its own teeth, and its middle rides on the inner ring.
for key in dict.fromkeys(joints.AROUND):
    lines.append(f' {joints.RATIO[key]:.7f} tb-swing')
    for n,name in enumerate(joints.GEARS):
        if joints.AROUND[n]==key:
            lines += turn(name,'tb-bal-a','tb-bal-b','tb-bal-c')
for n,name in enumerate(joints.GEARS):
    x,y,z=(f'{v:.7f}' for v in joints.gear_offset(n))
    lines += [f' tb-co2 {x} * tb-si2 tb-co3 * {y} * - tb-si2 tb-si3 * {z} * + {joints.CENTRE[0]} + INDEXOF_X_POS {idx[name]} write-actor-mailbox',
              f' tb-co1 tb-si2 * {x} * tb-p {y} * + tb-u {z} * - {joints.CENTRE[1]} + INDEXOF_Y_POS {idx[name]} write-actor-mailbox',
              f' tb-si1 tb-si2 * {x} * tb-v {y} * + tb-w {z} * + {joints.CENTRE[2]} + INDEXOF_Z_POS {idx[name]} write-actor-mailbox']
lines += [f' tb-si1 {-joints.R_OUTER} * INDEXOF_Y_POS {idx["SecondBead"]} write-actor-mailbox',
          f' tb-co1 {joints.R_OUTER} * {joints.CENTRE[2]} + INDEXOF_Z_POS {idx["SecondBead"]} write-actor-mailbox',
          f' tb-hour INDEXOF_ROTATION_B {idx["HourHand"]} write-actor-mailbox',
          f' tb-minute INDEXOF_ROTATION_B {idx["MinuteHand"]} write-actor-mailbox']
for name in (*(n for names in moving.values() for n in names),'SecondBead','HourHand','MinuteHand'):
    lines.append(f' 0 0 {idx[name]} fish-deform')
lines.append(f' {idx["TourbillonSettings"]} {drift} property@ if 0 <> else drop 0 then if')
axes=('INDEXOF_X_POS','INDEXOF_Y_POS','INDEXOF_Z_POS')
for i in range(6):
    target='cs_wide' if i<3 else 'LookAt'
    lines.append(f' {model.CAMERA_STILL[i]:.7f} {axes[i%3]} {idx[target]} write-actor-mailbox')
lines.append(' else')
for i in range(6):
    target='cs_wide' if i<3 else 'LookAt'
    lines.append(f' tb-c{i} {axes[i%3]} {idx[target]} write-actor-mailbox')
lines += [' then',' tb-visual-lights',' sk-tick',';','tb-tick']
director['wf_Script']='\n'.join(lines)
(HERE/'actor-map.json').write_text(json.dumps({'indices':idx},indent=2)+'\n')
bpy.ops.wm.save_as_mainfile(filepath=str(HERE/'triple_axis_tourbillon.blend'))
bpy.ops.wf.export_level(filepath=str(HERE/'triple_axis_tourbillon.lev'))

