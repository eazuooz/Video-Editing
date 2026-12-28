"""TM06. One internal report, from an unexplained screenshot to tomorrow's test."""
from early import BG, G, GRID, M, R, WHITE, Y, Frame

REFERENCE_SECONDS = {f'{i:02d}': sec for i,sec in enumerate(
    [15,20,22,23,21,21,19,21,21,22,22,21,23,21,10],1)}
CUE_FRAMES = {}
FULL = (0,0,1920,1080)
# The right crop overlaps the earlier tutorial caption below the platform.
DROP = ((521,295,940,822),(1317,295,1736,822))
WALK = ((232,299,802,727),(1023,299,1593,727))


def cue(s,n):
    frames=CUE_FRAMES.get(s,())
    if len(frames)>=n:
        return frames[n-1]/60
    return REFERENCE_SECONDS[s]*(n-1)/{'01':4,'04':6,'15':2}.get(s,5)


def since(s,t,n,span,offset=0.):
    return t-max(0.,min(cue(s,n)+offset,REFERENCE_SECONDS[s]-span-.5))


def audio_windows(scene):
    return ()


def player(f,raw,j,x,y,w):
    scale=w/419
    f.pic(x,y,w,round(527*scale),raw,DROP[j])
    if j:
        # Clear only the old text at source x=1317..1507, y=633..720.
        f.d.rectangle((x,round(y+338*scale),round(x+190*scale),round(y+425*scale)),fill='black')


def spread(f,raw,x,y,w):
    half=(w-8)//2
    for j in range(2):
        player(f,raw,j,x+j*(half+8),y,half)


def entry(f,y,label,body,c=G,x=924):
    f.text(x,y,label,39,c,'l')
    f.text(x+226,y,body,41,WHITE,'l')
    f.line(x,y+65,1810,y+65,GRID,4)


def ring(f,x,y,r,c=Y):
    f.dot(x,y,BG,r+4,True)
    f.dot(x,y,c,r,True)


def yesterday(t,grab):
    f=Frame('고쳤는데 왜 또 고쳐 달라고 할까요?','팀 일지  ·  수정 전')
    f.text(110,318,'어제 쓴 문장',40,M,'l')
    f.text(110,444,'발판 낙하 문제 수정 완료',55,Y,'l')
    f.line(110,530,880,530)
    if t>=cue('01',2):
        spread(f,grab('hold',5.5),1053,197,732)
        f.text(1419,715,'동료가 보낸 사진',38,M)
    if t>=cue('01',3):
        f.text(110,638,'오른쪽은 왜 떨어져요?',46,R,'l')
    if t>=cue('01',4):
        f.note('빠진 정보가 하나 있습니다.')
    return f


def inputs(t,grab):
    # DS08/08: t=2 starts the simulated outward input. The shared edge
    # protection expires at t=4.2, before the right actor falls on frame 253.
    i=round(t*60)
    if i < 3*237:
        n=111+i%237
        tag=f'기본 속도  {i//237+1}/3'
    elif i < 3*237+174:
        n=240+(i-3*237)//2
        tag='0.5배속   ·   발판 끝'
    else:
        n=330
        tag='정지'
    stamp=n/60
    f=Frame('얼마나 오래 눌렀나요?','유니티  ·  '+tag)
    if i>=3*237+174:
        for j,(s,caption) in enumerate([(3.4,'잠깐 멈출 때'),(5.5,'계속 눌렀을 때')]):
            x=124+906*j
            f.text(x+377,212,caption,42,(M,Y)[j])
            spread(f,grab('hold',s),x,272,754)
        f.note('시연 설정   ·   왼쪽은 0.45초만, 오른쪽은 계속 눌렀습니다.')
        return f
    raw=grab('hold',stamp)
    for j in range(2):
        x=261+910*j
        player(f,raw,j,x+16,244,366)
        f.text(x+199,210,('짧게 누른 뒤 놓기','같은 방향으로 계속 누르기')[j],42,(G,Y)[j])
        if i>=237:
            # Start showing the controls after one clean pass. The bars show
            # command duration, not how far the character traveled.
            held=max(0,min(n-120,27 if j==0 else 228))
            down=n>=120 and (j==1 or n<147)
            color=(G,Y)[j] if down else M
            f.line(x-36,725,x+434,725,GRID,11)
            if held:
                f.line(x-36,725,x-36+round(470*held/228),725,color,11)
            f.text(x+199,770,'입력 전' if n<120 else '누르는 중' if down else '0.45초 뒤 놓음',36,color)
    f.line(925,189,925,738,GRID,4)
    if stamp>=5.25:
        f.note('왼쪽은 위에 남고, 오른쪽은 아래에 도착합니다.')
    elif stamp>=253/60:
        f.note('오른쪽만 발판 밖으로 이동')
    elif n>=134:
        f.note('둘 다 발판 끝에서 멈춥니다.')
    else:
        f.note('같은 위치에서 같은 쪽으로 출발')
    return f


