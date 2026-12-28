"""TM08. How a salary buys time, and how a teammate can give that time back."""
from early import BG, G, GRID, M, R, WHITE, Y, Frame

REFERENCE_SECONDS = {f'{i:02d}': s for i,s in enumerate(
    [23,22,22,20,22,23,24,25,23,22,25,25,26,10],1)}
CUE_FRAMES = {}
FULL=(0,0,1920,1080)
LANES=(0,268,1920,740)
PROMPT=(392,850,1528,1077)


def audio_windows(scene):
    return ()


def cue(s,n):
    starts=CUE_FRAMES.get(s,())
    if len(starts)>=n:
        return starts[n-1]/60
    return REFERENCE_SECONDS[s]*(n-1)/(2 if s=='14' else 5)


def label(f,x,y,text,c=G):
    f.text(x,y,text,40,c,'l')


def row(f,y,left,right,c=WHITE,at=115,end=1805):
    f.text(at,y,left,43,M,'l')
    f.text(end,y,right,46,c,'r')
    f.line(at,y+63,end,y+63,GRID,3)


def prompt(f,raw,y):
    f.pic(115,y,964,193,raw,PROMPT)


def hammer(t,grab):
    f=Frame('누가 이 안내를 쓴 사람의 월급을 줄까요?','페이퍼 마리오 1000년의 문')
    if t<4.85:
        stamp,rate=11.35+t,'기본 속도'
    elif t<10.1:
        stamp,rate=13.9+(t-4.85)*.4,'0.4배속'
    else:
        stamp,rate=15.8,'정지 화면'
    f.pic(86,174,1232,693,grab('paper',stamp),FULL)
    label(f,1370,256,rate,M)
    label(f,1370,386,'스틱을 왼쪽으로')
    label(f,1370,476,'별이 켜지면 놓기',Y)
    if 13.9<=stamp<=16.0:
        f.dot(86+round(.55*1232),174+round(.205*693),Y,69,True)
    if t>=cue('01',3):
        f.line(1370,552,1820,552)
        label(f,1370,641,'안내 한 줄도',WHITE)
        label(f,1370,719,'출시 전의 일',WHITE)
    return f


def salary(t,grab):
    f=Frame('만드는 한 달을 누가 부담할까요?','생활비와 제작비')
    f.text(118,225,'출시 전',42,M,'l')
    f.arrow(323,226,1482,226,M)
    f.text(1632,225,'판매 시작',42,Y)
    for i,(a,b,c) in enumerate([('혼자 제작','내 저축','한 달 생활비'),('사내 제작','회사 자금','한 달 급여')]):
        y=370+182*i
        if i and t<cue('02',3):
            continue
        f.text(117,y,a,46,G if i else WHITE,'l')
        f.text(650,y,b,46)
        f.arrow(810,y,970,y)
        f.text(1193,y,c,46)
    f.line(1490,290,1490,653)
    f.text(1655,456,'첫 판매',52,Y)
    f.pic(118,687,760,152,grab('paper',14),PROMPT)
    label(f,981,767,'판매를 시작하기 전부터 필요한 안내',M)
    return f


def bonus(t,grab):
    f=Frame('판매량이 오르면 기본급도 같이 오를까요?','채용 안내에서 확인할 것')
    f.pic(90,232,796,448,grab('paper',33),FULL)
    f.text(488,753,'게임의 점수처럼 바로 오를까?',40,Y)
    if t>=cue('03',2):
        label(f,976,256,'기본급',G)
        f.text(976,343,'약정한 급여',51,WHITE,'l')
    if t>=cue('03',3):
        f.line(976,420,1825,420)
        label(f,976,492,'상여  ·  일본 닌텐도 신입 채용 예시',G)
        f.text(976,602,'평가와 회사 실적 등에 따라 변동',45,WHITE,'l')
        label(f,976,734,'확인할 문서  /  보수와 상여 기준',M)
    return f


