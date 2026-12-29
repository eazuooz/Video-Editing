from early import CaptureFrame as Frame,G,M,WHITE,Y,GRID,R,BG,ink
from kit import ramp
REFERENCE_SECONDS={f"{i:02}":17 if i!=11 else 10 for i in range(1,12)}
TITLES=["발에 힘 들어가셨나요?","게임 한 판과 자전거","거위가 살금살금 걸을 때","레이싱 게임에선 반대죠","어떻게 보여 드린 걸까요?","화면을 하나 더 켜면","움직임이 조작이 되는 게임","무엇이 내 동작을 알려 줄까?","오늘은 시작하기도 싫다면","숫자를 채우려다 놓치는 것","한 판을 즐기는 동안"]
CUE_FRAMES={}
FULL=(0,0,1920,1080)
def audio_windows(scene):return ()

from math import sin,cos,pi

def wheel(f,x,y,r,t,c):
    f.d.ellipse((x-r,y-r,x+r,y+r),outline=GRID,width=8)
    for j in range(2):
        a=t*2*pi+j*pi
        xx=x+round(r*cos(a))
        yy=y+round(r*sin(a))
        f.line(x,y,xx,yy,c if not j else M,11)
        f.line(xx-42,yy,xx+42,yy,WHITE,14)
    f.dot(x,y,Y,14)

def drive(f,n,k,u,t,grab):
    if n==3:
        pos=(18.4+2.2*u,20.6+1.5*u,22.1+.75*u,22.85)[k]
        key='goose'
    else:
        pos=((37.5+u*1.2,38.7+u*1.2,39.9+u*2,41.9) if n==1 else
             (37.5+2.4*u,39.9+2*u,41.9+1.99*u,43.89+u*1.46))[k]
        key='rally'
    im=grab(key,pos)
    f.pic(84,197,1152,648,im,FULL)
    if n==3 and k in (1,2):
        f.text(1558,264,'살금살금',44,WHITE)
    elif n==4 and k in (1,2):
        f.pic(1377,169,360,157,im,(1690,958,1919,1058))
        f.d.rounded_rectangle((1098,766,1232,839),6,outline=Y,width=4)
        f.line(1236,802,1295,802,Y,4)
        f.arrow(1295,802,1371,318,Y,4)
    else:f.text(1558,254,('자동차와 페달','조심스러운 접근','다시 경주로')[(1,3,4).index(n)],41,WHITE)
    if n!=1 or k>1:
        wheel(f,1561,515,141,t/(160 if n==3 else 90),G if n==3 else Y)
        f.text(1559,765,'페달 움직임은 가정',34,M)
    else:
        f.text(1558,517,'파란 차 옆을 보세요',34,Y)

def score(f,n,k,u,grab):
    sec=((.2+1.05*u,1.25+1.35*u,2.6+1.9*u,4.5+2.5*u) if n==7 else
         (2.6+1.9*u,4.5+2.5*u,7,7+u*2.3))[k]
    image=grab('ring',sec)
    f.pic(83,195,1152,648,image,FULL)
    f.d.rounded_rectangle((1052,202,1222,248),9,outline=Y,width=4)
    f.pic(1340,266,486,156,image,(1593,6,1898,104))
    f.arrow(1232,227,1333,296,Y,5)
    f.text(1586,492,'점수',45,Y)
    note=('동작이 게임 안으로','링 피트 어드벤처','방망이로 쳐내기','맞힌 뒤 숫자') if n==7 else ('링콘으로 입력','적중 뒤 결과','페달은 경주와 별개','무엇으로 조작할까?')
    f.text(1586,682,note[k],37,G)
    if n==8 and k>=2:
        f.text(1586,761,'경주는 패드  ·  여기는 링콘',34,WHITE)

