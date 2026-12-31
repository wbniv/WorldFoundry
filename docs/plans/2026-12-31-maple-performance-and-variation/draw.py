"""Render the cast1 traces and the proposed wind controls with ReportLab and Poppler."""
import json
from pathlib import Path
from subprocess import run
from tempfile import TemporaryDirectory

from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parents[1] / 'diagnostics/2026-12-31-maple/measurements.js'
runs = json.loads(SOURCE.read_text().removeprefix('const runs = ').strip().removesuffix(';'))
for weight in ('Regular', 'Bold', 'Black'):
    pdfmetrics.registerFont(TTFont(weight, f'/usr/share/fonts/truetype/lato/Lato-{weight}.ttf'))

ink, panel, rule, paper, muted, mint, gold, autumn, clay = map(HexColor, (
    '#102C2B', '#1A3C39', '#42615B', '#FFFBEC', '#C0D0C6', '#94E2C1',
    '#FFCB72', '#FF8355', '#833E2F'))


def rect(x, y, w, h, col):
    c.setFillColor(col)
    c.rect(x, height-y-h, w, h, fill=1, stroke=0)


def label(x, y, text, size=21, col=paper, font='Bold', align='left'):
    c.setFont(font, size)
    c.setFillColor(col)
    {'left': c.drawString, 'right': c.drawRightString,
     'center': c.drawCentredString}[align](x, height-y, text)


def line(points, width, col):
    path = c.beginPath()
    path.moveTo(points[0][0], height-points[0][1])
    for x, y in points[1:]:
        path.lineTo(x, height-y)
    c.setStrokeColor(col)
    c.setLineWidth(width)
    c.drawPath(path)


def traces():
    label(34, 43, 'CAST1    /    MOVING CAMERA', 18, mint, 'Black')
    label(1166, 43, 'Garden   ·   Autumn   ·   Mipmapping on', 21, muted, align='right')
    for left, key, title, duration, colour, note in (
        (22, 'pond-filter', 'Pond drift', 60, mint, 'Two laps averaged by camera position'),
        (610, 'grid-filter', 'Growth tour', 120, gold, 'One lap through the expanding crown'),
    ):
        data = runs[key]['on']
        assert len(data['counts']) == duration-4
        rect(left, 70, 568, 378, panel)
        label(left+25, 112, title, 30, paper, 'Black')
        label(left+542, 112, f"{data['fps']:.2f} FPS", 29, colour, 'Black', 'right')
        label(left+25, 145, note, 20, muted, 'Regular')

        def x(t):
            return left+64+t*466/duration

        def y(fps):
            return 352-fps*2.9

        for start in ([10, 37] if duration == 60 else [50, 76]):
            rect(x(start), y(60), x(5)-x(0), y(0)-y(60), clay)
        for fps in (0, 20, 30, 45, 60):
            label(left+51, y(fps)+6, str(fps), 17, muted, align='right')
            line([(x(0), y(fps)), (x(duration), y(fps))], 1.6 if fps == 30 else .8,
                 muted if fps == 30 else rule)
        for t in range(0, duration+1, duration//4):
            label(x(t), 378, f'{t} s', 18, muted, align='center')
        points = [(x(t+edge), y(v)) for t, v in enumerate(data['counts'], 2) for edge in (0, 1)]
        line(points, 4, colour)
        label(left+25, 422, 'Lowest matched 5 s', 21)
        label(left+542, 422, f"{data['low']:.1f} FPS", 24, colour, 'Black', 'right')
    rect(35, 474, 19, 19, clay)
    label(66, 491, 'Five-second windows to replay', 20)
    label(1166, 491, 'Each trace omits 2 s at both ends of the lap.', 20, muted, 'Regular', 'right')


def wind():
    label(34, 43, 'PROPOSAL    /    WIND AT MATURITY', 18, mint, 'Black')
    label(1165, 43, 'Level settings mockup', 20, muted, align='right')
    rect(26, 70, 579, 420, panel)
    c.setLineCap(1)
    c.setLineJoin(1)
    for path, size in [
        ([(203, 430), (236, 419), (262, 397), (248, 357), (260, 318), (301, 280)], 23),
        ([(248, 409), (311, 430), (369, 433)], 12),
        ([(241, 413), (223, 423), (141, 433)], 9),
        ([(264, 405), (286, 431), (304, 440)], 9),
        ([(267, 317), (213, 302), (177, 271)], 16),
    ]:
        line(path, size, mint)
    for path, size in [
        ([(301, 280), (335, 246), (328, 208), (365, 169), (424, 153)], 12),
        ([(328, 215), (286, 184), (298, 137)], 8),
        ([(177, 271), (140, 238), (104, 223)], 10),
        ([(140, 237), (151, 205), (134, 175)], 6),
        ([(330, 248), (387, 235), (435, 202), (488, 203)], 8),
        ([(384, 237), (411, 253), (478, 243)], 6),
        ([(284, 185), (237, 191), (196, 158)], 6),
    ]:
        line(path, size, gold)
    for x, y, colour in [(104, 223, gold), (132, 171, autumn), (193, 159, gold),
                         (236, 190, autumn), (301, 137, autumn), (364, 167, gold),
                         (420, 149, autumn), (488, 199, autumn), (478, 241, gold)]:
        c.saveState()
        c.translate(x, height-y)
        c.rotate((x % 72)-36)
        for angle in range(-60, 61, 30):
            c.saveState()
            c.rotate(angle)
            line([(0, height), (0, height-24+abs(angle)*.13)], 9, colour)
            c.restoreState()
        c.restoreState()
    for x, y in [(177, 271), (301, 280)]:
        for radius, colour in [(11, paper), (6, ink)]:
            c.setFillColor(colour)
            c.circle(x, height-y, radius, fill=1, stroke=0)
    line([(313, 281), (360, 309), (384, 309)], 1.6, paper)
    label(395, 303, 'Fixed joint', 22)
    label(395, 329, 'Zero sway', 20, muted, 'Regular')
    label(57, 116, 'Flexible tips', 23, gold, 'Black')
    label(568, 400, 'Trunk and roots', 23, mint, 'Black', 'right')
    label(568, 472, 'Growth still changes both parts.', 19, muted, 'Regular', 'right')

    rect(629, 70, 545, 420, panel)
    label(656, 114, 'Tree', 29, paper, 'Black')
    label(1146, 113, 'Bamboo Tipper and Pond', 19, muted, align='right')
    for i, (name, value) in enumerate([('Leaf colour', 'Autumn'), ('Leaf sprays', 'On'),
                                        ('Sway', 'On'), ('Wind motion', 'Crown only'),
                                        ('Sway strength', 'Gentle')]):
        active = i == 3
        top = 133+i*55
        rect(645, top, 514, 52, gold if active else ink)
        label(662, top+34, name, 22, ink if active else paper)
        label(1139, top+34, '‹   '+value+'   ›' if active else value,
              22, ink if active else mint, 'Black', 'right')
    label(656, 448, 'Compare with Whole tree at the same age.', 20, paper, 'Regular')
    label(656, 474, 'Keep the clock and camera moving.', 20, muted, 'Regular')


with TemporaryDirectory() as temp:
    for draw, height in ((traces, 520), (wind, 516)):
        pdf = Path(temp) / (draw.__name__+'.pdf')
        c = Canvas(str(pdf), pagesize=(1200, height))
        rect(0, 0, 1200, height, ink)
        draw()
        c.save()
        run(['pdftoppm', '-png', '-singlefile', '-r', '96', str(pdf), str(HERE/draw.__name__)],
            check=True)
