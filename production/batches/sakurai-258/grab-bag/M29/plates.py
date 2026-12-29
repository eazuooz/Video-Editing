from early import CaptureFrame as Frame,G,M,WHITE,Y,GRID,R,BG,ink
from kit import ramp
REFERENCE_SECONDS={f"{i:02}":17 if i!=11 else 10 for i in range(1,12)}
TITLES=["혼자 하는 게임에 상대가 생겼다","한 사람에 화면 하나씩","먼저 실수하면 끝","똑같이 했는데 승자가 바뀐다","골인 대신 버섯 하나","언제 시계를 멈출까?","드래곤 퀘스트로도 한판","한 마리 남았을 때","이긴 순간 다음 게임으로","둘이 해 볼 첫 종목","오늘 밤 친구와 해 볼 약속"]
CUE_FRAMES={}
FULL=(0,0,1920,1080)
def audio_windows(scene):return ()


def race(f,n,k,u):
    if n==3:
        length=min(1,(k+u)/2.32)
        f.text(964,244,'첫 실수로 승부가 갈리는 판',44)
        for i in range(2):
            y=421+i*258
            x=round(423+length*(911 if i==0 else 529))
            f.text(239,y,['친구','나'][i],51,G if i else Y)
            f.line(423,y,1670,y,GRID,11)
            f.line(423,y,x,y,G if i else Y,13)
            f.dot(x,y,G if i else Y,26)
            if not i:
                f.line(1334,y-58,1334,y+58,R,6)
                f.text(1334,y+106,'위험한 지름길' if length<1 else '여기에서 탈락',39,R)
            elif length>=1:f.text(x,y+106,'남은 사람이 승리',44,G)
    else:
        f.text(942,230,'두 사람이 멈춘 순간',43)
        for i in range(2):
            y=433+i*217
            color=G if i else Y
            f.text(205,y,['친구','나'][i],47,color)
            f.line(385,y,1242,y,GRID,9)
            x=1120-i*372
            f.line(385,y,x,y,color,12)
            f.dot(x,y,color,21)
            for j in range(2+i*3):
                f.dot(1389+65*j,y,Y,22,True)
        f.text(797,308,'이동 거리',36,M)
        f.text(1518,308,'동전',36,M)
        if k>=2:
            if k==2:
                f.d.rectangle((340,365,1281,497),outline=Y,width=6)
                result='더 멀리 갔으니 친구의 승리'
            else:
                f.d.rectangle((1335,580,1707,718),outline=G,width=6)
                result='동전을 더 모았으니 나의 승리'
            f.text(943,806,result,46,Y if k==2 else G)

def target(f, x, y, a, color):
    for i in range(3):
        f.dot(x+i*126,y,color if i<a else GRID,43,i>=a)
    if a==3:f.text(x+393,y,'승리',40,color)

def mario(f,n,k,u,t):
    crop=(384,0,1536,1080)
    def still(x,y,w,sec):
        f.pic(x,y,w,round(w*1080/1152),t('nes',sec),crop)
    if n==6:
        still(260,170,664,10.9)
        still(997,170,664,10.21+1.84*min(1,(k+u)/2))
        for i,label in enumerate(['블록 위에 등장','버섯을 따라가면' if k<2 else '획득 뒤 성장']):
            f.text(592+i*737,847,label,42,[Y,G][i])
        if k<2:f.dot(491,525,Y,52,True)
        if k>=2:f.dot(1305,516,G,69,True)
    else:
        if n==1:
            sec=min(10.90,7.13+3.85*u) if k==0 else (10.9 if k==1 else min(11.11,10.9+.13*(k-2+u)))
            msg=['누가 먼저 먹을까?','저 버섯 하나','언제 이겼다고 할까?','첫 버섯 대결'][k]
        elif n==5:
            sec=[5.5,5.5+1.92*u,7.42+2.15*u,9.57+1.34*u][k]
            msg=['작은 목표 하나','같은 시작점','동전 다음은?','벽돌 사이의 블록'][k]
        else:
            sec=5.48+min(6.62,(k+u)*3.32)
            msg=['혼자 하던 첫 무대','첫 버섯 먹기','파티 모드  ·  최대 8명','우리의 첫 종목은?'][k]
        still(238,174,732,sec)
        f.text(1371,330,'첫 스테이지' if n!=10 else '닌텐도 월드 챔피언십',39,G)
        f.text(1371,488,msg,46,Y)
        if n==1 and k==1:f.dot(497,567,Y,58,True)
        if n==5 and k==3 and u>.45:
            # The camera stops scrolling here, then the mushroom rolls right.
            centre=445+round(39*max(0,(u-.84)/.16))
            f.dot(centre,566,Y,52,True)
        if n==10:f.text(1371,656,'왼쪽은 게임 원작 화면',32,M)


