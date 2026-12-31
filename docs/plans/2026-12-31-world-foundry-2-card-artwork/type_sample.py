"""Use the actual menu font outlines so the proof is portable and offline."""
from pathlib import Path
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont

here = Path(__file__).resolve().parent
fonts = here.parents[2] / 'wfsource/fonts/atkinson-hyperlegible-next'
art = ['''<svg xmlns="http://www.w3.org/2000/svg" width="780" height="400" viewBox="0 0 780 400">
<title>Atkinson Hyperlegible Next distinguishes capital I, lowercase l, one, O and zero</title>
<rect width="780" height="400" fill="#132a30"/>
<rect x="62" y="252" width="656" height="89" rx="10" fill="#285349"/>
<path d="M59 202H719" stroke="#77909d" stroke-dasharray="4 6"/>''']


def label(t, x, y, size, color):
    scale = size / font['head'].unitsPerEm
    for c in t:
        glyph = glyphs[font.getBestCmap()[ord(c)]]
        pen = SVGPathPen(glyphs)
        glyph.draw(pen)
        if c != ' ':
            art.append(f'<path transform="translate({x} {y}) scale({scale} {-scale})" '
                       f'fill="{color}" d="{pen.getCommands()}"/>')
        x += glyph.width * scale


font = TTFont(fonts / 'AtkinsonHyperlegibleNext-SemiBold.ttf')
glyphs = font.getGlyphSet()
label('I l 1', 92, 201, 167, '#f2ede6')
label('O 0', 414, 201, 167, '#ffd598')
label('Level Settings', 96, 311, 41, '#f2ede6')
label('01', 621, 311, 41, '#83edc4')
art.append('</svg>')
(here / 'readable-menus.svg').write_text('\n'.join(art) + '\n')
