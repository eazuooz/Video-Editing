from early import CaptureFrame as Frame,G,M,WHITE,Y,GRID,R,BG,ink
from kit import ramp
REFERENCE_SECONDS={f"{i:02}":17 if i!=12 else 10 for i in range(1,13)}
TITLES=["오늘은 끝까지 보고 싶어요","볼 때와 넘길 때","게임이 시작되기 전 세 번의 멈칫","저장 기록이 없어도 본 장면일 수 있어요","보고 싶은 곳만 남기기","기다릴 수밖에 없는 구간이 있다면","대사 한 줄만 앞서가고 싶을 때","초인종이 울린 순간","같은 그림에서 다시 시작할까요?","친구도 함께 달리고 있다면","버튼 하나를 누르기 전에","보고 싶은 사람과 이미 본 사람"]
CUE_FRAMES={}
FULL=(0,0,1920,1080)
def audio_windows(scene):return ()

PANEL='#193436'

def button(f,x,y,s,c,width=385):
    f.d.rounded_rectangle((x-width//2,y-58,x+width//2,y+58),18,fill=c)
    f.text(x,y,s,42,BG if c!=PANEL else WHITE)

def car(f,n,k,u,grab):
    if n==1:
        sec=3+1.75*u if not k else 4.75+1.3*u if k==1 else 6.05
        note=('','','초인종  ·  잠시 자리를 비운다면','실수로 끝까지 넘겼다면?')[k]
    elif n==4:
        sec=3+min(7.4,(k+u)*2.3)
        note=('새 기기','저장된 기록 없음','이미 본 장면','넘기기')[k]
    else:
        sec=3+1.29*u if not k else (4.29 if k<3 else 4.29+min(5.91,u*6))
        note=''
    f.pic(352,178,1216,684,grab('luigi',sec),FULL)
    if note:button(f,960,769,note,Y if k==3 else PANEL,708)
    if n==11 and k in (1,2):
        button(f,724,750,'계속 보기',G)
        button(f,1180,750,'남은 장면 넘기기',PANEL,438)

def dialog(f,k,u,grab):
    f.pic(228,198,484,632,grab('knight',.1),(540,0,1367,1080))
    for i,txt in enumerate(['여행자님, 잠깐만요.','북문은 잠겼어요.','동문으로 가세요.']):
        now=min(2,k)
        button(f,1236,292+150*i,txt,G if i==now else PANEL,662)
    if k>=2:
        if k==3 and u>.82:button(f,1236,773,'대화 종료',Y,629)
        else:
            f.text(1236,734,'짧게 눌러 다음 줄' if k==2 else '길게 눌러 대화 끝까지',39,Y)
            f.line(939,811,1533,811,GRID,16)
            f.line(939,811,939+round(594*(.14 if k==2 else u/.82)),811,Y,16)

def knight_at(f,x,i,grab):
    f.pic(x-306,245,612,612,grab('knight',i/60),(420,0,1500,1080))

def jump(f,n,t,k,u,starts,grab):
    if n==8:
        start=starts[1]
        end=starts[3]
        for i,x in enumerate((552,1368)):
            elapsed=t-start if i==0 or t<start else max(0,t-end)
            tick=min(228,max(6,60+elapsed))
            knight_at(f,x,tick,grab)
            status='계속 재생' if i==0 else ('같은 출발','일시정지','일시정지','이어서 재생')[k]
            f.text(x,198,status,41,Y if i and k in (1,2) else G)
    else:
        tick=min(228,60+max(0,t-starts[1]))
        knight_at(f,633,tick,grab)
        y=245+round(793*612/1080)
        f.line(345,y,923,y,Y,4)
        f.text(633,198,'발끝의 높이',42,Y)
        f.text(1318,280,('멈춘 순간','이어서 재생','대사도 함께','문장 중간에서 확인')[k],47,G)
        for j,txt in enumerate(('화면','목소리','자막')):
            cy=427+137*j
            f.text(1089,cy,txt,39,WHITE,'r')
            f.line(1157,cy,1677,cy,GRID,14)
            now=(tick-6)/222 if k<2 else (.44 if k==2 else min(.95,.44+u*.63))
            f.dot(round(1157+520*now),cy,G,17)

def strip(f,y,items,active):
    for i,label in enumerate(items):
        x=322+424*i
        button(f,x,y,label,G if active==i else PANEL,346)
        if i<3:f.arrow(x+184,y,x+235,y,M,6)

def intro(f,n,k,u):
    items=('로고','오프닝','줄거리','게임 시작')
    if n==3:
        f.text(960,232,'장면마다 누르기',42,M)
        strip(f,370,items,min(3,int((k+u)*1.55)))
        for i in range(min(3,int((k+u)*1.55))):
            f.text(530+424*i,493,'누름',35,Y)
        if k==3:
            f.text(960,626,'한 번에 넘기기',44,Y)
            f.arrow(314,763,1302,763,G,10)
            button(f,1594,763,'게임 시작',G)
    elif n==5:
        strip(f,320,items,(0,1,2,2)[k])
        if k:
            button(f,580,598,'다음 장면으로',G if k>1 else PANEL,465)
            button(f,1340,598,'게임 시작까지',PANEL,465)
            if k==3:
                f.text(580,751,'줄거리부터 보기',41,G)
                f.text(1340,751,'줄거리도 넘기기',41,M)
    else:
        button(f,960,319,'로고 표시 중' if k<3 or u<.68 else '게임 시작',PANEL,560)
        fill=min(1,u*1.5) if k==3 else u
        f.line(369,500,1551,500,GRID,24)
        f.line(369,500,round(369+1182*fill),500,G,24)
        if k>0:
            count=1 if k!=2 else int(3*u)+1
            for j in range(count):f.dot(570+336*j,580,Y,21,True)
        f.text(960,734,('표시 시간이 정해졌다면','버튼을 눌렀는데…','입력이 됐을까?','로고가 끝나면 넘깁니다')[k],49,Y)

def paths(f,k):
    button(f,342,490,'같은 장면',PANEL)
    for i,labels in enumerate((('일시정지','계속 보기'),('건너뛰기','게임 시작'))):
        y=319+353*i
        col=(G,Y)[i]
        if k>=i:
            f.arrow(561,490,803,y,col,6)
            button(f,1018,y,labels[0],col)
            if k==3:
                f.arrow(1245,y,1340,y,col)
                button(f,1563,y,labels[1],PANEL)

def render(scene,progress,grab):
    n=int(scene)
    span=round(REFERENCE_SECONDS[scene]*60)
    count=2 if n==12 else 4
    starts=CUE_FRAMES.get(scene) or [round(i*span/count) for i in range(count)]
    t=round(progress*span)
    k=sum(t>=a for a in starts[1:])
    u=(t-starts[k])/max(1, (starts+[span])[k+1]-starts[k])
    tag='얌얌코딩  ·  조작 예시'
    if n in (1,4,11):tag='루이지 맨션 3  ·  가상 상황'
    if n in (7,8,9):tag='얌얌코딩  ·  유니티 시연'
    f=Frame(TITLES[n-1],tag)
    if n in (1,4,11):car(f,n,k,u,grab)
    elif n in (2,12):paths(f,3 if n==12 else k)
    elif n in (3,5,6):intro(f,n,k,u)
    elif n==7:dialog(f,k,u,grab)
    elif n in (8,9):jump(f,n,t,k,u,starts,grab)
    else:
        for i,txt in enumerate(('내 화면','친구 화면')):
            y=335+313*i
            f.text(385,y,txt,51,G if not i else Y,'r')
            f.line(539,y,1652,y,GRID,14)
            f.dot(539+round(1092*(k+u)/4),y,G if not i else Y,35)
        if k in (1,2):
            button(f,1092,335,'가방 열기  ·  경주는 진행 중',PANEL,853)
    return f.im
