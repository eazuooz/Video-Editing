"""GE19. All leaderboard entries and matchmaking examples are fictional."""
from early import BG, G, GRID, M, R, WHITE, Y, Frame

REFERENCE_SECONDS = {f'{i:02d}': sec for i,sec in enumerate(
    [20,20,21,23,28,23,24,25,24,25,23,25,10],1)}
CUE_FRAMES = {}
FULL = (0,0,1920,1080)
SCORE = (45,38,572,120)
PLACE = (1579,832,1840,1050)
COURSE = (76,369,1844,713)
VIOLET = '#CEB4F5'
WAITING = ((1205,False,0),(1210,True,180),(1260,True,45),(1580,True,42))


def cue(s,n,ratio):
    times = CUE_FRAMES.get(s,())
    return times[n-1]/60 if len(times)>=n else REFERENCE_SECONDS[s]*ratio


def phase(t,s,n,ratio,span,offset=0.):
    start = max(0.,min(cue(s,n,ratio)+offset,REFERENCE_SECONDS[s]-span-1.))
    return t-start


def audio_windows(scene):
    return ()


def score(f,grab,x,y,t=41.6):
    f.pic(x,y,527,82,grab('sonic',t),SCORE)


def run(t,grab):
    result = t>=max(7.5,cue('01',3,.43))
    if not result:
        f = Frame('지금 점수가 얼마나 올랐나요?', '소닉 오리진스  ·  '+('기본 속도' if t<7.5 else '정지'))
        raw = grab('sonic',35+t if t<7.5 else 41.6)
        f.pic(86,206,1088,612,raw,FULL)
        f.text(1518,288,'처음 점수',39,M)
        score(f,grab,1255,345,35.)
        f.arrow(1519,467,1519,544,G)
        f.text(1518,613,'현재 점수',39,G)
        f.pic(1255,676,527,82,raw,SCORE)
    else:
        f = Frame('기록을 깼는데 기분이 달라졌다면?', '가상의 결과 창')
        score(f,grab,697,195)
        f.text(960,373,'개인 최고 기록',48,G)
        f.text(960,505,'800점',95,G)
        if t>=cue('01',4,.62):
            f.line(387,617,1533,617,GRID,4)
            f.text(960,740,'전 세계 10,000등',73,Y)
    return f


def race(t,grab):
    at = min(cue('02',2,.15)+.65,max(0.,REFERENCE_SECONDS['02']-13.2))
    dt = t-at
    moving = 0<=dt<11.5
    f = Frame('한 자리 위에 누가 있을까?', '마리오 카트 8 디럭스  ·  '+('기본 속도' if moving else '정지'))
    if dt<11.5:
        frame = grab('race',68.6+dt if moving else 69.)
        f.pic(86,184,1168,657,frame,FULL)
        f.text(1540,295,'주행 중 순위',46,Y)
        f.pic(1410,397,261,218,frame,PLACE)
        f.text(1540,743,'오른쪽 아래를 보세요',41)
    else:
        for i,(stamp,rank) in enumerate(((69.,3),(73.,2),(79.8,1))):
            x = 391+569*i
            f.pic(x-130,274,261,218,grab('race',stamp),PLACE)
            f.text(x,606,f'{rank}위',63,Y if rank==1 else WHITE)
            if i<2:
                f.arrow(x+210,389,x+350,389,G)
        f.note('한 자리씩 따라가는 목표를 경기 뒤에도 보여 줄 수 있어요')
    return f


def target(t,grab):
    f = Frame('점수 옆에 목표를 붙이면?', '기록표 설계 예시')
    f.pic(86,245,903,508,grab('sonic',41.6),FULL)
    f.text(1424,271,'바로 위 기록',39,M)
    f.text(1424,376,'900점',67,Y)
    f.line(1111,460,1756,460,GRID,4)
    f.text(1424,556,'내 기록  800점',54,G)
    if t>=cue('03',2,.22):
        f.text(1424,705,'100점 차이',64)
    if t>=cue('03',3,.36):
        f.note('다음 판에는 어떤 길로 가 볼까요?')
    return f


