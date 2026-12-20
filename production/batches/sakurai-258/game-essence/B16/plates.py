"""GE16. Separate the four-slot model from one-slot Unity footage."""
from early import BG, G, GRID, M, R, WHITE, Y, Frame, clamp

REFERENCE_SECONDS = {f'{i:02d}': sec for i,sec in enumerate(
    [16,19,25,24,22,25,23,21,22,22,26,10],1)}
CUE_FRAMES = {}
FULL = (0,0,1920,1080)
DUEL = (122,382,946,772)
VIOLET = '#C4ACFF'


def cue(s,n,ratio):
    times = CUE_FRAMES.get(s,())
    return times[n-1]/60 if len(times)>=n else REFERENCE_SECONDS[s]*ratio


def audio_windows(scene):
    # The selected recordings are silent. Channel music and narration are separate.
    return ()


def ring(f,x,y,r,c=Y):
    f.dot(x,y,BG,r+5,True)
    f.dot(x,y,c,r,True)


def marker(f,x,y,c):
    f.d.polygon([(x-27,y-26),(x+32,y),(x-27,y+26)],fill=c)


def schedule(flight,limit=4):
    fired = []
    for tick in range(0,120,6):
        if sum(tick-p<flight for p in fired)<limit:
            fired.append(tick)
    return tuple(fired)


DISTANT = schedule(60)
CLOSE = schedule(12)
FREE = schedule(60,20)


def row(f,y,label,distance,shots,tick,c):
    f.text(136,y-70,label,43,c,'l')
    f.line(163,y+18,1449,y+18,GRID,4)
    start = 1449-20*distance
    marker(f,start,y+18,c)
    f.line(1449,y-40,1449,y+76,WHITE,12)
    for timestamp in shots:
        age = tick-timestamp
        if 0<=age<distance:
            f.dot(start+20*age,y+18,c,14)
    f.text(1651,y+18,f'{sum(p<=tick for p in shots)}발',60,c)


def opening(t):
    f = Frame('같이 눌렀는데 왜 더 많이 나갈까?', '가상 실험  ·  같은 탄속')
    tick = min(120,int(t*15))
    row(f,308,'멀리서',60,DISTANT,tick,Y)
    row(f,622,'가까이서',12,CLOSE,tick,G)
    f.text(1650,186,'발사 누계',36,M)
    f.note('날아가는 탄은 최대 네 발   ·   같은 속도로 버튼을 누릅니다')
    return f


def exchange(t):
    f = Frame('어느 줄로 들어가야 맞힐까요?', '스페이스 인베이더  ·  위치 도식')
    for x in range(347,1068,180):
        f.line(x,280,x,715,GRID,4)
    f.dot(707,278,R,35)
    f.text(707,192,'적',38,R)
    enter = cue('02',2,.18)
    p = clamp((t-enter)/1.6)
    f.dot(347+round(p*360),712,G,32)
    if p>=1:
        f.arrow(675,647,675,335,G)
        if t>=enter+2.5:
            f.arrow(739,335,739,647,R)
    f.text(707,811,'내 위치',41,G)
    f.text(1470,347,'공격할 수 있는 줄',47,G)
    if t>=enter+2.5:
        f.text(1470,496,'공격받을 수 있는 줄',47,R)
    if t>=cue('02',3,.43):
        f.text(1470,667,'언제 빠질까?',46,Y)
    return f


def slots(t):
    f = Frame('다섯 번째는 왜 안 나갈까요?', '다라이어스  ·  아케이드 기본 탄')
    begin = cue('03',3,.36)
    held = cue('03',4,.57)
    free = cue('03',5,.75)
    count = 0 if t<begin else min(4,1+int((t-begin)/max(.01,(held-begin)/5)))
    released = t>free+.7
    for i in range(4):
        x = 532+286*i
        active = i<count and not (i==0 and released)
        f.d.rectangle((x-111,225,x+111,325),outline=G if active else M,width=5)
        f.text(x,275,str(i+1)+'번' if active else '빈칸',42,G if active else M)
    x0,y = 204,533
    marker(f,x0,y,G)
    f.line(x0+60,y,1694,y,GRID,5)
    f.line(1695,415,1695,649,M,5)
    f.text(1650,711,'화면 끝',37,M)
    p = clamp((t-begin)/max(.01,free-begin))
    shift = 134*clamp((t-free)/.7) if t>=free else 0
    spacing = int(1325*(held-begin)/max(.01,free-begin)/5)
    for i in range(count):
        x = int(275+min(1325,1325*p)-i*spacing+shift)
        if x<=1690:
            f.dot(max(x,258),y,G,35)
            f.text(max(x,258),y,str(i+1),28,BG)
    if t>=held and not released:
        f.text(960,808,'네 자리 사용 중   ·   발사 대기',48,Y)
    elif released:
        f.text(960,808,'첫 탄이 사라졌다   ·   다음 발 가능',48,G)
    else:
        f.text(960,808,'처음에는 화면에 네 발까지',44)
    return f


