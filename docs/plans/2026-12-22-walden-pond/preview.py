"""Build a local reading copy with the camera study embedded. Requires Markdown and Beautiful Soup."""
from pathlib import Path
import base64
import markdown
from bs4 import BeautifulSoup
import re
import sys

folder = Path(__file__).resolve().parent
md = folder.parent / (folder.name + '.md')
doc = BeautifulSoup(markdown.markdown(md.read_text(), extensions=['tables','toc']), 'html.parser')
for tag in doc.find_all(['img','a']):
    attr = 'src' if tag.name=='img' else 'href'
    url=tag[attr]
    if '://' not in url:
        path, sep, fragment = url.partition('#')
        f = (md.parent/path).resolve()
        assert f.exists(),url
        tag[attr]=f.as_uri()+sep+fragment
    if tag.name=='img':
        a=doc.new_tag('a',href=tag['src'],target='_blank')
        tag.wrap(a)
for p in doc.select('p'):
    if len(p.select('img'))>1:p['class']='gallery'
for td in doc.select('td'):
    if re.fullmatch('#[0-9a-f]{6}',td.text):
        td.insert(0,doc.new_tag('i',style='background:'+td.text))
frame=doc.new_tag('iframe',src=(folder/'studio.html').as_uri(),title='Camera and dial study')
doc.select_one('img[src$="overhead.png"]').find_parent('p').replace_with(frame)
test=doc.new_tag('iframe',src=(folder/'sightline.html').as_uri(),title='Railway sightline test',style='height:900px')
doc.select_one('img[src$="woods.jpg"]').find_parent('p').insert_after(test)
shader = (folder.parents[2] / 'wfsource/source/gfx/watercolor.inc').read_text()
glsl = shader.split('R"WC(', 1)[1].split(')WC"', 1)[0]
# The shared file leaves its type aliases (WC2, WC_DX, ...) to the including backend: take the GL backend's.
backend = (folder.parents[2] / 'wfsource/source/gfx/glpipeline/backend_modern.cc').read_text()
aliases = re.findall(r'"(#define WC\w+ \w+)\\n"', backend)
assert len(aliases) == 5, aliases
glsl = '\n'.join(aliases) + '\n' + glsl
wood = (folder/'wood.html').read_text().replace('/* SHARED_GLSL */', glsl)
wood = wood.replace('WOOD_DATA', base64.b64encode((folder/'materials.jpg').read_bytes()).decode())
doc.select_one('[id^=wood-trial]').find_next_sibling('p').insert_after(BeautifulSoup(wood, 'html.parser'))
film = doc.select_one('a[href$="/desktop/crossing.mp4"]')
player = doc.new_tag('video', src=film['href'], controls='', muted='', loop='',
                     playsinline='', preload='metadata',
                     poster=doc.select_one('a[href$="/desktop/crossing.png"]')['href'],
                     style='display:block;width:100%;border-radius:6px')
player['aria-label'] = 'Mirror Cove on the hour, silent desktop capture'
film.find_parent('p').insert_before(player)
show = doc.select_one('a[href$="/desktop/six-oclock.mp4"]')
performance = doc.new_tag('video', src=show['href'], controls='', muted='', loop='',
                          playsinline='', preload='metadata',
                          poster=doc.select_one('a[href$="/desktop/sixth.png"]')['href'],
                          style='display:block;width:100%;border-radius:6px')
performance['aria-label'] = 'Six o’clock at Walden Pond, silent desktop capture'
show.find_parent('p').insert_before(performance)
sample = doc.select_one('img[src$="/desktop/1010.png"]')
sample['id'] = 'capture'
controls = sample.find_parent('p').find_next_sibling('p')
controls['id'] = 'shots'
sample.find_parent('p').insert_before(controls.extract())
controls.insert_after(BeautifulSoup('''
<script>
document.addEventListener('DOMContentLoaded', function () {
  const shot = document.getElementById('capture');
  const links = document.querySelectorAll('#shots a');
  function select(link) {
    shot.src = shot.parentElement.href = link.href;
    shot.alt = 'Mirror Cove · ' + link.textContent;
    links.forEach(a => a.setAttribute('aria-current', String(a === link)));
  }
  links.forEach(a => a.addEventListener('click', function(event) {
    if (event.ctrlKey || event.metaKey || event.shiftKey) return;
    event.preventDefault();
    select(a);
  }));
  select(links[1]);
});
</script>
''','html.parser'))
catalogue = doc.find(id='object-catalogue')
tables = [t for t in doc.select('table') if t.find_previous('h2') is catalogue]
for table in tables:
    table['class'] = 'inventory'

