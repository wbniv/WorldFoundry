"""Reproducible tilt comparison: PVGIS potential and explicitly limited soffit model."""
from pathlib import Path
from math import sin, cos, tan, radians, pi
from datetime import datetime
from calendar import isleap
import json
import gzip

P = Path(__file__).resolve().parent
DATA = P / 'tilt-study'
ANGLES = [0, 1.5, 3, 3.8]
def key(theta): return str(theta).replace('.', 'p')

def fetch():
    import requests
    from concurrent.futures import ThreadPoolExecutor
    DATA.mkdir(exist_ok=True)
    jobs=[]
    for theta in ANGLES:
        for tool in ['PVcalc','seriescalc']:
            params=dict(lat=13.70,lon=100.55,peakpower=.3,loss=14,aspect=90,
                        pvtechchoice='crystSi',mountingplace='free',raddatabase='PVGIS-ERA5',
                        outputformat='json',angle=90-theta)
            if tool=='seriescalc':params.update(startyear=2020,endyear=2020,pvcalculation=1,components=1)
            jobs.append((DATA/(f'{tool}-{key(theta)}.json'+('.gz' if tool=='seriescalc' else '')),tool,params))
    def one(job):
        dest,tool,params=job
        if dest.exists():return dest.name+' (cached)'
        r=requests.get('https://re.jrc.ec.europa.eu/api/v5_3/'+tool,params=params,timeout=60)
        r.raise_for_status();data=r.json()
        assert 'outputs' in data,data
        
        if dest.suffix=='.gz':
            with gzip.open(dest,'wt') as out:json.dump(data,out)
        else:dest.write_text(json.dumps(data))
        return dest.name
    with ThreadPoolExecutor(max_workers=3) as pool:
        for result in pool.map(one,jobs):print(result,flush=True)

def profile_slope(timestamp):
    """NOAA fractional-year solar-vector approximation; west/up components, UTC input."""
    dt=datetime.strptime(timestamp,'%Y%m%d:%H%M')
    hour=dt.hour+dt.minute/60
    gamma=2*pi/(366 if isleap(dt.year) else 365)*(dt.timetuple().tm_yday-1+(hour-12)/24)
    eq=229.18*(.000075+.001868*cos(gamma)-.032077*sin(gamma)-.014615*cos(2*gamma)-.040849*sin(2*gamma))
    dec=(.006918-.399912*cos(gamma)+.070257*sin(gamma)-.006758*cos(2*gamma)
         +.000907*sin(2*gamma)-.002697*cos(3*gamma)+.00148*sin(3*gamma))
    ha=radians((hour*60+eq+4*100.55)/4-180)
    lat=radians(13.70)
    west=cos(dec)*sin(ha)
    up=sin(lat)*sin(dec)+cos(lat)*cos(dec)*cos(ha)
    return up/west if west>0 and up>0 else None

def shade_fraction(theta, slope, start=200, length=810):
    """Top-inward 1040 mm cassette; bottom 35 mm above sill; continuous inward soffit."""
    t=radians(theta)
    gap=35+1040*(1-cos(t))
    cutoff=(1040*sin(t)*slope-gap)/(cos(t)+sin(t)*slope)
    return max(0,min(length,cutoff-start))/length

def calculate():
    results=[]
    for theta in ANGLES:
        multi=json.loads((DATA/f'PVcalc-{key(theta)}.json').read_text())
        with gzip.open(DATA/f'seriescalc-{key(theta)}.json.gz','rt') as stream:
            hourly=json.load(stream)['outputs']['hourly']
        assert len(hourly)==8784,len(hourly) # 2020 is a leap year, one-hour sampling.
        raw=sum(x['P'] for x in hourly)/1000
        correction={}
        for label,start,length in [('narrow',200,810),('fullface',0,1040)]:
            adjusted=0
            for x in hourly:
                total=sum(x.get(k,0) for k in ['Gb(i)','Gd(i)','Gr(i)'])
                slope=profile_slope(x['time'])
                fraction=shade_fraction(theta,slope,start,length) if slope is not None else 0
                beam_fraction=x.get('Gb(i)',0)/total if total>0 else 0
                adjusted+=x['P']*(1-fraction*beam_fraction)
            correction[label]=adjusted/1000
        results.append(dict(theta=theta,annual=multi['outputs']['totals']['fixed']['E_y'],
                            year2020=raw,**correction,projection=1040*sin(radians(theta)),
                            height_loss=1040*(1-cos(radians(theta)))))
    (DATA/'results.json').write_text(json.dumps(results,indent=2))
    return results

