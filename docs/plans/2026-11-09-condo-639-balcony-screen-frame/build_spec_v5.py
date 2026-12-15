"""Build the current balcony brief directly from the reconciled plan and diagrams.
Earlier v3/v4 builders and PDFs are historical records, not inputs to current scope.
"""
from pathlib import Path
import subprocess
import sys
import markdown
from build_budget_pages import pricing, money
from build_cassette_details import build as cassette_details
from build_tilt_study import build as tilt_details
here=Path(__file__).resolve().parent
rfq=here.parent.parent/'rfq'
source=(here.parent/'2026-11-09-condo-639-balcony-screen-frame.md').read_text()
render=lambda s:markdown.markdown(s,extensions=['tables']).replace('href="2026-', 'href="../plans/2026-')
def between(a,b):return source.split(a,1)[1].split(b,1)[0]
goals=between('## Goals and measured opening','## Selected solar panel and price evidence')
mechanical=between('## Mechanical interface and attachment','The older 25 mm head lift').split('**Earlier single-carrier mounting study below:',1)[0]
architecture=between('## Solar and electrical design','### MPPT controller verified reference')
controller=between('### MPPT controller verified reference','![PV branches, isolation and shared MPPT]')
checks=source.split('## Acceptance and remaining decisions',1)[1].split('Design review:',1)[0]
style='''<style>
@page{size:A4 portrait;margin:8mm 9mm}*{box-sizing:border-box}body{margin:0;font:9pt/1.3 "Noto Sans","Noto Sans Thai",sans-serif;color:#213746}h1{font-size:17pt;margin:0 0 3mm}h2{font-size:12pt;margin:3mm 0 1.5mm}h3{font-size:10.5pt;margin:2.5mm 0 1mm}h1,h2,h3{break-after:avoid}p{margin:1.7mm 0;orphans:3;widows:3}a{color:#0057b8;overflow-wrap:anywhere}small{font-size:7.6pt;color:#54636e}table{border-collapse:collapse;width:100%;font-size:8.3pt;line-height:1.25;margin:2mm 0}td,th{border:1px solid #9aa9b4;padding:1.45mm;text-align:left;vertical-align:top}th{background:#edf2f5}tr{break-inside:avoid}thead{display:table-header-group}.current-page{break-before:page}.current-page:first-child{break-before:auto}.current-page.energy{font-size:8.3pt}.cassette{font-size:8.1pt}.cassette table{font-size:7.5pt}.cassette li{margin:1.4mm 0}.cassette svg{display:block;width:100%;height:auto}.energy table{font-size:7.9pt}.current-page.comparison{font-size:8.2pt}.comparison table{font-size:7.7pt}.comparison p{font-size:8pt}.entered{color:#0057b8}.answer{white-space:nowrap;display:inline-block}.note{background:#edf4f8;border-left:3px solid #0057b8;padding:2mm}ul{padding-left:5mm;margin:2mm 0}li{margin:1mm 0;break-inside:avoid}
</style>'''
front='''<section class="current-page"><h1>กรอบหน้าต่างระเบียง · ข้อกำหนดปัจจุบัน<br>Balcony window · current specification v5</h1><p>ห้อง 205/639 อาคาร C · Suwan Asia Condominium, Building C, unit 205/639</p><p class="note"><b>แบบฐานที่แนะนำ:</b> บานมุ้งถอดเข้าด้านใน 6 บาน ยึดกับวงกบด้วยกลไก ใช้แม่เหล็กเชื่อมขอบบานข้างเคียง แผ่นกันฝนอยู่ด้านใน แยกที่ยึดจากบานมุ้ง รองรับชุดแผงโซลาร์เอียงในอนาคต ความลึกรวมไม่เกิน 100 มม.<br><b>Recommended base:</b> six mechanically retained mesh carriers with magnetic side joints. Rain sheets sit behind the mesh on lower supports, on independent insert seats with captive head catches. Reserve the common interface for a later internally angled solar cassette within 100 mm total. Price plain UV-protected 6 mm hollow sheets first. Solar and perforation trials remain optional.</p>'''+render(goals)+'''<h2>ขอราคาใหม่ตามข้อกำหนด / Revised specification quote</h2><p>รวมแผ่นรอง ที่ยึด ขอบปิดช่อง ซีล รอยต่อ ราง และการระบายน้ำตามแบบที่ตกลง<br>Include agreed support plates, retainers, gap fillers, seals, joints, rails and drainage in ONE revised window quote.</p><p class="entered">ราคากรอบใหม่ / Revised window quote: ฿____________ &nbsp; ส่วนต่างจาก ฿15,000 / R: ฿____________</p><p>ค่าติดตั้ง / Installation: <span class="answer">□ รวม / Included</span> &nbsp; <span class="answer">□ เพิ่ม / Extra</span> ฿____________</p><p>ทำได้ / Buildable: <span class="answer">□ ตามข้อกำหนด / As specified</span> &nbsp; <span class="answer">□ ต้องแก้ / Changes required</span></p><p>สิ่งที่ต้องแก้และขนาดจริง / Changes and actual sections: ________________________________________</p></section>'''
upper=between('### Smaller module above the main panel · option, not selected','## Solar and electrical design')
rain_review=between('## Rain-only baseline and incremental solar premium','## Goals and measured opening')
rain_materials,rain_premium=rain_review.split('| Comparison with the two-HomePro-sheet material benchmark',1)
selected_page='<section class="current-page cassette"><h1>1d · Selected Invictus 60 W · prices and electrical basis</h1>'+render(between('## Selected solar panel and price evidence','## Portable power station and UPS alternative'))+'</section>'
station=between('## Portable power station and UPS alternative','## Shared rain/solar interface')
station_a,station_b=station.split('### Six-panel wiring and installation boundary',1)
selected_page+='<section class="current-page cassette"><h1>1e · Portable power station · price and UPS comparison</h1>'+render(station_a)+'</section>'
selected_page+='<section class="current-page cassette"><h1>1f · Station wiring · 2S3P and plug-in UPS</h1>'+render(station_b)+'</section>'

