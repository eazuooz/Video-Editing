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



from score091 import VIEWS,SCENES,TICKS,pose,project

sequences=[['회전 방향만 맞추면'], ['발이 튄다'], ['오른쪽은 맞는데', '지지하는 발이 바뀐다'], ['무엇을 놓쳤을까?'], ['동작 나누기', '정지'], ['첫걸음', '걷기'], ['멈추기'], ['한 동작에 한 칸'], ['화살표로 연결하기'], ['앞으로 밀면 출발'], ['놓으면 멈춤'], ['걷는 동안에도', '딛는 발은 번갈아'], ['왼발로 돌까, 오른발로 돌까?', '연결할 선이 늘어난다'], ['위에서 바라본 길'], ['두 발과 앞으로 갈 길'], ['맞는 동작 찾기', '모션 매칭'], ['첫째, 직진'], ['둘째와 셋째, 서로 다른 회전'], ['시작할 시각 표시', '초당 30장'], ['한 동작에서 24장', '세 동작에서 72장'], ['한 장을 골라서', '발은 어디에?'], ['어느 쪽으로 얼마나 빨리?', '왼발과 오른발의 속도'], ['이어서 걷는 모습을 보면', '0.5초 뒤와 1초 뒤'], ['위치와 보는 방향'], ['동작의 한 순간', '숫자 한 줄'], ['우리 실험은 20칸'], ['오른쪽으로 꺾고 싶다면?'], ['왼발은 땅에', '오른발은 공중에'], ['갈 길은 아직 모른다', '어떻게 적을까?'], ['지금 입력을 유지하면', '예상 경로'], ['현재의 발과 앞길', '같은 순서로 20칸'], ['첫 장 세 개만 비교'], ['칸마다 차이 구하기', '제곱해서 더한다'], ['제곱근을 구해서', '한 값으로 비교'], ['짧을수록 잘 맞는다'], ['직진은 발이 맞지만', '길은 다르다'], ['둘째는 길이 맞지만', '딛는 발이 반대'], ['셋째는 둘 다 비슷', '첫 장 중 가장 짧다'], ['같은 동작에서도', '바뀌는 자세'], ['72장 전부 찾아보기'], ['두 번째 동작의 처음', '0.4초 뒤에는 왼발'], ['길은 같고 발도 비슷'], ['위치와 방향 맞추기'], ['그다음부터 이어 재생'], ['떠 있는 오른발', '아직 남은 차이'], ['순간 전환'], ['0.2초 동안 섞기', '튀는 느낌이 줄어든다'], ['매번 갈아탈까?'], ['셋째를 계속 걷는 중이라면', '이득은 약 3점'], ['4점 넘게 좋아져야 전환', '이번엔 그대로'], ['길만 맞추면', '왼발에서 오른발로'], ['발까지 맞추면', '왼발은 제자리']]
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


from score091 import QUERY, COST, BEST, INDEX, sample, features

labels=["우회전만 고른 순간","왼발이 뜨고 오른발이 내려온다","바닥에 닿는 쪽이 바뀐다","같은 방향   다른 발","두 발을 땅에","한 발 떼고   계속 걷기","두 발이 다시 땅에","정지에서 멈추기까지","동작을 잇는 화살표","입력 켜짐","입력 꺼짐","노란 왼발   파란 오른발","같은 회전도 두 갈래","초록 선은 앞으로 갈 길","지금 자세  +  원하는 길","지금에 맞는 다음 동작","계속 직진","한쪽은 더 급하게 돈다","각 칸이 시작 후보","24장씩 세 줄","몸 중심에서 잰 거리","빠를수록 더 긴 화살표","두 시각의 위치","화살표는 그때 볼 방향","양발 12칸   경로 8칸","12 + 8 = 20칸","초록 선이 목표","지금 왼발 자리","현재 발은 알지만 앞길은?","입력을 유지한다고 가정","저장한 자세와 같은 기준","직진과 두 회전","차이가 클수록 높은 막대","점수 = 제곱근 × 100","작을수록 가깝다","첫째는 경로 차이","둘째는 발 차이","셋째가 가장 가깝다","처음과 달라진 발","세 줄 모두 비교","둘째에서 열두 칸 뒤","14점보다 작은 11점","똑같은 위치에서 출발","고른 순간 뒤도 저장","떠 있는 발 차이 약 9 cm","이전 자세에서 곧장 바꿈","그 사이를 조금씩 섞는다","원래 동작을 계속할까?","14점에서 11점으로","4점 이하는 그대로","딛는 쪽이 바뀐다","왼발은 같은 곳에"]
slate='#153249'
dim='#56788e'
roles=('직진','둘째','셋째')


