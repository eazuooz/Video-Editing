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



from score096 import VIEWS,SCENES,TICKS,pose,project

titles={i:['바퀴만 멈추면?', '위 · 바퀴를 그린 수레', '위 · 바퀴를 그린 수레', '움직일 길부터', '수레를 끄는 점', '바닥의 높이는?', '아래로 선을 내리면', '앞뒤를 따로 재기', '같은 높이로 들면', '곡선 위에서 직진?', '수레 앞을 길에 맞추기', '바퀴가 안 돈다면?', '간 거리만큼 회전', '노란 점을 따라가면', '한 바퀴의 길이', '곡선을 만드는 세 점', '스플라인 곡선', '뒤 칸의 위치는?', '길에 없던 턱', '앞바퀴가 파묻힌다', '바닥 높이를 바로 쓰면', '바퀴부터 올리기', '바퀴와 짐 사이', '바퀴가 먼저, 짐은 나중에', '턱을 지난 뒤에도', '흔들림이 줄어드는 이유', '거리부터 정하는 방법', '바퀴가 수레를 민다면?', '앞뒤가 따로 움직인다', '앞바퀴만 오를 때', '바퀴 아래의 거리', '헛도는 바퀴', '바닥과 주고받는 힘', '평지에서의 실험', '위 · 빈 수레 50 kg', '위 · 같은 속도  |  50 kg', '위 · 같은 힘  |  50 kg', '위 · 가벼운 수레  |  50 kg', '위 · 정지 상태에서 출발', '위 · 50 kg  |  4 m 이동', '지나갈 모습만 필요할 때', '위 · 빈 수레  |  50 kg', '처음에 멈춘 건?'][v-1] for i,v in VIEWS.items()}
notes={2: '바퀴의 회전', 3: '수레는 계속 이동', 4: '아래 · 바퀴가 보인다', 5: '아래 · 바퀴를 숨긴다', 6: '아래 · 바퀴를 숨긴 모습', 8: '민트색이 정해 둔 길', 9: '노란 점을 길 위에', 10: '점이 수레를 이끈다', 11: '바퀴와 땅이 닿는 곳', 12: '위에서 아래로', 13: '닿은 곳에 노란 점', 14: '왼쪽 뒤, 오른쪽 앞', 15: '앞쪽의 점이 더 높다', 16: '두 점이 같이 상승', 17: '짐의 기울기는 그대로', 19: '공중에서 본 길', 20: '길이 휘는 방향', 21: '노란 화살표가 따라 돈다', 22: '바퀴를 크게 보면', 23: '흰 점부터 간 길이', 24: '그만큼 바퀴를 돌린다', 25: '위에서 아래로 반 바퀴', 26: '바퀴 둘레 약 2 m', 27: '다시 맨 위로', 29: '먼저 점을 놓고', 30: '직선으로 이은 경우', 31: '꺾임을 부드럽게', 32: '같은 곡선 위에서', 33: '앞뒤 간격 3.48 m', 34: '민트색은 원래 경로', 35: '주황색은 새로운 턱', 36: '수레 높이는 그대로', 37: '바퀴에 짐을 고정', 38: '바퀴와 짐이 같이 상승', 39: '바닥을 따르는 바퀴', 40: '노란 스프링을 보세요', 41: '먼저 눌리고', 42: '다시 펴지는 스프링', 44: '뒷바퀴가 내려온다', 45: '짐은 계속 흔들린다', 46: '움직임에 맞서는 힘', 47: '갈수록 작아지는 진동', 48: '먼저 정한 거리', 49: '거리에 맞춘 회전', 50: '바닥을 밀 수 있다면?', 51: '앞쪽에만 턱이 있다', 52: '서로 다른 두 높이', 53: '앞은 올라가도', 54: '뒤는 아직 평지', 55: '민트색 선의 끝', 56: '주황색은 빈틈', 57: '회전해도 바닥과 떨어진다', 58: '바퀴가 땅을 뒤로', 59: '땅이 바퀴를 앞으로', 60: '수평으로 미는 힘만 비교', 61: '아래 · 같은 선로', 62: '아래 · 짐을 더한 100 kg', 63: '아래 · 100 kg', 64: '아래 · 100 kg', 65: '아래 · 100 kg', 66: '아래 · 100 kg', 67: '아래 · 100 kg', 68: '아래 · 100 kg', 69: '아래 · 100 kg', 71: '멀리 지나가는 수레', 72: '경로만 따라가도 된다', 73: '아래 · 100 kg', 74: '아래 · 100 kg', 75: '회전을 멈춘 바퀴', 76: '수레 위치는 길이 정했다'}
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


def labels(s):
    v=s['view'];t=s['t'];k=s['id']
    text=notes[k]
    if v==1 and s['travel']>=.95:text='회전만 멈췄다'
    if v==2:text='아래 · 바퀴를 숨긴다' if t>.45 else '아래 · 바퀴가 보인다'
    if v==3:text='아래 · 바퀴를 숨긴 모습'
    if v in (13,14,15):
        return text, f"{s['travel']:.2f} m"
    if v in (25,26):return text,'주황 점 · 최대 4배 확대'
    if v==33:
        return ('← 바닥을 민다','수레가 받는 힘 →' if t>.34 else '')
    if v==36:return text, f"두 수레 모두 {s['travel']:.1f} m"
    if v in (37,38,39,40,42):
        if v==40:return text,'2 m 이동'
        return text,f"100 N   {2*s['fraction']:.1f}초"
    return text,''


