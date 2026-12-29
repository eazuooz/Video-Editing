from early import CaptureFrame as Frame,G,M,WHITE,Y,GRID,R,BG,ink
from kit import ramp
REFERENCE_SECONDS={f"{i:02}":17 if i!=11 else 10 for i in range(1,12)}
TITLES=["첫 장면만 보고 맞혀 보세요","사기 전에 보고 싶은 것","이번엔 순서를 바꿔 볼까요?","같은 시간에 얼마나 알 수 있나요?","처음 듣는 이름이라면","어디부터 재생할까요?","실제 화면보다 원리를 먼저 보여 줄 때","화면에서 다시 확인합니다","기술을 먼저 보여 주고 싶다면","이 순서로 다시 편집해 보세요","처음 몇 초에 남길 것"]
CUE_FRAMES={}
FULL=(0,0,1920,1080)
def audio_windows(scene):return ()

def trailer(f,n,k,u,grab,elapsed):
    if n==1:sec=min(55.5,47+elapsed*1.16) if k<3 else 55.5
    elif n==2:sec=(55.5,55.9,61.5+min(3.9,4.6*u),65.4)[k]
    elif n==9:sec=(47+u*3,50+u*2,52+u*3.6,55.5)[k]
    else:sec=(53.7+u*1.8,64.35+min(1.05,1.8*u),65.4,65.4)[k]
    f.pic(360,174,1200,675,grab('bridge',sec),FULL)
    if n==9 and not k:f.pic(360,174,1200,675,grab('bridge',sec),(0,300,1376,1074))
    if n==1 and k==3:
        # The jump has stopped short. Leave the route open until the dash is introduced.
        f.dot(1019,639,Y,48,True)
        f.line(1239,657,1370,657,Y,7)
    if n==2 and k==2 and sec<64.35:
        f.d.rounded_rectangle((1184,453,1407,613),12,outline=Y,width=5)
    if n==10 and k>1:
        f.d.rounded_rectangle((644,219,1276,342),16,fill=BG)
        f.text(960,281,'Celeste   ·   셀레스트',52,WHITE)

def screen(f,n,k,u,grab,local):
    if n==3:
        for i,name in enumerate(('제작사','세계관','인물 소개','플레이')):
            x=408+i*370
            f.line(x-159,808,x+159,808,Y if i==k else GRID,7)
            f.text(x,744,name,39,Y if i==k else M)
        if k<3:
            f.d.rounded_rectangle((355,227,1565,619),25,outline=GRID,width=4)
            f.text(960,424,('제작사 로고','어느 행성에 농장이 생겼습니다','그곳에 온 한 사람')[k],61,WHITE)
        else:f.pic(576,187,768,432,grab('slime',3+3.6*u),FULL)
        return
    if n==4:sec=(3+min(3.6,4*u),5.65+min(.8,1.25*u),13.7+min(2,3*u),16+u*3)[k]
    elif n==6:sec=(4.8,5.2+1.3*u,13.7,16+u*5)[k]
    else:
        # Align the slot replay with "셋, 둘, 하나, 마지막" on the 60 fps voice track.
        number=sum(local>=frame for frame in (26,49,77))
        sec=(13.7,13.7+u*1.05,(13.8,14.10,14.4,14.75)[number],14.75+u*2)[k]
    src=grab('slime',sec)
    f.pic(154,210,1024,576,src,FULL)
    f.pic(1322,330,392,368,src,(688,820,884,1004))
    f.text(1518,263,'첫 번째 칸',43,G)
    f.d.rounded_rectangle((538,668,609,764),11,outline=Y,width=5)
    f.line(615,716,1146,716,Y,4)
    f.arrow(1146,716,1293,539,Y,5)
    line={4:('수집','3마리에서 4마리로','우리로 내보내기','빈칸'),
          6:('첫 동작 찾기','빨아들이는 순간','몇 마리를 어디에 둘까?','농장은 어떤 곳일까?'),
          8:('4마리','느리게 다시 보기','한 칸씩 확인','비었습니다')}[n][k]
    f.text(1518,762,line,39,Y)

def explain(f,n,k,u):
    if n==7:
        f.d.rounded_rectangle((720,281,1200,615),28,outline=WHITE,width=6)
        for j in range(3):
            start=840+j*120
            if k==0:x=round(start-630*(1-min(1,max(0,2.6*u-.66*(2-j)))))
            else:
                s=min(1,max(0,3.8*u-(2-j))) if k==1 else 1
                x=round(start+630*s)
            f.dot(x,451,(G,Y,WHITE)[j],48)
        f.text(960,757,('담기','하나씩 내보내기','규칙을 먼저 배웁니다','실제 첫 칸을 볼까요?')[k],51,Y)
    else:
        data={5:(('기다리던 후속작','익숙한 이름'),('처음 본 게임','어떤 조작일까?')),
              11:(('직접 해 보고 싶은 일','무너지는 다리 건너기'),('처음 보여 줄 장면','다리가 떨어지는 순간'))}[n]
        for j,(a,b) in enumerate(data):
            if j and (k<2 if n==5 else k==0):continue
            x=491+937*j
            f.text(x,327,a,50,M)
            f.arrow(x,420,x,548,G)
            f.text(x,664,b,53,Y if j else WHITE)

def render(scene,progress,grab):
    n=int(scene)
    span=round(REFERENCE_SECONDS[scene]*60)
    count=2 if n==11 else 4
    starts=CUE_FRAMES.get(scene) or [round(i*span/count) for i in range(count)]
    t=round(progress*span)
    k=sum(t>=a for a in starts[1:])
    u=(t-starts[k])/max(1, (starts+[span])[k+1]-starts[k])
    if n in (1,2,9,10):
        f=Frame(TITLES[n-1],'셀레스트   ·   플레이')
        trailer(f,n,k,u,grab,t/60)
    elif n in (3,4,6,8):
        f=Frame(TITLES[n-1],'가상 편집 예시' if n==3 else '슬라임 랜처 2   ·   플레이')
        screen(f,n,k,u,grab,t-starts[k])
    else:
        f=Frame(TITLES[n-1],'원리도')
        explain(f,n,k,u)
    return f.im
