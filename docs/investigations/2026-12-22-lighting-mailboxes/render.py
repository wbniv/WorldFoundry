"""Generate the offline browser edition from the review and recorded samples."""
import csv
import json
import re
from pathlib import Path
import markdown

here = Path(__file__).resolve().parent
source = here.with_suffix(".md").read_text()
with (here / 'baseline.csv').open() as f:
    samples = list(csv.DictReader(f))
body = markdown.markdown(source, extensions=['tables', 'fenced_code', 'toc'])
title = re.search(r'<h1[^>]*>(.+?)</h1>', body)[1]
body = re.sub(r'<h1.*?</h1>\s*<p>.*?</p>', '', body, count=1)
body = body.replace('<table>', '<div class="scroll"><table>').replace('</table>', '</table></div>')
body = re.sub(r'(<img [^>]+src="([^"]+)"[^>]*>)',r'<a href="\2">\1</a>',body)
body = body.replace('<!-- measurements -->', '''
<section id="probe" hidden>
<div class="controls">
<fieldset><legend>Local time</legend>
<button data-time="17:58:26">Dusk · 17:58:26</button>
<button data-time="23:00:04">Night · 23:00:04</button></fieldset>
<fieldset><legend>Emission</legend>
<button data-pct="100">100%</button>
<button data-pct="50">50%</button>
<button data-pct="0">0%</button></fieldset>
</div>
<div class="metrics" aria-live="polite"></div>
<div class="hint">Original director at 6671e338a · Bars compare each value with its 100% reading at the selected time.</div>
</section>
''')
body = body.replace('<h3 ', '<h3 class="finding" ')
page = '''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Who owns a light? · World Foundry</title>
<style>
*{box-sizing:border-box}
:root{--ink:#183831;--accent:#935012;--paper:#fffefa;--line:#d6ded6}
body{background:var(--paper);color:var(--ink);margin:0;font:17px/1.61 system-ui,sans-serif}
header{background:#12342e;color:#fffdf3;border-bottom:4px solid #eda54e}
section,figure,p{margin:1em 0}
.wrap{width:min(100% - 40px,970px);margin:auto}
header .wrap{padding:40px 0 31px}
.eyebrow,legend{font:700 12px system-ui,sans-serif;letter-spacing:.12em;text-transform:uppercase;color:#f8c479}
h1,h2,h3{font-family:Georgia,serif;line-height:1.14}
h1{font-size:clamp(42px,6.6vw,72px);margin:13px 0 16px;letter-spacing:-.025em}
.meta{color:#cde2d9;font-size:14px}
nav{display:flex;gap:7px 20px;flex-wrap:wrap;margin-top:23px;font-size:14px}
nav a{color:white}
a{color:#00624f;text-underline-offset:3px;overflow-wrap:anywhere}
a:hover{color:var(--accent)}nav a:hover{color:#f8c479}
main.wrap{padding:9px 0 68px}
main>p:first-child{font:24px/1.52 Georgia,serif;margin-top:1em}
h2{margin:1.5em 0 .55em;padding-top:.7em;border-top:1px solid #afc5b9;font-size:clamp(30px,4vw,39px)}
h3{margin:1.5em 0 .5em;font-size:clamp(24px,3.3vw,30px);color:#884510}
img{display:block;max-width:100%;width:100%;border-radius:9px}
p:has(>em:only-child){font-size:14px;color:#496159}
.scroll{overflow-x:auto;margin:22px 0}
table{width:100%;border-collapse:collapse;font-size:15px;font-variant-numeric:tabular-nums}
th{text-align:left;background:#e6eee8;font-weight:650}
th,td{border-bottom:1px solid var(--line);padding:10px 12px;vertical-align:top}
tr:nth-child(even){background:#f6f7f2}td:has(img){width:50%;padding:7px 3px}
code{background:#edf1ea;border-radius:4px;padding:.08em .25em;font-size:.9em;overflow-wrap:anywhere}
pre{padding:20px;background:var(--ink);color:#fff9dd;border-radius:8px;overflow-x:auto}pre code{background:none}
#probe{background:#143832;color:white;border-radius:12px;padding:22px 25px}
.controls,.metrics{display:flex;justify-content:space-between;gap:18px;flex-wrap:wrap}
fieldset{border:0;margin:0;padding:0;min-width:0}legend{margin-bottom:10px}
button{font:600 14px system-ui;color:white;background:transparent;border:1px solid #829e95;cursor:pointer;padding:9px 13px;margin:0 3px 6px 0;border-radius:6px}
button[aria-pressed=true]{background:#ffcc81;color:#143832;border-color:#ffcc81}
button:focus-visible{outline:3px solid white;outline-offset:2px}
.metrics{margin:20px 0 16px;display:grid;grid-template-columns:repeat(4,1fr)}
.metrics b{font-size:clamp(23px,3vw,34px);font-weight:550;display:block;font-variant-numeric:tabular-nums}
.metrics span,.hint{font-size:13px;color:#cfe1db}
.track{height:6px;background:#345a50;border-radius:4px;margin-top:6px}.track i{display:block;height:100%;background:#ffcc81;border-radius:4px}
.metrics>div:first-child i{background:#7cd4bc}
@media(max-width:680px){body{font-size:16px}.wrap{width:calc(100% - 30px)}#probe{padding:17px 13px}.metrics{grid-template-columns:repeat(2,1fr)}button{padding:9px 7px}th,td{padding:8px}table{min-width:540px}pre{font-size:14px}}
@media print{header,#probe{background:white;color:#143832}nav,#probe{display:none}.meta,.eyebrow{color:#143832}body{font-size:11pt}h2,h3{break-after:avoid}tr,img,pre{break-inside:avoid}.scroll{overflow:visible}pre{white-space:pre-wrap}}
</style></head><body>
<header><div class="wrap"><div class="eyebrow">World Foundry &nbsp; / &nbsp; Investigations</div>
<h1>_TITLE_</h1><div class="meta">22 December 2026 &nbsp; · &nbsp; Lighting and mailbox scope &nbsp; · &nbsp; Revision 6671e338a</div>
<nav><a href="#probe">Original readings</a><a href="#system-and-actor-describe-different-things">Ownership</a><a href="#six-changes-worth-making">Six changes</a><a href="#implementation-order">Order of work</a><a href="#reproduce-the-measurements">Reproduce</a></nav>
</div></header>
<main class="wrap">_BODY_</main>
<script>
const samples=_SAMPLES_;
const panel=document.querySelector('#probe');
const cols=[['scene_multiplier','Scene multiplier'],['wick_power','Wick power'],['active_porches','Active porches'],['max_porch_power','Peak porch power']];
let time='23:00:04',pct='50';
function show(){
 const at=p=>samples.find(r=>r.time===time && r.emission_pct===p);
 const row=at(pct), base=at('100');
 panel.querySelectorAll('button').forEach(b=>b.setAttribute('aria-pressed',b.dataset.time===time||b.dataset.pct===pct));
 panel.querySelector('.metrics').innerHTML=cols.map(([k,label])=>
 '<div><span>'+label+'</span><b>'+Number(row[k])+'</b><div class="track"><i style="width:'+(100*row[k]/base[k])+'%"></i></div></div>').join('');
}
panel.querySelectorAll('button').forEach(b=>b.onclick=()=>{time=b.dataset.time||time;pct=b.dataset.pct||pct;show()});
show();panel.hidden=false;
</script></body></html>
'''
here.with_suffix('.html').write_text(page.replace('_TITLE_',title).replace('_BODY_',body).replace('_SAMPLES_',json.dumps(samples)))
