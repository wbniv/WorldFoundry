"""Pass a directory of cached RKD Studies HTML chapters (named by final URL slug).
urls contains the chapter URLs in the RKD contents page, one per line.
"""
import csv
import json
import re
import sys
from pathlib import Path

from bs4 import BeautifulSoup

cache = Path(sys.argv[1])
rows = []
for url in (cache / 'urls').read_text().splitlines():
    page = BeautifulSoup((cache / (Path(url).name + '.html')).read_bytes(), 'lxml')
    for card in page.select('.media.thumbnail'):
        fields = [' '.join(i.split()) for i in card.stripped_strings]
        if fields[0] == 'Piet Mondriaan':
            fields.insert(0, '')
        no, maker, description, *location = fields
        title, _, date = description.rpartition(', ')
        if not re.search(r'\d{4}', date) or not title:
            title, date = description, ''
        medium = 'oil on canvas' if no in {'A683', 'A687', 'B323'} else ''
        rows.append([no, maker, title, date, medium, ' '.join(location),
                     card.img['data-permalink'], card.img['src'], url])

def order(row):
    m = re.match(r'([A-Z]+)(\d+)', row[0])
    return (m[1], int(m[2])) if m else ('Z', 0)

rows.sort(key=order)
with open('works.csv', 'w') as out:
    writer = csv.writer(out, lineterminator='\n')
    writer.writerow('number maker title date medium location record image chapter'.split())
    writer.writerows(rows)
Path('works.js').write_text('const works = ' + json.dumps(rows, ensure_ascii=False, indent=1))
print(len(rows),len(set(r[6] for r in rows)))
