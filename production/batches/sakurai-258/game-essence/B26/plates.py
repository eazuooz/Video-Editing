"""GE26. Actual captures alternate with a deterministic three-lane exercise."""
from math import sin, pi
from early import BG, G, GRID, M, R, WHITE, Y, Frame, clamp

REFERENCE_SECONDS = {f'{i:02d}': sec for i,sec in enumerate(
    [19,25,21,22,28,23,23,23,24,25,25,27,10],1)}
CUE_FRAMES = {}
FULL = (0,0,1920,1080)
RESULT = (188,29,1190,610)
MESSAGE = (960,931,1440,991)
SQUAD = (1644,974,1892,1068)
VIOLET = '#d6bdfa'
HANDS = ('바위','가위','보')
SAME = (0,1,2)
ROTATED = (2,0,1)
SWAP = (1,0,2)
ANSWER = (0,2,1)


def cue(s,n,ratio):
    times = CUE_FRAMES.get(s,())
    return times[n-1]/60 if len(times)>=n else REFERENCE_SECONDS[s]*ratio


def phase(t,s,n,ratio,span,offset=0.):
    start = max(0.,min(cue(s,n,ratio)+offset,REFERENCE_SECONDS[s]-span-1.))
    return t-start


def audio_windows(scene):
    return ()


def battle(t,grab):
    dt=phase(t,'01',2,.18,5.9,-1.3)
    if dt<5.9:
        f=Frame('같은 상대를 공격했는데?', '포켓몬 불가사의 던전 구조대 DX  ·  '+('정지' if dt<0 else '기본 속도'))
        stamp=132.2+dt if dt>=0 else 132.35
        f.pic(82,180,1216,684,grab('rescue',stamp),FULL)
        f.text(1562,271,'상대   아라리',47,Y)
        f.line(1356,352,1775,352,GRID,5)
        f.text(1562,426,'치코리타',43)
        f.text(1562,657,'아차모',43)
        if stamp>=134.43:
            f.text(1562,541,'9',65,G)
        if stamp>=136.70:
            f.text(1562,770,'17',65,R)
        return f
    return effect(grab,False)


def effect(grab,details=True):
    title='어느 기술이 더 잘 통했나요?' if details else '같은 아라리에게 들어간 두 번의 공격'
    f=Frame(title,'구조대 DX  ·  같은 전투')
    for i,(stamp,label,c) in enumerate(((134.90,'치코리타   ·   잎날가르기',G),(137.16,'아차모   ·   불꽃세례',R))):
        x=135+884*i
        f.text(x+383,206,label,46,c)
        raw=grab('rescue',stamp)
        f.pic(x,252,767,445,raw,RESULT)
        if details:
            f.pic(x+144,715,480,60,raw,MESSAGE)
            f.text(x+383,823,'효과가 별로다' if i==0 else '효과가 굉장하다',46,c)
        else:
            f.text(x+383,797,'피해  '+('9' if i==0 else '17'),53,c)
    return f


def token(f,x,y,v,small=False):
    """Three silhouettes remain distinguishable without colour."""
    col=(M,R,G)[v]
    s=36 if small else 55
    def point(dx,dy):
        return round(x+dx*s), round(y+dy*s)
    if v==0:
        f.d.polygon([point(a,b) for a,b in [(-.98,.17),(-.58,-.78),(.39,-.91),(.98,-.14),(.81,.66),(-.28,.85)]],col)
        f.d.polygon([point(-.9,.24),point(.29,.11),point(.88,-.14),point(.74,.58),point(-.27,.78)],'#71867f')
        f.line(*point(-.49,-.6),*point(.27,-.73),WHITE,4)
    elif v==1:
        for side in (-1,1):
            f.line(*point(-side*.38,.46),*point(side*.73,-.88),col,11)
            f.dot(*point(-side*.51,.57),col,round(s*.33),True)
        f.dot(*point(0,0),WHITE,7)
    else:
        f.d.polygon([point(a,b) for a,b in [(-.73,-.88),(.26,-.88),(.72,-.44),(.72,.90),(-.73,.90)]],col)
        f.d.polygon([point(.26,-.88),point(.26,-.44),point(.72,-.44)],WHITE)
        for h in (-.18,.16,.49):
            f.line(*point(-.47,h),*point(.44,h),BG,4)
    if not small:
        f.text(x+119,y,HANDS[v],43,col)


def results(army,foe):
    return tuple((b-a)%3 for a,b in zip(army,foe))