cost_review='<section class="current-page cassette"><h1>1b · Rain-only sheets: prices and cutting</h1>'+render(rain_materials)+'</section><section class="current-page cassette"><h1>1c · Solar premium after rain-panel credit</h1>'+render('| Comparison with the two-HomePro-sheet material benchmark'+rain_premium)+'</section>'
mechanical_page='<section class="current-page"><h1>2 · Frame, mounting and rain requirements</h1>'+render(mechanical)+'</section>'
shared=between('## Shared rain/solar interface','## Mechanical interface and attachment')
shared_intro,remaining=shared.split('### Depth maths and working angles',1)
shared_math,remaining=remaining.split('![Scaled rain and optimised solar side sections]',1)
shared_power='### Power comparison and what is actually being optimised'+remaining.split('### Power comparison and what is actually being optimised',1)[1]
def shared_page(title,body):return '<section class="current-page cassette"><h1>'+title+'</h1>'+body+'</section>'
shared_pages=shared_page('2a · Rain now, angled solar later · 100 mm total',render(shared_intro))
shared_pages+=shared_page('2b · Tilt and clearance calculations',render(shared_math))
fit_assets=here.parent/'2026-11-29-balcony-window-level'
shared_svgs=''.join('<div style="width:170mm;margin:0 auto">'+(fit_assets/name).read_text()+'</div>' for name in ['shared-insert-side-sections.svg','shared-insert-solar-3d.svg'])
shared_pages+=shared_page('2c · Current independent insert and angled tray',shared_svgs)
shared_pages+=shared_page('2d · Power, track choice and revised quote',render(shared_power))
subprocess.run([sys.executable,str(here/'build_mounting_sections.py')],check=True,capture_output=True)
mount=between('## Current shared mounting specification','## Earlier carrier-mounted cassette')
mount_a,mount_b=mount.split('### Removal and return sequence',1)
mount_a=mount_a.split('![Common mounting sections',1)[0]
mount_table,mount_materials=mount_a.split('**Rain construction:**',1)
mount_pages=shared_page('2e · Shared mounting · proposed targets',render(mount_table))
mount_pages+=shared_page('2f · Shared mounting · scaled sections','<div style="width:180mm;margin:0 auto">'+(here/'shared-mounting-sections.svg').read_text()+'</div>')
mount_pages+=shared_page('2g · Construction and shared bearing faces',render('**Rain construction:**'+mount_materials))
mount_pages+=shared_page('2h · Removal, return and quotation',render(mount_b))
subprocess.run([sys.executable,str(here/'build_six_solar_diagrams.py')],check=True,capture_output=True)
diagrams=(here/'six-solar-diagram-pages.html').read_text()
for a,b in [('10 · Six-frame solar layout','3 · Six-frame solar layout'),('10b · Solar mounting detail','4 · Solar mounting detail'),('11 · Solar modules','5 · Solar modules'),('12 · Battery, protection','6 · Battery, protection'),('13 · Loads and','7 · Loads and')]:diagrams=diagrams.replace(a,b)
diagrams=diagrams.replace('<section class="solar-dpage"><h1>5 · Solar modules',cassette_details()+tilt_details()+'<section class="solar-dpage"><h1>5 · Solar modules')
controller_page='<section class="current-page"><h1>7b · Optional solar choices and operating modes</h1>'+render(architecture+ '\n### MPPT controller verified reference\n'+controller+'\n### Smaller upper module · optional, not selected\n'+upper)+'</section>'
energy=between('## Updated generation, value and payback','## Acceptance and remaining decisions')
energy_a,energy_b=energy.split('Simple payback holds output',1)
energy_pages='<section class="current-page energy"><h1>9b · Updated generation and simple payback</h1>'+render(energy_a)+'</section><section class="current-page energy"><h1>9c · Replacement and tariff sensitivity</h1>'+render('Simple payback holds output'+energy_b)+'</section>'
last='<section class="current-page"><h1>10 · Confirmation before fabrication and purchase</h1>'+render(checks)+'</section>'
s='<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Condo 639 balcony window specification v5</title>'+style+'</head><body>'+front+cost_review+selected_page+mechanical_page+shared_pages+mount_pages+diagrams+controller_page+pricing()+energy_pages+last+'</body></html>'
p=rfq/'2026-11-29-639-balcony-screen-frame-spec-v5.html'
p.write_text(s);print(p)
