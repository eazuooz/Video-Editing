"""Episode 113. Keep the complete Unity camera visible between the two legend bands."""
from PIL import Image,ImageDraw
from layout100 import text,white,gold,mint
from score113 import bands,require

BORDER='#0b202e'
BLUE='#133a49'
AMBER='#362c24'


def panel(image,row):
    require(image.size==(1080,1080),'Uncropped basin required')
    result=Image.new('RGB',(984,984),BORDER)
    result.paste(image.convert('RGB').resize((864,864),Image.Resampling.LANCZOS),(60,60))
    draw=ImageDraw.Draw(result)
    for y,line in zip((0,924),bands(row),strict=True):
        count=len(line)
        require(count==len(row['panels']),'Legend count')
        w=984//count
        for side,s in enumerate(line):
            x=side*w
            bg=AMBER if side else BLUE
            color=gold if side else mint if count==2 or not y else white
            draw.rectangle((x+2,y+2,x+w-3,y+57),fill=bg)
            require(text(draw,x+w//2,y+30,s,42,color,w-44)>=37,('Measure again',s))
    return result