def lobby(t):
    f = Frame('실력이 비슷해도 지금 만날 수 있을까?', '가상의 접속 상태')
    offline = t>=cue('04',2,.19)
    slow = t>=cue('04',3,.40)
    for i,(rating,online,latency) in enumerate(WAITING):
        x = 307+438*i
        filtered = (offline and not online) or (slow and latency>80)
        c = M if filtered else G
        f.dot(x,324,c,41)
        f.d.arc((x-89,389,x+89,532),180,360,fill=c,width=21)
        if offline:
            f.text(x,550,'접속 중' if online else '미접속',47,c)
        if slow and online:
            f.text(x,656,f'{latency} ms',49,R if latency>80 else G)
        if filtered:
            f.line(x-87,458,x+84,294,R,10)
    if slow:
        f.note('예시 기준   ·   접속 중이며 통신 지연이 80밀리초 이하인 두 명')
    elif offline:
        f.note('같은 시간에 접속한 사람을 찾습니다')
    else:
        f.note('매치메이킹   ·   함께 겨룰 상대를 연결하는 과정')
    return f


def matching(t):
    f = Frame('얼마나 기다리면 조건을 넓힐까요?', '가상 매치메이킹  ·  실력 점수')
    limits = ((3,.33,25),(4,.47,75),(5,.66,400))
    limit = max((v for n,r,v in limits if t>=cue('05',n,r)),default=0)
    f.text(960,233,'내 점수   1,200',54,Y)
    row = [(r,r-1200) for r,on,lag in WAITING if on and lag<=80]
    if t>=cue('05',2,.17):
        for i,(rating,gap) in enumerate(row):
            y = 394+163*i
            f.text(343,y,f'{rating:,}점',55)
            f.text(767,y,f'{gap}점 차이',47,M)
            f.line(968,y,1540,y,GRID,8)
            f.dot(968+int(572*gap/400),y,WHITE,17)
            if limit:
                accept = gap<=limit
                f.line(968,y+35,968+int(572*limit/400),y+35,G,9)
                f.text(1687,y,'가능' if accept else '대기',43,G if accept else M)
    if limit:
        eligible = sum(gap<=limit for _,gap in row)
        f.line(86,663,1834,663,GRID,4)
        f.text(571,763,f'허용 범위  ±{limit}점',51,Y)
        f.arrow(935,763,1050,763,M)
        f.text(1397,763,f'후보  {eligible}명',54,G)
    return f


def grid(t):
    f = Frame('1,000명 중 400등을 두 방향에서 보면?', '동점 없는 가상 순위')
    after = t>=cue('06',5,.68)
    for n in range(1000):
        i,j = n%40,n//40
        x,y = 131+24*i,206+23*j
        color = G if after and n>399 else (VIOLET if not after and n<399 else GRID)
        if n==399:
            f.dot(x,y,Y,11)
        else:
            f.dot(x,y,color,6)
    f.text(1481,275,'내 순위  400등',50,Y)
    f.line(1143,359,1809,359,GRID,4)
    if not after:
        f.text(1481,482,'내 앞에',47,M)
        f.text(1481,629,'399명',87,VIOLET)
    else:
        f.text(1481,482,'내 뒤에',47,M)
        f.text(1481,629,'600명',87,G)
    f.note('점 하나가 한 사람입니다')
    return f


def power(t,grab):
    dt = t-cue('07',2,.23)
    if dt<6.2:
        f = Frame('피치가 상대하는 쪽을 보세요', '슈퍼 스매시브라더스 얼티밋  ·  CPU전')
        f.pic(86,180,1168,657,grab('duel',27+dt if dt>=0 else 32.),FULL)
        f.text(1539,345,'피치   P1',47,G)
        f.text(1539,488,'대',36,M)
        f.text(1539,630,'러플레   CPU',47,Y)
    else:
        f = Frame('몇 명을 앞섰는지 보면?', '온라인 설명  ·  닌텐도 공식 안내')
        for n,(label,measure,direction,c) in enumerate((('일반 등수','앞에서 몇 등인가','작을수록 좋다',Y),
                                                     ('세계 전투력','얼마나 앞서 있는가','클수록 좋다',G))):
            x = 524+n*876
            f.text(x,257,label,55,c)
            f.text(x,396,measure,46)
            f.arrow(x,483 if n==0 else 636,x,636 if n==0 else 483,c,12)
            f.text(x,740,direction,52,c)
        f.line(960,211,960,772,GRID,4)
        f.note('세계 전투력   ·   같은 모드를 플레이한 사람끼리 비교')
    return f


def pressure(t):
    f = Frame('꼭 세계 1위를 먼저 보여 줘야 할까?', '가상 예시  ·  500만 명 참가')
    f.text(960,237,'전 세계 2,000,000등',55,Y)
    split = 86+round(1748*2000000/5000000)
    f.line(86,432,1834,432,GRID,48)
    f.line(split,432,1834,432,G,48)
    f.line(split,359,split,511,Y,10)
    f.text(split,313,'내 위치',39,Y)
    f.text(102,514,'1위',38,M,'l')
    if t>=cue('08',2,.22):
        f.text(1317,546,'뒤에 300만 명',54,G)
    if t>=cue('08',6,.80):
        f.text(960,699,'나의 최고 기록     +     다음에 따라잡을 기록',50)
    f.note('동점이 없다고 가정한 인원 비교입니다')
    return f