def habit(t,grab):
    f=Frame('일한 날마다 맨 위에 올린 사진','팀 내부 일지  ·  자체 사진으로 재구성')
    spread(f,grab('hold',5.5),107,200,810)
    f.text(512,777,'오늘의 한 장',39,G)
    f.text(1032,264,'스매시브라더스 개발 사례',43,Y,'l')
    steps=[('작업한 날에 기록',2),('내부에 오늘의 화면 공유',4),('이후 팬들과 사진 공유',5)]
    for i,(label,n) in enumerate(steps):
        if t<cue('03',n):
            continue
        y=413+i*148
        f.dot(1052,y,(G,G,Y)[i],12)
        if i:
            f.line(1052,y-128,1052,y-20,GRID,5)
        f.text(1100,y,label,41,WHITE,'l')
    return f


def outline(t,grab):
    f=Frame('사진 아래에 무엇을 적을까요?','하루 3~5개 주제  ·  오늘의 일지')
    spread(f,grab('hold',5.5),106,224,798)
    for j,(label,body) in enumerate([('소식','오늘 아침 시험판으로 확인'),
                                      ('결과','짧게 누르면 위에 정지'),
                                      ('','계속 누르면 아래로 이동'),
                                      ('확인 요청','대각선이라면 어떻게 될까?')]):
        if t>=cue('04',(3,4,4,5)[j]):
            entry(f,259+j*137,label,body,Y if j==3 else G,971)
    if t>=cue('04',6):
        f.note('확인한 항목에 바로 댓글을 남깁니다.')
    return f


def welcome(t,grab):
    dt=since('05',t,2,3.35)
    active=0<=dt<3.35
    stamp=2.2+dt if active else 3.4 if dt<0 else 5.5
    f=Frame('새로 온 디렉터의 부탁','가상 대화  ·  '+('유니티 기본 속도' if active else '유니티 정지'))
    spread(f,grab('hold',stamp),102,215,823)
    f.text(1023,263,'떨어지지 않게 해 주세요.',46,Y,'l')
    if dt>=0:
        f.text(1023,395,'내려갈 길까지 막을까요?',41,M,'l')
    if t>=cue('05',4):
        f.line(1023,483,1804,483)
        f.text(1023,572,'방향을 살짝 잘못 눌렀더니',41,WHITE,'l')
        f.text(1023,663,'세 번이나 떨어졌어요.',45,G,'l')
    if t>=cue('05',5):
        f.note('줄이고 싶은 실수가 무엇인지 보입니다.')
    return f


