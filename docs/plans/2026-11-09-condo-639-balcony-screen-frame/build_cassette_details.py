"""Scaled prototype geometry; shop and panel dimensions remain verification gates."""
from pathlib import Path
import markdown

P = Path(__file__).resolve().parent

def build():
    source = (P.parent / '2026-11-09-condo-639-balcony-screen-frame.md').read_text()
    def part(a, b):
        return markdown.markdown(source.split(a, 1)[1].split(b, 1)[0], extensions=['tables']).replace('href="2026-', 'href="../plans/2026-')
    # At 192 mm printed width, 1200 SVG units give 6.25 units per printed mm.
    def start(height):
        return [f'<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="{height}" viewBox="0 0 1200 {height}"><rect width="1200" height="{height}" fill="white"/>']
    def text(a, x, y, label, size=21, color='#213746'):
        from html import escape
        a.append(f'<text x="{x}" y="{y}" font-family="sans-serif" font-size="{size}" fill="{color}">{escape(label)}</text>')
    def rect(a, x, y, w, h, fill, stroke='#526778'):
        a.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{stroke}" stroke-width="1"/>')
    def line(a, x1, y1, x2, y2, color='#0057b8', dash=''):
        a.append(f'<path d="M{x1} {y1}L{x2} {y2}" fill="none" stroke="{color}" stroke-width="1.5" stroke-dasharray="{dash}"/>')
    def hd(a, x1, x2, y, label):
        line(a,x1,y,x2,y)
        for x in [x1,x2]: line(a,x-4,y+5,x+4,y-5)
        text(a,(x1+x2)/2-len(label)*5,y-10,label,19,'#0057b8')
    def vd(a,y1,y2,x,label):
        line(a,x,y1,x,y2)
        for y in [y1,y2]:line(a,x-4,y+5,x+4,y-5)
        a.append(f'<text x="{x-10}" y="{(y1+y2)/2}" transform="rotate(-90 {x-10} {(y1+y2)/2})" font-family="sans-serif" font-size="19" fill="#0057b8" text-anchor="middle">{label}</text>')
    def save(a, name):
        a.append('</svg>')
        result='\n'.join(a)
        (P/name).write_text(result)
        return result

    a=start(1330)
    text(a,25,35,'CASSETTE · front and rear · proposed prototype, not a production cut sheet',27)
    text(a,25,70,'Both views 1:10 at A4 100%. Every outlined part uses the same world-unit scale.',20)
    text(a,25,103,'Solid geometry = proposed sizes; orange dots = catch locations only, not hardware outlines.',20)
    k=.625; cw,ch=438.333333,1060
    for ox, title, rear in [(120,'OUTDOOR FACE · solar side',False),(710,'REAR · mesh-facing side',True)]:
        oy=210
        text(a,ox-30,150,title,23)
        rect(a,ox,oy,cw*k,ch*k,'#e7ecef')
        rect(a,ox+20*k,oy+20*k,(cw-40)*k,(ch-40)*k,'white')
        rect(a,ox+10*k,oy+10*k,(cw-20)*k,(ch-20)*k,'#cbd8df')
        # gasket footprint on the rear of plate; hidden in front view
        for gx,gy,gw,gh in [(11,11,cw-22,8),(11,1041,cw-22,8),(11,19,8,1022),(cw-19,19,8,1022)]:
            rect(a,ox+gx*k,oy+gy*k,gw*k,gh*k,'#5c9b75' if rear else '#afc8b8')
        px=ox+(cw-330)/2*k; py=oy+210*k
        if not rear:
            rect(a,px,py,330*k,810*k,'#183e61')
            text(a,px+17,py+250,'330 × 810 PV',20,'white')
            hd(a,px,px+330*k,py-25,'330 PV')
            vd(a,py,py+810*k,ox-35,'810 PV height')
        else:
            for yy in [350,750]:
                rect(a,ox+30*k,oy+(yy-7.5)*k,378.333333*k,15*k,'#8098a9')
                text(a,ox+25,oy+yy*k+27,f'Rib centre y = {yy}',18)
            text(a,ox+35,oy+120,'No load on mesh',20)
        for xx,yy in [(5,180),(5,530),(5,880),(cw-5,180),(cw-5,530),(cw-5,880),(cw/2,5),(cw/2,1055)]:
            a.append(f'<circle cx="{ox+xx*k}" cy="{oy+yy*k}" r="4" fill="#b76516"/>')
        hd(a,ox+10*k,ox+(cw-10)*k,oy+ch*k+60,'418.3 · backing width')
        vd(a,oy+10*k,oy+(ch-10)*k,ox+cw*k+45,'1040 backing height')
        text(a,ox-20,oy+ch*k+96,'Carrier 438.3 W × 1060 H',19)
    text(a,25,1020,'Backing: 418.3 W × 1040 H × 2 thick; 10 mm overlap onto each assumed carrier edge.',23)
    text(a,25,1060,'PV offsets from backing: 44.2 left/right · 200 above · 30 below. Units: mm.',22)
    text(a,25,1100,'Rear ribs: two 15 × 15 × 1.5 aluminium angles, 378.3 long, centred at y = 350 / 750.',21)
    text(a,25,1140,'y is measured down from carrier top. Shift ribs for the actual junction box before drilling.',21)
    text(a,25,1180,'Eight proposed catches: 3 per side + 1 top + 1 bottom; rated model and spacing TBC.',21)
    text(a,25,1220,'Rear view omits mesh for clarity: it stays separately fixed to the carrier, behind the ribs.',21)
    text(a,25,1260,'Backing size follows the proposed lap interface. Installer must accept/change this interface first.',20)
    faces=save(a,'six-solar-cassette-faces.svg')

    a=start(1310)
    text(a,25,35,'CASSETTE · enlarged edge section · proposed dimensions',28)
    text(a,25,72,'Scale 1:1 at A4 100% · looking down at left edge, between the horizontal ribs.',21)
    text(a,25,107,'Profile is an interface envelope, NOT a selected aluminium extrusion.',21)
    # world x runs across carrier, d runs indoors from carrier outdoor seating face.
    ox,oy,k=240,360,6.25
    def r(x,d,w,h,c):rect(a,ox+x*k,oy+d*k,w*k,h*k,c)
    # local frame envelope and full backing plate start, clipped by a labelled break.
    r(0,0,20,45,'#e7ecef')
    text(a,40,oy+180,'Carrier edge',19)
    text(a,40,oy+210,'20 × 45 envelope',19)
    r(11,-3,8,3,'#6da180')
    r(10,-5,80,2,'#b8cbd6')
    # Separate end view of a horizontal rib, not a false longitudinal section.
    rect(a,900,520,15*k,1.5*k,'#8098a9')
    rect(a,900,520+1.5*k,1.5*k,13.5*k,'#8098a9')
    line(a,ox+20*k,oy+45*k,ox+80*k,oy+45*k,'#26794c','7 5')
    hd(a,ox+10*k,ox+20*k,260,'10 lap')
    hd(a,ox+11*k,ox+19*k,300,'8 seal')
    text(a,800,355,'2 mm backing',22)
    line(a,ox+65*k,oy-4*k,790,345)
    text(a,800,410,'Gasket: 4 → 3 mm',21)
    text(a,800,440,'25% trial compression',19)
    line(a,ox+15*k,oy-1.5*k,790,405)
    text(a,800,485,'Separate rib end view',21)
    text(a,800,650,'15 × 15 × 1.5 · also 1:1',20)
    text(a,400,705,'Mesh plane at depth 45 mm: example only; actual groove TBC.',20,'#26794c')
    text(a,25,180,'OUTDOORS: PV, its approved attachment and any ventilation spacing are OUTSIDE the backing.',20)
    text(a,25,215,'PV thickness / adhesive / junction box are not drawn: seller dimensions still missing.',20)
    text(a,25,770,'Depth chain in this proposal (mm): backing front −5 → rear −3 → frame seat 0 → mesh 45.',21)
    text(a,25,810,'Rib rear reaches depth 12; example rib-to-mesh clearance = 45 − 12 = 33 mm.',21)
    text(a,25,850,'This 33 mm is NOT a promise that the unknown connector, cable or junction box fits.',21)
    text(a,25,905,'HOLDING: fixed padded bottom seats carry weight; rated captive hand catches resist pull-off.',21)
    text(a,25,945,'Catches pull the metal backing onto the gasket; they must not touch cells or rely on friction.',21)
    text(a,25,985,'Catch bodies / pivots / fastener holes are not drawn until a model fits the 20 mm edge.',21)
    text(a,25,1040,'WATER: continuous rear gasket blocks entry at the cassette perimeter; seal every penetration.',21)
    text(a,25,1080,'Do not cut a drain through this gasket. Drain the separate outer sill channel to outdoors.',21)
    text(a,25,1120,'Any junction-box opening needs a sealed shroud/gland detail, not an open hole through the plate.',21)
    text(a,25,1180,'Verify rail/catch sweep and inward removal; no part may project beyond the exterior wall.',21)
    text(a,25,1220,'Seat datum is NOT wall face: inset the complete assembly; total depth must stay within 100 mm.',20)
    text(a,25,1260,'No structural rating is assigned here; shop must specify wind load and retention.',20)
    section=save(a,'six-solar-cassette-section.svg')
    pages=[]
    def page(title,body):
        if title.startswith(('4c ', '4d ', '4e ', '4f ', '4g ', '4h ', '4i ')): body='<p><b>Earlier attachment/load study:</b> current independent insert seats and internally tilted tray supersede carrier-owned catches and outdoor mounting. Dimensions/loads require the revised shop section.</p>'+body
        pages.append('<section class="current-page cassette"><h1>'+title+'</h1>'+body+'</section>')
    page('4c · Cassette materials and measurement schedule',part('### Cassette materials and measurements','### Cassette drawings'))
    page('4d · Cassette front and rear',faces)
    page('4e · Cassette edge, seal and support section',section)
    page('4f · Cassette construction and demonstration',part('### Cassette construction and acceptance','### Wind and monsoon assessment'))
    page('4g · Wind and monsoon assessment',part('### Wind and monsoon assessment','### Proposed storm adjustments and acceptance'))
    page('4h · Proposed storm revisions and acceptance',part('### Proposed storm adjustments and acceptance','### Perforated backing and full-face custom solar options'))
    page('4i · Rain sheet behind mesh: support and hole geometry',part('### Perforated backing and full-face custom solar options','### Rain ingress evidence and gust relief'))
    page('4i-b · Research: wet holes, rain and gust relief',part('### Rain ingress evidence and gust relief','### Rain-panel prototype and procurement'))
    page('4i-c · Prototype, solid-sheet sourcing and optional solar',part('### Rain-panel prototype and procurement','### Custom solar supplier shortlist and quotation request'))
    page('4j · Custom solar suppliers and quotation scope',part('### Custom solar supplier shortlist and quotation request','### Angled solar generation comparison'))
    return ''.join(pages)
