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





from score098 import VIEWS,SCENES,TICKS,pose,project,markers,BODY
from notes098 import DEMO,C4
from portal098 import wavefront,path,approach

small=780/1080
def labels(rows):
    assert len(rows)==len(SCENES)
    out={}
    for (a,b),label in zip(SCENES,rows,strict=True):
        parts=label.split('|')
        for i in range(a,b+1):
            out[i]=parts[0 if len(parts)==1 else i-a]
    return out

titles=labels([
 "피아노는 정면인데","어느 쪽에서 들리나요?","벽이 없는 방부터|시선은 위로 고정","곧장 재면 몇 m일까?","벽이 없을 때",
 "벽을 무시하면?","벽을 찾는 간단한 방법","직선이 벽에 닿았어요","첫 번째 · 작게만","여전히 또렷해요","두 번째 · 높은 소리도 줄이기","먹먹해진 같은 건반","한 음을 두 번 비교",
 "오른쪽에 길이 생겼어요","소리가 번지는 모양","문을 지난 물결","서로 다른 두 음|낮은 음 · 긴 파장","두 물결 사이의 거리","높은 음 · 짧은 파장","옆까지 닿는 쪽은?","모서리를 넘어 퍼지는 소리","사람이 움직일 때마다?","방이 수십 개라면?",
 "소리가 지나갈 통로","문이 열린 구간","첫 번째 · 피아노에서 문까지","두 번째 · 문에서 사람까지","물결 대신 두 선으로","사람 쪽에서 되짚어 보면","오른쪽에서 도착","방향부터 바꿔 볼까요?",
 "직선보다 얼마나 멀까요?","거리만큼 작아진 소리","높은 소리는 얼마나 줄일까?","꺾인 만큼 먹먹하게","직접 걸어가 봅시다","문이 가까워지면","문을 지나 안으로","같은 방에 도착","처음과 지금","피아노는 움직이지 않았어요"])
notes=labels([
 "위에서 본 방 · 파란 점이 듣는 사람","이어폰으로 들어 보세요","노란 점은 소리가 나는 곳|하얀 화살표가 정면이에요","두 점을 잇는 직선|피아노까지 4 m","왼쪽과 오른쪽의 크기가 같아요",
 "두 점의 위치는 그대로|가로막혀도 같은 소리","어디서 부딪힐까요?|두 점 사이를 검사해요","빨간 ×가 가로막힌 곳","소리 전체를 줄여요","높은 소리가 아직 남아 있어요","같은 크기 설정에서|높은 소리만 더 줄여요","음의 높이는 그대로","벽 너머의 소리를 흉내 냈어요|첫 음은 작게, 둘째는 먹먹하게",
 "작고 먹먹해도 방향은 그대로|소리가 오는 쪽은 어디일까요?","물결을 느리게 그린 모습","통로 너머를 보세요|가장자리로도 퍼져요","문 너비는 1.2 m로 고정|물결과 물결 사이를 보세요","한 물결에서 다음 물결까지|파장 2.62 m > 문 너비 1.2 m","파장 0.33 m < 문 너비 1.2 m","같은 틈을 멀리서 본 간단한 모형","문 옆의 그늘진 곳까지|물결이 돌아 퍼지는 현상 · 회절","바뀌는 건 듣는 위치|모든 물결을 새로 계산한다면","물결을 일일이 그리기엔 복잡해요",
 "여기는 두 방이 이어지는 곳","통로의 왼쪽 끝을 지나요","노란 선이 문에 닿아요","초록 선을 이어요","문을 거친 짧은 길로 단순화","초록 선을 거꾸로 따라가요|파란 점에서 어디로 향하죠?","정면에서 오른쪽으로 약 42°","오른쪽 소리를 키워요|두 귀에 도착하는 크기가 달라요",
 "노란 선과 초록 선을 더해요|직선 4 m → 돌아서 5.38 m","멀수록 작게 · 이 실험의 규칙","두 선이 만나는 곳을 보세요|문에서 약 84° 꺾여요","높은 쪽일수록 옆으로 덜 번져요|더 꺾이면 더 먹먹하게 설정해요","하얀 화살표는 계속 위를 봐요|오른쪽에서 정면 쪽으로","정면 근처를 지나서|조금씩 왼쪽으로","곧장 닿는 순간부터 선이 하나예요","건반은 이제 왼쪽|돌아가지 않아도 돼요|또렷해진 소리를 들어 보세요","처음 · 오른쪽 문을 거쳐서|지금 · 왼쪽에서 바로","첫 음은 문 너머, 둘째는 같은 방"])
def spot(d,xy,r,color,outline=ink,width=3):
    x,y=xy
    d.ellipse((x-r,y-r,x+r,y+r),fill=color,outline=outline,width=width)

def pointer(d,a,b,color):
    angle=math.atan2(b[1]-a[1],b[0]-a[0])
    def back(v):return (b[0]-22*math.cos(angle+v),b[1]-22*math.sin(angle+v))
    d.line([a,b],fill=color,width=6)
    d.polygon([back(-.47),b,back(.47)],fill=color)


def channels(s):
    i=s['id']
    if i in (15,16,17,18,19,20,21,23,24):
        return (.46*math.sqrt(.5),)*2
    if i==3 or i>=48:
        a=(1+s['pan'])*math.pi/4
        k=s['level'] if i==3 or i>=53 else 1.
        return math.cos(a)*k,math.sin(a)*k
    return (math.sqrt(.5),)*2

