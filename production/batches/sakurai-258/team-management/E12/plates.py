"""TM12. Follow a suspicion through a real match, a controlled comparison and a new test."""
from math import cos, sin, radians

from early import BG, G, GRID, M, R, WHITE, Y, Frame

REFERENCE_SECONDS = {f'{i:02d}': s for i,s in enumerate(
    [21,23,23,24,24,23,25,24,21,23,24,24,26,10],1)}
CUE_FRAMES = {}
FULL=(0,0,1920,1080)
GATE=(423,120,1479,1056)
PILLAR=(418,90,1474,1026)
DUEL=(80,308,1840,750)


def audio_windows(scene):
    return ()


def cue(s,n):
    starts=CUE_FRAMES.get(s,())
    if len(starts)>=n:
        return starts[n-1]/60
    return REFERENCE_SECONDS[s]*(n-1)/(2 if s=='14' else 5)


def label(f,x,y,text,c=G,size=42):
    f.text(x,y,text,size,c,'l')


def ring(f,x,y,r,c=Y):
    f.dot(x,y,BG,r+5,True)
    f.dot(x,y,c,r,True)


def entrance(t,grab):
    f=Frame('이 롤러, 바로 약하게 만들까요?','스플래툰 3  ·  새먼 런')
    if t<3.25+2.15/.35:
        normal=t<3.25
        stamp=26.95+t if normal else 27.65+.35*(t-3.25)
        f.pic(86,178,1216,684,grab('roller',stamp),FULL)
        label(f,1360,290,'기본 속도' if normal else '0.35배속',M)
        label(f,1360,458,'좁은 길목')
        f.arrow(1383,530,1383,609)
        label(f,1360,692,'연어가 몰립니다',Y)
        if not normal and 28.05<stamp<29.6:
            ring(f,694,585,175)
    else:
        for i,(stamp,word) in enumerate(((28.15,'통로에 진입'),(28.55,'첫 접촉 뒤'),(29,'다음 연어도 같은 길'))):
            x=88+590*i
            f.pic(x,191,558,494,grab('roller',stamp),GATE)
            f.text(x+279,732,word,39,(WHITE,Y,G)[i])
        f.note('이 한 장면으로 충분할까요?')
    return f


def practice(t,grab):
    f=Frame('누가 이 장면을 가장 오래 볼까요?','숙련에 따라 바뀌는 질문  ·  예시')
    f.pic(101,194,702,622,grab('roller',28.15 if t<cue('02',2) else 28.55 if t<cue('02',3) else 29),GATE)
    for i,(k,v) in enumerate([('첫판','무엇을 해야 할까?'),('반복','어떻게 다시 성공할까?'),('숙련','상대가 다음에 낼 수는?')]):
        if t>=cue('02',i+1):
            y=273+i*147
            label(f,936,y,k,G)
            label(f,1176,y,v,WHITE)
            f.line(936,y+64,1800,y+64)
    if t>=cue('02',5):
        label(f,936,765,'출시 전에는 누가 할까요?',Y,48)
    return f


def routes(t,grab):
    f=Frame('무기와 길목, 어느 쪽의 영향일까요?','다음 실험 제안  ·  가상 배치')
    f.pic(104,215,625,554,grab('roller',28.15),GATE)
    f.text(417,824,'실황에서 발견한 좁은 길',39,M)
    for k,x in enumerate((1030,1567)):
        if k and t<cue('03',3):
            continue
        f.text(x,230,'옆길 추가' if k else '한 길',41,Y if k else G)
        f.line(x,330,x,684,GRID,110)
        if k:
            for p in [(x,384,x+180,384),(x+180,384,x+180,678),(x+180,678,x,678)]:
                f.line(*p,GRID,82)
            f.arrow(x+180,416,x+180,655,Y,11)
        for y in (335,424,513):
            f.dot(x,y,R,22)
        f.arrow(x,540,x,584,R,9)
        f.line(x-87,604,x+87,604,G,29)
        f.text(x,723,'같은 롤러',38,G)
    if t>=cue('03',4):
        f.text(1348,823,'바꿀 조건 하나  ·  옆길 유무',41,Y)
    return f


