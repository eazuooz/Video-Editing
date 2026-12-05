"""Sentence-anchored, independently authored body diagrams for DS07–DS12.

No narration, sources, timeline or ending cards are mutated. Static visual states
augment the existing motion studies; they do not impersonate game telemetry.
PNG assets are native 1920x1080 and reserve y >= 920 for final subtitles.
"""
import argparse
import json
import math
import re
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from config import paths, save, sha

BG = '#0a110d'; PANEL = '#14241a'; LINE = '#3b5848'
WHITE = '#f5f4ec'; GOLD = '#f2d786'; TEAL = '#79d2ca'
CORAL = '#f08a75'; MUTED = '#9db4a7'; BLUE = '#69add0'

@lru_cache(maxsize=20)
def font(size):
    return ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf', size)

def text(d,xy,value,size=44,color=WHITE,anchor='lt'):
    bounds=d.textbbox(xy,value,font=font(size),anchor=anchor)
    assert bounds[0]>=0 and bounds[2]<=1920 and bounds[3]<920,(value,bounds)
    d.text(xy,value,font=font(size),fill=color,anchor=anchor)

def dot(d,x,y,r=15,c=TEAL):d.ellipse((x-r,y-r,x+r,y+r),fill=c)

def arrow(d,a,b,c=TEAL,w=7):
    d.line((a,b),fill=c,width=w)
    ang=math.atan2(b[1]-a[1],b[0]-a[0]);r=23
    d.polygon([b,(b[0]-r*math.cos(ang-.48),b[1]-r*math.sin(ang-.48)),
                  (b[0]-r*math.cos(ang+.48),b[1]-r*math.sin(ang+.48))],fill=c)

def dashed(d,a,b,c=LINE,w=4):
    dist=math.dist(a,b)
    for s in range(0,int(dist),24):
        p=s/dist;q=min(s+13,dist)/dist
        d.line((a[0]+(b[0]-a[0])*p,a[1]+(b[1]-a[1])*p,
                a[0]+(b[0]-a[0])*q,a[1]+(b[1]-a[1])*q),fill=c,width=w)

def box(d,r,label=None,c=LINE,size=44):
    d.rounded_rectangle(r,radius=10,fill=PANEL,outline=c,width=3)
    if label:text(d,((r[0]+r[2])/2,(r[1]+r[3])/2),label,size,c if c!=LINE else WHITE,'mm')

def actor(d,x,y,c=TEAL,s=1,pose='stand'):
    dot(d,x,y-116*s,20*s,c)
    d.line((x,y-94*s,x,y-40*s),fill=c,width=int(15*s))
    if pose=='punch':
        d.line((x-25*s,y-56*s,x,y-78*s,x+58*s,y-78*s),fill=c,width=int(12*s))
    else:d.line((x-32*s,y-57*s,x,y-78*s,x+32*s,y-57*s),fill=c,width=int(12*s))
    d.line((x-25*s,y,x,y-40*s,x+25*s,y),fill=c,width=int(13*s))

def base(title,sub=None):
    im=Image.new('RGB',(1920,1080),BG);d=ImageDraw.Draw(im)
    text(d,(72,52),title,62,GOLD)
    text(d,(1848,145),'원리 도식',40,MUTED,'rt')
    d.line((72,205,1848,205),fill=LINE,width=2)
    if sub:text(d,(72,232),sub,44)
    return im,d

def footer(d,value):text(d,(960,858),value,44,MUTED,'mm')

def twins(d,left,right,left_color=TEAL,right_color=CORAL,bottom=790):
    for x,label,c in [(72,left,left_color),(1000,right,right_color)]:
        box(d,(x,325,x+848,bottom))
        text(d,(x+36,345),label,46,c)

def ledge(d,x,y,leave=False,c=TEAL,pose='stand',scale=1):
    """Local platform geometry: ground ends at x+570, y is ground top."""
    d.rectangle((x,y,x+570,y+23),fill=LINE)
    dashed(d,(x+570,y-240),(x+570,min(y+140,710)),GOLD)
    actor(d,x+(640 if leave else 535),y+(100 if leave else 0),c,scale,pose)
    arrow(d,(x+160,y-90),(x+(620 if leave else 500),y-90),c)

def route(d,points,c=LINE,w=22):
    d.line(points,fill=c,width=w,joint='curve')
    for x,y in points:dot(d,x,y,w/2,c)