def earbars(d,s):
    lit=0<=s['beat']<46
    for j,amp in enumerate(channels(s)):
        x=184+535*j
        tag(d,x,791,['왼쪽','오른쪽'][j],white,36)
        x-=91
        d.rounded_rectangle((x-5,829,x+187,870),12,fill=ink)
        for k in range(10):
            on=(k+.5)<10*amp
            color=(gold if lit else cyan) if on else '#374f67'
            d.rounded_rectangle((x+k*18+2,835,x+k*18+15,864),4,fill=color)


def spread(d,s):
    d.rectangle((61,509,840,898),fill=ink)
    for j,hz in enumerate([C4/2,4*C4]):
        x,y=261+380*j,645
        d.rounded_rectangle((x-179,522,x+179,884),17,fill=ink)
        length,amps=wavefront(hz)
        say(d,x,565,['낮은 음','높은 음'][j],gold,40)
        d.line((x-162,y,x-36,y),fill=white,width=12)
        d.line((x+36,y,x+162,y),fill=white,width=12)
        for k in range(5):
            r=(k+s['position'])*32.
            if r<6:continue
            for a,v in enumerate(amps[:-1]):
                if v<.115:continue
                def end(i):
                    t=math.radians(i-90)
                    return x+r*math.sin(t),y+r*math.cos(t)
                d.line([end(a),end(a+1)],fill=gold if v>.5 else '#bc8755',width=3+int(v*5))
        say(d,x,843,['옆까지 넓게','정면에 집중'][j],white,39)


def workload(d,s):
    i,t=s['id'],s['position']
    if i==36:
        a=(423,815)
        b=(423+93*t,815-41*t)
        spot(d,a,16,ink,cyan,3)
        d.line((a,b),fill=cyan,width=6)
        spot(d,b,17,cyan)
        tag(d,235,627,'가령 한 걸음',white,34)
    else:
        d.rectangle((61,509,840,898),fill=ink)
        rooms=1 if i==37 else 1+int(23*t)
        nx,ny=(1,1) if i==37 else (6,4)
        w,h=732/nx,306/ny
        for j in range(rooms):
            x,y=85+j%nx*w,516+j//nx*h
            d.rectangle((x,y,x+w-5,y+h-5),fill='#193955',outline=white,width=3)
            x+=w*.5
            y+=h*.5
            spot(d,(x,y),5 if nx>1 else 10,gold)
            for k in range(3 if nx>1 else 9):
                r=(k+t)*(.425*h)/(3 if nx>1 else 9)
                spot(d,(x,y),r,None,cyan,2 if nx>1 else 4)
        say(d,451,858,f'방 {rooms}개 · 계산할 물결',white,38)

def diagram(d,s,pt,loc):
    i=s['id']
    p,q,r=map(pt,'pqr')
    if i==33:
        spread(d,s)
        return
    if i in (2,4,5):
        tag(d,237,599,'피아노',gold,38)
        tag(d,236,818,'듣는 위치',cyan,36)
    if i==5:
        pointer(d,(340,830),(340,755),white)
    if i in (6,7,8,10,11):
        if i!=6 or s['portion']>.85:tag(d,269,646,'4 m',white,40)
    if i==14:
        spot(d,loc((0,0,0)),31,None,orange,6)
    if 15<=i<=21:
        muffled=i in (18,19,20) or i==21 and s['repeat']==1
        tag(d,660,612,'고음도 감소' if muffled else '전체만 감소',orange if muffled else white,36)
    if 23<=i<=24 or i in (40,41):
        gap=loc((3.,0,0))
        x=(r[0]+gap[0])/2
        d.rounded_rectangle((r[0]-6,r[1]-21,gap[0]+6,gap[1]+21),9,outline=gold,width=6)
        tag(d,694,603,'열린 문',gold,38)
        pointer(d,(666,639),(x+10,674),gold)
    if i in (29,30,31,32):
        length=343/(4*C4 if i==32 else C4/2)
        tag(d,670,570,f'파장 {length:.2f} m',white,34)
        x=202
        # Scale bar in the same world units as the wave spacing.
        w=length*780/s['below'][2]
        d.rounded_rectangle((x-24,541,x+169,616),10,fill=ink)
        d.line((x,578,x+w,578),fill=cyan,width=6)
        for z in (x,x+w):d.line((z,557,z,599),fill=cyan,width=6)
    if i in (36,37,38):
        workload(d,s)
    if i in (45,46,47):
        u=s['portion']
        if u>.24:pointer(d,q,tuple(a+u*(b-a)for a,b in zip(q,r)),mint)
    if i in (51,52,53):
        tag(d,243,620,'2.69 m',gold,38)
        tag(d,683,759 if i!=53 else 732,'2.69 m',mint,38)
    if i in (54,55,56,57):
        x,y=r
        a=math.degrees(math.atan2(r[1]-p[1],r[0]-p[0]))
        d.line((x,y,2*x-p[0],2*y-p[1]),fill=white,width=4)
        d.arc((x-56,y-56,x+56,y+56),a,a+s['bend'],fill=gold,width=7)
        tag(d,676,623,f"{s['bend']:.0f}°",gold,42)
    if i>=59:
        a=s['bearing']
        direction=('오른쪽' if a>0 else '왼쪽')+f' {abs(a):.0f}°' if abs(a)>=.5 else '정면'
        tag(d,231,609,direction,cyan,37)
    if (i==3 and s["beat"]>=0) or i in (8,11,15,16,17,18,19,20,21,23,24,48,49,53,57) or i>=59:earbars(d,s)
    if 0<=s['beat']<46:
        spot(d,p,19+int(14*s['press']),None,gold,6)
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
        if j:
            diagram(d,s,pt,loc)
    return im


def grid(c,v,engine):
    folder=engine['folder'];index=c['views'][v][2]
    row=trace(folder)[index][0]
    return panel(folder,index,pose(c['id'],int(row['tick'])))
