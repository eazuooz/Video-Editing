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



from score087 import VIEWS,SCENES,TICKS,pose,projections
sequences=[["누가 먼저 봤을까?","사진 술래잡기"],["움직이는 쪽과","기다리는 쪽"],["판정 기준은 렌즈의 흰 점","벽을 벗어나면","먼저 보인 노랑이"],["같은 순간에","오른쪽은 아직"],["위에서 본 한순간","두 점을 잇는 선"],["위치가 같다면","동시에 보인다"],["온라인에선","같은 시계, 다른 위치"],["내가 누르면","미리 그리는 내 위치","소식이 필요한 상대방"],["처음 보인 시각을 0으로","한 칸에 한 장","이 실험은 1초에 60장"],["파랑이에서 서버로","두 칸 뒤에 도착"],["서버에서 노랑이로","세 칸 더 걸린다"],["움직임을 부드럽게","한 칸 뒤에 표시"],["세 구간을 더하면","여섯 장의 차이"],["1초를 60칸으로"],["핑은 가는 길과","오는 길을 합친 시간"],["양쪽 길이가 같다면","노랑이 쪽 핑만 바꿔 보자"],["왕복 2칸이면","오는 길은 1칸"],["네 장 뒤에 보인다","왕복 12칸이라면?","아홉 장 뒤에 보인다"],["먼저 내다본 쪽이","먼저 본다"],["피커스 어드밴티지"],["다시 여섯 장 차이로","이번엔 돌아간다"],["시계가 12가 되면","파랑이가 숨었다"],["노랑이 화면에는","아직도 보인다"],["16에 사진을 찍으면","여섯 칸 전의 모습","파랑이의 시각 10"],["사진을 찍었다는 신호","서버까지 세 칸"],["19에 도착","서버에선 이미 숨었다"],["사진은 무효일까?","사진에 담긴 위치"],["파랑이의 시각 10","서버에 닿기까지 두 칸"],["서버에 기록한 시각은 12","일곱 칸 전이다"],["그때의 위치를 확인하면","두 렌즈 사이가 트인다","사진 인정"],["기록을 토대로 판정","지연 보상"],["한도를 바꿔 보면?","다섯 칸까지만 허용"],["열아홉에서 다섯을 빼면","가장 오래된 기록은 14"],["14에는 이미 숨었다","같은 사진이 탈락"],["왕복 두 칸인 경우","화면 표시까지 세 칸","다섯 칸 안에 들어온다"],["일곱 칸까지 허용하면","노랑이의 사진도 인정"],["먼저 본 파랑이는","숨고 나서도 찍힌다"]]
titles={k:sequences[v-1][k-SCENES[v-1][0]] for k,v in VIEWS.items()}
dim='#9bbace'
slate='#203b57'
cream='#fff4c7'
scale=902/1080

def eyes(d,s):
    i=s['id']
    photo=s['frozen']
    server=s['server']
    coords=list(projections(s))
    for j in range(2):
        centre=226+450*j
        color=gold if j else mint if server else cyan
        seen=s['visibleB' if j else 'visibleA']
        label=('노랑이 사진' if photo else '노랑이 화면') if j else ('서버가 본 위치' if server else '파랑이 화면')
        x,y=[round(u*scale) for u in coords[j]]
        d.rounded_rectangle((centre-218,93,centre+218,433),radius=8,outline=color if seen or (j and photo) else dim,width=5)
        tag(d,centre,131,label,color,32)
        if seen:
            # Point at the real projected centre, leaving the lens itself uncovered.
            r=25+int(8*math.cos(s['progress']*math.pi))
            for side in (-1,1):
                a=y+side*r
                d.polygon([(x,a),(x-11,a+side*17),(x+11,a+side*17)],fill=white,outline=ink,width=2)
        tag(d,centre,393,'흰 점 보임' if seen else '흰 점 가림',mint if seen else orange,31)
        if j and i==53 and photo and s['progress']<.93:
            d.rectangle((462,99,887,427),outline=white,width=11)
    if server:
        stamp=f"서버 시각 {s['record']}     /     사진 속 시각  10"
    elif i>=53 and photo:
        stamp=f"시계 {s['step']}     /     사진 속 시각  10"
    elif i>=21 and s['step']>=0:
        stamp=f"시계  {s['step']}     /     노랑이 화면 시각  "+(str(s['b']) if s['b']>=0 else "0 이전")
    elif s['view'] in (5,6):
        stamp='두 화면에 같은 위치 적용'
    else:
        stamp='사진 술래잡기   ·   두 화면은 같은 순간'
    say(d,451,466,stamp,white,33)

