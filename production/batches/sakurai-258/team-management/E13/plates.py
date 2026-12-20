"""TM13. Decide what the comeback feels like and how the team can deliver it."""
from early import BG, G, GRID, M, R, WHITE, Y, Frame

REFERENCE_SECONDS = {f'{i:02d}': s for i,s in enumerate(
    [20,22,21,21,23,24,23,22,24,25,24,25,24,10],1)}
CUE_FRAMES = {}
FULL=(0,0,1920,1080)
LANES=(81,482,1839,775)
CAR=(106,484,905,774)
RANK=(1506,713,1914,1070)


def audio_windows(scene):
    return ()


def cue(s,n):
    starts=CUE_FRAMES.get(s,())
    if len(starts)>=n:
        return starts[n-1]/60
    return REFERENCE_SECONDS[s]*(n-1)/(2 if s=='14' else 5)


def label(f,x,y,text,c=G,size=42):
    f.text(x,y,text,size,c,'l')


def row(f,y,name,value,c=WHITE):
    label(f,110,y,name,c,45)
    f.text(1780,y,value,45,WHITE,'r')
    f.line(110,y+71,1780,y+71)


def outline(f,x,y,w,h,c=Y):
    for off,color in ((4,BG),(0,c)):
        f.d.rectangle((x-off,y-off,x+w+off,y+h+off),outline=color,width=8)


def top_two(t,grab):
    f=Frame('이 역전, 누구에게 제안할까요?','마리오 카트 8 디럭스')
    if t<9:
        first=t<4.6
        stamp=79.95+t if first else 92.45+(t-4.6)
        f.pic(86,178,1216,684,grab('race',stamp),FULL)
        outline(f,1136,705,146,142)
        if 93.65<=stamp<94.6:
            outline(f,102,192,228,192,G)
        label(f,1360,269,'둘째 바퀴' if first else '약 8초 뒤',M)
        label(f,1360,425,('선두로 주행 중' if stamp<81.65 else '등껍질에 맞은 뒤') if first else '가속할 기회',Y)
        label(f,1360,581,'오른쪽 아래를',WHITE)
        label(f,1360,662,'보세요',WHITE)
    else:
        for i,(stamp,name) in enumerate(((81.86,'등껍질과 충돌'),(83.65,'2위로 밀림'),(95.71,'다시 1위'))):
            x=86+592*i
            raw=grab('race',stamp)
            f.pic(x,191,558,314,raw,FULL)
            f.pic(x+175,524,208,182,raw,RANK)
            f.text(x+279,778,name,44,(M,R,G)[i])
    return f


def decisions(t,grab):
    f=Frame('어떤 결정을 맡고 있을까요?','직무의 경계는 프로젝트마다 달라요')
    f.pic(104,219,768,432,grab('race',94.41),FULL)
    f.text(488,729,'2위  ·  아직 대시버섯을 들고 있을 때',36,M)
    if t>=cue('02',2):
        label(f,952,258,'디렉터',G,46)
        label(f,952,361,'어떻게 따라잡는 재미를 줄까?',WHITE,46)
    if t>=cue('02',3):
        f.line(955,462,1804,462)
        label(f,952,553,'프로듀서',Y,46)
        label(f,952,658,'언제, 누구와 만들어 알릴까?',WHITE,46)
    return f


def pitch(t,grab):
    f=Frame('기획자의 제안  ·  뒤차에 한 번 더 기회를','가상 레이싱 팀')
    f.text(960,244,'게임의 방향을 정하는 감독  ·  디렉터',45,G)
    raw=grab('rule',4)
    f.pic(475,324,970,352,raw,CAR)
    if t>=cue('03',3):
        f.arrow(622,578,1040,578,Y,8)
    if t>=cue('03',4):
        f.text(482,777,'뒤처지면 자동으로 가속',46,M)
    if t>=cue('03',5):
        f.text(1432,777,'쓸 때를 직접 선택',46,Y)
    return f


def choose(t,grab):
    f=Frame('먼저 고를 것  ·  무엇이 재미있어야 할까?','실황에서 찾은 아이디어')
    start=min(cue('04',2),max(0,REFERENCE_SECONDS['04']-8))
    elapsed=t-start
    slow=0<=elapsed<2.6/.35
    stamp=93.65+.35*elapsed if slow else 94.41
    f.pic(85,188,1176,662,grab('race',stamp),FULL)
    if stamp<94.65:
        outline(f,101,200,218,180)
    label(f,1324,274,'0.35배속' if slow else '정지 화면',M)
    label(f,1324,413,'내가 직접 정하는',G)
    label(f,1324,493,'가속의 순간',G,49)
    if t>=cue('04',4):
        label(f,1324,678,'참가 전에 알릴까?',Y,40)
    return f


