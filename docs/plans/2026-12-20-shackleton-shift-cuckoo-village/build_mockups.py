"""Assemble the local browser exhibit with inline geometry for file URLs."""
from pathlib import Path
here = Path(__file__).resolve().parent
page = (here/'review.html.in').read_text()
for name in ['layout.json', 'draw.js']:
    page = page.replace('@@'+name+'@@', (here/name).read_text())
(here/'concept.html').write_text(page)