def render(kind,stage=0):
    if kind=='speed':
        im,d=base('속력을 비교하는 두 기준','같은 시간에 간 거리 · 같은 거리를 가는 시간')
        twins(d,'같은 시간','같은 거리')
        for row,(y,c) in enumerate([(485,TEAL),(680,CORAL)]):
            d.line((130,y,825,y),fill=LINE,width=5)
            distance=330 if row==0 else 590
            arrow(d,(140,y),(140+distance,y),c,9);dot(d,140+distance,y,22,c)
            text(d,(140,y+35),'짧게 이동' if row==0 else '멀리 이동',40,c)
            arrow(d,(1070,y),(1730,y),c,9);dot(d,1730,y,22,c)
            text(d,(1070,y+35),'오래 걸림' if row==0 else '빨리 도착',40,c)
            d.line((1430,y+60,1780,y+60),fill=LINE,width=8)
            d.line((1430,y+60,1780 if row==0 else 1605,y+60),fill=c,width=8)
        footer(d,'거리 ÷ 시간 = 속력 · 비교하는 두 단위를 먼저 맞춥니다.')
    elif kind=='pixel':
        im,d=base('픽셀 퍼 프레임을 한 장씩 읽기','화면의 칸 → 다음 프레임의 위치 → 이동 경로')
        for i,cx in enumerate([340,960,1580]):
            text(d,(cx,342),['지금 프레임','다음 프레임','그다음 프레임'][i],46,GOLD,'mm')
            x=cx-220;y=420
            for col in range(12):d.line((x+col*40,y,x+col*40,y+200),fill=LINE,width=2)
            for row in range(6):d.line((x,y+row*40,x+440,y+row*40),fill=LINE,width=2)
            for j in range(i):d.rectangle((x+(1+j*2)*40,y+80,x+(2+j*2)*40,y+120),outline=MUTED,width=3)
            d.rectangle((x+(1+i*2)*40,y+80,x+(2+i*2)*40,y+120),fill=TEAL)
            if i:arrow(d,(x+(i*2-1)*40+20,y+165),(x+(i*2+1)*40+20,y+165),GOLD,5)
            text(d,(cx,700),'한 장마다 같은 칸 수 이동',40,TEAL,'mm')
        footer(d,'설명용 격자 · 여기서는 매 프레임의 이동 간격을 일정하게 둡니다.')
    elif kind=='viewport':
        im,d=base('같은 픽셀 간격 · 다른 화면 폭','이동 간격과 시간은 고정하고 가로폭만 바꿉니다.')
        for y,width,label in [(405,650,'좁은 화면'),(650,1360,'넓은 화면')]:
            text(d,(80,y-65),label,44,GOLD)
            x=350;d.rectangle((x,y-30,x+width,y+100),outline=MUTED,width=4)
            for step in range(14):
                xx=x+20+step*50
                if xx<=x+width:dot(d,xx,y+30,6,LINE)
            dot(d,x+620,y+30,23,TEAL)
            arrow(d,(x+20,y+72),(x+620,y+72),TEAL,6)
        text(d,(1060,445),'먼저 경계에 도착',44,CORAL)
        text(d,(1060,775),'아직 이동할 공간이 남음',44,TEAL)
        footer(d,'이동한 픽셀 수가 같아도 화면을 건너는 시간은 달라집니다.')
    elif kind=='world':
        im,d=base('게임 공간의 거리와 화면 속 거리를 분리하기','같은 이동을 카메라만 바꿔 봅니다.')
        twins(d,'멀리서 보는 카메라','가까이서 보는 카메라')
        for x,step,s in [(130,330,.7),(1070,650,1.15)]:
            actor(d,x+90,650,MUTED,s);actor(d,x+90+step,650,TEAL,s)
            arrow(d,(x+90,710),(x+90+step,710),TEAL)
            text(d,(x+390,750),'같은 월드 거리',44,GOLD,'mm')
        footer(d,'미터 / 초 같은 월드 단위는 카메라 확대와 별도로 유지합니다.')
    elif kind=='clocks':
        im,d=base('화면 프레임과 상태 계산의 틱','같은 실제 시간 · 서로 다른 역할의 시계')
        for y,label,step,c in [(420,'화면 그리기',85,TEAL),(660,'상태 계산',170,GOLD)]:
            text(d,(90,y),label,46,c,'lm');d.line((465,y,1740,y),fill=LINE,width=5)
            for x in range(465,1741,step):
                d.line((x,y-28,x,y+28),fill=c,width=5)
                if stage==1 and label=='화면 그리기' and x+40<=1740:d.line((x+40,y-18,x+40,y+18),fill=c,width=3)
        dashed(d,(465,365),(465,755),MUTED);dashed(d,(1740,365),(1740,755),MUTED)
        text(d,(465,775),'시작',40,MUTED,'mt');text(d,(1740,775),'같은 경과 시간',40,MUTED,'mt')
        footer(d,'고정 틱의 이동량 또는 초당 속력 × 지난 시간으로 이동을 정합니다.')
    elif kind=='speed_handoff':
        im,d=base('팀이 함께 정할 세 가지','숫자만 전달하지 않고 같은 장면을 함께 확인합니다.')
        cols=[(330,'게임 공간',TEAL),(960,'시간 기준',GOLD),(1590,'보이는 동작',CORAL)]
        for x,label,c in cols:
            box(d,(x-250,340,x+250,780));text(d,(x,390),label,48,c,'mm')
        arrow(d,(140,585),(500,585),TEAL);text(d,(330,690),'어느 길이 단위인가',40,TEAL,'mm')
        for x in range(780,1160,55):d.line((x,520,x,600),fill=GOLD,width=5)
        text(d,(960,690),'초인가, 고정 틱인가',40,GOLD,'mm')
        actor(d,1480,610,MUTED,.9);actor(d,1690,610,CORAL,.9)
        text(d,(1590,690),'이동과 발걸음이 맞나',40,CORAL,'mm')
        arrow(d,(600,545),(680,545));arrow(d,(1230,545),(1310,545))
        footer(d,'이동 · 시계 · 동작을 연결해 기록하고 같은 조건에서 다시 봅니다.')
    elif kind=='ledge_attack':
        im,d=base('공격은 이어 가고, 짧은 전진만 멈추기','같은 시작 위치 · 같은 공격 · 경계 규칙만 변경')
        twins(d,'모든 이동에 낙하 허용','공격에 딸린 전진 보호',CORAL,TEAL)
        ledge(d,115,600,stage>0,CORAL,'punch')
        ledge(d,1045,600,False,TEAL,'punch')
        text(d,(490,752),'공격 중 몸이 밖으로 이동',40,CORAL,'mm')
        text(d,(1430,752),'공격 유지 · 발은 끝선 안',40,TEAL,'mm')
        footer(d,'앞으로 걸어 나가는 선택과 제자리에서 공격하는 선택을 구분합니다.')
    elif kind=='ledge_named':
        im,d=base('이동 기술마다 다르게 맡긴 위험','지상에서 같은 가장자리에 닿는 상황을 비교합니다.')
        twins(d,'폭스 · 폭스 일루전','캡틴 팔콘 · 팔콘 킥')
        ledge(d,115,610,False,TEAL);ledge(d,1045,610,True,CORAL)
        text(d,(490,754),'지상 전진 → 끝에서 멈춤',40,TEAL,'mm')
        text(d,(1430,754),'전진 중 → 경계 밖으로',40,CORAL,'mm')
        footer(d,'앞으로 이동한다는 공통점만으로 낙하 규칙까지 같아지지는 않습니다.')
    elif kind=='ledge_phase':
        im,d=base('같은 기술도 도착하는 단계가 다릅니다','팔콘 킥 · 드릴 러시의 진행 단계 비교')
        twins(d,'전진 중 경계에 도착','마무리 중 경계에 도착',CORAL,TEAL)
        for x,leave,c in [(115,True,CORAL),(1045,False,TEAL)]:
            ledge(d,x,640,leave,c,scale=.8)
            d.rectangle((x+10,430,x+400,451),fill=CORAL)
            d.rectangle((x+400,430,x+720,451),fill=TEAL)
            mark=x+(190 if leave else 550)
            d.polygon([(mark,460),(mark-13,480),(mark+13,480)],fill=GOLD)
            text(d,(x+10,468),'전진',40,CORAL);text(d,(x+410,468),'마무리',40,TEAL)
        text(d,(490,752),'전진을 이어 경계 밖으로',40,CORAL,'mm')
        text(d,(1430,752),'경계에서 멈출 수 있음',40,TEAL,'mm')
        footer(d,'시작 위치를 바꾸면, 기술의 어느 단계에서 경계에 닿는지도 바뀝니다.')
    elif kind=='ledge_speed':
        im,d=base('요시 알 구르기 · 남은 속력으로 나누기','기술 이름은 같고, 경계에 닿을 때 속력은 다릅니다.')
        twins(d,'빠르게 구르는 상태','충분히 느려진 상태',CORAL,TEAL)
        for x,leave,c in [(115,True,CORAL),(1045,False,TEAL)]:
            d.rectangle((x,610,x+570,633),fill=LINE);dashed(d,(x+570,410),(x+570,710),GOLD)
            ex=x+(645 if leave else 525);ey=670 if leave else 560
            d.ellipse((ex-34,ey-50,ex+34,ey+50),outline=c,width=8)
            arrow(d,(x+120,520),(x+(470 if leave else 250),520),c,11)
        text(d,(490,752),'빠른 전진을 이어 감',40,CORAL,'mm')
        text(d,(1430,752),'끝에서 멈춤',40,TEAL,'mm')
        footer(d,'구르는 속력 조건을 더하면 같은 기술 안에서도 결과를 나눌 수 있습니다.')
    elif kind=='ledge_hold':
        im,d=base('짧은 접촉과 계속 가려는 입력','낭떠러지 쪽 입력을 얼마나 유지했는가')
        twins(d,'잠깐 닿은 입력','계속 누르는 입력')
        ledge(d,115,610,False,TEAL);ledge(d,1045,610,stage>0,CORAL)
        for x,length,c in [(115,170,TEAL),(1045,670,CORAL)]:
            d.line((x+20,445,x+720,445),fill=LINE,width=14)
            d.line((x+20,445,x+length,445),fill=c,width=14)
        text(d,(490,752),'끝에서 잠깐 멈춤',40,TEAL,'mm')
        text(d,(1430,752),'유지 조건을 채우면 넘어감',40,CORAL,'mm')
        footer(d,'몸이 다시 움직이는 조건을 입력의 지속과 함께 확인합니다.')
    elif kind=='ledge_parallel':
        im,d=base('경계와 나란한 성분을 살리기','위에서 본 발판 · 화살표를 두 방향으로 나눕니다.')
        twins(d,'대각선 입력 그대로','바깥 성분을 줄인 이동',CORAL,TEAL)
        for x in [72,1000]:
            d.rectangle((x+80,445,x+520,745),fill=LINE)
            d.line((x+520,415,x+520,760),fill=GOLD,width=5)
            dot(d,x+470,690,19,TEAL)
        arrow(d,(542,690),(717,480),CORAL,8)
        dashed(d,(542,690),(542,480),TEAL);dashed(d,(542,480),(717,480),CORAL)
        arrow(d,(1470,690),(1470,480),TEAL,10)
        text(d,(646,635),'바깥',40,CORAL)
        text(d,(1580,545),'길을 따라',40,TEAL);text(d,(1580,600),'이동',40,TEAL)
        footer(d,'전체 입력을 막기보다, 따라가려던 길의 방향을 유지하는 보정입니다.')
    elif kind=='height':
        im,d=base('같은 지도 좌표 · 다른 높이','두 통로를 위에서 본 모습과 옆에서 본 모습')
        twins(d,'위에서 본 지도','옆에서 본 공간')
        route(d,[(175,570),(800,570)],TEAL,26)
        route(d,[(490,430),(490,720)],CORAL,26)
        dot(d,490,570,25,GOLD);text(d,(490,750),'겹쳐 보이는 위치',40,GOLD,'mm')
        for y,c,label in [(480,TEAL,'위 통로'),(680,CORAL,'아래 통로')]:
            route(d,[(1095,y),(1740,y)],c,22);dot(d,1440,y,23,c)
            text(d,(1100,y-65),label,40,c)
        dashed(d,(1440,490),(1440,665),GOLD)
        footer(d,'평면의 좌표만 같아도, 실제로 도달해야 하는 높이는 다를 수 있습니다.')
    elif kind=='map_cycle':
        im,d=base('지도와 이동 사이에 기억할 간격이 생깁니다','열어 보기 → 경로 기억 → 닫고 이동 → 다시 확인')
        centers=[290,740,1190,1640]
        for x in centers:box(d,(x-180,340,x+180,720))
        route(d,[(180,585),(245,585),(245,465),(370,465)],TEAL,9)
        text(d,(290,660),'지도 읽기',44,TEAL,'mm')
        d.rounded_rectangle((660,435,820,585),35,outline=GOLD,width=7)
        text(d,(740,510),'?',70,GOLD,'mm');text(d,(740,660),'경로 기억',44,GOLD,'mm')
        actor(d,1140,580,TEAL);arrow(d,(1190,540),(1305,540),TEAL)
        text(d,(1190,660),'실제 이동',44,TEAL,'mm')
        route(d,[(1530,585),(1595,585),(1595,465),(1720,465)],CORAL,9)
        text(d,(1640,660),'다시 열기',44,CORAL,'mm')
        for x in centers[:-1]:arrow(d,(x+190,525),(x+255,525),GOLD)
        footer(d,'자주 필요한 다음 방향은 이동 화면 곁에서도 읽을 수 있게 합니다.')
    elif kind=='map_priority':
        im,d=base('현재 필요한 판단에 맞춰 정보의 비중을 바꾸기','통로를 고를 때와 공격을 피할 때')
        twins(d,'길 찾기 · 지도에 집중','즉시 회피 · 플레이에 집중')
        route(d,[(180,680),(180,480),(440,480),(440,650),(760,650)],TEAL,22)
        dot(d,180,680,22,GOLD);dot(d,760,650,22,CORAL)
        text(d,(490,750),'연결된 통로를 크게 봄',40,TEAL,'mm')
        actor(d,1350,690,TEAL,1.4);dot(d,1620,545,35,CORAL);arrow(d,(1570,560),(1425,625),CORAL)
        route(d,[(1690,460),(1760,460),(1760,530)],MUTED,6)
        text(d,(1430,750),'캐릭터와 공격을 크게 봄',40,CORAL,'mm')
        footer(d,'지도 선과 표식의 밀도를 조절해, 지금 중요한 대상을 가리지 않습니다.')
    elif kind=='map_world':
        im,d=base('멀리 갈 경로와 지금 피할 장애물','지도와 실제 공간이 서로 다른 질문에 답합니다.')
        twins(d,'지도 · 어느 길로 돌아가나','공간 · 바로 앞에서 어디로 가나')
        route(d,[(160,680),(350,680),(350,490),(750,490)],TEAL,25)
        d.rectangle((440,530,660,690),fill=LINE);dot(d,160,680,20,GOLD)
        arrow(d,(490,490),(740,490),GOLD);text(d,(490,750),'멀리 이어진 연결 관계',40,TEAL,'mm')
        d.polygon([(1090,735),(1310,460),(1560,460),(1810,735)],fill=PANEL,outline=LINE,width=6)
        d.rectangle((1370,405,1510,600),fill=GOLD)
        d.rectangle((1190,605,1300,730),fill=MUTED)
        actor(d,1540,735,TEAL,.7);arrow(d,(1530,675),(1460,610),TEAL)
        footer(d,'플레이어가 지금 찾는 답을 실제로 보는 화면에 배치합니다.')
    elif kind=='clock_bad':
        im,d=base('계산 횟수에 게임 시간이 묶였을 때','같은 실제 시간에 더 많이 계산하면 더 많이 진행됩니다.')
        twins(d,'기존 계산 빈도','더 잦은 계산')
        for x,step,left,c in [(72,95,430,TEAL),(1000,47,170,CORAL)]:
            d.line((x+60,470,x+775,470),fill=LINE,width=5)
            for xx in range(x+60,x+776,step):d.line((xx,442,xx,498),fill=c,width=5)
            text(d,(x+60,530),'계산할 때마다 같은 양 감소',40,c)
            d.rectangle((x+60,630,x+775,675),fill=LINE)
            d.rectangle((x+60,630,x+left,675),fill=c)
            text(d,(x+60,715),'남은 게임 시간',40,c)
        footer(d,'시간 비교 모형 · 같은 실제 시간이어도 게임 안의 제한 시간이 다릅니다.')
    elif kind=='hardware':
        im,d=base('튜닝한 장치와 판매하는 장치','시작 상태를 맞추고, 같은 실제 시간이 지난 뒤를 비교합니다.')
        twins(d,'개발용 기판','최종 판매 기기')
        for x,c in [(72,TEAL),(1000,CORAL)]:
            d.rounded_rectangle((x+120,440,x+720,650),20,outline=c,width=8)
            d.rectangle((x+260,470,x+590,600),outline=LINE,width=4)
            dot(d,x+180,545,35,c)
            text(d,(x+425,535),'같은 시작 상태',40,c,'mm')
            text(d,(x+425,735),'기다린 시간 · 남은 양 비교',40,c,'mm')
        footer(d,'기기 차이를 보기 전에 저장 데이터와 설정부터 같게 둡니다.')
    elif kind=='controlled':
        im,d=base('결과 차이를 좁히는 비교 조건','입력과 시작 상태를 복제하고, 바꾸는 조건만 분리합니다.')
        box(d,(70,365,565,720))
        text(d,(317,405),'공통으로 맞추기',46,GOLD,'mm')
        for y,s in [(480,'시작 상태 · 저장 데이터'),(555,'입력 순서 · 게임 설정'),(630,'실제로 기다린 시간')]:
            text(d,(317,y),s,40,WHITE,'mm')
        for y,label,c in [(435,'개발 기기 / 빌드 A',TEAL),(670,'최종 기기 / 빌드 A',CORAL)]:
            arrow(d,(590,535),(775,y),GOLD)
            box(d,(800,y-70,1390,y+70),label,c,44)
            arrow(d,(1415,y),(1560,y),c)
            dot(d,1640,y,42,c)
        dashed(d,(1640,490),(1640,610),GOLD)
        text(d,(1640,800),'결과 상태 비교',44,GOLD,'mm')
        footer(d,'기기 비교와 빌드 비교는 분리하고, 달라진 조건을 하나씩 좁힙니다.')
    elif kind=='shared_ai':
        im,d=base('공통 로직을 바꾸면 함께 확인할 범위가 넓어집니다','하나의 판단 규칙 → 여러 모드와 캐릭터')
        box(d,(100,435,660,650),'공통 행동 판단',TEAL,52)
        for y,label,c in [(380,'도전자 전투',CORAL),(560,'모험 모드',GOLD),(740,'다른 캐릭터의 행동',TEAL)]:
            arrow(d,(700,540),(1110,y),c)
            box(d,(1150,y-66,1780,y+66),label,c,44)
        footer(d,'한 공격의 성공뿐 아니라 접근 · 회피 · 다음 행동까지 다시 확인합니다.')
    elif kind=='patch_scope':
        im,d=base('업데이트는 바뀐 범위를 따로 읽습니다','공식 변경 기록의 두 항목을 분리합니다.')
        twins(d,'버전 1.2.0','버전 4.0.0')
        d.line((195,600,800,600),fill=LINE,width=12)
        dot(d,650,600,20,MUTED);arrow(d,(620,600),(400,600),TEAL,10)
        box(d,(1160,440,1755,565),'아주 쉬움',CORAL,58)
        text(d,(1455,620),'+ 새 선택지',44,CORAL,'mm')
        actor(d,330,535,TEAL,.85);actor(d,650,535,MUTED,.85)
        text(d,(490,720),'도전자 전투 난도 조정',44,TEAL,'mm')
        text(d,(1430,720),'모험 모드 난도 추가',44,CORAL,'mm')
        footer(d,'변경된 내용과 최초 문제가 생긴 원인은 서로 다른 확인 항목입니다.')
    elif kind=='release':
        im,d=base('업데이트 가능 여부와 출시 검증','최종 빌드와 판매 기기를 함께 확인하는 지점은 같습니다.')
        box(d,(90,440,570,640),'출시 전 검증',GOLD,52)
        for y,c,label in [(390,TEAL,'업데이트 가능'),(700,CORAL,'업데이트 어려움')]:
            arrow(d,(600,540),(855,y),c);box(d,(880,y-72,1450,y+72),label,c,46)
            arrow(d,(1480,y),(1770,y),c)
        text(d,(1590,490),'수정 뒤 재검사',40,TEAL,'mm')
        text(d,(1580,800),'출고 상태가 오래 유지',40,CORAL,'mm')
        footer(d,'수정 기회가 있어도, 수정 전의 경험과 수정 검증에 드는 시간은 남습니다.')
    elif kind=='clock_good':
        im,d=base('성능 개선과 게임 진행을 함께 비교하기','같은 입력 · 같은 실제 시간 → 같은 위치와 제한 시간')
        twins(d,'기존 화면 빈도','더 잦은 화면 갱신')
        for x,step,c in [(72,95,TEAL),(1000,47,CORAL)]:
            for xx in range(x+65,x+780,step):d.line((xx,435,xx,485),fill=c,width=4)
            text(d,(x+65,505),'화면 갱신',40,c)
            d.line((x+65,620,x+780,620),fill=LINE,width=5);dot(d,x+470,620,23,GOLD)
            text(d,(x+65,555),'구슬 위치',40,GOLD)
            d.rectangle((x+65,695,x+780,730),fill=LINE);d.rectangle((x+65,695,x+495,730),fill=TEAL)
            text(d,(x+65,735),'남은 제한 시간',40,TEAL)
        footer(d,'시간 비교 모형 · 화면 갱신 횟수가 달라도 게임 시계는 같은 결과에 도달합니다.')
    elif kind=='analog':
        im,d=base('방향과 얼마나 기울였는지는 다른 정보','십자키의 방향 · 아날로그 스틱의 방향과 크기')
        twins(d,'십자키','아날로그 스틱')
        d.polygon([(430,450),(550,450),(550,525),(625,525),(625,645),(550,645),(550,720),(430,720),(430,645),(355,645),(355,525),(430,525)],fill=LINE)
        arrow(d,(490,600),(490,475),TEAL,11)
        for rr in [65,130,180]:d.ellipse((1430-rr,585-rr,1430+rr,585+rr),outline=LINE,width=4)
        arrow(d,(1430,585),(1555,460),CORAL,9);dot(d,1475,540,15,TEAL)
        text(d,(1700,465),'방향',40,CORAL,'mm');text(d,(1700,625),'기울기 크기',40,GOLD,'mm')
        footer(d,'같은 방향 안에서도 작은 기울기와 큰 기울기를 다른 이동량에 연결합니다.')
    elif kind=='flick':
        im,d=base('같은 끝 위치 · 다른 도달 시간','최종 위치만으로는 빠르게 튕긴 입력을 구분하기 어렵습니다.')
        twins(d,'천천히 기울이기','빠르게 기울이기')
        for x,c,fast in [(72,TEAL,False),(1000,CORAL,True)]:
            cx=x+170;cy=565
            d.ellipse((cx-90,cy-90,cx+90,cy+90),outline=LINE,width=6)
            arrow(d,(cx,cy),(cx+65,cy-65),c);dot(d,cx+65,cy-65,17,c)
            ox=x+365;oy=690
            arrow(d,(ox,oy),(x+785,oy),MUTED,4);arrow(d,(ox,oy),(ox,435),MUTED,4)
            d.line([(ox,oy),(ox+(65 if fast else 325),465),(x+765,465)],fill=c,width=8)
            dashed(d,(ox,515),(x+765,515),GOLD)
            text(d,(x+565,735),'시간 →',40,MUTED,'mm')
            text(d,(x+550,420),'기울기 크기',40,c,'mm')
        footer(d,'짧은 시간 안에 기울기가 커지는 움직임을 플릭 입력으로 구분합니다.')
    elif kind=='intent':
        im,d=base('원하는 행동과 입력으로 나온 행동을 비교하기','의도 → 손동작 → 판정 → 화면 결과')
        for x,label,c in [(300,'천천히 걷기',TEAL),(960,'빠르게 방향 변경',GOLD),(1620,'대시 발생',CORAL)]:
            box(d,(x-245,360,x+245,780));text(d,(x,710),label,44,c,'mm')
        actor(d,300,610,TEAL)
        d.ellipse((870,470,1050,650),outline=LINE,width=5);arrow(d,(960,560),(1020,500),GOLD,10)
        actor(d,1580,610,CORAL);arrow(d,(1640,545),(1800,545),CORAL,10)
        arrow(d,(560,550),(695,550),GOLD);arrow(d,(1225,550),(1355,550),CORAL)
        footer(d,'설정 전후에는 걷기 · 대시 · 공격을 따로 시도해 바뀐 입력을 확인합니다.')
    elif kind=='input_choice':
        im,d=base('장치 기능보다 먼저 구분할 행동을 정하기','필요한 선택에 맞는 입력 정보만 연결합니다.')
        for y,label,c in [(390,'정밀하게 이동',TEAL),(570,'빠르게 달리기',GOLD),(750,'목표를 가리키기',CORAL)]:
            box(d,(90,y-65,670,y+65),c=c)
            text(d,(435,y),label,44,c,'mm')
            arrow(d,(710,y),(1030,y),c)
            if y<700:
                actor(d,185,y+45,c,.65)
                if y==570:arrow(d,(225,y),(275,y),c,6)
            else:
                d.ellipse((140,y-40,220,y+40),outline=c,width=5)
                d.line((130,y,230,y),fill=c,width=4);d.line((180,y-50,180,y+50),fill=c,width=4)
        for y,label,c in [(390,'스틱의 방향과 기울기',TEAL),(570,'버튼 또는 빠른 플릭',GOLD),(750,'포인터의 위치',CORAL)]:
            box(d,(1080,y-65,1800,y+65),c=c)
            text(d,(1520,y),label,42,c,'mm')
            if y==390:
                d.ellipse((1130,y-40,1210,y+40),outline=c,width=4)
                arrow(d,(1170,y),(1200,y-30),c,5)
            elif y==570:dot(d,1170,y,32,c)
            else:d.polygon([(1150,y-40),(1150,y+35),(1170,y+15),(1200,y+15)],fill=c)
        footer(d,'받을 수 있는 모든 정보를 쓰기보다, 행동을 구분하는 데 필요한 정보를 고릅니다.')
    elif kind=='known_new':
        im,d=base('알고 있는 동작에서 새 행동으로 연결하기','점프의 기본 약속 위에 새로운 조건을 더합니다.')
        twins(d,'익숙한 점프','대상에 맞춘 추가 입력')
        for x in [72,1000]:
            d.line((x+65,710,x+780,710),fill=LINE,width=14)
            actor(d,x+160,710,TEAL,.9)
        d.rectangle((500,590,650,710),fill=LINE)
        d.arc((240,430,740,840),190,335,fill=TEAL,width=7)
        d.polygon([(1490,490),(1530,535),(1490,580),(1450,535)],fill=CORAL)
        d.arc((1170,430,1670,840),190,300,fill=TEAL,width=7)
        box(d,(1550,425,1805,505),'추가 입력',CORAL,40)
        arrow(d,(1555,540),(1520,540),CORAL)
        text(d,(490,755),'장애물을 넘어가기',40,TEAL,'mm')
        text(d,(1430,755),'대상과 타이밍 함께 익히기',40,CORAL,'mm')
        footer(d,'이미 아는 부분과 새로 배워야 하는 조건을 함께 보여 줍니다.')
    elif kind=='practice':
        im,d=base('눌렀다는 확인과 목표 해결의 차이','같은 점프 버튼을 무엇에 쓰게 하는가')
        twins(d,'명령을 차례로 따라 하기','눈앞의 장애물 넘기')
        box(d,(190,440,800,540),'점프 버튼을 누르세요',TEAL,44)
        d.line([(360,640),(430,705),(600,600)],fill=TEAL,width=14)
        text(d,(490,750),'입력 확인',40,TEAL,'mm')
        d.line((1080,710,1780,710),fill=LINE,width=12)
        d.rectangle((1400,570,1500,710),fill=LINE)
        actor(d,1230,710,MUTED);actor(d,1650,710,CORAL)
        d.arc((1220,400,1690,850),195,345,fill=CORAL,width=8)
        text(d,(1430,755),'같은 행동으로 진행 성공',40,CORAL,'mm')
        footer(d,'연습의 성공을 실제 플레이에서 필요한 결과와 연결합니다.')
    elif kind=='watch_try':
        im,d=base('보여 준 동작을 직접 성공시킬 기회','동작 이해 → 입력 타이밍 → 결과 확인 → 다시 시도')
        twins(d,'안내 영상을 본다','직접 목표를 해결한다',bottom=820)
        d.rectangle((185,425,805,680),outline=LINE,width=6)
        d.polygon([(440,490),(440,615),(565,552)],fill=TEAL)
        text(d,(490,750),'어떤 움직임인지 이해',40,TEAL,'mm')
        box(d,(1080,440,1360,530),'내 입력',CORAL,44)
        arrow(d,(1390,485),(1580,485),CORAL)
        d.rectangle((1550,560,1650,680),fill=LINE)
        actor(d,1730,680,CORAL,.75)
        d.line([(1750,670),(1780,670),(1780,740),(1160,740),(1160,560)],fill=GOLD,width=6)
        arrow(d,(1160,580),(1160,540),GOLD,6)
        text(d,(1450,785),'결과를 보고 다시 시도',40,CORAL,'mm')
        footer(d,'영상으로 본 동작과 내가 눌러 만든 동작을 연결하면 타이밍을 배울 수 있습니다.')
    elif kind=='learner_paths':
        im,d=base('처음인 사람의 재시도와 아는 사람의 진행','같은 목표에 도착하되 필요한 연습량은 다릅니다.')
        twins(d,'처음 해 보는 플레이어','이미 익숙한 플레이어',bottom=820)
        for x,c in [(72,TEAL),(1000,CORAL)]:
            actor(d,x+150,680,c);d.rectangle((x+420,565,x+520,680),fill=LINE)
            d.line((x+60,690,x+780,690),fill=LINE,width=10)
            arrow(d,(x+180,500),(x+710,500),c,8)
            text(d,(x+730,750),'다음 장소',40,c,'mm')
        d.line([(610,620),(680,620),(680,790),(265,790),(265,715)],fill=GOLD,width=6)
        arrow(d,(265,745),(265,710),GOLD)
        box(d,(155,395,800,463),'짧은 안내 + 다시 시도할 공간',TEAL,40)
        box(d,(1105,395,1760,463),'알고 있는 행동으로 바로 진행',CORAL,40)
        footer(d,'성공을 확인할 결과를 두고, 같은 설명을 오래 기다리는 부담을 줄입니다.')
    else:raise ValueError(kind)
    # Guaranteed caption-safe region, including lines that extend below body.
    d.rectangle((0,920,1919,1079),fill=BG)
    return im

