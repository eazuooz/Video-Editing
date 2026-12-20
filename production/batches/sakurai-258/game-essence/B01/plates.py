"""GE01. Actual play, one instrumented distance test, and independent rule diagrams."""
from math import pi, cos, sin
from early import BG, G, GRID, M, R, WHITE, Y, Frame, clamp

REFERENCE_SECONDS = {f'{j:02d}': v for j, v in enumerate(
    [20,21,21,19,20,20,21,21,22,23,19,21,21,20,22,18,20,19,24,21,19,17,22,19,18,21,19,18,21,20,19,20,10], 1)}
CUE_FRAMES = {}
DANGER = '#5a302c'
SAFE = '#1c5448'
GUIDE = '#8fc6e8'
# Anchor an uninterrupted play to a sentence. Only these windows get live game sound.
PLAYS = {
    '01': ('kart',109,113.2,3,.26),
    '16': ('reach',3.6,9.6,4,.52),
    '21': ('nes',34.2,39,4,.55),
    '25': ('nes',90.4,94.1,2,.18),
    '27': ('kart',110.5,115.7,2,.21),
    '30': ('kirby',5.8,11.65,2,.22),
    '31': ('kirby',114.5,123.5,2,.19),
}


def cue(s, n, ratio):
    frames = CUE_FRAMES.get(s, ())
    return frames[n-1] / 60 if len(frames) >= n else ratio * REFERENCE_SECONDS[s]


def lead(s):
    _, a, b, n, fallback = PLAYS[s]
    return max(0, min(cue(s,n,fallback), REFERENCE_SECONDS[s] - (b-a) - 1.5))


def audio_windows(s):
    if s not in PLAYS or s == '16':
        return ()
    key, a, b, *_ = PLAYS[s]
    t, duration = lead(s), REFERENCE_SECONDS[s]
    return ((key, t / duration, (t + b - a) / duration, a, b),)


def stage(s,t,before,after):
    _, start, stop, *_ = PLAYS[s]
    elapsed = t-lead(s)
    if elapsed < 0:
        return before, '관찰'
    if start+elapsed < stop-1.e-6:
        return start+elapsed, '기본 속도'
    return after, '정지'


def progress(t,start,length):
    return clamp((t-start)/length)


def block(f,x,y,w,h,color):
    f.d.rectangle((x,y,x+w,y+h),fill=color)


def ring(f,x,y,r,color=Y):
    f.dot(x,y,BG,r+5,True)
    f.dot(x,y,color,r,True)


def split(f):
    f.line(960,185,960,765,GRID,3)


def guide(f,x1,y1,x2,y2,color=GRID):
    for k in range(0,20,2):
        f.line(x1+(x2-x1)*k/20,y1+(y2-y1)*k/20,
               x1+(x2-x1)*(k+1)/20,y1+(y2-y1)*(k+1)/20,color,4)


def channel(f,x,y,lines):
    for j,(label,color) in enumerate(lines):
        f.text(x,y+105*j,label,47,color,'l')


def kart(f,grab,t,x,y,w):
    h=round(w*9/16)
    f.pic(x,y,w,h,grab('kart',t),(0,0,1920,1080))
    if t in (109,112.85,113.39,114.95):
        px,py,r,color={109:(.39,.72,.073,Y),112.85:(.32,.85,.062,R),
                       113.39:(.485,.865,.068,R),114.95:(.9,.88,.061,G)}[t]
        ring(f,x+px*w,y+py*h,r*w,color)


