"""GE15. Show the reason to return, then measure the repeated walk."""
from early import BG, G, GRID, M, R, WHITE, Y, Frame, clamp

REFERENCE_SECONDS = {f'{i:02d}': sec for i,sec in enumerate(
    [21,25,24,24,26,25,24,21,22,21,22,27,24,30,10],1)}
CUE_FRAMES = {}
FULL = (0,0,1920,1080)
CORRIDOR = (363,230,1473,747)
MENU = (594,105,1326,791)
INK = '#20302E'
LILAC = '#c9aeff'
WALK_FRAMES = 635-120


def audio_windows(scene):
    # Third-party music excluded. The channel's narration and score run separately.
    return ()


def cue(s,n,ratio):
    frames = CUE_FRAMES.get(s,())
    return frames[n-1]/60 if len(frames)>=n else REFERENCE_SECONDS[s]*ratio


def phase(s,t,n,ratio,duration,offset=0):
    start = max(0.,min(cue(s,n,ratio)+offset,REFERENCE_SECONDS[s]-duration-1))
    return t-start


def ring(f,x,y,r,c=Y):
    f.dot(x,y,BG,r+5,True)
    f.dot(x,y,c,r,True)


def item(f,x,y,c):
    f.d.polygon([(x,y-36),(x+27,y),(x,y+36),(x-27,y)],fill=c)


def field(t,grab):
    switch = max(2.4,min(3.4,cue('01',2,.19)))
    moving = t<switch+8.5
    f = Frame('여기서 다시 시작하고 싶은가요?', '뱀파이어 서바이버즈  ·  '+('기본 속도' if moving else '정지'))
    if moving:
        key,stamp,label = ('storm',52+t,'후반  ·  20분대') if t<switch else ('field',1+t-switch,'초반  ·  1분 전')
        f.pic(86,179,1184,666,grab(key,stamp),FULL)
        f.text(1556,360,label,46,G)
        f.line(1340,452,1772,452,GRID,4)
        f.text(1556,551,'쏟아지는 무기' if key=='storm' else '다가오는 박쥐',44,Y)
    else:
        for i,(key,stamp,label) in enumerate((('storm',54.,'여기까지 키운 뒤'),('field',6.3,'다시 시작한다면?'))):
            x = 86+904*i
            f.pic(x,210,844,475,grab(key,stamp),FULL)
            f.text(x+422,772,label,46,G if not i else Y)
    return f


def checkpoint(t):
    f = Frame('실패하면 얼마나 돌아가나요?', '실패 비용  ·  개념도')
    f.text(141,235,'다크 소울',47,G,'l')
    f.line(197,387,1700,387,M,8)
    for x in (197,584,1020,1610):
        f.dot(x,387,Y if x==1020 else WHITE,17)
    f.text(196,464,'출발',38)
    f.text(1020,464,'마지막으로 쉰 화톳불',42,Y)
    f.text(1610,464,'실패 지점',40,R)
    f.d.polygon([(986,351),(978,307),(1013,320),(1029,250),(1063,327),(1051,353)],fill=Y)
    if t>=cue('02',4,.54):
        f.arrow(1598,329,1092,329,G)
        f.text(1350,259,'이 지점에서 재개',41,G)
    if t>=cue('02',5,.76):
        f.line(94,539,1826,539,GRID,3)
        f.text(141,629,'모험이 끝나는 경우',46,LILAC,'l')
        f.arrow(1607,728,210,728,LILAC)
        f.text(277,808,'새 모험 시작',42,LILAC)
        f.text(1607,808,'이번 모험 종료',42)
    return f


def map_grid(f,x,other,step):
    y = 303
    squares = [(i,j) for i in range(7) for j in range(4)]
    walls = {(1,0),(4,0),(4,1),(1,2),(2,2),(5,3)} if not other else {(2,0),(2,1),(4,2),(5,2),(1,3),(2,3)}
    for i,j in squares:
        a,b = x+91*i,y+91*j
        f.d.rectangle((a,b,a+85,b+85),fill=GRID if (i,j) in walls else INK)
    def place(i,j):
        return x+91*i+42,y+91*j+42
    f.dot(*place(1 if step>0 else 0,1),G,23)
    enemy = place(5,1) if other else place(3 if step<2 else 2,1)
    f.dot(*enemy,R,23)
    item(f,*place(6,0 if other else 2),Y)
    if other:
        ring(f,*place(6,2),32,Y)