# Scene keys and sentence anchors refer to the current locked narration.
# Multiple states are only supplied where they disclose a new condition/result.
SPECS = {
 'DS07':{'02':('speed',[0]),'03':('pixel',[1]),'04':('viewport',[0]),
         '05':('world',[2]),'06':('clocks',[1,3]),'11':('speed_handoff',[1])},
 'DS08':{'03':('ledge_attack',[0,3]),'05':('ledge_named',[0]),
         '06':('ledge_phase',[0]),'07':('ledge_speed',[0]),
         '08':('ledge_hold',[0,1]),'09':('ledge_parallel',[1])},
 'DS09':{'03':('height',[1]),'04':('map_cycle',[0]),
         '06':('map_priority',[0]),'08':('map_world',[0])},
 'DS10':{'04':('clock_bad',[0]),'06':('hardware',[0]),'07':('controlled',[0]),
         '10':('shared_ai',[0]),'11':('release',[0]),'12':('clock_good',[0])},
 'DS11':{'02':('analog',[0]),'03':('flick',[0]),
         '06':('intent',[0]),'08':('input_choice',[0])},
 'DS12':{'02':('known_new',[2]),'04':('practice',[0]),
         '06':('watch_try',[0]),'09':('learner_paths',[0])},
}
EXTRAS={'DS10':{'10':[(2,'patch_scope',0)]}}
LIMITATIONS={
 'DS08':['폭스/팔콘/메타 나이트/요시 조건은 연구 대본에 근거한 원리 도식. 독립 실제 영상에서 같은 조건의 재현을 검증한 화면은 아님.',
         '동작 구간·속력·유지 입력은 개념 비교이며 실제 프레임 수, 임계속도 또는 유지시간 수치를 주장하지 않음.'],
 'DS10':['무시킹 처리속도 가설과 스매시 초기 난도 원인은 확정 원인으로 표시하지 않음.',
         '시간 모형의 눈금 수와 바 길이는 설명용 상대 비교이며 소매 게임의 실측 수치가 아님.',
         '버전 1.2.0 도전자 난도, 4.0.0 모험 아주 쉬움은 source-review updateEvidence로 구분한 변경 기록.'],
 'DS11':['플릭 도식은 실제 입력 로그가 아닌 개념 모형. 민감도 설정이 모든 걷기/대시 조건을 바꾼다고 주장하지 않음.'],
 'DS12':['캐릭터 실루엣과 장애물은 일반 원리 모형. 컵헤드 패리 자체의 충돌·시간 데이터를 재현한 것은 아님.']
}

