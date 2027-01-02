"""Check the printed zForth, physical dimensions and colour samples of the A3 guide."""
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory

from PIL import Image

from mailboxes import NAMES, BRANCH_WEIGHT, TREE_AGE

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'swarming-poster'))
import zfhost


def check_forth(text, directory):
    assert not re.search(r'\b\d+\s+(?:read|write)-mailbox|\bCell \d+',text)
    code = re.search(r': m-age-ramp\s+.*?BRANCH_WEIGHT write-mailbox',text,re.S).group()
    assert 'TREE_AGE read-mailbox' in code
    definitions,fragment = code.rsplit(';',1)
    assert 'T_SHOOTS @ T_BRANCHES @ stage-ramp' in fragment
    assert 'T_BRANCHES @ T_CROWN @ stage-ramp -' in fragment
    controls = dict(re.findall(r'(T_SHOOTS|T_BRANCHES|T_CROWN)\s+(\d+) s',text))
    assert list(controls)==['T_SHOOTS','T_BRANCHES','T_CROWN']
    zfhost.BIN = directory/'zf_host'
    host = zfhost.Host()
    try:
        for cell,name in NAMES.items():
            assert host.eval(f': {name} {cell} ;')=='ok'
        assert host.eval(' '.join(definitions.split())+' ;')=='ok'
        # Reserve a full cell for each setting, then change the inputs
        # without recompiling the extracted Forth.
        for name in controls:
            assert host.eval(f'here 0 ,j constant {name}')=='ok'
        for times in [tuple(map(int,controls.values())),(1,20,45),(19,44,89),(19,20,45),(10,30,75)]:
            for name,t in zip(controls,times,strict=True):
                assert host.eval(f'{t} {name} !')=='ok'
            start,peak,end = times
            for age in range(121):
                host.write(TREE_AGE,age)
                assert host.eval(' '.join(fragment.split()))=='ok'
                expected = max(0,min((age-start)/(peak-start),(end-age)/(end-peak)))
                assert abs(host.read(BRANCH_WEIGHT)-expected)<1e-5, (times,age)
    finally:
        host.close()


def luminance(rgb):
    def linear(c):
        return c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4
    r,g,b = (linear(v/255) for v in rgb)
    return .2126*r+.7152*g+.0722*b


def check_print(pdf, text, directory):
    # At 144 dpi one PDF point is two pixels. Use the actual rendered fills.
    subprocess.run(['pdftoppm','-r','144','-singlefile','-png',pdf,directory/'page'],check=True)
    page = Image.open(directory/'page.png').convert('RGB')
    assert page.size==(2382,1684), page.size
    colours = re.findall(r'#[A-F0-9]{6}',text)
    assert 'sRGB' in text and len(colours)==12
    for i,code in enumerate(colours):
        row,col = divmod(i,3)
        x,y = 807+121*col,151+92*row
        # Check the square corners and the uninterrupted band between labels.
        for dx,dy in [(1,1),(120,1),(1,56),(120,56),(60,29)]:
            pixel = page.getpixel((2*(x+dx),2*(y+dy)))
            assert all(abs(a-b)<=1 for a,b in zip(pixel,bytes.fromhex(code[1:]))), code
        # Sample the solid ink in both lines of type on the rendered block.
        for top,bottom in [(8,26),(31,49)]:
            region = page.crop((2*(x+7),2*(y+top),2*(x+110),2*(y+bottom)))
            fg = max(region.getcolors(65536),key=lambda p:abs(sum(p[1])-sum(pixel)))[1]
            dark,light = sorted((luminance(pixel),luminance(fg)))
            assert (light+.05)/(dark+.05)>=4.5, (code,fg)
    # Measure between the two blade marks, then the two petiole marks.
    for start,end in [((38,167),(236,167)),((172,306),(172,405))]:
        for x,y in (start,end):
            assert min(page.getpixel((2*x+u,2*y+v))[0] for u in (-1,0,1)
                       for v in (-1,0,1))<150, (x,y)


if __name__=='__main__':
    pdf = HERE/'japanese-maple-a3.pdf'
    text = subprocess.check_output(['pdftotext','-raw',pdf,'-'],text=True)
    assert text.count('\f')==1
    with TemporaryDirectory() as tmp:
        check_forth(text,Path(tmp))
        check_print(pdf,text,Path(tmp))
    print('One A3 page, 12 sRGB swatches, leaf dimensions and five zForth timing schedules verified.')
