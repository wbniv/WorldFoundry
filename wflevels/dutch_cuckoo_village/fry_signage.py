"""Draw Vleminckx-inspired signage into the spare house-atlas cells.

Menu prices follow customer photographs listed in the level plan; they are a
snapshot, not a claim about today's prices. Run with Pillow to refresh the
checked-in atlas, or call paint_signage from house_textures.build_atlas.
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
BOLD = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
SERIF = '/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'

def font(size, path=FONT):
    return ImageFont.truetype(path, size)

def paint_signage(atlas):
    cream=(249,247,236); red=(121,34,34); ink=(30,29,28)
    def tile():
        im=Image.new('RGB',(256,256),cream)
        d=ImageDraw.Draw(im)
        d.rectangle((8,8,247,247),outline=red,width=2)
        return im,d
    def centre(d,y,text,size,color=ink,path=BOLD):
        f=font(size,path); d.text((128,y),text,font=f,fill=color,anchor='mt')
    sign,d=tile()
    centre(d,20,'HOMEMADE FRIES',21,red,SERIF)
    centre(d,55,'ANNO 1887',19,red,SERIF)
    centre(d,84,'VLEMINCKX',28,red,SERIF)
    centre(d,130,'SAUSMEESTERS',18,red,SERIF)
    centre(d,165,'VEGETARIAN',17,red,SERIF)
    centre(d,195,'PRICE NOT INCLUDES SAUS',11,red,SERIF)
    sizes,d=tile()
    centre(d,18,'FRITES',25,red,SERIF)
    centre(d,53,'ZONDER SAUS',15,ink,BOLD)
    for y,label,price in [(91,'KLEIN','€3.90'),(128,'MIDDEL','€4.90'),(165,'GROOT','€5.90'),(202,'BAKJE','€5.40')]:
        d.text((24,y),label,font=font(15,BOLD),fill=ink)
        d.text((224,y),price,font=font(15,BOLD),fill=red,anchor='ra')
    sauces,d=tile()
    centre(d,12,'SAUS',24,red,SERIF)
    centre(d,44,'1x €1.10   2x €1.60',14,red,BOLD)
    names=['FRIES SAUCE','MAYONNAISE','KETCHUP','CURRY KETCHUP','SATAY','SAMBAL','JOPPIE','PICCALILLY','APPLE SAUCE','SPECIAL CURRY','SPECIAL KETCHUP','OORLOG','BELGIAN MAYO','SAMURAI','AMERICAN','TARTAR','ANDALOUSE','HANNIBAL','COCKTAIL','GARLIC','MUSTARD','SPICY KETCHUP','BARBECUE']
    for i,name in enumerate(names):
        col=i//12; row=i%12
        d.text((17+117*col,76+row*13),f'{i+1:02} {name}',font=font(8,BOLD),fill=ink)
    hours,d=tile()
    centre(d,20,"7 DAYS OPEN",22,red,BOLD)
    for y,label in enumerate(['MON-WED  11-19','THURSDAY 11-20','FRI-SUN  11-19']):
        centre(d,75+y*45,label,15,ink,BOLD)
    for i,im in enumerate((sign,sizes,sauces,hours),start=10):
        atlas.paste(im,((i%4)*256,(i//4)*256))

if __name__=='__main__':
    path=HERE/'houses-atlas.png'
    image=Image.open(path).convert('RGB')
    paint_signage(image)
    image.save(path,optimize=True)