def lanes(army,foe,title,foot,motion=1.,prev=None,show=True):
    f=Frame(title,'세 길 대결  ·  가상 규칙')
    f.text(228,310,'상대',46,Y)
    f.text(228,648,'우리',46,G)
    if prev is None:
        prev=army
    for i,x in enumerate((573,1055,1537)):
        token(f,x,310,foe[i])
        f.line(x+45,399,x+45,559,GRID,7)
        if i!=2:
            f.line(x+292,202,x+292,750,GRID,4)
        if show and (motion>=1 or motion<=0):
            outcome=results(army if motion>=1 else prev,foe)[i]
            f.d.rectangle((x-56,435,x+146,520),fill=BG)
            f.text(x+45,476,('무승부','승리','패배')[outcome],44,(M,G,R)[outcome])
    for i,v in enumerate(prev):
        dest=army.index(v)
        x=573+round(482*(i+(dest-i)*motion))
        # The returning token takes the upper arc so the paths do not cross.
        arc=(-160 if i>dest else 64) if i!=dest else 0
        token(f,x,648+round(arc*sin(pi*motion)),v)
    f.note(foot)
    return f


def opening(t):
    if t>=cue('03',3,.48):
        return lanes(SAME,SAME,'양쪽이 같은 순서라면?', '같은 손끼리 만나 세 길 모두 무승부',
                     show=t>=cue('03',4,.75))
    f=Frame('세 길을 놓고 겨룰 부대', '세 길 대결  ·  상성')
    for i,x in enumerate((295,848,1401)):
        token(f,x,385,i)
        if t>=cue('03',2,.22) and i<2:
            f.arrow(x+208,385,x+439,385,Y,8)
    if t>=cue('03',2,.22):
        f.line(1461,502,1461,640,Y,8)
        f.line(1461,640,355,640,Y,8)
        f.arrow(355,640,355,502,Y,8)
        f.note('화살표가 가리키는 상대를 이깁니다')
    else:
        f.note('바위, 가위, 보 하나씩을 양쪽에 똑같이 줍니다')
    return f


def change(t):
    move=clamp((t-cue('04',2,.22))/1.7)
    return lanes(ROTATED,SAME,'병력을 늘리지 않고 이기는 법',
                 '자리만 한 칸씩 바꿔 세 길 모두 승리' if move>=1 else '오른쪽 보를 왼쪽으로 보냅니다',
                 move,SAME)


def price(t):
    extra=t>=cue('05',4,.51)
    if not extra:
        f=Frame('동전 여섯 닢으로 고른다면?', '세 길 대결  ·  비용')
        for i,(n,cost) in enumerate(((3,2),(6,1))):
            if i and t<cue('05',2,.18):
                break
            y=326+273*i
            f.text(326,y,f'바위  하나에 {cost}닢',43)
            for j in range(n):
                token(f,680+142*j,y,0,True)
            f.text(1612,y,f'{n}개',58,Y)
        f.line(86,463,1834,463,GRID,5)
        f.note('가격이 절반이면 같은 비용으로 두 배를 살 수 있습니다')
    else:
        f=Frame('싸고 많은 쪽이 늘 이길까요?', '세 길 대결  ·  능력 추가')
        token(f,381,335,2)
        f.arrow(627,335,1042,335,G)
        for x in (1168,1424):
            token(f,x,335,0,True)
        f.text(1193,445,'바위 둘을 한꺼번에 덮기',41,G)
        if t>=cue('05',5,.68):
            f.line(86,500,1834,500,GRID,5)
            token(f,381,679,1)
            token(f,881,681,0,True)
            token(f,1326,679,2)
            f.d.arc((586,551,1207,835),180,344,fill=R,width=8)
            f.arrow(1178,635,1208,685,R)
            f.text(941,811,'앞줄을 건너뛰어 뒤에 있는 보를 노리기',43)
    return f


def squad(t,grab):
    dt=phase(t,'06',2,.19,9.35,-.30)
    moving=0<=dt<9.35
    stamp=472.8+dt if moving else (473.1 if dt<0 else 481.5)
    f=Frame('불길 앞으로 누구를 보낼까요?', '피크민 4  ·  '+('기본 속도' if moving else '정지'))
    f.pic(86,174,1216,684,grab('pik',stamp),FULL)
    if stamp>=481.37:
        f.text(1574,337,'빨강피크민',56,R)
        f.text(1574,480,'불에 강하다',45)
        if not moving:
            f.dot(396,505,Y,116,True)
            f.text(1574,655,'같은 수, 다른 역할',40,Y)
    else:
        f.text(1574,341,'흰 몸과',44,M)
        f.text(1574,444,'빨간 주둥이',50,R)
        f.text(1574,627,'앞으로 던지는 대원',41)
    return f