def board(t,free=False):
    s = '11' if free else '04'
    f = Frame('한 구간에서 제한을 풀어 본다면?' if free else '똑같이 스무 번 누르면?',
              '설계 실험  ·  실제 게임 수치와 구분')
    begin = cue(s,4,.53) if free else cue(s,2,.19)
    tick = min(120,int(max(0,t-begin)*15))
    if t<begin:
        tick = 0
    for i,(label,series,c) in enumerate((('네 발 제한' if free else '비행 1초', DISTANT,Y),
                                         ('제한 해제' if free else '비행 0.2초',FREE if free else CLOSE,G))):
        y = 323+i*288
        f.text(238,y,label,45,c)
        for n in range(20):
            x = 446+n*59
            f.line(x,y+65,x,y+81,M,4)
            if n*6>tick or t<begin:
                f.dot(x,y,GRID,17)
            elif n*6 in series:
                f.dot(x,y,c,20)
            else:
                f.dot(x,y,M,20,True)
        if t>=begin:
            f.text(1725,y,f'{sum(p<=tick for p in series)}발',49,c)
    f.text(1000,198,'0.1초마다 한 번   ·   2초간 시도',41,M)
    f.dot(549,809,G,17)
    f.text(667,809,'발사',43)
    f.dot(1078,809,M,18,True)
    f.text(1313,809,'빈자리가 없어 대기',40)
    return f


def base(t,grab):
    at = cue('05',2,.25)
    dt = t-at
    moving = 0<=dt<2.9
    f = Frame('한 발만 허용하면?', '유니티  ·  '+('기본 속도' if moving else '정지'))
    if dt<2.9:
        f.pic(115,286,824,390,grab('duel',3.8+max(0,dt)),DUEL)
        f.text(1373,350,'날아가는 탄 한 발',48,G)
        f.text(1373,494,'기본 대기 0.3초',52,Y)
        f.text(1373,641,'파란 탄이 사라질 때를 보세요',38,M)
    else:
        for i,(tick,label) in enumerate(((309,'첫 발  ·  옆으로 피함'),(345,'두 번째  ·  맞기 직전'))):
            x = 98+895*i
            f.pic(x,252,824,390,grab('duel',tick/60),DUEL)
            ring(f,x+(754 if i==0 else 512),408,43,G if not i else Y)
            f.text(x+412,728,label,44,G if not i else Y)
        f.note('기본 대기 시간은 두 발 모두 0.3초')
    return f