def make(ep):
    source,work,_=paths(ep);folder=work/'details';folder.mkdir(parents=True,exist_ok=True)
    narration=source/'narration.json';locked=sha(narration)
    scenes={s['id']:s for s in json.loads(narration.read_text(encoding='utf-8'))['scenes']}
    result={'episode':ep,'narrationSha256':locked,'scenes':{},'visualReviewed':False,
            'sourceAuditContactSheet':f'D:/YamyamProduction/design-specifics-18-teaching-v2/work/source-audit/{ep}/existing-diagrams.jpg',
            'format':'1920x1080 PNG; all text >=40px; y>=920 caption safe; body only'}
    images=[]
    for sid,(kind,anchors) in SPECS[ep].items():
        record={'title':scenes[sid]['title'],'assets':[],
                'limitations':LIMITATIONS.get(ep,['자체 원리 도식이며 게임 내부 수치를 측정한 화면이 아님.'])}
        states=[(anchor,kind,n) for n,anchor in enumerate(anchors)]
        states+=EXTRAS.get(ep,{}).get(sid,[])
        for n,(anchor,which,state) in enumerate(states):
            sentences=re.split(r'(?<=[.!?])\s+',' '.join(scenes[sid]['lines']))
            assert 0<=anchor<len(sentences),(ep,sid,anchor)
            im=render(which,state);path=folder/f'{sid}-{n:02d}.png';im.save(path)
            record['assets'].append({'path':str(path),'sha256':sha(path),'sentenceIndex':anchor,
              'purpose':f'{scenes[sid]["title"]}: {sentences[anchor]}',
              'visualReviewed':False,'kind':which,'state':state})
            images.append((sid,n,im))
        result['scenes'][sid]=record
    # Four-panel proof sheets allow inspection without huge tool responses.
    for page in range(math.ceil(len(images)/4)):
        sheet=Image.new('RGB',(1920,1080),BG)
        for i,(sid,n,im) in enumerate(images[page*4:page*4+4]):
            thumb=im.resize((960,540),Image.Resampling.LANCZOS)
            ImageDraw.Draw(thumb).text((36,480),f'{ep} / scene {sid} / state {n}',font=font(28),fill=WHITE)
            sheet.paste(thumb,((i%2)*960,(i//2)*540))
        sheet.save(folder/f'contact-{page+1:02}.jpg',quality=90)
    save(folder/'manifest.json',result)
    assert sha(narration)==locked
    print(ep,len(images),'body plates created; visual review pending',flush=True)

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('episodes',nargs='+',choices=SPECS)
    for ep in ap.parse_args().episodes:make(ep)
