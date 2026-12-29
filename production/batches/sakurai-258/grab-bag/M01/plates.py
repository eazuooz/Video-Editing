from early import CaptureFrame as Frame,G,M,WHITE,Y,GRID,R,BG,ink
from kit import ramp
REFERENCE_SECONDS={f"{i:02}":17 if i!=19 else 10 for i in range(1,20)}
TITLES=["어느 쪽 점프가 늦을까요?","동작은 같아도 달라지는 손맛","무대에 올라가서야 느낀 차이","버튼에서 화면까지","어디에서 기다리게 될까요?","무엇으로 시험할까요?","무릎을 굽히는 시간","우리 집 화면에서 바꿀 한 가지","선명한 화면은 어떻게 만들어질까?","게임 모드를 켜는 이유","게임 모드를 찾기 어렵다면","두 번 두드리는 소리를 들어 보세요","소리만 늦게 도착한다면","같은 숫자로 보이는 두 시간","픽셀 응답 시간","화면이 바뀌기 전의 대기","한 장은 몇 밀리초일까요?","우리 집에선 어떻게 확인할까요?","먼저 바꿀 순서"]
CUE_FRAMES={}
FULL=(0,0,1920,1080)
SOLO_AUDIO_SCENES=('12',)
PRESERVE_DYNAMICS=SOLO_AUDIO_SCENES
ASPECT=(1000,241,1640,769)
def audio_windows(scene):
    if scene!='12':return ()
    span=round(REFERENCE_SECONDS[scene]*60)
    return tuple(('sound',t/span,(t+72)/span,0,1.2) for t in (0,111))



def moments(t,step):
    # One underlying 60 Hz take. Both sides hold on the same local endpoints.
    phase=t//step-30
    return [max(60,min(181,91+phase-lag)) for lag in (0,6)]

def jumping(f,n,k,u,t,grab):
    slow=(n in (2,7) or (n==17 and k<3))
    step=5 if slow else 1
    both=n not in (6,18)
    tick=t%(126*step)
    if slow:tick=round(21*step+u*26*step) if k<3 else round(26*step+u*82*step)
    phase=tick//step-30
    indices=moments(tick,step)
    light=0<=phase<70
    for j in range(2 if both else 1):
        x=(508+904*j) if both else 960
        col=G if not j else Y
        if n in (2,17) and k==2:
            phase=5
            indices=moments(35,1)
            light=True
        f.pic(x-320,239,640,528,grab('jump',indices[j]/60),ASPECT)
        tag='도약 신호' if not both else ('기준','오른쪽')[j] if n==1 and k<3 else ('기준','6프레임 뒤')[j]
        f.text(x,195,tag,39,col)
        f.dot(x-120,807,col if light else GRID,17)
        f.text(x+26,807,'출발 신호' if light else '준비',38,col if light else M)
        if both and slow and k<3 and 0<=phase<=9:
            # Keep the character unobstructed. Show ground contact and the delayed takeoff.
            if phase==5 and n in (2,17) and k==2:
                f.text(x,340,'발이 떨어짐' if not j else '아직 바닥에',39,col)
                f.arrow(x+240,564,x+79,645 if not j else 723,col,7)
            f.line(x-116,743,x+115,743,col,9)
    if n==17:
        note=('차이   6장','1,000 ÷ 60 ≈ 16.67 ms','6 ÷ 60 = 0.1초','다시 같은 속도로')[k]
        f.d.rounded_rectangle((747,397,1173,473),12,fill=BG)
        f.text(960,434,note,32,WHITE)
    if not both:
        f.text(355,455,'고정할 것' if n==18 else '같은 동작',39,M)
        f.text(355,529,'장소와 버튼' if n==18 else '점프',44,G)
        f.text(1565,455,'비교할 것' if n==18 else '관찰할 곳',39,M)
        f.text(1565,529,'화면 설정' if n==18 else '발과 바닥',44,Y)

def knock(f,t,k):
    if t<210:
        j=int(t>=96)
        local=t-j*96
        hit=min(abs(local-30),abs(local-43))
        bottom=608-round(164*min(1,hit/6))
        f.text(960,238,'두 번째' if j else '첫 번째',48,Y)
        f.line(626,636,1294,636,M,50)
        f.line(960,bottom-172,960,bottom-29,Y,35)
        f.d.rounded_rectangle((908,bottom-76,1012,bottom),18,fill=Y)
        if hit<4:
            for sign in (-1,1):
                f.line(960+sign*95,568,960+sign*153,529,G,10)
        f.text(960,811,'막대가 닿는 순간에 귀를 기울여 보세요',40,WHITE)
        return
    for j in range(2):
        y=346+268*j
        f.text(326,y,'두 번째' if j else '첫 번째',40,WHITE)
        for row in range(2):
            cy=y+row*82-41
            f.text(556,cy,'소리' if row else '접촉',35,M)
            f.line(644,cy,1566,cy,GRID,6)
            for t0 in (30,43):
                x=656+13*(t0+j*row*15)
                f.dot(x,cy,(Y if row else G),16)
        if j and k:
            f.arrow(1046,y+106,1241,y+106,Y,6)
            f.text(1140,y+179,'0.25초',36,Y)