def race(s,t,grab):
    title={'01':'바나나를 던질까요, 남겨 둘까요?', '02':'선택 하나로 달라지는 위험과 보상',
           '27':'카트 뒤에 남은 바나나의 값'}
    f=Frame(title[s], '마리오 카트 8 디럭스')
    if s=='01':
        sec,tag=stage(s,t,109,112.85)
        kart(f,grab,sec,90,177,1088)
        channel(f,1240,259,[('지금 1위',WHITE),('던지면',Y),('뒷차를 견제',WHITE)])
        if tag=='정지':
            channel(f,1240,598,[('빨간 등껍질 경고',R),('남겨 두면?',G)])
        f.note(tag+'   ·   화면 아래에서 등껍질이 따라옵니다' if tag=='정지' else
               tag+'   ·   카트 뒤를 도는 아이템에 주목하세요')
        return f
    if s=='02':
        kart(f,grab,112.85,90,255,835)
        for j,(a,b,c) in enumerate((('던진다','격차를 벌릴 기회',Y),('남긴다','공격을 막을 기회',G))):
            if j and t<cue(s,3,.4):
                continue
            y=318+289*j
            f.arrow(955,481,1130,y,c)
            f.text(1190,y-22,a,52,c,'l')
            f.text(1190,y+62,b,47,WHITE,'l')
        f.note('한 번 쓰면 다음 기회에 남겨 둘 수 없습니다')
        return f
    sec,tag=stage(s,t,112.85,114.95)
    elapsed=max(0.,t-lead(s)-5.2) if tag=='정지' else -1.
    if elapsed >= 4.2:
        for x,sec,label in ((90,113.39,'부딪혀 깨진 등껍질'),(1006,114.95,'그대로 1위')):
            kart(f,grab,sec,x,246,820)
            f.text(x+410,759,label,43,Y if x==90 else G)
        f.note('얻은 것은 속도를 잃지 않고 달린 시간입니다')
    else:
        if elapsed>=0:
            sec,tag=112.9+elapsed/6,'1/6 속도'
        kart(f,grab,sec,90,177,1088)
        channel(f,1240,313,[(tag,G),('카트 바로 뒤',Y),
                ('파편을 보세요' if sec>113.35 else '등껍질 접근',WHITE)])
        f.note('경고가 뜬 자리에서 등껍질이 어떻게 되는지 보세요')
    return f


def cannon(f,x,y,w=240):
    block(f,x-w/2,y-22,w,44,WHITE)
    block(f,x-10,y-50,20,30,WHITE)


def field(s,t):
    # Motion in these diagrams is explanatory, never a simulation of commercial timings.
    if s=='03':
        f=Frame('좌우로 움직이다가 한 줄 아래로','스페이스 인베이더  ·  원리 도식')
        u=progress(t,cue(s,4,.52),REFERENCE_SECONDS[s]*.39)
        x=226+358*min(1,u*2.5)-230*max(0,(u-.6)/.4)
        y=262+83*progress(u,.4,.2)
        f.line(135,200,135,726)
        f.line(1125,200,1125,726)
        for j in range(3):
            for k in range(6):
                f.dot(x+92*k,y+74*j,R,20)
        f.line(137,738,1125,738,R,6)
        cannon(f,630,695)
        f.arrow(864,217,1085,217,Y)
        f.arrow(1085,239,1085,344,Y)
        channel(f,1220,276,[('1978년  ·  타이토',Y),('적은 좌우로',R),('끝에서 한 줄 하강',WHITE)])
        if t>=cue(s,5,.67):
            f.text(1220,666,'바닥까지 오기 전에',42,WHITE,'l')
            f.text(1220,731,'포대로 막기',42,G,'l')
        f.note('테이블형 게임기로 찻집에서도 즐기던 게임입니다')
        return f
    j=int(s)-4
    shifting=j==0 and t>=cue(s,6,.87)+1.15
    f=Frame(('옆에서 쏘면 어떻게 될까요?','끝이 먼저 들어갑니다','쏠 수 있는 순간, 맞을 수도 있습니다')[j],
            '고정된 적  ·  원리 도식')
    x= (394+120*progress(t,cue(s,6,.87),1.5),514,634)[j]
    block(f,609,290,50,410,DANGER)
    f.dot(634,262,R,33)
    f.text(634,191,'적',38,R)
    for k in range(5):
        f.line(274+120*k,741,274+120*k,764,M,4)
    f.line(130,741,1069,741,GRID,4)
    if j==2 and t>=cue(s,4,.5):
        f.arrow(484,701,298,701,G)
    cannon(f,x,697,282)
    guide(f,x,634,x,268,G)
    f.dot(634+(12 if j==2 else 0),304+369*((t*.35)%1),R,15)
    f.dot(x-(12 if j==2 else 0),627-346*((t*.35)%1),G,15)
    if j==1:
        ring(f,634,682,47,R)
    f.text(1160,248,'맞을 위험',45,M,'l')
    f.text(1160,346,'없음' if j==0 and not shifting else '있음',61,G if not j and not shifting else R,'l')
    f.text(1160,508,'맞힐 기회',45,M,'l')
    f.text(1160,606,'있음' if j==2 else '없음',61,G if j==2 else WHITE,'l')
    f.note('한 칸 움직이면 몸통 끝이 먼저 닿습니다' if shifting else ('흰 막대가 포대입니다. 총알은 가운데에서만 나갑니다.',
            '몸통은 닿는데 가운데 총구는 아직 비껴 있습니다.',
            '먼저 쏘고 피할까요? 한 발 더 쏠까요?')[j])
    return f