def version(t,grab):
    latest=t>=cue('06',3)
    f=Frame('어느 시험판을 받았나요?','팀 일지 예시  ·  '+('상단 고정' if latest else '받은 편지'))
    if latest:
        f.text(105,247,'오늘은 아침에 올린 새 시험판을 써 주세요.',49,Y,'l')
        spread(f,grab('hold',5.5),104,345,656)
        entry(f,425,'바뀐 점','발판 끝에서 멈추는 조건')
        entry(f,614,'새 답글','대각선 확인은 내일 아침',Y)
    else:
        for i,title in enumerate(['회의실 예약','시험판 업데이트','촬영 시간 변경','지난 회의 자료']):
            y=280+i*147
            f.text(115,y,'팀 메일',36,M,'l')
            f.text(404,y,title,43,Y if i==1 else WHITE,'l')
            f.line(112,y+63,869,y+63)
        spread(f,grab('hold',3.4),1030,239,735)
        f.text(1398,779,'어느 버전에서 본 결과일까?',38,M)
    return f


def five(t,grab):
    f=Frame('다섯 시에 접속이 몰린 이유','스매시브라더스  ·  내부 발표 일화 재구성')
    f.text(469,407,'오후 5시' if t>=cue('07',2) else '개발팀',79,Y)
    f.text(469,558,'다음 참전 캐릭터 발표',45)
    for i in range(5):
        y=252+i*116
        f.dot(875,y,G,12)
        end=1230 if t>=cue('07',4) else 1035
        f.line(899,y,end,486,G if t>=cue('07',4) else GRID,5)
    f.text(1528,404,'세피로스' if t>=cue('07',3) else '오늘의 일지',55,G)
    if t>=cue('07',4):
        f.text(1528,557,'접속 집중으로 중단',41,R)
        f.note('개발팀 안에서 공유한 소식이었습니다.')
    return f


def missing(t,grab):
    f=Frame('직접 써 보니 비어 있던 한 칸','내일 시험할 규칙  ·  예시')
    f.pic(109,266,737,553,grab('slide',1.95),WALK[0])
    f.arrow(377,573,573,378,Y,11)
    entry(f,289,'입력','바깥쪽과 앞쪽을 함께')
    if t<cue('08',4):
        entry(f,491,'기대 동작','아직 정하지 않음',R)
    else:
        entry(f,491,'경계 밖','나가지 않게 막기',Y)
        entry(f,671,'경계 방향','따라 걷기')
    return f


def games(s,t,grab):
    pup=s=='10'
    dt=t if pup else since(s,t,2,7.7,.22)
    key='pup' if pup else 'corridor'
    live=0<=dt<(6.9 if pup else 7.7)
    stamp=(32.3 if pup else 11.2)+dt if live else (
        34.2 if pup and t<cue(s,3) else 37.2 if pup else 12 if dt<0 else 15.4)
    tag='루이지 맨션 3  ·  '+('기본 속도' if live else '정지')
    f=Frame('같은 장면에 달린 다른 댓글' if pup else '어디를 먼저 보셨어요?',tag)
    f.pic(86,180,1216,684,grab(key,stamp),FULL)
    if pup:
        if t>=cue(s,3) and not live:
            ring(f,536,610,86,R)
            f.text(1571,352,'동료의 댓글 예시',38,M)
            f.text(1571,488,'빨간 목줄이',49,R)
            f.text(1571,585,'먼저 보였어요.',42)
        else:
            f.text(1571,406,'손전등 옆에',41)
            f.text(1571,516,'유랑아지',52,G)
    else:
        f.text(1571,374,'오늘의 게임 감상',38,M)
        f.text(1571,503,'손전등 빛',45,Y)
        f.text(1571,625,'킹부끄',45,G)
        if not live and dt>=0:
            ring(f,1147,506,134,G)
    return f


def photo(t,grab):
    dt=since('11',t,3,2.3,-.55)
    f=Frame('어느 사진에서 차이가 보이나요?','유니티  ·  '+('기본 속도' if 0<=dt<2.3 else '정지'))
    spread(f,grab('hold',3.4),108,255,760)
    f.text(488,208,'둘 다 멈춘 순간',41,M)
    if dt>=0:
        spread(f,grab('hold',3.35+dt if dt<2.3 else 5.5),1052,255,760)
        f.text(1432,208,'오른쪽의 이동 결과',41,Y)
    if dt>=2.3:
        f.note('아래쪽 발판을 만든 동료도 결과를 볼 수 있습니다.')
    return f