def briefing(t,grab):
    f=Frame('한 번의 가속을 미리 알릴까요?','별도 Unity 시연  ·  양쪽 모두 한 번 가속')
    start=min(cue('05',3),max(0,REFERENCE_SECONDS['05']-6))
    elapsed=t-start
    if elapsed<0:
        stamp=4
    elif elapsed<5.8:
        stamp=9.85+elapsed
    else:
        stamp=14
    f.text(525,221,'참가 전 규칙 미표시',44,G)
    f.text(1400,221,'부스트 허용 공지',44,Y)
    raw=grab('rule',stamp)
    if elapsed<0:
        f.pic(80,291,1760,447,raw,(80,328,1840,775))
        f.text(960,823,'노란 차가 뒤차입니다',41,M)
    else:
        f.pic(81,445,1758,293,raw,LANES)
        if stamp<12:
            progress='출발'
        elif stamp<13.5:
            progress='노란 차 가속'
        else:
            progress='두 화면 모두 같은 간격'
        f.text(960,352,progress,45,Y)
        if stamp>=13.5:
            f.text(960,818,'차량 중심 간격  3.30  →  2.40    ·    시연 안의 거리 단위',39,M)
    return f


def final_call(t,grab):
    f=Frame('두 지시가 다르면 무엇을 만들까요?','가상 팀 회의  ·  최종 결정')
    for i,(role,choice) in enumerate((('조작 담당','첫 경기에서 발견'),('화면 담당','시작 전에 안내'))):
        x=(473,1446)[i]
        f.text(x,235,role,45,(G,Y)[i])
        if t>=cue('06',i+2):
            f.text(x,341,choice,46)
            f.arrow(x,418,960+(-358 if not i else 358),519,M,6)
    f.pic(643,515,634,230,grab('rule',4),CAR)
    if t>=cue('06',4):
        f.note('이 화면을 누가 확정할까요?' if t<cue('06',5) else '이 팀의 최종 결정  ·  디렉터')
    return f


def staff(t,grab):
    f=Frame('정한 내용을 만들 수 있게 하려면','가상 팀 회의  ·  프로듀서')
    f.pic(104,251,753,273,grab('rule',4),CAR)
    f.text(480,639,'참가 전  ·  가속 규칙 안내',44,G)
    for i,word in enumerate(('기획  ·  안내 문구 정리','구현  ·  경기 전에 표시','시험  ·  처음 온 사람과 확인')):
        y=285+157*i
        if t>=cue('07',min(i+2,4)):
            f.dot(981,y,Y,11)
            label(f,1037,y,word,WHITE,43)
    if t>=cue('07',3):
        f.note('회사와 필요한 예산, 사람, 시간을 조율합니다')
    return f


def cost(t,grab):
    f=Frame('전용 연습 코스를 더 만들까요?','가상 비용  ·  추가 판매량 계산')
    f.text(470,241,'추가 개발비',43,M)
    f.text(1452,241,'추가 판매 한 장당 남는 돈',43,M)
    if t>=cue('08',2):
        f.text(470,378,'1,200,000원',64,Y)
    if t>=cue('08',3):
        f.text(960,375,'÷',68,M)
        f.text(1452,378,'4,000원',64,Y)
    f.line(180,503,1740,503)
    if t>=cue('08',4):
        f.text(960,626,'추가 300장  →  개발비 회수',58,G)
    if t>=cue('08',5):
        f.note('그만큼 더 팔릴 근거가 있을까요?')
    return f


def trailer(t,grab):
    f=Frame('첫 장면을 바꾸면 어떤 이야기가 될까?','가상 소개 영상  ·  실황 발췌')
    start=min(cue('09',4),max(0,REFERENCE_SECONDS['09']-4.9))
    elapsed=t-start
    if elapsed<0:
        f.pic(89,179,1216,684,grab('race',96.4),FULL)
        label(f,1352,301,'한 장면만 보면',M)
        label(f,1352,493,'1위로 주행 중',Y,46)
    else:
        done=elapsed>=4.7
        if done:
            for i,(stamp,title) in enumerate(((83.65,'2위로 밀린 뒤'),(95.71,'다시 선두로'))):
                x=94+i*916
                f.pic(x,222,809,455,grab('race',stamp),FULL)
                f.text(x+404,760,title,46,Y if i else G)
        else:
            stamp=83.25+elapsed if elapsed<1.6 else 93.65+elapsed-1.6
            f.pic(89,179,1216,684,grab('race',stamp),FULL)
            outline(f,1136,705,146,142)
            label(f,1352,301,'순간을 연결하면',M)
            label(f,1352,493,'2위로 밀림' if elapsed<1.6 else '잠시 뒤  ·  재역전',Y)
    return f


