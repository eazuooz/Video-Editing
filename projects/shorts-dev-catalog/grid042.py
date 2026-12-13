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

import score042
coral='#ff765d'
def arrow(d,x,y,xx,yy,color):
    dx,dy=xx-x,yy-y
    mag=math.hypot(dx,dy)
    if mag<9:return
    a,b=dx/mag,dy/mag
    d.line((x,y,xx,yy),fill=color,width=7)
    d.polygon([(xx+a*5,yy+b*5),(xx-12*a+12*b,yy-12*b-12*a),(xx-12*a-12*b,yy-12*b+12*a)],fill=color)

# The original 1080px court is shown at 902px. Keep the labels outside the playing surface.
captions={
 2:('상대 화면','내 화면'),3:('상대 화면','내 화면'),4:('상대 화면','내 화면'),
 5:('상대가 올림','아직 모름'),6:('올라간 판','그대로인 판'),7:('상대 화면','내 예상'),
 8:('공이 돌아옴','공이 지나감'),9:('상대 화면','내 화면'),10:('보내는 쪽','받는 쪽'),
 11:('함께 기다림','함께 기다림'),12:('상대 화면','내 화면'),13:('상대 화면','내 화면'),14:('지연 방식','지연 방식'),
 16:('내가 누름','내 화면'),17:('내 조작','상대는 아직?'),18:('마지막 모습','내 예상'),19:('움직임 없음','그대로 예상'),
 20:('상대가 멈춤','예상 적중'),21:('멈춤을 예상','내 화면'),22:('실제 결과','내 예상'),23:('세 칸째 올림','멈춤을 예상'),
 24:('실제 결과','지금만 올림'),25:('늦은 반응','저장한 시점'),26:('지금만 올림','상태 복구'),
 27:('지금만 올림','다시 계산'),28:('지금만 올림','다시 계산'),29:('받지 못함','다시 계산'),30:('공을 놓침','돌려보냄'),
 31:('계산 과정','보이는 화면'),32:('다시 계산','보이는 화면'),33:('계산 끝','직전 화면'),34:('계산 끝','수정된 화면'),
 36:('바로 반영','두 칸 지연'),37:('바로 반영','같이 출발'),38:('바로 반영','두 칸 지연'),39:('세 칸 재계산','한 칸 재계산'),40:('바로 반영','두 칸 지연')}

def clock(i,u,b):
 if i<=3:return 0
 if i==4:return 2*u
 if i==5:return 2+u
 if i==6:return 3
 if i==7:return 3+2*u
 if i==9:return 2*u
 if i in (10,11,16,17,18,36):return 2
 if i==12:return 2+3*u
 if i==19:return 2+u
 if i==20:return 3+2*u
 if i in (21,37):return 2+3*u
 if i==25 and b:return 2
 if i==26 and b and u>=.5:return 2
 if 27<=i<=29 and b:return i-25+u
 if i==32 and not b:return 2+3*u
 if i==38:return 2+(max(0,3*u-2) if b else 3*u)
 if i==39:return 2+(u if b else 3*u)
 if i==40:return (3 if b else 5)+2*u
 return 5

@lru_cache(350)
def overlay(i,tick,u_key,lower):
 color=mint if lower else orange
 banner=Image.new('RGB',(902,106),ink);d=ImageDraw.Draw(banner)
 left=captions[i][lower]
 if i==34 and lower and u_key<500:left='직전 화면'
 say(d,181,53,left,color,43,350)
 # Highlight the state reached, not the wall-clock arrival.
 first=3 if i==40 else 1
 for k in range(first,first+5):
    x=427+97*(k-first)
    on=k==tick
    recalculated=(i in (27,28,29,30) and lower or i==32 and not lower or i==39) and 3<=k<=tick
    col=gold if recalculated else color
    fill=col if on else '#254967' if k<=tick else '#203048'
    edge=col if k<=tick else '#465975'
    d.rounded_rectangle((x-38,18,x+38,88),14,fill,edge,4)
    say(d,x,53,str(k),ink if on else white,36,68)
 return banner

def note(d,y,label,col=white):
 d.rounded_rectangle((162,y-33,610,y+33),18,fill=ink)
 say(d,386,y,label,col,34,440)

def grid(c,v,engine):
 i=c['id']
 _,_,index=c['views'][v]
 folder=engine['folder']
 trace_row=trace(folder)[index]
 assert int(trace_row['id'])==i
 steps=score042.span(i)[1]
 part=int(trace_row['tick'])/steps if steps else v/max(1,c['count']-1)
 im=plate(folder,index).copy()
 d=ImageDraw.Draw(im)
 for j in range(2):
    off=434*j
    when=clock(i,part,j)
    clocknum=round(when)
    im.paste(overlay(i,clocknum,int(part>=.5)*1000,j),(0,12+off))
    if (i in (5,6) and not j) or (i in (23,24,27) and j==(i!=23)):
        ax=561 if i==24 else 746
        arrow(d,ax,off+(278 if i==24 else 337),ax,off+181,orange)
    if i in (13,16):
        arrow(d,160,off+335,160,off+201,cyan)
    if i==4:arrow(d,430,off+213,598,off+213,gold)
    if i in (7,10,11,37):
        u=part*2/3 if i==7 else min(1,part*1.1)
        x=245;yy=off+325
        d.rounded_rectangle((189,yy-39,590,yy+39),16,fill=ink)
        for k in range(3):
            point=x+70*k
            on=k<round(u*3)
            d.rounded_rectangle((point-24,yy-24,point+24,yy+24),9,fill=gold if on else '#3f5b74')
            say(d,point,yy,str(k+1),ink if on else white,29,46)
        say(d,500,yy,'도착' if u>.98 else '이동 중',gold,32,144)
    if i in (12,28,29,32,40) and 3.96<=when<=4.32 and (i==12 or (i!=32)==bool(j)):
        for dy in (-1,1):
            d.line((620,off+213+dy*39,611,off+213+dy*62),fill=gold,width=6)
            d.line((637,off+213+dy*39,644,off+213+dy*62),fill=gold,width=6)
    if i in (19,20,21,22,23) and j and v>.35*c['count']:
        note(d,off+327,'판이 그대로라면?',mint)
    if i==13 and j:note(d,off+326,'누름  →  세 칸 뒤 반응',cyan)
    if i==16 and j:note(d,off+326,'누름  →  바로 반응',cyan)
    if i==25 and j:
        x=round(470*902/1080)
        d.ellipse((x-29,off+184,x+29,off+242),outline=mint,width=5)
        note(d,off+325,'두 번째 칸의 공 위치',mint)
    if i in (29,30) and j:arrow(d,599,off+280,451,off+280,gold)
    if i==24 and not j:note(d,off+319,'제때 받아낸 공',mint)
    if (i==24 and j) or (25<=i<=30 and not j):
        note(d,off+319,'판을 이미 지난 공',orange)
    if i==33 and not j:note(d,off+319,'계산 결과만 보여 줘요',mint)
    if i==34 and j and part>=.5:
        d.ellipse((719,off+188,769,off+238),outline=white,width=4)
        arrow(d,735,off+300,520,off+300,gold)
    if i==38 and j:note(d,off+321,'두 칸 대기  →  셋째 칸',mint)
    if i==39:note(d,off+320,'셋째만 다시' if j else '셋째부터 다섯째까지',gold)
    if i==40:
        note(d,off+320,'이제 공을 받아요' if j else '이미 튕긴 공',gold)
 return im