def annotate(d,s,j,pt,loc):
    v=s['view'];t=s['t'];a,b,c=(pt(x) for x in 'pqr')
    if not j:
        if v in (1,12,43):
            ring(d,loc((s['x']+.95,.32,-.64)),gold,36)
        if v in (35,36,37,38,39,40,42):
            if v==39:tag(d,180,99,'50 kg',mint,32,200)
        return
    msg,detail=labels(s)
    y=481 if s['dual'] else 493
    if detail:
        tag(d,223,y,msg,orange if v==33 else white,32,408)
        tag(d,673,y,detail,mint if v==33 else gold,32,414)
    else:
        tag(d,451,y,msg,white,35,831)
    if v in (10,11,18):
        angle=s['heading']
        def along(dist):
            return loc((s['x']+math.cos(angle)*dist,1,s['z']+math.sin(angle)*dist))
        arrow(d,along(-.72),along(1.03),gold)
    elif v in (2,3,36,37,38,39,40,42):
        for k,x in enumerate((s['x'],s['other'])):
            cam=s['above']
            px,py=project(cam,(x,.975,0),0)
            px,py=px*small+61,py*small+58+451*k
            line(d,[(px,py+14),(px,py+112)],gold,5)
            ring(d,(px,py),gold,13)
            if v in (37,38,39,42):
                travel=x+1.92
                tag(d,px,413+451*k,f'{travel:.2f} m',gold,32,180)
    elif v in (6,7,8,9):
        if v>=8:ring(d,loc((s['x']-.95,s['rear'],0)),mint,18)
        if v!=7 or t>.59:ring(d,loc((s['x']+.95,s['front'],0)),gold,18)
    elif v in (12,13,14,15,31,32):
        if v<=15 or v==32:ring(d,b,gold,23)
        if v==32:
            x,y=c
            line(d,[(x+56,y),(x+86,y),(x+86,y-99),(x+56,y-99)],orange,6)
    elif v in (16,17):
        def guide(x):
            u=abs(x/5)
            h=u if v==16 else (3*u*u-2*u*u*u)
            return loc((x,0,h*2-1))
        line(d,[guide(i/10) for i in range(-50,51)],mint,7)
        for x in (-5,0,5):
            ring(d,loc((x,0,(1 if x else -1))),gold,21)
    elif v in (19,20,21,29,30):
        ring(d,c,orange if v<21 else mint,52)
        if v in (29,30):ring(d,a,gold,52)
    elif v in (22,23,24):
        ring(d,loc((s['x']+.95,.92+s['head'],0)),white,17)
        ring(d,c,gold,18)
    elif v in (25,26):
        x=s['x']-.95+.82
        h=.98+max(-.45,min(.45,4*(s['tail']-s['rear'])))
        ring(d,loc((x,h,0)),orange,21)
        # First dot is the measured rear spring extension, the trace uses the same samples.
        from score096 import RIDE
        d.rounded_rectangle((13,562,246,756),16,fill=ink)
        say(d,130,593,'스프링 변위',white,32,211)
        d.line((26,686,233,686),fill=white,width=3)
        series=[(26+2.48*(j-92),686-385*(RIDE[j][2][0]-RIDE[j][1][0])) for j in range(92,s['step']+1)]
        if len(series)>1:line(d,series,orange,6)
        x,y=series[-1]
        d.ellipse((x-9,y-9,x+9,y+9),fill=orange)
    elif v==41:
        if s['x']>6.8:tag(d,451,845,'길만 남았다',mint,32,609)


def panel(folder,index,s):
    rows=trace(folder)[index]
    assert len(rows)==2
    im=Image.new('RGB',(902,902),ink)
    pic=plate(folder,index)
    im.paste(pic.crop((0,0,902,451)).resize((780,390),Image.Resampling.LANCZOS),(61,58))
    if s['dual']:
        im.paste(pic.crop((0,451,902,902)).resize((780,390),Image.Resampling.LANCZOS),(61,509))
    else:im.paste(pic.crop((0,451,902,902)),(0,451))
    d=ImageDraw.Draw(im)
    say(d,451,29,titles[s['id']],white,38,837)
    for j,(row,cam) in enumerate(zip(rows,(s['above'],s['below']),strict=True)):
        assert all(int(row[key])==s[key] for key in ('id','tick','view','step'))
        assert int(row['panel'])==j
        def pos(x,y):
            if j and s['dual']:return (x*small+61,(y-540)*small+509)
            return (x*scale,y*scale) if j else (x*small+61,y*small+58)
        def pt(k):return pos(float(row[k+'X']),float(row[k+'Y']))
        def loc(v):return pos(*project(cam,v,j))
        annotate(d,s,j,pt,loc)
    return im


def grid(c,v,engine):
    folder=engine['folder'];index=c['views'][v][2]
    row=trace(folder)[index][0]
    return panel(folder,index,pose(c['id'],int(row['tick'])))
