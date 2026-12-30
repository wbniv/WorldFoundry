import numpy as np; from PIL import Image
D='build-docker/tourbillon-captures/sky/'
for m in 'ab':
    for n in('paint','hyb0','hyb','off','on'):
        f=np.stack([np.asarray(Image.open(f'{D}s-{n}-{m}-{k}.png').convert('L')).astype(int) for k in range(8)])
        step=np.abs(np.diff(f,axis=0)); pop=np.stack([np.minimum(f[k]-f[k-1],f[k]-f[k+1]) for k in range(1,7)])   # brighter than both neighbours in time
        print(m,f'{n:5s}','moving pixels',int((step>8).sum()/7),'| lone flashes a frame >30:',int((pop>30).sum()/6),'>60:',int((pop>60).sum()/6),'>100:',int((pop>100).sum()/6))
