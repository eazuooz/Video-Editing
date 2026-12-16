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
 with Image.open(Path(folder)/f'{idx:05}.png')as f:return f.convert('RGB').resize((902,902),Image.Resampling.LANCZOS)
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



from score089 import VIEWS,SCENES,TICKS,pose,project

sequences=[['벽을 천장까지 올리면?'], ['가까운 파란 등', '통로 옆 노란 등'], ['먼저 흐려지는 쪽은?'], ['온실 안의 안개', '공기를 작은 칸으로'], ['한 칸이 복셀', '칸에 적는 농도'], ['벽은 비워 둔다'], ['열린 문을 만들면?', '문 너머에 닿는다'], ['가운데를 비우면?'], ['다시 보이는 잎'], ['모닥불을 보았다면', '문제를 둘로 나누자'], ['안개가 있는 곳', '눈에 들어오는 빛'], ['눈으로 보는 쪽', '화면의 점 하나'], ['눈에서 출발', '등까지 이은 선'], ['한 걸음씩', '지점마다 농도를 읽는다'], ['레이 마칭'], ['안개가 없다면?'], ['안개 한 칸', '빛이 얼마나 남을까?'], ['두 번째 칸', '남은 빛에서 또 줄어든다'], ['처음 밝기의 약 37%'], ['가장 가까운 칸의 값', '각진 모서리'], ['두 칸의 중간', '반씩 섞은 값'], ['여덟 곳에서 조금씩', '부드러워진 윤곽'], ['너무 매끈하다면?'], ['위치마다 다른 농도'], ['무늬를 옮긴다', '일렁이는 안개'], ['다시 처음으로', '파란 등과 노란 등'], ['직선거리는 가깝지만', '사이에 벽이 있다'], ['출발은 0점', '옆 칸에 2점'], ['위아래는 3점'], ['벽은 건너뛴다', '비용을 더한다'], ['합이 작은 곳부터', '이웃을 확인'], ['더 낮은 값으로 갱신', '다익스트라 알고리즘'], ['닫힌 벽을 피해', '문으로 우회'], ['노란 등까지 7칸', '한 칸에 2점'], ['파란 등까지 4칸 더'], ['파란 등은 22점'], ['먼 쪽이 먼저 흐려진다'], ['통로 폭을 바꾸면?'], ['같은 양으로 비교'], ['넓은 온실'], ['가로로 6칸'], ['옆이 막힌 통로'], ['같은 칸 수', '길을 따라 10칸'], ['등을 다시 보려면?'], ['긴 환기구 아래', '길게 열린 틈'], ['한 곳에서만 불면?'], ['한 점 주변만 비우기'], ['바람을 멈추면?'], ['얼마나 남았을까?'], ['안개가 있는 곳과 밝기']]
titles={k:sequences[v-1][k-SCENES[v-1][0]] for k,v in VIEWS.items()}
scale=902/1080
small=780/1080


def line(d,points,col,w=7):
    d.line(points,fill=ink,width=w+5,joint='curve')
    d.line(points,fill=col,width=w,joint='curve')


def ring(d,xy,col,r=17):
    x,y=xy
    assert r+3<x<899-r and r+3<y<899-r,(xy,r)
    d.ellipse((x-r-2,y-r-2,x+r+2,y+r+2),outline=ink,width=11)
    d.ellipse((x-r,y-r,x+r,y+r),outline=col,width=6)


def arrow(d,a,b,col):
    line(d,[a,b],col)
    alpha=math.atan2(b[1]-a[1],b[0]-a[0])
    line(d,[(b[0]-23*math.cos(alpha+.5),b[1]-23*math.sin(alpha+.5)),b,
            (b[0]-23*math.cos(alpha-.5),b[1]-23*math.sin(alpha-.5))],col)


def frame(d,label,value,col):
    tag(d,451,863,value,col,34,812)
    if label:tag(d,151,491,label,white,30,268)


