"""Build the current bilingual balcony specification; preserve the v3 record."""
from pathlib import Path
import re

here = Path(__file__).resolve().parent
rfq = here.parent.parent / 'rfq'
source = rfq / '2026-11-11-639-balcony-screen-frame-spec-v3.html'
target = rfq / '2026-11-29-639-balcony-screen-frame-spec-v4.html'
s = source.read_text()
s = s.replace('specification v3', 'specification v4').replace('กรอบมุ้งระเบียง v3', 'กรอบมุ้งระเบียง v4')
s = s.replace('11&nbsp;November&nbsp;2026 · v3: ร่องล็อกต่อเนื่อง และบานโซลาร์ชุดที่ 3 · continuous latch channel and a third set of solar inserts', '29&nbsp;November&nbsp;2026 · v4: วัสดุบานกันฝน แหล่งซื้อในไทย และรายละเอียดที่ต้องยืนยันก่อนตัด · weather material, Thai sources and fabrication checks')
s = s.replace('<td class="ans">2 ชุด</td><td>Panel sets: 6 screens + 6 weather inserts</td>', '<td class="ans">3 ชุด</td><td>6 screens + 6 weather inserts; 4 solar inserts optional</td>')
s = s.replace('ชุดบาน</td>', 'ชุดบาน (โซลาร์เป็นทางเลือก)</td>', 1)
s = s.replace('ความหนาบาน (ทั้ง 2 ชุดเท่ากัน)', 'ความหนาบานมุ้งและบานกันฝนเท่ากัน')
s = s.replace('<h2>1 · ช่องเปิด', '<p class="update">เอกสารฉบับปัจจุบันแทน v3; ร้านต้องยืนยันขนาดและหน้าตัดจริงก่อนตัด · Current brief replaces v3; shop to confirm actual dimensions and sections before cutting.</p><h2>1 · ช่องเปิด', 1)
start = s.index('<h2>3 ·')
end = s.index('<div class="p2">', start)
s = s[:start]+'''<h2>3 · บานกันฝนสำหรับช่วงที่ไม่อยู่ · Weather inserts for use while away</h2>
<table class="req"><thead><tr><th class="th">ภาษาไทย</th><th class="ans">สถานะ</th><th class="en">English</th></tr></thead><tbody>
<tr><td>ใช้บานกันฝนเมื่อเจ้าของไม่อยู่ เมื่ออยู่ใช้บานมุ้งหรือเปิดโล่ง บานโซลาร์เป็นทางเลือกในอนาคต ใช้ได้ทั้งเมื่ออยู่และไม่อยู่</td><td class="ans selected">การใช้งาน<br>Use</td><td>Weather inserts are for use while away. When present, use mesh screens or leave the opening clear. Future solar inserts may be used whether present or away.</td></tr>
<tr><td>บานกันฝนแบบมีสีกรองแสง ไม่จำเป็นต้องมองผ่านได้ชัด รับพิจารณาแผ่นกลวง/ลูกฟูกหรือผิวลาย ถ้าใช้งานได้ตามข้อกำหนด</td><td class="ans selected">ข้อกำหนด<br>Required</td><td>Tinted weather inserts; a clear view is not required. Hollow/twin-wall or textured sheet is acceptable if it meets the functional requirements. Solid sheet is optional.</td></tr>
<tr><td>เปรียบเทียบราคาติดตั้งครบของแผ่นกลวงกับแผ่นตัน รวมขอบปิด ซีล และค่าแรง ใช้งานภายนอก ป้องกัน UV ยึดมั่นคง กันฝน และถอดเข้าด้านในได้</td><td class="ans"><span class="box"></span></td><td>Compare complete installed prices for hollow and solid sheet, including end closures, seals and labour. Require outdoor UV protection, secure retention, rain exclusion and inward removal.</td></tr>
<tr><td>สี เทา ชา/น้ำตาล หรือเขียว ยังไม่เลือกสุดท้าย แผ่นตันเสนอหนา 4–5 มม. ตรวจตามผลิตภัณฑ์ ระยะรองรับ และร่องยึด ส่วนแผ่นกลวงให้ยืนยันความหนาแยกตามผลิตภัณฑ์และระยะรองรับ</td><td class="ans">รอยืนยัน<br>Open</td><td>Final colour open: grey, tea/brown or green. Solid sheet: proposed 4–5 mm, subject to product, support and glazing-fit checks. Hollow sheet: confirm thickness separately for the selected product and supported span.</td></tr>
<tr><td>แผ่นกลวงต้องจัดแนวช่อง ปิดปลาย และระบายหยดน้ำตามคู่มือผู้ผลิต ไม่ให้น้ำหรือแมลงเข้าทางรอยต่อ</td><td class="ans"><span class="box"></span></td><td>For hollow sheet, detail channel orientation, end treatment and condensation drainage to the selected manufacturer's instructions. Prevent rain and insect entry through the assembly.</td></tr>
</tbody></table>
<p class="small">แหล่งซื้ออยู่หัวข้อ 6; รายละเอียดก่อนตัดอยู่หัวข้อ 7 · Sources in section 6; fabrication checks in section 7.</p>

'''+s[end:]
# Make old numerical sections explicitly provisional in both languages.
s = s.replace('wind on the solid inserts', 'wind on the weather inserts')
s = s.replace('25 lift space in the head rail, more than the 18 dam, so panels still come out.', 'Example: 25 head lift and 18 inner dam. Prove the full inward removal path with hardware fitted; the difference alone does not establish clearance.')
s = s.replace('ช่องยกที่รางบน 25 มากกว่าขอบในรางล่าง 18 ถอดบานได้', 'ตัวอย่างช่องยก 25 และขอบใน 18 ต้องทดลองถอดเข้าด้านในพร้อมอุปกรณ์จริง ระยะต่างอย่างเดียวไม่ยืนยันว่าถอดได้')
s = s.replace('Four equal solar inserts, each a quarter of the clear width (≈ 657), the same height as the screens.', 'Four solar inserts on equal quarter-span modules; same seated height as screens. Example ≈657 mm is not a cut width; account for joints and jambs (section 7).')
s = s.replace('บานโซลาร์ 4 บาน กว้างเท่ากัน บานละ 1/4 ของช่องใน (≈ 657) สูงเท่าบานมุ้ง', 'บานโซลาร์ 4 บาน ใช้โมดูล 1/4 ของช่วง สูงเท่าบานมุ้ง ตัวเลข ≈657 เป็นตัวอย่าง ไม่ใช่ขนาดตัด ต้องรวมรอยต่อและวงกบ (หัวข้อ 7)')
s = s.replace('Two solar inserts take exactly the width of three screens.', 'Two solar modules occupy the same installed span as three screen modules; physical cut widths must include the joint details.')
s = s.replace('โซลาร์ 2 บานกว้างเท่าบานมุ้ง 3 บานพอดี', 'โมดูลโซลาร์ 2 บานครอบคลุมช่วงเท่าบานมุ้ง 3 บาน ขนาดตัดต้องรวมรายละเอียดรอยต่อ')
s = s.replace('Panel glass in the plane of the insert; the panel frames may stand up to 15 proud on the room side.', 'PV glass aligned with the insert face as proposed; verify the complete rear envelope, junction boxes, cables and removal sweep. The former 15 mm projection is provisional.')
s = s.replace('กระจกแผงอยู่ระนาบเดียวกับบาน กรอบแผงยื่นเข้าด้านในได้ไม่เกิน 15', 'เสนอกระจกแผงอยู่ระนาบเดียวกับบาน ตรวจระยะกรอบด้านหลัง กล่องสาย สายไฟ และทางถอด ระยะยื่นเดิม 15 ยังต้องยืนยัน')
# Reliable repeated table headers; entered/selected information uses the workspace blue.
s=s.replace('</style>','''.update{border:1px solid #555;padding:1.5mm;margin:1mm 0;color:#0057b8;font-size:8pt}.selected{color:#0057b8;font-weight:700}thead{display:table-header-group}h2{break-inside:avoid}a{color:#0057b8;overflow-wrap:anywhere}.extra{break-before:page;font-size:10pt;line-height:1.4}.extra h2{font-size:14pt}.extra td,.extra th{font-size:9pt;padding:2mm}.extra .small{font-size:9pt}.pair p{margin:1mm 0}.status{color:#0057b8}.layout-review{width:100%;height:auto;display:block;margin:3mm 0}.flow{font-size:10pt;padding:3mm;background:#eef3f6;line-height:1.65;break-inside:avoid}
</style>''',1)
append='''
<section class="extra">
<h2>6 · แหล่งซื้อและเปรียบเทียบวัสดุในไทย<br>Thai sources and material comparison</h2>
<p>ขอราคาแผ่นกลวงและแผ่นตัน รวมอุปกรณ์ปิดขอบ ซีล และค่าแรง เพื่อเปรียบเทียบราคาบานสำเร็จ</p>
<p>Request hollow and solid alternatives priced as complete inserts, including end closures, seals and labour. Confirm current stock, delivery, UV specification and tint sample.</p>
<p class="small">ตาราง W-03/W-04/W-71 ด้านล่างเป็นตัวเลือกแผ่นตัน ไม่ใช่ข้อบังคับ · W-03/W-04/W-71 below are solid-sheet alternatives, not mandatory products.</p>
<table><thead><tr><th style="width:24%">สี / Colour</th><th style="width:22%">รหัส / Code</th><th>ความหนาและขนาดที่ระบุ / Listed thickness and size</th></tr></thead><tbody>
<tr><td>เทา<br>Grey</td><td>W-04</td><td>3 mm: 1.22 × 2.44 m, or cut from 1.22 m-wide roll.<br>6 mm: 1.22 × 2.44 m or 1.22 × 6 m.</td></tr>
<tr><td>ชา / น้ำตาล<br>Tea / bronze-brown</td><td>W-03</td><td>2, 3, <b>4, 5</b>, 6 mm: 1.22 × 2.44 m.<br>Other lengths listed for 3 and 6 mm.</td></tr>
<tr><td>เขียวอ่อน<br>Light green</td><td>W-71</td><td>3 mm: cut from 1.22 m-wide roll.<br>สั่งตัดตามความยาวได้ / Cut-to-length service advertised.</td></tr>
</tbody></table>
<div class="pair"><p><b>TH-POLYCARBONATE / Thank Home</b> · ปากเกร็ด นนทบุรี / Pak Kret, Nonthaburi · <b>095-878-6373</b></p>
<p><a href="https://www.th-polycarbonate.com/polycarbonate-solid-sheet/">www.th-polycarbonate.com/polycarbonate-solid-sheet/</a></p></div>
<p>ยังมีรุ่นผิวเรียบ PF501 เขียว, PF502 น้ำเงิน, PF505 เขียวน้ำทะเล, PF506 ชา, PF509 เทา, PF510 ฟ้า และ PF511 แอปเปิ้ลกรีน ต้องสอบถามความหนาของแต่ละสี</p>
<p>Additional smooth-solid colours: green PF501, blue PF502, sea green PF505, tea PF506, grey PF509, light blue PF510, apple green PF511. Exact colour/thickness combinations need confirmation.</p>
<table><thead><tr><th style="width:31%">แหล่งอื่น / Other source</th><th>สิ่งที่พบ / Finding</th></tr></thead><tbody>
<tr><td><a href="https://www.homepro.co.th/p/1087215">HomePro SUNSHIELD<br>SKU 1087215</a></td><td>น้ำตาลเข้ม ตันผิวเรียบ 3 มม. 1.22 × 2.44 ม.<br>Dark brown smooth solid, 3 mm, 1.22 × 2.44 m; UV protection stated.</td></tr>
<tr><td><a href="https://www.lazada.co.th/products/pdp-i4994786277.html">Lazada Lumina<br>i4994786277</a></td><td>แผ่นกลวง หลายสี ขนาดตัวเลือก 1.2 × 1.2 ม. ต้องยืนยันผลิตภัณฑ์ ความหนา UV สต๊อก และขอบปิด<br>Hollow-sheet candidate; many colours, 1.2 × 1.2 m variant labels. Verify product, thickness, UV rating, stock and end closures. Selected clear-pearl variant was out of stock.</td></tr>
</tbody></table>
<p class="status"><b>บานมีสีกรองแสง ใช้เมื่อไม่อยู่ รับแผ่นกลวงได้ · Tinted away-use inserts; hollow sheet acceptable.</b><br>ชนิดแผ่น สี และความหนายังเปิดอยู่ เลือกตามการใช้งานและราคาครบชุด · Sheet construction, colour and thickness remain open; choose by function and complete installed price.</p>
</section>
<section class="extra">
<h2>7 · ยืนยันรายละเอียดก่อนตัด<br>Resolve these fabrication details before cutting</h2>
<p>คงกรอบดำลึก 45 มม. ไม่มีเสาแบ่งช่อง บานมุ้ง/กันฝน 6 บาน ใช้มุ้งหรือเปิดโล่งเมื่ออยู่ ใช้บานกันฝนเมื่อไม่อยู่ เตรียมรับโซลาร์ 4 บานในอนาคต ใช้ได้ทั้งเมื่ออยู่และไม่อยู่</p>
<p>Retain the 45 mm black perimeter frame, no mullions and six screen/weather positions. Screens or an open view when present; weather inserts while away. Preserve four wider future solar inserts for use when present or away.</p>
<table><thead><tr><th style="width:27%">รายละเอียด / Detail</th><th>สิ่งที่ต้องแสดง / Required evidence</th></tr></thead><tbody>
<tr><td>ขนาดโมดูล<br>Module and cut widths</td><td>ใช้ช่วงวงกบเดียวกัน บานมุ้ง/กันฝน = 2/12 บานโซลาร์ = 3/12 รวมรอยซ้อน ซีล และระยะเผื่อในขนาดตัด<br>Common jamb datums: screen/weather pitch = 2/12; solar pitch = 3/12. Derive cut widths including overlap, gaskets, end fittings and clearance.</td></tr>
<tr><td>รอยต่อและบานสุดท้าย<br>Joints and final insert</td><td>แสดงขอบซ้าย ขอบขวา รอยต่อ และลำดับใส่/ถอด บานมุ้งกลางต้องถอดได้โดยไม่ถอดบานข้างเคียง<br>Detail both jambs, joints and fitting/removal order. A centre screen must come out with neighbouring screens fitted.</td></tr>
<tr><td>ทางถอดเข้าด้านใน<br>Inward removal path</td><td>ทดลองปลดล็อก ยก เอียงเข้า และลดลงพร้อมอุปกรณ์จริง ขอบกันตกออกด้านนอกต้องทำงานตลอดทาง<br>Demonstrate release, lift, inward tilt and lowering with hardware fitted. Verify positive outward retention throughout the path.</td></tr>
<tr><td>รับบานเดี่ยว<br>Independent retention</td><td>บานโซลาร์เดี่ยวล็อกได้แม้ข้าง ๆ เปิดโล่ง รางล็อกยาวต่อเนื่องรับความกว้างทั้งสองแบบ<br>A lone solar insert must lock with both neighbours absent. Continuous latch channels serve both panel widths.</td></tr>
<tr><td>ขนาดแผงโซลาร์<br>PV envelope</td><td>ตรวจขนาดจริงและพื้นที่ยึด ตัวอย่างช่อง 617.5 มม. เหลือ 17.5 มม. รอบแผง 600 มม.; อีกตัวอย่างเหลือเพียง 1 มม.<br>Verify actual panel mounting and rear clearance. Example apertures of 617.5 and 601 mm leave only 17.5 and 1 mm total around a 600 mm panel, before allowances.</td></tr>
<tr><td>การกันน้ำ<br>Water acceptance</td><td>แสดงทางระบายน้ำและทดสอบฉีดน้ำทุกขอบ/รอยต่อของชุดกันฝน และชุดโซลาร์/ชุดผสมถ้าซื้อ ด้านในต้องแห้ง<br>Detail drainage and test every edge/joint of six weather inserts and, if supplied, four solar or two solar plus three weather inserts. Inside stays dry.</td></tr>
</tbody></table>
<div class="flow">ปลดล็อก → ยก → เอียงเข้า → ลดลงด้านใน<br><b>Release → lift → tilt inward → lower indoors</b><br>บานโซลาร์: ใช้ขั้นตอนตัดวงจรที่ยืนยันกับอุปกรณ์จริงก่อนถอดปลั๊ก<br>Solar: follow the isolation procedure confirmed for the selected equipment before unplugging.</div>
<p class="small">หน้าตัดและขนาดตัวอย่างในหัวข้อ 4–5 ไม่ใช่ขนาดตัดที่ยืนยันแล้ว · Example sections and dimensions in sections 4–5 are not verified cutting dimensions. Update them from the actual shop profiles and selected sheet before fabrication.</p>
</section>
'''
s=s.replace('</body>',append+'</body>',1)
s = re.sub(r'(<table\b[^>]*>\s*)(<tr>\s*<th\b.*?</tr>)', r'\1<thead>\2</thead>', s, flags=re.S)
target.write_text(s)
print(target)