def director(t,grab):
    f=Frame('한 사람이 조정까지 맡는다면','대난투  ·  초기 두 작품의 개발 회고')
    f.text(421,257,'디렉터와 팀원',45,G)
    f.dot(255,430,G,51)
    f.dot(580,430,Y,51)
    f.line(330,430,503,430,M,5)
    f.text(416,540,'직접 대전',42)
    if t>=cue('04',2):
        f.arrow(706,435,889,435)
        for i,(word,point) in enumerate([('공격력','얼마나 세게?'),('기동성','얼마나 빨리?'),('개성','왜 이 캐릭터인가?')]):
            if t>=cue('04',i+2):
                y=263+i*164
                label(f,980,y,word,G if i<2 else Y,44)
                label(f,1323,y,point,WHITE,45)
                f.line(980,y+66,1796,y+66)
    if t>=cue('04',5):
        f.note('일정 관리와 조율을 병행하며 몇 판이나 더 해 볼 수 있을까요?')
    return f


def four(t,grab):
    f=Frame('네 명이면 한 경기가 됩니다','대난투 스매시브라더스 X')
    label(f,123,262,'커비의 에어라이드까지',M)
    label(f,123,380,'디렉터가 조율',WHITE,49)
    if t>=cue('05',2):
        f.arrow(150,463,150,530)
        label(f,123,611,'대난투 X  ·  전담 테스터 합류',G,46)
        for i,(x,y) in enumerate([(1180,332),(1620,332),(1180,617),(1620,617)]):
            f.dot(x,y,G if i in (0,3) else Y,70)
            f.text(x,y,str(i+1),49,BG)
            if t>=cue('05',3):
                f.arrow(x+(90 if x==1180 else -90),y,1400,474,M,5)
        f.d.rectangle((1288,427,1512,521),fill=BG)
        f.text(1400,474,'한 경기',48)
    if t>=cue('05',5):
        f.note('당시에는 출시 후 대전 기록 수집과 조정도 어려웠습니다')
    return f


def results(t,grab):
    f=Frame('대회에 안 보이면 약한 캐릭터일까요?','슈퍼 스매시브라더스 얼티밋')
    for i,(name,q) in enumerate([('전담 테스터','조건을 바꾸면?'),('온라인 대전','다른 상대와는?'),('대회 결과','숙련자가 고른다면?')]):
        x=350+i*610
        if t>=cue('06',1 if not i else 2):
            f.text(x,276,name,47,G)
            f.arrow(x,343,x,425,M)
            f.text(x,512,q,46)
    if t>=cue('06',3):
        f.line(117,617,1810,617)
        f.text(957,734,'가상의 질문  ·  한 대회에서 선택되지 않았다면?',49,Y)
    return f


def sweep(f,x,more,u):
    # Both sides keep exactly the same sector and radius.
    y=577
    r=302
    angle=radians(45)
    f.d.pieslice((x-r,y-r,x+r,y+r),225,315,fill=GRID,outline=M,width=4)
    f.dot(x,y,G,30)
    f.dot(x,round(y-235-131*u),R,26)
    if u>.12:
        f.arrow(x+50,y-225,x+50,round(y-225-130*u),M,6)
    if more:
        for sign in (-1,1):
            dx,dy=sign*110,-180
            f.dot(x+dx,y+dy,R,26)
            if u>.85:
                f.dot(x+dx,y+dy,Y,47,True)
    a=angle*(2*u-1)
    f.line(x,y,x+sin(a)*r,y-cos(a)*r,Y,11)