def bike(f,n,k,t):
    x=522
    if n==2:
        f.text(x,283,'고정식 자전거',46,G)
        f.line(x-187,734,x+187,734,M,14)
        f.line(x-192,734,x+152,382,M,14)
        f.line(x-197,429,x+136,734,M,14)
        f.line(x-260,428,x-118,428,Y,24)
        f.line(x+82,382,x+218,382,Y,20)
        wheel(f,x+22,615,85,t/136,G)
        f.text(1406,283,'게임패드',46,Y)
        f.d.rounded_rectangle((1174,431,1638,666),92,outline=WHITE,width=10)
        f.line(1237,545,1341,545,G,22)
        f.line(1289,493,1289,597,G,22)
        for j in range(4):
            f.dot(1525+round(46*cos(j*pi/2)),545+round(46*sin(j*pi/2)),Y,16)
        if k>1:
            f.text(x,835,'내가 페달을 돌려요',39,G)
            f.text(1406,835,'자동차는 손으로 조작',39,Y)
    else:
        wheel(f,x,495,155,t/125,G)
        f.text(x,767,'가상의 페달',42,G)
        if k:
            if k==1:
                f.text(1403,311,'첫 경주 화면',40,G)
                f.text(1403,492,'155',96,Y)
            else:
                f.line(1363,387,1363,546,Y,32)
                f.line(1443,387,1443,546,Y,32)
                f.text(1403,644,'쉴 시간',54,Y)
            f.text(1403,767,'영상 속 속도계' if k==1 else '게임 밖에서 정하기',42,WHITE)
        f.line(960,255,960,791,GRID,5)

def extras(f,n,k,u,t):
    if n==6:
        for j,name in enumerate(('게임','두 번째 화면')):
            x=509+902*j
            f.d.rounded_rectangle((x-376,240,x+376,675),18,outline=M,width=5)
            f.text(x,755,name,41,WHITE)
            if not j:
                f.line(x-277,573,x-52,332,M,8)
                f.line(x+277,573,x+52,332,M,8)
                f.d.rounded_rectangle((x-86,418,x+86,553),31,fill=Y)
                f.d.rectangle((x-70,444,x+70,484),fill=BG)
            elif k==3:
                for dx in (-38,38):f.line(x+dx,392,x+dx,520,G,33)
            else:
                f.text(x,439,('다음 이야기는…','중요한 대사','뭐라고 했지?')[k],49,Y)
                f.line(x-223,595,x-223+int(446*u),595,G,6)
    elif n==9:
        f.text(960,277,('시작하기 싫은 날','준비할 일도 따져 봅니다','돌려서 고르는 손잡이','게임은 잠깐 내려놓고')[k],52,WHITE)
        f.line(524,546,1396,546,M,52)
        for sign in (-1,1):
            for j in range(3):
                x=960+sign*(286+j*68)
                f.d.rounded_rectangle((x-28,412+j*19,x+28,680-j*19),12,fill=Y if k==2 and j==0 else G)
        f.d.rounded_rectangle((841,496,1079,596),17,fill=GRID)
        for j in range(5):
            y=499+((j*20+(t//4 if k==2 else 0))%95)
            f.line(873,y,1044,y,WHITE,5)
        f.text(960,817,'조절식 아령   ·   사용 예',38,M)
    elif n==10:
        for j in range(6):
            x=321+j*117
            f.d.rectangle((x,687-63*j,x+115,750),outline=M,width=6)
        f.text(1410,369,'숫자에 매달리면?' if k<2 else '아프다면',43,M)
        f.text(1410,536,'500계단' if k<2 else '바로 멈추기',67,Y)
        f.text(1410,734,'무리한 목표의 예' if k<2 else '더 채울 필요 없어요',36,G)
    else:
        wheel(f,514,492,142,t/169,G)
        f.text(514,763,'내 움직임 살피기',45,WHITE)
        if k:
            for dx in (-38,38):f.line(1406+dx,409,1406+dx,568,Y,32)
            f.text(1406,763,'몸에 맞춰 쉬기',45,Y)

def render(scene,progress,grab):
    n=int(scene)
    span=round(REFERENCE_SECONDS[scene]*60)
    count=2 if n==11 else 4
    starts=CUE_FRAMES.get(scene) or [round(i*span/count) for i in range(count)]
    t=round(progress*span)
    k=sum(t>=a for a in starts[1:])
    u=(t-starts[k])/max(1, (starts+[span])[k+1]-starts[k])
    tag={1:'포르자 호라이즌 5',3:'언타이틀드 구스 게임',4:'포르자 호라이즌 5',7:'링 피트 어드벤처',8:'링 피트 어드벤처'}
    f=Frame(TITLES[n-1],tag.get(n,'설명도'))
    if n in (1,3,4):drive(f,n,k,u,t,grab)
    elif n in (7,8):score(f,n,k,u,grab)
    elif n in (2,5):bike(f,n,k,t)
    else:extras(f,n,k,u,t)
    return f.im
