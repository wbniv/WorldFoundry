"""Assemble the local browser exhibit with inline geometry for file URLs."""
from pathlib import Path
here = Path(__file__).resolve().parent
page = (here/'review.html.in').read_text()
for name in ['layout.json', 'draw.js']:
    page = page.replace('@@'+name+'@@', (here/name).read_text())
(here/'concept.html').write_text(page)

# Export the same live drawings as individual plates for the illustrated plan.
import base64
import io
import sys

plates = {
    'overhead': ('Freight and camera routes', 'plan(12)'),
    'growth': ('Module order   /   0, 6 and 12', 'view=3;mode=1;draw()'),
    'elevation': ('South elevation   /   full build', 'scene(3)'),
    'hold': ('Held camera   /   noon, eight seconds in', 'scene(0,8)'),
    'ridge': ('Journey   /   upper bend', 'scene(1,8)'),
    'oblique': ('High oblique   /   full build', 'scene(2,8)'),
    'night': ('Night   /   work lamps and occupied ports', 'scene(0,8);nightStudy()'),
    'settings': ('Level Settings   /   Village', 'sheet(0)'),
    'jobs': ('Level Settings   /   Movement', 'sheet(1)'),
    'global': ('Level Settings   /   Global', 'sheet(2)'),
    'about': ('Level Settings   /   About', 'sheet(3)'),
}
for name in ['hold','ridge','oblique']:
    label, action = plates[name]
    plates['wire-'+name] = (label+'   /   wireframe', 'wire=true;'+action)

if '--shrink' in sys.argv:
    # Limit screenshot size only. Never replace the source paintings.
    from PIL import Image
    for path in here.glob('*.png'):
        if path.with_suffix('.html').exists() and path.stat().st_size > 512000:
            Image.open(path).convert('RGB').quantize(96).save(path, optimize=True)
    sys.exit()

for name,(label,action) in plates.items():
    top = page.split('<header>')[0]
    script = page[page.index('<script>'):].split('show(0);tick()')[0]
    body = page[page.index('<div id="tools"'):page.index('</main>')].replace(' hidden','')
    form = action.startswith('sheet')
    body = body.replace('<canvas id="map"', '<canvas id="map" hidden' if form else '<canvas id="map"')
    if name=='about':
        from PIL import Image
        buf=io.BytesIO()
        Image.open(here/'shift.png').convert('RGB').resize((256,144)).quantize(192).save(buf,'PNG')
        script=script.replace('src="shift.png"', 'src="data:image/png;base64,'+base64.b64encode(buf.getvalue()).decode()+'"')
    top += """<style>#tools{display:none}#map{max-height:765px}#panel{padding:32px}#fields button{padding:8px}
    header{height:105px}body{background:#101112}#panel img{width:256px}</style>"""
    if not form:
        top+='<style>#panel{display:none}</style>'
    top+=f'<header><small>Shackleton Shift &nbsp; / &nbsp; Site study</small><h2>{label}</h2></header>'
    (here/(name+'.html')).write_text(top+body+script+action+';</script></html>')

motion = page.split('<header>')[0]+"""
<header><div><small>Shackleton Shift / movement study</small><h1>Four minutes on the ridge</h1></div>
<div><button id="pause" onclick="playing=!playing;refresh()">Pause</button>
<select aria-label="Speed" id="speed"><option value="1">1×</option><option value="4" selected>4×</option><option value="12">12×</option></select>
<button onclick="seek(0)">Start</button><button onclick="seek(205)">Approach</button>
<button onclick="seek(216)">Noon</button></div></header>
<style>#map{max-height:max(310px,100vh - 218px);object-fit:contain}#seek{width:92%;margin:12px 4%;accent-color:#efb33c}select{background:#222;color:white;padding:8px}</style>
<canvas id="map" width="1600" height="820"></canvas>
<input id="seek" type="range" aria-label="Time" min="0" max="240" step=".01" oninput="seek(this.value)">
<footer>Timing study · Motion symbols enlarged for visibility · The last 24 seconds show the four carts.<a href="concept.html">Return to the artwork</a></footer>
"""
script=page[page.index('<script>'):].split('show(0);tick()')[0]
(here/'motion.html').write_text(motion+script+(here/'motion.js').read_text()+'</script></html>')