def terms(t):
    f=Frame('제작자가 정하는 것과 플레이어가 고르는 것')
    for x,label,c in ((468,'제작자',Y),(1454,'플레이어',G)):
        f.text(x,222,label,49,c)
    for i,(a,b) in enumerate((('포대가 맞는 폭','얼마나 내밀지'),('총구의 위치','어디서 쏠지'),('적이 움직이는 속도','어느 쪽에서 다가갈지'))):
        y=360+143*i
        f.text(468,y,a,47)
        if t>=cue('07',3,.4)+.5*i:
            f.arrow(801,y,1120,y,G)
            f.text(1454,y,b,47)
    f.note('내가 위험을 줄이고 원하는 결과를 얻는 방법이 전략입니다')
    return f


def cover(s,t):
    partial=s=='14'
    f=Frame('총구만 남기고 몸통 끝을 가린다면?' if partial else '언제까지 안전할까요?',
            '엄폐물  ·  원리 도식')
    broken=t>=(cue(s,5,.67) if partial else cue(s,4,.58))
    show=partial or t>=cue(s,3,.32)
    x=662 if partial else 433
    for a in (359,510,662,814,965):
        under=359<=a<=573 and show
        blocked=under and not (broken and a==510)
        h=195 if blocked else 404
        block(f,a-35,277,70,h,DANGER)
        f.dot(a,242,R,27)
        f.dot(a,284+(h-15)*(t*.47%1),R,13)
        if blocked:
            block(f,a-35,508,70,157,SAFE)
    if show:
        block(f,283,473,163 if broken else 304,36,Y)
        if broken:
            block(f,566,473,21,36,Y)
    cannon(f,x,703,360 if partial else 254)
    if partial:
        f.arrow(x,650,x,296,G,8)
    if broken:
        ring(f,510,490,57,R)
    channel(f,1163,289,[('위험한 줄',R),('막는 부분' if show else '아래로 쏩니다',Y),
            ('다시 열린 틈' if broken else '총구는 바깥에' if partial else '포대가 설 자리',WHITE)])
    f.note('엄폐물이 파이면 포대 끝이 다시 드러납니다' if broken else '엄폐물과 포대의 폭을 같이 보세요')
    return f


def trail(t):
    f=Frame('곧게 떨어지는 탄이 비스듬히 늘어서는 이유')
    begin=cue('09',2,.18)
    many=cue('09',4,.5)
    u=progress(t,begin,3.4) if t<many else progress(t,many,4.8)
    x=1140-865*u
    f.arrow(1090,197,319,197,M)
    f.dot(x,277,R,30)
    for i in range(6 if t>=many else 1):
        age=u-i/6
        if age<0:
            continue
        a=1140-865*i/6
        guide(f,a,313,a,729)
        f.dot(a,313+412*age,Y if i==0 else R,17)
    f.line(162,748,1228,748,M,4)
    channel(f,1319,328,[('적은 왼쪽으로',R),('탄은 아래로',WHITE),('첫 탄은 노랑',Y)])
    f.note('오래된 탄일수록 아래쪽, 그리고 오른쪽에 있습니다')
    return f


