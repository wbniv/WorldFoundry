import sys,numpy as np;from PIL import Image
sys.path[:0]=['wflevels/triple_axis_tourbillon','wflevels/clock_common']
import joints as J,model
O='build-docker/tourbillon-captures/sky/';light=sys.argv[1]
eye=np.array(model.CAMERA_STILL[:3]);f=np.array(model.CAMERA_STILL[3:])-eye;f/=np.linalg.norm(f)
r=np.cross(f,(0,0,1));r/=np.linalg.norm(r);u=np.cross(r,f)
V=float(sys.argv[2]);k=360/np.tan(np.radians(V/2))
L=lambda n,i:np.asarray(Image.open(f'{O}e{light}-{n}-{i}.png').convert('RGB')).astype(float).mean(-1)
th=np.radians(np.arange(0,360,2))
def ring(i,rad=J.R_OUTER+.8*J.HALF):
    M=np.array(J.rx(i/8));P=np.stack([rad*np.cos(th),0*th,rad*np.sin(th)]);c=np.array(J.CENTRE)
    n=M@np.array([0,1,0]);side=1 if n@(eye-c)>0 else -1;P[1]=side*J.THICK
    W=(M@P).T+c-eye;z=W@f;return np.round(640+k*(W@r)/z).astype(int),np.round(360-k*(W@u)/z).astype(int),n@(eye-c)/np.linalg.norm(eye-c)
if len(sys.argv)>3:
    im=Image.open(f'{O}e{light}-flat-0.png').convert('RGB');x,y,_=ring(0)
    for a,b in zip(x,y):im.putpixel((int(a),int(b)),(0,255,0))
    im.save(sys.argv[3])
print('ring turned | faces camera | brushed: mean light added, brightest at (clock position on screen / place on the ring)   | GGX, Blinn-Phong: least..most added round the ring')
for i in range(8):
    x,y,c=ring(i);on=(x>=0)&(x<1280)&(y>=0)&(y<720);x=x.clip(0,1279);y=y.clip(0,719)
    g={n:np.convolve(np.pad((L(n,i)-L('flat',i))[y,x],3,'wrap'),np.ones(7)/7,'valid') for n in ('brushed','ggx','bp')}
    b=np.argmax(g['brushed']);cx,cy=x.mean(),y.mean();clock=(np.degrees(np.arctan2(x[b]-cx,cy-y[b]))%360)/30
    print(f'{i*45:4d} deg | {abs(c):.2f} | {g["brushed"].mean():5.1f}, {clock or 12:4.1f} o\'clock / {b*2:3d} deg, {g["brushed"].max():5.1f} | '+', '.join(f'{g[n].min():.1f}..{g[n].max():.1f}' for n in ('ggx','bp')))
