from early import CaptureFrame as Frame,G,M,WHITE,Y,GRID,R,BG,ink
from kit import ramp
REFERENCE_SECONDS={f"{i:02}":17 if i!=16 else 10 for i in range(1,17)}
TITLES=["여기서 한 칸만 지우면?","공을 받는 두 손","계산기에서 선 하나를 끄면","그림에 몇 조각을 쓸 수 있을까?","다섯 자리에서 한 번씩만","이번에는 누가 먼저 알아볼까?","바로 위에 뭐가 떨어질까?","물에 닿기 전에","한 칸 더 다가가도 될까?","여덟 자리를 한꺼번에 보면","위치는 그대로, 순서만 거꾸로","지워 버린 한 칸의 값","시계에서 자리를 빌리면","오전과 오후를 넣고도 남는 네 조각","네 조각을 어디에 쓸까요?","다음 자리를 고르는 일"]
CUE_FRAMES={}
FULL=(0,0,1920,1080)
def audio_windows(scene):return ()


from math import cos,sin,pi

# The same eight bearings as the native courier formation, not a replica of a commercial display.
def at(x,y,j,r):
    return round(x+r*sin(j*pi/4)),round(y-r*cos(j*pi/4))


def flight(f,x,y,order,step,colour,r=223,ghost=True):
    index=step%len(order)
    active=order[index]
    f.dot(x,y,Y,63)
    f.dot(x-18,y-13,'#5c5137',7)
    f.dot(x+14,y+24,'#5c5137',12)
    for j in order:
        px,py=at(x,y,j,r)
        if active!=j and not ghost:continue
        c=colour if active==j else GRID
        f.d.rounded_rectangle((px-31,py-19,px+31,py+19),9,fill=c)
        f.line(px-21,py-3,px+21,py-3,BG,12)
        for side in (-1,1):
            f.d.polygon([(px+34*side,py-4),(px+62*side,py-10),
                         (px+46*side,py+10),(px+34*side,py+10)],fill=c)
            f.dot(px+12*side,py-3,c,4)
        f.line(px,py-19,px,py-34,c,4)
        f.dot(px,py-34,c,4)
    return active


def digits(f,x,y,value,colour,unit=1):
    for j,char in enumerate(value):
        a=x+j*round(155*unit)
        for i,(dx,dy,ex,ey) in enumerate([(0,-100,100,-100),(100,-100,100,0),
                (100,0,100,100),(0,100,100,100),(0,0,0,100),(0,-100,0,0),(0,0,100,0)]):
            on=str(i) in {'8':'0123456','0':'012345','9':'012356','5':'02356','1':'12'}[char]
            h=round(10*unit)
            f.line(a+round(dx*unit)+(h if dx!=ex else 0),y+round(dy*unit)+(h if dy!=ey else 0),
                   a+round(ex*unit)-(h if dx!=ex else 0),y+round(ey*unit)-(h if dy!=ey else 0),
                   colour if on else GRID,round(14*unit))


