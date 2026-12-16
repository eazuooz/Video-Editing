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



from score093 import VIEWS,SCENES,TICKS,pose,project

sequences=[['건반 다섯 개'], ['가운데 도착'], ['지나간 빛', '점수는 그대로'], ['꼬리를 짧게'], ['같은 순간, 다른 길이'], ['빛이 남은 첫 순간', '같은 빛이 남은 다음 순간'], ['앞쪽의 작은 점', '지금 연주할 자리'], ['점 뒤에 남은 빛'], ['지나온 곳을 기록', '기록을 잇는다'], ['최근 위치만', '짧게 남은 빛'], ['오래된 자리도', '길게 남은 빛'], ['어디서 시작할까?', '출발점을 정한다'], ['같은 시간에 간 거리'], ['두 배 빠르게', '두 배 먼 곳까지'], ['원래 빠르기로'], ['빠르게 지나가면', '두 순간만 본다면?'], ['첫 위치'], ['다음 위치'], ['그 사이에는?', '가운데를 놓쳤다'], ['이번엔 박자표로'], ['처음 확인한 시각'], ['다음에 확인한 시각'], ['두 시각 사이', '박자가 있는 시각'], ['사이를 검사', '한 번 켠다'], ['끝에 걸친 박자'], ['앞 구간의 끝은 포함'], ['다음 구간의 시작은 제외'], ['같은 박자, 늦은 입력'], ['어디까지 허용할까?', '앞뒤로 20밀리초'], ['조금 늦은 입력'], ['입력은 그대로'], ['앞뒤로 40밀리초'], ['이번엔 성공'], ['점의 크기는 그대로'], ['채점할 시간만 변경'], ['두 시계로 합주한다면?', '일단 내 화면에서'], ['두 시계의 차이', '기준 시계가 더 빠르다'], ['같은 입력을 옮기면', '기준 시각으로 환산'], ['기준 박자와 비교', '얼마나 늦었을까?'], ['허용 범위를 벗어났다'], ['내가 먼저 본 점수', '함께 보는 점수'], ['처음과 같은 건반'], ['한 박자에 한 점']]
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


def on_stage(d,s,pt):
    v=s['view']
    ring(d,pt('p'),white,22)
    if v in (1,2,3,4,5,6,24,25,26,27,42,43):
        if v==26:tag(d,185,102,'다시 보기',gold,31,205)
        tag(d,710,102,f"점수   {s['count']}",mint if s['count'] else white,36,215)
    if v in (1,2,3,4,7,15,16,17,18,19,20,23,24,25,26,27,42,43):
        x,y=pt('q')
        arrow(d,(x,382),(x,y+41),gold)
        tag(d,x,397,'가운데 건반',gold,30,246)
    if v in (7,8):
        x,y=pt('p')
        tag(d,x,110,'현재 위치',white,31,179)
        arrow(d,(x,137),(x,y-28),white)
    if 28<=v<=41:
        if v in (28,29,31,32,34,35,37,38,39,40):
            tag(d,684,98,'내 입력   180',white,32,264)
        else:
            title='확정' if s['commit'] else '예상' if v>=36 else '점수'
            tag(d,704,98,f"{title}   {s['count']}",mint if s['count'] else orange,36,235)


def history(d,s,pt,loc):
    v=s['view']
    x,y=pt('p')
    u,w=pt('q')
    ring(d,(x,y),white,23)
    if v in (5,6,14,42,43):
        other=s['alt'] if v==14 else s['x']
        ring(d,loc((other,0,-.6)),cyan,23)
    if v==5:
        tag(d,450,502,'짧은 꼬리   40밀리초',gold,35,586)
        tag(d,450,806,'긴 꼬리   200밀리초',cyan,35,586)
        return
    if v==6:
        tag(d,450,502,'빛이 남는 동안 두 번 확인',white,34,793)
        for j,ms in enumerate((163,235)):
            xx,yy=loc(((ms-150)*.02,0,-.6))
            if s['step']>=ms:
                ring(d,(xx,yy),gold,24)
                say(d,xx,803,str(j+1),gold,33,60)
        tag(d,450,860,'163밀리초와 235밀리초' if s['step']<235 else '두 순간에 보이지만 한 박자',mint,34,653)
        return
    if v==14:
        tag(d,450,502,'위는 원래 빠르기',gold,35,600)
        tag(d,450,841,'아래는 두 배 빠르게',cyan,35,700)
        return
    if v in (7,8,9,10,11):
        if x-u>60:ring(d,(u,w),gold,17)
        tag(d,450,504,'흰 원은 지금 위치',white,34,690)
        msg='노란 선은 지나온 길'
        if v==9:msg=f"기록한 위치   {len(s['trail'])}개"
        if v in (10,11):msg=f"최근 {s['history']}밀리초   ·   {len(s['trail'])}개 위치"
        tag(d,450,845,msg,gold,34,754)
        return
    if v in (12,13,15):
        a,b=loc((-3,0,.44))
        tag(d,139,502,'출발',gold,32,180)
        line(d,[(a,b-53),(a,b+54)],gold,5)
        if x-a>62:arrow(d,(a,685),(x,685),mint)
        tag(d,450,843,'같은 시간만큼 움직여 비교',white,34,729)
        return
    tag(d,450,504,'처음의 긴 꼬리' if v>=42 else '지나온 자리에 남은 빛' if v==3 else '짧은 꼬리' if v==4 else '흰 원을 따라가세요',white,34,780)
    tag(d,450,839,'박자를 지났다' if s['count'] else '아직 박자 전',mint if s['count'] else gold,34,720)