def rogue(t):
    f = Frame('같은 자리에 무기가 있을까요?', '로그의 규칙  ·  가상 던전')
    f.text(502,226,'첫 모험',46,G)
    tick = t-cue('03',3,.32)
    step = int(tick>=0)+int(tick>=.85)
    map_grid(f,185,False,step)
    if t>=cue('03',5,.67):
        f.arrow(881,469,1039,469,M)
        f.text(1419,226,'새 모험',46,LILAC)
        map_grid(f,1102,True,0)
        f.text(1419,728,'같은 자리에는 빈칸',40,Y)
    if t>=cue('03',4,.48):
        f.text(502,728,'쓰러지면 모험 종료  ·  영구 사망',40,R)
    elif tick>=0:
        f.text(502,728,'내 차례' if step<2 else '적 차례',40,G if step<2 else R)
    for x,name,c in ((672,'나',G),(941,'적',R),(1191,'무기',Y)):
        f.dot(x-57,830,c,13)
        f.text(x,830,name,37,c)
    return f


def stairs(t,grab):
    dt = phase('04',t,2,.19,11.3,-.25)
    moving = 0<=dt<11.3
    f = Frame('계단을 찾았다면 바로 내려갈까요?', '구조대 DX  ·  '+('기본 속도' if moving else '정지'))
    if dt<11.3:
        stamp = 49+max(0,dt)
        f.pic(86,183,1168,657,grab('dx',stamp),FULL)
        label = '좁은 길 탐색'
        if stamp>=58.55:
            label = '지하 2층으로'
        elif stamp>=56.9:
            label = '더 내려갈까?'
        elif stamp>=55.35:
            label = '계단 발견'
        f.text(1547,433,'작은 숲',41,M)
        f.text(1547,537,label,47,Y)
    else:
        for i,(stamp,label) in enumerate(((56.,'지하 1층에서 찾은 계단'),(125.,'지하 2층에서 찾은 계단'))):
            x = 87+i*903
            f.pic(x,209,844,475,grab('dx',stamp),FULL)
            dx,dy = (422,310) if i==0 else (503,157)
            ring(f,x+dx,209+dy,68)
            f.text(x+422,761,label,42,G if i==0 else Y)
    return f


def realtime(t,grab):
    dt = phase('05',t,2,.22,7.4)
    moving = 0<=dt<7.4
    f = Frame('무슨 규칙을 남겼을까?', '뱀파이어 서바이버즈  ·  '+('기본 속도' if moving else '정지'))
    stamp = 21.5+dt if moving else (24.1 if dt<0 else 26.4)
    if dt<7.4:
        f.pic(87,192,1104,621,grab('field',stamp),FULL)
    else:
        f.pic(87,192,1104,621,grab('field',stamp),(408,229,1512,850))
        ring(f,498,492,53)
        ring(f,788,512,53)
    f.text(1523,285,'실시간으로 움직이는 적',39,G)
    if t>=cue('05',4,.45):
        f.text(1523,406,'이번 판 종료',43)
        f.arrow(1523,460,1523,545,Y)
        f.text(1523,617,'금화로 다음 판 준비',42,Y)
    if t>=cue('05',5,.69):
        f.text(1523,772,'로그라이트',55,LILAC)
    return f


def options(t,grab):
    f = Frame('이번엔 무엇을 고를까요?', '뱀파이어 서바이버즈  ·  레벨 상승')
    if t<6.3:
        f.pic(87,184,1168,657,grab('field',34.2+t),FULL)
        f.text(1548,446,'기본 속도',40,M)
        f.text(1548,541,'세 가지 후보',47,G)
    elif t<cue('06',4,.54):
        f.pic(202,179,702,658,grab('field',41.5),MENU)
        for i,(label,c) in enumerate((('책 한 권 더',G),('조금씩 체력 회복',Y),('무기 효과 연장',LILAC))):
            y = 376+168*i
            f.arrow(926,y,1084,y,c)
            f.text(1158,y,label,49,c,'l')
    else:
        for i,(stamp,label) in enumerate(((41.5,'무기 효과 연장'),(105.8,'도끼 추가'))):
            x = 175+i*905
            f.text(x+336,215,'첫 화면' if not i else '이후 레벨 상승',40,M)
            f.pic(x,263,646,468,grab('field',stamp),(604,264,1316,780))
            f.d.rectangle((x,567,x+646,731),outline=(G,Y)[i],width=6)
            f.text(x+336,809,label,46,(G,Y)[i])
    return f


