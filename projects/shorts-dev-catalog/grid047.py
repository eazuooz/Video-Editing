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

import score047 as route

# Each caption already names the action. Only show live values and reading guides here.
BLUE='#83c9ff'
PALE='#cecaff'
def labels(i,p):
    n=p['checked'];s=p['steps']
    if i<=4:return ('출발  →  빨간 문',f"직선으로 {p['graph']}칸" if i==3 else '빈 바닥' if i==2 else '벽을 통과할 수 없어요')
    if i<=7:return ('점은 자리', '선은 갈 수 있는 길')
    if i==8:return ('대각선은 빼고','한 칸에 한 걸음')
    if i<=11:return ('숫자는 걸어온 거리','가까운 칸부터 확인')
    if i==12:return (f'확인한 칸  {n}개','벽 안쪽은 제외')
    if i<=14:return ('문에서 거꾸로',f'되짚은 거리  {s}칸')
    if i<=18:return ('확인  68칸',f'이동  {s}걸음' if i<=16 else '왼쪽도 확인했어요')
    if i==19:return ('걸어온 거리','남은 거리 예상')
    if i==20:return ('벽이 없다면?','남은 최소 거리')
    if i in (21,23):return ('온 거리  1칸',f'남은 칸 세기  {s} / {8 if i==21 else 10}')
    if i==22:return ('오른쪽 후보','1 + 8 = 9')
    if i==24:return ('오른쪽  1 + 8 = 9','왼쪽  1 + 10 = 11')
    if i==25:return ('작은 합부터 확인',f'확인  {n}칸')
    if i==26:return ('확인  31칸',f'이동  {s}걸음')
    if i==27:return ('파랑  68칸','청록  31칸')
    if i==28:return ('확인  68 → 31칸','이동  13걸음')
    if i<=31:return ('빨간 벽 한 칸','윗길이 막혀요')
    if i==32:return ('남아 있는 후보',f'확인  {n}칸')
    if i in (33,34):return ('확인  60칸',f'이동  {s}걸음')
    if i==35:return ('두 방식 모두',f'확인  {n}칸')
    if i==36:return ('한 걸음 뒤','윗길이 열려요')
    if i==37:return ('보라  14걸음','노랑  12걸음')
    if i==38:return (f'기존  {min(14,s)} / 14',f'새 길  {min(12,s)} / 12')
    if i==40:return ('출발은 세 곳','도착은 한 곳')
    if i<=42:return ('문에서 출발','숫자는 남은 거리')
    if i==43:return ('한 칸씩 따라가면','3 → 2 → 1 → 문')
    if i==44:return ('세 명이 공유','방향 지도 한 장')
    if i==45:return ('흐름장  Flow Field','목표까지 가는 방향')
    if i==46:return ('길은 같아도','통행 순서는 별개')
    if i==47:return ('같은 길  13걸음','확인  68 → 31칸')
    return ('여럿이 갈 때','한 번 계산해 공유')

def cell(k):
    return (round((540+80*(k%12-5.5))*902/1080),
            round((540-80*(3.5-k//12)*.819152-18*.573576)*902/1080))

def grid(c,v,engine):
    i=c['id'];folder=engine['folder'];index=c['views'][v][2]
    row=trace(folder)[index]
    assert i==int(row['id'])
    im=plate(folder,index).copy();d=ImageDraw.Draw(im)
    state=route.pose(i,int(row['tick']))
    assert state['target']==int(row['target'])
    a,b=labels(i,state)
    # The top of the map is at y=220. In the three-walker view the highest pointer is at y=154.
    if i<=4:
        for k,word,col in [(37,'출발',gold),(46,'목표',mint)]:
            x,y=cell(k)
            say(d,x,130,word,col,36)
            d.line((x,168,x,y-104),fill=col,width=4)
    elif i in (21,22,23,24):
        say(d,451,87,'오른쪽부터' if i<=22 else '왼쪽이라면?',gold,40)
    elif i in (12,15,16,17,18,25,26,27,28,33,34,35,47):
        n=state['checked']
        term='다익스트라' if i in (12,15,16,17,18,47) or i==27 and n==68 else '에이스타'
        if i==35:term='한 줄로만 이어진 통로'
        if i==47:term='두 방식이 찾은 길'
        say(d,451,80,term,BLUE if term=='다익스트라' else mint,48)
    elif i in (36,37,38):
        say(d,451,80,'갈림길부터 남은 걸음 수' if i!=38 else '같은 속도로 출발',white,43)
    else:
        line='문까지 한 칸씩' if i in (41,42,43) else '빨간 문을 향해' if i>=40 else '노란 길은 이동 경로' if i in (13,14) else ''
        if line:say(d,451,69,line,white,39)
    for tag in state['tags']:
        pos=tag['pos'];value=tag['value']
        x,y=cell(pos)
        if i in (21,22,23,24):
            # Count the remaining steps on a ruler below the lane.
            d.line((x,y+30,x,y+70),fill=mint,width=3)
            y+=97
        if pos==37 and 9<=i<=11:
            say(d,x,130,'출발  0',gold,36)
            d.line((x,169,x,y-106),fill=gold,width=3)
            continue
        if pos==37 and i==12:continue
        if any(abs(x-float(row['px'+str(j)])*902/1080)<32 and
               -103<y-float(row['py'+str(j)])*902/1080<21 for j in range(len(state['actors']))):
            continue
        if pos==46 or i in (21,22,23,24):
            d.ellipse((x-21,y-21,x+21,y+21),fill=ink)
        say(d,x,y,str(value),gold if pos==46 else white,33 if value>=10 else 37,53)
    for j,(word,col) in enumerate(((a,PALE if i in (37,38) else BLUE if i==27 else white),
                                   (b,mint if i==27 else gold))):
        x=232+438*j
        d.rounded_rectangle((x-209,740,x+209,851),radius=21,fill='#192f49',outline='#335775',width=3)
        say(d,x,794,word,col,39,403)
    return im
