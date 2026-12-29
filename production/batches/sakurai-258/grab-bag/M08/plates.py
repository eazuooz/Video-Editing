from early import CaptureFrame as Frame,G,M,WHITE,Y,GRID,R,BG,ink
from kit import ramp
REFERENCE_SECONDS={f"{i:02}":17 if i!=10 else 10 for i in range(1,11)}
TITLES=["딱 하나만 연다면","한 자리를 차지하는 기쁨","배송을 기다리지 않아도 된다면","상자를 샀는데 다운로드가 떠요","이사할 때 비로소 보이는 것","상자에서 뭘 꺼냈더라?","실제로 두 가격이 같았던 게임","다음 한 편을 고르는 비용","책장을 비웠더니 목록이 길어졌어요","어느 쪽에 자리가 있나요?"]
CUE_FRAMES={}
FULL=(0,0,1920,1080)
def audio_windows(scene):return ()


def case(f,x,y,opened=False):
    f.d.rounded_rectangle((x-109,y-146,x+109,y+146),11,outline=G,width=8)
    if opened:
        f.d.rounded_rectangle((x-322,y-146,x-110,y+146),11,outline=G,width=8)
        card(f,x,y,False)
    else:
        f.dot(x+34,y-62,Y,24)
        f.d.polygon(((x-85,y+63),(x-22,y-34),(x+58,y+63)),fill=G)
        f.line(x-83,y+97,x+83,y+97,WHITE,7)

def card(f,x,y,key):
    f.d.rounded_rectangle((x-63,y-77,x+63,y+77),11,fill=GRID,outline=Y,width=6)
    for i in range(5):f.line(x-42+i*21,y+32,x-42+i*21,y+65,Y,8)
    if key:
        f.dot(x-19,y-21,WHITE,16,True)
        f.line(x-4,y-21,x+36,y-21,WHITE,7)
        f.line(x+26,y-21,x+26,y-6,WHITE,7)
    else:f.d.rectangle((x-35,y-52,x+35,y-2),fill=G)

def device(f,x,y,ratio):
    f.d.rounded_rectangle((x-225,y-108,x+225,y+108),37,outline=G,width=8)
    for v in (-1,1):f.dot(x+v*182,y,G,17,True)
    f.d.rectangle((x-136,y-70,x+136,y+70),outline=GRID,width=5)
    f.line(x-108,y,x+108,y,GRID,22)
    if ratio>0:f.line(x-108,y,x-108+round(216*ratio),y,Y,22)

def shelves(f,n,k,u):
    if n==2:
        case(f,821,491,k>=1)
        f.line(237,648,1628,648,GRID,17)
        if k>=2:
            for j in range(2):
                x=1018+j*198
                f.d.rounded_rectangle((x,409,x+198,627),12,outline=Y,width=6)
                for m in range(4):f.line(x+34,467+31*m,x+155,467+31*m,M,6)
            f.text(1216,733,'한정판 설정집',41,Y)
        f.text(723 if k else 824,733,'게임 카드' if k else '패키지',41,G)
    elif n==5:
        count=1 if k==0 else 18
        for i in range(count):
            x=147+39*i
            f.d.rounded_rectangle((x,330,x+34,625),7,fill=G if i%3 else Y)
            f.line(x+17,365,x+17,435,BG,6)
        f.line(113,639,902,639,GRID,16)
        f.text(503,733,'패키지 한 개' if not k else '상자 18개',42,G)
        if k>=2:
            f.arrow(930,511,1118,511,M,6)
            f.d.rounded_rectangle((1239,296,1559,630),18,outline=Y,width=7)
            f.dot(1400,464,Y,120,True)
            f.dot(1400,464,Y,24,True)
            f.text(1400,733,'디스크 파일 한 권',42,Y)
    else:
        if n==3 and k==0:
            f.dot(960,574,G,189,True)
            f.line(960,574,960,433,WHITE,11)
            f.line(960,574,901,664,Y,14)
            f.dot(960,574,G,13)
        if n==8 or k>=1:
            case(f,481,501)
            f.text(481,739,'선반에 남은 자리' if n==8 else '품절   ·   내일 배송',42,WHITE)
            f.line(171,658,791,658,GRID,14)
        if n==8 or k>=2:
            device(f,1421,510,.25 if n==8 else min(1,(k-2+u)*.5))
            f.text(1421,739,'본체의 빈 용량' if n==8 else '빈 용량과 받는 시간',42,Y)
        if n==3:f.text(960,223,'“오늘 저녁에 같이 할래?”',49,G)
        else:f.text(960,223,'게임 한 편을 더 산다면',49,G)

