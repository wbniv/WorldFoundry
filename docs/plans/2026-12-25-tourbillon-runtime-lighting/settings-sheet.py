"""The Phase 2 settings sheets as the TV's Level Settings form would show them: settings-sheet.html and .png.

    python3 docs/plans/2026-12-25-tourbillon-runtime-lighting/settings-sheet.py

A replica, not a capture. The sizes and colours are the form's own (runtime_property_ui.cc, build()), and the rows
are read from tourbillonsettings.oas once they are there, so the picture cannot drift from the schema.
"""
import html
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
OAS = HERE.parents[2]/'wfsource/source/oas/tourbillonsettings.oas'
SHADERS = 'Plain|Phong|Cel|Watercolor|Blinn-Phong|GGX|Brushed'
# (label, widget, choices or (low, high), default, help). Used until the schema has the sheets.
SHEETS = {
    'Metal': [
        ('Metal', 'choice', 'Painted light|Painted in code|Runtime light', 0, 'Whose light is in the pictures. Runtime light has none, so only the shaders below light it'),
        ('Rings', 'choice', SHADERS, 0, 'How the three rings answer the light. Plain is how they ship'),
        ('Wheels', 'choice', SHADERS, 0, 'How the gears and the balance wheel answer the light'),
        ('Base and arms', 'choice', SHADERS, 0, 'How the base, its arms and their caps answer the light'),
        ('Dial', 'choice', SHADERS, 0, 'How the dial answers the light'),
    ],
    'Highlights': [
        ('Highlight strength', 'slider', (0, 200), 100, 'Per cent (needs Blinn-Phong, GGX or Brushed)'),
        ('Highlight size', 'slider', (5, 100), 35, 'Small is polished, large is satin (needs Blinn-Phong, GGX or Brushed)'),
        ('Brushed stretch', 'slider', (0, 100), 70, 'How far a highlight spreads across the grain (needs Brushed)'),
        ('Grain', 'choice', 'As made|Crossways', 0, 'As made runs along the rings and round the wheels (needs Brushed)'),
        ('Metal colour', 'slider', (0, 100), 70, 'How much a highlight takes the colour of the metal (needs Blinn-Phong, GGX or Brushed)'),
        ('Steady small parts', 'switch', None, 1, 'Widen highlights on small and distant parts so they do not flicker (needs Blinn-Phong, GGX or Brushed)'),
        ('Cel bands', 'slider', (2, 8), 3, 'Steps of light (needs Cel)'),
        ('Watercolor wash', 'slider', (0, 100), 100, 'Per cent (needs Watercolor)'),
    ],
}
RAIL = ['Clock', 'Time', 'Night sky', 'Metal', 'Highlights', 'Display']


def from_schema():
    text, sheets, now = OAS.read_text(), {}, None
    for line in text.splitlines():
        if m := re.search(r'PROPERTY_SHEET_HEADER\(([^,]+),', line):
            now = m[1] if m[1] in SHEETS else None
            if now:
                sheets[now] = []
        elif 'PROPERTY_SHEET_FOOTER' in line:
            now = None
        elif now and (m := re.search(r'TYPEENTRYINT32\(([^,]+),([^,]*),(-?\d+),(-?\d+),(-?\d+),"([^"]*)",([A-Z_|]+),"([^"]*)"', line)):
            key, label, low, high, default, choices, show, text_ = m.groups()
            kind = 'slider' if 'SLIDER' in show else 'switch' if 'CHECKBOX' in show else 'choice'
            sheets[now].append((label or key, kind, choices or (int(low), int(high)), int(default), text_))
    return sheets if set(sheets) == set(SHEETS) else SHEETS


def box(x, y, w, h, colour):
    return f'<i style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;background:#{colour}"></i>'


def words(x, y, size, text, colour='f1f2e4', weight=400, right=False):
    side = f'right:{1920-x}px' if right else f'left:{x}px'
    return f'<b style="{side};top:{y-size*.68:.0f}px;font-size:{size}px;color:#{colour};font-weight:{weight}">{html.escape(text)}</b>'


