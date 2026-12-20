"""Episode 103. Compare two pixels from a single frame, with no change of exposure."""
from PIL import Image, ImageStat, ImageDraw
from guide103 import WHITE, GOLD, MINT, INK
from guide100 import put
from select103 import SCALE, STEP, VIEW, LOWER_Y, CUTS
from hashlib import sha256


def screen_points(cut):
    x,y,w,h=cut['viewport']
    if cut['viewport']!=VIEW:
        raise ValueError('Check the HUD and probes again for this camera crop')
    out=[]
    for u,v in cut['probes']:
        # Map the centre of the native pixel, leaving a 60 px border on each side.
        a,b=(round(60+(u-x+.5)*864/w-.5),round(60+(v-y+.5)*864/h-.5))
        if not (85<=a<899 and 85<=b<899):
            raise ValueError('Point too close to the crop')
        out.append((a,b))
    if len(out)!=2 or out[0][0]!=out[1][0] or out[1][1]-out[0][1]<78:
        raise ValueError('Compare clear sky on one vertical')
    return out


def indices(name,cut):
    page,left,right=CUTS[name]
    pts=[page*SCALE+i*STEP for i in range(left,right)]
    if cut['pts']!=pts or cut['probes']!=[[1180,230],[1180,LOWER_Y[name]]]:
        raise ValueError('Repeat the review for the new flight or changed frame times')
    return [i for i in range(len(pts)) for _ in (0,1)]


def stamp_draw(image,points):
    draw=ImageDraw.Draw(image)
    for radius,fill,line in [(23,INK,10),(21,WHITE,5)]:
        x,y=points[0]
        draw.ellipse((x-radius,y-radius,x+radius,y+radius),outline=fill,width=line)
    x,y=points[1]
    corners=[(x,y-24),(x+24,y),(x,y+24),(x-24,y),(x,y-24)]
    for width,colour in [(12,INK),(6,GOLD)]:
        draw.line(corners,colour,width=width,joint='curve')


def panel(rgb,name,cut,index):
    clock=indices(name,cut)
    if not 0<=index<len(clock)//2 or rgb.mode!='RGB' or rgb.size!=(1920,1080):
        raise ValueError('Source dimensions or frame range')
    if sha256(rgb.tobytes()).hexdigest()!=cut['fullFrameHashes'][index]:
        raise ValueError('Review applies to different pixels')
    measured=[list(ImageStat.Stat(rgb.crop((u-4,v-4,u+5,v+5))).median) for u,v in cut['probes']]
    if measured!=cut['probeMedian9x9'][index]:
        raise ValueError('Different sky samples')
    x,y,w,h=cut['viewport']
    crop=rgb.crop((x,y,x+w,y+h))
    if sha256(crop.tobytes()).hexdigest()!=cut['pixels'][index]:
        raise ValueError('Changed source crop')
    picture=Image.new('RGB',(984,984),INK)
    picture.paste(crop.resize((864,864),Image.Resampling.LANCZOS),(60,60))
    draw=ImageDraw.Draw(picture)
    put(draw,(492,30),'커벌 스페이스 프로그램',MINT,36,864)
    if name=='G2' or (name=='G3' and index<len(clock)//2-12):
        stamp_draw(picture,screen_points(cut))
    if name=='G2':
        put(draw,(492,952),'흰 원과 노란 마름모 안을 비교해 보세요',WHITE,34,864)
    return picture
