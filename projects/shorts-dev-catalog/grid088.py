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



from score088 import VIEWS,SCENES,TICKS,pose,project
from swing088 import knob, HALF, RADIUS
from walk088 import REACH

sequences=[["손이 닿았는데","왜 문만 멀어지지?"],["빨간 문 실험","어디에 멈출까?"],["한 걸음 뒤에서","팔을 다 뻗어도"],["손끝과 손잡이","모자란 거리"],["바로 앞에 서면","손은 닿는다"],["문과 겹친 몸통"],["한 발 물러서서","닿는 자리 찾기"],["문만 돌리면","손은 제자리"],["문 끝의 손잡이","이동 경로는 원호"],["더 뻗을 수 있을까?","팔 길이의 한계"],["몸도 따라간다","지날 틈이 열린다"],["걸리는 곳이 없다면","허공을 짚는 손"],["어떻게 맞출까?"],["발을 놓을 두 자리"],["열기 입력","먼저 발을 맞춘다"],["손이 목표로"],["자리 잡고","정해 둔 동작으로"],["손을 떼고","문 너머로"],["손이 닿는 순간","뒤로 가면?"],["여는 동작이 우선","잠깐 막은 이동"],["손은 잘 맞지만","느려지는 반응"],["걸음을 살리자","다리는 그대로"],["걷는 중에 팔 뻗기"],["닿을 수 있는 거리"],["손의 목표","팔꿈치 방향"],["손에서 출발","관절 각도를 계산"],["역운동학"],["같은 순간의 두 속도","다르게 굽는 팔꿈치"],["놓는 순간도 중요"],["손을 꼭 맞춰야 할까?"],["버튼을 누르면","먼저 열린다"],["반대로 오면?","방향을 그대로 두면"],["사람 쪽으로 열리는 문"],["다가온 쪽을 보고","반대쪽으로"],["건너편에 누가 있다면?","반대편 공간도 확인"],["한쪽만 고정하면?"],["고정한 회전축","회전 한도 95°"],["버튼 없이","몸이 닿는 순간"],["몸이 밀면","축을 중심으로"],["접촉이 끝나도","남아 있는 회전"],["회전을 더 빨리 줄이면?"],["같은 속도로 접근","열린 각도 비교"],["손끝이 중요하면","손잡이에 맞추기"],["달리는 맛이 중요하면","걸음을 살리기"]]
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


def hand(d,s,j,p,pt,loc,row):
    v=s['view']
    palm,goal=pt('palm'),pt('grip')
    gap=p['error'];distance=round(100*gap)
    if v==25:
        x,y=pt('elbow')
        arrow(d,(x-88,y+86),(x-17,y+19),white)
    if v in (9,10):
        line(d,[loc(knob(p['angle']*a/30)) for a in range(31)],gold)
    if v in (23,24,25,26,27,28,29):
        line(d,[pt('shoulder'),pt('elbow'),pt('wrist'),palm],mint,6)
        ring(d,pt('elbow'),white,14)
        ring(d,pt('shoulder'),cyan,12)
    if v in (1,3,4,7,8,12,16,17,43) and distance>5:
        line(d,[palm,goal],orange,5)
    ring(d,goal,gold,24)
    ring(d,palm,mint,14)
    if v==28:
        def vec(label):
            return [float(row[label+'W'+k])-float(row['elbowW'+k]) for k in 'xyz']
        u,w=vec('shoulder'),vec('wrist')
        angle=sum(a*b for a,b in zip(u,w))/(math.hypot(*u)*math.hypot(*w))
        extent=math.degrees(math.acos(max(-1,min(1,angle))))
        tag(d,157,100 if not j else 497,'걷기' if j==0 else '절반 속도',white,31,260)
        tag(d,726,107 if not j else 507,f'팔꿈치 {extent:.0f}°',mint,32,299)
        if j:frame(d,'','문 각도와 경과 시간은 같다',white)
        return
    if v in (23,25,26,27):
        value='어깨  →  팔꿈치  →  손' if v==23 else '굽는 쪽도 정한다' if v==25 else '목표에 맞춰 각도를 계산'
        col=mint
    elif v in (10,24):
        value=f"팔 길이 {100*REACH:.0f} cm     목표까지 {100*p['reach']:.0f} cm"
        col=orange if p['reach']>REACH else white
    elif v==29:
        value='문을 놓고 걷기' if p['weight']<.05 else '손의 영향 줄이기'
        col=white
    elif gap<.001:value,col='손과 손잡이가 만났다',mint
    elif distance<1:value,col='1 cm 미만',white
    else:value,col=f'떨어진 거리   {distance} cm',orange
    tag(d,157,494,'손',mint,32)
    tag(d,745,494,'손잡이',gold,32)
    frame(d,'',value,col)