def cells(f,x,w,y,a,b,color,depth=51):
    for n in range(round(b-a)):
        block(f,x+(n+a)*w+1,y,w-3,depth,color)


def encounter(f,x,w,center,u,half=False):
    # Source of incoming fire [7,13). At t=0 the enemy is at [5,11);
    # when our shot arrives it occupies [3,9). These are distances, not odds.
    for i in range(19):
        f.line(x+i*w,322,x+i*w,708,GRID,2)
        if i%2==0:
            f.text(x+i*w,741,i,29,M)
    cells(f,x,w,333,5-2*u,11-2*u,Y)
    cells(f,x,w,611,7,13,DANGER,91)
    edge=12 if center==14 else 7
    if not half:
        cells(f,x,w,611,edge,edge+1,R,91)
    a=x+center*w
    cannon(f,a,658,w*(2 if half else 4))
    guide(f,a,604,a,356,G)
    f.dot(a,593-238*u,G,15)
    if u>=.98:
        ring(f,a,356,34,G if center==6 else R)


def range_demo(s,t):
    if s=='10':
        f=Frame('적과 탄이 같은 자리에 없어요','가정  ·  1초 동안 왼쪽 두 칸')
        w,x=69,127
        for i in range(19):
            f.line(x+i*w,225,x+i*w,704,GRID,2)
            if i%2==0:
                f.text(x+i*w,736,i,34,M)
        u=progress(t,cue(s,3,.32),2.4)
        cells(f,x,w,245,7-2*u,13-2*u,Y)
        f.text(1442,269,'지금의 적' if u>=1 else '1초 전의 적',43,Y,'l')
        if u<1:
            f.arrow(x+7*w,358,x+5*w,358,Y)
        cells(f,x,w,306+332*u,7,13,DANGER)
        if u>.98:
            f.text(1442,655,'도착한 탄',43,R,'l')
            f.arrow(x+11*w,575,x+13*w,575,R)
            f.text(x+12*w,528,'두 칸',33,R)
        if t>=cue(s,5,.63):
            guide(f,x+5*w,306,x+5*w,612,Y)
            guide(f,x+11*w,306,x+11*w,612,Y)
        f.note('예시로 정한 조건   ·   적은 초당 두 칸 이동   /   총알은 편도 1초')
        return f
    if s in ('11','12'):
        tail=s=='11'
        f=Frame('오른쪽에서 뒤쫓으면' if tail else '왼쪽에서 기다리면','같은 조건  ·  1초 뒤')
        u=progress(t,cue(s,4,.55),3.1)
        encounter(f,110,60,14 if tail else 6,u)
        f.arrow(664,250,386,250,Y)
        f.text(1232,282,'노출 폭',42,M,'l')
        f.text(1232,366,'한 칸',57,R,'l')
        label='내 탄은 14에' if tail else '내 탄은 6에'
        f.text(1232,500,label,44,WHITE,'l')
        if u>=.98:
            f.text(1232,586,'빗나감' if tail else '명중',59,R if tail else G,'l')
        f.note('적은 두 칸 더 왼쪽으로, 내 탄은 같은 줄을 따라 위로 갑니다')
        return f
    f=Frame('위험을 똑같이 감수했을까요?' if s=='13' else '같은 선택 안에 위험과 보상을',
            '폭과 판정 비교' if s=='13' else '오늘의 정리')
    half=s=='13' and t>=cue(s,4,.53)
    for x,center,label,color in ((103,6,'기다리면 명중',G),(1014,14,'뒤쫓으면 빗나감',R)):
        f.text(x+396,237,label,44,color)
        encounter(f,x,44,center,1,half)
    if s=='33':
        f.note('위험을 줄일 방법을 플레이어가 직접 찾을 수 있게 해 주세요')
    elif half:
        f.note('피격 판정의 폭을 4칸에서 2칸으로 줄이면 겹친 부분이 사라집니다')
    else:
        f.note('붉은 띠와 겹치는 길이는 양쪽 모두 한 칸입니다')
    return f


