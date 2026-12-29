"""Arcade decisions. Original diagrams and four in-house comparison recordings."""
from math import sin, cos, pi
from pathlib import Path
import json

from early import CaptureFrame as Frame, G, M, WHITE, Y, GRID, R, BG, clamp

TITLES = [s['title'] for s in json.loads(Path(__file__).with_name('narration.json').read_text('utf8'))['scenes']]
REFERENCE_SECONDS = {f'{i:02}': 14 if i < 40 else 10 for i in range(1,41)}
CUE_FRAMES = {}
DEMO = (20,21,24,26,27,30,31)


def audio_windows(scene):
    return ()


def box(f,x,y,w,h,c,fill=None):
    f.d.rounded_rectangle((x-w/2,y-h/2,x+w/2,y+h/2),radius=min(15,h/4),fill=fill,outline=c,width=5)


def step(f,x,y,word,c=G):
    f.dot(x,y,c,46)
    f.text(x,y,word,35 if len(word)>1 else 38,BG)


def dock(f,n,k,u):
    # Repeat the same approach with a signal before or after the turn.
    t=(k+u)/4
    cue=(n==2 or (n==15 and k>=2) or (n==38 and k==1))
    past=n==38 and k==3
    for i in range(54):
        f.dot(110+(i*537-t*644)%1710,210+i*139%490,GRID,3+i%4)
    for i in range(4):
        x=118+i*90
        f.line(x,370,x+52,370,G,4)
    if n==15:
        t=(k%2+u)/2
    if n==38:
        t=.67 if k==1 else 1 if past else u
    x=470+1000*t
    y=457 if cue else 457+194*clamp((t-.39)*3.6)
    if cue:x=min(1210,x)
    for side in (-1,1):
        cy=457+side*109
        f.d.polygon([(1130,cy),(1210,cy-40),(1490,cy-40),(1550,cy),(1490,cy+40),(1210,cy+40)],outline=Y,width=7)
        for i in range(4):f.line(1270+i*50,cy-20,1270+i*50,cy+20,GRID,9)
    box(f,1480,457,98,235,Y,BG)
    if cue or past:
        f.text(1310,237,'여기에 도킹',50,G)
        f.arrow(952,457,1265,457,G)
        box(f,1294,457,205,100,G)
    f.d.polygon([(x-45,y-52),(x+65,y),(x-45,y+52),(x-17,y)],fill=G)
    if not cue and t>.49:f.line(650,457,x-60,y,M,4)
    if n==14:
        for i in range(4):f.dot(600+(215*i-t*1020)%550,425,R,10)
    f.note({1:'비켜 갈까요?   그대로 다가갈까요?',2:'손이 움직이기 전, 어디로 갈지 보여 주세요',14:'메이저 해벅  ·  비행 구간',15:'접근하기 전 도킹 표시를 더해 보면?',38:'도킹 표시가 나타나는 시점을 바꿔 봅니다'}[n])


def ranges(f,n,k,u):
    approach=clamp(k-1+1.45*u) if n==4 else clamp(k-2+1.35*u) if n==3 else 1
    gap=495-121*approach
    x=565 if n!=5 else 565-237*clamp(k+u)
    y=693
    f.line(116,776,1801,776,GRID)
    f.text(1460,260,'전차까지 가는 길',47,Y)
    f.arrow(1210,698,1720,345,M)
    for row in range(4):f.dot(1180+row*170,455,R,13,True)
    if n==5:
        f.arrow(520,690,395,690,G)
        f.dot(331,517,Y,22)
        f.line(565,386,565,705,GRID,5)
        f.dot(565,386+319*clamp(k-1+u),R,13)
        if k>=1:
            f.dot(331,517,R,65,True)
            f.text(175,518,'지뢰',46,R)
            f.arrow(338,378,645,378,G)
    else:
        f.arrow(x-74,y,x-74,y-374,G,10)
        if k>=2 or n==3:
            f.arrow(639,y-gap,639,y-gap+374,R,10)
        if approach==1:
            f.line(483,y-gap,516,y-gap,G,7)
            if k>=2 or n==3:f.line(614,y,647,y,R,7)
        if n==4:
            f.text(975,496,'같은 사거리',46,Y)
    step(f,x,y,'나')
    step(f,565,y-gap,'적',R)
    f.note(['서로를 향해 다가가요','내가 쏠 수 있는 순간, 상대도 쏠 수 있어요','날아오는 총알과 다음 발판을 같이 봅니다'][n-3])


