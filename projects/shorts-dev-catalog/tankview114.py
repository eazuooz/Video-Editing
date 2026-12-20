"""Read the two Unity cameras in screen order before projection, lighting QA and labels."""
from PIL import Image, ImageDraw
import guide114 as guide
from guide114 import INK, PAPER, GOLD, MINT, label
import score114 as score


def upright(rgb):
    if rgb.size!=(1080,1080) or rgb.mode!='RGB':
        raise ValueError('Expected a two-camera RGB capture')
    out = Image.new('RGB',rgb.size)
    for y in (0,540):
        panel = rgb.crop((0,y,1080,y+540))
        out.paste(panel.transpose(Image.Transpose.FLIP_TOP_BOTTOM),(0,y))
    return out


def plate(rgb,log):
    """Probe the pink plate away from the pearl, first in the physical file, then in screen space."""
    if log['panel']!=0 or log['camera']!='tank':
        raise ValueError('Expected the tank camera first')
    x,y = map(round,log['switchXY'])
    x += 31
    if not (0<=x<1080 and 0<=y<540):
        raise ValueError('Switch outside camera')
    def pink(pixel):
        r,g,b = pixel
        return r>=210 and 75<=g<=195 and 95<=b<=175
    return (pink(rgb.getpixel((x,y))),pink(rgb.getpixel((x,539-y))))


def screen(raw,pair):
    if len(pair)!=2 or pair[1]['panel']!=1 or pair[0]['frame']!=pair[1]['frame']:
        raise ValueError('Camera order or frame mismatch')
    rgb = upright(raw)
    if plate(raw,pair[0])!=(False,True) or plate(rgb,pair[0])!=(True,False):
        raise ValueError('Unexpected camera orientation or plate colour')
    return rgb


def signed(text):
    # Malgun Gothic Bold has no U+2212. Use its full-width subtraction bar in expressions.
    return text.replace(' − ',' － ').replace('−','-')


def titles(row,lang='ko'):
    return tuple(map(signed,guide.titles(row,lang)))


def panel(rgb,row,pair,lang='ko'):
    """Input is the screen-space image. Never transpose guide text or reorder the cameras."""
    if plate(rgb,pair[0])!=(True,False):
        raise ValueError('Read the native frame through screen() first')
    if row['view']!=3:
        out = guide.panel(rgb,row,pair,lang)
        # In the missed case the bulb partly hides the pearl at the second endpoint.
        # Point to the measured depth in the margin without painting over the bulb.
        if row['view']==6 and row['time'] in (2.,3.):
            draw = ImageDraw.Draw(out)
            x,y = pair[1]['pictureXY']
            x,y = round(60+.8*x),round(552+.8*y)
            draw.polygon([(x+50,y),(x+82,y-15),(x+82,y+15)],fill=GOLD)
            label(draw,x+201,y,'끝점' if lang=='ko' else 'End',GOLD,36,148)
        return out
    if [(r['id'],r['tick'],r['camera']) for r in pair]!=[
            (row['id'],row['tick'],score.camera(row,k)[-1]) for k in (0,1)]:
        raise ValueError('Speed diagram and tank pose disagree')
    out = Image.new('RGB',(984,984),INK)
    draw = ImageDraw.Draw(out)
    for j,heading in enumerate(titles(row,lang)):
        native = rgb.crop((0,540*j,1080,540*(j+1)))
        out.paste(native.resize((864,432),Image.Resampling.LANCZOS),(60,60+492*j))
        label(draw,492,28+492*j,heading,chip=False)
    if row['id']>12:
        x,y = pair[0]['pictureXY']
        x,y = round(60+.8*x)+49,max(112,round(60+.8*y))
        d = 1 if score.state(row)['speed']>0 else -1
        draw.line((x,y-43*d,x,y+21*d),fill=GOLD,width=8)
        draw.polygon([(x-16,y+17*d),(x+16,y+17*d),(x,y+44*d)],fill=GOLD)
    for k in range(-2,5):
        x,_ = score.project(row,1,k-1,0)
        label(draw,round(60+.8*x),844,str(k),MINT if k==1 else PAPER,35,72)
    label(draw,492,617,'한 걸음당 칸 수' if lang=='ko' else 'Squares per step',MINT,36)
    return out