def spread(t):
    f=Frame('세 방향으로 쏘면 어떤 선택이 남을까?','규칙 변경  ·  가정')
    block(f,779,268,94,427,DANGER)
    f.dot(826,231,R,30)
    cannon(f,471,706)
    for x in (116,471,826):
        f.arrow(471,643,x,276,G,9)
    if t>=cue('15',6,.86):
        f.arrow(864,266,526,648,R)
    once=t>=cue('15',4,.55)
    channel(f,1051,281,[('세 방향 동시 발사',WHITE),
            ('한 발만 가능' if once else '몇 번이고 가능',Y),
            ('지금 쓸까, 남겨 둘까?' if once else '안전한 곳에서도 명중',G)])
    f.note('적에게도 대각선 공격을 준다면?' if t>=cue('15',6,.86) else
           '사격선 밖에서 적을 맞힐 수 있으면 위치를 고르는 부담이 줄어듭니다')
    return f


def reach_pair(s,t,grab):
    f=Frame('사거리만 길어지면 누가 불편해질까?' if s=='16' else '두 번째 탄과 도착 시각',
            'Unity  ·  접근 실험')
    if s=='16':
        sec,tag=stage(s,t,3.6,8.8)
        note=tag+'   ·   두 화면 모두 오른쪽 사람이 왼쪽 사람에게 다가갑니다'
    else:
        elapsed=t-cue(s,2,.17)
        sec=5.7
        note='두 번째 탄이 남아 있는 쪽을 찾아보세요'
        if 0<=elapsed<4.8:
            sec=5.15+elapsed*.25
            note='1/4 속도   ·   오른쪽 화면의 노란 탄은 더 멀리 갑니다'
        elif elapsed>=4.8:
            sec=8.8 if t>=cue(s,4,.61) else 443/60
            note='85프레임 차이   ·   초당 60프레임에서 약 1.42초입니다' if sec==8.8 else '왼쪽이 도착한 순간, 오른쪽에는 아직 간격이 남았습니다'
    raw=grab('reach',sec)
    for i,(x,label) in enumerate(((90,'짧은 사거리  ·  1.2'),(997,'긴 사거리  ·  4.8'))):
        f.text(x+416,236,label,47,(G,Y)[i])
        crop_x=128+832*i
        f.pic(x,317,832,368,raw,(crop_x,388,crop_x+832,756))
        if sec==5.7 and i:
            ring(f,x+437,467,43,Y)
        if sec==3.6:
            f.arrow(x+563,594,x+347,594,G)
        if sec==443/60 or sec==8.8:
            label='접근 중' if i and sec<8.8 else '도착  ·  '+('528프레임' if i else '443프레임')
        else:
            label='공격 간격 1초' if s=='16' else ('두 번째 탄 소멸' if not i else '두 번째 탄 진행 중') if sec==5.7 else '두 번째 공격'
        f.text(x+416,741,label,40)
    f.note(note)
    return f