def room(f,x,y,which):
    c = {'무기고':G,'괴물':R,'우물':LILAC}[which]
    if which=='무기고':
        f.line(x-45,y+48,x+39,y-36,c,12)
        f.line(x-37,y+3,x+1,y+41,c,10)
        f.d.polygon([(x+13,y-39),(x+58,y-55),(x+42,y-10)],fill=c)
    elif which=='괴물':
        f.d.polygon([(x-61,y-53),(x-25,y-17),(x+25,y-17),(x+61,y-53),
                     (x+55,y+31),(x+32,y+51),(x-32,y+51),(x-55,y+31)],fill=c)
        for offset in (-24,24):
            f.dot(x+offset,y+10,BG,10)
    else:
        f.d.rectangle((x-47,y-20,x+47,y+42),outline=c,width=8)
        f.d.ellipse((x-47,y-35,x+47,y-5),outline=c,fill=BG,width=7)
        f.line(x-47,y+14,x+47,y+14,c,5)
    f.text(x,y+108,which,41,c)


def rooms(t,flat):
    f = Frame('순서만 달라지면 충분할까요?' if flat else '세 개의 방을 두 번 쓰는 방법','가상의 게임 설계')
    for row,(y,sequence,result) in enumerate(((294,['무기고','괴물','우물'],'새 칼을 시험한다'),
                                              (591,['괴물','무기고','우물'],'든 무기로 버틴다'))):
        if row==1 and not flat and t<cue('07',5,.68):
            continue
        f.text(134,y+33,('가','나')[row],40,M)
        for i,name in enumerate(sequence):
            x = 346+i*372
            room(f,x,y,name)
            if i<2:
                f.arrow(x+120,y+28,x+242,y+28,M)
        if flat and t>=cue('08',3,.36):
            f.arrow(1250,y+31,1384,y+31,Y)
            f.text(1601,y+30,'출구로 직행',48,Y)
        elif not flat and t>=cue('07',4,.47):
            f.text(1560,y+30,result,46,G if not row else Y)
    if flat:
        f.note('어떤 칼로도 한 번이면 충분하고 체력도 넉넉하다면?')
    else:
        f.note('같은 방을 써도 첫 전투에서 할 일이 달라져요')
    return f


def walk(t,grab):
    dt = phase('09',t,2,.18,WALK_FRAMES/60)
    tick = int(round(dt*60))
    active = min(WALK_FRAMES,max(0,tick))
    f = Frame('오른쪽 문까지 직접 걸어봅시다','유니티  ·  '+('기본 속도' if 0<=tick<WALK_FRAMES else '정지'))
    f.pic(96,224,1110,517,grab('door',(active+120)/60),CORRIDOR)
    f.text(1518,332,'이동 시간',47,M)
    f.text(1518,459,f'{active/60:.2f}초',79,Y)
    f.text(1518,602,f'{active}프레임 경과',42)
    f.line(107,783,1196,783,GRID,12)
    f.line(107,783,107+round(1089*active/WALK_FRAMES),783,G,12)
    f.text(1518,783,'초당 60프레임',37,G)
    return f


def total(t,grab):
    f = Frame('같은 길을 네 번 더 걸으면?', '유니티 실측  ·  반복 횟수는 가정')
    for i,(stamp,label) in enumerate(((2.,'출발'),(6.,'모퉁이'),(635/60,'문 앞'))):
        x = 87+600*i
        f.pic(x,201,545,254,grab('door',stamp),CORRIDOR)
        f.text(x+273,502,label,41,M)
    count = min(4,1+int(t/.72))
    for i in range(count):
        x = 98+i*315
        f.line(x,621,x+282,621,G if not i else LILAC,21)
        f.text(x+142,689,f'{i+1}회',39)
    if t>=cue('10',2,.22):
        f.text(1590,632,f'{4*WALK_FRAMES/60:.2f}초',70,Y)
        f.note('515프레임 × 4회   =   2,060프레임  ·  다시 걷는 시간만 계산')
    return f


