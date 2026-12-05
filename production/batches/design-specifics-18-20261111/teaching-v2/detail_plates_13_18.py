"""Sentence-anchored principle details for DS13–18; no narration mutations.

Native 1920x1080 drawings leave y >= 920 empty for captions. Every state is
authored, not presented as extracted engine internals. Optional animations use
CPU-only FFmpeg with two threads. No final episode composition happens here.
"""
import argparse
import json
import math
import subprocess
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from config import paths, save, sha

BG = '#0a110d'; WHITE = '#f5f4ec'; GOLD = '#f2d786'
TEAL = '#79d2ca'; CORAL = '#f08a75'; MUTED = '#9db4a7'
PANEL = '#14241a'; LINE = '#3b5848'; BLUE = '#69add0'
W, H = 1920, 1080

@lru_cache(maxsize=30)
def font(size=44):
    return ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf', size)

def text(d, xy, value, size=44, fill=WHITE, anchor=None):
    d.text(xy, value, font=font(size), fill=fill, anchor=anchor)

def arrow(d, a, b, color=TEAL, width=7):
    d.line([a,b], fill=color, width=width)
    angle=math.atan2(b[1]-a[1], b[0]-a[0]); r=18
    d.polygon([b,(b[0]-r*math.cos(angle-.55),b[1]-r*math.sin(angle-.55)),
               (b[0]-r*math.cos(angle+.55),b[1]-r*math.sin(angle+.55))],fill=color)

def box(d, rect, label=None, color=LINE, fill=PANEL, size=44):
    d.rounded_rectangle(rect, radius=8, outline=color, width=3, fill=fill)
    if label: text(d,((rect[0]+rect[2])/2,(rect[1]+rect[3])/2),label,size,anchor='mm')

def dot(d,x,y,r=12,color=TEAL):d.ellipse((x-r,y-r,x+r,y+r),fill=color)
def cross(d,x,y,color=GOLD,r=16):
    d.line((x-r,y,x+r,y),fill=color,width=5);d.line((x,y-r,x,y+r),fill=color,width=5)

def person(d,x,y,color=TEAL,scale=1):
    r=19*scale;dot(d,x,y-110*scale,r,color)
    d.line((x,y-88*scale,x,y-38*scale),fill=color,width=max(4,int(15*scale)))
    d.line((x-34*scale,y-65*scale,x+34*scale,y-65*scale),fill=color,width=max(4,int(11*scale)))
    d.line((x,y-38*scale,x-25*scale,y),fill=color,width=max(4,int(11*scale)))
    d.line((x,y-38*scale,x+25*scale,y),fill=color,width=max(4,int(11*scale)))

def key(d,x,y,color=GOLD):
    d.ellipse((x-25,y-25,x+25,y+25),outline=color,width=9)
    d.line((x+24,y,x+100,y),fill=color,width=9)
    d.line((x+75,y,x+75,y+23),fill=color,width=9)
    d.line((x+95,y,x+95,y+23),fill=color,width=9)

def door(d,x,y,opened=False,color=GOLD):
    d.rectangle((x,y-160,x+90,y),outline=color,width=7)
    if opened:d.polygon([(x,y-160),(x+53,y-133),(x+53,y+24),(x,y)],fill=LINE,outline=color,width=5)
    else:d.rectangle((x+8,y-153,x+82,y-7),fill=LINE);dot(d,x+66,y-76,7,color)

def disk(d,x,y,color=TEAL):
    d.rectangle((x-45,y-45,x+45,y+45),outline=color,width=6)
    d.rectangle((x-24,y-38,x+24,y-5),fill=color)
    d.rectangle((x-27,y+10,x+27,y+38),outline=color,width=4)

def chest(d,x,y,open_=False,color=GOLD):
    d.rectangle((x-65,y-35,x+65,y+45),fill=LINE,outline=color,width=5)
    d.arc((x-65,y-75,x+65,y+5),180,360,fill=color,width=6)
    if open_:d.line((x-65,y-40,x+55,y-87),fill=color,width=10)
    d.rectangle((x-8,y-14,x+8,y+14),fill=color)

def gem(d,x,y,color=GOLD):d.polygon([(x,y-33),(x+30,y),(x,y+33),(x-30,y)],fill=color)

def check(d,x,y,color=TEAL):d.line([(x-18,y),(x-3,y+17),(x+31,y-23)],fill=color,width=9)

def base(title,sub,stage,stage_count=3):
    im=Image.new('RGB',(W,H),BG);d=ImageDraw.Draw(im)
    text(d,(72,54),title,62,GOLD)
    text(d,(1848,66),'원리 도식',40,MUTED,'ra')
    d.line((72,151,1848,151),fill=LINE,width=2)
    text(d,(72,181),sub,44,WHITE)
    for n in range(stage_count):
        x=1840-(stage_count-1-n)*60;dot(d,x,202,12,TEAL if n==stage else LINE)
    return im,d

