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


def guidance(i,row):
    stained = int(row['stain'])
    filled = '색칠 성공' if stained==1 else '아직 닿지 않음'
    if i==2:
        return '왜 다른 칸에 묻었을까?', '가운데를 선택', '옆 칸에 묻음' if stained else '붓은 어디로?'
    if i in (3,4):
        return '직접 만든 방에서 다시 볼게요', '화면 가운데', '작은 원'
    if i in (5,6):
        return '선이 처음 닿은 곳을 찾기', '눈에서 벽까지', '레이캐스팅' if i==6 else '가운데 한 칸'
    if i==9:
        return '선 두 개의 출발점은?', '노란 선은 눈', '푸른 선은 손'
    if i in (10,11):
        return '옆에서 본 두 높이', '눈높이가 기준', '손은 40 cm 아래' if i==11 else '눈에서 앞으로'
    if i==12:
        return '위에서 본 좌우 간격', '눈에서 오른쪽', '손까지 20 cm'
    if i<=15:
        return '같은 방향으로 나란히', '시작점이 달라요', '다른 칸에 닿아요' if stained else '평행한 두 선'
    if i<=22:
        shift = float(row['shift'])
        if i==16:return '벽이 멀리 있다면?', '가운데 칸', '오른쪽 아래 칸'
        if i<=18:return '두 점의 가로 간격만 비교', '벽까지 2 m', '실제 너비 20 cm'
        # The numbers belong to the original 1080-square camera, before compositing.
        return ('화면 가로 1,080픽셀 기준' if i!=22 else '한 칸의 너비도 두 배',
                f'벽까지 {108 / shift:.1f} m',f'화면 간격 {shift:.0f} px')
    if i in (23,24):
        return '가운데 칸만 칠하면 될까?', '눈이 고른 칸', '먼저 테두리'
    if i in (25,26):
        return '붓끝을 선택한 칸으로', '손에서 출발', '두 칸이 일치' if stained else '붓을 기울여요'
    if i in (28,29):
        return '눈과 손 사이에 선반을 두면?', '가운데는 보여요', '손은 더 낮아요'
    if i in (30,31,32):
        return '잘못된 예시  ·  선반 무시', '벽에는 색이 묻음' if stained else '보이는 칸을 선택', '선반을 통과' if stained else '손의 경로는?'
    if i in (33,34):
        return '첫째, 어떤 칸이 보일까?', '눈에서 확인', '테두리만 표시' if i==34 else '두 가지 질문'
    if i in (35,36):
        return '둘째, 그 칸까지 닿을까?', '손에서 확인', '선반에 막혀요'
    if i==37:
        raised = round(100*(float(row['hand'])+.40))
        return '손만 위로 올리면?', f'손을 {raised} cm 위로' if raised else '처음 손 높이',filled
    if i in (38,39,40):
        return '장애물이 없어도 확인할 것', '벽까지 2 m', '붓은 최대 1.2 m' if i>=39 else '길이가 부족해요'
    if i==41:
        return '한 걸음 다가가면?', f"필요한 길이 {float(row['travel']):.2f} m",filled
    if i==42:
        return '처음과 똑같은 실수', '눈과 나란히', '다른 칸에 묻음' if stained else '손에서 앞으로'
    if i==43:
        return '눈으로 고르고 손으로 확인', '막힘과 거리 확인',filled
    raise ValueError(i)


def guide(d,i,row):
    def xy(j):
        return tuple(round(float(row[key+str(j)])*902/1080) for key in 'xy')
    def ring(p,r,color):
        x,y=p
        d.ellipse((x-r,y-r,x+r,y+r),outline=ink,width=10)
        d.ellipse((x-r+2,y-r+2,x+r-2,y+r-2),outline=color,width=6)
    def callout(p,dx,dy,label,color):
        x,y=p
        ax,ay=x+dx,y+dy
        d.line((x,y,ax,ay),fill=ink,width=9)
        d.line((x,y,ax,ay),fill=color,width=5)
        d.rounded_rectangle((ax-61,ay-29,ax+61,ay+29),radius=15,fill=ink)
        say(d,ax,ay,label,color,32,116)
    if i in (2,5,6,23,24,26,29,30,34,42,43):
        x,y=xy(0)
        callout((x-46,y-58),-144,-67,'선택',gold)
        if int(row['stain'])==2:
            x,y=xy(1)
            callout((x+44,y-30),135,-69,'결과',cyan)
    elif i==4:
        ring(xy(0),43,gold)
    elif i in (9,10,11,13,14,15,31,32,35,36,37,38,39,40,41):
        for j,c in [(2,gold),(3,cyan)]:
            if i==10 and j==3:continue
            ring(xy(j),19,c)
    elif i in (16,17,18,19,20,21,22):
        x,y=xy(0)
        z,t=xy(1)
        h=295
        assert abs((z-x)-float(row['shift'])*902/1080)<1
        for px,py,col in [(x,y,gold),(z,t,cyan)]:
            for a in range(h,py-23,18):
                d.line((px,a,px,a+9),fill=ink,width=4)
            ring((px,py),20,col)
        d.line((x,h,z,h),fill=ink,width=8)
        for px in (x,z):d.line((px,h-18,px,h+18),fill=ink,width=7)
        d.rounded_rectangle((x-123,183,z+123,246),radius=18,fill=ink)
        say(d,(x+z)/2,213,'실제 20 cm',gold,36,270)
    elif i==25:
        ring(xy(0),27,gold)


def grid(c,v,engine):
    i=c['id'];folder=engine['folder'];index=c['views'][v][2]
    row=trace(folder)[index]
    assert i==int(row['id']) and int(row['frame'])==index
    im=plate(folder,index).copy();d=ImageDraw.Draw(im)
    guide(d,i,row)
    title,a,b=guidance(i,row)
    d.rounded_rectangle((26,9,876,91),radius=22,fill=ink)
    say(d,451,49,title,white,43,821)
    for j,(word,col) in enumerate(((a,gold if i in (28,29,30) else white),
                                   (b,mint if i in (28,29,30) else gold))):
        x=232+438*j
        d.rounded_rectangle((x-209,828,x+209,897),radius=21,fill='#192f49',outline='#335775',width=3)
        say(d,x,861,word,col,36,402)
    return im