def render(scene,progress,grab):
    n=int(scene)
    span=round(REFERENCE_SECONDS[scene]*60)
    count=2 if n==11 else 4
    starts=CUE_FRAMES.get(scene) or [round(i*span/count) for i in range(count)]
    t=round(progress*span)
    k=sum(t>=a for a in starts[1:])
    u=(t-starts[k])/max(1, (starts+[span])[k+1]-starts[k])
    label='슈퍼 마리오브라더스  ·  NES' if n in (1,5,6,10) else '드래곤 퀘스트  ·  대결 예시' if n==7 else '얌얌코딩  ·  대결 규칙 예시'
    f=Frame(TITLES[n-1],label)
    if n in (1,5,6,10):mario(f,n,k,u,grab)
    elif n in (3,4):race(f,n,k,u)
    elif n in (7,8):
        if n==7:
            f.pic(241,280,440,480,grab('dq',0),(0,0,220,240))
            f.text(1289,265,'슬라임 3마리 먼저 잡기',45,Y)
        else:
            f.text(471,368,'마지막 한 마리',54,Y)
            f.text(471,537,'나만 남았을까?' if k<2 else '지금부터 결승전',43,G)
        for i in (0,1):
            y=459+i*218
            f.text(989,y,['친구','나'][i],45,[Y,G][i])
            if n==8 and not i and k<2:
                f.text(1369,y,'가려진 화면',42,M)
                continue
            a=2 if n==8 else [[0,0],[0,0],[1,1],[2,1]][k][i]
            target(f,1215,y,a,[Y,G][i])
    elif n==2:
        for i in range(1+(k>=1)):
            x=548+823*i
            color=Y if not i else G
            f.d.rectangle((x-338,275,x+338,689),outline=color,width=7)
            f.text(x,362,['친구','나'][i],43,color)
            f.line(x-260,589,x+260,589,GRID,7)
            f.dot(x-234+round(380*max(0,k-3+u)),589,color,22)
            f.line(x-234,529,x-234,639,color,4)
        if k>=2:f.text(958,795,'같은 곳에서 출발' if k==2 else '달려요!',47,WHITE)
    elif n==9:
        f.text(561,260,'슬라임 3마리',48)
        for i in (0,1):
            f.text(310,464+i*206,['친구','나'][i],44,[Y,G][i])
            target(f,493,464+i*206,2+int(not i and k>=1),[Y,G][i])
        if k>=1:
            f.arrow(988,545,1172,545,G,10)
            f.text(1481,404,'다음 종목',48,G)
            for j in range(5):f.dot(1261+j*108,561,Y,37,True)
            f.text(1483,718,'동전 5개 먼저 먹기',39)
    else:
        for i,word in enumerate(['같은 출발선','눈에 보이는 목표','다음 종목']):
            x=416+i*540
            f.dot(x,484,G if i!=1 else Y,209,True)
            f.text(x,484,word,43)
            if i:f.arrow(x-319,484,x-219,484,G,10)
    return f.im