def timing(t,grab):
    dt = phase(t,'09',4,.60,7.1,-6.15)
    elapsed = max(0,round(dt*60))
    stamp = 2+elapsed/60 if elapsed<426 else 520/60
    f = Frame('누가 더 잘 걸었을까요?', '유니티 시연  ·  같은 거리')
    f.pic(86,262,1748,340,grab('speed',stamp),COURSE)
    for x,finish in ((518,400),(1402,229)):
        done = elapsed>=finish
        f.text(x,208,'도착' if done else ('출발 전' if elapsed==0 else '이동 중'),43,G if done else M)
        f.text(x,705,f'{min(elapsed,finish)/60:.2f}초',69,G if done else Y)
    f.note('두 캐릭터가 같은 순간에 출발합니다' if elapsed<400 else '기록만 보면 어떤 차이를 놓칠까요?')
    return f


def rules(t,grab):
    f = Frame('두 기록을 한 줄에 세워도 될까요?', '오른쪽 도착 순간  ·  정지')
    f.pic(86,262,1748,340,grab('speed',349/60),COURSE)
    for x,speed in ((518,'0.60'),(1402,'1.05')):
        f.text(x,207,'초당 '+speed+' 유닛',48,Y)
    if t<cue('10',3,.39):
        f.text(960,720,'서로 다른 속도   →   경기 조건별로 기록 분리',49,G)
    else:
        f.text(478,710,'기록 검증',52,G)
        f.text(478,805,'이 조건에서 가능한가?',41)
        f.arrow(796,749,1124,749,Y)
        f.text(1442,710,'기록 표시',52,G)
        f.text(1442,805,'어떤 기록을 먼저 볼까?',41)
    return f


def vip(t):
    f = Frame('상위권에도 다음 목표가 있어야죠', '스매시브라더스  ·  개념도')
    f.text(443,251,'높은 세계 전투력',48,Y)
    for x in (298,588):
        f.dot(x,442,Y,53)
        f.d.arc((x-94,517,x+94,712),180,360,fill=Y,width=26)
    if t>=cue('11',2,.20):
        f.arrow(793,511,1086,511,G,10)
        f.text(1466,251,'VIP 매치',58,G)
        f.text(1466,341,'Elite Smash',38,M)
        for x in (1260,1672):
            f.dot(x,471,G,53)
            f.d.arc((x-94,544,x+94,739),180,360,fill=G,width=26)
        f.text(1466,525,'VS',53)
    if t>=cue('11',4,.47):
        f.note('새 목표   ·   상위권에 들어가서 비슷한 상대와 겨루기')
    return f


def design(t,grab):
    f = Frame('같은 800점, 다음 판이 궁금한 쪽은?', '가상 결과 창  ·  두 가지 설계')
    score(f,grab,697,194)
    variants = ((520, '세계 1위', '40,000점', '나   800점   ·   10,000등',Y),
                (1400,'개인 최고 기록','800점','다음 목표   900점',G))
    for i,(x,label,points,other,col) in enumerate(variants):
        if t<cue('12',i+2,.17+i*.20):
            continue
        f.text(x,383,label,46,col)
        f.text(x,509,points,74,col)
        f.line(x-345,599,x+345,599,GRID,4)
        f.text(x,680,other,46)
    if t>=cue('12',5,.71):
        f.note('다음 판에 뭘 해 보고 싶어졌나요?')
    return f


def recap(t,grab):
    f = Frame('한 판 더 하고 싶은 순위표', '오늘의 정리')
    f.text(960,237,'실력과 접속 환경으로 상대 찾기',53,Y)
    f.pic(86,324,1748,340,grab('speed',349/60),COURSE)
    f.text(960,705,'같은 조건에서 세운 기록끼리 비교',44,G)
    score(f,grab,268,772)
    f.arrow(864,813,996,813,G)
    f.text(1321,813,'다음 도전   900점',51,Y)
    return f


def render(scene,progress,grab):
    full = REFERENCE_SECONDS[scene]
    t = min(round(full*progress*60)/60,full-1/60)
    diagrams = {'04':lobby,'05':matching,'06':grid,'08':pressure,'11':vip}
    if scene in diagrams:
        return diagrams[scene](t).im
    clips = {'01':run,'02':race,'03':target,'07':power,'09':timing,
             '10':rules,'12':design,'13':recap}
    return clips[scene](t,grab).im
