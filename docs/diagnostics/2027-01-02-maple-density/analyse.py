"""Import one coordinator run, or reproduce the plot offline with no arguments."""
import gzip
import json
from pathlib import Path
from statistics import mean
import sys

from density import HERE, MODES, OUT
import measure

archive = HERE/'presents.json.gz'
if len(sys.argv)==2:
    folder = Path(sys.argv[1])
    assert json.loads((folder/'receipt.json').read_text())['status']=='succeeded'
    app, = json.loads((folder/'apk-installations.json').read_text())
    assert app['status']=='verified'
    assert app['installed_sha256']==Path((OUT/'pondfoliage.path').read_text().strip()).stem
    sample = measure.extract(folder/'run-1','org.worldfoundry.wf_game.pondfoliage')
    archive.write_bytes(gzip.compress(json.dumps(sample).encode(),mtime=0))
else:
    sample = json.loads(gzip.decompress(archive.read_bytes()))

# The six wall-clock minutes contain two differently ordered passes per density.
# Keep full-run results (including switches) and trim only within matched laps.
data = measure.reduce([sample],names=list(range(6)))
_, minutes = measure.bins(sample)
for row in data['full']:
    print('Full', {k:v for k,v in row.items() if k!='counts'})
rows = []
for mode in sorted(set(MODES)):
    ids = [i for i,m in enumerate(MODES) if m==mode]
    laps = [data['modes'][i]['runs'][0] for i in ids]
    counts = list(map(mean,zip(*(lap['counts'] for lap in laps),strict=True)))
    stats = measure.stats([d for i in ids for sec in minutes[i][2:58] for d in sec])
    print(100-25*mode,mean(counts),measure.window(counts,2),stats,
          '10–15 / 37–42',mean(counts[8:13]),mean(counts[35:40]))
    for lap in laps:
        print('  lap', {k:v for k,v in lap.items() if k!='counts'})
    rows.append(counts)

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

fig, axes = plt.subplots(2,1,figsize=(10,5.6),layout='constrained',height_ratios=(2,1))
for y,label,style in zip(rows,['880 shoots','660 shoots','440 shoots'],['-','--',':']):
    axes[0].plot(range(2,58),y,style,label=label,lw=2)
axes[0].legend(ncol=3,loc='upper right')
axes[0].set_title('Garden maple on cast1   /   Mean of two laps per density',loc='left')
axes[0].set_xlabel('Camera route (seconds)')
axes[1].plot(data['full'][0]['counts'],lw=1)
axes[1].set_title('Full run including switches',loc='left')
axes[1].set_xlabel('Elapsed seconds')
for ax in axes:
    ax.set_ylabel('FPS')
    ax.grid(alpha=.2)
    ax.set_ylim(0,60)
    ax.margins(x=0)
fig.savefig(HERE/'fps.png',dpi=135)
