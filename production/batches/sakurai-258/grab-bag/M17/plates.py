from early import CaptureFrame as Frame,G,M,WHITE,Y,GRID,R,BG,ink
from kit import ramp
REFERENCE_SECONDS={f"{i:02}":17 if i!=17 else 10 for i in range(1,18)}
TITLES=["네 판 중 마지막 한 판","손끝이 화면에 닿는 순간","손잡이 속에 무엇이 들었을까?","일곱 살 무렵, 동네가 달라졌다","일요일의 갈림길","동전 네 개를 어떻게 쓸까?","아는 게임과 처음 보는 게임","돈을 다 쓰고 나면","오늘 백화점에서 대회를 연대","대회에 끼어든 아이","아직 집에 없는 컴퓨터","진열대 저편의 책상","게임기가 집으로 들어오던 시절","그때 내가 좋아했던 건 뭘까?","잡지의 독자에서 게임을 만드는 사람으로","맨 처음의 다이얼","동전 하나가 남았을 때"]
CUE_FRAMES={}
FULL=(0,0,1920,1080)
def audio_windows(scene):return ()


from math import cos,sin,pi


def coin(f,x,y,r,chosen=True):
    c=Y if chosen else GRID
    f.dot(x,y,c,r)
    f.dot(x,y,BG,r-6)
    f.dot(x,y,c,r-13)
    f.dot(x,y,BG,r//4)


def aisle(f,n,t,k,u,grab):
    ids=[0,1,2] if n!=7 else [0,2]
    for j,idx in enumerate(ids):
        x=960+((j-1)*592 if n!=7 else (j*2-1)*422)
        key,name,origin,frames=[('marks','태엽 권투',.1,212),('courier','달빛 배달',.1,209),('blast','해안 비행',20.1,121)][idx]
        w=528 if n!=7 else 704
        h=w*9//16
        bottom=340+h
        a=x-w//2
        active=(k==1 and idx==0) or (k==2 and idx==(1 if u<.5 and n!=7 else 2))
        if n==17:active=True
        c=G if active else M
        f.d.rounded_rectangle((a-20,214,a+w+20,bottom+61),30,fill='#172321',outline=c,width=5)
        f.text(x,272,name,42,c)
        sec=origin+min(frames-1,t%(frames+21))/60
        if idx==0 and n!=17 and k==1:
            # Put the extension and recovery under the spoken punch cue.
            sec=.1+1.89*u
        f.pic(a,340,w,h,grab(key,sec),FULL)
        f.d.rectangle((x-51,bottom+22,x+51,bottom+34),fill=c)
    if n!=7:
        coin(f,667,793,46)
        f.text(1003,793,'마지막 한 판은?' if n!=17 else '왜 그 게임이었나요?',45,Y)
    else:
        f.text(538,845,'한 번 더',41,G)
        f.text(1382,845,'처음부터',41,Y)


def dial(f,n,k,u,t):
    v=.5+.47*sin((t-90)*pi/167)
    a=pi*(1+v)
    f.d.arc((238,387,628,777),180,360,fill=M,width=14)
    f.dot(433,582,WHITE,139,True)
    f.dot(433,582,Y,13)
    f.line(433,582,433+186*cos(a),582+186*sin(a),Y,15)
    f.dot(433+193*cos(a),582+193*sin(a),Y,18)
    f.text(433,281,'손잡이' if n!=3 else '가변 저항기',45,Y)
    f.text(210,642,'왼쪽' if n!=3 else '낮음',34,M)
    f.text(660,642,'오른쪽' if n!=3 else '높음',34,M)
    f.arrow(720,489,906,489,G)
    f.d.rounded_rectangle((958,269,1712,718),39,fill='#0b0d10',outline=M,width=8)
    pos=1090+round(v*490)
    if n==3:
        f.text(1334,391,'전압의 크기',39,M)
        f.line(1090,460,1580,460,GRID,12)
        f.line(1090,460,pos,460,Y,12)
        f.line(pos,475,pos,606,G,5)
    else:
        f.dot(pos,454,G,17)
        f.line(pos,484,pos,581,GRID)
    f.d.rectangle((pos-78,611,pos+78,645),fill=G)
    f.text(960,828,{2:'손끝을 따라가는 막대',3:'접점의 위치  →  전압  →  막대의 위치',16:'지금 처음 게임을 해 보는 아이에게는?'}[n],41,WHITE)


def shopping(f,n,k,u,t,grab):
    if n==6:
        f.pic(388,169,1144,644,grab('marks',.1+min(3.47,3.47*u)),FULL)
        f.text(972,854,('50엔씩 4번','남은 동전 한 개','다시 해 볼까?','다른 게임은 어떨까?')[k],39,Y)
        for j in range(4):
            spent=0 if k==0 else (min(3,1+int(u*4)) if k==1 else 3)
            coin(f,249,292+j*143,50,j>=spent)
        return
    if n==5:
        f.text(939,232,'일요일  ·  동네 슈퍼',47,WHITE)
        f.line(938,291,938,435,M)
        for i,x in enumerate((469,1408)):
            if k>=i+2:f.arrow(938,435,x,621,G if i else M)
        if k>=2:f.text(469,704,'어른  ·  장보기',48,WHITE)
        if k>=3:f.text(1408,704,'아이  ·  오락기',48,G)
        if k:
            coin(f,1092,357,58)
            f.text(1273,357,'200엔',44,Y)
    elif n==8:
        f.text(960,245,'남은 동전',49,M)
        for j in range(4):coin(f,693+j*178,406,67,False)
        if k:
            for j in range(min(3,k+1)):
                x=530+j*430
                f.d.rounded_rectangle((x-134,599,x+134,741),42,outline=G,width=6)
                f.line(x-91,670,x-35,670,G,14)
                f.line(x-63,642,x-63,698,G,14)
                for a,b in [(49,680),(92,654)]:f.dot(x+a,b,Y,14)
            f.text(960,824,'취미용품 가게에서 체험',44,WHITE)
    else:
        f.text(960,245,'다치카와  ·  백화점',49,Y)
        if n==9:
            f.line(962,326,962,711,GRID)
            if k:
                f.text(517,393,'게임 대회',47,G)
                for i in range(4):
                    x=312+i*134
                    f.dot(x,520,WHITE,28)
                    f.line(x,570,x,654,M,44)
            if k>=2:
                f.text(1407,393,'무선 조종 자동차',47,G)
                f.d.rounded_rectangle((1135,478,1696,692),100,outline=M,width=8)
                f.d.rounded_rectangle((1196,527,1635,642),63,outline=M,width=6)
                # The two cars follow the centre of one rounded track.
                for j,c in enumerate((G,Y)):
                    r=82
                    length=365+pi*r
                    q=(t*2.37+j*length)%(2*length)
                    half=int(q>=length)
                    arc=max(0,(q%length)-365)/r
                    angle=pi*half+arc
                    x=1233+min(365,q%length)+r*sin(arc)
                    if half:x=2831-x
                    y=585-r*cos(angle)
                    for a in (-27,27):
                        for b in (-15,15):
                            f.dot(x+a*cos(angle)-b*sin(angle),y+a*sin(angle)+b*cos(angle),WHITE,9)
                    f.d.polygon([(x+a*cos(angle)-b*sin(angle),y+a*sin(angle)+b*cos(angle))
                                 for a,b in ((-40,-14),(38,-14),(38,14),(-40,14))],fill=c)
                    f.dot(x+29*cos(angle),y+29*sin(angle),BG,6)
            if k==3:f.text(960,821,'그 자리에서 바로 참가',44,Y)
        else:
            for j in range(8):
                x=435+150*j
                y=675 if k==0 or j!=3 else 433
                c=G if j==3 else M
                f.dot(x,y,c,33)
                f.line(x,y+50,x,y+132,c,46)
                if j==3 and not k:f.line(x+27,y+63,x+51,y-58,G,17)
            if k>=2:
                for x in (753,1017):
                    f.d.rectangle((x-59,427,x+59,520),fill=Y)
                    f.line(x,427,x,520,BG,7)
                    f.line(x-59,469,x+59,469,BG,7)
                f.text(1310,474,'양팔에 가득',45,WHITE)

def encounter(f,n,k,u,t,grab):
    if n in (11,12):
        for i,x in enumerate((488,1424)):
            if i==1 and n==11 and k<3:continue
            f.d.rounded_rectangle((x-288,321,x+289,651),23,outline=G if i else WHITE,width=7)
            f.d.rectangle((x-41,651,x+41,724),fill=M)
            f.line(x-160,725,x+160,725,M,12)
            f.text(x,238,'컴퓨터 매장' if i==0 else '개발자의 자리',46,G if i else WHITE)
            if not i:
                f.d.rectangle((x-244,550,x+245,602),fill=GRID)
                f.dot(x-183+350*u,521-136*sin(pi*u),Y,24)
            else:
                for y,length in enumerate((245,372,158,325,126)):
                    f.line(x-219,397+y*47,x-219+length,397+y*47,G if y!=3 else Y,8)
        if n==12 and k>=2:
            f.arrow(821,500,1081,500,Y)
            f.text(960,829,'진열대 너머로 보인 일',42,WHITE)
        elif n==11:f.text(960,829,('가게에서 해 본 컴퓨터 게임','내 컴퓨터는 고등학생 때','기계를 사기 전부터','옆에는 무엇이 있었을까요?')[k],39,Y)
    elif n==13:
        f.pic(256,175,582,658,grab('famicom',0),(0,0,1125,1273))
        f.text(1344,325,'1983년 7월  ·  일본',48,Y)
        f.text(1344,472,'패밀리 컴퓨터',55,WHITE)
        if k>1:f.text(1344,681,'오락실   /   가정용   /   컴퓨터',39,G)
    elif n==14:
        for j,label in enumerate(('게임','경주','잡지')):
            if j>k:break
            x=447+513*j
            f.dot(x,364,G,121,True)
            f.text(x,366,label,47,WHITE)
            if k>=3:f.arrow(x,527,959+(j-1)*92,672,Y)
        if k==3:f.text(960,774,'자라서도 좋아하는 것',54,Y)
    elif n==15:
        f.pic(417,185,1088,612,grab('peach',21.6+min(t/115,6.47)),FULL)
        f.text(960,846,('어린이 잡지를 읽던 아이','게임을 만드는 사람이 되다','2019년  ·  잡지 독자 조사','독자들이 꼽은 게임  ·  대난투')[k],38,Y)
    elif n==4:
        f.pic(367,265,1184,580,grab('blast',20.1+min((t%174)/60,1.96)),(0,70,1920,1010))
        if k:
            f.text(960,208,'1978년  ·  스페이스 인베이더 유행',42,Y)
        f.d.rectangle((375,273,861,349),fill=BG)
        f.text(615,313,'가상 오락기  ·  해안 비행',32,WHITE)

def render(scene,progress,grab):
    n=int(scene)
    span=round(REFERENCE_SECONDS[scene]*60)
    count=2 if n==17 else 4
    starts=CUE_FRAMES.get(scene) or [round(i*span/count) for i in range(count)]
    t=round(progress*span)
    k=sum(t>=a for a in starts[1:])
    u=(t-starts[k])/max(1, (starts+[span])[k+1]-starts[k])
    tag=('유니티  ·  선택 실험' if n in (1,6,7,17) else '유니티  ·  가상 슈팅 예시' if n==4 else
         '조작 원리 예시' if n in (2,3,16) else 'Nintendo  ·  패미컴' if n==13 else
         '대난투  ·  LongplayArchive' if n==15 else '어린 시절의 기억  ·  개념도')
    f=Frame(TITLES[n-1],tag)
    if n in (1,7,17):aisle(f,n,t,k,u,grab)
    elif n in (2,3,16):dial(f,n,k,u,t)
    elif n in (5,6,8,9,10):shopping(f,n,k,u,t,grab)
    else:encounter(f,n,k,u,t,grab)
    return f.im
