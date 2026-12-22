"""Build a local reading copy with the camera study embedded. Requires Markdown and Beautiful Soup."""
from pathlib import Path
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
        f = (md.parent/url).resolve()
        assert f.exists(),url
        tag[attr]=f.as_uri()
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
sections = [
    ('the-idea', 'Mirror Cove'), ('artist-research-and-catalogue', 'Paintings'),
    ('shape-and-camera', 'Cameras'), ('the-show', 'Chimes'),
    ('water-through-the-year', 'Weather'), ('renderer-proposal', 'Renderer'),
    ('selective-planar', 'Detail'), ('texture-approval', 'Textures'), ('settings', 'Settings'),
    ('implementation-phases', 'Build'),
]
nav = ''.join(f'<a href="#{doc.select_one(f"[id^={prefix}]")["id"]}">{label}</a>'
              for prefix, label in sections)
css="""
*{box-sizing:border-box}html{scroll-padding-top:76px}body{margin:0;background:#f6f1e6;color:#263d38;font:18px/1.58 system-ui}main{max-width:1160px;margin:auto;padding:0 28px 90px}nav{display:flex;gap:24px;justify-content:center;position:sticky;top:0;background:#172d2a;padding:15px;z-index:2;font-size:15px}nav a{color:#fce0a6;text-decoration:none}a{color:#246058;text-underline-offset:4px}h1,h2,h3{font:normal 46px/1.14 Georgia,serif;letter-spacing:-.015em}h1{font-size:clamp(48px,6vw,84px);margin:32px 0 6px}h1+p{margin:0 0 22px;font-size:16px}h2{margin:68px 0 16px;padding-top:25px;border-top:1px solid #bdab8c;font-size:39px}h3{font-size:30px;margin:34px 0 18px}img{width:100%;display:block;border-radius:6px}img[src$='materials.jpg']{max-width:580px;margin:auto}.gallery{display:flex;align-items:center;gap:10px;background:#182824;padding:12px;border-radius:8px}.gallery a{flex:1}.gallery img{max-height:438px;object-fit:contain}table{width:100%;border-collapse:collapse;margin:25px 0;font-size:16px}th,td{padding:12px 14px;text-align:left;vertical-align:top;border-bottom:1px solid #cfcbc0}th{background:#28423c;color:#ffedc6}tr:nth-child(even){background:#ebe6d9}td i{display:inline-block;vertical-align:middle;width:36px;height:28px;border-radius:4px;margin-right:10px}code{background:#eae1cd;padding:.15em .3em}iframe{width:100%;height:760px;border:none;border-radius:10px;background:#162624}em{color:#675238}
@media(max-width:1000px){main{padding:0 14px}nav{gap:10px;flex-wrap:wrap;font-size:13px}table{display:block;overflow:auto}.gallery{display:block}td,th{padding:7px;font-size:14px}iframe{height:850px}}
"""
out=Path(sys.argv[1]) if len(sys.argv)>1 else Path.home()/'tmp'/md.with_suffix('.html').name
out.write_text('<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Walden Pond · Clock village</title><style>'+css+'</style><nav>'+nav+'</nav><main>'+str(doc)+'</main></html>')
print(out)