def bottom(d,value):text(d,(960,852),value,44,MUTED,'mm')

def render(kind,stage=0,t=None):
    """A state is a complete visual relation, not a new full-screen paragraph."""
    p=stage/2 if t is None else t
    if kind=='response':
        im,d=base('결과 뒤에 행동할 여지가 남는가','같은 무작위 사건 · 다른 대응 기회',stage)
        for i,y in enumerate([420,705]):
            c=[CORAL,TEAL][i]
            text(d,(120,y-145),['바로 승패 확정','대응을 고를 기회'][i],44,c)
            box(d,(300,y-65,430,y+65),color=GOLD)
            for xx,yy in [(-25,-25),(0,0),(25,25)]:dot(d,365+xx,y+yy,10,GOLD)
            arrow(d,(475,y),(730,y),c)
            if i==0:
                d.line((935,y-40,1015,y+40),fill=CORAL,width=8);d.line((935,y+40,1015,y-40),fill=CORAL,width=8);text(d,(1170,y),'패배',54,CORAL,'mm')
            else:
                person(d,850,y+60,TEAL,.9)
                d.polygon([(1000,y-55),(1090,y-55),(1090,y+10),(1045,y+62),(1000,y+10)],outline=TEAL,width=6)
                text(d,(1080,y+100),'방어 선택',44,TEAL,'mm')
                arrow(d,(1325,y),(1455,y),TEAL if stage>=1 else LINE)
                if stage>=2:check(d,1590,y);text(d,(1600,y+80),'다음 행동',40,TEAL,'mm')
        bottom(d,'추첨이 끝난 뒤에도 내 판단이 결과에 연결될 수 있습니다.')
    elif kind=='lobby':
        im,d=base('경기 전에 같은 규칙을 읽기','온라인 참가 조건을 안내하는 화면 예시',stage)
        for i,x in enumerate([490,1430]):
            box(d,(x-375,300,x+375,785),color=CORAL if i==0 else TEAL)
            text(d,(x,355),['설정 숨김','규칙 확인 뒤 참가'][i],48,[CORAL,TEAL][i],'mm')
            for k,label in enumerate(['보정','아이템','승리 조건']):
                val='?' if i==0 or stage==0 else ['켬','없음','3회 승리'][k]
                text(d,(x-285,430+k*78),label,44)
                text(d,(x+280,430+k*78),val,44,GOLD,'ra')
            box(d,(x-180,680,x+180,755),'경기 시작' if i==0 else '확인 · 참가',color=CORAL if i==0 else TEAL,size=44)
            if i==1 and stage>=2:check(d,x+270,718)
        bottom(d,'보정·아이템·승리 조건을 알고 같은 경기에 참가합니다.')
    elif kind=='mirror':
        im,d=base('같은 도구끼리 · 서로 다른 도구끼리','사거리와 접근 방법이 달라지면 원하는 위치도 달라집니다.',stage)
        for i,cx in enumerate([490,1430]):
            box(d,(cx-375,310,cx+375,785))
            text(d,(cx,360),['미러 매치','다른 능력의 조합'][i],48,[TEAL,GOLD][i],'mm')
            person(d,cx-250,565,TEAL,1.1);person(d,cx+250,565,LINE if i==1 and stage>=1 else CORAL,1.1)
            arrow(d,(cx-215,550),(cx-25 if i==0 else cx+115,550),TEAL,width=10)
            if i==0:arrow(d,(cx+215,585),(cx+25,585),CORAL,width=10)
            else:
                arrow(d,(cx+215,615),(cx-10,615),CORAL,width=10)
                if stage>=1:person(d,cx+30,565,CORAL,1.1)
            text(d,(cx,711),'비슷한 거리에서 겨룸' if i==0 else '견제 거리 ↔ 붙을 기회',40,anchor='mm')
        bottom(d,'같은 이동도 상대가 가진 도구에 따라 다른 선택이 됩니다.')
    elif kind=='scroll_speed':
        im,d=base('읽을 수 있는 이동 · 빠른 조작 복귀','같은 두 지역 · 같은 연결 방향 · 같은 도착 위치',stage)
        for i,x in enumerate([110,1020]):
            text(d,(x+395,315),['오래 이동','짧게 이동 · 끝에서 감속'][i],46,[CORAL,TEAL][i],'mm')
            if t is None:q=p
            elif i==0:q=min(1,p/.6)
            else:q=max(0,min(1,(p-.7)/.2));q=q*q*(3-2*q)
            world=Image.new('RGB',(1580,390),PANEL);wd=ImageDraw.Draw(world)
            wd.rectangle((0,0,789,389),fill='#294334');wd.rectangle((790,0,1579,389),fill='#344a55')
            for bx in [180,1000]:wd.rectangle((bx,40,bx+130,150),outline=GOLD,width=8)
            wd.line((790,0,790,390),fill=GOLD,width=8)
            person(wd,395+790*q,345,TEAL,1.3)
            im.paste(world.crop((int(790*q),0,int(790*q)+790,390)),(x,360))
            arrow(d,(x+180,805),(x+610,805),TEAL)
            if q>=1:text(d,(x+395,860),'다음 조작 가능',44,TEAL,'mm')
    elif kind=='bomb_compare':
        im,d=base('같은 한 바퀴 · 다른 회전축','크기 · 카메라 · 회전 속도를 고정하고 축만 바꿉니다.',stage)
        def bomb(cx,cy,a,offset,c):
            px=cx+offset;py=cy
            bx=px+(cx-px)*math.cos(a);by=py+(cx-px)*math.sin(a)
            d.ellipse((bx-37,by-37,bx+37,by+37),outline=c,width=7)
            ex=bx+52*math.sin(a);ey=by-52*math.cos(a)
            d.line((bx,by,ex,ey),fill=c,width=9)
            cross(d,px,py,GOLD,13)
            d.ellipse((px-90,py-90,px+90,py+90),outline=LINE,width=2)
        if t is not None or stage==0:
            a=0 if t is None else t*2*math.pi
            for i,cx in enumerate([490,1430]):
                box(d,(cx-375,310,cx+375,780));text(d,(cx,365),['몸체 중심의 축','몸체에서 벗어난 축'][i],44,[TEAL,CORAL][i],'mm')
                bomb(cx,565,a,0 if i==0 else 100,[TEAL,CORAL][i])
        else:
            for row,y in enumerate([440,705]):
                text(d,(90,y-110),['중심 축','벗어난 축'][row],44,[TEAL,CORAL][row])
                for n,x in enumerate([490,860,1230,1600]):
                    bomb(x,y,n*math.pi/2,0 if row==0 else 75,[TEAL,CORAL][row])
                    if row==0:text(d,(x,285),['0°','90°','180°','270°'][n],40,WHITE,'mm')
        bottom(d,'중심 회전은 제자리에 머물고, 벗어난 회전은 몸체가 쏠립니다.')
    elif kind=='luck':
        im,d=base('행운이 바꾸는 사건을 연결하기','투자한 자원 → 능력치 → 영향을 받는 사건',stage)
        centers=[320,930,1540]
        for x in centers:box(d,(x-220,300,x+220,740))
        for i in range(4):dot(d,260+i*38,495,28,GOLD)
        text(d,(320,664),'쓴 자원',48,anchor='mm')
        text(d,(930,493),'행운 +',68,TEAL if stage>=1 else MUTED,'mm')
        text(d,(930,664),'올린 능력치',48,anchor='mm')
        chest(d,1540,500,stage>=2);text(d,(1540,664),'아이템 획득',48,anchor='mm')
        arrow(d,(555,520),(685,520),TEAL if stage>=1 else LINE)
        arrow(d,(1165,520),(1295,520),GOLD if stage>=2 else LINE)
        if stage>=2:gem(d,1540,392);text(d,(1540,580),'확률에 영향',40,GOLD,'mm')
        bottom(d,'예시 규칙: 행운이 어떤 결과에 작용하는지 먼저 보여 줍니다.')
    elif kind=='checkpoint':
        im,d=base('추첨 결과를 언제 저장할까?','저장한 상태에 추첨 결과가 포함되는지 비교합니다.',stage)
        for yy,label,c in [(390,'추첨 결과 미보존',CORAL),(700,'확정 결과 보존',TEAL)]:
            text(d,(100,yy-150),label,44,c)
            xs=[350,760,1170,1580]
            if yy==390:disk(d,xs[0],yy);chest(d,xs[1],yy,stage>=1);gem(d,xs[2],yy)
            else:chest(d,xs[0],yy,True);gem(d,xs[1],yy);disk(d,xs[2],yy)
            for a,b in zip(xs,xs[1:]):arrow(d,(a+100,yy),(b-100,yy),c if stage>=1 else LINE)
            if stage>=2:
                if yy==390:chest(d,xs[3],yy,True,CORAL);text(d,(1580,yy+92),'다시 추첨',40,CORAL,'mm')
                else:gem(d,xs[3],yy);text(d,(1580,yy+92),'같은 결과 복원',40,TEAL,'mm')
            else:box(d,(1500,yy-60,1660,yy+60),'재시작',size=40)
        bottom(d,'확정 결과를 저장하면, 다시 불러와도 같은 결과가 이어집니다.')
    elif kind=='peach':
        im,d=base('입력으로 고르는 도구','입력 각도에 따라 도구가 정해지는 관계',stage)
        dot(d,350,530,100,LINE);dot(d,350,530,43,TEAL)
        angle=[-.8,0,.8][stage]
        arrow(d,(350,530),(350+130*math.cos(angle),530+130*math.sin(angle)),GOLD,width=10)
        text(d,(350,720),'선택한 입력 각도',44,TEAL,'mm')
        arrow(d,(535,530),(690,530))
        for i,x in enumerate([870,1260,1650]):
            box(d,(x-155,345,x+155,745),color=TEAL if i==stage else LINE)
            if i==0:
                d.ellipse((x-73,430,x+73,576),outline=GOLD,width=12);d.line((x,574,x,660),fill=GOLD,width=14)
            elif i==1:
                d.line((x-55,440,x+30,650),fill=GOLD,width=10);d.ellipse((x+3,638,x+83,670),fill=GOLD)
            else:
                d.ellipse((x-55,422,x+55,555),outline=GOLD,width=8);d.line((x,555,x,660),fill=GOLD,width=10)
                for xx in [-28,0,28]:d.line((x+xx,435,x+xx,545),fill=LINE,width=3)
            text(d,(x,695),['프라이팬','골프채','라켓'][i],44,anchor='mm')
        bottom(d,'입력을 정하면 그에 대응하는 도구가 정해집니다.')
    elif kind=='layers':
        im,d=base('한 캐릭터의 능력 · 모두의 경기 규칙','어디에 적용되는 조건인지 구분합니다.',stage)
        box(d,(110,300,1810,785),color=GOLD if stage>=2 else LINE)
        text(d,(960,345),'바깥 상자 · 함께 선택한 경기 규칙',48,GOLD,'mm')
        for i,x in enumerate([440,960,1480]):
            c=[TEAL,CORAL,WHITE][i]
            box(d,(x-210,425,x+210,725),color=c if i==0 and stage>=1 else LINE)
            person(d,x,650,c,1.2)
            if i==0 and stage>=1:d.polygon([(x+20,550),(x+155,485),(x+110,605),(x+20,610)],fill=LINE,outline=c,width=5)
            text(d,(x,690),['고유 능력 발동','다른 캐릭터','다른 캐릭터'][i],40,c,'mm')
            if stage>=2:arrow(d,(960,385),(x,415),GOLD)
        bottom(d,'순위·피해·고유 능력은 서로 다른 조건입니다.')
    elif kind=='autohandicap':
        im,d=base('경기 결과가 다음 출발 조건으로','자동 핸디캡의 흐름',stage)
        for x,title in [(400,'이번 경기 결과'),(1400,'다음 경기 시작')]:
            box(d,(x-300,320,x+300,765));text(d,(x,365),title,48,anchor='mm')
        for x,c in [(270,TEAL),(530,CORAL),(1270,TEAL),(1530,CORAL)]:person(d,x,625,c,1.3)
        d.polygon([(230,435),(245,395),(270,430),(295,395),(310,435)],fill=GOLD)
        text(d,(270,694),'승자',44,GOLD,'mm');text(d,(530,694),'상대',44,anchor='mm')
        arrow(d,(725,510),(1075,510),GOLD if stage>=1 else LINE)
        text(d,(900,570),'자동 조정',44,GOLD,'mm')
        text(d,(1270,694),'시작 피해 ↑' if stage>=1 else '시작 피해',40,TEAL,'mm')
        text(d,(1530,694),'기본 조건',40,anchor='mm')
        if stage>=2:
            arrow(d,(1170,470),(1220,470),TEAL);arrow(d,(1630,470),(1580,470),CORAL)
            text(d,(1400,814),'이동과 공격은 직접 선택',44,GOLD,'mm')
        else:bottom(d,'참가자가 고른 자동 설정이 다음 경기의 시작 피해를 조정합니다.')
    elif kind=='flatten':
        im,d=base('특징을 모두 중간으로 모으면','가정: 긴 사거리 · 느린 회복과 짧은 사거리 · 빠른 회복',stage)
        for idx,(y,c) in enumerate([(430,TEAL),(675,CORAL)]):
            person(d,200,y+20,c,.9);text(d,(200,y+85),['A','B'][idx],44,c,'mm')
            text(d,(390,y-60),'사거리',44);text(d,(1090,y-60),'회복 시간',44)
            a=520 if idx==0 else 240;b=410 if idx==0 else 180
            mix=min(1,p*1.25);a=a+(360-a)*mix;b=b+(280-b)*mix
            arrow(d,(390,y),(390+a,y),c,width=15)
            d.rectangle((1090,y-15,1090+b,y+15),fill=c)
            d.line((1370,y-55,1370,y+55),fill=GOLD,width=4)
        bottom(d,'모든 성능을 비슷하게 맞추면 플레이 방식의 차이가 줄어듭니다.')
    elif kind=='aggregate':
        im,d=base('전체 평균 안의 다른 대결','상대 조합을 나누고, 실력대와 규칙도 함께 확인합니다.',stage)
        box(d,(630,285,1290,425),'전체 경기 집계',color=GOLD,size=54)
        for i,x in enumerate([360,960,1560]):
            arrow(d,(960,445),(x,520),TEAL if stage>=1 else LINE)
            box(d,(x-230,540,x+230,775),color=TEAL if stage>=1 else LINE)
            person(d,x-110,695,TEAL,.9)
            person(d,x+110,695,[CORAL,GOLD,WHITE][i],.9)
            arrow(d,(x-55,620),(x+55,620),WHITE,width=5)
            if stage>=2:text(d,(x,733),['A 대 B','A 대 C','A 대 D'][i],40,GOLD,'mm')
        bottom(d,'같은 전체 집계라도, 상대별 대결은 다른 조건을 가집니다.')
    elif kind=='states':
        im,d=base('문 하나에도 여러 상태가 연결됩니다','열쇠 상태 + 문 상태 + 저장 후 복원',stage)
        for i,x in enumerate([350,960,1570]):
            box(d,(x-250,315,x+250,780),color=[TEAL,GOLD,CORAL][i])
            text(d,(x,367),['열쇠 얻기 전','열쇠 획득 · 문 열기','저장 후 다시 불러오기'][i],40,anchor='mm')
            door(d,x+65,675,opened=(i>0 and stage>=i))
            person(d,x-100,675,TEAL)
            if i==1 and stage>=i:key(d,x-170,470)
            if i==2 and stage>=2:disk(d,x-90,500,CORAL);arrow(d,(x-28,500),(x+50,500),CORAL)
        if stage>=1:arrow(d,(610,555),(700,555),GOLD)
        if stage>=2:arrow(d,(1220,555),(1310,555),CORAL)
        bottom(d,'같은 문 앞에 도착해도, 그 전에 지나온 행동과 저장 상태가 다릅니다.')
    elif kind=='regression':
        im,d=base('고친 기능과 연결된 경로를 다시 검사','수정한 빌드로 이전 성공 경로도 확인합니다.',stage)
        door(d,930,620,stage>=1);text(d,(975,695),'문 수정',48,GOLD,'mm')
        for i,(x,y,label) in enumerate([(330,420,'열쇠 획득'),(1590,420,'저장 복원'),(960,800,'다음 구역')]):
            if i==0:key(d,x-60,y)
            elif i==1:disk(d,x,y)
            else:d.rectangle((x-90,y-65,x+90,y-10),outline=TEAL,width=5)
            if i<2:text(d,(x,y+105),label,44,anchor='mm')
            else:text(d,(x+230,y-32),label,44,anchor='mm')
            a=(910 if x<960 else 1040,535);b=(x+80 if x<960 else x-80,y)
            if i==2:a=(975,713);b=(975,735)
            arrow(d,a,b,TEAL if stage>=1 else LINE)
            if stage>=2:check(d,x+130,y-85 if i==2 else y-45)
        bottom(d,'열쇠 처리와 저장·이동이 수정 뒤에도 이어지는지 확인합니다.')
        if stage==3:
            im,d=base('문제 재현부터 배포까지','실제로 배포할 새 빌드에서 연결된 경로를 확인합니다.',2)
            xs=[235,595,955,1315,1675]
            for i,x in enumerate(xs):
                box(d,(x-145,360,x+145,745),color=TEAL)
                if i==0:door(d,x-45,625);cross(d,x,510,CORAL)
                elif i==1:d.line((x-60,595,x+60,470),fill=GOLD,width=18)
                elif i==2:disk(d,x,545)
                elif i==3:check(d,x,545)
                else:arrow(d,(x,620),(x,460),GOLD,width=14)
                text(d,(x,690),['재현','수정','새 빌드','경로 검사','배포'][i],40,anchor='mm')
                if i<4:arrow(d,(x+153,545),(xs[i+1]-153,545))
            bottom(d,'수정한 코드만 보지 않고, 배포할 빌드로 다시 확인합니다.')

    elif kind=='rare':
        im,d=base('드문 조건도 플레이가 많아지면 보입니다','가정: 1,000회당 약 1회 발생하는 조건',stage)
        for x,label in [(420,'팀에서 100회 검사'),(1400,'출시 후 100만 회 플레이')]:text(d,(x,322),label,48,anchor='mm')
        for row in range(10):
            for col in range(10):
                dot(d,240+col*40,395+row*34,9,TEAL)
                box(d,(1210+col*40,380+row*34,1238+col*40,406+row*34),color=LINE,fill=PANEL)
        text(d,(420,780),'한 점 = 1회',40,TEAL,'mm')
        text(d,(1400,780),'한 칸 = 1만 회',40,MUTED,'mm')
        arrow(d,(720,540),(1050,540),GOLD)
        if stage>=1:
            for row,col in [(2,1),(4,8),(7,3),(8,7)]:box(d,(1210+col*40,380+row*34,1238+col*40,406+row*34),color=GOLD,fill=GOLD)
        if stage>=2:
            box(d,(790,620,1110,755),'제보 단서',color=GOLD,size=46)
            arrow(d,(1200,640),(1120,680),GOLD)
        bottom(d,'플레이가 많아지면 드문 조건을 발견할 기회도 늘어납니다.')
    elif kind=='water':
        im,d=base('기술의 복귀 위치와 수위가 만날 때','스플래툰 3 · 제트팩과 수위 변화',stage)
        # One view preserves the same return position while water rises.
        box(d,(130,290,1790,780))
        d.rectangle((140,665,1780,775),fill='#243d31')
        water_y=725-170*min(1,p*1.6)
        d.rectangle((140,int(water_y),1780,775),fill='#264f66')
        d.line((140,water_y,1780,water_y),fill=BLUE,width=8)
        origin=(480,650);cross(d,*origin,GOLD,25)
        if p<.25:actor=(480,650-200*p/.25)
        elif p<.65:actor=(480+600*(p-.25)/.4,450)
        else:actor=(1080-600*(p-.65)/.35,450+200*(p-.65)/.35)
        person(d,*actor,TEAL,1.2)
        if .15<p<.8:
            d.polygon([(actor[0]-20,actor[1]),(actor[0],actor[1]+60),(actor[0]+20,actor[1])],fill=GOLD)
        arrow(d,(actor[0]+70,actor[1]-70),(origin[0]+35,origin[1]-30),CORAL if stage>=2 else LINE)
        text(d,(480,740),'처음 출발한 위치',44,GOLD,'mm')
        text(d,(1390,410),'수위 상승' if p>.25 else '낮은 수위',48,BLUE,'mm')
        if stage>=2:text(d,(1270,700),'복귀점이 물 아래',48,CORAL,'mm')
        bottom(d,'물높이는 바뀌었지만, 돌아가는 기준점은 예전 위치에 남아 있습니다.')
    elif kind=='resources':
        im,d=base('업데이트에도 제작 과정이 필요합니다','새 기능 · 밸런스 조정 · 오류 수정의 작업 흐름',stage)
        xs=[280,730,1180,1630]
        for i,x in enumerate(xs):
            box(d,(x-180,335,x+180,735),color=TEAL if i<=min(3,stage*2) else LINE)
            if i==0:
                d.polygon([(x-70,540),(x+50,420),(x+78,448),(x-42,568)],fill=GOLD)
            elif i==1:
                d.arc((x-60,415,x+60,535),20,300,fill=TEAL,width=17);d.line((x-25,510,x-65,610),fill=TEAL,width=19)
            elif i==2:
                d.rectangle((x-65,418,x+65,590),outline=TEAL,width=6);check(d,x,500)
            else:
                d.rectangle((x-80,455,x+80,595),outline=GOLD,width=7);arrow(d,(x,540),(x,395),GOLD)
            text(d,(x,675),['결정','구현','검사','배포'][i],48,anchor='mm')
            if i<3:arrow(d,(x+190,535),(xs[i+1]-190,535),TEAL if i<min(3,stage*2) else LINE)
        for x in [600,930,1260]:person(d,x,810,TEAL,.45)
        bottom(d,'사람이 결정하고 만들고 확인하는 시간이 다음 작업과 연결됩니다.')
    elif kind=='loading':
        im,d=base('문을 여는 연출 뒤에서 다음 공간을 준비','눈에 보이는 연출과 다음 공간의 준비',stage)
        box(d,(105,315,870,780));box(d,(1050,315,1815,780))
        text(d,(487,365),'플레이어가 보는 화면',44,TEAL,'mm')
        text(d,(1432,365),'뒤에서 준비하는 상태',44,GOLD,'mm')
        if stage<2:
            door(d,460,680,stage==1);person(d,300,680,TEAL)
            text(d,(487,733),'문을 열고 지나가는 연출',40,anchor='mm')
        else:
            d.rectangle((200,440,780,685),outline=TEAL,width=5);person(d,350,680,TEAL)
            d.rectangle((680,470,745,535),fill=GOLD);text(d,(487,733),'다음 공간 도착',40,anchor='mm')
        for j in range(5):
            x=1150+j*115;d.rectangle((x,495,x+85,620),fill=TEAL if j<1+stage*2 else LINE)
        text(d,(1432,700),['자료 불러오기 시작','다음 구역 준비 중','전환 뒤 플레이'][stage],44,anchor='mm')
        arrow(d,(895,550),(1020,550),GOLD)
        bottom(d,'문 연출은 기다림을 감추면서, 문 너머를 모르는 긴장도 만듭니다.')
    elif kind=='fade_wipe':
        im,d=base('페이드와 와이프는 화면을 바꾸는 방식이 다릅니다','같은 시작과 도착 화면 · 같은 전환 시간',stage)
        for i,x in enumerate([110,1020]):
            text(d,(x+395,312),['Fade · 전체 밝기','Wipe · 움직이는 경계'][i],48,[TEAL,CORAL][i],'mm')
            old=Image.new('RGB',(790,390),'#294334');od=ImageDraw.Draw(old)
            new=Image.new('RGB',(790,390),'#344a55');nd=ImageDraw.Draw(new)
            door(od,100,340);person(od,350,340,TEAL);od.rectangle((620,60,720,140),fill=GOLD)
            door(nd,620,340,True);person(nd,450,340,CORAL);nd.rectangle((80,60,180,140),fill=GOLD)
            q=p if t is None else (min(1,p*2) if i==0 else max(0,(p-.5)*2))
            if i==0:
                screen=Image.blend(old,Image.new('RGB',old.size,BG),min(1,q*2)) if q<=.5 else Image.blend(Image.new('RGB',old.size,BG),new,(q-.5)*2)
            else:
                screen=old.copy();boundary=int(790*q);screen.paste(new.crop((0,0,boundary,390)),(0,0))
                ImageDraw.Draw(screen).line((boundary,0,boundary,390),fill=CORAL,width=7)
            im.paste(screen,(x,360))
        bottom(d,'페이드는 전체 밝기, 와이프는 경계의 이동으로 화면을 바꿉니다.')
    elif kind=='offset_six':
        active=stage if t is None else int(t*12)%6
        im,d=base('여섯 표시 위치를 순서대로 반복','이동 기준은 유지하고, 그 주변의 그림 위치만 바꿉니다.',active,6)
        cx,cy=970,520;r=160
        if t is not None and t>.6:cx=970+300*(t-.6)/.4
        pts=[(0,-1),(.866,-.5),(.866,.5),(0,1),(-.866,.5),(-.866,-.5)]
        labels=['위','오른쪽 위','오른쪽 아래','아래','왼쪽 아래','왼쪽 위']
        active=stage if t is None else int(t*12)%6
        d.line((160,cy,1770,cy),fill=LINE,width=5);arrow(d,(170,cy+220),(580,cy+220),TEAL)
        text(d,(355,cy+275),'기준점의 전진',44,TEAL,'mm')
        for idx,(xx,yy) in enumerate(pts):
            x=cx+r*xx;y=cy+r*yy;dot(d,x,y,24,GOLD if idx==active else LINE)
            nxt=pts[(idx+1)%6];arrow(d,(x,y),(cx+r*nxt[0],cy+r*nxt[1]),LINE,width=3)
            text(d,(cx+(r+170)*xx,cy+(r+75)*yy),f'{idx+1} {labels[idx]}',40,GOLD if idx==active else MUTED,'mm')
        cross(d,cx,cy,TEAL,23);text(d,(cx-330,cy),'이동 기준',40,TEAL,'mm')
        xx,yy=pts[active];dot(d,cx+r*xx,cy+r*yy,35,CORAL);arrow(d,(cx,cy),(cx+r*xx,cy+r*yy),GOLD)
        bottom(d,'위치 차이의 크기를 크게 하면 흔들림도 커집니다.')
    elif kind=='pivot_com':
        im,d=base('표현의 기준과 물리의 기준을 따로 관리','같은 이동 기준 위에서 표시 모델의 회전만 바꾸는 예시',stage)
        for i,cx in enumerate([490,1430]):
            box(d,(cx-375,310,cx+375,780))
            text(d,(cx,360),['물리 기준 유지','표시 모델 피벗 변경'][i],44,[TEAL,GOLD][i],'mm')
            cy=550
            d.ellipse((cx-90,cy-90,cx+90,cy+90),outline=LINE,width=5)
            dot(d,cx,cy,12,TEAL)
            pivot=(cx,cy) if i==0 else (cx+80,cy)
            angle=0 if i==0 else p*math.pi*1.5
            corners=[(-70,-35),(70,-35),(70,35),(-70,35)]
            poly=[]
            for x,y in corners:
                x+=cx-pivot[0];y+=cy-pivot[1]
                poly.append((pivot[0]+x*math.cos(angle)-y*math.sin(angle),pivot[1]+x*math.sin(angle)+y*math.cos(angle)))
            d.polygon(poly,outline=CORAL,width=7)
            cross(d,*pivot,GOLD,20)
            if i==1:arrow(d,(cx,cy),(pivot[0],pivot[1]),GOLD,width=4)
            text(d,(cx,735),'청록점: 물리적 질량중심',40,TEAL,'mm')
        bottom(d,'노란 십자는 표현용 피벗입니다. 물리 설정은 별도로 결정합니다.')
    else:raise ValueError(kind)
    # This strip must remain completely clear for final subtitles.
    d.rectangle((0,920,1919,1079),fill=BG)
    return im

