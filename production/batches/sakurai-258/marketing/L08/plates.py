from early import CaptureFrame as Frame,G,M,WHITE,Y,GRID,R,BG,ink
from kit import ramp
REFERENCE_SECONDS={f"{i:02}":17 if i!=17 else 10 for i in range(1,18)}
TITLES=["이 기둥 앞에서 누가 막힐까요?","누구한테 팔 건가요?","시장 조사와 타깃 설정","같은 조사에서 갈라지는 두 선택","해 본 사람의 기록","나이로 나눈 네 사람","어떤 경험이 필요한가요?","처음 하는 사람을 위한 설계","기둥에 다가간 뒤에도","같은 게임에 남아 있는 도전","배우기와 능숙해지기","잘 팔리는 장르를 찾았다면","한 칸씩 채워지는 진열대","그럼 어떤 걸 집어 들까요?","회사가 궁금한 질문까지","기획서에 남길 한 줄","기록에서 질문으로"]
CUE_FRAMES={}
FULL=(0,0,1920,1080)
def audio_windows(scene):return ()


def game(f,n,k,u,grab):
    if n==1:
        sec=(30.25,30.25+.28*u,30.25,30.25)[k]
        hints=('얼마나 높을까?','어디서 막힐까요?','나이를 묻는다면','누구를 도와줄까?')
    elif n==8:
        sec=(23+u*3.4,26.4+u*3.85,min(34.3,30.25+4.05*u),31.1+1.9*u)[k]
        hints=('액션 게임이 처음이라면','첫 점프가 어려운 건 같죠','기둥을 건너는 모습','꼭대기까지')
    elif n==9:
        sec=(31.1,31.1+.45*u,31.55+.65*u,min(34.45,32.2+u*3.3))[k]
        hints=('기둥 왼쪽','이미 공중에 있어요','한 번 더 높이','오른쪽으로 건너가기')
    elif n==10:
        sec=(19.9+u*1.6,21.5+2.5*u,24+.24*u,24.18)[k]
        hints=('성 안으로','입에 머금고','앞으로 뱉습니다','언제 공격할까?')
    elif n==11:
        sec=(99+u*3,102+u*2,104+u*3.1,107.1+u*1.9)[k]
        hints=('좁은 길','다음 발판까지','흐름을 이어 가기','같은 조작, 다른 목표')
    else:
        sec=(30.25,31.1+.45*u,31.55+u*1.45,33+u*1.6)[k]
        hints=('처음의 질문','누가, 어디서?','공중에서 높이를 고친다','확인할 장면')
    castle=n in (10,11)
    crop=(0,0,1200,1080) if castle else (720,0,3120,2160)
    f.pic(166,193,700,630,grab('puff' if castle else 'pillar',sec),crop)
    f.text(1350,342,'별의 커비',46,M)
    f.text(1350,485,hints[k],49,Y)
    if n==1 and k==0:
        # Point out the wall at the right edge and the player's shorter silhouette.
        for box in ((679,338,726,338),(679,613,726,613),(703,338,703,613)):
            f.line(*box,BG,14)
        f.line(679,338,726,338,R,6)
        f.line(679,613,726,613,R,6)
        f.line(703,338,703,613,R,6)
        f.d.rounded_rectangle((440,518,546,631),24,outline=BG,width=11)
        f.d.rounded_rectangle((446,524,540,625),18,outline=WHITE,width=6)
    if n in (9,16):
        heights=[0,.32,.52,.73]
        for j in range(min(k+1,3)):
            y=744-204*heights[j+1]
            x=1124+j*206
            if j:f.line(x-206,744-204*heights[j],x,y,G,5)
            f.dot(x,y,Y if j==k else G,14)
        f.text(1340,802,'높이 변화   ·   개념도',31,M)
    if n==10 and k==3:f.d.rounded_rectangle((525,431,649,560),13,outline=R,width=7)

def groups(f,n,k):
    f.text(364,279,'가상 체험자',36,M)
    for j,item in enumerate(('처음 해 봄','여러 번 해 봄')):
        if n==7 or k>j:f.text(827+595*j,279,item,42,G if not j else M)
    for i,row in enumerate(('어린이','어른')):
        y=444+227*i
        f.text(364,y,row,46,WHITE)
        for j in range(2):
            x=827+595*j
            col=G if not j else M
            cur=k>j or n==7
            f.dot(x,y-43,col if cur else GRID,36)
            f.d.rounded_rectangle((x-75,y+5,x+75,y+66),25,fill=col if cur else GRID)
    if n==7 and k==0:
        f.d.rounded_rectangle((210,350,1632,546),30,outline=Y,width=7)
        f.text(958,844,'나이로 먼저 선택하면?',38,Y)
    elif n==7:
        f.d.rounded_rectangle((565,212,1089,767),25,outline=Y,width=7)
        f.text(958,844,('','경험으로 고르면','두 사람 모두 점프가 빨랐다면?','떠 있는 동안 한 번 더')[k],38,Y)
    elif k==3:f.text(960,844,'첫 점프가 낯선 두 사람은?',45,Y)