def key_card(f,k,u):
    f.text(960,223,'닌텐도 스위치 2   ·   키 카드 사용 예',45,WHITE)
    x=442+round(216*min(1,2*u)) if k==3 else 442
    card(f,x,515,True)
    f.text(442,764,'실행에 필요한 카드',42,Y)
    if k>=1:device(f,1085,515,1 if k==3 else u if k==2 else 0)
    if k==2:
        f.text(1610,386,'최초 다운로드',38,M)
        f.arrow(1610,449,1359,501,Y,7)
    if k>=2:
        f.text(1085,764,'저장 공간과 인터넷' if k==2 else '다음에도 카드 삽입',40,G)
    if k==3:f.arrow(743,515,815,515,Y,7)

def groups(f,k):
    f.text(960,214,'모든 소프트웨어   →   그룹' if k else '게임 목록',45,M)
    for j in range(13):
        x=258+j*117
        f.d.rounded_rectangle((x,325,x+93,418),12,outline=Y if j==3 else GRID,width=6)
        f.text(x+46,372,str(j+1),34,Y if j==3 else M)
    if k:
        f.text(960,508,'아이콘이 13개 이상이면 모든 소프트웨어가 표시됩니다',32,WHITE)
    if k>=2:
        for j,title in enumerate(('오늘 할 게임','친구와 할 게임')):
            x=520+880*j
            f.d.rounded_rectangle((x-331,579,x+331,803),22,outline=G,width=5)
            f.text(x,636,title,42,G)
            for p,v in enumerate(((2,4,8),(1,4,9))[j]):
                if v==4 and k<3:continue
                f.text(x+(p-1)*141,732,str(v),53,Y if v==4 else WHITE)

def prices(f,k):
    f.text(960,247,'젤다의 전설 브레스 오브 더 와일드',54,WHITE)
    f.text(960,329,'2018년 한국닌텐도 발표 가격',39,M)
    for j,name in enumerate(('패키지판','다운로드 번호')):
        x=535+850*j
        f.text(x,499,name,47,G)
        f.line(x-250,584,x+250,584,GRID,6)
        if k>=2+j:f.text(x,699,'74,800원',74,Y)

def render(scene,progress,grab):
    n=int(scene)
    span=round(REFERENCE_SECONDS[scene]*60)
    count=2 if n==10 else 4
    starts=CUE_FRAMES.get(scene) or [round(i*span/count) for i in range(count)]
    t=round(progress*span)
    k=sum(t>=a for a in starts[1:])
    u=(t-starts[k])/max(1, (starts+[span])[k+1]-starts[k])
    if n in (1,6,10):
        f=Frame(TITLES[n-1],'젤다의 전설   ·   브레스 오브 더 와일드')
        if n==1:at=5+1.2*min(1,u*1.8) if k==0 else 6.2
        elif n==6:at=(3+1.31*u,4.31+1.1*u,5.41+.79*u,6.2)[k]
        else:at=6.21+4.19*min(1,u*1.6) if k==0 else 10.4+1.99*u
        source=grab('snow',at)
        if n==1 and k>=2:
            f.pic(82,231,1024,576,source,FULL)
            case(f,1460,358)
            f.text(1460,563,'상자를 받는다',46,G)
            if k==3:
                f.arrow(1460,636,1460,716,Y,9)
                f.line(1405,747,1515,747,Y,9)
                f.text(1460,809,'오늘 내려받는다',46,Y)
        else:
            f.pic(328,155,1264,711,source,FULL)
        if n==1 and k==1:f.dot(996,516,Y,99,True)
        if n==10 and 9.7<=at<11.35:
            f.d.rounded_rectangle((757,307,1163,381),9,fill=BG)
            f.text(960,344,'폭탄 화살 5개',42,Y)
    else:
        f=Frame(TITLES[n-1],'그룹 사용 예시' if n==9 else '한국닌텐도 발표' if n==7 else '보관과 구매')
        if n==4:key_card(f,k,u)
        elif n==7:prices(f,k)
        elif n==9:groups(f,k)
        else:shelves(f,n,k,u)
    return f.im