# Every sentenceIndex is zero-based in the locked KO/EN narration scene.
SPECS={
 'DS13': {'03':('response',[0,1,3]),'04':('luck',[0,1,3]),'06':('peach',[0,1,1]),'09':('checkpoint',[0,1,2])},
 'DS14': {'04':('layers',[0,2,3]),'07':('lobby',[0,2,4]),'08':('autohandicap',[0,1,4])},
 'DS15': {'02':('flatten',[0,1,3]),'04':('mirror',[0,3,4]),'08':('aggregate',[0,1,2])},
 'DS16': {'03':('states',[0,1,2]),'05':('regression',[0,1,2,3]),'06':('rare',[0,1,2]),'07':('water',[0,1,2]),'08':('resources',[0,2,3])},
 'DS17': {'03':('loading',[0,1,2]),'06':('scroll_speed',[0,1,2]),'07':('fade_wipe',[0,1,2])},
 'DS18': {'03':('offset_six',[0,1,1,1,1,1]),'06':('bomb_compare',[0,1,2]),'08':('pivot_com',[0,1,3])},
}
ANIMATED={'scroll_speed':10,'bomb_compare':8,'water':8,'fade_wipe':10,'offset_six':8,'pivot_com':8,'flatten':6}
ANIMATION_ANCHORS={'flatten':2,'water':2,'scroll_speed':2,'fade_wipe':3,'offset_six':3,'bomb_compare':0,'pivot_com':2}
PURPOSES=['시작 조건을 먼저 확인','바뀌는 조건 또는 행동을 따라가기','변경 후 결과와 유지되는 조건 비교']