def ledger(f,n,k):
    if n==3:
        digits(f,516,464,'8',G,1.8)
        f.text(606,755,'일곱 조각',46,G)
        if k>=1:
            f.line(534,464,678,464,Y,25)
            f.arrow(824,464,1080,464,Y,9)
            f.text(952,397,'가운데 끄기',36,Y)
        if k>=2:
            digits(f,1229,464,'0',WHITE,1.8)
            f.text(1319,755,'여섯 조각',46)
    elif n==4:
        for j in range(72):
            x,y=220+(j%12)*67,300+(j//12)*70
            f.d.rounded_rectangle((x-24,y-14,x+24,y+14),5,
                                  fill=G if k<2 or j>=28 else Y)
        f.text(590,769,'72개' if k<2 else '28개   +   44개',51)
        if k>=1:
            digits(f,1154,454,'8888',Y,.89)
            f.text(1403,282,'점수와 시간',42,Y)
        if k>=2:f.text(1403,677,'4자리 × 7개 = 28개',45,Y)
        if k>=3:f.text(1403,773,'사람과 공에 44개',45,G)
    else:
        f.text(521,247,'숫자 한 자리',46,G)
        digits(f,456,480,'8',G,1.35)
        f.text(521,724,'7개',49,G)
        f.arrow(772,479,1058,479,Y,8)
        if n==13:
            f.text(1411,247,'천의 자리',46,Y)
            if k>=1:
                f.line(1199,395,1199,559,Y,23)
                if k>=2:digits(f,1240,477,'999',WHITE,.86)
                if k>=3:f.text(1390,724,'최대 1,999점',47)
        else:
            f.text(1422,247,'오전 / 오후와 천의 자리',45,Y)
            for j,mark in enumerate(['AM','PM','1']):
                x=1230+191*j
                f.d.rounded_rectangle((x-76,399,x+76,542),14,fill=GRID)
                f.text(x,472,mark,55,Y)
            if k>=2:f.text(1422,664,'3개',49,Y)
            if k==3:f.text(1422,767,'게임에 4개 더',48,G)


def boxes(f,n,k,u,t,grab):
    key,title,how={2:('ball','BALL','받는 손과 공'),
                   6:('judge','JUDGE','더 큰 숫자가 어느 쪽인가요?'),
                   7:('helmet','HELMET','지금 집으로 갈 수 있을까요?'),
                   8:('chute','PARACHUTE','배가 기다릴 곳은 어디죠?'),
                   9:('octo','OCTOPUS','보물까지 한 칸 더?')}[n]
    photo=grab(key,0)
    w,h=photo.size
    f.pic(404-w//2,469-h//2,w,h,photo,(0,0,w,h))
    f.text(404,275,title,48,Y)
    f.text(404,696,'닌텐도 제품 자료',34,M)
    f.line(749,211,749,802,GRID,3)
    f.text(1292,241,'어디를 볼까요?',36,G)
    f.text(1292,772,how,41)
    if n==2:
        for j in range(5):
            x=982+j*155
            y=375+47*(j-2)**2
            f.dot(x,y,Y if j==(t//26)%5 else GRID,26)
        for x in [982,1602]:
            f.line(x-67,604,x+67,604,G,15)
        f.text(1292,652,'1980년 4월',43,G)
    elif n==6:
        digits(f,981,464,'5',WHITE,1.33)
        digits(f,1467,464,'8',G if k>=2 else WHITE,1.33)
        if k>=2:
            f.text(1289,465,'<',92,Y)
            f.line(1455,642,1612,642,G,10)
    elif n==7:
        f.line(880,637,1663,637,G,6)
        for i,x in enumerate([1013,1395,1540]):
            y=327+((i*80+t*3)%277)
            f.arrow(x,y,x,y+40,R,8)
        f.d.rectangle((1644,480,1741,637),outline=G,width=8)
        f.text(1693,549,'집',35,G)
        if k>=2:
            f.d.rectangle((1108,326,1278,624),outline=Y,width=4)
            f.text(1193,484,'틈',54,Y)
    elif n==8:
        off=(0,round(76*u),76+round(72*min(1,1.65*u)),148)[k]
        px=1090+int(185*min(1,off/111))
        y=341+int(254*min(1,off/132))
        f.d.pieslice((px-62,y-61,px+62,y+63),180,360,fill=Y)
        for a in [-53,53]:f.line(px+a,y,px,y+31,Y,4)
        f.dot(px,y+33,Y,10)
        f.line(894,676,1705,676,G,7)
        x=1530-round(255*min(1,(off-76)/43)) if k>=2 else 1530
        f.d.polygon([(x-83,638),(x+83,638),(x+55,666),(x-55,666)],fill=G)
    else:
        for i in range(7):
            x,y=924+i*124,341+min(3,i)*92
            f.dot(x,y,Y if i<5 else GRID,13)
        f.text(924,423,'배',37)
        f.text(1668,540,'보물',41,Y)
        if k>=1:
            j=min(4,t//36%7)
            f.dot(924+j*124,341+min(j,3)*92,G,31,True)
        if k>=2:
            for j in range(3+(t//26)%4):
                f.dot(1598-j*41,334+j*62,R,29)
            f.text(1310,333,'다리 끝',37,R)

def render(scene,progress,grab):
    n=int(scene)
    span=round(REFERENCE_SECONDS[scene]*60)
    count=2 if n==16 else 4
    starts=CUE_FRAMES.get(scene) or [round(i*span/count) for i in range(count)]
    t=round(progress*span)
    k=sum(t>=a for a in starts[1:])
    u=(t-starts[k])/max(1, (starts+[span])[k+1]-starts[k])
    if n in (2,6,7,8,9):
        f=Frame(TITLES[n-1],'닌텐도 포장 사진  ·  오른쪽은 설명 그림')
        boxes(f,n,k,u,t,grab)
        return f.im
    f=Frame(TITLES[n-1],'달빛 배달  ·  유니티 시연' if n==10 else '얌얌코딩  ·  원리 실험')
    around=list(range(8))
    missing=[0,*range(2,8)]
    if n in (3,4,13,14):
        ledger(f,n,k)
    elif n==5:
        step=0 if k==1 else min(4,1+int(4*u)) if k==2 else (t//22)%5
        for j in range(5):
            x=365+j*295
            y=303+80*(j-2)**2
            f.dot(x,y,Y if step==j else GRID,47)
            f.text(x,775,str(j+1),41,Y if step==j else M)
        f.line(252,694,476,694,G,14)
        f.line(1432,694,1656,694,G,14)
    elif n==10:
        sec=8.12 if k==0 else 8.12+2.08*min(1,u*1.25) if k==1 else 10.2
        f.pic(384,163,1152,648,grab('courier',sec),FULL)
        if k==2:
            for j in around:f.dot(*at(960,455,j,169),Y,43,True)
        if k==3:
            f.dot(*at(960,455,(t//22)%8,169),Y,44,True)
        f.text(960,851,'가운데에 겹친 로봇들' if not k else '여덟 대가 퍼지는 모습' if k<3 else '한 자리씩 골라 보세요',33,G)
    elif n in (1,15,16):
        order=around if (n==1 and k<2) or n==16 else missing
        if n==15 and k>=1:order=[0,.66,1.34,*range(2,8)]
        phase=starts[2] if n==1 and k>=2 else starts[1] if n==15 and k else 0
        step=(t-phase)//21
        if n==15 and k>=2:
            # Two extra positions and two hand states. Keep the catch visible.
            step=min(8,int(u*10)) if k==2 else (0 if u<.14 else 1 if u<.73 else 2)
        mark=flight(f,890,507,order,step,G,244,not (n==1 and k==0))
        if n==1 and k:
            px,py=at(890,507,1,244)
            f.dot(px,py,Y if k==1 else R,73,True)
            f.text(1470,338,'이 자리' if k==1 else '한 칸 비우기',48,Y if k==1 else R)
            f.arrow(1286,345,px+80,py,Y if k==1 else R,7)
        if n==15:
            count=[4,2,0,0][k]
            for j in range(4):f.dot(1396+71*j,458,Y if j<count else GRID,20)
            f.text(1503,573,f'남은 조각  {count}개',38)
            if k>=2:
                px,py=at(890,507,.66,244)
                closed=mark==.66
                f.d.arc((px-80,py-64,px+80,py+80),-10 if closed else 30,193 if closed else 150,fill=Y,width=14)
                for i in range(4):
                    x=px-66+21*i
                    f.line(x,py+58+i*5,x-(12 if closed else 66),py-(19 if closed else -21),Y,12)
                f.text(1503,711,'잡았다!' if closed else '받을 준비',48,Y if closed else M)
        if n==16:f.text(1440,488,'+ 1',92,Y)
    else:
        step=(t-(starts[1] if k else 0))//22
        if n==11 and k>=1:
            step=(min(3,int(u*4)) if k==1 else 4 if k==2 else 5+int(u*4))
        if n==12 and k>0:
            step=(0 if k==1 else min(1,int(u*3)) if k==2 else min(6,1+int(u*6)))
        for i,x in enumerate((502,1418)):
            order=around if not i or k==0 else [0,*range(7,0,-1)] if n==11 else missing
            if n==11 and i and k==0:continue
            flight(f,x,499,order,step,Y if i else G)
            label=('시계 방향' if not i else '시계 반대 방향') if n==11 else ('여덟 자리' if not i or k==0 else '일곱 자리')
            f.text(x,834,label,40,Y if i else G)
            if n==12 and k>=2 and step==1:
                f.arrow(*at(x,499,.1,223),*at(x,499,1.8 if i else .84,223),Y if i else G,6)
            if i and k and n==12:
                f.dot(*at(x,499,1,223),R,58,True)
            if n==11 and k>=2 and step%8==4:f.dot(x,722,WHITE,56,True)
    return f.im
