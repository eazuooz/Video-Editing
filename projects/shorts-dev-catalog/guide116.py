"""Reading marks anchored to native projections and recovered shader positions."""
from functools import lru_cache
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
import score116 as score

FONT = Path('C:/Windows/Fonts/malgunbd.ttf')
INK, GOLD, PAPER, MINT, PINK = '#0b1c30','#ffce58','#f4f9ff','#61efda','#ff918b'
PALETTE = (MINT,'#8bcaed',GOLD,PINK)
KEYS = ((3,60),(5,60),(8,30),(13,60),(17,30),(22,60),(25,60),(29,30),
        (32,60),(35,0),(35,60),(37,30),(42,30),(45,30),(49,60),(52,60),
        (53,60),(55,30),(57,24),(57,25),(57,52),(62,60),(64,0),(64,60))


@lru_cache(None)
def font(size):
    return ImageFont.truetype(str(FONT),size)


def caption(d,p,s,size,color,width,bg=False):
    x,y = p
    face = font(size)
    a,b,c,e = d.textbbox((0,0),s,font=face)
    if c-a>width:
        raise ValueError(('Label too wide',s))
    w,h = (c-a)/2,(e-b)/2
    if bg:
        d.rounded_rectangle((x-w-12,y-h-6,x+w+12,y+h+6),radius=10,fill=INK)
    d.text((round(x-(a+c)/2),round(y-(b+e)/2)),s,font=face,fill=color)


def ring(d,p,r=18,color=GOLD):
    x,y = p
    for radius,width,ink in ((r+4,12,INK),(r,5,color)):
        d.ellipse((x-radius,y-radius,x+radius,y+radius),outline=ink,width=width)


def arrow(d,a,b,color=GOLD):
    x,y = a
    u,v = b
    length = math.hypot(x-u,y-v)
    if length<13:
        ring(d,b,10,color)
        return
    dx,dy = (u-x)/length,(v-y)/length
    k = min(length*.5,16)
    d.line((a,b),INK,width=11)
    d.line((a,b),color,width=5)
    d.polygon([b,(u-k*dx+dy*k*.6,v-k*dy-dx*k*.6),(u-k*dx-dy*k*.6,v-k*dy+dx*k*.6)],color)


def close(d,row,data):
    marks = data['marks'][0]['pixels']
    cam = row['bottom']
    for n in (0,2,4):
        point = score.project(cam,[0,n/4,0],1)
        x,y = point
        u,v = marks[n]
        color = GOLD if row['highlight']==n else MINT
        d.line((x-10,y,x+10,y),PAPER,width=4)
        if row['id']>=21:
            arrow(d,point,(u,v),color)
            cm = round(row['probeOffsets'][n]*100)
            caption(d,(850,v),f'{cm} cm',48,color,250,True)
    if row['showNodes']:
        for j,pt in enumerate(marks):
            ring(d,pt,13,GOLD if row['highlight']==j else PAPER)
    pin = score.project(cam,[0,0,0],1)
    d.line((pin[0],pin[1]+12,pin[0],pin[1]+48),GOLD,width=8)
    caption(d,(258,1000),'바닥 핀',42,GOLD,220,True)


def lanes(d,row,measured):
    v,i = row['view'],row['id']
    for panel,test in enumerate(measured):
        cam = row['bottom' if panel else 'top']
        for base in row['rings']:
            point = score.project(cam,[base,0,0],panel)
            if 28<=point[0]<=1052 and 28<=point[1]-540*panel<=512:
                ring(d,point,24)
        for probe in test['marks']:
            x,y = probe['pixels'][-1]
            if row['showNodes']:
                if not panel:
                    for n,p in enumerate(probe['pixels']):
                        ring(d,p,14,GOLD if row['highlight']==n else PAPER)
            elif v in (1,2,4,8,9,14):
                d.ellipse((x-11,y-11,x+11,y+11),fill=MINT,outline=INK,width=4)
    if row['close']:
        close(d,row,measured[1])
    elif v==7:
        y = 540*row['focus']
        d.rectangle((4,y+4,1075,y+535),outline=GOLD,width=6)
    elif v==2:
        p = score.project(row['bottom'],[row['lampX'],0,0],1)
        if p[0]>20:
            d.polygon([(p[0]-16,p[1]-32),(p[0]+16,p[1]-32),(p[0],p[1]-7)],GOLD)
        caption(d,(161,615),'빛의 범위',41,GOLD,240,True)
    elif v==3:
        x,y = score.project(row['bottom'],[0,0,0],1)
        if row['grid']:
            p = score.project(row['bottom'],[-.25,0,.125],1)
            q = score.project(row['bottom'],[.25,0,-.125],1)
            d.rectangle((*p,*q),outline=GOLD,width=6)
        if i>=14:
            caption(d,(x,y-167),'뿌리 아래',46,GOLD,300,True)
    elif v in (8,9,14):
        a,b = (score.project(row['bottom'],[x,0,0],1)[0] for x in (0,2))
        d.line((a,1029,b,1029),PAPER,width=5)
        for x in (a,b):
            d.line((x,1015,x,1044),GOLD,width=7)
        caption(d,((a+b)/2,1029),'2 m',44,PAPER,130,True)
        if v==14:
            arrow(d,(610,582) if i>=63 else (465,582),(465,582) if i>=63 else (610,582))
    elif v==10:
        count = len(score.scene(row)['updatedXYZ'])//3
        text = f'점 {count}개 갱신' if count else '같은 띠와 바람 무늬'
        caption(d,(532,1025),text,44,PAPER,720,True)