def diagram():
    from html import escape
    a=['<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="1640" viewBox="0 0 1200 1640"><rect width="1200" height="1640" fill="white"/>']
    def text(x,y,t,size=21,color='#213746'):
        a.append(f'<text x="{x}" y="{y}" font-family="sans-serif" font-size="{size}" fill="{color}">{escape(t)}</text>')
    def line(x1,y1,x2,y2,color='#526778',width=2,dash=''):
        a.append(f'<path d="M{x1} {y1}L{x2} {y2}" stroke="{color}" stroke-width="{width}" stroke-dasharray="{dash}" fill="none"/>')
    text(25,32,'Tilt options · SIDE SECTIONS looking north · all physical geometry 1:12.5',27)
    text(25,66,'A4 at 100% · 1040 mm cassette · ALL parts must remain 0–100 mm inside exterior wall · units mm',21)
    text(25,98,'Lines show surfaces/face planes, not material thickness. Hardware and wedge closures need shop sections.',19)
    cases=[('A · Vertical reference',0,'out',275,185),('B · Small inward tilt',1.5,'in',865,185),
           ('C · 3° inward candidate',3,'in',275,915),('D · 3.8° conditional fit only',3.8,'in',865,915)]
    for title,theta,kind,ox,oy in cases:
        t=radians(theta);k=.5
        def q(d,y):return ox+d*k,oy+y*k
        text(ox-245,oy-45,title,24)
        a.append(f'<rect x="{ox}" y="{oy}" width="50" height="555" fill="#edf2f5"/>')
        line(*q(100,0),*q(100,1110),'#0057b8',1,'5 5')
        line(*q(0,0),*q(350,0),'#71818b',5)
        text(ox+20,oy-12,'350 inward soffit',19)
        line(*q(0,1110),*q(100,1110),'#71818b',5)
        line(*q(0,0),*q(0,1110),'#8998a1',1,'5 5')
        line(*q(45,25),*q(45,1085),'#26794c',2,'5 5')
        def face(s):
            return (1040-s)*sin(t),1075-1040*cos(t)+s*cos(t)
        line(*q(*face(0)),*q(*face(1040)),'#8fa4b2',5)
        line(*q(*face(200)),*q(*face(1010)),'#183e61',5)
        # Physical 45-degree profile ray leaving the soffit edge; representative only.
        if kind=='in':
            line(*q(0,0),*q(150,150),'#c58019',2,'5 5')
        d=1040*sin(t)
        if theta:
            left,right=(0,d)
            line(*q(left,1140),*q(right,1140),'#0057b8',1.5)
            for xx in [left,right]:line(*q(xx-3,1136),*q(xx+3,1144),'#0057b8',1.5)
        text(ox-245,oy+585,f'{theta:g}° from vertical · horizontal offset {d:.1f} mm',19)
        text(ox-245,oy+613,f'Projected height {1040*cos(t):.1f} mm · height reduction {1040*(1-cos(t)):.1f} mm',18)
        if kind=='in':
            text(ox-245,oy+642,f'100 mm total limit: {100-d:.1f} mm left for ALL other parts.',18)
        else:
            text(ox-245,oy+642,'Current 45 mm proposal; outermost parts must stay inside wall.',18)
    text(25,1610,'Grey band = permitted 0–100 mm depth. Green dashed = current mesh at 45 mm; position must be revised.',19)
    a.append('</svg>');s='\n'.join(a)
    (P/'six-solar-tilt-sections.svg').write_text(s)
    return s

