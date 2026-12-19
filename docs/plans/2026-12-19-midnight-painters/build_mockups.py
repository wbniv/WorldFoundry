"""Build a portable layout review with all geometry and UI inline."""
from pathlib import Path
import base64
import json

here = Path(__file__).resolve().parent
page = (here/'review.html.in').read_text()
art = here.parents[1]/'investigations/van-gogh-reference/art'
paintings = {n: 'data:image/jpeg;base64,' + base64.b64encode((art/f'{n}.jpg').read_bytes()).decode()
             for n in [467, 565, 717, 683, 799, 464, 412]}
page = page.replace('@@paintings@@', json.dumps(paintings))
for name in ('layout.json','plan.js','scene.js','controls.js'):
    page = page.replace('@@'+name+'@@', (here/name).read_text())
(here/'layout.html').write_text(page)