def plan(d,s,j,p,pt,loc):
    v=s['view'];a=p['angle']
    h=pt('hinge');tip=pt('edge');body=pt('centre')
    if v in (36,37,38,39,40,41,42):
        if v==37:
            line(d,[loc((1.2*math.cos(b*.01),0,1.2*math.sin(b*.01)))for b in range(167)],white,4)
        line(d,[h,tip],gold,6)
        ring(d,h,gold,14)
        if v==39:
            q=(p['x'],0,p['z'])
            off=(-math.sin(a),0,math.cos(a))
            arrow(d,loc(q),loc(tuple(m+.49*n for m,n in zip(q,off))),white)
    if v in (6,32,33,34,35):
        ring(d,body,orange if p['free']<0 else white,48)
    if v in (32,33,34,35):
        arrow(d,(body[0],body[1]-65),(body[0]+70*p['side'],body[1]-65),mint)
    if v==35:
        ring(d,loc((.76,0,.35)),orange if s['opposite']<0 else white,48)
    deg=math.degrees(abs(a))
    if v==42:
        tag(d,165,102 if not j else 496,'기본' if not j else '회전 빨리 줄임',white,30,280)
        tag(d,736,105 if not j else 498,f'{deg:.0f}°',gold,36)
        if j:frame(d,'','같은 시간  ·  같은 출발 속도',mint)
        return
    if v in (19,20,21):
        if s['stick']:
            arrow(d,(body[0]-27,body[1]-69),(body[0]-148,body[1]-69),orange)
        value='뒤로 입력하기 전' if not s['stick'] else '뒤로 입력  ·  지금은 무시' if not s['applied'] else '동작 끝  ·  이동 가능'
    elif v==35:value='맞은편 사람과 겹침' if s['opposite']<0 else '주황색은 맞은편 사람'
    elif v in (32,33,34,6):value='문짝과 몸통이 겹친다' if p['free']<0 else '문과 몸 사이에 여유가 있다'
    elif v==40:value=f'떨어진 뒤   {deg:.0f}°'
    elif v in (36,37,39,41):value=f'문이 돈 각도   {deg:.0f}°'
    elif v==38:value='접촉이 시작됐다' if p['impulse']>0 else '닿기 전에는 멈춘 문'
    elif v in (30,31,44):value='버튼 누르기 전' if s['step']<26 else '버튼으로 먼저 열기'
    else:value='몸통이 지나갈 길이 생긴다'
    col=orange if p['free']<-.001 or (s['opposite'] or 0)<0 else white
    frame(d,'위에서 본 몸통',value,col)


def panel(folder,index,s):
    rows=trace(folder)[index]
    assert len(rows)==2
    im=Image.new('RGB',(902,902),ink)
    pic=plate(folder,index)
    im.paste(pic.crop((0,0,902,451)).resize((780,390),Image.Resampling.LANCZOS),(61,58))
    im.paste(pic.crop((0,451,902,902)),(0,451))
    d=ImageDraw.Draw(im)
    say(d,451,29,titles[s['id']],white,38,837)
    for j,(row,p,cam,mode) in enumerate(zip(rows,(s['actor'],s['second']),(s['above'],s['below']),(s['main'],s['close']),strict=True)):
        assert all(int(row[key])==s[key] for key in ('id','tick','view','step'))
        assert int(row['panel'])==j
        def pos(x,y):
            return (x*scale,y*scale) if j else (x*small+61,y*small+58)
        def pt(k):return pos(float(row[k+'X']),float(row[k+'Y']))
        def loc(v):return pos(*project(cam,v,j))
        if mode=='map':plan(d,s,j,p,pt,loc)
        if mode=='hand':hand(d,s,j,p,pt,loc,row)
        if mode=='foot':
            for key in ('ankle','left'):ring(d,pt(key),mint,18)
            frame(d,'발 위치','걷는 다리' if s['view']==22 else '노란색은 멈출 자리',gold)
    return im


def grid(c,v,engine):
    folder=engine['folder'];index=c['views'][v][2]
    row=trace(folder)[index][0]
    return panel(folder,index,pose(c['id'],int(row['tick'])))