def annotate(d,s,j,pt,loc):
    v=s['view']
    a,b,c=map(pt,'pqr')
    if s['kind']=='room':
        if 28<=v<=32:
            if not j:
                ring(d,a,mint)
                if v==29:arrow(d,a,c,gold)
                elif v==28:arrow(d,a,b,gold)
                return
            ring(d,a,mint)
            if s['cost']>=2:ring(d,b,cyan)
            if v>=30 and s['cost']>=2:ring(d,c,gold)
            if v in (28,29):frame(d,'한 칸의 비용','출발 0   →   옆으로 2' if v==28 else '옆으로 2    위아래 3',mint)
            if v==30:frame(d,'걸음마다 더하기','두 걸음   2 + 2 = 4',gold)
            if v==31:frame(d,'확인 순서','옆 칸 2   →   위층 3',mint)
            if v==32:frame(d,'두 길의 비용','직진 2   <   돌아가면 6',mint)
            return
        if j:
            if v in (33,34,35,36,37,50,7):
                from score089 import PATH
                stop=min(11,s['cost']//2)
                if stop:line(d,[loc(p) for p in PATH[:stop+1]],mint,6)
                for p in PATH[1:stop]:
                    x,y=loc(p)
                    d.ellipse((x-7,y-7,x+7,y+7),fill=white,outline=ink,width=2)
            ring(d,a,mint,20)
            ring(d,b,cyan,21)
            ring(d,c,gold,21)
            label='위에서 본 길'
            if v in (1,2,3,26,27):status='민트  분무기     파랑  가까움     노랑  멂'
            elif v==6:status='벽 너머는 비어 있다'
            elif v==7:status='열린 칸을 따라 이동'
            elif v in (33,34,35,36):status=f"비용 {s['cost']}점     노랑 14점   파랑 22점"
            else:status='노랑 먼저   →   파랑은 아직'
            frame(d,label,status,gold if v>=33 else white)
        elif v in (2,3,27,34,35,36,37,50):
            if v!=34:ring(d,b,cyan,26)
            if v not in (35,36):ring(d,c,gold,26)
            if v>=34:tag(d,451,406,'노랑은 14점    파랑은 22점',white,30,546)
    elif s['kind']=='beam':
        if not j:
            ring(d,b,gold,64)
            if v>=16:tag(d,451,402,f"남은 빛   {round(s['light'])} / 100",gold,34,540)
            return
        ring(d,a,cyan)
        ring(d,b,gold)
        tag(d,123,579,'눈',cyan,34,100)
        tag(d,688,579,'등',gold,34,100)
        if v in (14,15):ring(d,c,gold,20)
        if v<=13:frame(d,'옆에서 본 선','눈   →   화면의 점   →   등',mint)
        elif v<=15:frame(d,'표본 위치','점마다 농도를 읽는다',gold)
        else:frame(d,'같은 농도',f"지나온 안개   {s['thickness']:.1f}칸",cyan)
    elif s['kind']=='width':
        ring(d,a,mint,15)
        if s['amount']>=30:ring(d,b,gold,17)
        tag(d,157,102 if not j else 493,'넓은 온실' if not j else '좁은 통로',white)
        label=f"{s['amount']}칸"
        if v>=40:label+=f"   가로 {s['aisle'] if j else s['hall']}칸"
        tag(d,451,861 if j else 404,label,gold,32,542)
    elif not j:
        if v in (8,9,20,22,23,25):
            ring(d,a,mint,38)
        if v in (44,45,46,47,48):ring(d,loc((.85,2,1.8)),gold,29)
    else:
        if v in (21,22):
            if v==21:
                from score089 import ramp
                p=loc((-.8+.8*min(1.,1.5*s['t']),1.55,0))
                ring(d,p,mint,24)
            else:ring(d,a,mint,22)
        if v in (46,47,48):
            ring(d,a,gold,21)
        if v in (4,5,8,9,10,11,20,21,22,23,24,25,44,45,46,47,48,49):
            labels={4:'칸으로 나눈 온실',5:'한 칸의 농도',8:'중간을 비운다',9:'빈 칸으로 보인다',
              10:'아래는 안개를 채운 칸',11:'위는 보이는 모습',20:'한 칸씩 끊긴 경계',21:'가운데 값은 0.5',22:'여덟 값을 섞는다',
              23:'부드러운 경계',24:'위치에 따른 차이',25:'움직이는 무늬',44:'안개가 가린 등',45:'선을 따라 비운다',
              46:'바람이 부는 곳',47:'한 점 주변을 비운다',48:'다시 채워지는 칸',49:'빛이 지나는 두 길'}
            desc=labels[v]
            if v==5:desc+=f"   {(s['field'][0]&255)/255:.2f}"
            frame(d,None,desc,mint)


def panel(folder,index,s):
    rows=trace(folder)[index]
    assert len(rows)==2
    im=Image.new('RGB',(902,902),ink)
    pic=plate(folder,index)
    im.paste(pic.crop((0,0,902,451)).resize((780,390),Image.Resampling.LANCZOS),(61,58))
    im.paste(pic.crop((0,451,902,902)),(0,451))
    d=ImageDraw.Draw(im)
    say(d,451,29,titles[s['id']],white,38,837)
    for j,(row,cam) in enumerate(zip(rows,(s['above'],s['below']),strict=True)):
        assert all(int(row[key])==s[key] for key in ('id','tick','view','step'))
        assert int(row['panel'])==j
        def pos(x,y):
            return (x*scale,y*scale) if j else (x*small+61,y*small+58)
        def pt(k):return pos(float(row[k+'X']),float(row[k+'Y']))
        def loc(v):return pos(*project(cam,v,j))
        annotate(d,s,j,pt,loc)
    return im


def grid(c,v,engine):
    folder=engine['folder'];index=c['views'][v][2]
    row=trace(folder)[index][0]
    return panel(folder,index,pose(c['id'],int(row['tick'])))