def last_row(s,t):
    if s=='19':
        f=Frame('총알 아래 끝이 처음 닿는 곳','나고야 쏘기  ·  판정 확대')
        split(f)
        for i,x in enumerate((498,1415)):
            shown=not i or t>=cue(s,3,.38)
            if not shown:
                continue
            f.text(x,222,'한 줄 위' if not i else '맨 아래 줄',48,Y)
            y=303 if not i else 452
            f.dot(x,y,R,32)
            block(f,x-198,515,396,76,SAFE)
            f.d.rectangle((x-198,515,x+198,591),outline=G,width=6)
            f.text(x-229,553,'포대',37,G,'r')
            # Mark the lower end, not the visual center of the bullet.
            start=y+175
            offset=80*progress(t,cue(s,4 if i else 2,.51 if i else .17),2.6)
            f.line(x,start+offset-118,x,start+offset,R,15)
            f.dot(x,start+offset,Y,16)
            ring(f,x,start,28,Y)
            f.text(x+56,start,'첫 위치',31,Y,'l')
            f.text(x,770,'피격 영역을 지남' if not i else '영역 아래에서 시작',40,WHITE)
        f.note('노란 점은 총알의 아래 끝, 초록색 영역은 포대가 맞는 범위입니다')
        return f
    f=Frame('한 줄 더 내려오기 전에' if s=='18' else '사라진 위험과 커진 위험','나고야 쏘기  ·  원리 도식')
    low=s=='20'
    y=532 if low else 295+237*progress(t,cue(s,3,.37),2.5)
    for x in (265,456,647,838,1029):
        f.dot(x,y,R,29)
    f.line(131,728,1150,728,R,6)
    cannon(f,648,659,303)
    if low:
        f.dot(265,260,R,29)
        f.dot(551,260,R,29)
        f.arrow(551,300,551,644,R,9)
        f.dot(647,712,Y,12)
        channel(f,1197,256,[('맨 아래 탄은 통과',G),('위쪽 탄은 여전히 위험',R),('한 줄 남은 바닥',Y)])
    else:
        f.arrow(1117,y-18,1117,711,Y)
        channel(f,1197,256,[('나고야 쏘기',G),('마지막 줄에서 공격',WHITE),('한 줄 더 오면 끝',R)])
    f.note('남은 목숨과 관계없이 바닥에 닿으면 게임이 끝납니다')
    return f


def mario(f,grab,sec,x,y,w):
    h=round(w*1080/1152)
    f.pic(x,y,w,h,grab('nes',sec),(384,0,1536,1080))
    points={34.5:(.905,.82),37:(.393,.82),37.75:(.288,.82),38:(.284,.835),
            38.5:(.498,.834),38.75:(.692,.834),93.48:(.593,.678)}
    if sec in points:
        dx,dy=points[sec]
        ring(f,x+w*dx,y+h*dy,.066*w,Y)


def platform(s,t,grab):
    if s in ('21','25'):
        first=s=='21'
        f=Frame('밟고 나서 남은 한 번의 기회' if first else '한 번 찬 등껍질이 어디까지 갈까?',
                '슈퍼 마리오브라더스  ·  '+('1-1' if first else '1-2'))
        sec,tag=stage(s,t,34.5 if first else 90.4,38.75 if first else 93.48)
        elapsed=max(0.,t-lead(s)-3.7) if tag=='정지' else -1.
        if not first and 0<=elapsed<5.6:
            sec,tag=92.36+.25*elapsed,'1/4 속도'
        mario(f,grab,sec,185,169,672)
        if first:
            labels=['오른쪽에서 오는 적','위를 밟아 등껍질로','한 번 더 다가가서 차기']
            note='발밑을 보고, 그다음에는 등껍질을 따라가세요'
        else:
            labels=['두 마리가 한 줄로','앞쪽 등껍질을 차면','뒤의 적까지 날아갑니다']
            note='연쇄 보너스 규칙   ·   계속 쓰러뜨리면 목숨도 얻을 수 있어요' if t>=cue(s,6,.83) else '뒤에 있던 엉금엉금이 공중으로 튀어 오르는 순간을 보세요'
        f.text(1020,244,tag,42,Y,'l')
        for i,phrase in enumerate(labels):
            if i==0 or sec>=(37.92 if first else 92.92)+.46*(i-1):
                f.text(1020,368+i*132,phrase,50,(WHITE,G,Y)[i],'l')
        if not first and t>=cue(s,5,.61):
            f.text(1020,748,'등껍질로 연속 격파',39,G,'l')
        f.text(960,846,note,39)
        return f
    if s=='22':
        f=Frame('어느 쪽에서 닿느냐가 바뀝니다','슈퍼 마리오브라더스  ·  1-1')
        for j,(stamp,label,n) in enumerate(((34.5,'아직 떨어져 있을 때',1),(37,'옆으로 다가가면',2),(37.75,'위에서 내려오면',4))):
            if t<cue(s,n,(0,.21,.55)[j]):
                continue
            x=101+j*592
            mario(f,grab,stamp,x,239,534)
            f.text(x+267,191,label,40,(WHITE,R,G)[j])
            if j==2:
                f.arrow(x+236,544,x+170,600,G,8)
        f.note('옆에서는 맞을 수 있지만 위에서는 밟을 수 있습니다')
        return f
    if s=='23':
        f=Frame('높이와 방향을 바꿀 수 있는 점프','슈퍼 마리오브라더스  ·  1-1')
        sec=36.75+t*.25 if t<7 else 37.75 if t<cue(s,4,.6) else 38
        mario(f,grab,sec,121,192,640)
        f.text(1361,232,'가능한 착지 위치  ·  예시',39,M)
        for j,(end,label) in enumerate(((1114,'짧게'),(1354,'등 위에'),(1594,'멀리'))):
            if t<cue(s,2,.2)+j*.45:
                continue
            x0,y0=944,534
            for k in range(1,31):
                u=k/30
                x,y=944+(end-944)*u,534+90*u-738*u*(1-u)
                f.line(x0,y0,x,y,G if j==1 else M,8 if j==1 else 4)
                x0,y0=x,y
            f.dot(end,y0,G if j==1 else M,12)
            f.text(end,709,label,39,G if j==1 else M)
        f.line(989,650,1747,650,GRID,5)
        f.note('1/4 속도   ·   공중에서도 좌우로 움직일 수 있어요' if t<7 else '실패할 여지와 조절할 여지가 함께 있습니다')
        return f
    f=Frame('한 번의 성공이 다음 결정을 만듭니다','슈퍼 마리오브라더스  ·  1-1')
    for j,(sec,label,score) in enumerate(((38,'밟기','+100'),(38.5,'등껍질 차기','+500'))):
        x=145+909*j
        if j and t<cue(s,3,.38):
            continue
        mario(f,grab,sec,x,221,550)
        f.text(x+583,398,label,37,WHITE,'l')
        if t>=cue(s,4,.6):
            f.text(x+583,505,score,55,(Y,G)[j],'l')
    f.note('그냥 지나갈 수도 있고, 한 걸음 더 다가가 찰 수도 있습니다')
    return f


