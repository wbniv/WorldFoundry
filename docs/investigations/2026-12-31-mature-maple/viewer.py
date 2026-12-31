"""Refresh a data block in the self-contained interactive report."""
import json
from pathlib import Path


def embed(name, data):
    file = Path(__file__).with_name('index.html')
    text = file.read_text()
    marker = f'<script id="{name}-data">'
    assert text.count(marker) == 1
    before, after = text.split(marker)
    _, end = after.split('</script>', 1)
    content = json.dumps(data, separators=(',', ':'), allow_nan=False)
    assert '<' not in content
    file.write_text(f'{before}{marker}const {name} = {content};</script>{end}')