def match(t,grab):
    f=Frame('공격의 넓이는 같아도','위치와 인원만 바꾼 가상 상황')
    for j,x in enumerate((469,1445)):
        start=cue('07',3 if j else 1)
        if t<start:
            continue
        sweep(f,x,bool(j),min(1,(t-start)/3.2))
        f.text(x,700,'네 명의 난투  ·  둘은 범위 안' if j else '일대일  ·  상대가 이탈',43,G if j else WHITE)
    f.line(954,227,954,740)
    f.text(960,827,'민트는 공격자, 빨강은 상대입니다',39,M)
    return f


def compare(s,t,grab):
    i=int(s)-8
    titles=('두 배의 사거리, 누가 먼저 붙을까?','사거리만 같게 하면?','회복 시간까지 같게 하면?')
    f=Frame(titles[i],f'Unity 시연  ·  {i+1} / 3')
    left='민트   2.4  ·  회복 1.8초'
    right=('노랑   4.8  ·  회복 4.0초','노랑   2.4  ·  회복 4.0초','노랑   2.4  ·  회복 1.8초')[i]
    split=i==1 and t>=cue(s,4)
    f.text(514,214,'첫판  ·  노랑만 보기' if split else left,44,Y if split else G)
    f.text(1406,214,'둘째 판  ·  노랑만 보기' if split else right,44,Y)
    rate='기본 속도'
    if i==0:
        if t<6.7:
            stamp=t
        elif t<13.7:
            stamp=1.15+(t-6.7)*.5
            rate='0.5배속'
        else:
            stamp=4.5 if t<cue(s,5) else 2
            rate='정지 화면'
        note='첫 탄 피하기  →  다시 쏠 수 있을 때까지' if t<6.7 else '노란 쪽은 다음 공격까지 더 오래 기다립니다'
    elif i==1:
        if t<6.75:
            stamp=8+t
        else:
            stamp=12.5
            rate='정지 화면'
        note='사거리만 줄였습니다. 어느 쪽이 먼저 붙을까요?' if t<4.4 else '첫 탄을 피하면 이번에도 노란 쪽부터 접근 성공'
        if t>=cue(s,4):
            note='두 판 모두 첫 탄을 피했습니다'
        if t>=cue(s,5):
            note='다음 시험 제안  ·  피하지 않아도 결과가 같을까요?'
    else:
        if t<6.7:
            stamp=16+t
        elif t<14.5:
            stamp=18+(t-6.7)*.5
            rate='0.5배속'
        else:
            stamp=20 if t<cue(s,4) else 22
            rate='정지 화면'
        note='진입이 지연되는 순간을 비교해 보세요' if t<6.7 else '똑같이 멈칫한 뒤, 같은 때에 붙습니다'
        if t>=cue(s,4):
            note='둘 중 어떤 무기를 고를 이유가 남았을까요?'
    if split:
        for x,point,title in ((108,4.5,'첫판  ·  사거리 4.8'),(1016,12.5,'둘째 판  ·  사거리 2.4')):
            f.pic(x,276,799,405,grab('duel',point),(960,308,1840,750))
            f.text(x+400,727,title+'   ·   4.38초에 접근',38,Y)
    else:
        f.pic(86,277,1748,439,grab('duel',stamp),DUEL)
        # Each trial starts eight seconds after the previous one. Measure on
        # the Unity clock, including when the replay is slowed or paused.
        tick=round((stamp-8*i)*60)
        if tick>=348:
            reached='동시 도착' if i==2 else '노랑 쪽 상대가 1.42초 먼저 도착'
            f.text(960,757,rate+'   ·   '+reached,39,G if i==2 else Y)
        elif i!=2 and tick>=263:
            f.text(960,757,rate+'   ·   노랑 쪽 상대가 붙었습니다',39,Y)
        else:
            f.text(960,757,rate,34,M)
    f.note(note)
    return f