def moments(d,s,pt,loc):
    v=s['view']
    x,y=pt('p')
    left=pt('q')
    right=pt('r')
    if v<20:
        tag(d,450,509,'첫 위치           다음 위치',white,34,770)
        ring(d,(x,y),white,23)
        if v==19:
            for at in (-1,1):ring(d,loc((at,0,.58)),cyan,21)
        tag(d,451,850,'확인한 두 곳은 모두 건반 밖' if v in (16,19) else '건반 왼쪽' if v==17 else '건반 오른쪽',gold,36,771)
        return
    tag(d,450,497,'박자표   ·   밀리초',white,31,480)
    for i,(ms,xx) in enumerate(((100,left[0]),(150,451),(200,right[0]))):
        if ms==150 and v<23:continue
        color=gold if ms==150 else mint if (v,ms) in [(21,100),(22,200)] else white
        say(d,xx,555,str(ms),color,32,96)
        if color==mint:ring(d,(xx,left[1]),mint,23)
    if v==27:
        # The point indicating the moving time can coincide with the excluded endpoint.
        tag(d,451,850,'150은 이미 센 박자',cyan,35,816)
    elif v==26:tag(d,451,850,'앞 구간 다시 보기   ·   100에서 150까지',gold,34,802)
    elif v==25:tag(d,451,850,'150에서 두 구간이 만난다',gold,35,795)
    elif v==24:tag(d,451,850,'사이에 있는 박자 한 번' if s['count'] else '200까지 확인하는 중',mint,35,780)
    elif v==23:tag(d,451,850,'박자는 150에 있다',gold,35,790)
    else:tag(d,451,850,'100에서 200까지',white,36,802)
    if v!=27 or s['step']>165:ring(d,(x,y),white,23)


def clock_reading(s):
    # The clock adjustment and the distance from the beat use different origins.
    adjust=s['common']-s['press']
    return f"{s['press']} + {adjust} = {s['common']}밀리초"


def timing(d,s,pt,loc):
    v=s['view']
    limit=s['limit']
    x,y=pt('p')
    upper=loc(((s['press']-150)/35,0,.58))
    ring(d,upper,white,22)
    ring(d,(x,y),mint if s['confirmed'] else orange,23)
    if v>=36:
        tag(d,451,498,'내 시계   180   ·   박자   150',white,32,810)
        tag(d,154,615,'내 시계',white,31,198)
        tag(d,154,738,'기준 시계' if v>=38 else '보정 전',cyan,31,207)
        if v==36:
            msg='내가 본 결과   1점'
        elif v==37:
            msg='기준 시계가 30밀리초 앞선다'
        elif v==38:
            msg=clock_reading(s)
        elif v==39:msg='210에서 150을 빼면 60밀리초'
        elif v==40:msg='허용 끝은 190   ·   입력은 210'
        else:msg='함께 보는 점수   0점' if s['commit'] else '내가 먼저 본 점수   1점'
        tag(d,451,851,msg,cyan if v<39 else orange,35,814)
        if v>37:say(d,x,793,str(s['common']),white,32,132)
        return
    if v==35:
        tag(d,451,494,'입력 시각은 180으로 같다',white,33,780)
        tag(d,147,614,'앞뒤 20',white,31,177)
        tag(d,147,738,'앞뒤 40',white,31,177)
        tag(d,451,849,'아래에서만 범위 안',mint,36,750)
        return
    tag(d,451,494,'박자   150    ·    입력   180밀리초',white,32,805)
    say(d,451,552,'150',gold,33,91)
    tag(d,161,738,'판정',white,31,155)
    if v==28:
        tag(d,161,616,'누른 때',white,32,170)
        arrow(d,(451,685),(x,685),gold)
        tag(d,451,851,'180에서 150을 빼면 30밀리초',gold,35,813)
    else:
        tag(d,161,616,f'앞뒤 {limit}',mint,32,218)
        tag(d,746,616,'흰 점은 입력',white,30,195)
        for ms,xx in ((150-limit,451-limit*902/(8.6*35)),(150+limit,451+limit*902/(8.6*35))):
            say(d,xx,792,str(ms),mint,32,95)
        results={29:'130부터 170까지',30:'10밀리초 벗어났다',31:'누른 때는 180 그대로',32:f'{150-limit}부터 {150+limit}까지',33:'180은 범위 안',34:'같은 빛, 달라진 결과'}
        tag(d,451,851,results[v],orange if v==30 else mint,35,813)


def annotate(d,s,j,pt,loc):
    v=s['view']
    if not j:on_stage(d,s,pt)
    elif v<16 or v>=42:history(d,s,pt,loc)
    elif v<28:moments(d,s,pt,loc)
    else:timing(d,s,pt,loc)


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
