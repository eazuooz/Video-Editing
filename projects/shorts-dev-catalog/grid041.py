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

import score041
coral='#ff765d'
def arrow(d,x,y,xx,yy,color):
    dx,dy=xx-x,yy-y
    mag=math.hypot(dx,dy)
    if mag<9:return
    a,b=dx/mag,dy/mag
    d.line((x,y,xx,yy),fill=color,width=7)
    d.polygon([(xx+a*5,yy+b*5),(xx-12*a+12*b,yy-12*b-12*a),(xx-12*a-12*b,yy-12*b+12*a)],fill=color)

def tag(d,x,y,text,hue,size=38):
    w=math.ceil(d.textlength(text,font=face(size))*.5)+20
    d.rounded_rectangle((x-w,y-36,x+w,y+36),18,fill=ink)
    say(d,x,y,text,hue,size)

def grid(c,v,engine):
    i=c['id']
    num=c['views'][v][2]
    folder=engine['folder']
    r=trace(folder)[num]
    view,t=int(r['view']),int(r['tick'])
    assert int(r['id'])==i and view==score041.scene(i)
    s=score041.pose(i,t)
    im=plate(folder,num).copy()
    d=ImageDraw.Draw(im)
    u=t/score041.span(i)[1]
    for k,letter in enumerate('ab'):
        ax,ay=[round(float(r[letter+j])*902/1080) for j in 'xy']
        y=round((380+520*k)*902/1080)
        hue=cyan if k else orange
        top=y-260
        if s['demo']<=4:
            d.rectangle((ax-54,ay-144,ax+54,ay),outline=hue,width=4)
        def cell(x,z,color):
            d.rectangle((397+36*x,y-36*(z+1),432+36*x,y-36*z-1),outline=color,width=7)
        def ghost(x,z):
            box=(396+36*x,y-36*(4+z),505+36*x,y-36*z)
            for j in range(0,108,18):
                for b in (box[1],box[3]):d.line((box[0]+j,b,box[0]+j+9,b),fill=mint,width=5)
            for j in range(0,144,18):
                for a in (box[0],box[2]):d.line((a,box[1]+j,a,box[1]+j+9),fill=mint,width=5)
        demo=s['demo']
        if demo==1:
            label='비켜 가기' if k else '그대로'
            if i==3:label='몸의 범위'
            if i in (2,3,4,5,7) and ay<=y+10:
                cell(2,4,coral)
                arrow(d,ax+135,y-88,ax+61,y-148,coral)
            if k and i in (6,8,9):
                ghost(-1,int(i==9))
                if i==9:arrow(d,321,y-105,321,y-172,mint)
                else:arrow(d,427,y+33,367,y+33,mint)
                label={6:'빈칸',8:'① 왼쪽',9:'② 위쪽'}[i]
            if i in (10,37,39):
                if k:
                    if u<.5:arrow(d,447,y+32,388,y+32,mint)
                    else:arrow(d,324,y-67,324,y-157,mint)
                elif i!=10:arrow(d,548,y+5,548,y+57,coral)
        elif demo==2:
            label='깊은 모서리' if not k else '옆에 벽'
            if not k:
                if i>11 and s['extend']>9000:cell(1,4,coral)
                if i>=13:
                    ghost(-1,1);cell(1,4,coral)
                    tag(d,741,y-71,'위가 막힘',coral,35)
            elif i==14:
                ghost(-1,0)
                if u>.42:
                    for j in range(3):cell(-1,j,coral)
                    tag(d,731,y-71,'옆이 막힘',coral,35)
            else:label='비교 기준'
        elif demo==3:
            label=('머리 위 막힘' if i>=20 else '그대로') if not k else '위로 비키기'
            if i==16:label='가로 이동'
            if i in (16,17):arrow(d,ax-155,y-72,ax-70,y-72,hue)
            if i>=17 and ay==y:cell(3,0,coral)
            if k and i in (18,21,22):
                ghost(0,1);arrow(d,328,y-72,328,y-135,mint)
            if k and i in (19,23):arrow(d,560,y-206,655,y-206,mint)
            if i>=20 and not k and s['barrier']>9400:cell(0,4,coral);cell(1,4,coral)
        elif demo==4:
            label='모형  한 칸' if k else '모형  두 칸'
            x=397
            for a in range(2-k):cell(a,0,mint if k else coral)
            if i==29:
                if k:arrow(d,440,y-200,520,y-262,mint)
                else:arrow(d,606,y-35,606,y+53,coral)
                tag(d,756,y-67,'벽 점프' if k else '떨어짐',mint if k else coral)
            elif i==27:
                tag(d,734,y-75,'게임  2픽셀',gold,34)
        else:
            step=s[f'clock{k}']
            label='속도 더함' if k else '기본 점프'
            if i in (33,34,35):label='속도 기억' if step<3 else '기억 끝'
            if i in (36,38):label='둘에 점프' if k else '셋에 점프'
            if i in (31,32,36,38):
                yline=y-31
                for z in range(260,670,26):d.line((z,yline,z+13,yline),fill=white,width=3)
                if ay<=y and u>.65:
                    d.line((ax+9,ay,656,ay),fill=hue,width=5)
                    tag(d,748,ay,'더 높이' if k else '기본',hue)
            if i in (33,34,35,36,38):
                if step<0:arrow(d,650,y+34,650,y-49,gold)
                else:
                    tag(d,190,y-106,f'시간  {step}',gold,38)
                    for j in range(3):
                        x=110+j*56
                        d.rounded_rectangle((x,y-53,x+47,y-25),6,fill=gold if j>=step else '#4d6170')
                    if i in (34,35):tag(d,714,y-91,'남은 시간' if step<3 else '시간 끝',mint if step<3 else coral,35)
            elif k:arrow(d,329,y+21,329,y-103,mint)
        tag(d,172,top,label,hue,36)
        # Ghost outlines and height rulers may meet the foot. Keep the anchor visible.
        d.ellipse((ax-12,ay-12,ax+12,ay+12),fill=gold,outline=ink,width=2)
    return im
