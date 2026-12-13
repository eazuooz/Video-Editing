"""Pair every visible marker with the corresponding Unity projection."""
import csv, math
from pathlib import Path
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont

ink='#0b2033';mint='#7ff8d8';white='#f4f9ff';gold='#ffdf59';orange='#ff9977';cyan='#6ceaff'
@lru_cache(None)
def face(n):return ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf',n)
@lru_cache(maxsize=1)
def trace(folder):
 with open(Path(folder)/'trace.csv',encoding='utf-8-sig') as fp:return list(csv.DictReader(fp))
@lru_cache(maxsize=12)
def plate(folder,idx):
 with Image.open(Path(folder)/f'{idx:05}.png')as f:return f.convert('RGB').resize((902,902),Image.Resampling.LANCZOS)
def say(d,x,y,s,color=white,n=36,w=853):
 f=face(n)
 a,b,z,t=d.textbbox((0,0),s,font=f)
 assert z-a<=w and 0<=x-(z-a)/2 and x+(z-a)/2<=902,(s,z-a,w)
 d.text((round(x-(a+z)/2),round(y-(b+t)/2)),s,font=f,fill=color)

import score043
coral='#ff765d'
def arrow(d,x,y,xx,yy,color):
    dx,dy=xx-x,yy-y
    mag=math.hypot(dx,dy)
    if mag<9:return
    a,b=dx/mag,dy/mag
    d.line((x,y,xx,yy),fill=color,width=7)
    d.polygon([(xx+a*5,yy+b*5),(xx-12*a+12*b,yy-12*b-12*a),(xx-12*a-12*b,yy-12*b+12*a)],fill=color)

# Reuse the native projections at the front edge of the water tank.
def chip(d,x,y,s,n=34,col=white):
    w=math.ceil(face(n).getlength(s)/2)+26
    assert x-w>0 and x+w<902
    d.rounded_rectangle((x-w,y-35,x+w,y+35),radius=25,fill=ink)
    say(d,x,y,s,col,n)
def grid(c,v,engine):
    i=c['id']
    _,local,index=c['views'][v]
    assert v==local
    folder=engine['folder']
    r=trace(folder)[index]
    assert int(r['id'])==i
    im=plate(folder,index).copy()
    d=ImageDraw.Draw(im)
    x,y,bx,by=[round(float(r[k])*902/1080)for k in ('ax','ay','bx','by')]
    tick=int(r['tick'])
    if i<=24:
        # Give the cutaway a navy frame. Keep moving outer vertices under the matte.
        d.rectangle((0,0,35,902),ink)
        d.rectangle((866,0,902,902),ink)
        if i<14:
            zero=round(451-.12*902/13.6*math.cos(math.radians(7)))
            for j in range(67,846,27):
                if abs(j-x)>56:d.line((j,zero,j+14,zero),fill=ink,width=4)
            d.line((302,zero,302,y),fill=ink,width=11)
            if abs(y-zero)>10:arrow(d,302,zero,302,y,gold)
            d.line((302,y,391,y),fill=gold,width=4)
            if i in range(9,14):
                h=(zero-y)/66
                chip(d,178,628,f'{h:+.1f} 칸' if abs(h)>.04 else '0 칸',37,gold)
        if i<=14:
            caption={2:'물 위에 놓은 부표',3:'물결 한 번',4:'부표도 한 번',5:'물결 높이 ↑',6:'반복 횟수 ↑',7:'사인파',8:'큰 물결  +  작은 물결',9:'큰 물결   +1',10:'작은 물결   +0.5',11:'1 + 0.5 = 1.5',12:'작은 물결   +0.5  →  -0.5',13:'1 - 0.5 = 0.5',14:'같은 곡선을 뒤로 펼쳐요'}
            chip(d,451,765,caption[i],42,gold if 9<=i<=13 else white)
        if 16<=i<=18:
            chip(d,451,765,{16:'표면의 무늬',17:'둥근 마루',18:'높이 그대로  ·  폭만 좁게'}[i],39)
        if 19<=i<=22:
            half=bx-x
            for a in [x-half,bx]:
                d.line((a,by+25,a,610),fill=white,width=4)
                d.ellipse((a-18,by-18,a+18,by+18),outline=ink,width=5)
            for sign in [-1,1]:
                arrow(d,x+sign*(half+67),610,x+sign*(half+5),610,gold)
            d.line((x-half,610,x+half,610),fill=mint,width=6)
            chip(d,451,765,'같은 두 점 사이의 폭',36,mint)
        if 23<=i<=24:
            from wave043 import anchors
            pts=[]
            for t in range(tick+1):
                a,b=anchors(score043.pose(i,t))[:2]
                pts.append((round(a*902/1080),round(b*902/1080)))
            if tick:
                d.line(pts,fill=ink,width=10)
                d.line(pts,fill=gold,width=4)
            chip(d,451,765,'한 점의 움직임' if i==23 else '거스너파  ·  Gerstner wave',36,gold)
        if i<=14 or i>=19:
            d.ellipse((x-22,y-22,x+22,y+22),outline=ink,width=8)
            d.ellipse((x-20,y-20,x+20,y+20),outline=gold,width=5)
    else:
        if i in (25,26):
            arrow(d,130,152,373,152,ink)
            arrow(d,761,222,761,81,ink)
        if 28<=i<=31:
            # At a crest the displacement vanishes. Project the moving intersections.
            px=902*4.6/16.8
            a=float(r['x0'])*.0001%1;b=float(r['y0'])*.0001%1
            ox=451+px*(a-round(a))
            oy=451-px*(b-round(b))
            if i==29:
                for m in [-1,0,1]:
                    xx=round(ox+m*px)
                    for j in range(112,831,28):d.line((xx,j,xx,j+13),fill=mint,width=5)
            for sign in [-1,0,1]:
                cy=oy+px*sign
                if i>=29 and 108<cy<802:
                    for j in range(50,836,28):d.line((j,round(cy),j+13,round(cy)),fill=gold,width=5)
                for col in [-1,0,1]:
                    cx=ox+px*col
                    if 108<cy<802:d.ellipse((cx-23,cy-23,cx+23,cy+23),outline=gold,width=6)
        desc={25:'좌우  +  앞뒤',26:'교차하는 두 물결',27:'같은 순간  ·  시점만 변경',28:'물마루 위치',29:'가로와 세로로 한 줄씩',30:'간격이 일정해요',31:'격자가 그대로 이동',32:'물가의 잔물결',33:'방향과 간격을 섞어요',34:'엇갈린 물마루',36:'원리 시연  ·  여러 파도의 합',37:'설명용 모형  ·  네 물결의 합',38:'게임의 계산법  ·  FFT',39:'마루에 흰 거품 추가',40:'반사와 굴절 표현 추가'}
        chip(d,451,58 if i>=28 else 804,desc[i],36)
    return im
