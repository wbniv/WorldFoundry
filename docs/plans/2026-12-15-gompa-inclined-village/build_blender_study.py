"""Blender greybox for the proposed inhabited ridge; metres, Z up."""
import bpy, math
from mathutils import Vector
from pathlib import Path
bpy.ops.wm.read_factory_settings(use_empty=True)
OUT=Path(__file__).resolve().parent
P=[(-45,-24),(-32,-26),(-15,-25),(-4,-22),(-8,-17),(-22,-17),(-37,-18),(-43,-14),(-38,-10),(-25,-11),(-13,-10),(-9,-6),(-14,-3),(-22,-4),(-24,1),(-19,4),(-12,5),(-6,5),(-.3,5)]
lens=[math.dist(a,b) for a,b in zip(P,P[1:])]; total=sum(lens); cumulative=[0]
for n in lens:cumulative.append(cumulative[-1]+n)
def mat(name,color):
 m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);return m
rock=mat('Rock',(.29,.31,.29)); path=mat('Walkable stone',(.68,.59,.43)); house=mat('House whitewash',(.84,.81,.71)); roof=mat('Roof red',(.43,.16,.11)); wheel=mat('Prayer wheels',(.68,.32,.14)); hall=mat('Monastery',(.79,.74,.61))
def cube(name,loc,scale,material):
 bpy.ops.mesh.primitive_cube_add(size=1, location=loc);o=bpy.context.object;o.name=name;o.dimensions=scale;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(material);return o
def segment(i):
 a,b=P[i],P[i+1];z0=.5+17.5*cumulative[i]/total;z1=.5+17.5*cumulative[i+1]/total
 dx,dy=b[0]-a[0],b[1]-a[1];l=lens[i];nx,ny=-dy/l,dx/l;w=1.4
 v=[(a[0]+nx*w,a[1]+ny*w,z0),(a[0]-nx*w,a[1]-ny*w,z0),(b[0]-nx*w,b[1]-ny*w,z1),(b[0]+nx*w,b[1]+ny*w,z1)]
 v += [(x,y,-3) for x,y,z in v];faces=[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)]
 mesh=bpy.data.meshes.new('ridge mesh');mesh.from_pydata(v,[],faces);mesh.materials.append(path);o=bpy.data.objects.new(f'Ramp {i+1:02}',mesh);bpy.context.collection.objects.link(o)
 # Wide junctions provide a first visual allowance, not a swept-volume proof.
 cube(f'Bend landing {i+1:02}',(a[0],a[1],z0-.18),(4.5,4.5,.36),path)
for i in range(len(lens)):segment(i)
cube('Monastery cliff',(11,10,-.5),(22.6,21.2,37),rock)
cube('Courtyard',(9.6,5.3,18),(19.8,11.4,.4),path)
cube('Hall',(7.35,15,20.5),(15.3,8,5),hall)
cube('Clock tower',(7,14.2,26),(8.8,6,6),hall)
cube('Tower roof',(7,14.2,29.2),(10,7,.5),roof)
# Portal is roofed, open ended, aligned with the west courtyard face.
cube('Entry roof',(-1.8,5,21),(3,3.8,.35),roof)
for y in (3.2,6.8):cube('Entry side',(-1.8,y,19.5),(3,.25,3),hall)
for k in range(24):
 s=total*(k+.5)/24;i=next(i for i in range(len(lens)) if cumulative[i+1]>=s);u=(s-cumulative[i])/lens[i];a,b=P[i],P[i+1];dx,dy=b[0]-a[0],b[1]-a[1];nx,ny=-dy/lens[i],dx/lens[i];side=1 if k%2==0 else -1;x=a[0]+u*dx+side*nx*3.6;y=a[1]+u*dy+side*ny*3.6;z=.5+17.5*s/total
 o=cube(f'House {k+1:02}',(x,y,z+1.4),(3.2,2.8,2.8),house);o.rotation_euler[2]=math.atan2(dy,dx)
 o=cube(f'House roof {k+1:02}',(x,y,z+2.9),(3.5,3.1,.3),roof);o.rotation_euler[2]=math.atan2(dy,dx)
for i in (0,2,4,6,8,10,12,14,16):
 a,b=P[i],P[i+1];dx,dy=b[0]-a[0],b[1]-a[1];nx,ny=-dy/lens[i],dx/lens[i]
 for j in range(3):
  u=.35+j*.055;s=cumulative[i]+u*lens[i];x=a[0]+u*dx+nx*1.75;y=a[1]+u*dy+ny*1.75;z=.5+17.5*s/total
  bpy.ops.mesh.primitive_cylinder_add(vertices=12,radius=.2,depth=.7,location=(x,y,z+.85));bpy.context.object.name='Prayer wheel';bpy.context.object.data.materials.append(wheel)
# Reference yak proxy: nominal dimensions from the level.
cube('Yak clearance proxy 2.3 x 1.0 x 1.6 m',(-8.5,-20,5),(2.3,1,1.6),roof)
world=bpy.data.worlds.new('World');bpy.context.scene.world=world;world.color=(.19,.19,.19)
bpy.ops.object.light_add(type='AREA',location=(-15,-30,60));bpy.context.object.data.energy=6000;bpy.context.object.data.shape='DISK';bpy.context.object.data.size=50
bpy.ops.object.camera_add(location=(-60,-85,62));cam=bpy.context.object;cam.rotation_euler=(Vector((-10,-3,9))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=90;bpy.context.scene.camera=cam
sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=16;sc.render.resolution_x=1400;sc.render.resolution_y=900;sc.render.resolution_percentage=100
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'ridge-greybox.blend'))
sc.render.filepath=str(OUT/'ridge-greybox.png');bpy.ops.render.render(write_still=True)
