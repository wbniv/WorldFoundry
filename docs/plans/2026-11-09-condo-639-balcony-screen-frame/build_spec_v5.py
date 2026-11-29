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
goals=between('## Goals and measured opening','## Mechanical interface and attachment')
mechanical=between('## Mechanical interface and attachment','![Six carriers with the proposed narrow panels]')
architecture=between('## Solar and electrical design','### MPPT controller verified reference')
controller=between('### MPPT controller verified reference','![PV branches, isolation and shared MPPT]')
checks=source.split('## Acceptance and remaining decisions',1)[1].split('Design review:',1)[0]
style='''<style>
@page{size:A4 portrait;margin:8mm 9mm}*{box-sizing:border-box}body{margin:0;font:9pt/1.3 "Noto Sans","Noto Sans Thai",sans-serif;color:#213746}h1{font-size:17pt;margin:0 0 3mm}h2{font-size:12pt;margin:3mm 0 1.5mm}h3{font-size:10.5pt;margin:2.5mm 0 1mm}h1,h2,h3{break-after:avoid}p{margin:1.7mm 0;orphans:3;widows:3}a{color:#0057b8;overflow-wrap:anywhere}small{font-size:7.6pt;color:#54636e}table{border-collapse:collapse;width:100%;font-size:8.3pt;line-height:1.25;margin:2mm 0}td,th{border:1px solid #9aa9b4;padding:1.45mm;text-align:left;vertical-align:top}th{background:#edf2f5}tr{break-inside:avoid}thead{display:table-header-group}.current-page{break-before:page}.current-page:first-child{break-before:auto}.current-page.energy{font-size:8.3pt}.cassette{font-size:8.1pt}.cassette table{font-size:7.5pt}.cassette li{margin:1.4mm 0}.cassette svg{display:block;width:100%;height:auto}.energy table{font-size:7.9pt}.current-page.comparison{font-size:8.2pt}.comparison table{font-size:7.7pt}.comparison p{font-size:8pt}.entered{color:#0057b8}.answer{white-space:nowrap;display:inline-block}.note{background:#edf4f8;border-left:3px solid #0057b8;padding:2mm}ul{padding-left:5mm;margin:2mm 0}li{margin:1mm 0;break-inside:avoid}
</style>'''
front='''<section class="current-page"><h1>กรอบหน้าต่างระเบียง · ข้อกำหนดปัจจุบัน<br>Balcony window · current specification v5</h1><p>ห้อง 205/639 อาคาร C · Suwan Asia Condominium, Building C, unit 205/639</p><p class="note"><b>แบบที่เสนอปัจจุบัน:</b> บานมุ้งเดิม 6 บาน ติดชุดแผงโซลาร์พร้อมแผ่นรองและซีลกันฝน ไม่ซื้อแผ่นโพลีคาร์บอเนตกันฝนแยก และไม่เพิ่มกรอบโซลาร์ 4 บาน<br><b>Current proposal:</b> reuse six mesh carriers for supported solar/rain assemblies. No separate polycarbonate-sheet purchase and no four-extra-carrier purchase. Mounting and sealing require installer proof.</p>'''+render(goals)+'''<h2>ขอราคาใหม่ตามข้อกำหนด / Revised specification quote</h2><p>รวมแผ่นรอง ที่ยึด ขอบปิดช่อง ซีล รอยต่อ ราง และการระบายน้ำตามแบบที่ตกลง<br>Include agreed support plates, retainers, gap fillers, seals, joints, rails and drainage in ONE revised window quote.</p><p class="entered">ราคากรอบใหม่ / Revised window quote: ฿____________ &nbsp; ส่วนต่างจาก ฿15,000 / R: ฿____________</p><p>ค่าติดตั้ง / Installation: <span class="answer">□ รวม / Included</span> &nbsp; <span class="answer">□ เพิ่ม / Extra</span> ฿____________</p><p>ทำได้ / Buildable: <span class="answer">□ ตามข้อกำหนด / As specified</span> &nbsp; <span class="answer">□ ต้องแก้ / Changes required</span></p><p>สิ่งที่ต้องแก้และขนาดจริง / Changes and actual sections: ________________________________________</p></section>'''
upper=between('### Smaller module above the main panel · option, not selected','## Solar and electrical design')
mechanical_page='<section class="current-page"><h1>2 · Frame, mounting and rain requirements</h1>'+render(mechanical+'\n### Smaller upper module · optional, not selected\n'+upper)+'</section>'
subprocess.run([sys.executable,str(here/'build_six_solar_diagrams.py')],check=True,capture_output=True)
diagrams=(here/'six-solar-diagram-pages.html').read_text()
for a,b in [('10 · Six-frame solar layout','3 · Six-frame solar layout'),('10b · Solar mounting detail','4 · Solar mounting detail'),('11 · Solar modules','5 · Solar modules'),('12 · Battery, protection','6 · Battery, protection'),('13 · Loads and','7 · Loads and')]:diagrams=diagrams.replace(a,b)
diagrams=diagrams.replace('<section class="solar-dpage"><h1>5 · Solar modules',cassette_details()+tilt_details()+'<section class="solar-dpage"><h1>5 · Solar modules')
controller_page='<section class="current-page"><h1>7b · Electrical choices and operating modes</h1>'+render(architecture+ '\n### MPPT controller verified reference\n'+controller)+'</section>'
energy=between('## Updated generation, value and payback','## Acceptance and remaining decisions')
energy_a,energy_b=energy.split('Simple payback holds output',1)
energy_pages='<section class="current-page energy"><h1>9b · Updated generation and simple payback</h1>'+render(energy_a)+'</section><section class="current-page energy"><h1>9c · Replacement and tariff sensitivity</h1>'+render('Simple payback holds output'+energy_b)+'</section>'
last='<section class="current-page"><h1>10 · Confirmation before fabrication and purchase</h1>'+render(checks)+'</section>'
s='<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Condo 639 balcony window specification v5</title>'+style+'</head><body>'+front+mechanical_page+diagrams+controller_page+pricing()+energy_pages+last+'</body></html>'
p=rfq/'2026-11-29-639-balcony-screen-frame-spec-v5.html'
p.write_text(s);print(p)