def smooth(f,n,k,u):
    for j,text in enumerate(('먼저 받은 그림','사이에 넣을 그림','다음 그림')):
        x=427+533*j
        active=(n==9 and (j==0 and k>=1 or j==2 and k>=2 or k==3)) or (n==10 and (k<2 or j!=1))
        f.text(x,292,text,39,M if j!=1 else Y)
        f.d.rounded_rectangle((x-214,368,x+214,637),21,outline=GRID,width=5)
        if active:f.dot(x-119+119*j,507,G if j!=1 else Y,39)
        if n==10 and j==1 and k>=2:f.text(x,507,'생략',49,Y)
    if n==9 and k==3:
        for x in (545,1375):f.arrow(x,686,960+(120 if x>960 else -120),686,Y,6)
    note={9:('움직임 보정의 한 예','첫 위치 확인','다음 위치를 기다립니다','사이 위치를 추정합니다'),
         10:('그림을 하나 더 그리기','다음 그림이 있어야 합니다','기다리는 과정을 줄입니다','모델마다 다릅니다')}[n][k]
    f.text(960,798,note,46,WHITE)

def pixel(f,n,k,u):
    import math
    f.text(448,285,'픽셀 한 칸',44,M)
    amount=(0 if k<2 else .32*u if k==2 else .32+.68*u) if n==14 else u if n==15 else 1.
    value=round(59+amount*160)
    f.d.rectangle((279,364,617,702),fill=(value,)*3)
    x=810
    y=591
    f.line(x,y,1661,y,GRID,5)
    f.line(x,269,x,y,GRID,5)
    f.line(x,y-48,1152,y-48,Y,9)
    for i in range(412):
        a=lambda z:round(y-48-216*(1-math.exp(-z/92)))
        f.line(1152+i,a(i),1153+i,a(i+1),G,9)
    f.text(972,682,'처리 대기',39,Y)
    f.text(1391,682,'색 변화',39,G)
    f.text(803,222,'밝기',32,M)
    f.text(1680,632,'시간',32,M)
    if n==14:
        px=(810,810+int(342*u),1152+int(37*u),1189+int(374*u))[k]
        f.line(px,277,px,592,WHITE,4)
    elif n==15:f.d.rounded_rectangle((1143,283,1578,572),17,outline=G,width=4)
    elif k<2:f.d.rounded_rectangle((798,480,1152,572),17,outline=Y,width=4)
    f.text(960,816,('색이 변하기 시작하는 때','회색에서 다른 회색으로   ·   GtG','신호가 오기 전에도 게임에서 시간이 걸립니다')[n-14],40,WHITE)

def path(f,n,k):
    items={3:('시연 시작','조작이 늦다','현장에서 조정','각자 느끼는 정도'),
           4:('버튼을 누름','게임 연산과 그리기','신호 전송','화면에 표시'),
           5:('게임기','녹화 장비','미리 보기','표시'),
           8:('화면 설정','게임 모드','자동 적용 확인','한 가지 변경'),
           11:('움직임 보정','같은 동작 비교','원래대로','소리 확인'),
           13:('외부 스피커','TV 스피커','유선 이어폰','소리 차이 확인'),
           19:('화면이 늦다면','소리가 늦다면')}[n]
    if n==19:
        for j in range(k+1):
            x=512+896*j
            f.text(x,340,items[j],47,M)
            f.arrow(x,413,x,553,G)
            f.text(x,651,('화면 설정 하나씩','스피커 연결 하나씩')[j],48,Y)
        return
    for j,label in enumerate(items):
        x=291+j*446
        if j:f.arrow(x-259,491,x-189,491,M,6)
        f.dot(x,491,Y if j<=k else GRID,23)
        f.text(x,366,label,39,WHITE if j<=k else M)
    if n==5 and k>=2:
        f.line(291,542,291,685,G,6)
        f.arrow(291,685,1629,685,G,6)
        f.line(1629,542,1629,685,G,6)
        f.text(960,775,'게임기를 디스플레이에 직접 연결',39,G)
    if n==3:f.text(960,716,'대난투 공개 시연   ·   당시 경험을 정리한 그림',37,M)
    if n==8:f.text(960,715,'기기에 따라 설정 이름과 위치가 달라요',39,G)
    if n==13:f.text(960,712,'같은 장면에서 한 경로씩 비교',41,G)

def render(scene,progress,grab):
    n=int(scene)
    span=round(REFERENCE_SECONDS[scene]*60)
    count=2 if n==19 else 4
    starts=CUE_FRAMES.get(scene) or [round(i*span/count) for i in range(count)]
    t=round(progress*span)
    k=sum(t>=a for a in starts[1:])
    u=(t-starts[k])/max(1, (starts+[span])[k+1]-starts[k])
    if n in (1,2,6,7,17,18):
        f=Frame(TITLES[n-1],'유니티   ·   편집으로 지연 추가' if n not in (6,18) else '유니티   ·   점프 관찰')
        jumping(f,n,k,u,t,grab)
    else:
        f=Frame(TITLES[n-1],'청취 실험' if n==12 else '개념도')
        if n==12:knock(f,t,k)
        elif n in (9,10):smooth(f,n,k,u)
        elif n in (14,15,16):pixel(f,n,k,u)
        else:path(f,n,k)
    return f.im
