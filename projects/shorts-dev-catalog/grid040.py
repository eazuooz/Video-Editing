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

import score040
def speed(d,i,lower,t,y,hue):
    curve=score040.lane(2,int(lower),i<12)
    pairs=[(u,6*(21+u)/21) for u in range(-21,0)]
    pairs.extend((u,curve[min(u,len(curve)-1)][2]) for u in range(49))
    xx=lambda u:475+(u+21)*5
    yy=lambda v:y+116-round(v*14)
    d.line((xx(-21),yy(0),xx(48),yy(0)),fill='#7193ad',width=4)
    d.line((xx(0),yy(0),xx(0),yy(6)),fill=gold,width=3)
    xy=[(xx(k),yy(v)) for k,v in pairs if k<=t]
    if len(xy)>1:d.line(xy,fill=hue,width=8,joint='curve')
    a,b=xy[-1]
    d.ellipse((a-8,b-8,a+8,b+8),fill=white)
    say(d,370,y+72,'속도',mint,32)

def grid(c,v,engine):
    i=c['id']
    folder=engine['folder']
    num=c['views'][v][2]
    r=trace(folder)[num]
    view=int(r['view']);t=int(r['tick'])
    assert int(r['id'])==i and view==score040.scene(i)
    im=plate(folder,num).copy()
    d=ImageDraw.Draw(im)
    for k,letter in enumerate('ab'):
        cx=round(float(r[letter+'x'])*902/1080)
        cy=round(float(r[letter+'y'])*902/1080)
        hue=[orange,cyan][k]
        offset=k*426
        path=score040.lane(view,k,i<12)
        tick=min(len(path)-1,max(0,t))
        x,height,vel=path[tick]
        done=t>=len(path)-1
        if view==2:
            left='오른쪽 ▶' if t<0 else ('◀ 반대' if k and i>=12 else '손 떼기')
            right=''
            speed(d,i,k,t,offset+9,hue)
            if t>=0:
                end=round((540+1080/6.96*(1.24-2.14))*902/1080)
                d.line((end,offset+398,cx,offset+398),fill=hue,width=7)
                if done:say(d,778,offset+293,f'{x:.2f} m',gold,44,206)
        elif view==3:
            left='일찍 놓기' if not k else '계속 누르기'
            if t<5:left='점프 누르기'
            if k and t>32 and i in (20,21):left='정점 뒤 놓기'
            right='발밑 점의 높이'
            if t>=23:right='최고 '+('1.53 m' if k else '0.67 m')
            if t>=5:
                say(d,95,offset+215,'1 m',gold,34,172)
            if i in (21,22):
                left='일찍 놓기' if not k else '누르기 유지'
        else:
            if view==1:
                left='주황 선수' if not k else '파랑 선수'
                right='같은 출발선' if t<=0 else '초록 칸이 목표'
                if done and i>=5:right=['조금 짧아요','지나쳤어요'][k]
            elif view==4:
                left=('초속 4 m' if not k else '초속 6 m') if i>=25 else '같은 높이'
                right='출발 준비' if t<0 else f'공중  {tick} / 47'
                if done:right=f'{x:.2f} m 이동'
            else:
                left='그대로' if not k else ('같이 출발' if t<26 else '◀ 왼쪽')
                right='빠른 출발' if t<26 else ('감속' if k else '속도 유지')
                if done:right=['4.70 m  지나침','3.93 m  성공'][k]
            if t<=0:
                say(d,647,offset+249,'목표',mint,36,140)
                d.polygon([(635,offset+279),(659,offset+279),(647,offset+300)],fill=mint)
            if done:
                d.line((cx,offset+363,cx,offset+394),fill=gold,width=6)
                d.polygon([(cx-12,offset+411),(cx+12,offset+411),(cx,offset+394)],fill=gold)
        d.rounded_rectangle((22,offset+3,276,offset+54),16,fill=ink)
        say(d,149,offset+28,left,hue,36,242)
        if right:say(d,718,offset+28,right,white,35,356)
        if view in (1,3,4,5) and t>0:
            for dx,dy,_ in path[:tick+1:6]:
                px=round((540+(dx-2.14)*1080/6.96)*902/1080)
                py=round((432+510*k-(dy+.018)*.97437*1080/6.96)*902/1080)
                d.ellipse((px-7,py-7,px+7,py+7),fill=hue,outline=ink,width=2)
        d.ellipse((cx-12,cy-12,cx+12,cy+12),fill=gold,outline=ink,width=4)
    d.line((20,423,882,423),fill='#557792',width=3)
    if view!=2:say(d,451,879,'발밑 점 기준   ·   실험 동작 느리게 보기',mint,30)
    else:say(d,451,879,'노란 선에서 입력 바꾸기   ·   느리게 보기',mint,30)
    return im