def form(sheet, rows, first, focus):
    out = [box(0, 0, 1920, 1080, '061014'), box(180, 110, 1560, 820, '142d25'), words(225, 165, 46, 'Triple-axis Tourbillon', weight=600)]
    for i, name in enumerate(RAIL):
        y = 240+i*85
        out.append(box(225, y, 330, 68, '35563f' if name == sheet else '233e31'))
        if name == sheet:
            out.append(box(225, y, 8, 68, 'efce83'))
        out.append(words(243, y+34, 36, name))
    y = 240
    for n, (label, kind, choices, value, _) in enumerate(rows[first:], first):
        h = 128 if kind == 'slider' else 85
        if y+h > 765:
            break
        out.append(box(600, y, 1080, h-12, '497b51' if n == focus else '233e31'))
        if kind == 'slider':
            low, high = choices
            x, cy, f = 630, y+62, (value-low)/(high-low)
            out += [words(618, y+28, 36, f'{label}: {value}'), box(x, cy-2, 1000, 4, '8aab8a'), box(x, cy-2, 1000*f, 4, 'e4efd9'),
                    words(x, y+96, 28, str(low)), words(x+1000, y+96, 28, str(high), right=True), box(x+1000*f-7, cy-12, 14, 24, 'efce83')]
        else:
            out.append(words(618, y+36, 36, label))
        if kind == 'choice':
            out += [box(1100, y+10, 560, h-32, '5d7d66'), box(1102, y+12, 556, h-36, '102621'), words(1116, y+36, 36, choices.split('|')[value])]
            out.append(f'<s style="left:1618px;top:{y+31}px"></s>')
        if kind == 'switch':
            out += [box(1520, y+19, 76, 34, '68aa72' if value else '5d6b63'), box(1566 if value else 1524, y+23, 26, 26, 'f4f6ee'), words(1612, y+36, 36, 'On' if value else 'Off')]
        y += h
    out += [words(1680, 222, 28, f'{focus+1} / {len(rows)}', 'cbd4ba', right=True), words(225, 806, 28, rows[focus][4], 'cbd4ba'),
            words(225, 850, 28, 'Up / down: select   Left / right: change   A: open list', 'ffdd99')]
    return '<div>'+''.join(out)+'</div>'


def main():
    sheets = from_schema()
    metal, shine = sheets['Metal'], sheets['Highlights']
    views = [('Metal: whose pictures, and a shader for each group of parts', form('Metal', metal, 0, 1)),
             ('Highlights: the numbers that shape the look', form('Highlights', shine, 0, 0)),
             ('Highlights, scrolled to the end', form('Highlights', shine, max(0, len(shine)-4), len(shine)-1))]
    page = '''<!doctype html><meta charset="utf-8"><title>Tourbillon settings sheets, replica</title><style>
body{margin:0;background:#0d0f14;color:#e8e6df;font:22px system-ui,sans-serif;width:1500px;padding:20px}
section{position:relative;height:640px;margin-bottom:14px} h2{font-size:22px;margin:0 0 8px;font-weight:500}
div{position:absolute;width:1920px;height:1080px;transform:scale(.68);transform-origin:0 0;clip-path:inset(90px 160px 130px 160px);margin:-60px 0 0 40px;font-family:"Noto Sans","DejaVu Sans",sans-serif}
i,b,s{position:absolute;white-space:nowrap} s{border:10px solid transparent;border-top-color:#e4efd9}
</style>'''+''.join(f'<section><h2>{html.escape(t)}</h2>{v}</section>' for t, v in views)
    (HERE/'settings-sheet.html').write_text(page+'\n')
    chrome = shutil.which('google-chrome') or shutil.which('chromium')
    with tempfile.TemporaryDirectory(dir=Path.home()/'tmp') as work:
        subprocess.run([chrome, '--headless=new', f'--user-data-dir={work}', '--hide-scrollbars', '--window-size=1540,1980',
                        f'--screenshot={work}/s.png', f'file://{HERE}/settings-sheet.html'], check=True, capture_output=True, timeout=60)
        shutil.copy(f'{work}/s.png', HERE/'settings-sheet.png')


if __name__ == '__main__':
    main()