def bottom(d,text,col=white):
    d.rounded_rectangle((9,838,893,899),radius=15,fill=slate)
    say(d,451,868,text,col,35,858)

def journey(d,s):
    i=s['id']
    v=s['view']
    now=max(s['step'],0)
    d.rectangle((0,498,901,831),fill=ink)
    if v==14 or i in (22,23):
        say(d,450,546,'1초  =  화면 60장',white,40)
        for k in range(60):
            x,y=112+68*(k%10),610+32*(k//10)
            d.rounded_rectangle((x,y,x+59,y+23),5,fill=(gold if k<(6 if v==14 else 1) else '#355777'))
        bottom(d,'6 ÷ 60  =  0.1초' if v==14 else '한 칸  =  화면 한 장',gold)
        return
    labels=['입력  2칸','전달  3칸','표시  1칸']
    for mid,label,c in zip((183,521,788),labels,(cyan,mint,gold)):
        say(d,mid,553,label,c,34)
    for j in range(6):
        x=56+135*j
        active=j<now
        color=cyan if j<2 else mint if j<5 else gold
        d.rounded_rectangle((x,617,x+116,717),12,fill=color if active else slate,outline=color,width=3)
        say(d,x+58,665,str(j+1),ink if active else dim,46)
    if now==6:
        text='두 화면에 모두 보임'
    elif now==5:
        text='노랑이에게 도착'
    elif now>=2:
        text='서버에 도착'
    else:
        text='파랑이 입력'
    say(d,451,775,text,white,37)
    bottom(d,('2 + 3 + 1  =  6장' if now==6 else f'지난 시간  {now}칸'),gold)

def ping(d,s):
    d.rectangle((0,498,901,831),fill=ink)
    if s['view']==15:
        tag(d,134,658,'노랑이',gold,41);tag(d,771,658,'서버',mint,41)
        for k in range(2):
            y=596+130*k
            a,b=(232,667) if not k else (667,232)
            sign=1 if not k else -1
            col=gold if not k else mint
            u=max(0,min(1,(s['step']-2)/3-k))
            x=a+(b-a)*u
            d.line((a,y,b,y),fill=slate,width=14)
            d.line((a,y,x,y),fill=col,width=12)
            d.polygon([(x,y-17),(x+sign*26,y),(x,y+17)],fill=col)
            say(d,450,y-50 if not k else y+46,('보내기' if not k else '돌아오기')+'  3칸',col,32)
        bottom(d,'핑  =  왕복 시간',gold)
        return
    say(d,107,534,'왕복',dim,32);say(d,442,534,'입력  +  편도  +  표시',dim,32)
    say(d,793,534,'차이',dim,32)
    for j,leg in enumerate((1,3,6)):
        y=608+j*87
        h=2+leg+1
        active=h==s['delay']
        if active:d.rounded_rectangle((21,y-40,880,y+40),14,outline='#a2f5dc',width=3)
        say(d,105,y,f'{2*leg}칸',white if active else dim,35)
        for k in range(h):
            x=191+58*k
            c=cyan if k<2 else gold if k==h-1 else mint
            d.rounded_rectangle((x,y-25,x+50,y+25),8,fill=c if active else '#456784')
        say(d,796,y,f'{h}장',gold if active else dim,38)
    bottom(d,{36:'가는 시간과 오는 시간이 같다고 가정',37:'입력 2칸과 표시 1칸은 그대로',38:'왕복 2칸',39:'편도는 한 칸',40:'2 + 1 + 1  =  4장',41:'12 ÷ 2  =  6칸',42:'2 + 6 + 1  =  9장'}[s['id']],gold)

def history(d,s):
    i=s['id']
    d.rectangle((0,498,901,831),fill=ink)
    a=s['record'];arrival=s['arrival']
    if i<=58:
        label='촬영 16    →    서버 도착 19'
    elif i<=62:
        label='신호가 닿은 시각  19'
    elif i<=65:
        label='파랑이 10  +  입력 2칸  =  서버 12'
    elif i<=71:
        label='서버가 일곱 칸 전을 확인'
    elif i<=77:
        label='한도를 5칸으로 줄이면'
    elif i<=81:
        label='왕복 2칸  +  표시 1칸  =  3칸'
    else:
        label='한도를 7칸까지 늘리면'
    say(d,451,549,label,white,36)
    for j in range(12,20):
        x=47+102*(j-12)
        active=j==(a if s['server'] else s['step'])
        col=gold if active else mint if j==12 else dim
        d.rounded_rectangle((x,612,x+91,691),10,fill=col if active else slate,outline=col,width=3)
        say(d,x+45,651,str(j),ink if active else col,42)
    if i<=58:
        start=16
    elif i in (73,74,75,76,77,79,80,81,82,83):
        start=max(12,arrival-s['limit'])
    else:
        start=12
    lo,hi=92+102*(start-12),92+102*(arrival-12)
    d.line((lo,724,hi,724),fill=gold,width=8)
    for x in (lo,hi):d.ellipse((x-9,715,x+9,733),fill=gold)
    if i<=58:info='노랑이에서 서버까지 3칸'
    elif i<=64:info='밝은 칸은 확인 중인 기록'
    elif i<=71:info='19 - 7  =  12'
    elif i==72:info='지금은 7칸 전까지'
    elif i<=77:info='19 - 5  =  14'
    elif i<=81:info='15 - 3  =  12'
    else:info='19 - 7  =  12'
    say(d,451,783,info,gold,35)
    text='노랑이가 찍은 위치를 서버와 비교'
    if i<=58:text='사진은 그대로 둔다'
    elif i<=62:text='사진엔 보이는데 지금은 가려진다'
    elif i<67:text='당시 위치를 찾는다'
    elif i<=71:text='기록과 사진 일치  ·  인정'
    elif i<77:text='어디까지 확인할 수 있을까?'
    elif i==77:text='기록과 사진이 다름  ·  탈락'
    elif i<=81:text='3칸 전  ·  한도 5칸 이내'
    else:text='7칸 전  ·  한도 안에 들어온다'
    bottom(d,text,mint if i in (69,71,81,83) else orange if i==77 else white)
def panel(folder,index,s):
    row,=trace(folder)[index]
    assert all(int(row[key])==s[key] for key in ('id','tick','view','step','a','b','record'))
    im=plate(folder,index).copy()
    d=ImageDraw.Draw(im)
    v=s['view'];i=s['id']
    d.rounded_rectangle((22,5,880,84),radius=17,fill=ink)
    say(d,451,44,titles[i],white,39,830)
    eyes(d,s)
    if 9<=v<=14:journey(d,s)
    elif 15<=v<=18:ping(d,s)
    elif 25<=v<=36:history(d,s)
    else:
        foot={
            1:'같은 순간  ·  아래는 파랑이 위치',
            2:'위에서 본 파랑이의 이동',
            3:'아래는 파랑이 기준  ·  선이 벽 밖으로',
            4:'아래는 파랑이 기준  ·  오른쪽은 지연',
            5:'렌즈 중심을 잇는 선',
            6:'지연 없음  ·  두 화면에 같은 위치',
            7:'파랑이 기준  ·  오른쪽은 과거 위치',
            8:'파랑이 기준  ·  입력하자마자 이동',
            19:'노랑이가 보이기 시작한 순간',
            20:'먼저 내다본 파랑이가 먼저 봤다',
            21:'파랑이 기준  ·  이동 방향 바꾸기',
            22:'파랑이 기준  ·  선이 벽에 걸린다',
            23:'노랑이가 보는 쪽은 여섯 칸 전',
            24:'16 - 6  =  10',
            37:'먼저 볼 때의 차이가 숨을 때도 남는다'}
        bottom(d,foot[v],gold if v in (20,24,37) else white)
    return im

def grid(c,v,engine):
    folder=engine['folder'];index=c['views'][v][2]
    row,=trace(folder)[index]
    return panel(folder,index,pose(c['id'],int(row['tick'])))
