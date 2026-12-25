import sys;sys.argv=['x','aimed','60'];exec(open('build-docker/where.py').read().split("if len(sys.argv)>3")[0])
S='build-docker/tourbillon-captures/sky/sw-'
I=lambda k,s:np.asarray(Image.open(f'{S}{k}{s%2}-{s}.png').convert('RGB')).astype(float).mean(-1)
print('step | angle | GGX: ring lit, mean added | Brushed: ring lit, mean added, brightest at')
tot={'ggx':[],'brushed':[]}
for s in range(60):
    x,y,c=ring(s/7.5);x=x.clip(0,1279);y=y.clip(0,719);line=[]
    for kk in ('ggx','brushed'):
        g=np.convolve(np.pad((I(kk,s)-I('flat',s))[y,x],3,'wrap'),np.ones(7)/7,'valid');lit=(g>12).mean();tot[kk].append((lit,g.mean()))
        b=g.argmax();line.append(f'{100*lit:3.0f}%, {g.mean():5.1f}'+(f', {(np.degrees(np.arctan2(x[b]-x.mean(),y.mean()-y[b]))%360)/30:4.1f} o\'clock' if kk=='brushed' and lit else ''))
    if any(t[-1][0]>0 for t in tot.values()):print(f'{s:2d} | {s*6:3d} | '+' | '.join(line))
for kk,v in tot.items():
    v=np.array(v);print(kk,'steps with any light',(v[:,0]>0).sum(),'steps with over 80% of the ring lit',(v[:,0]>.8).sum(),'steps partly lit',((v[:,0]>0)&(v[:,0]<=.8)).sum())