def overlap(t,grab):
    f=Frame('누구나 아이디어를 낼 수 있습니다','역할이 겹칠 때')
    label(f,118,263,'디렉터가 홍보를 맡는다면',G)
    if t>=cue('10',3):
        label(f,118,373,'새 캐릭터 공개 영상 연출',WHITE)
    f.line(118,470,840,470)
    if t>=cue('10',4):
        label(f,118,546,'프로듀서가 제안한다면',Y)
        label(f,118,661,'기존 직선을 연습에 쓰기',WHITE)
    f.pic(942,210,855,481,grab('race',84.6),FULL)
    f.text(1368,765,'직선의 형태를 참고한 가상 제안',38,M)
    return f


def clash(t,grab):
    f=Frame('테스트 담당자 한 명, 같은 월요일','가상 제작 일정')
    f.text(960,238,'다음 주 월요일',46,M)
    f.text(474,405,'레이싱 팀',49,G)
    if t>=cue('11',2):
        f.text(1445,405,'다른 게임 팀',49,Y)
    if t>=cue('11',3):
        f.arrow(644,403,801,403,G)
        f.arrow(1265,403,1110,403,Y)
        f.text(960,403,'한 사람',52,R)
    if t>=cue('11',4):
        f.text(474,603,'첫 경기 가속 안내',46)
        f.text(1445,603,'출시 직전 수정 확인',46)
    if t>=cue('11',5):
        f.note('이번 주에 움직일 수 있는 일정을 찾습니다')
    return f


def test(t,grab):
    f=Frame('코스 대신 경험을 지킨다면','가상 시험안  ·  결과는 아직 모릅니다')
    start=min(cue('12',4),max(0,REFERENCE_SECONDS['12']-5))
    if t<start:
        row(f,280,'지킬 것','처음 온 사람도 가속할 순간을 직접 고르기',G)
        if t>=cue('12',3):
            row(f,478,'월요일','다른 게임 출시 직전 점검',M)
            row(f,678,'화요일','기존 코스의 첫 직선에서 시험',Y)
    else:
        stamp=10+t-start if t-start<4.7 else 12
        f.text(960,226,'안내 수정안  ·  부스트를 한 번 쓸 수 있습니다',45,Y)
        f.pic(81,313,1758,293,grab('rule',stamp),LANES)
        f.text(960,700,'질문 1   몇 번 쓸 수 있는지 아나요?',41,G)
        f.text(960,806,'질문 2   실제로 언제 쓰나요?',41)
    return f


def two_answers(t,grab):
    f=Frame('같은 아이디어를 누구에게 어떻게 말할까?','역전의 재미')
    elapsed=t-cue('13',2)
    stamp=93.65+elapsed if 0<=elapsed<3.2 else 94.41
    f.text(497,242,'디렉터에게',45,G)
    f.pic(99,297,796,448,grab('race',stamp),FULL)
    f.text(497,815,'가속할 순간을 직접 선택',41)
    if t>=cue('13',3):
        f.text(1425,242,'프로듀서에게',45,Y)
        f.pic(1027,400,796,289,grab('rule',12),CAR)
        f.text(1425,815,'기존 코스에서 먼저 시험',41)
    return f


def recap(t,grab):
    f=Frame('한 장면을 위한 두 가지 결정','디렉터와 프로듀서')
    f.pic(97,178,608,342,grab('race',94.41),FULL)
    f.pic(97,602,608,221,grab('rule',12),CAR)
    label(f,831,264,'디렉터',G,47)
    label(f,831,389,'무슨 재미를 지킬까?',WHITE,55)
    f.line(831,512,1777,512)
    label(f,831,633,'프로듀서',Y,47)
    label(f,831,756,'누구와 만들어 어떻게 알릴까?',WHITE,53)
    return f


ROUTES=(top_two,decisions,pitch,choose,briefing,final_call,staff,cost,trailer,
        overlap,clash,test,two_answers,recap)


def render(scene,progress,grab):
    full=REFERENCE_SECONDS[scene]
    t=min(round(full*progress*60)/60,full-1/60)
    return ROUTES[int(scene)-1](t,grab).im