def gray(f,n,k,u):
    for index in range(2):
        x=532+842*index
        f.text(x,250,['한 가지 회색','밝기를 나눠서'][index],49,M if not index else G)
        for j,v in enumerate([46,65,92,142,254,182,103,66,37,48]):
            if not index or (n==6 and (k<3 or j!=4)) or (n==7 and k==0 and j>5):v=121
            f.d.rectangle((x-230+j*46,332,x-184+j*46,637),fill=(v,v,v))
        if index and (n==7 or k==3):f.arrow(x-20,734,x-20,646,Y)
    f.note('가느다란 밝은 띠 옆의 어두운 면을 보세요')


def roster(f,n,k,u):
    pos=(k+u)*1.6 if n==8 else (5.5 if k<2 else 5.5-4.5*clamp(u*2) if k==2 else 1+u)
    f.text(960,227,'다음에 나올 적을 고르는 순서표  ·  예시',44,M)
    for i in range(7):
        x=268+i*230
        c=G if i<3 else R if i>4 else Y
        box(f,x,460,182,187,GRID)
        for j in range(1+i//2):f.dot(x-16*(i//2)+j*32,470,c,13)
        f.text(x,311,str(i+1),37,c)
    f.arrow(268+230*int(pos),655,268+230*int(pos),568,WHITE)
    if n==9 and k:
        f.text(960,718,'레이더 파괴   →   앞쪽으로 이동',46,G)
    f.note('레이더를 부수면 다음 상대도 달라져요' if n==9 else '어려운 상대가 차례로 나옵니다')

def partner(f,n,k,u):
    t=(k+u)/4
    if n==10:t=(.02,.18,.33,.58)[k]+(.16,.15,.25,.42)[k]*u
    friend=1255
    target=957
    player=957
    rise=0
    if n==10:
        rise=208*sin(pi*clamp(4*t))
        friend=765+490*clamp(t*4)
        target=520+437*clamp((t-.25)*4)
    if n==11:
        player=friend
        rise=205*sin(pi*clamp((t-.48)*2.1))
        friend-=195*clamp((t-.47)*2)
    if n in (12,13):
        player=341+465*clamp((t-.3)*1.6)
        friend=1594-526*clamp((t-.3)*1.6)
        f.text(960,226,'먼저 찬 사람의 점수' if n==12 else '옆에서 오는 불덩이를 보세요',44,Y)
    f.line(167,729,1753,729,GRID,10)
    for i in range(11):
        x=207+i*150
        lift=38*sin(pi*clamp((t-.43)*6)) if abs(x-player)<71 and n in (10,11) else 0
        box(f,x,505-lift,142,46,M,GRID)
    step(f,friend,432+249*(1-clamp(t*4)) - rise if n==10 else 432-rise,'친구',Y)
    if n<12:
        step(f,player,679-104*sin(pi*clamp((t-.33)*3)),'나')
        if k<2:f.arrow(player,604,player,537,G)
    else:step(f,player,432,'나')
    flipped=n>=11 or t>.53
    f.dot(target,437,R,38)
    sign=-1 if flipped else 1
    for dx in (-24,24):f.line(target,437,target+dx,437+sign*41,R,13)
    f.text(target,437,'적',32,BG)
    if n==13:
        x=1710-1510*t
        for i in range(5):f.dot(x+35*i,310+42*sin(t*10),G,30-i*6)
    f.note(['아래에서 쳐서 위에 있는 적을 뒤집어요','친구 발밑을 치면 어떻게 되죠?','함께 뒤집고, 서로 먼저 차려고 해요','둘 다 같은 곳에 시선을 두고 있어요'][n-10])


def oxygen(f,k,u):
    t=(k+u)/4
    f.text(264,280,'남은 산소',48,M)
    f.line(481,280,1680,280,GRID,34)
    f.line(481,280,481+1199*(1-t),280,R if k>=2 else G,34)
    f.text(290,518,'입구',42,Y)
    f.text(1640,518,'목적지',42,Y)
    f.line(290,650,1640,650,GRID,9)
    f.dot(290+1350*sin(t*pi*.78),650,G,35)
    f.note('목적지까지 갈 시간   +   입구로 돌아올 시간')


def controls(f,n,k,u):
    if n==17 and k<2:
        box(f,965,474,635,354,G)
        for i in range(6):
            x=657+(i*95+u*340*(-1 if k==0 else 1))%613
            f.line(x,313,x,636,GRID,23)
        f.arrow(966,233,440 if not k else 1486,233,G)
        f.note('손바닥으로 좌우로 굴리는 롤러')
        return
    for i,x in enumerate((547,1373)):
        c=(G,Y)[i]
        f.text(x,268,['왼손  ·  이동','오른손  ·  공격'][i],53,c)
        hold=1 if n==19 and k>=3 else 1-clamp(4*u) if n==19 and k==1 else 0 if n==19 and k==2 else clamp((k+u-(0 if n==19 else i))*2)
        f.dot(x,658,GRID,82)
        tip=x+hold*135
        f.line(x,658,tip,403,c,20)
        f.dot(tip,403,c,54)
        f.text(x,690,'기준',30,WHITE)
        if hold:f.arrow(x-120,406,x-25,406,c)
    if n==19:f.note('일찍 놓으면 동작이 멎어요' if k<3 else '기술이 나올 때까지 그대로')
    else:f.note('양쪽 방향을 조합해서 기술을 고릅니다')


def buttons(f,n,k,u):
    pad=n==23 or k<2
    x,y=507,488
    if pad:
        for dx,dy,label in [(-1,0,'왼쪽'),(1,0,'오른쪽'),(0,-1,'위'),(0,1,'아래')]:
            c=G if dx==1 or (n==23 and dx==-1) else GRID
            box(f,x+dx*167,y+dy*142,158,126,c,c)
            f.text(x+dx*167,y+dy*142,label,34,BG if c==G else M)
    else:
        f.text(x,y,'이동 버튼은 오른손에',41,M)
        f.arrow(754,487,1025,487,Y)
    for i,label in enumerate(('왼쪽','오른쪽') if not pad else ('','점프' if n==23 else '')):
        f.dot(1223+248*i,522-86*i,Y if label else GRID,97)
        if label:f.text(1223+248*i,522-86*i,label,38,BG)
        if n==22 and i==1 and k==3 and u*4%1<.55:f.dot(1471,436,G,121,True)
    f.text(957,222,['어디부터 누를까요?','버튼 두 개로 이동','이동과 점프를 양손으로'][2 if n==23 else int(not pad)],43,WHITE)
    f.note('왼손은 방향, 오른손은 점프' if n==23 else '오른쪽으로 달리려면 오른쪽 버튼을 계속 눌러요' if k>=2 else '지금 손이 먼저 가는 곳은 어디예요?')


def layers(f,k,u):
    t=(k+u)/4
    for j,(d,c,title) in enumerate(((445,G,'멀리'),(1720,Y,'가까이'))):
        y=379+j*264
        f.text(203,y,title,42,c)
        f.line(351,y+40,1744,y+40,GRID,6)
        for i in range(8):
            x=1470+i*354-d*t
            if 405<=x<=1684:f.d.polygon([(x-68,y+35),(x,y-96),(x+68,y+35)],fill=c if i==0 else GRID)
    f.note('같은 시간에 가까운 물체가 더 멀리 움직여요')

def experiment(f,n,k,t,u,grab):
    # Show unaltered takes before selecting representative instants.
    if n==27:
        for i,frame in enumerate([40,43,46,50,79]):
            x=114+344*i
            f.pic(x,334,322,322,grab('blast',frame/60),(608,140,1408,940))
            active=i==[0,1,3,4][k]
            box(f,x+161,495,328,328,Y if active else GRID)
            f.text(x+161,270,['번쩍임','갈라짐','불씨','불꽃','연기'][i],40,Y if active else WHITE)
        f.note('유니티 실험에서 고른 다섯 순간')
        return
    key='marks' if n in (20,21) else 'jump' if n==24 else 'blast' if n==26 else 'corner'
    base=0
    if n==20:
        base=8 if k==3 else 0
        frame=min(t,239) if k==0 else 37+round(52*u) if k==1 else 58 if k==2 else round(26+34*clamp(u*1.4))
    elif n==21:
        base=8
        frame=round(44+36*u) if k==0 else 60
    elif n==24:
        base=4 if k<2 else 0
        frame=round(239*clamp((k%2+u)*.54))
    elif n==26:
        frame=0 if k<=1 else round(119*u) if k==2 else 46
    elif n==30:
        frame=min(67,t//5) if k<2 else round(67+21*u) if k==2 else 88
    else:
        frame=round((88+70*u,158+68*u,88+92*u,180+58*clamp(u*1.34))[k])
    f.pic(90,163,1248,702,grab(key,base+frame/60),(0,0,1920,1080))
    a,b={
        20:('닿는 순간','눈의 변화' if k<3 else '타격 표시 추가'),
        21:('타격 확인','반 점 또는 한 점' if k else '빛이 보일 때'),
        24:('위쪽 궤적','붉은 빛 통과' if k<2 else '발판에 못 미침'),
        26:('한 발 쏘기','무슨 색이 남죠?'),
        30:('같은 커브','언제 가속할까요?'),
        31:('왼쪽' if k<2 else '오른쪽','벽 쪽으로 가속' if k<2 else '출구로 가속'),
    }[n]
    f.text(1580,330,a,45,G)
    f.text(1580,445,b,40,Y)
    if n==21 and k>0:
        points=1 if k==1 or k==2 and u<.24 else 2 if k==2 and u<.57 else 4
        for i in range(4):f.dot(1469+73*i,580,G,27,ring=i>=points)
        f.text(1580,669,{1:'반 점',2:'한 점',4:'두 점을 먼저 채우면 승리'}[points],34,M)
    else:
        f.arrow(1634,627,1388,627,M)
        if n==31:
            if k<2:
                f.arrow(449,203,396,262,Y)
                if frame>=156:f.dot(354,308,R,76,True)
            else:
                f.arrow(1175,227,1109,322,Y)
                if frame>=138:f.arrow(1044,410,1243,410,G,6)
        if n==24 and k>=2 and frame>=138:f.dot(966,433,Y,65,True)


def response(f,n,k,u):
    t=(k+u)*2%1
    if n==28:
        for j in (-1,1):
            x=960+230*j
            box(f,x,585,132,219,G)
            y=425+63*max(0,1-t*2.4)
            box(f,x,y,67,173,Y,BG)
            f.dot(x,347-175*t,Y,15)
            f.arrow(x+122*j,351,x+122*j,471,R)
        f.note('발사 직후 포가 잠깐 뒤로 밀려요')
    else:
        t=(k%2+u)/2
        for i in range(2):
            y=344+i*292
            f.text(282,y,['바로 표시','조금 늦게'][i],45,(G,Y)[i])
            f.line(517,y,1718,y,GRID,6)
            f.dot(561,y,G if t>.12 else GRID,40)
            f.dot(561+1100*clamp(2.1*(t-.12-i*.24)),y,(G,Y)[i],24)
        f.note('원리를 보여 주려고 아래쪽에만 지연을 더했어요')


def costs(f,n,k,u):
    if n==32:
        lost=k>=2
        for j,name in enumerate(['속도','무기']):
            y=357+j*245
            f.text(368,y,name,49,M)
            count=1 if lost else 3+j
            for i in range(4):
                c=(G,Y)[j] if i<count else GRID
                box(f,701+244*i,y,208,116,c,c)
        f.note('기본 상태에서 재도전' if lost else '모아 둔 강화')
    else:
        f.text(960,253,'같은 동전 한 개',45,Y)
        for j,name in enumerate(['짧은 한 판','긴 한 판']):
            y=417+195*j
            f.text(348,y,name,46,M)
            x=584+490+j*466
            f.line(584,y,x,y,G,34)
            f.text(x+147,y,'다음 손님',39,Y)
        f.note('한 사람이 오래 플레이할수록 다음 차례가 늦게 와요')


def steps(f,k,u):
    t=clamp((k%2+u)/1.74)
    for j,steps in enumerate([40,5]):
        def pos(t):
            return 440+1160*t,453+294*j-169*min(1,t*2,(1-t)*2)
        for i in range(steps+1):
            x,y=pos(i/steps)
            f.dot(x,y,GRID,12)
        x,y=pos(int(t*steps)/steps)
        f.dot(x,y,(G,Y)[j],27)
        f.text(241,387+j*295,['촘촘하게','듬성듬성'][j],41,(G,Y)[j])
    f.note('이동 거리는 같고, 위치를 보여 주는 횟수가 달라요')


def dive(f,n,k,u):
    t=clamp(u) if n==36 and k==3 else 0 if n==36 else 1-clamp(k+u-2)
    x=1480 if n==36 or k<2 else 1480-410*clamp(k+u-2)
    y=662-364*t
    f.line(146,729,1776,729,M,12)
    step(f,284,662,'나')
    step(f,x,y,'적',R)
    f.line(373,662,x-64,662,GRID,6)
    shot=clamp(u*1.3)
    reach=1635 if n==37 and k<2 else x-50
    f.arrow(374,662,400+(reach-400)*shot,662,Y)
    if shot==1 and y==662:f.dot(x,662,Y,65,True)
    if n==37:
        f.arrow(1410,342,1049,600,R)
        if k<2:f.text(892,407,'사정거리 위쪽',44,M)
    f.note('날기 전 같은 높이에 있어요' if n==36 and k<3 else '가로로 쏘는 무기와 상대의 높이를 비교하세요')


def decide(f,n,k,u):
    for i,(a,b) in enumerate([('선택 전','갈 곳을 보여 주기'),('입력','손이 움직이는 순간'),('선택 후','바로 반응하기')]):
        x=421+540*i
        on=(n==40 or i==[1,1,0,2][k])
        c=(G,Y,R)[i] if on else M
        f.text(x,333,a,50,c)
        f.arrow(x,424,x,544,c,9)
        f.text(x,660,b,43,c)
    f.note('다음 행동을 고를 단서는 언제 보이나요?')


def render(scene,progress,grab):
    n=int(scene)
    span=round(REFERENCE_SECONDS[scene]*60)
    count=2 if n==40 else 4
    starts=CUE_FRAMES.get(scene) or [round(i*span/count) for i in range(count)]
    t=round(progress*span)
    k=sum(t>=a for a in starts[1:])
    u=clamp((t-starts[k])/max(1,(starts+[span])[k+1]-starts[k]))
    tag='얌얌코딩  ·  유니티 실험' if n in DEMO else '원리 도식'
    f=Frame(TITLES[n-1], '정리' if n==40 else tag)
    if n in DEMO:experiment(f,n,k,t,u,grab)
    elif n in (1,2,14,15,38):dock(f,n,k,u)
    elif n<=5:ranges(f,n,k,u)
    elif n<=7:gray(f,n,k,u)
    elif n<=9:roster(f,n,k,u)
    elif n<=13:partner(f,n,k,u)
    elif n==16:oxygen(f,k,u)
    elif n<=19:controls(f,n,k,u)
    elif n<=23:buttons(f,n,k,u)
    elif n==25:layers(f,k,u)
    elif n<=29:response(f,n,k,u)
    elif n<=33:costs(f,n,k,u)
    elif n<=35:steps(f,k,u)
    elif n<=37:dive(f,n,k,u)
    else:decide(f,n,k,u)
    return f.im