def field(canvas,d,rgb,row,observed):
    cam = row['bottom']
    def xy(p):
        return tuple(score.project(cam,p,1))
    i = row['id']
    if i<50:
        caption(d,(170,797),'8 × 8',53,PAPER,220,True)
        caption(d,(903,797),'64가닥',47,MINT,250,True)
        return
    if row['view']==13:
        for h,key in ((0.,PAPER),(1.,'#7aafc9')):
            polygon = [xy(p) for p in score.field_of_view(row['top'],cam,h)]
            d.line(polygon+polygon[:1],key,width=5 if h==0 else 3)
        x,y = xy(score.EYE)
        d.ellipse((x-12,y-12,x+12,y+12),fill=GOLD)
        t = math.radians(row['yaw'])
        arrow(d,(x,y),(x+90*math.sin(t),y-90*math.cos(t)))
    for j in range(4):
        p = score.ORIGINS[j]
        x,y = xy([p[0]+.875,0,p[1]])
        color = PALETTE[j] if row['submit'][j] else '#8496a1'
        caption(d,(x,y+42),chr(65+j),41,color,68,True)
    if 50<=i<=52:
        # One explanatory enlargement, separate from all submitted strips.
        for k in range(4):
            x,y = 897,790+59*k
            d.rectangle((x,y,x+67,y+59),outline=MINT,width=4)
            d.line((x,y,x+67,y+59),PAPER,width=3)
        caption(d,(706,1006),'4마디 × 2',40,MINT,248,True)
    if row['view']==12:
        root,tip = observed['sight']
        x,y = map(round,((a+b)/2 for a,b in zip(root,tip)))
        rect = (x-79,y-79,x+79,y+79)
        if not (0<=rect[0]<rect[2]<=1080 and 0<=rect[1]<rect[3]<=540):
            raise ValueError('Readjust far reed inset')
        zoom = rgb.crop(rect).resize((237,237),Image.Resampling.LANCZOS)
        canvas.paste(zoom,(53,787))
        d.rectangle((52,786,291,1025),outline=GOLD,width=4)
        d.rectangle(rect,outline=GOLD,width=4)
        ring(d,tip,13)
        caption(d,(174,746),'C 확대',40,GOLD,225,True)
        # Only the visible tip is marked. A dashed ray on the map goes
        # to the occluded root without drawing the hidden reed on top.
        eye = xy(score.EYE)
        goal = xy(row['sight'][:3])
        for k in range(0,32,2):
            d.line([tuple(a+(b-a)*u/32 for a,b in zip(eye,goal)) for u in (k,k+1)],GOLD,width=4)
        caption(d,(867,994),f"먼 곳 {row['segments'][2]}마디",41,GOLD,330,True)


def panel(rgb,row,measured):
    if rgb.size!=(1080,1080) or rgb.mode!='RGB' or len(measured)!=2:
        raise ValueError('Expected paired native cameras')
    mid = rgb.copy()
    d = ImageDraw.Draw(mid)
    if row['field']:
        field(mid,d,rgb,row,measured[0])
    else:
        lanes(d,row,measured)
    tile = Image.new('RGB',(984,984),INK)
    for k in (0,1):
        part = mid.crop((0,k*540,1080,k*540+540))
        tile.paste(part.resize((864,432),Image.Resampling.LANCZOS),(60,60+k*492))
    pen = ImageDraw.Draw(tile)
    upper,lower = score.labels(row)
    caption(pen,(157,29),'자체 모형',34,MINT,210)
    caption(pen,(605,29),upper,35,GOLD,650)
    caption(pen,(492,522),lower,36,PAPER,864)
    return tile


def sheet(items):
    result = Image.new('RGB',(1125,375*((len(items)+2)//3)),INK)
    pen = ImageDraw.Draw(result)
    for j,(i,row,im) in enumerate(items):
        x,y = j%3*375,j//3*375
        result.paste(im.resize((342,342),Image.Resampling.LANCZOS),(x+16,y))
        pen.text((x+20,y+344),f'{i:03}     D{row["view"]}     {row["id"]} + {row["tick"]}',
                 fill=PAPER,font=font(17))
    return result