def shelf(f,n,k,u):
    for j in range(6):
        x=340+j*248
        if n==12 and j>=((1,1,2,3)[k]+(int(3.6*u) if k==3 else 0)):break
        if n==13 and k<2 and j>1:break
        alt=n==14 and j==3 and k>=2
        color=Y if alt else (G if j%2 else M)
        f.d.rounded_rectangle((x-104,320,x+104,635),16,outline=color,width=6)
        if alt:
            f.d.polygon([(x-76,428),(x-20,400),(x+22,430),(x+76,414),(x+76,530),(x+22,546),(x-20,516),(x-76,542)],fill=color)
            for h in (-20,22):f.line(x+h,400,x+h,555,BG,5)
        else:
            f.d.polygon([(x-52,494),(x+61,377),(x+56,427),(x-32,520)],fill=color)
            f.line(x-66,548,x-23,501,color,15)
            f.line(x-67,466,x+10,536,color,10)
        f.text(x,583,'지도' if alt else '모험',34,color)
    f.line(170,656,1750,656,M,9)
    info={12:('어떤 장르로 갈까?','이미 인기 있는 장르','우리도 여기에','다른 팀도 여기에'),
          13:('패미컴   →   슈퍼 패미컴','드래곤 퀘스트  ·  파이널 판타지','비슷한 역할 수행 게임','인기 장르에 경쟁작도 모입니다'),
          14:('가상의 모험물 여섯 편','검으로 싸운다','한 곳만 바꿔 볼게요','지도를 그리는 모험')}[n]
    f.text(960,784,info[k],51,Y)

def room(f,k):
    walls=[(0,1,0,0),(0,0,5,0),(5,0,5,4),(5,4,1,4),(0,4,0,2),(1,1,4,1),(2,1,2,3),(3,2,5,2)]
    def segment(box,c,t):
        a,b,x,y=box
        f.line(227+a*138,249+b*138,227+x*138,249+y*138,c,t)
    for v in walls:segment(v,M,12)
    if k:
        for v in [(0,1.5,1,1.5),(1,1.5,1,3.5),(1,3.5,.5,3.5),(.5,3.5,.5,4)]:segment(v,G,9)
    if k>=2:f.dot(296,802,Y,19)
    f.text(1364,420,('살 사람이 있을까?','방 하나부터','출구에 도착한 뒤','직접 확인할 행동')[k],44,M)
    f.text(1364,545,('새로운 모험','경로를 그려 봅니다','지도를 또 꺼낼까요?','지도를 다시 여는가')[k],49,Y)

def pitch(f,n,k):
    a,b,c,d={
        2:('누가 살까요?','게임을 살 사람','나이  ·  성별  ·  취향','누구에게 먼저 보여 줄까?'),
        3:('가상의 퍼즐 게임','전작을 오래 한 사람은?','시장 조사','타깃 설정'),
        4:('오래 한 퍼즐 팬','고난도 퍼즐 추가','첫 판에서 떠난 사람','첫 판의 안내 수정'),
        5:('기록 바깥의 사람','퍼즐과 모험을 함께 하고 싶어요','전작에서 할 수 있던 일','퍼즐만 풀기'),
        17:('시장 조사','이미 걸어온 길','새 아이디어','누가 어디서 막힐까?')
    }[n]
    for j,(one,two) in enumerate(((a,b),(c,d))):
        split=n==17
        if k<(j if split else j*2):continue
        x=502+j*916
        f.text(x,331,one,45,M)
        if k>=j*2+1 or split:
            f.arrow(x,421,x,546,G,6)
            f.text(x,661,two,46,Y if j else WHITE)
    if n==3 and k==3:f.text(1418,786,'집중할 사람 고르기',35,M)

def render(scene,progress,grab):
    n=int(scene)
    span=round(REFERENCE_SECONDS[scene]*60)
    count=2 if n==17 else 4
    starts=CUE_FRAMES.get(scene) or [round(i*span/count) for i in range(count)]
    t=round(progress*span)
    k=sum(t>=a for a in starts[1:])
    u=(t-starts[k])/max(1, (starts+[span])[k+1]-starts[k])
    if n in (1,8,9,10,11,16):
        f=Frame(TITLES[n-1],'게임보이   ·   별의 커비')
        game(f,n,k,u,grab)
    else:
        f=Frame(TITLES[n-1],'가상 사례' if n not in (13,17) else '개념도')
        if n in (6,7):groups(f,n,k)
        elif n in (12,13,14):shelf(f,n,k,u)
        elif n==15:room(f,k)
        else:pitch(f,n,k)
    return f.im
