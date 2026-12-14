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

import score045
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
    assert int(r['id'])==i and view==score045.scene(i)
    s=score045.pose(i,t)
    im=plate(folder,num).copy()
    d=ImageDraw.Draw(im)
    u=t/score045.span(i)[1]
    for k,letter in enumerate('ab'):
        ax,ay=[round(float(r[letter+j])*902/1080) for j in 'xy']
        y=round((380+520*k)*902/1080)
        hue=cyan if k else orange
        top=y-265
        def value(a):return s[a+str(k)]
        def floor(x,length,color):
            d.rounded_rectangle((x,y+5,x+length,y+17),5,fill=color)
        bag=value('bag')
        hand=value('hand')
        gained=value('plus')
        label='절벽' if k else '다리'
        count=f'주머니  {bag}개'
        tint=mint if bag else white
        if view<=3:
            if i in (2,3,4,7,8,9,10,11,12,16) and value('gems'):
                count=f"보석  {value('gems')}개"
                tint=mint
            if k and i in (2,4,7,8,9,10,11,12,16):
                arrow(d,431,y-238,407,y-178,gold)
            if k and i in (10,11):
                arrow(d,263,y-28,523,y-28,gold)
                d.line((265,y-54,265,y+7),fill=gold,width=6)
                d.line((528,y-54,528,y+7),fill=gold,width=6)
            if k and value('y')<0:
                count='빈손  0개';tint=coral
                tag(d,677,y-101,'착지 실패',coral)
            if i in (13,14,15):
                if not k:
                    label='다리 두 번'
                    count=['0개','1개','1 + 1 = 2개'][bag]
                elif i==13:
                    label='절벽 두 번';count='?  +  ?'
                elif i==14:
                    label='첫 도전';count='0  +  ?' if value('y')<0 else '?  +  ?'
                else:
                    label='다시 도전';count='0 + 3 = 3개' if gained else '0  +  ?'
            if i in (16,17):
                count='0개 또는 3개' if k else '1개 확정'
                tint=gold if k else mint
            if i==18:
                count='성공하면 3개' if k else '건너면 1개'
        elif view==4:
            label='착지해야' if k else '닿는 즉시'
            if i in (20,23) and (hand or bag):
                if k:
                    tag(d,139,y-75,'손에 3개',gold,36)
                else:
                    floor(95,129,hue)
            if i in (21,24) and value('y')<0:
                count='남은 건 0개' if k else '그대로 3개'
                tint=coral if k else mint
            if i==25 and k:
                floor(535,241,gold if not gained else mint)
                if gained:tag(d,282,y-104,'착지 성공',mint)
        elif view==5:
            label='밟기' if k else '뛰어넘기'
            if i in (27,30):label='옆면 접촉'
            if i==31 and not k:label='옆면 접촉'
            opened=value('gate')==10000
            count='지름길 열림' if opened else '문 닫힘'
            tint=mint if opened else coral
            if i==30 or (not k and i==31):
                arrow(d,261,y+60,331,y-8,gold)
            if opened:arrow(d,478,y-52,761,y-52,mint)
            if k and i in (29,31):floor(345,87,gold)
        elif view==6:
            if i<=34:
                label='평소' if not k else '큰 점을 먹으면'
                left=k and i==33
                count='뒤쫓기' if left else ('효과 끝' if k and i==34 else '도망가기')
                tint=mint if left else white
                if i>=33:
                    arrow(d,552 if left else 495,y-91,430 if left else 622,y-91,tint)
            else:
                timer=value('timer')
                label='보석 하나 더' if k else '바로 귀환'
                count=f'{timer/100:.1f}초' if timer%100==0 else f'{timer/100:.2f}초'
                if timer>=300:count='3초에 사라짐'
                tint=gold if timer<300 else coral
                if i==35:label='실험 시계'
                d.rounded_rectangle((90,y+78,810,y+101),9,fill=ink)
                if timer:
                    d.rounded_rectangle((90,y+78,90+round(720*min(1,timer/300)),y+101),9,fill=tint)
                if not k and timer>=200 and i!=35:
                    tag(d,159,y-92,'착지 성공',mint,36)
                if k and i==38 and timer>=300:
                    tag(d,157,y-92,'착지 실패',coral,36)
                if k and i==37 and u<.68:arrow(d,92,y-140,135,y-83,gold)
        elif view==7:
            label='충전  '+str(value('charge'))
            count='체력  '+str(value('life'))
            tint=coral if value('life')==1 else mint if value('life')==3 else white
            d.rectangle((386,y+6,481,y+15),fill=mint)
            if i<=42:
                tag(d,440,y+75,'충전판',mint,35)
                if i==42:
                    tag(d,137,y+75,'회복',gold,35)
            else:
                tag(d,442,y+76,'먼저 접근' if k else '기다렸다 접근',hue,36)
        else:
            label='착지할 곳 있음' if k else '착지할 곳 없음'
            if i==46:count='닿으면 지급'
            if i>=47 and k:
                floor(533,267,mint if gained else gold)
                if u<.62:arrow(d,712,y-117,666,y-16,gold)
                elif gained:count='착지  +3개';tint=mint
            if i>=47 and not k:
                count='착지 실패' if value('y')<0 else '주머니  0개'
                if value('y')<0:tint=coral
                for x in range(533,813,34):d.line((x,y+7,x+15,y+7),fill=coral,width=6)
        tag(d,172,top,label,hue,36)
        tag(d,727,top,count,tint,36)
        d.ellipse((ax-10,ay-10,ax+10,ay+10),fill=gold,outline=ink,width=2)
    return im