def study_markdown(results):
    base=results[0]['annual']; yearly=results[0]['year2020']
    rows=[]; shade=[]
    for r in results:
        delta=r['annual']-base
        rows.append(f"| {r['theta']:g}° | {90-r['theta']:g}° | {r['projection']:.1f} / {100-r['projection']:.1f} mm | {r['annual']:.2f} | {delta:+.2f} / {delta/base:+.1%} |")
        shade.append(f"| {r['theta']:g}° | {r['year2020']:.2f} | {r['narrow']:.2f} / {r['narrow']/yearly-1:+.1%} | {r['fullface']:.2f} / {r['fullface']/yearly-1:+.1%} |")
    three=next(r for r in results if r['theta']==3)
    delta=three['annual']-base
    return f'''### Angled solar generation comparison

**Restored inward-tilt option, within a hard 100 mm assembly depth.** Nothing may project beyond the exterior wall face, including PV, backing, catches, trim and rain baffles. All angling is inward within that depth. The older 8.7° and 20° examples require 157 and 356 mm of horizontal shift alone and are excluded. The current vertical 45 mm frame remains the reference; an angled version needs a revised, demonstrated section within 100 mm.

For a 1040 mm backing tilted by θ from vertical, horizontal shift **D = 1040 sin θ** and projected height **H = 1040 cos θ**. A deliberately reserved 45 mm for everything beyond the tilt shift leaves 55 mm; the corresponding maximum angle is **asin(55/1040) = 3.03°**. This is a packaging allowance, not verified hardware fit. At 3°, 54.4 mm is used by tilt and 45.6 mm remains. At 3.8°, only 31.1 mm remains for panel/plate thickness, ribs, mesh/profile, box, catches, seals and clearances combined; accept that option only if the complete section proves it fits. The dimensionless zero-thickness limit is not an allowable fabrication angle.

**Fresh PVGIS comparison, same 300 W at every angle:** 13.70° N, 100.55° E, due west, ERA5, crystalline silicon, free-standing thermal model, 14% system loss, otherwise identical inputs to the current 195.94 kWh/year reference. Tilt in PVGIS is measured from horizontal, while θ here is measured from vertical. These are annual energy-yield gains, not increased cell conversion efficiency. More watts from a larger custom module is a separate effect.

| Inward θ from vertical | PVGIS tilt from horizontal | Shift D / depth remaining within 100 | Unshaded model kWh/year | Gain kWh/year / % |
|---|---|---|---|---|
{chr(10).join(rows)}

These multiyear potentials **exclude local soffit, frame and mesh shading**. At 3° the unshaded gain is **{delta:.2f} kWh/year**. At the existing planning marginal tariff of ฿3.38–4.84/kWh that is only about **฿{delta*3.383661:.0f}–{delta*4.837042:.0f}/year** at 100% use, or **฿{delta*.75*3.383661:.0f}–{delta*.75*4.837042:.0f}/year** at 75% use, before any extra shading. No angle mechanism price or fast payback is assumed. Do not add these gains to the main vertical-budget savings unless an angled configuration is actually selected and its losses are established.

**Recommended quotation candidate: approximately 3° inward**, alongside a vertical price, both wholly inside 100 mm. It uses nearly the complete depth allowance; require a shop section showing mesh behind the entire cassette, rear box/cable and rib clearances, a complete sloping rain barrier with closed edge wedges and head/sill seals, positive locking and inward removal. No prop-open rain gap, no fixed mullion and no external projection are proposed. Extra depth and wedges affect storage, handling, drainage and wind reactions; the storm acceptance requirements still apply.

### Angled solar scaled sections

![Scaled inward-only tilt sections within the 100 mm envelope](2026-11-09-condo-639-balcony-screen-frame/six-solar-tilt-sections.svg)

### Angled solar shading and calculation limits

The old tilt drawing used the superseded four-carrier / 400 W / 90 mm header layout. Its quoted +2.2% result is not carried into this design. The current narrow PV starts **200 mm down the 1040 mm backing**, leaving a 190 mm clear-face header. A future nearly full-height custom panel can have cells much closer to the soffit; its cell layout and bypass arrangement must therefore be quoted as well as its outside dimensions.

**2020 hourly sensitivity, kept separate from the multiyear table:** the same four PVGIS planes were recalculated for all 8784 hours of 2020. All arrays are normalized to 300 W. The simple geometry below removes the shaded-area share of west-facing direct-beam power only. It leaves diffuse/reflected power unchanged and does not model bypass diodes or series-cell mismatch. Thus these are illustrative partial corrections, **not predicted installed output or guaranteed net gains**.

| Inward angle | 2020 unshaded kWh | Current 810 mm PV: beam-area estimate kWh / gain | Full-height active-span sensitivity: kWh / gain |
|---|---|---|---|
{chr(10).join(shade)}

The full-height column assumes active area over the whole 1040 mm span at the same total 300 W solely to test shading sensitivity. It is not a promised custom-module size, cell layout or wattage. A source may offer inactive borders, different power, different electrical shade response or required ventilation. The two columns must not be combined. Actual output can be lower because a narrow shadow may affect a whole cell string, the soffit removes diffuse sky, or the module runs hotter against its backing.

**Geometry and equations:** the diagram's idealized cassette bottom is 35 mm above the sill; the head/soffit plane is 1110 mm above the sill. At inward tilt θ, the gap above the cassette is **g = 35 + 1040(1 − cos θ)**. At distance s down the backing, depth is **d = (1040 − s)sin θ** and distance below the head is **y = g + s cos θ**. For an afternoon sun profile angle α measured in this west-facing section, shade extends to **s* = (1040 sin θ tan α − g) / (cos θ + sin θ tan α)**. Clip s* to the active span: **f = clamp((s* − 200)/810, 0, 1)** for the narrow PV, or **clamp(s*/1040, 0, 1)** for the full-height sensitivity. Correct each hourly power as **P' = P[1 − f Gb/(Gb + Gd + Gr)]**, then sum hourly watts/1000 for kWh.

This assumes the low outdoor cassette/cell face lies at the wall plane, with a horizontal soffit extending inward, and no sideways bypass around ledge ends. Any actual inward setback b changes the numerator to **(b + 1040 sin θ)tan α − g**, increasing shade; b and the ledge/rail details must be measured. The outermost hardware must still stay inside the wall, so a zero-setback face model is an optimistic calculation reference, not a fully packaged section. An unchanged 45 mm mesh plane intersects the tilted backing in the larger examples: the complete carrier/mesh arrangement must be revised within 100 mm, not allowed to cross or shade the cells.

**Reproducibility:** [PVGIS API definitions](https://joint-research-centre.ec.europa.eu/photovoltaic-geographical-information-system-pvgis/using-pvgis-5/api-non-interactive-service_en); [NOAA solar-vector approximation](https://gml.noaa.gov/grad/solcalc/solareqns.PDF), with UTC timestamps and leap-year handling. The saved [results](2026-11-09-condo-639-balcony-screen-frame/tilt-study/results.json) and [calculation/builder](2026-11-09-condo-639-balcony-screen-frame/build_tilt_study.py) accompany annual PVcalc and compressed hourly seriescalc responses for each angle. The builder supports `--fetch` to retrieve/cache API responses and `--update-plan` to regenerate this section. Inputs, geometry assumptions, monetary use fractions and limitations are explicit; this is not a wind, seal or yield certification.

'''