def treasure(t,grab):
    f = Frame('길 위에서 다음 선택이 보이나요?', '유니티 정지  ·  개선안')
    f.pic(90,219,1110,517,grab('chest',2.),CORRIDOR)
    ring(f,1081,530,91)
    f.text(1500,260,'상자가 보이는 길',45,M)
    if t>=cue('11',2,.19):
        f.text(1500,382,'가정  ·  내용물 예고',41,G)
        f.line(1418,491,1582,491,G,45)
        f.line(1500,409,1500,573,G,45)
        f.text(1500,651,'회복 도구',51,G)
    if t>=cue('11',5,.75):
        f.arrow(803,357,989,493,Y)
        f.text(781,297,'다음 출발점 제안',42,Y)
        f.note('이미 본 길을 줄이면 선택까지 더 빨리 갈 수 있어요')
    return f


def promise(t,grab):
    f = Frame('저 문 너머에 뭐가 있을까?', '화면과 이야기의 단서')
    f.pic(157,198,585,565,grab('door',2.),(884,217,1469,782))
    f.text(1300,291,'전작에서 얻은 신뢰',47,M)
    if t>=cue('12',4,.49):
        f.text(1300,422,'처음 만난 게임이라면?',48,Y)
    if t>=cue('12',5,.64):
        item(f,950,571,G)
        f.text(1023,571,'다음에 얻을 보물을 보여 준다',42,G,'l')
    if t>=cue('12',6,.82):
        for i,h in enumerate((10,24,37,20,9)):
            x = 912+i*18
            f.line(x,707-h,x,707+h,LILAC,7)
        f.text(1023,707,'이름을 부르는 소리가 들린다',42,LILAC,'l')
    f.note('기대할 이유를 문을 열기 전에 남겨 두세요')
    return f


def return_field(t,grab):
    dt = phase('13',t,2,.15,10.3,.98)
    moving = 0<=dt<10.3
    first = dt<0
    f = Frame('다음 판에 만들고 싶은 장면','뱀파이어 서바이버즈  ·  '+('기본 속도' if moving else '정지'))
    stamp = 51.5+dt if moving else (6.3 if first else 57.)
    f.pic(86,182,1168,657,grab('field' if first else 'storm',stamp),FULL)
    f.text(1546,283,'초반 들판' if first else '게임 시계 20분대',41,M)
    if not first:
        f.text(1546,421,'커다란 문자 고리',46,G)
    if dt>=10.3:
        f.text(1546,576,'저 조합을 다시',43,Y)
        f.text(1546,667,'더 일찍 만든다면?',43,Y)
    return f


def interview(t,grab):
    f = Frame('오늘 게임할 시간이 십 분 남았다면?', '플레이 테스트  ·  가정')
    f.pic(96,211,914,425,grab('door',6.),CORRIDOR)
    f.text(554,726,'자꾸 지나가는 길',43,Y)
    if t>=cue('14',3,.27):
        f.line(1057,210,1057,750,GRID,5)
        f.pic(1123,215,644,464,grab('field',41.5),(604,264,1316,780))
        f.text(1445,733,'이번 판에 할 선택',43,G)
    if t>=cue('14',6,.66):
        f.note('무엇을 바꿔 볼 건가요?    언제 바꿀 수 있나요?')
    return f


def recap(grab):
    f = Frame('처음부터 다시 하고 싶어지는 조건','오늘의 정리')
    f.pic(87,242,809,377,grab('door',6.),CORRIDOR)
    f.pic(1098,195,702,503,grab('field',105.8),(604,264,1316,780))
    f.arrow(905,464,1066,464,Y)
    f.text(491,772,'또 봐야 하는 풍경',47,Y)
    f.text(1448,772,'이번에 바꿔 볼 선택',47,G)
    return f


def render(scene,progress,grab):
    full = REFERENCE_SECONDS[scene]
    t = min(round(full*progress*60)/60,full-1/60)
    if scene=='15':
        return recap(grab).im
    if scene in ('02','03'):
        return (checkpoint(t) if scene=='02' else rogue(t)).im
    if scene in ('07','08'):
        return rooms(t,scene=='08').im
    return {'01':field,'04':stairs,'05':realtime,'06':options,'09':walk,'10':total,
            '11':treasure,'12':promise,'13':return_field,'14':interview}[scene](t,grab).im
