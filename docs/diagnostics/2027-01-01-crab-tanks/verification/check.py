"""Check the archived, unscaled renders and the native Director readings."""
from pathlib import Path

from PIL import Image, ImageChops, ImageStat

root = Path(__file__).parent
for line in (root/'positions.txt').read_text().splitlines():
    name, *values = line.split()
    crab, cap, edge, power = map(float, values)
    level = 0 if 'quiet' in name else .5 if 'half' in name else 1
    assert abs(cap - (1.2 + 2.7*level)) < .001
    assert abs(crab - cap + .066516) < .001 and abs(edge-cap) < .001
    assert abs(power - (0 if name=='spill-off' else .2+.8*level)) < .001


def read(folder, name):
    with Image.open(root/folder/(name+'.png')) as image:
        assert image.size == (1280,720)
        return image.convert('RGB')


for folder in ('native','blender'):
    for angle in ('front','side'):
        for fill in ('quiet','half','full'):
            read(folder, f'fiddler-{fill}-{angle}')
    on = read(folder,'fiddler-full-front')
    off = read(folder,'spill-off')
    for column in range(8):
        x = 640 + (column*2-7)*65
        sample = (x-18,603,x+18,640)
        assert sum(ImageStat.Stat(on.crop(sample)).mean) > sum(ImageStat.Stat(off.crop(sample)).mean)+10
    if folder == 'native':
        # Below the sill, removing the floor's receive flag removes all Point spill.
        diff = ImageChops.difference(off, read(folder,'receiver-off'))
        assert diff.crop((0,605,1280,720)).getbbox() is None
    print(folder, 'six matched views and eight lit bases verified')
