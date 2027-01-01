"""Refresh the offline motion study from the reviewed gallery assets."""
from base64 import b64encode
from pathlib import Path
import re

folder = Path(__file__).resolve().parent
gallery = folder.parents[1] / 'release-2'
page = folder / 'motion.html'


def embed(match):
    name = match[1]
    file = gallery / (name if name.endswith('.woff2') else 'media/' + name + '.webp')
    mime = 'font/woff2' if file.suffix == '.woff2' else 'image/webp'
    data = f'"data:{mime};base64,{b64encode(file.read_bytes()).decode()}"'
    if file.suffix == '.woff2':
        data = f'url({data})'
    return f'/* {name} */{data}'


html = re.sub(r'/\* ([\w.-]+) \*/"[^"]*"', embed, page.read_text())
licenses = '\n'.join((gallery / f'{name}-LICENSE.txt').read_text() for name in ['anton', 'space-grotesk'])
html = html.split('<!-- Font licenses')[0].rstrip() + '\n<!-- Font licenses\n' + licenses + '\n-->\n'
assert len(html.encode()) < 512 * 1024, 'Inline preview exceeds task md limit'
page.write_text(html)