def numbers(t,grab):
    f=Frame('스무 마리를 모두 보냈다면?', '피크민 4  ·  대열 수')
    for i,(stamp,label) in enumerate(((473.10,'던지기 전'),(475.67,'던지는 중'),(478.10,'모두 보낸 뒤'))):
        raw=grab('pik',stamp)
        x=102+583*i
        f.text(x+273,225,label,45,(WHITE,Y,G)[i])
        f.pic(x,283,546,307,raw,FULL)
        f.pic(x+149,634,248,94,raw,SQUAD)
    if t>=cue('07',3,.44):
        f.pic(116,749,202,127,grab('pik',481.5),(219,365,932,813))
        f.text(1050,814,'대열은 비었고, 앞에서는 여전히 싸우고 있습니다',44)
    else:
        f.note('오른쪽 아래 숫자의 앞뒤를 함께 보세요')
    return f



def circuit(t):
    f=Frame('상성이 네 종류라면?', '가상 전투  ·  유리한 상대를 향한 화살표')
    # Clockwise order. Arrows always point from the winner to its target.
    data=((533,306,'전차',M),(1387,306,'보병',Y),(1387,671,'대공포',G),(533,671,'헬기',R))
    for i,(x,y,label,col) in enumerate(data):
        f.text(x,y,label,60,col)
    if t>=cue('08',2,.19):
        f.arrow(674,306,1240,306,M,9)
        f.arrow(533,581,533,397,R,9)
    if t>=cue('08',3,.41):
        f.arrow(1264,671,674,671,G,9)
        f.arrow(1387,397,1387,581,Y,9)
    if t>=cue('08',4,.62):
        f.text(960,489,'상성',47)
    if t>=cue('08',5,.76):
        f.note('전차만 있는 우리 부대에 무엇을 더할까요?')
    return f


def odds(t):
    f=Frame('준비를 잘해도 놓칠 수 있죠', '가상 규칙  ·  대공포 한 발')
    f.text(429,251,'회피 확률  0%',49,G)
    f.text(429,465,'명중',65,G)
    f.text(429,651,'한 번 맞히면 방어 성공',42)
    f.line(818,225,818,731,GRID,4)
    if t>=cue('09',3,.39):
        f.text(1334,251,'회피 확률  25%',49,Y)
        for i in range(4):
            x=1007+217*i
            col=G if i<3 else R
            f.dot(x,423,col,45,True)
            f.text(x,521,'명중' if i<3 else '회피',39,col)
        f.text(1334,651,'가능성이 같은 네 가지 결과',41)
        f.note('한 발을 쐈을 때의 확률입니다')
    if t>=cue('09',5,.78):
        f.d.rectangle((76,773,1850,880),fill=BG)
        f.note('명중이 확실해도 어느 길을 지킬지는 정해야 합니다')
    return f


def squares(diag,blocked):
    result=[]
    for dx,dy in (((1,1),(-1,1),(1,-1),(-1,-1)) if diag else ((1,0),(-1,0),(0,1),(0,-1))):
        x,y=3+dx,4+dy
        while 0<=x<8 and 0<=y<8:
            if blocked and (x,y)==(3,2):
                break
            result.append((x,y))
            x,y=x+dx,y+dy
    return result


def reach(t):
    f=Frame('같은 자리에서 어디까지 갈까요?', '체스  ·  한 기물의 이동 경로')
    for i,(x,label,col) in enumerate(((285,'룩   ·   가로와 세로',G),(1147,'비숍   ·   대각선',Y))):
        blocked=not i and t>=cue('10',3,.41)
        side=61
        f.text(x+244,218,label,44,col)
        for u in range(8):
            for v in range(8):
                a,b=x+u*side,278+v*side
                f.d.rectangle((a,b,a+side-1,b+side-1),fill=('#1d3331','#314745')[(u+v)%2])
        if t>=cue('10',2,.21):
            for u,v in squares(i,blocked):
                f.dot(x+u*side+30,308+v*side,col,13)
        cx,cy=x+213,552
        f.d.rectangle((cx-29,cy-29,cx+29,cy+29),fill=col)
        f.text(cx,cy,'B' if i else 'R',39,BG)
        if blocked:
            f.d.rectangle((cx-26,404,cx+26,456),fill=VIOLET)
            f.arrow(cx+120,430,cx+36,430,VIOLET,7)
    if t>=cue('10',3,.41):
        f.note('보라색 아군이 선 칸과 그 뒤쪽은 막힙니다')
    else:
        f.note('색 점으로 도달 범위를 표시합니다')
    return f


