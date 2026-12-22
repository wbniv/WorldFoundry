"""Run after layout_data.py to rebuild the local research and plan pages."""
import sys
import csv,html,json,markdown
from pathlib import Path
D=Path(__file__).resolve().parent
name=D.name
files=(D/'pages.txt').read_text().splitlines()
captions=[x.split('|') for x in (D/'captions.txt').read_text().splitlines()]
assert len(files)==len(captions)==15
rows=list(csv.reader((D/'works.csv').open()))
def page(title,body):
 return f'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{title}</title>
<style>
*{{box-sizing:border-box}}body{{margin:0;background:#f8f4e9;color:#26372e;font:17px/1.55 system-ui}}main{{width:min(1180px,94%);margin:auto;padding:32px 0 90px}}nav{{display:flex;flex-wrap:wrap;gap:16px;align-items:center;border-bottom:1px solid #cabea8;padding-bottom:12px}}a,summary{{color:#893524;text-underline-offset:4px;cursor:pointer}}h1,h2,h3{{font:normal 42px/1.06 Georgia;margin:46px 0 16px}}h1{{font-size:clamp(42px,6vw,84px);margin-top:24px}}h3{{font-size:29px}}p,li{{max-width:88ch}}blockquote{{border-left:4px solid #ac482c;padding:10px 22px;margin:20px 0;background:#eee7d5;font:23px/1.4 Georgia}}blockquote p{{margin:0}}.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(330px,100%),1fr));gap:20px}}figure{{margin:0;background:#fffdf6;padding:12px}}figure img{{width:100%;height:240px;object-fit:contain;background:#ece5d6}}figcaption{{font-size:15px}}b{{color:#873422}}table{{width:100%;border-collapse:collapse;background:#fffcf3;font-size:15px}}th,td{{padding:10px 12px;text-align:left;border-bottom:1px solid #ded6c5;vertical-align:top}}th{{background:#254636;color:white}}td:first-child{{font-weight:650}}#the-show + .scroll td:first-child{{white-space:nowrap}}input,select,button{{font:inherit;padding:8px;background:white;border:1px solid #998873;color:#254636;max-width:100%}}.scroll{{overflow:auto;margin:16px 0}}svg,img{{max-width:100%}}pre{{overflow:auto;background:#eee8d9;padding:12px}}code{{overflow-wrap:anywhere}}small{{letter-spacing:.1em;text-transform:uppercase}}@media(max-width:720px){{table{{min-width:650px}}}} #paintings{{scroll-margin-top:10px;margin:22px auto 40px}}.bar,.caption,#choose{{display:flex;flex-wrap:wrap;gap:6px;align-items:center}}.bar,.caption{{justify-content:space-between;padding:12px 0}}#choose button{{font:600 15px system-ui;cursor:pointer;border-radius:6px;background:transparent;padding:8px 13px}}#choose [aria-pressed=true]{{color:white;background:#873422;border-color:#873422}}.plate img{{width:100%;max-height:70vh;object-fit:contain;height:auto;display:block;background:#f4eddd}}.caption h3{{margin:4px 0}}.caption p{{max-width:60ch;margin:8px 0}}.plate{{border-bottom:1px solid #cabea8;margin-bottom:12px}}@media print{{.plate[hidden]{{display:block}}.plate{{break-inside:avoid}}#choose{{display:none}}}}.pigments{{display:grid;grid-template-columns:repeat(6,1fr);gap:16px;margin:20px 0;font-size:15px}}.pigments svg{{display:block;width:100%;margin-bottom:5px}}.accents{{grid-template-columns:repeat(7,1fr);border-top:1px solid #cabea8;padding-top:18px}}@media(max-width:1000px){{.pigments{{grid-template-columns:repeat(3,1fr)}}}}@media(max-width:540px){{.pigments{{grid-template-columns:repeat(2,1fr)}}}}</style><main>{body}</main></html>'''
def cards(ids,prefix=''):
 out='<div class="grid">'
 for i in ids:
  t,c=captions[i-1]; src=prefix+'references/pages/'+files[i-1]
  out+=f'<figure id="p{i}"><a href="{src}"><img src="{src}" alt="{t}"></a><figcaption><b>{i:02} · {t}</b><br>{c}</figcaption></figure>'
 return out+'</div>'
body=f'''<nav><small>Source study · 22 December 2026</small><a href="../{name}.html">Village plan</a><a href="#books">Search 314 records</a><a href="references/SHA256SUMS">Checksums</a></nav>
<h1>Rien Poortvliet · Gnomes</h1><p>Fifteen original JPEGs supplied by Will in December 2026. Open any image for the full page. Numbers follow delivery order. Captions are study labels. This is a private design reference archive, excluded from game assets. <a href="https://www.facebook.com/groups/2082094472031599/posts/3920133378227690/">Post supplied with the brief</a>. Direct access blocked. Edition, page numbers and individual scan provenance remain unverified.</p>'''+cards(range(1,16))
body+='''<h2 id="books">Works and editions</h2><p>Start with the <a href="https://rienpoortvlietmuseum.nl/over-rien-poortvliet">Rien Poortvliet Museum</a> for his work as a visual storyteller. Index drawn from the bibliographic fields of <a href="https://rienpoortvliet.wordpress.com/">Jay Penn’s bibliography</a> (2011 update) plus the <a href="https://www.abramsbooks.com/product/gnomes_9781419769856/">Abrams reissue</a>. Consulted 22 December 2026. <a href="works.csv">Download CSV</a>.</p><p>Includes illustration contributions, translations, calendars and objects. Dates refer to editions. Some roles are limited to cover art. The index preserves unknown fields and uncertain dates. It cannot establish individual painting dates, locations, media, provenance or disputed credits. No complete museum inventory was available. Cross-check individual editions before attribution.</p>
<input id="q" type="search" aria-label="Find a work" placeholder="Title, year, publisher, ISBN"> <select aria-label="Format" id="kind"><option value="">All formats</option>'''+''.join('<option>'+x+'</option>' for x in sorted(set(r[2] for r in rows[1:])))+'''</select> <output></output><div class="scroll"><table><thead><tr>'''+''.join('<th>'+x+'</th>' for x in rows[0])+'''</tr></thead><tbody>'''
for r in rows[1:]:
 body+='<tr>'+''.join('<td>'+html.escape(x)+'</td>' for x in r[:-1])+f'<td><a href="{r[-1]}">Record source</a></td></tr>'
body+='''</tbody></table></div><script>
const q=document.querySelector('#q'),kind=document.querySelector('#kind');
function filter(){let n=0;for(const r of document.querySelectorAll('tbody tr')){r.hidden=!(Array.from(r.cells).map(c=>c.textContent).join(' ').toLowerCase().includes(q.value.toLowerCase())&&(!kind.value||r.cells[2].textContent===kind.value));if(!r.hidden)n++}document.querySelector('output').textContent=n+' records'}
q.oninput=kind.onchange=filter;filter()</script>'''
(D/'catalogue.html').write_text(page('Rien Poortvliet · reference catalogue',body))
data=json.loads((D/'layout.json').read_text())
world='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 660 466" role="img" aria-label="Four woodland routes around the original village"><rect width="660" height="466" fill="#ece4cf"/><g transform="translate(330 233) scale(1 -1)"><rect x="-300" y="-200" width="600" height="400" fill="#cdd6be"/>'
for cx,cy in data['districts']:
 world+=f'<ellipse cx="{cx}" cy="{cy}" rx="23" ry="19" fill="#f6e7c4"/>'
for factor,color in [(20,'#709180'),(10,'#9a7443'),(1,'#7d351d')]:
 w,h=60*factor**.5,40*factor**.5
 world+=f'<rect x="{-w/2}" y="{-h/2}" width="{w}" height="{h}" stroke="{color}" fill="none" stroke-width="1.8" stroke-dasharray="4 3"/>'
for i,(x,y,*_) in enumerate(data['houses']):
 world+=f'<circle class="lot" cx="{x}" cy="{y}" r="2.1" fill="#203e33"><title>Home {i+1}</title></circle>'
for i,(name_,path) in enumerate(data['trips'].items()):
 world+=f'<polyline class="trip" points="'+' '.join(f'{x},{y}' for t,x,y,z in path)+'" fill="none" stroke="#a1311b" stroke-width="2.1"/>'
world+='</g><g font-size="15" fill="#2c4636" font-family="system-ui">'
for title,x,y in [('01   Hare bank',30,23),('02   Windfall',495,23),('03   Fern hollow',495,455),('04   Winter stores',30,455)]:
 world+=f'<text x="{x}" y="{y}">{title}</text>'
world+='</g></svg>'
(D/'woodland.svg').write_text(world)
out='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 390" role="img" aria-label="Map and front view"><rect width="1000" height="390" fill="#ede3cb"/><g font-family="system-ui" fill="#244435" font-size="16"><text x="20" y="30">01 / Site order and Journey</text><text x="518" y="30">02 / Held view · 16:9</text><g transform="translate(255 201) scale(7.6 -7.6)"><rect x="-30" y="-20" width="60" height="40" fill="#d2d6b5"/><rect x="-12" y="-16" width="24" height="24" fill="#f4ead0"/><rect x="-10" width="20" height="7" fill="#805839"/>'
for i,(x,y,w,d,h,angle,k) in enumerate(data['houses'][:32],1):
 out+=f'<g class="site" transform="translate({x} {y})"><rect x="-1.6" y="-1.3" width="{w}" height="{d}" transform="rotate({angle})" fill="#355444"/><text transform="scale(1 -1)" y=".52" text-anchor="middle" font-size="1.6" fill="white">{i}</text></g>'
out+='<polyline points="'+' '.join(f'{x},{y}' for t,x,y,z in data['route'])+'" fill="none" stroke="#ab4328" stroke-width=".38" stroke-dasharray=".85 .48"/></g><text x="25" y="376">Dashed route · Pale reserve · Brown root house</text>'
out+='<svg x="516" y="72" width="464" height="261" viewBox="0 0 464 261"><rect width="464" height="261" fill="#fffaeb"/><g transform="translate(232 236.8) scale(12.15 -12.15)"><path d="M-14 -5V1Q-9 3 -9 10V20H9V10Q9 3 14 1V-5" fill="#76604a"/><rect x="-10" width="20" height="2.9" fill="#edc589"/>'
x,y,z=data['dial']
out+=f'<circle cx="{x}" cy="{z}" r="{data["radius"]}" fill="#fff8dd" stroke="#355444" stroke-width=".4"/><path d="M-2.74 12.25L0 10.4 3.74 13.76" stroke="#27352d" stroke-width=".38" fill="none"/><circle cx="-6.56" cy="5.37" r=".88" fill="#322d24"/><ellipse cx="-6.47" cy="5.2" rx=".37" ry=".36" fill="#ce6035"/>'
for x,y in data['marks']:
 out+=f'<g transform="translate({x} 0)"><rect x="-.95" width="1.9" height="2.5" fill="#3a5444"/><ellipse cy=".68" rx=".46" ry=".63" fill="#688399"/><circle cy="1.32" r=".34" fill="#ffe4b0"/><path d="M-.45 1.48L.45 1.48 .05 2.36Z" fill="#d5381c"/></g>'
out+='</g></svg><text x="518" y="376">Robin recess · Dial · Four open workshops</text></g></svg>'
(D/'view.svg').write_text(out)
def swatches():
    study=json.loads((D/'palette-study/palette.json').read_text())
    def chip(colour,label,coverage=''):
        return f'<div><svg viewBox="0 0 160 62" aria-hidden="true"><rect width="160" height="62" rx="5" fill="{colour}"/></svg><strong>{label}</strong> {coverage}<br><code>{colour}</code></div>'
    base=''.join(chip(e['hex'],e['name'],f"{e['cover']:.1%}") for e in study['palette'])
    accents=''.join(chip(e['hex'],label) for label,e in zip(('Cap felt','Robin breast'),(study['samples'][k] for k in ('Cap','Breast'))))
    tests=''.join(f"""<div><svg viewBox="0 0 160 62" aria-hidden="true"><rect width="160" height="62" rx="5" fill="{e['bg']}"/><circle cx="80" cy="31" r="20" fill="{e['fg']}"/></svg>{e['pair']}<br><strong>{e['ratio']:.2f}:1</strong></div>""" for e in study['contrast'])
    return f'''<div class="pigments">{base}</div><div class="pigments accents">{accents}{tests}</div>'''

def paintings():
    studies=[
        ('day', 'Day', 'The root arch', 'A broad view for Still. Two more doors in the banks connect the workshops to the rest of the village. The pale woodland gives the clock room to breathe.'),
        ('cutaway', 'Dusk', 'The round beam', 'A closer alternative. Look for the trapdoor and ladder beside the joiner. Use this view for materials and the warm interior light.'),
        ('hour', 'Midnight', 'The lantern salute', 'Three caps on heads, one in the carrier’s hand. The open plank gives each worker a silhouette against the lit rooms.'),
        ('workers', 'Cast', 'Four trades and a robin', 'Left to right, the oat keeper, mender, joiner and lamp carrier. The robin is shown beside the carrier for scale. During the show it calls from its recess.'),
        ('hare-bank', 'Journey', 'Hare Bank', 'The trail of prints takes the eye from the spoon to the farthest amber light. The clock is out of sight here.')]
    tabs=''
    panels=''
    for i,(slug,label,title,note) in enumerate(studies):
        path=f'{name}/art/{slug}'
        tabs+=f'<button type="button" aria-pressed="{str(i==0).lower()}" aria-controls="study-{i}">{label}</button>'
        panels+=f'''<div class="plate" id="study-{i}" {('hidden' if i else '')}><a href="{path}.png"><img width="1672" height="941" src="{path}.png" alt="{title}. {note}"></a>
        <div class="caption"><div><small>0{i+1} / 05 · {label}</small><h3>{title}</h3></div><p>{note}</p><a href="{path}.txt">Prompt</a></div></div>'''
    return f'''<div id="paintings"><div class="bar"><small>Concept paintings · Visual targets</small><div id="choose">{tabs}</div></div>{panels}
    <a href="#palette-study">Measured dusk palette ↗</a> &nbsp; · &nbsp; <a href="#visual-target">Composition notes ↓</a></div>
    <script>
    const selector=document.getElementById("choose");
    const tabs=Array.from(selector.children);
    function choose(i){{
      tabs.forEach((t,j)=>{{
        t.setAttribute('aria-pressed',i===j);
        document.getElementById('study-'+j).hidden=i!==j;
      }});
    }}
    tabs.forEach((t,i)=>t.onclick=()=>choose(i));
    selector.onkeydown=e=>{{
      if(!['ArrowLeft','ArrowRight'].includes(e.key))return;
      const i=(tabs.indexOf(e.target)+(e.key==='ArrowLeft'?-1:1)+tabs.length)%tabs.length;
      choose(i);tabs[i].focus();
    }};
    </script>'''
body=markdown.markdown((D.parent/(name+'.md')).read_text(),extensions=['tables','fenced_code','toc','sane_lists'])
body=body.replace(f'<p><img alt="Dusk swatches" src="{name}/palette-study/palette-study.png" /></p>',swatches())
def engine_views(items):
 out='<div class="grid">'
 for second,title in items:
  path=f'{name}/checks/view-{second}.png'
  out+=f'<figure><a href="{path}"><img style="height:auto" src="{path}" alt="{title}"></a><figcaption>{title}</figcaption></figure>'
 return out+'</div>'
body=body.replace('<!-- engine-home -->',engine_views([('08','House 1 · the green door in the bank'),('12','The foreground moves away'),('17','The household beneath the roots')]))
body=body.replace('<!-- engine-clocks -->',engine_views([('02','Tree clock · 10:08'),('17','Hearth clock · 10:08')])+engine_views([('15-30-02','Tree clock · 15:30'),('15-30-17','Hearth clock · 15:30')]))
body=body.replace('<!-- paintings -->',paintings())
body=body.replace('<!-- winter-controls -->','''
<style>
#weather{display:grid;grid-template-columns:minmax(300px,1fr) 2fr;gap:20px;background:#e1e7e6;padding:16px;font-size:16px}
#weather label{display:flex;align-items:center;justify-content:space-between;gap:4px;margin:6px 0}
#weather input[type=checkbox]{width:20px;height:20px;accent-color:#254636}
#weather select,#weather input[type=date]{padding:5px;min-width:0}
#weather fieldset{border:0;border-top:1px solid #a6b5b1;margin:12px 0 0;min-width:0;padding:6px 0 0}
#weather fieldset:disabled{color:#596860}
#weather figure{align-self:center}
#weather img{height:auto;display:block}
#weather output{display:block;font-weight:650;margin:10px 0 4px}
@media(max-width:820px){#weather{grid-template-columns:100%}}
</style>
<div id="weather">
  <div>
    <small>Try the season settings</small>
    <label>Test date <input type="date" value="2026-12-22"></label>
    <label>Season <select id="season"><option>Automatic</option><option>Woodland</option><option>Winter</option></select></label>
    <label>Seasonal events <input type="checkbox" id="events" checked></label>
    <fieldset aria-label="Winter details">
      <label>Snowfall <select id="flakes"><option>Off</option><option selected>Light</option><option>Moderate</option><option>Heavy</option></select></label>
      <label>Snow accumulation <select id="depth"><option>Light</option><option selected>Moderate</option><option>Deep</option></select></label>
      <label>Animal tracks <input type="checkbox" checked></label>
      <label>Icicles <input type="checkbox" checked></label>
      <label>Visible breath <input type="checkbox" checked></label>
    </fieldset>
  </div>
  <figure>
    <a><img width="1672" height="941" alt=""></a>
    <figcaption><output aria-live="polite"></output>
    The painting illustrates the season. The summary shows the selected effects. In the level, time of day stays independent.</figcaption>
  </figure>
</div>
<script>
(()=>{
  const root=document.getElementById('weather'), get=s=>root.querySelector(s);
  const date=get('input[type=date]'), details=get('fieldset'), image=get('img');
  function refresh(){
    const choice=get('#season').value, month=Number(date.value.split('-')[1]);
    const automatic=choice==='Automatic', enabled=get('#events').checked;
    if(automatic && enabled && !month){
      details.disabled=true;
      get('output').textContent='Choose a valid test date for Automatic.';
      get('a').hidden=true;
      return;
    }
    const winter=automatic ? enabled && (month===12 || month<=2) : choice==='Winter';
    details.disabled=!winter;
    get('a').hidden=false;
    const file=''' + json.dumps(name+'/art/') + '''+(winter?'hour':'day')+'.png';
    get('a').href=file;
    image.src=file;
    image.alt=winter?'Winter study at midnight with snow on the roots':'Woodland study in daylight with a leafy canopy';
    const summary=[winter?'Winter':'Woodland'];
    if(winter){
      summary.push(get('#depth').value+' cover',get('#flakes').value==='Off'?'No snowfall':get('#flakes').value+' snowfall');
      for(const box of details.querySelectorAll('input:checked')) summary.push(box.parentElement.textContent.trim());
    }
    summary.push(enabled?'Dated events allowed':'Dated events off');
    get('output').textContent=summary.join(' · ');
  }
  root.addEventListener('input',refresh);
  refresh();
})();
</script>''')
body=body.replace('<!-- plates -->',cards([5,3,4],name+'/')+f'<p><a href="{name}/catalogue.html#p1">Compare the lantern scene and remaining pages →</a></p>')
body=body.replace('<!-- woodland -->',world+'''<p>Dashed boundaries from the centre out · Original village, 10× and 20×. The full green field is 100×. Eight pale patches mark the outer settlements.</p>
<label>Highlight a journey <select id="journey"><option>All routes</option><option>Hare bank</option><option>Windfall</option><option>Fern hollow</option><option>Winter stores</option></select></label>
<label>Houses <input id="population" type="range" min="0" max="100" value="96"><output>96</output></label>
<script>
document.addEventListener('DOMContentLoaded',()=>{
 const count=document.getElementById('population'), route=document.getElementById('journey');
 count.oninput=()=>{for(const sel of ['.site','.lot'])document.querySelectorAll(sel).forEach((n,i)=>n.style.display=i<count.value?'':'none');count.nextElementSibling.value=count.value};
 route.onchange=()=>document.querySelectorAll('.trip').forEach((n,i)=>n.style.opacity=!route.selectedIndex||i+1===route.selectedIndex?1:.09);
});
</script>''')
body=body.replace('<!-- layout -->',out)
body=body.replace('<table>','<div class="scroll"><table>').replace('</table>','</table></div>')
body='''<nav><small>World Foundry · Clock workshop</small><a href="#paintings">Paintings</a><a href="#artist-research-and-catalogue">Sources</a><a href="#watercolor-renderer">WATERCOLOR</a><a href="#engine-preview">3D preview</a><a href="#one-lighting-system-for-any-level">Lighting</a><a href="#woodland">Woodland</a><a href="#the-show">Show</a><a href="#implementation-phases">Gates</a></nav>'''+body
import re
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
 tab=b.new_page()
 tab.add_script_tag(path=sys.argv[1] if len(sys.argv)>1 else '/tmp/gn-mermaid.js')
 tab.evaluate('mermaid.initialize({startOnLoad:false,theme:"neutral"})')
 def diagram(m):
  i=diagram.i
  diagram.i+=1
  return tab.evaluate('async ([i,s])=>(await mermaid.render("mechanism"+i,s)).svg',[i,html.unescape(m[1])])
 diagram.i=0
 body=re.sub(r'<pre><code class="language-mermaid">(.*?)</code></pre>',diagram,body,flags=re.S)
 print(diagram.i)
 target=D.parent/(name+'.html')
 target.write_text(page('Under the Beech · WATERCOLOR',body))
 tab.goto(target.as_uri())
 assert tab.locator('img[src*="/checks/view-"]').evaluate_all("imgs=>imgs.length===7 && imgs.every(i=>i.naturalWidth===1152)")
 assert tab.locator('.pigments svg:visible').count()==19
 print('images',tab.evaluate('Array.from(document.images,i=>i.naturalWidth)'),'sites',tab.locator('.site').count())
 for a in tab.locator('a').all():
  href=a.get_attribute('href') or ''
  if href.startswith('http'):continue
  path,_,frag=href.partition('#')
  if path and not (D.parent/path).exists(): print('missing',href)
  if not path and frag and not tab.locator('#'+frag).count():print('missing anchor',frag)
 for i in range(5):
  tab.locator('#choose button').nth(i).click()
  assert tab.locator('.plate:visible img').evaluate('n=>n.naturalWidth')==1672
 tab.select_option('#journey',label='Windfall')
 assert tab.locator('.trip').nth(1).evaluate('n=>n.style.opacity')=='1'
 for n in (0,1,32,64,96,97,98,99,100):
  tab.fill('#population',str(n))
  assert tab.locator('.lot:visible').count()==n and tab.locator('.site:visible').count()==min(n,32)
 tab.set_viewport_size({'width':390,'height':800})
 print('mobile',tab.evaluate('document.documentElement.scrollWidth'))
 tab.goto((D/'catalogue.html').as_uri())
 assert tab.evaluate('Array.from(document.images,i=>i.naturalWidth).filter(Boolean).length')==15
 tab.fill('#q','9780810909656')
 print(tab.locator('output').inner_text())
 b.close()