def build():
    import markdown
    calculate()
    source=(P.parent/'2026-11-09-condo-639-balcony-screen-frame.md').read_text()
    def part(x,y):return markdown.markdown(source.split(x,1)[1].split(y,1)[0],extensions=['tables']).replace('href="2026-', 'href="../plans/2026-')
    def page(title,body):return '<section class="current-page cassette"><h1>'+title+'</h1><p><b>Earlier whole-cassette geometry:</b> see current 100 mm internal-tray optimisation. These plane-angle results and old shading study do not verify the new installed output.</p>'+body+'</section>'
    return (page('4k · Earlier whole-cassette angular comparison',part('### Angled solar generation comparison','### Angled solar scaled sections'))
            +page('4l · Earlier whole-cassette sections', '<div style="width:170mm;margin:0 auto">'+diagram()+'</div>')
            +page('4m · Soffit shading and tilt calculations',part('### Angled solar shading and calculation limits','### Smaller module above the main panel')))

if __name__=='__main__':
    import sys
    if '--fetch' in sys.argv:fetch()
    elif '--update-plan' in sys.argv:
        plan=P.parent/'2026-11-09-condo-639-balcony-screen-frame.md'
        s=plan.read_text()
        start='### Angled solar generation comparison'
        end='### Smaller module above the main panel · option, not selected'
        if start in s:
            before,remaining=s.split(start,1)
            s=before+study_markdown(calculate())+end+remaining.split(end,1)[1]
        else:s=s.replace(end,study_markdown(calculate())+end)
        plan.write_text(s)
    else: print(json.dumps(calculate(),indent=2))
