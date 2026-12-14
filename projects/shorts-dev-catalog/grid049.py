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


BLUE='#83c9ff'

def guidance(i,row):
    k=int(row['tick'])
    rays=int(row['rays'])
    if i==2:
        return '눈높이에서 보면','앞에 있는 기둥','파란 점만 보여요'
    if i in (3,4):
        return '위에서 보면 빨간 점도 있어요','두 점은 고정','기둥도 그대로'
    if i<=9:
        if i<=6:
            return '빨간 점보다 먼저 닿은 곳','점까지 3 m','기둥까지 2 m'
        if i==7:
            return '파란 선이 기둥을 비켜 가요','빨강은 기둥 뒤','파랑은 빈틈으로'
        return ('레이캐스팅' if i==9 else '처음 닿는 곳을 봐요','기둥에 막힌 선','점에 닿은 선')
    if i<=16:
        if i==10:return '모든 점에 선을 보낸다면?','점 8개',f'선 {rays}개' if rays else '몇 번 할까요?'
        if i<=12:return '눈에서 점의 중심까지 거리','전체 8개','9 m 이내 5개' if i==12 else '반경 9 m까지'
        if i<=14:return '바라보는 쪽만 남기면','정면 좌우 45도','점 2개' if i==13 else '선 2개만 검사'
        return '거리와 각도 조건은 같아요',f'가림 검사 {rays}번','파란 점만 보여요'
    if i<=22:
        if i==17:return '보이면 곧바로 발견할까요?','시야 안에 있음','발견 조건은?'
        if i==21:return '선은 지금 이 순간만 검사','지금 보임','1초를 채웠어요'
        if i==22:return '이 방의 발견 규칙','가리면 초기화','다시 1초 필요'
        count=int(row['clock'])
        state='발견' if count==60 else '가려짐' if i==19 and k>30 else '보이는 중'
        return ('가리면 처음부터' if i==19 else '연속으로 1초를 채울 때'),state,f'{count/60:.2f}초 / 1초'
    if i<=30:
        if i<=25:return '위에서 본 방','노란 벽','민트색 벽'
        if i==26:return '선이 닿은 벽','왼쪽은 가까이','오른쪽은 멀리'
        if i==27:return '위의 선과 아래 막대를 짝지어요','왼쪽 한 줄','오른쪽 한 줄'
        return '같은 높이의 벽 두 개','앞으로 2 m','앞으로 4 m'
    if i<=36:
        if i<=32:return '비스듬한 길이를 쓰면','가운데 4 m','양끝 약 5.7 m'
        if i<=34:return '노란 선이 정면 거리','가운데 4 m','양끝도 4 m'
        ratio=round(float(row['edge'])*100/float(row['middle']))
        return ('같은 벽, 같은 높이' if i==35 else '한 줄씩 그려 만든 시야'),'가운데 100%',f'양끝 {ratio}%'
    if i<=44:
        if i==38:return '위로 선 하나만 보내면','높이는 알아요','기울기는 몰라요'
        if i<=41:return '세 지점이 한 면에 있어요','가로 60 cm마다','12 cm씩 올라요'
        return '양끝 높이만 비교했더니','양끝은 같아요','가운데 20 cm 위'
    if i==48:return '처음 닿은 곳이 바뀌었어요','다시 눈높이로','빨간 점만 보여요'
    label='둘 다 가려져요' if not int(row['visible']) else ('파랑이 보여요' if float(row['eye'])<1 else '빨강이 보여요')
    return '점과 기둥은 그대로',f"오른쪽 {float(row['eye']):.2f} m",label


def guide(d,i,row):
    def at(j):
        return tuple(round(float(row[key+str(j)])*902/1080)for key in ('x','y'))
    def halo(x,y,r,col):
        d.ellipse((x-r,y-r,x+r,y+r),outline=ink,width=12)
        d.ellipse((x-r+3,y-r+3,x+r-3,y+r-3),outline=col,width=6)
    if i in (2,48):
        x,y=at(1 if i==2 else 0)
        halo(x,y,42,BLUE if i==2 else orange)
    if i in (5,6,7,8,9):
        x,y=at(0);_,yy=at(2)
        # Same height for eye, wall hit and target. The wall lies two thirds of the way.
        for offset,top,col,label in [(91,round(yy+(y-yy)*2/3),gold,'2 m'),(233,y,orange,'3 m')]:
            left=x+offset
            d.line([(left,top),(left,yy)],fill=col,width=6)
            for lineY in (top,yy):
                d.line([(left-14,lineY),(left+14,lineY)],fill=col,width=6)
            say(d,left+54,(top+yy)//2,label,col,32,92)
    if i in (11,12):
        # The last exterior point is close to the boundary. Show the exact centre.
        xx=round(451+2*902/32)
        yy=round(451-(8*math.sin(math.radians(86))+.67*math.cos(math.radians(86)))*902/32)
        d.ellipse((xx-4,yy-4,xx+4,yy+4),fill=ink)
    if i in (27,28,29):
        for j,(column,colour) in enumerate([(8,gold),(24,mint)]):
            x=round(451+(column-16)*(6.2/33)*902/10.8)
            if j==1 and i==27 and int(row['tick'])<=23:continue
            top=round(451-(-1.60+1.36/(j+1))*902/10.8)
            d.polygon([(x-18,top-36),(x+18,top-36),(x,top-10)],fill=colour)
    if i in (40,41,42,43,44):
        for j in range(3):halo(*at(j),23,orange if i>=42 and j==1 else gold)
    if i in (46,47):
        x,y=at(2)
        d.polygon([(x+64,y),(x+91,y-17),(x+91,y+17)],fill=gold)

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
        d.rounded_rectangle((x-209,753,x+209,858),radius=21,fill='#192f49',outline='#335775',width=3)
        say(d,x,804,word,col,38,402)
    return im