def bounce(t):
    f=Frame('앞에 벽이 있다면?','등껍질의 반사  ·  가정')
    u=progress(t,cue('26',3,.35),5.9)
    x=325+1163*(1-abs(1-2*u))
    hero=239+553*min(1,2*u)
    y=601-223*sin(pi*progress(u,.61,.35))
    block(f,1535,235,80,455,M)
    f.line(199,688,1535,688,M)
    block(f,hero-24,y-59,48,143,WHITE)
    f.text(hero,y-112,'나',39)
    f.dot(x,636,Y,47)
    f.arrow(313,239,1497,239,G)
    f.text(955,190,'차고 따라간다',37,G)
    if u>=.5:
        f.arrow(1481,318,988,318,R)
        f.text(1290,390,'다시 돌아온다',39,R)
    f.note('적에서 무기로, 그리고 다시 내가 뛰어넘어야 하는 장애물로')
    return f


def genres(s,t):
    f=Frame('같은 질문을 다른 장르에' if s=='28' else '지금 쓰면 다음에는 무엇이 남을까?',
            '장르별 선택  ·  예시')
    labels=(('대전','큰 공격','빗나간 뒤 빈틈'),('레이싱','더 짧은 길','벽에 붙는 코너'),('낙하 퍼즐','한 번에 지울 줄','줄어드는 빈자리')) if s=='28' else (
            ('역할 수행 게임','즉시 회복','나중에 쓸 약'),('전략 게임','전선의 병력','본진을 지킬 병력'),('카드 게임','지금 내는 강한 패','다음 차례의 선택지'))
    for j,(a,b,c) in enumerate(labels):
        n=(2,3,4)[j] if s=='28' else j+1
        u=progress(t,cue(s,n,(.17,.41,.65)[j] if s=='28' else (0,.22,.42)[j]),1.8)
        if u==0 and j:
            continue
        x=366+594*j
        f.text(x,235,a,45,Y)
        if s=='28':
            if j==0:
                f.dot(x-149,410,G,38)
                f.arrow(x-90,410,x+58,410,G)
                f.dot(x+165,410,R,38)
                if u>.61:
                    f.arrow(x+161,490,x-143,490,R)
            elif j==1:
                for r,color in ((87,GRID),(116,G),(189,M)):
                    f.d.arc((x-r,518-r,x+r,518+r),180,359,fill=color,width=12)
                f.dot(x-114*cos(pi*u),518-114*sin(pi*u),Y,16)
            else:
                for p,h in enumerate((3,4,1,0,4,2)):
                    for k in range(min(h,1+round(3*u))):
                        block(f,x-159+54*p,495-51*k,49,46,G)
                f.line(x-179,325,x+179,325,R)
        elif j==0:
            f.line(x-165,441,x+165,441,GRID,66)
            f.line(x-165,441,x-73+238*u,441,G,66)
            f.text(x,356,'약 1개' if u<.5 else '남은 약 0개',35)
        elif j==1:
            f.d.rectangle((x-215,330,x-70,527),outline=M,width=6)
            for k in range(4):
                f.dot(x-166+(k%2)*53+290*u,390+(k//2)*74,G,20)
        else:
            for k in range(3):
                dx=x-152+k*105
                top=376-(76*u if k==2 else 0)
                f.d.rectangle((dx,top,dx+84,top+139),outline=Y if k==2 else M,width=7)
        f.text(x,615,b,44,G)
        f.text(x,697,c,40,R)
    f.note('얻으려는 것과 감수해야 하는 것을 같이 보세요' if s=='28' else '지금 이걸 얻으려면 어떤 기회를 넘겨줘야 할까요?')
    return f


def castle(s,t,grab):
    f=Frame('쉬면서 생기는 재미' if s=='30' else '발판 끝에 딱 맞춰 뛰지 않아도','별의 커비  ·  게임보이')
    a,b,labels=(5.85,11.5,('음악에 귀 기울이기','다음 방을 구경하기')) if s=='30' else (114.5,116.9,('입구에서 출발','몸을 부풀려 날기'))
    sec,tag=stage(s,t,a,b)
    if tag=='정지':
        for i,stamp in enumerate((a,b)):
            x=186+i*896
            f.pic(x,190,636,572,grab('kirby',stamp),(0,0,1200,1080))
            f.text(x+318,827,labels[i],43,(WHITE,G)[i])
    else:
        f.pic(172,163,757,681,grab('kirby',sec),(0,0,1200,1080))
        channel(f,1073,315,[(tag,Y),(labels[0],WHITE),(labels[1],G)])
    return f


def checklist(t,grab):
    f=Frame('내 게임의 한 장면을 멈춰 보세요','설계 점검')
    mario(f,grab,37.75,108,216,541)
    f.text(377,779,'무엇을 얻을까?',43,G)
    if t>=cue('32',3,.38):
        kart(f,grab,112.85,696,311,530)
        f.text(962,779,'무엇을 잃을까?',43,R)
    if t>=cue('32',4,.6):
        f.pic(1272,340,538,238,grab('reach',5.7),(960,388,1792,756))
        f.text(1541,779,'어떻게 줄일까?',43,Y)
    return f


def render(scene,progress,grab):
    full=REFERENCE_SECONDS[scene]
    t=min(round(full*progress*60)/60,full-1/60)
    if scene in ('01','02','27'):
        f=race(scene,t,grab)
    elif scene in ('03','04','05','06'):
        f=field(scene,t)
    elif scene in ('08','14'):
        f=cover(scene,t)
    elif scene in ('10','11','12','13','33'):
        f=range_demo(scene,t)
    elif scene in ('16','17'):
        f=reach_pair(scene,t,grab)
    elif scene in ('18','19','20'):
        f=last_row(scene,t)
    elif scene in ('21','22','23','24','25'):
        f=platform(scene,t,grab)
    elif scene in ('28','29'):
        f=genres(scene,t)
    elif scene in ('30','31'):
        f=castle(scene,t,grab)
    elif scene=='32':
        f=checklist(t,grab)
    else:
        f={'07':terms,'09':trail,'15':spread,'26':bounce}[scene](t)
    return f.im
