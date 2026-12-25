# Does the light stay in space or turn with the ring? The outer ring half a turn apart, sampled round the ring.
import sys;sys.argv=['x','aimed','60'];exec(open('build-docker/where.py').read().split("if len(sys.argv)>3")[0])
def prof(n,i):
    x,y,_=ring(i);return np.convolve(np.pad(L(n,i)[y.clip(0,719),x.clip(0,1279)],2,'wrap'),np.ones(5)/5,'valid')
flip=lambda p:p[(-np.arange(len(p)))%len(p)]
c=lambda a,b:np.corrcoef(a,b)[0,1]
for a in (0,2,3):
    b=a+4
    for n in ('painted','brushed'):
        if n=='brushed':p,q=prof(n,a)-prof('flat',a),prof(n,b)-prof('flat',b)
        else:p,q=prof(n,a),prof(n,b)
        print(f'{a*45} and {b*45} deg, {n}: same place on the ring {c(p,q):.2f}, same place on screen {c(p,flip(q)):.2f}')
O2='build-docker/tourbillon-captures/sky/two-'
D=lambda k,i:np.asarray(Image.open(f'{O2}{k}-{i}.png').convert('RGB')).astype(float)
for i in range(4):
    d=(D('brushed',i)-D('flat',i)).clip(0);s=d.sum(-1)
    red=(d[...,0]>20)&(d[...,2]<.35*d[...,0]);pal=(d[...,2]>20)
    ff=lambda m:(int(m.sum()),round(float(np.nonzero(m)[1].mean())) if m.any() else None)
    print('two lights',i,'pixels gaining red only, mean x',ff(red),'; gaining blue too',ff(pal))
print()
P=[(0,1),(7,0),(3,4),(4,5)]
for a,b in P:
    row=[]
    for n in ('painted','brushed'):
        p,q=(prof(n,a),prof(n,b)) if n=='painted' else (prof(n,a)-prof('flat',a),prof(n,b)-prof('flat',b))
        row.append(f'{n} {c(p,q):.2f}')
    print(f'{a*45} and {b*45} deg, same face: same place on the ring '+', '.join(row))
A=lambda k,i:np.asarray(Image.open(f'{O}eaimed-{k}-{i}.png').convert('RGB')).astype(float)
for i,j in enumerate((1,2,3,7)):
    one=(A('brushed',j)-A('flat',j)).max(-1);d=D('brushed',i)-D('flat',i);new=(d.max(-1)>25)&(one<4)
    v=d[new].mean(0) if new.any() else 0
    print(f'{j*45} deg: {int(new.sum())} pixels brighten only with the second lamp, mean RGB added {np.round(v)}, mean x {np.nonzero(new)[1].mean():.0f}; first lamp only: {int((one>25).sum())}, mean x {np.nonzero(one>25)[1].mean():.0f}')