def gap(t,grab):
    f = Frame('같은 대기 시간인데도 달라지는 간격', '유니티  ·  1/6배속과 정지')
    for i,(first,last,start,label,c) in enumerate((
            (241,314,0.,'첫 발이 빗나갔을 때',Y),
            (314,353,min(cue('06',4,.54),REFERENCE_SECONDS['06']-5.),'두 번째 탄이 닿았을 때',G))):
        x = 98+895*i
        tick = max(0,min(last-first,int(round((t-start)*60))//6))
        f.text(x+412,212,label,43,c)
        if t>=start:
            f.pic(x,262,824,390,grab('duel',(first+tick)/60),DUEL)
            if tick==last-first:
                ring(f,x+310,420,49,c)
            f.line(x,685,x+824,685,GRID,9)
            f.line(x,685,x+int(824*tick/73),685,c,9)
            f.text(x+412,746,f'{tick}프레임' + (' 뒤 발사' if tick==last-first else ' 경과'),44,c)
        else:
            f.text(x+412,485,'다음 발까지 얼마나 줄어들까요?',38,M)
    if t>=cue('06',6,.82):
        f.note('34프레임 차이   ·   초당 60프레임에서 약 0.57초')
    else:
        f.note('기본 대기가 끝나고 앞선 탄도 사라져야 다음 탄이 나옵니다')
    return f


def proximity(t,grab):
    start = min(cue('07',4,.56),REFERENCE_SECONDS['07']-6.)
    dt = t-start
    if dt<0:
        f = Frame('빨리 쏘려고 가까이 가면?', '다라이어스  ·  원리 도식')
        f.text(341,248,'발사 위치',40,G)
        marker(f,342,415,G)
        f.arrow(407,415,1260,415,G)
        f.text(832,334,'짧게 날아가 소멸',43,G)
        f.dot(1346,415,R,51)
        f.text(1539,416,'보스',44,R)
        if t>=cue('07',2,.23):
            f.arrow(342,458,342,688,Y)
            f.line(153,705,693,705,M,9)
            f.text(630,582,'폭탄과 바닥',42,Y)
        if t>=cue('07',3,.41):
            f.arrow(1279,514,744,514,R)
            f.text(1272,662,'더 짧아진 회피 시간',45,R)
        f.note('목표까지 남은 거리가 짧아집니다')
        return f
    f = Frame('가까이 갔을 때의 위험', '컵헤드  ·  '+('기본 속도' if dt<4.56 else '정지'))
    stamp = 13.2+dt if dt<4.56 else 17.3
    f.pic(86,184,1168,657,grab('boss',stamp),FULL)
    f.text(1541,291,'체력 변화',45,M)
    f.text(1541,413,'접촉 전   3',45,G)
    if dt>=3.62:
        f.arrow(1541,525,1541,593,M)
        f.text(1541,655,'접촉 후   2',45,R)
    if dt>=4.56:
        f.pic(1474,450,134,60,grab('boss',16.29),(20,994,154,1054))
        f.pic(1474,702,134,60,grab('boss',17.3),(20,994,154,1054))
        ring(f,151,794,44)
    return f


def terrain(t):
    f = Frame('벽 옆에 강화 캡슐이 있다면?', '그라디우스  ·  가상 배치')
    f.d.polygon([(85,209),(1834,209),(1834,353),(1335,353),(1335,287),(85,287)],fill=GRID)
    f.text(335,248,'충돌하면 목숨 하나',38,WHITE)
    f.dot(1425,400,R,41)
    f.text(1623,413,'벽 옆의 적',39,R)
    marker(f,281,650,G)
    f.line(354,650,1746,650,M,4)
    if t>=cue('08',3,.40):
        f.arrow(298,593,630,400,Y)
        marker(f,684,400,Y)
        f.arrow(737,400,1350,400,Y)
    if t>=cue('08',4,.59):
        f.d.rounded_rectangle((1015,309,1096,355),23,fill=VIOLET)
        f.text(1039,515,'강화 캡슐',43,VIOLET)
        f.line(1057,452,1057,366,VIOLET,3)
    f.note('높이를 맞출수록 벽과의 간격도 좁아집니다')
    return f


def weapon(t):
    f = Frame('두 방향으로 쏠까, 한 줄로 뚫을까?', '그라디우스  ·  무기 비교')
    for i,(x,name,c) in enumerate(((145,'더블',G),(1051,'레이저',Y))):
        if i and t<cue('09',4,.54):
            continue
        f.text(x+357,232,name,50,c)
        marker(f,x+44,604,c)
        f.line(x,319,x+725,319,GRID,8)
        f.dot(x+360,367,R,34)
        for dx in (424,535,645):
            f.dot(x+dx,604,R,34)
        if i:
            f.line(x+103,604,x+685,604,Y,14)
            f.text(x+353,745,'앞에 모인 적을 관통',43,Y)
        else:
            f.arrow(x+95,604,x+380,604,G)
            f.arrow(x+95,586,x+322,394,G)
            f.text(x+353,745,'정면과 우상향이 한 묶음',43,G)
    f.line(960,202,960,770,GRID,4)
    if t>=cue('09',5,.79):
        f.note('두 무기를 동시에 쓸 수 없습니다')
    return f


def direction(t,grab):
    dt = t-min(cue('10',2,.19),REFERENCE_SECONDS['10']-9.4)
    mode = '정지'
    stamp = 16.17
    if 0<=dt<3.2:
        mode,stamp = '기본 속도',14.8+dt
    elif 3.2<=dt<8.3:
        mode,stamp = '1/5배속',16.05+(dt-3.2)/5
    f = Frame('발판 높이가 바뀌면 시선도 달라집니다','컵헤드  ·  '+mode)
    if dt<8.3:
        f.pic(86,184,1168,657,grab('forest',stamp),FULL)
        f.text(1540,337,'통나무 끝에서',42,M)
        f.text(1540,454,'오른쪽 아래',52,Y)
        if mode=='1/5배속':
            f.text(1540,592,'정면' if stamp<16.27 else '아래로 조준',46,G)
    else:
        for i,(at,label) in enumerate(((16.17,'정면'),(16.54,'아래로 조준'),(16.93,'적이 있던 자리'))):
            x = 83+600*i
            f.pic(x,221,557,469,grab('forest',at),(744,284,1635,1034))
            f.text(x+278,769,label,42,Y if i==2 else G)
            if i<2:
                f.arrow(x+231,323 if not i else 378,x+425 if not i else x+365,323 if not i else 518,G)
            else:
                ring(f,x+381,562,115)
    return f


def recap(grab):
    f = Frame('한 발을 더 쏘기 위해 어떤 선택을 할까?', '오늘의 정리')
    f.pic(86,246,824,390,grab('duel',345/60),DUEL)
    f.pic(1020,205,808,490,grab('forest',16.54),(579,265,1791,1000))
    f.text(498,758,'가까워진 거리',50,Y)
    f.text(1424,758,'지형에 맞는 방향',50,G)
    return f


def render(scene,progress,grab):
    full = REFERENCE_SECONDS[scene]
    t = min(round(full*progress*60)/60,full-1/60)
    if scene in ('01','02','03','08','09'):
        return {'01':opening,'02':exchange,'03':slots,'08':terrain,'09':weapon}[scene](t).im
    if scene in ('04','11'):
        return board(t,scene=='11').im
    if scene=='12':
        return recap(grab).im
    return {'05':base,'06':gap,'07':proximity,'10':direction}[scene](t,grab).im