def states(d,s):
    v=s['view']
    k=s['step']
    current=0 if k<0 else 1 if k<24 else 2 if k<=72 else 3
    for index,name in enumerate(('정지','첫걸음','걷기','멈추기')):
        x=123+index*217
        active=index==current
        d.rounded_rectangle((x-79,463,x+79,547),15,fill=gold if active else ink,outline=gold if active else dim,width=4)
        say(d,x,504,name,ink if active else white,33,150)
        if v>=9 and index<3:arrow(d,(x+82,505),(x+134,505),gold if current==index+1 else white)


def board(d,s):
    v=s['view']
    u=s['u']
    mark=s['cursor']
    if v==19:mark=round(23*u)
    if v==20:mark=round(71*u)
    if v==39:mark=24+round(12*u)
    d.rounded_rectangle((12,507,890,804),20,fill=ink)
    for j,name in enumerate('ABC'):
        if v==19 and j!=2:continue
        y=564+89*j if v!=19 else 655
        say(d,87,y,roles[j],white,31,117)
        for z in range(24):
            idx=j*24+z
            x=155+30*z
            shown=(z<=mark if v==19 else idx<=mark) or v in (41,42)
            height=43 if v<39 else 6+round(53*min(1,COST[name,z*2]))
            a=mark==idx or v==19 and mark==z
            col=gold if a else mint if shown else dim
            d.rectangle((x,y+22-height,x+21,y+22),fill=col)
            if a:d.rectangle((x-3,y-43,x+24,y+29),outline=gold,width=4)
    if v==19:
        say(d,451,568,'한 걸음 주기 0.8초',white,36)
        say(d,451,745,'초당 30장  ×  0.8초  =  24장',mint,34)


def cells(d,s):
    v=s['view']
    compare=v==33
    s0,s1=INDEX['A',0]
    values=s0+s1 if compare else QUERY if v==31 else sum(INDEX['C',0],())
    d.rounded_rectangle((35,565,867,790),18,fill=ink)
    say(d,281,618,'두 발의 위치와 속도',gold,32)
    say(d,675,618,'두 시각의 길',cyan,32)
    for j,value in enumerate(values):
        w=30
        x=64+38*j+(15 if j>=12 else 0)
        scale=abs(QUERY[j]-value) if compare else abs(value)
        tint=gold if j<12 else cyan
        d.rounded_rectangle((x,662,x+w,743),5,outline=dim,width=2)
        if scale>0:d.rectangle((x+4,737-int(min(scale,.8)*85),x+w-4,738),fill=tint)


def bars(d,s):
    v=s['view']
    after=v>=42
    d.rectangle((0,451,901,901),fill=slate)
    candidates=[('A',0),('B',0),('C',0)] if not after else [('C',0),BEST]
    color=[white,cyan,gold] if not after else [gold,mint]
    h=565 if not after else 608
    d.rounded_rectangle((22,h-45,880,h+45+89*(len(candidates)-1)),16,fill=ink)
    for j,(clip,k) in enumerate(candidates):
        x,y=212,h+j*89
        score=round(100*COST[clip,k])
        say(d,119,y,'둘째 중간' if k else roles['ABC'.index(clip)],color[j],32,169)
        w=score*(7 if not after else 32)
        d.rounded_rectangle((x,y-14,x+w,y+14),9,fill=color[j])
        say(d,x+w+58,y,str(score)+'점',color[j],32,109)



