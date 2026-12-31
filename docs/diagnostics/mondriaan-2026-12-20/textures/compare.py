"""Summarise the alternating profile runs: compare.py EVIDENCE_DIR"""
import json,re,sys,glob,os,bisect,datetime,statistics as st
rows=[]
for d in sorted(glob.glob(sys.argv[1]+'/*')):
    s=json.load(open(d+'/run-1/summary.json')); s=s.get('runs',[s])[0]; top=json.load(open(d+'/summary.json'))['runs'][0]
    p=json.load(open(d+'/run-1/presents-ns.json')); w=[(bisect.bisect_left(p,p[0]+(k+1)*5e9)-bisect.bisect_left(p,p[0]+k*5e9))/5 for k in range(int((p[-1]-p[0])//5e9))]
    log=open(d+'/run-1/logcat.txt',errors='replace').read(); a=top['measurement_anchor_ns']; wins=[]
    cur=None; prof={}
    for l in log.splitlines():
        m=re.search(r'frame-window: start-ns=(\d+) end-ns=(\d+)',l)
        if m: cur=int(m[1])>=a-1e9 and int(m[2])<=a+47e9; continue
        m=re.search(r'frame-(?:count|profile): (\S+) frames=\d+ (.*)',l)
        if m and cur: prof.setdefault(m[1],[]).append(m[2])
    g=lambda k,f:[float(re.search(f+r'=([\d.]+)',x)[1]) for x in prof.get(k,[]) if re.search(f+r'=([\d.]+)',x)]
    mem=open(d+'/run-1/meminfo.txt').read(); load=re.search(r'level-load: index=0 start-ns=(\d+) end-ns=(\d+)',log)
    ins=json.load(open(d+'/apk-installations.json'))[0]
    r=dict(run=os.path.basename(d),start=datetime.datetime.fromtimestamp(top['measurement_start_wall_time']).strftime('%H:%M:%S'),fps=round(top['fps'],2),missed=round(top['missed_refresh_percent'],2),worst=round(top['worst_ms'],1),win=[round(x,1) for x in w],
      cpu=round(st.median(g('total','p50')),2) if g('total','p50') else None,draws=st.median(g('draws','mean')),tris=round(st.median(g('triangles','mean'))),
      gl=int(re.search(r'GL mtrack\s+(\d+)',mem)[1]),pss=int(re.search(r'TOTAL PSS:\s*(\d+)',mem)[1]),load_ms=round((int(load[2])-int(load[1]))/1e6) if load else None,sha=ins['installed_sha256'][:8],
      temp=(re.findall(r'mValue=([\d.]+)',open(d+'/run-1/thermal.txt').read()) or ['?'])[:2],start_ms=json.load(open(d+'/startup-latency-run-1.json')) if 0 else None)
    r.pop('start_ms'); rows.append(r); print(r)
for v in('textured','solid'):
    x=[r for r in rows if r['run'].endswith(v)]; print(v,{k:(st.median([r[k] for r in x]),min(r[k] for r in x),max(r[k] for r in x)) for k in('fps','missed','cpu','gl','pss','load_ms','draws','tris')})
