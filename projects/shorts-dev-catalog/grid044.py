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

import score044
coral='#ff765d'
def arrow(d,x,y,xx,yy,color):
    dx,dy=xx-x,yy-y
    mag=math.hypot(dx,dy)
    if mag<9:return
    a,b=dx/mag,dy/mag
    d.line((x,y,xx,yy),fill=color,width=7)
    d.polygon([(xx+a*5,yy+b*5),(xx-12*a+12*b,yy-12*b-12*a),(xx-12*a-12*b,yy-12*b+12*a)],fill=color)

# Use the same projected car positions at each racing cue.
def chip(d,x,y,s,n=34,col=white):
    w=math.ceil(face(n).getlength(s)/2)+26
    assert x-w>0 and x+w<902
    d.rounded_rectangle((x-w,y-35,x+w,y+35),radius=25,fill=ink)
    say(d,x,y,s,col,n)
def grid(c,v,engine):
    i=c['id']
    _,local,index=c['views'][v]
    assert v==local
    folder=engine['folder']
    r=trace(folder)[index]
    assert int(r['id'])==i
    im=plate(folder,index).copy()
    d=ImageDraw.Draw(im)
    x,y,bx,by=[round(float(r[k])*902/1080)for k in ('ax','ay','bx','by')]
    tick=int(r['tick'])
    n=score044.span(i)[1]
    u=tick/max(1,n)
    f=u*u*(3-2*u)
    def strip(x,y,s,col=white,n=37):
        chip(d,x,y,s,n,col)
    def point(x,y,r,col):
        d.ellipse((x-r,y-r,x+r,y+r),outline=col,width=6)
    if i<=8:
        if i<=3:
            strip(451,86,'트랙매니아   2 대 2',mint)
            strip(257,710,'우리 팀',cyan)
            strip(645,710,'상대 팀',gold)
            strip(451,818,'네 명이 함께 출발',white)
        else:
            strip(451,76,'가상 실험   ·   응답 시간' if i<8 else '다른 예   ·   행동 점수',mint)
            if i<8:
                strip(292,562,{4:'네 번째 차는?',5:'80 ms 이하만 통과',6:'190 ms   >   80 ms',7:'가까운 서버로 바꾸면?'}[i],coral if i==6 else white,34)
                if i in (4,5,6):
                    point(bx,by+18,86,coral)
                    if i!=6:arrow(d,560,611,bx-99,by+22,gold)
                strip(451,831,{4:'출발선에 선 차는 세 대',5:'서버에 다녀오는 시간',6:'빨간 차는 대기',7:'응답 시간을 줄일 수 있어요'}[i],gold)
            else:
                strip(355,593,'중도 이탈이 잦다면?',gold)
                strip(451,816,'비슷한 기록끼리 따로 연결',white)
    elif i<=13:
        strip(451,80,'가상 실험   ·   모두 80 ms 이하',mint,34)
        for k,name in enumerate(('1500','1520','1540','빈자리')):
            strip(167+189*k,235,name,white if k<3 else gold,33)
        strip(327,587,'허용   1500 ~ 1550',white,38)
        if i>=11:
            strip(456,724,'1600점',orange)
            arrow(d,568,711,bx-63,by+38,orange)
            strip(451,824,{11:'처음 온 차와 100점 차이',12:'상한보다 50점 높아요',13:'점수 차가 왜 중요할까요?'}[i],gold,36)
        else:strip(451,792,'세 자리는 이미 찼어요' if i==9 else '1550점 통과   ·   1551점 대기',gold)
    elif i<=19:
        strip(451,77,'엘로 예시   ·   한 판에 기대하는 점수',mint,33)
        strip(264,176,'기대 득점',white,32)
        strip(472,737,'상대가 나보다 높은 점수',white,32)
        if i in (15,16):
            if i==16:
                strip(598,192,'승리  1     무승부  ½',gold,32)
            strip(451,820,'승리와 무승부를 함께 반영해요',gold,34)
        else:
            gap=0 if i==17 else 100*f if i==18 else 100+300*f
            strip(451,819,f'{round(gap)}점 차이     평균 {1/(1+10**(round(gap)/400)):.2f}점',gold,40)
            point(bx,by+16,74,gold)
            if i>=18:
                if gap>=70:d.line((195,316,195,606),fill=mint,width=5)
                strip(547,241,'같으면 0.50점',white,34)
        for xq,q in [(195,'0'),(323,'100'),(707,'400')]:
            d.rounded_rectangle((xq-40,638,xq+40,678),fill=ink,radius=9)
            say(d,xq,658,q,white,29)
    elif i<=26:
        strip(451,67,'내가 더 유리한 경기' if i==20 else '예상 0.75점   ·   계수 20',mint)
        strip(545,159,'출발점',white,31)
        for j,(word,txt,col) in enumerate([('승리','+5',mint),('무승부','-5',gold),('패배','-15',coral)]):
            yj=273+j*178
            show=i>=[23,24,25][j]
            strip(176 if j<2 else 727,yj,word,col if show else white,34)
            if show:strip(801 if j<2 else 195,yj if j<2 else 730,txt,col,34)
        strip(451,807,{20:'이길 거라고 예상했는데 지면?',21:'승리 1점   ·   무승부 0.5점',22:'1 - 0.75 = 0.25',23:'0.25 × 20 = +5',24:'(0.5 - 0.75) × 20 = -5',25:'(0 - 0.75) × 20 = -15',26:'뜻밖의 패배가 가장 큰 변화'}[i],gold,37)
    elif i<=34:
        strip(451,72,{28:'초기 리그 오브 레전드',29:'레인보우 식스 시즈'}.get(i,'같은 실력으로 추정한 두 사람'),mint,36)
        strip(451,191,'기록이 적은 사람',gold)
        strip(451,455,'기록이 많은 사람',cyan)
        if i>=33:
            for xx,yy,col in [(x,321,gold),(bx,546,cyan)]:
                if abs(xx-451)>33:arrow(d,451,yy+96,xx,yy+96,col)
        strip(451,815,{28:'엘로를 쓴 게임도 있어요',29:'무엇을 하나 더 볼까요?',30:'띠가 넓으면 추정이 불확실해요',31:'첫 경기라면 어느 쪽일까요?',32:'아직 실력을 가늠하기 어려워요',33:'같은 승리   ·   위가 더 멀리',34:'패배한 경우   ·   아래는 조금만'}[i],white,35)
    elif i<=39:
        strip(451,80,'가상의 팀 우선 매칭' if i==39 else '두 사람이 함께 신청' if i==35 else '에이펙스 레전드   ·   랭크 예시',mint,35)
        if i in (36,37):
            strip(170,586,'1500',cyan)
            strip(354,586,'1600',gold)
            if i==37:
                strip(644,404,'높은 쪽이 기준',gold,35)
                arrow(d,500,391,bx+57,by-60,gold)
        if i in (38,39):
            strip(268,170 if i==39 else 570,'친구 두 명',cyan)
            if i==39:strip(647,170,'다른 두 명',orange)
        strip(451,824,{35:'둘 중 누구의 점수를 쓸까요?',36:'두 사람의 랭크 점수를 비교',37:'이 파티의 기준은 1600',38:'미리 맞춘 호흡도 이점',39:'두 명씩 온 팀끼리 연결'}[i],gold,35)
    else:
        strip(451,72,'같은 참가자   ·   50점 차이 유지',white,34)
        strip(451,444,'10초에 100점까지 허용' if i>=42 else '같은 조건으로 한 번 더',mint,35)
        if i==46:
            for yy in [288,593]:
                strip(321,yy+86,'세 명뿐이면',gold,30)
                point(735,yy,68,coral)
            strip(451,837,'범위를 넓혀도 한 자리가 비어요',gold,34)
        else:
            top= ('1600점은 대기' if i<41 else '25초   ·   1550점 합류')
            low= ('1600점은 아직 대기' if i<43 else '10초   ·   1600점 합류')
            strip(360,372,top,white,32);strip(360,689,low,orange,32)
            if i<42:point(735,692,69,orange)
            if i==42:arrow(d,586,698,660,602,orange)
            strip(451,819,{40:'다시 1500점인 내 차에서 시작',41:'50점 이내의 차를 기다려요',42:'조건을 넓힌 순간',43:'이번에는 주황색 차도 통과',44:'25초 - 10초 = 15초 단축',45:'최대 점수 차   50점 → 100점'}[i],gold,36)
    return im
