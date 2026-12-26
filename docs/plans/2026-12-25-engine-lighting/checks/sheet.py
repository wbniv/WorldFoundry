"""The plan's engine pictures, laid out with their names. Without an argument it writes engine.png beside the sketch.

    python3 sheet.py shoot     (linux-test container) the pictures
    python3 sheet.py
"""
import subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
root = Path(__file__).resolve().parents[4]
sky = root / 'build-docker/tourbillon-captures/sky'
METAL = 'Metal=2,Rings=6,Wheels=6,Base and arms=6,Dial=6,Time of day=2'
CELLS = (('A sun, as today', 'Lighting=1'), ('Distance 0: a close lamp', 'Lighting=1,Lamp distance=0'), ('Distance 0, Spread 35: a spot', 'Lighting=1,Lamp distance=0,Spread=35'),
         ('Distance 0, Lamp shape Strip', 'Lighting=1,Lamp distance=0,Lamp shape=1'), ('Ring shadows Off, the sun from the right', 'Lighting=1,Turn=75'),
         ('Ring shadows On, the same moment', 'Lighting=1,Turn=75,Ring shadows=1'))
if sys.argv[1:] == ['shoot']:
    jobs = [f'engine-{n}=10:08:27.0,{METAL},{rows}' for n, (_, rows) in enumerate(CELLS)]
    runs = [subprocess.Popen(['xvfb-run', '-a', sys.executable, str(root / 'wflevels/triple_axis_tourbillon/capture_sky.py'), *jobs[i::3]]) for i in range(3)]
    sys.exit(any([r.wait() for r in runs]))
width, height, bar = 800, 450, 30
page = Image.new('RGB', (2 * width + 6, 3 * (height + bar)), (14, 15, 20))
pen, font = ImageDraw.Draw(page), ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 19)
for n, (label, _) in enumerate(CELLS):
    x, y = n % 2 * (width + 6), n // 2 * (height + bar)
    pen.text((x + 8, y + 4), label, (235, 235, 225), font)
    page.paste(Image.open(sky / f'engine-{n}.png').convert('RGB').resize((width, height), Image.LANCZOS), (x, y + bar))
page.save(Path(__file__).resolve().parents[1] / 'engine.png', optimize=True)