def guard(t,grab):
    # Play both attacks without a cut. Keep the map coordinates fixed on replay.
    dt=phase(t,'11',4,.31,4.5,-.45)
    if dt<4.5:
        playing=dt>=0
        f=Frame('좁은 길에서 누가 움직일까요?', '구조대 DX  ·  '+('기본 속도' if playing else '정지'))
        stamp=158+max(0,round(dt*60)//2)/30
        f.pic(82,180,1216,684,grab('rescue',stamp),(310,127,1430,757))
        if not playing:
            for x,y,c in ((358,461,Y),(788,530,G),(995,540,R)):
                f.dot(x,y,BG,92,True)
                f.dot(x,y,c,86,True)
        f.text(1565,263,'구구',46,Y)
        f.line(1350,352,1780,352,GRID,5)
        f.text(1565,425,'앞줄   치코리타',45,G)
        if dt>=.2:
            f.text(1565,515,'잎날가르기',43)
        f.text(1565,653,'뒷줄   아차모',45,R)
        if dt>=2.17:
            f.text(1565,743,'불꽃세례',43)
        return f
    if t<cue('11',7,.69):
        f=Frame('구구만 한 칸 가까워졌습니다', '구조대 DX  ·  두 공격 순간')
        for i,(stamp,caption,c,unit) in enumerate(((159.5,'앞줄의 잎날가르기',G,960),
                                                    (161.5,'뒷줄의 불꽃세례',R,1152))):
            x=86+i*900
            f.text(x+424,220,caption,46,c)
            f.pic(x,272,848,448,grab('rescue',stamp),(368,190,1368,718))
            # Mark the attacking ally just below its feet, clear of the damage number.
            px=x+round((unit-368)*.848)
            f.line(px-51,548,px+51,548,BG,18)
            f.line(px-48,548,px+48,548,c,10)
            f.d.polygon(((px-22,590),(px+22,590),(px,551)),fill=BG)
            f.line(px,630,px,580,BG,19)
            f.arrow(px,625,px,558,c,10)
        f.note('통로를 지킨 4.5초 동안 두 동료가 번갈아 공격했습니다')
        return f
    f=Frame('뒷줄의 공격이 한 칸만 닿는다면?', '가상 규칙  ·  구구가 다가온 뒤')
    for x,label,c in ((410,'구구',Y),(960,'앞줄',G),(1510,'뒷줄',R)):
        f.d.rounded_rectangle((x-198,386,x+198,570),radius=12,outline=c,width=6)
        f.text(x,477,label,59,c)
    f.arrow(1510,307,960,307,R,10)
    f.text(1235,231,'한 칸 앞은 동료',43,R)
    f.arrow(960,647,410,647,G,10)
    f.text(685,716,'앞줄만 공격 가능',43,G)
    f.note('같은 길에 둘을 보냈지만, 구구까지 닿는 건 앞줄뿐입니다')
    return f


def rematch(t):
    moving=clamp((t-cue('12',4,.50))/1.3)
    foot='왼쪽부터 패배, 무승부, 승리입니다' if t<cue('12',3,.38) else '어느 두 자리를 바꾸시겠어요?'
    if moving>=1:
        foot='보와 바위의 자리를 바꿔서 세 길을 모두 차지했습니다'
    return lanes(ANSWER,SWAP,'상대가 가위와 바위를 바꿨다면?',foot,moving,ROTATED)


def recap(t,grab):
    f=Frame('상대와 자리에 따라 달라지는 전투력','오늘의 정리')
    for i,(ours,theirs,label,c) in enumerate(((SAME,SAME,'처음   ·   세 길 무승부',M),(ANSWER,SWAP,'마지막   ·   세 길 승리',G))):
        x=310+885*i
        f.text(x+208,232,label,45,c)
        for j in range(3):
            a=x+j*208
            token(f,a,371,theirs[j],True)
            token(f,a,655,ours[j],True)
            f.text(a,514,('무','승','패')[results(ours,theirs)[j]],43,c)
    f.line(960,200,960,732,GRID,4)
    f.text(112,371,'상대',36,Y)
    f.text(112,655,'우리',36,G)
    f.note('다음 판에는 어떤 자리를 바꾸겠어요?')
    return f


def render(scene,progress,grab):
    full=REFERENCE_SECONDS[scene]
    t=min(round(full*progress*60)/60,full-1/60)
    if scene=='02':
        return effect(grab).im
    diagrams={'03':opening,'04':change,'05':price,'08':circuit,'09':odds,'10':reach,'12':rematch}
    if scene in diagrams:
        return diagrams[scene](t).im
    shots={'01':battle,'06':squad,'07':numbers,'11':guard,'13':recap}
    return shots[scene](t,grab).im