def pillar(t,grab):
    f=Frame('같은 팀이 필요로 하는 다른 역할','스플래툰 3  ·  새먼 런')
    start=min(cue('11',2),max(0,REFERENCE_SECONDS['11']-9))
    if t<start:
        f.pic(86,176,1216,684,grab('dual',12.45),FULL)
        label(f,1371,303,'두 번째 웨이브',M)
        label(f,1371,482,'스퍼터리',G,49)
        label(f,1371,659,'기둥을 보세요',Y)
    elif t<start+8.5:
        stamp=10.6+t-start
        f.pic(86,176,1216,684,grab('dual',stamp),FULL)
        for i,(kw,begin) in enumerate((('잉크로 칠하기',11.5),('벽을 타고 이동',13),('꼭대기에서 사격',14.9))):
            label(f,1355,324+148*i,kw,G if stamp>=begin else M,41)
    else:
        for x,media,stamp,crop,title in [(96,'roller',28.15,GATE,'길목  ·  몰려오는 적을 막기'),(1014,'dual',15.6,PILLAR,'기둥  ·  적에게 직접 가기')]:
            f.pic(x,192,807,542,grab(media,stamp),(crop[0],201,crop[2],910))
            f.text(x+404,818,title,42,Y if x==96 else G)
    return f


def cost(t,grab):
    f=Frame('같은 롤러의 잉크 소비량','새먼 런  ·  Ver. 4.0.0 변경 기록')
    f.text(130,217,'동작 참고  ·  0.25배속',37,M,'l')
    f.text(884,217,'변경 전 사용량을 각각 100으로 보면',39,M,'l')
    for j,(stamp,title,keep,delta) in enumerate([(14.6,'가로·세로 휘두르기',.75,'약 25% 감소'),(10.2,'칠하며 전진',.67,'약 33% 감소')]):
        y=270+j*247
        dt=t-cue('12',j+2)
        source=stamp+dt*.25 if 0<=dt<4.56 else (15.13,10.65)[j]
        f.pic(130,y,331,219,grab('roller',source),(408,249,1512,980))
        label(f,494,y+89,title,WHITE,38)
        f.d.rectangle((894,y+115,1774,y+166),fill=GRID)
        if t>=cue('12',j+2):
            f.d.rectangle((894,y+115,894+round(880*keep),y+166),fill=G)
            f.text(894,y+59,delta,43,Y,'l')
    f.note('공식 공지의 변경량  ·  촬영 화면은 동작을 보여 주는 예시')
    return f


def coach(t,grab):
    f=Frame('한 판의 의심을 팀에 넘기는 법','개발 회고와 다음 질문')
    if t<cue('13',4):
        for i,(tag,body) in enumerate((('디렉터','점심 30분  ·  여러 명의 대전'),('테스트팀','날마다 바꿔 가며 관찰'),('조정의 기준','캐릭터의 개성이 남았는가?'))):
            if t>=cue('13',i+1):
                y=294+186*i
                label(f,195,y,tag,G)
                label(f,722,y,body,Y if i==2 else WHITE,49)
                f.line(190,y+76,1730,y+76)
    else:
        f.pic(125,197,675,598,grab('roller',28.55),GATE)
        label(f,938,293,'첫인상  ·  “너무 세다”',M)
        f.arrow(967,375,967,460)
        label(f,938,551,'옆길이 열려도 버틸까?',G,48)
        label(f,938,688,'잉크는 얼마나 남을까?',Y,48)
    return f


def recap(t,grab):
    f=Frame('한 번에 조건 하나만 바꾸세요','다시 플레이하는 이유')
    for i,(key,stamp,title) in enumerate((('roller',28.15,'길목 방어'),('dual',15.6,'기둥 공략'))):
        x=95+913*i
        f.pic(x,187,814,458,grab(key,stamp),FULL)
        f.text(x+407,707,title,41,G if i else Y)
    f.note('조정한 뒤에도 그 무기를 고를 이유가 남아 있나요?')
    return f


ROUTES=(entrance,practice,routes,director,four,results,match,None,None,None,
        pillar,cost,coach,recap)


def render(scene,progress,grab):
    full=REFERENCE_SECONDS[scene]
    t=min(round(full*progress*60)/60,full-1/60)
    route=ROUTES[int(scene)-1]
    return (route(t,grab) if route else compare(scene,t,grab)).im
