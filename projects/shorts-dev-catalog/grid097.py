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
 out=[]
 with open(Path(folder)/'trace.csv',encoding='utf-8-sig') as fp:
  for row in csv.DictReader(fp):
   n=int(row['frame'])
   if len(out)==n:out.append([])
   out[n].append(row)
 return out

@lru_cache(maxsize=12)
def plate(folder,idx):
 with Image.open(Path(folder)/f'{idx:05}.png')as f:return f.convert('RGB').resize((780,780),Image.Resampling.LANCZOS)
def say(d,x,y,s,color=white,n=36,w=853):
 f=face(n)
 a,b,z,t=d.textbbox((0,0),s,font=f)
 assert z-a<=w and 0<=x-(z-a)/2 and x+(z-a)/2<=902,(s,z-a,w)
 d.text((round(x-(a+z)/2),round(y-(b+t)/2)),s,font=f,fill=color)


def tag(d,x,y,s,color=white,n=33,w=370):
 f=face(n)
 a,b,r,t=d.textbbox((0,0),s,font=f)
 k=(r-a)//2+14
 d.rounded_rectangle((x-k,y-n//2-9,x+k,y+n//2+9),12,fill=ink)
 say(d,x,y,s,color,n,w)




from score097 import VIEWS,SCENES,TICKS,pose,project,STARTS,FINISH,COSTS,markers
from crowd097 import COATS
colors=['#%06x'%c for c in COATS]
small=780/1080
def labels(rows):
    assert len(rows)==len(SCENES)
    out={}
    for (a,b),label in zip(SCENES,rows,strict=True):
        parts=label.split('|')
        for i in range(a,b+1):
            out[i]=parts[0 if len(parts)==1 else i-a]
    return out
titles=labels(["모닥불 하나, 사람은 여섯","한 점으로 모이면?","가운데는 불이 있어요","얼마나 떨어져야 할까?","거리를 고정하고 한 바퀴","불을 둘러쌀 여섯 자리","먼저 온 노란 점","도착할 때 정하면?","출발할 때 정하면?","두 단계로 표시하기","여섯 사람이 다가오면","한 명이 더 왔어요","흰 점은 어디로?","오른쪽 확대 · 노란 점이 떠나면","빈자리를 다시 사용","뒤에 벽이 생기면","갈 수 있는 자리만 고르기","탁자 앞에 서려면?","탁자 모양에 맞추기","두 사람 모두 가운데로?","다음으로 가까운 곳","나머지 세 사람도 차례로","다섯 명이 함께 걷는 대형","줄을 맞추는 기준은?","앞쪽에 각자 자리 지정","양옆으로 더 퍼지려면?","가운데를 두고 양쪽으로","세 사람으로 줄여 볼게요","어디로 가야 할까?","첫 번째로 고른 파랑","두 번째는 분홍|마지막은 노랑","먼저 고른 순서대로","왼쪽부터 번호 매기기","같은 번호끼리 짝짓기","걸을 거리도 가장 짧을까?","세 사람이 걷는 거리의 합","노랑과 파랑의 자리 교환","파랑은 왼쪽 끝까지","노랑은 가운데까지만","교환한 뒤의 이동 거리","세 자리까지 각각 몇 m?","한 행에 하나씩|한 열에도 하나씩","합이 가장 작은 조합","실험에서 정한 조건","모닥불은 하나여도"])
notes=labels(["위에서 본 모습 · 점은 사람, 원은 자리","세 경로가 한곳에","가운데가 기준점","중심에서 바깥으로","반지름 2.4 m","60°마다 한 곳씩","노란 점에서 가장 가까운 빈자리","둘 다 같은 곳을 노려요","노란 테두리 = 예약","테두리만 = 예약|속까지 채우면 = 도착","색마다 한 자리씩","여섯 자리에 일곱 명","흰 점은 바깥에서 대기","예약 해제 → 빈자리","흰 점이 이어받아요","× 두 곳은 벽과 겹쳐요","여섯 곳 중 네 곳만 남아요","쓸 수 있는 건 앞쪽","앞쪽 가장자리에 한 줄로","가장 가까운 곳이 같아요","노랑이 가운데를 예약|파랑은 바로 옆으로","남은 자리도 채워져요","한 줄에 다섯 자리","기준선에 같은 간격으로","다섯 점이 나란히 이동","자리 간격 1.20 m","같은 다섯 명, 같은 한 줄","아래쪽 파란 점을 보세요","위쪽에 빈자리 세 곳","파랑이 오른쪽 끝을 예약","분홍이 가운데를 예약|노랑은 왼쪽 끝으로","파랑과 분홍의 길이 교차","위는 자리, 아래는 사람","이 배치에서는 교차가 없어요","세 개의 직선거리 비교","거리를 더하면|합은 약 15.24 m","바꾸기 전 · 15.24 m|바꾼 뒤 · 14.28 m","파랑  7.62 → 9.22 m","노랑  5.39 → 2.83 m","약 15.24 m → 14.28 m","가로 한 줄이 한 사람","색칠한 거리만 선택|자리마다 단 한 명","여섯 가지 중 약 14.28 m|헝가리 알고리즘","장애물 없이 직선으로 이동","멈출 곳은 사람마다 따로"])


def spot(d,xy,r,color,outline=ink,width=3):
    x,y=xy
    d.ellipse((x-r,y-r,x+r,y+r),fill=color,outline=outline,width=width)

def pointer(d,a,b,color):
    angle=math.atan2(b[1]-a[1],b[0]-a[0])
    def back(v):return (b[0]-22*math.cos(angle+v),b[1]-22*math.sin(angle+v))
    d.line([a,b],fill=color,width=6)
    d.polygon([back(-.47),b,back(.47)],fill=color)

def matrix(d,s):
    # Top panel still shows the actual, unmagnified travel of all three people.
    ids=COSTS['minimum']['seats']
    d.rectangle((61,509,840,898),fill='#18334e')
    for j,t in enumerate(['거리 (m)','왼쪽','가운데','오른쪽']):
        say(d,161+190*j,552,t,mint,37,165)
    for a,start in enumerate(STARTS):
        y=634+83*a
        say(d,161,y,['노랑','파랑','분홍'][a],colors[a],40,168)
        for b,end in enumerate(FINISH):
            x=351+190*b
            on=s['view']>=42 and ids[a]==b
            if s['id']==73 and a>int(s['time']*6):on=False
            d.rounded_rectangle((x-89,y-36,x+89,y+36),14,fill=colors[a] if on else ink)
            say(d,x,y,f'{math.dist(start,end):.2f}',ink if on else white,43,169)
    say(d,451,872,'각 칸은 반올림 · 합계는 원래 거리로 계산',white,31,742)

def diagram(d,s,pt,loc):
    v,i=s['view'],s['id']
    if v in (41,42,43):
        matrix(d,s)
        return
    if v==2:
        spot(d,loc((0,0,-1.85)),23,None,gold,6)
    if v==4:
        x,y=pt('q');u,_=pt('r')
        if s['span']>.42:
            pointer(d,(x,y),(x+(u-x)*s['span']/2.4,y),gold)
        tag(d,x,y+110,f"{s['span']:.1f} m",gold,39)
    if v in (7,8):
        for c in range(1+(v==8)):
            a,b=pt('pq'[c]),pt('r')
            pointer(d,a,b,colors[c])
    if v in (12,13,14,15):
        x,y=loc((4.24,0,-.33)) if v<=13 else pt('q')
        spot(d,(x,y),21,None,white,5)
        if v<=13:pointer(d,(x+100,y-62),(x+22,y-13),white)
    if v in (16,17):
        for z in s['slots']:
            if z['status']==3:
                x,y=loc((z['x'],0,z['z']))
                for m in (1,-1):
                    d.line((x-22,y-m*22,x+22,y+m*22),fill=ink,width=16)
                    d.line((x-22,y-m*22,x+22,y+m*22),fill=orange,width=9)
    if v==24:
        a=loc((-3.14,0,1))
        b=loc((3.14,0,1))
        d.line((a,b),fill=gold,width=7)
    if v==18:
        a,b=pt('p'),pt('r')
        d.line((a,b),fill=gold,width=7)
    if v in (26,27):
        x,y=pt('p');u,_=pt('q');z=(x+u)*.5
        d.line((x,y+40,z,y+40),fill=gold,width=6)
        for xx in (x,z):
            d.line((xx,y+24,xx,y+54),fill=gold,width=6)
        tag(d,(x+z)/2,y+93,f"{(z-x)/small*s['below'][2]/1080:.2f} m",gold,38)
    if v==32:
        x,y=loc((3.,0.,1.5))
        spot(d,(x,y),20,None,white,5)
        pointer(d,(x+125,y+40),(x+22,y+8),white)
    if v in (33,34):
        for j,(x,z) in enumerate(FINISH):
            x,y=loc((x,0,z))
            say(d,x,y-34,str(j+1),white,36)
            x,y=pt('pqr'[j])
            spot(d,(x,y),19,colors[j])
            say(d,x,y,str(j+1),ink,30)
    if v in (35,36,37,38,39,40):
        before,after=COSTS['order'],COSTS['minimum']
        legs=(before if i<=65 else after)['legs']
        for j,yy in enumerate((611,705,799)):
            color=colors[j]
            spot(d,(124,yy),13,color)
            tag(d,232,yy,f'{legs[j]:.2f} m',color,36)
        if v in (38,39):
            j=1 if v==38 else 0
            savings=after['legs'][j]-before['legs'][j]
            tag(d,730,734,f'{savings:+.2f} m',colors[j],35)
        if v in (36,37,40):
            tag(d,734,720,f'{sum(legs):.2f} m',mint,36)
            tag(d,682,797,'반올림 전 합계',white,31)


def panel(folder,index,s):
    rows=trace(folder)[index]
    assert len(rows)==2
    im=Image.new('RGB',(902,902),ink)
    pic=plate(folder,index)
    im.paste(pic.crop((0,0,780,390)),(61,58))
    im.paste(pic.crop((0,390,780,780)),(61,509))
    d=ImageDraw.Draw(im)
    say(d,451,29,titles[s['id']],white,38,837)
    say(d,451,479,notes[s['id']],mint,37,837)
    for j,(row,cam) in enumerate(zip(rows,(s['above'],s['below']),strict=True)):
        assert all(int(row[key])==s[key] for key in ('id','tick','view','step'))
        assert int(row['panel'])==j
        def pos(x,y):return (x*small+61,(y-j*540)*small+(509 if j else 58))
        def pt(k):return pos(float(row[k+'X']),float(row[k+'Y']))
        def loc(v):return pos(*project(cam,v,j))
        assert all(math.dist(pt(k),loc(m))<.001 for k,m in zip('pqr',markers(s,j),strict=True))
        if not j:
            for p in s['people']:
                x,y=loc((p['x'],1.86,p['y']))
                assert 74<x<828 and 76<y<432
                spot(d,(x,y-5),12,colors[p['id']])
        else:
            diagram(d,s,pt,loc)
    return im


def grid(c,v,engine):
    folder=engine['folder'];index=c['views'][v][2]
    row=trace(folder)[index][0]
    return panel(folder,index,pose(c['id'],int(row['tick'])))
