from early import CaptureFrame as Frame,G,M,WHITE,Y,GRID,R,BG,ink
from kit import ramp
REFERENCE_SECONDS={f"{i:02}":17 if i!=13 else 10 for i in range(1,14)}
TITLES=["세게 때려도 가까이 남겨야 할 때","아래 숫자는 왜 자꾸 커질까요?","방금 맞은 공격과 지금까지 쌓인 피해","어느 방향으로 날릴까?","공격하는 사람도 움직이고 있다면","같은 기술인데 다른 궤적","피해량과 날리는 힘을 따로 만지기","아직 한 번도 안 맞은 상대라면","기본값만 올리면 생기는 문제","첫 몇 번은 똑같이 띄웁니다","한 기술 안에서 역할이 바뀌어요","한 번 더 닿을 자리","다음 행동부터 정하세요"]
CUE_FRAMES={}
FULL=(0,0,1920,1080)
def audio_windows(scene):return ()

def play(f,n,k,u,t,starts,grab):
    if n==4:
        key='falcon'
        sec=min(17.55,15.3+t/60) if k==0 else 15.4+1.47*u if k==1 else 16.87
    elif n==2:
        key='stock'
        sec=min(222.61,216.6+t/60) if k<2 else 220.9 if k==2 else 222.6
    else:
        key='smash'
        sec=min(31.62,27.5+t/60) if k<2 else 29.5 if k==2 else 30.1
        if n==12:sec=(30.1,30.1+u*1.5,31.6,30.1)[k]
    f.pic(355,173,1210,681,grab(key,sec),FULL)
    if n==4 and k>=2:f.arrow(1230,559,803,261,Y)
    if n in (1,12) and sec==30.1:f.dot(487,560,Y,86,True)
    if n==2:
        if k<3:f.dot(1471,766,Y,75,True)
        if k==2:f.arrow(882,527,1041,381,Y)

def curve(f,x,y,dx,h,u,c):
    def position(t):return round(x+dx*t),round(y-4*h*t*(1-t))
    p=position(0)
    for i in range(1,65):
        q=position(i/64)
        if i%3:f.line(*p,*q,GRID,6)
        p=q
    for i in range(1,49):
        f.line(*position((i-1)/48*u),*position(i/48*u),c,6)
    f.dot(*position(u),c,23)
    f.dot(x,y,WHITE,10,True)

def routes(f,n,k,u):
    labels={
      3:(('누적 피해가 작을 때','누적 피해가 클 때'),('이번 공격이 약할 때','이번 공격이 강할 때')),
      5:(('바로 위로 띄움','함께 앞으로 이동'),)*2,
      6:(('무거운 쪽','가벼운 쪽'),('빠르게 낙하','천천히 낙하')),
      7:(('큰 피해  ·  작은 배율','작은 피해  ·  큰 배율'),)*2,
      13:(('이어서 때리기','멀리 날려 보내기'),)*2}
    progress=min(1,(k%2+u)*.75)
    if n==13:progress=min(1,k+u*1.6)
    for i,xc in enumerate((522,1398)):
        c=(G,Y)[i]
        f.text(xc,270,labels[n][int(k>=2)][i],43,c)
        x=xc-308
        f.line(x-50,709,x+664,709,GRID)
        if n==5:
            xx=x+415*progress
            f.d.rectangle((xx-33,646,xx+35,705),fill=WHITE)
            f.d.rectangle((xx-85,367,xx+85,604),outline=c,width=6)
            f.line(x,394,x+i*415,394,GRID)
            f.dot(x+round(i*415*progress),665-round(237*progress),c,26)
            if progress==1:f.text(xc,797,'적중' if i else '빗나감',45,G if i else R)
        else:
            dx=(187,604)[i]
            height=(101,269)[i]
            if n==6 and k>=2:dx,height=((392,604)[i],(155,244)[i])
            curve(f,x,678,dx,height,progress,c)
    if n==3 or n==6:f.text(960,824,'다른 조건을 고정한 비교',38,M)

def graph(f,n,k,u):
    x=351
    y=724
    f.arrow(x,y,1602,y,M,5)
    f.arrow(x,y,x,228,M,5)
    f.text(220,266,'넉백',39,WHITE)
    f.text(1491,799,'누적 피해',39,WHITE)
    f.line(x,y-18,x+1072,y-324,GRID,7)
    offset=168
    if n==8:
        offset=round(18+150*min(1,u*2)) if k==1 else 18 if k==0 else 168
    rise=306 if n==9 and k<2 else 156 if n==9 else 194
    if n==9 and k==2:rise=306-round(min(u*2,1)*150)
    f.line(x,y-offset,x+1072,y-offset-rise,G,9)
    f.dot(x,y-offset,Y,18)
    f.dot(x+1072,y-offset-rise,Y,18)
    if n==9 and k<2:
        f.text(1498,211,'너무 큼',38,R)
        f.line(406,400,1510,400,M,3)
    f.text(761,241,'기본 넉백' if n==8 and k<2 else '넉백 증가율',47,Y)
    f.text(769,823,'원리 비교용 직선',32,M)

def combo(f,n,k,u):
    for i,y in enumerate((486,816)):
        color=(G,Y)[i]
        f.text(310,y-100,'누적 피해  '+('낮음','높음')[i],40,color)
        for j in range(3):
            x=566+j*282
            f.dot(x,y-60*j,WHITE,12,True)
        f.line(566,y,1130,y-120,GRID,6)
        final=(k==3 if n==10 else k>=2)
        phase=2 if final else min(2,2*u+.5*(k>0))
        x=566+282*phase
        yy=y-60*phase
        if final:
            end=min(1,2*u) if n==10 or k==2 else 1
            dx,dy=(293,69) if not i else (544,145)
            x+=dx*end
            yy-=dy*end
            f.line(1130,y-120,x,yy,color,7)
        f.dot(x,yy,color,22)
    f.text(805,213,'연속 타격  ·  고정 넉백',41,G)
    f.text(1480,195,'마지막 타격',39,Y)

def render(scene,progress,grab):
    n=int(scene)
    span=round(REFERENCE_SECONDS[scene]*60)
    count=2 if n==13 else 4
    starts=CUE_FRAMES.get(scene) or [round(i*span/count) for i in range(count)]
    t=round(progress*span)
    k=sum(t>=a for a in starts[1:])
    u=(t-starts[k])/max(1, (starts+[span])[k+1]-starts[k])
    live=n in (1,2,4,12)
    tag='대난투 Wii U  ·  대전' if n==2 else '얼티밋  ·  캡틴 팔콘' if n==4 else '얼티밋  ·  대전' if live else '원리도  ·  설명용 비교'
    f=Frame(TITLES[n-1],tag)
    if live:play(f,n,k,u,t,starts,grab)
    elif n in (8,9):graph(f,n,k,u)
    elif n in (10,11):combo(f,n,k,u)
    else:routes(f,n,k,u)
    return f.im
