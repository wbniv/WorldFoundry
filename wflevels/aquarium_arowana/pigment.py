"""Deterministic scale, membrane and deep water textures for the aquarium."""

import math
import struct

import numpy as np

MAPS = {'ar_body':'dragon.tga','ar_fin':'rays.tga','water':'depth.tga'}


def mix(a,b,t):
    return a+(np.array(b)-a)*np.clip(t,0,1)[...,None]


def grid(w,h):
    v,u=np.mgrid[:h,:w]
    return (u+.5)/w, (v+.5)/h


def skin(rng):
    u,v=grid(1024,512)
    x=5.32*u-2.57
    z=np.sin(math.pi*(v-.5)/.976)
    # Build the exposed trailing arcs of consecutive, overlapping scales.
    rows=z*3.65+.12*np.sin(x*1.45)+.12*x
    row=np.floor(rows+.5)
    h=rows-row
    a=(x+.04*x*x-.18*z*z)*3.96+(row%2)*.5
    bow=.39*np.sqrt(1-(1.76*h)**2)
    col=np.floor(a+bow)
    d=a+bow-col
    rnd=np.sin(row*131+col*73)*.5+np.sin(row*31+col*124)*.5
    back=np.clip((z-.13)*1.35,0,1)
    belly=np.clip((-z-.24)*1.65,0,1)
    tint=np.array([97.,148.,125.])
    pigment=mix(tint,[20,66,70],back)
    pigment=mix(pigment,[250,216,144],belly)
    pigment=mix(pigment,[244,185,63],np.exp(-((z+.12)/.34)**2)*.54)
    glint=np.exp(-((d-.23)/.21)**2-((h-.12)/.34)**2)
    pigment*= (1+.115*rnd+.31*glint-.37*d**2-.29*(np.abs(h)*2)**4)[...,None]
    # Dark undercut, a fine hot rim and a narrow reflected band inside.
    rim=np.exp(-((d-.125)/.091)**2)
    pigment=mix(pigment,[250,179,54],rim*(.94-.37*back))
    pigment=mix(pigment,[255,242,164],np.exp(-((d-.076)/.035)**2)*(.95-.42*back))
    pigment=mix(pigment,[42,53,40],np.exp(-(d/.046)**2)*.83)
    pigment=mix(pigment,[253,238,188],.42*glint)
    pigment+=np.cos(90*d+np.sin(h*12)*1.3)[...,None]*3.4
    # A single row of lateral-line pores.
    pigment=mix(pigment,[61,53,29],(row==0)*np.exp(-((d-.48)/.075)**2-(h/.053)**2))
    pigment=mix(pigment,[24,66,62],(z-.72)*2.4)
    pigment=mix(pigment,[248,231,189],(-z-.65)*2.9)
    # Brass operculum with swept striae, turquoise crown and pearl throat.
    cheek=mix(np.array([237.,163.,59.]),[47,104,83],(z-.05)*1.52)
    cheek=mix(cheek,[255,225,159],-z*1.18)
    r=np.hypot(x-2.21,z*.48+.06)
    cheek+=(np.sin(116*r+z*4)*3.6+np.sin(29*r)*5)[...,None]
    cheek=mix(cheek,[255,246,170],.65*np.exp(-((x-1.65+.17*z)/.16)**2-(z/.51)**2))
    cheek=mix(cheek,[105,73,35],.69*np.exp(-((x-1.43-.25*z*z)/.056)**2))
    pigment=mix(pigment,cheek,(x-1.27-.31*z*z)*9)
    return pigment+rng.normal(0,5,x.shape)[...,None]


def fins(rng):
    u,v=grid(512,256)
    f=u*16+.045*np.sin(v*7+u*9)
    rib=np.cos(math.tau*f)
    split=np.clip((v-.39)*1.98,0,1)
    rays=np.exp(-((np.sin(math.pi*f))/.265)**2)
    branches=np.exp(-((np.sin(math.pi*(f+.265*split)))/.165)**2)
    branches+=np.exp(-((np.sin(math.pi*(f-.265*split)))/.165)**2)
    base=mix(np.array([140.,69.,29.]),[242,108,41],np.sin(math.pi*v))
    base=mix(base,[254,180,71],(1-v)**3)
    base+=rib[...,None]*19
    base=mix(base,[255,211,102],.84*rays*(1-split)+.65*branches*split)
    base=mix(base,[106,46,32],np.exp(-((v-.92)/.042)**2)*.78)
    base=mix(base,[255,213,124],(v-.948)*26)
    return base+rng.normal(0,4,v.shape)[...,None]


def water(rng):
    u,v=grid(512,256)
    f=u*17-v*.71
    rays=(.5+.5*np.sin(f*2.7+np.cos(f)*2.5))**7
    rays+=.38*(.5+.5*np.cos(f*16))**3+.27*(1+np.sin(12*f))
    glow=np.exp(-((u-.45)/.31)**2)
    sea=mix(np.array([4.,19.,36.]),[12,88,102],v**1.8*glow)
    sea+=((rays*18+9)*v**2*glow)[...,None]*np.array([.42,1.,1.06])
    return sea+rng.normal(0,1.95,u.shape)[...,None]


def bake(folder):
    rng=np.random.default_rng(23)
    for name,fn in [('ar_body',skin),('ar_fin',fins),('water',water)]:
        pixels=np.clip(fn(rng),0,255).astype('uint8')
        h,w,_=pixels.shape
        header=struct.pack('<BBB9xHHBB',0,0,2,w,h,24,0)
        (folder/MAPS[name]).write_bytes(header+pixels[:,:,::-1].tobytes())