def assign(t,grab):
    f=Frame('동료가 내일 바로 해 볼 수 있게','팀 일지  ·  확인 요청')
    f.pic(95,262,743,558,grab('slide',1.95),WALK[0])
    if t>=cue('12',3):
        f.arrow(372,566,571,371,Y,11)
    for i,(n,label,body) in enumerate([(1,'담당','내일 아침 테스트 담당자'),
                                       (2,'시작','새 시험판  ·  발판 오른쪽 끝'),
                                       (3,'입력','바깥쪽과 앞쪽을 함께'),
                                       (3,'기대','발판을 따라 걷기'),
                                       (4,'멈춘다면','입력 방향과 사진으로 답장')]):
        if t>=cue('12',n):
            entry(f,222+i*144,label,body,Y if i==2 else G)
    return f


def reply(t,grab):
    dt=since('13',t,2,6.7,-.3)
    active=0<=dt<6.7
    stamp=1.95+dt if active else 1.95 if dt<0 else 8.45
    f=Frame('한 방향만 막으면 어떻게 될까요?','유니티  ·  '+('기본 속도' if active else '정지'))
    raw=grab('slide',stamp)
    for j,crop in enumerate(WALK):
        x=102+906*j
        f.text(x+400,218,('움직임 전체 차단','바깥쪽만 차단')[j],43,(M,G)[j])
        f.pic(x+80,267,640,481,raw,crop)
    f.line(956,188,956,750,GRID,4)
    if dt>=6.7:
        f.arrow(1520,677,1520,550,G)
        f.note('답글 예시   오른쪽 방식으로 가장자리를 따라 걸을 수 있었습니다.')
    else:
        f.note('양쪽에 같은 대각선 이동을 요청했습니다.')
    return f


def board(t,grab):
    f=Frame('오늘 확인한 일과 내일 논의할 일','일지와 의견 게시판  ·  예시')
    f.text(488,224,'오늘의 댓글',42,G)
    f.pic(129,291,717,397,grab('slide',8.45),(1034,298,1668,649))
    f.text(488,783,'확인  ·  가장자리를 따라 이동',40)
    if t>=cue('14',2):
        f.text(1426,224,'의견 게시판' if t>=cue('14',3) else '동료의 제안',42,Y)
        f.pic(1067,291,717,397,grab('hold',3.4),(187,285,821,636))
        f.text(1426,783,'제안  ·  끝에서 멈출 수 있는 선택지',40)
    return f


def recap(t,grab):
    f=Frame('내일 아침 동료가 읽는다면','한 줄에서 실행 가능한 일지로')
    f.text(483,235,'수정 전',42,M)
    f.text(483,463,'발판 낙하 문제 수정 완료',47)
    f.text(483,626,'어떤 조건에서?',40,R)
    f.arrow(846,479,984,479,G,9)
    spread(f,grab('hold',5.5),1175,179,461)
    f.text(1405,536,'짧은 입력은 정지  ·  계속 누르면 낙하',41,Y)
    f.text(1405,639,'내일 테스트 담당자에게',39,G)
    f.text(1405,742,'오른쪽 끝에서 대각선 이동 확인',41)
    return f


ROUTES={'01':yesterday,'02':inputs,'03':habit,'04':outline,'05':welcome,'06':version,
        '07':five,'08':missing,'11':photo,'12':assign,'13':reply,'14':board,'15':recap}


def render(scene,progress,grab):
    full=REFERENCE_SECONDS[scene]
    t=min(round(full*progress*60)/60,full-1/60)
    if scene in ('09','10'):
        return games(scene,t,grab).im
    return ROUTES[scene](t,grab).im
