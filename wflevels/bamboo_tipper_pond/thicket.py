"""Paint two cutout azalea silhouettes for overlapping groups at the garden edge."""
import math
from pathlib import Path
from random import Random

from PIL import Image, ImageDraw

rng = Random(104)
image = Image.new('RGBA', (256, 256), (42, 69, 34, 0))
pen = ImageDraw.Draw(image)
for band in (0, 128):
    for i in range(22):
        x = rng.randint(25, 230)
        y = 116 - math.sqrt(1 - ((x-128)/128)**2)*rng.uniform(34, 94)
        pen.line((128, band+125, x, band+y), (70, 55, 32), 3)
    # Smaller, brighter sprays catch light along the crown.
    for layer in range(4):
        for i in range(45):
            x = rng.randint(23, 232)
            y = 111 - math.sqrt(1 - ((x-128)/128)**2)*rng.uniform(8, 34 + 18*layer)
            light = rng.uniform(.6, .96) * (1.25 - y/175)
            pen.ellipse((x-15, band+y-9, x+15, band+y+8), (20, 46, 30))
            for leaf in range(70):
                a = rng.uniform(0, math.tau)
                r = math.sqrt(rng.random())
                u, v = x + 18*r*math.cos(a), y + 11*r*math.sin(a)
                shade = light * rng.uniform(.63, 1.45) * (1.15 - .36*math.sin(a))
                rgb = tuple(int(c*shade) for c in ((64, 116, 53) if band else (92, 129, 39)))
                pen.ellipse((u-2, band+v-1, u+2, band+v+1), rgb)
image.save(Path(__file__).with_name('thicket.tga'))