def animate(kind,target,seconds):
    cmd=['ffmpeg','-hide_banner','-loglevel','error','-y','-threads','2','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','30','-i','pipe:0','-an','-vf','fps=60','-filter_threads','2','-c:v','libx264','-preset','veryfast','-crf','18','-threads','2','-pix_fmt','yuv420p','-movflags','+faststart',str(target)]
    proc=subprocess.Popen(cmd,stdin=subprocess.PIPE,creationflags=subprocess.CREATE_NO_WINDOW)
    try:
        for frame in range(seconds*30):
            progress=min(1,max(0,(frame/30-1)/(seconds-2)))
            stage=min(2,int(progress*3))
            proc.stdin.write(render(kind,stage,progress).tobytes())
    finally:proc.stdin.close()
    assert proc.wait()==0,target

def make(ep,animation=False):
    source,work,_=paths(ep);folder=work/'details';folder.mkdir(parents=True,exist_ok=True)
    locked=sha(source/'narration.json');manifest={'episode':ep,'narrationSha256':locked,'scenes':{},'visualReviewed':False,'outputFormat':'1920x1080; y>=920 clear; PNG states and optional CPU animation','sourceAuditContactSheet':f'D:/YamyamProduction/design-specifics-18-teaching-v2/work/diagram-audit-13-18/{ep}-existing.jpg'}
    contacts=[]
    for sid,(kind,anchors) in SPECS[ep].items():
        scene={'title':kind,'assets':[],'limitations':['자체 원리 모형이며 게임 내부 수치·축 좌표 측정 화면이 아님']}
        for stage,anchor in enumerate(anchors):
            image=render(kind,stage);target=folder/f'{sid}-{stage:02}.png';image.save(target)
            scene['assets'].append({'path':str(target),'sha256':sha(target),'sentenceIndex':anchor,'purpose':PURPOSES[min(stage,2)],'visualReviewed':False,'stage':stage})
            if stage in (0,len(anchors)-1):contacts.append((sid,stage,image))
        if animation and kind in ANIMATED:
            target=folder/f'{sid}-{kind}.mp4';seconds=ANIMATED[kind];animate(kind,target,seconds)
            scene['animation']={'path':str(target),'sha256':sha(target),'sentenceIndex':ANIMATION_ANCHORS[kind],'purpose':'동일 카메라에서 원인→상태 변화→결과를 연속 확인','frames':seconds*60,'fps':60,'startFrame':0,'endFrame':seconds*60,'visualReviewed':False}
        manifest['scenes'][sid]=scene
    sheet=Image.new('RGB',(960*2,540*((len(contacts)+1)//2)),BG)
    for i,(sid,stage,im) in enumerate(contacts):
        thumb=im.resize((960,540),Image.Resampling.LANCZOS)
        ImageDraw.Draw(thumb).text((36,470),f'{ep} / scene {sid} / state {stage}',font=font(28),fill=WHITE)
        sheet.paste(thumb,((i%2)*960,(i//2)*540))
    sheet.save(folder/'contact.jpg',quality=88);save(folder/'manifest.json',manifest)
    assert sha(source/'narration.json')==locked
    print(ep,folder,len(contacts),'states sampled; awaiting visual QA',flush=True)

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('episodes',nargs='+',choices=SPECS);parser.add_argument('--animate',action='store_true')
    args=parser.parse_args()
    for ep in args.episodes:make(ep,args.animate)