def costs(t,grab):
    f=Frame('정산액 4천만 원이면 얼마가 남을까요?','가상 회사  ·  단위 만 원')
    f.text(115,258,'출시까지 쓴 돈',44,M,'l')
    cost=[('개발비  3,000',900,G),('광고  1,000',300,Y),('운영  1,000',300,WHITE)]
    x=115
    for i,(title,w,c) in enumerate(cost):
        f.d.rectangle((x,315,x+w-4,439),outline=GRID,width=4)
        f.text(x+w//2,375,title.split()[0],41,M)
        if t>=cue('04',2+int(i>0)):
            f.d.rectangle((x,315,x+w-4,439),fill=c)
            f.text(x+w//2,375,title,41,BG)
        x+=w
    if t>=cue('04',2):
        f.text(565,476,'직원 급여 포함',36,M)
    if t>=cue('04',3):
        f.text(1805,376,'5,000',51,WHITE,'r')
    if t>=cue('04',4):
        f.text(115,563,'회사가 받은 돈',44,M,'l')
        f.d.rectangle((115,621,1311,740),fill=GRID)
        f.text(710,680,'정산액  4,000',46)
    if t>=cue('04',5):
        f.d.rectangle((1316,621,1610,740),outline=R,width=6)
        f.text(1463,680,'–1,000',48,R)
        f.note('비용보다 천만 원이 모자랍니다')
    return f


def encounter(t,grab):
    f=Frame('전투가 문제였을까요?','페이퍼 마리오 1000년의 문  ·  관찰')
    elapsed=t-min(cue('05',2),max(0,REFERENCE_SECONDS['05']-7))
    stamp=7 if elapsed<0 else 25+elapsed if elapsed<6.7 else 29
    f.pic(86,176,1216,684,grab('paper',stamp),FULL)
    label(f,1353,290,'상점에서 발견',M)
    f.arrow(1372,355,1372,425,M)
    label(f,1353,493,'직접 플레이',G)
    f.arrow(1372,550,1372,627,G)
    label(f,1353,698,'전투를 평가',Y)
    if t>=cue('05',4):
        f.text(1742,290,'?',61,R)
    return f


def shoppers(t,grab):
    f=Frame('어디에서 발길을 돌렸을까요?','가상 고객 두 사람')
    label(f,114,228,'체험판을 해 본 손님')
    f.pic(114,299,696,392,grab('paper',15.15),FULL)
    if t>=cue('06',2):
        f.text(462,770,'“언제 손을 떼야 하죠?”',44,Y)
    f.line(949,220,949,805)
    if t>=cue('06',3):
        label(f,1034,228,'제목을 처음 듣는 손님')
        f.text(1034,394,'“그 게임이 나왔어요?”',48,WHITE,'l')
    if t>=cue('06',4):
        label(f,1034,536,'플레이하는 기종',M)
        label(f,1034,630,'같은 주에 나온 다른 게임',M)
    if t>=cue('06',5):
        f.text(1034,770,'어떻게 알릴까?',44,Y,'l')
    return f


def reserves(t,grab):
    f=Frame('다음 작품을 시작할 돈','가상 회사  ·  단위 만 원')
    f.text(753,226,'0',41,M)
    f.line(753,265,753,705,M,4)
    for i,(name,value,color,show) in enumerate([
        ('첫 작품',-1000,R,1),('옆 팀 작품',3000,G,4),('두 작품 합계',2000,Y,5)]):
        if t<cue('07',show):
            continue
        y=334+151*i
        x=753+round(value*.26)
        f.text(116,y,name,45,WHITE,'l')
        f.d.rectangle((min(x,753),y-32,max(x,753),y+32),fill=color)
        f.text(1800,y,f'{value:+,}',50,color,'r')
    f.note('이미 지급한 급여는 첫 작품 개발비에 포함' if t<cue('07',5)
           else '두 작품의 비용을 뺀 뒤 남은 이천만 원')
    return f


def setup(t,grab):
    f=Frame('새 팀이 첫날부터 일하려면','작업을 준비하는 사람들')
    for i,(title,task) in enumerate([
        ('공간과 장비','사무 공간과 컴퓨터 마련'),('채용과 교육','신입 교육  ·  도구 사용권'),
        ('판매와 홍보','퍼블리셔와 업무 범위 조율')],2):
        if t>=cue('08',i) or i==2:
            row(f,250+(i-2)*132,title,task,Y if i==4 else WHITE)
    if t>=cue('08',5):
        prompt(f,grab('paper',14),626)
        label(f,1185,674,'현지화')
        label(f,1185,770,'어떻게 옮길까요?',WHITE)
    return f


def wording(t,grab):
    f=Frame('왼쪽으로 기울인 다음엔요?','영문판 관찰  ·  설명용 번역')
    elapsed=t-min(cue('09',3),max(0,REFERENCE_SECONDS['09']-7))
    stamp=14 if elapsed<0 else 13.9+.35*elapsed if elapsed<2.2/.35 else 15.8
    f.pic(115,184,964,419,grab('paper',stamp),(0,80,1920,915))
    prompt(f,grab('paper',14),633)
    label(f,1163,289,'방향',M)
    f.text(1163,379,'왼쪽으로 기울이세요',47,WHITE,'l')
    f.line(1163,473,1805,473)
    if t>=cue('09',3):
        label(f,1163,559,'손을 떼는 시점',M)
    if t>=cue('09',4):
        f.text(1163,659,'별이 켜지면 놓으세요',47,Y,'l')
    return f


def demo(t,grab):
    f=Frame('스틱을 끝까지 미세요','별도 Unity 시연  ·  대시 안내 초안')
    elapsed=t-min(cue('10',2),max(0,REFERENCE_SECONDS['10']-10.2))
    stamp=1.1+max(elapsed,0) if elapsed<10.15 else 5.5
    f.pic(86,275,1748,430,grab('stick',stamp),LANES)
    for x,w,c in ((523,'천천히',G),(1397,'빠르게',Y)):
        f.text(x,216,w,42,c)
    if t>=cue('10',5):
        for x,c in ((523,G),(1397,Y)):
            f.dot(x,342,c,64,True)
        f.note('캐릭터 위의 점은 언제 끝에 닿았을까요?')
    else:
        f.note('둘 다 끝까지 밀면 둘 다 달릴까요?')
    return f


def words(t,grab):
    f=Frame('남겨야 할 단어 하나','Unity  ·  가상 번역 회의')
    stop=t>=2.7/.45
    stamp=5.5 if stop else 2.2+t*.45
    f.text(475,222,'천천히  ·  걷기',42,G)
    f.text(1429,222,'빠르게  ·  대시',42,Y)
    raw=grab('stick',stamp)
    for i,x in enumerate((480,1440)):
        f.pic(120+945*i,269,735,403,raw,(x-410,268,x+410,718))
    # Record the first fully tilted frame independently of dash onset.
    # The right dash begins at frame 157, before the stick reaches 1.0.
    n=int(stamp*60+1e-6)
    if not stop or t<cue('11',4):
        for x,at,color in ((487,265,G),(1432,160,Y)):
            label=('입력 전' if n<145 else '미는 중') if n<at else f'끝에 도착   ·   {at}프레임'
            f.text(x,728,label,39,color if n>=at else M)
        if n<265:
            f.note('0.45배속   ·   두 점이 오른쪽 끝에 닿는 순서를 보세요.')
        elif not stop:
            f.note('0.45배속   ·   오른쪽이 105프레임 먼저 끝에 닿습니다.')
        else:
            f.note('같은 끝 위치   ·   오른쪽이 1.75초 먼저 도착')
    else:
        f.text(960,728,'대시     스틱을 빠르게 미세요',51,Y)
        f.text(960,824,'처음 보는 사람도 달릴 수 있을까?',40,M)
    return f


def handoff(t,grab):
    f=Frame('회의 대신 같이 볼 자료','가상 번역표  ·  대시 안내')
    stamp=3.5 if t<cue('12',3) else 5.5
    f.pic(112,183,1696,417,grab('stick',stamp),LANES)
    label(f,112,660,'두 동작의 차이')
    f.text(604,660,'끝까지 미는 속도',44,WHITE,'l')
    if t>=cue('12',3):
        label(f,112,750,'안내 수정안')
        f.text(604,750,'스틱을 빠르게 미세요',44,Y,'l')
    if t>=cue('12',4):
        label(f,112,836,'확인 요청')
        f.text(604,836,'시험판 03에서 첫 대시 확인',44,WHITE,'l')
    return f


def teammate(t,grab):
    f=Frame('동료에게 한 장면을 보낸다면','조작 안내 두 가지')
    f.text(500,229,'해머  ·  페이퍼 마리오',41,G)
    f.text(1420,229,'대시  ·  별도 Unity 시연',41,G)
    f.pic(96,304,808,455,grab('paper',15.15),FULL)
    f.pic(1016,304,808,199,grab('stick',3.5),LANES)
    f.text(1420,649,'스틱을 빠르게 미세요',44,Y)
    f.text(500,822,'언제 놓을까?',42)
    f.text(1420,822,'얼마나 빨리 밀까?',42)
    return f


def recap(t,grab):
    f=Frame('함께 일할 수 있는 조건','회사와 동료')
    label(f,126,259,'회사')
    f.text(126,355,'여러 작품의 위험을 나눠',47,WHITE,'l')
    f.text(126,447,'일할 시간을 마련합니다',47,Y,'l')
    f.pic(896,242,928,228,grab('stick',5.5),LANES)
    f.line(126,578,1824,578)
    label(f,126,703,'동료')
    f.text(975,703,'판단에 필요한 장면을 공유해 시간을 살립니다',48)
    return f


ROUTES=(hammer,salary,bonus,costs,encounter,shoppers,reserves,setup,wording,
        demo,words,handoff,teammate,recap)


def render(scene,progress,grab):
    full=REFERENCE_SECONDS[scene]
    t=min(round(full*progress*60)/60,full-1/60)
    return ROUTES[int(scene)-1](t,grab).im