def trail(d,s,loc,name,start,t,col):
    from match091 import align
    coords=[loc((p[0],.012,p[2])) for p in (align(name,start,j).root for j in range(0,t+1,2))]
    if len(coords)>1:line(d,coords,col)
    for j in (30,60):
        if j>t:continue
        x,_,z,a=align(name,start,j).root
        point=loc((x,.012,z))
        ring(d,point,col,13)
        if s['view']==24:
            arrow(d,point,loc((x+.22*math.sin(a),.012,z+.22*math.cos(a))),white)
        if s['view'] in (23,24):
            tag(d,point[0]+113,point[1]+14,str(j/60)+'초',white,31,130)


def annotate(d,s,j,pt,loc):
    v=s['view'];i=s['id'];u=s['u'];t=s['t'];step=s['step']
    if not j:
        if v in (1,2,3,4,12,13,21,22,28,37,41,45,46,47,51,52):
            tag(d,178,114,'왼발',gold)
            tag(d,726,114,'오른발',cyan)
        if v in (18,36,37,38,39,41,42,43,44,48,49,50):
            txt=roles['ABC'.index(s['clip'])]
            tag(d,719,407,txt,gold)
        if v in (20,40):tag(d,713,396,'자세 예시',white,30)
        if v in (10,11):
            tag(d,218,125,'앞으로' if v==10 else '놓기',mint)
        if v in (39,41,42,43):
            tag(d,222,406,f'{(round(12*u)/30 if v in (39,41) else .4):.2f}초',mint,35)
        return
    label='발 높이' if not s['overhead'] else '위쪽 시점'
    message=labels[v-1]
    if 5<=v<=11:
        states(d,s)
        label=None
    elif v in (19,20,39,40,41,42):
        board(d,s)
        label=None
        if v==41:message=f'둘째   +{s["cursor"]-24}칸   {(s["cursor"]-24)/30:.2f}초'
    elif v in (25,26,31,33):
        cells(d,s)
        label='양발과 길'
    elif v in (34,35,38,49,50):
        bars(d,s)
        label=None
    elif v in (14,15,16,17,18,23,24,27,30,36,43,44,48):
        if v in (14,15,27,30):name='B'
        elif v in (43,44):name='B'
        else:name=s['clip']
        advance=round(u*60) if v in (15,23,27,30) else 60
        trail(d,s,loc,name,24 if v in (43,44) else 0,advance,gold if v in (36,48) else mint)
        if v in (18,27,36):tag(d,703,508,'직진' if name=='A' else ('90°/초' if name=='B' else '75°/초'),white,30)
    elif v==32:
        for k,name in enumerate(roles):
            tag(d,214+k*234,745,name,(gold,cyan,white)[k])
    elif v in (45,46,47):
        from match091 import align
        old=sample('A',0).right
        new=align(*BEST,0).right
        if v==45:
            line(d,[loc(old[:3]),loc(new[:3])],white,4)
            ring(d,loc(old[:3]),white,12)
            ring(d,loc(new[:3]),cyan,12)
        if v==47:
            x=719
            d.rounded_rectangle((610,468,827,549),16,fill=ink)
            d.rectangle((629,524,629+180*s['blend'],534),fill=mint)
            say(d,x,497,f'{round(100*s["blend"])}%',mint,30,152)
    elif v==22:
        for name,c,m in [('left',gold,3),('right',cyan,9)]:
            p=s[name][:3];vel=features('C',0)[m:m+3]
            b=loc(tuple(a+z for a,z in zip(p,vel)))
            if math.dist(pt(name),b)>20:arrow(d,pt(name),b,c)
            else:ring(d,pt(name),c,24)
    elif v==13:
        tag(d,451,495,'우회전',white)
        arrow(d,(366,495),(289,495),gold)
        arrow(d,(536,495),(613,495),cyan)
        tag(d,176,495,'왼발이면?',gold)
        tag(d,726,495,'오른발이면?',cyan)
        label=None
    if v in (1,2,3,4,12,28,51,52):
        l=s['left'][1]<.066
        r=s['right'][1]<.066
        if l and r:status='두 발'
        else:status='왼발' if l else '오른발'
        tag(d,696,496,status+'  지지',gold if l else cyan,31,290)
    frame(d,label,message,mint)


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