catalogue.insert_after(BeautifulSoup("""
<div id="lookup">
<label>Find an object <input type="search" placeholder="Try loon, WCOL or ice"></label>
<label>Mirror <select><option value="">All roles</option><option>Detail</option><option>Scene</option><option>Exclude</option></select></label>
<output aria-live="polite"></output>
</div>
<script>
document.addEventListener('DOMContentLoaded', function () {
  const box = document.querySelector('#lookup');
  const query = box.querySelector('input'), role = box.querySelector('select');
  function filter() {
    const term = query.value.trim().toLowerCase();
    let total = 0, visible = 0;
    document.querySelectorAll('table.inventory').forEach(table => {
      const heading = table.previousElementSibling;
      let count = 0;
      table.querySelectorAll('tbody tr').forEach(row => {
        const text = heading.textContent + ' ' + row.textContent;
        row.hidden = !text.toLowerCase().includes(term) ||
          (role.value !== '' && row.cells[4].textContent.trim() !== role.value);
        total++;
        if (!row.hidden) count++;
      });
      table.hidden = heading.hidden = count === 0;
      visible += count;
    });
    box.querySelector('output').textContent = visible + ' of ' + total + ' entries';
  }
  query.addEventListener('input', filter);
  role.addEventListener('change', filter);
  filter();
});
</script>
""", 'html.parser'))
sections = [
    ('the-idea', 'Mirror Cove'), ('artist-research-and-catalogue', 'Paintings'),
    ('shape-and-camera', 'Cameras'), ('the-show', 'Chimes'),
    ('water-through-the-year', 'Weather'), ('desktop-prototype', 'Prototype'), ('six-oclock-through', 'Seasons'), ('railway-crossing', 'Train'), ('renderer-proposal', 'Renderer'),
    ('wood-trial', 'Wood'), ('selective-planar', 'Detail'), ('settings', 'Settings'), ('object-catalogue', 'Objects'), ('texture-approval', 'Textures'),
    ('implementation-phases', 'Build'),
]
nav = ''.join(f'<a href="#{doc.select_one(f"[id^={prefix}]")["id"]}">{label}</a>'
              for prefix, label in sections)
css="""
*{box-sizing:border-box}html{scroll-padding-top:76px}body{margin:0;background:#f6f1e6;color:#263d38;font:18px/1.58 system-ui}main{max-width:1160px;margin:auto;padding:0 28px 90px}nav{display:flex;gap:16px;justify-content:center;position:sticky;top:0;background:#172d2a;padding:15px;z-index:2;font-size:15px}nav a{color:#fce0a6;text-decoration:none}a{color:#246058;text-underline-offset:4px}h1,h2,h3{font:normal 46px/1.14 Georgia,serif;letter-spacing:-.015em}h1{font-size:clamp(48px,6vw,84px);margin:32px 0 6px}h1+p{margin:0 0 22px;font-size:16px}h2{margin:68px 0 16px;padding-top:25px;border-top:1px solid #bdab8c;font-size:39px}h3{font-size:30px;margin:34px 0 18px}img{width:100%;display:block;border-radius:6px}img[src$='materials.jpg']{max-width:580px;margin:auto}.gallery{display:flex;align-items:center;gap:10px;background:#182824;padding:12px;border-radius:8px}.gallery a{flex:1}.gallery img{max-height:438px;object-fit:contain}table{width:100%;border-collapse:collapse;margin:25px 0;font-size:16px}th,td{padding:12px 14px;text-align:left;vertical-align:top;border-bottom:1px solid #cfcbc0}th{background:#28423c;color:#ffedc6}tr:nth-child(even){background:#ebe6d9}td i{display:inline-block;vertical-align:middle;width:36px;height:28px;border-radius:4px;margin-right:10px}code{background:#eae1cd;padding:.15em .3em}iframe{width:100%;height:760px;border:none;border-radius:10px;background:#162624}em{color:#675238}
#shots{font-size:0;display:flex;flex-wrap:wrap;gap:5px}#shots a{font:15px system-ui;padding:7px 12px;background:#e7dfcc;text-decoration:none;border-radius:5px}#shots a[aria-current=true]{background:#204138;color:#fff1c8}
#lookup{display:flex;gap:18px;align-items:center;flex-wrap:wrap;background:#e8dfca;padding:18px;margin-top:20px}input,select{font:inherit;color:inherit;padding:6px;max-width:100%}output{margin-left:auto}.inventory th:first-child{width:19%}.inventory th:nth-child(2){width:13%}.inventory th:nth-child(3){width:25%}.inventory th:last-child{width:11%}[hidden]{display:none!important}
@media(max-width:1100px){main{padding:0 14px}nav{gap:10px;flex-wrap:wrap;font-size:13px}table{display:block;overflow:auto}.gallery{display:block}td,th{padding:7px;font-size:14px}iframe{height:850px}}
"""
out=Path(sys.argv[1]) if len(sys.argv)>1 else Path.home()/'tmp'/md.with_suffix('.html').name
out.write_text('<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Walden Pond · Clock village</title><style>'+css+'</style><nav>'+nav+'</nav><main>'+str(doc)+'</main></html>')
print(out)
