from early import CaptureFrame as Frame,G,M,WHITE,Y,GRID,R,BG,ink
from kit import ramp
REFERENCE_SECONDS={f"{i:02}":17 if i!=21 else 10 for i in range(1,22)}
TITLES=["이 두 장면을 돌린 게임기는?","끝자락에 나온 한 작품","처음 만난 빨간 본체","오락실의 재미를 집으로","무엇을 보고 뛰었을까","손가락이 자꾸 걸린다면","바다를 건너간 두 해","한 화면에서 모험으로","같이 뛰어도 먼저 보는 곳이 달라요","어떤 상자를 샀을까","작은 팩에 얼마나 담았을까","같은 벽돌이 다시 보이는 이유","거실에 로봇이 왔다","팩을 바꾸면 회로도 바뀐다","지금 읽을 부분을 바꾸기","팩에서 소리까지 더한다","십 년 가까이 이어진 변화","새벽부터 기다린 사람들","우리 집에 없는 팩","그때의 거실","다시, 같은 본체"]
CUE_FRAMES={}
FULL=(0,0,1920,1080)
def audio_windows(scene):return ()

NES=(384,0,1536,1080)
OFFICIAL='닌텐도  ·  공식 자료'
def still(f,grab,key,x,y):
    src=grab(key,0)
    w,h=src.size
    if key=='famicom':
        f.pic(x-291,y-329,582,658,src,(0,0,w,h))
    else:
        f.pic(x-w//2,y-h//2,w,h,src,(0,0,w,h))

def chapter(f,grab,n,k,u):
    if n==1:
        still(f,grab,'bros',494,488)
        f.text(494,838,'마리오브라더스',44,G)
        if k:
            still(f,grab,'power',1412,489)
            f.text(1412,850,'별의 커비 꿈의 샘 이야기',41,Y)
        else:f.text(1412,495,'다음 게임은?',53,Y)
        if k==3:f.text(952,841,'같은 기종',35,WHITE)
    elif n in (2,17):
        still(f,grab,'star' if n==2 else 'power',563,515)
        if n==17:
            if k>=1:
                f.d.rounded_rectangle((400,698,568,762),12,outline=R,width=7)
                f.arrow(474,609,474,689,R)
            f.text(1400,353,('처음의 그 나무','아래쪽을 보세요','익숙해진 개발 기술','이웃집의 패미컴')[k],49,G)
            f.text(1400,518,('1993년','남은 체력','커진 팩 용량','같은 팩으로 플레이')[k],51,Y)
        else:
            f.text(1418,341,'별의 커비 꿈의 샘 이야기',46,Y)
            if k>=1:f.text(1418,475,'삼킨 적의 능력을 복사',41,WHITE)
            if k>=2:f.text(1418,629,'1993년 일본 출시',50,G)
            if k==3:f.text(1418,758,'본체 발매 후 약 10년',40,M)
    elif n in (3,7,20):
        still(f,grab,'famicom',556,502)
        f.text(556,850,'일본판 패미컴',32,M)
        if n==7:
            f.text(1329,284,'1983년  ·  일본',50,WHITE)
            if k:
                f.arrow(1329,355,1329,468,G)
                f.text(1329,541,'1985년  ·  북미',50,G)
            if k>=2:
                f.text(1329,665,'Nintendo Entertainment System',35,WHITE)
                f.text(1329,785,'NES',62,Y)
        elif n==3:
            f.text(1342,368,'패밀리 컴퓨터',62,Y)
            if k>=1:f.text(1342,492,'1983년 7월 15일',49,G)
            if k>=2:f.text(1342,626,'줄여서 패미컴',41,WHITE)
            if k==3:
                f.arrow(140,387,277,387,G)
                f.arrow(981,387,829,387,G)
        else:
            f.text(1360,282,'거실에서',55,WHITE)
            if k:f.text(1360,471,'새로운 팩을 꽂고',55,G)
            if k>=2:f.text(1360,663,'친구와 함께',55,Y)
    elif n in (4,5):
        still(f,grab,'bros' if n==4 else 'coin',576,513)
        if n==4:
            f.text(1376,345,'마리오브라더스',52,Y)
            if k:f.text(1376,482,'1983년',48,WHITE)
            if k>=2:
                for x,y,c in [(484,489,G),(776,681,Y)]:f.dot(x,y,c,50,True)
                f.text(1376,647,'함께  ·  또는 방해',44,G)
        else:
            f.text(1376,300,'바로 위를 살피기',48,Y)
            f.line(1210,535,1542,535,G,8)
            f.dot(1376,484,R,26)
            f.dot(1376,723-round(142*min(u*2,1) if k==1 else (142 if k>1 else 0)),G,27)
            if k:f.arrow(1260,718,1260,577,WHITE,6)
            f.text(1376,819,'아래에서 점프  ·  원리',38,WHITE)

def brick(f,x,y):
    for row in range(3):
        cuts=(0,39,78) if row!=1 else (0,18,60,78)
        top=y+row*26
        for a,b in zip(cuts,cuts[1:]):
            f.d.rectangle((x+a,top,x+b-4,top+21),fill=Y)
            f.line(x+a,top+18,x+b-4,top+18,'#b98243',5)

def page(f,x,y,book,second):
    c=Y if second else G
    if book:
        f.d.rounded_rectangle((x-37,y-46,x+37,y+46),8,outline=c,width=6)
        f.line(x-21,y-43,x-21,y+43,c,5)
        f.text(x+9,y,2 if second else 1,35,c)
    elif second:
        f.d.polygon([(x-54,y+38),(x-36,y-27),(x+7,y-49),(x+40,y-22),(x+54,y+38)],fill=c)
        f.d.polygon([(x-29,y+39),(x-16,y-9),(x+8,y-16),(x+19,y-2),(x+25,y+39)],fill=BG)
    else:
        for dx,off in ((-27,10),(22,-9)):
            f.line(x+dx,y+5,x+dx,y+43,c,10)
            for dy in (-4,17):
                f.d.polygon([(x+dx-32,y+off+dy+12),(x+dx+32,y+off+dy+12),(x+dx,y+off+dy-42)],fill=c)

def pace(f,grab,n,k,u):
    if n==8:
        sec=(5.3+1.1*u,6.4+2.3*u,8.7+2.3*u,11+u)[k]
        f.pic(576,162,768,720,grab('nes',sec),NES)
        if k==1:f.arrow(429,573,129,573,G)
        if k==2:f.text(1588,686,'새로 등장',42,Y)
        if k==3:f.text(1588,517,'첫 코스',42,G)
    elif n==9:
        still(f,grab,'bros',490,520)
        sec=(12,12+3.3*u,15.3+2.7*u,18+2*u)[k]
        f.pic(1066,183,672,630,grab('nes',sec),NES)
        f.text(492,851,'바로 위',40,G)
        if k:f.text(1402,852,'다음 착지점',36,Y)
    elif n==11:
        f.pic(237,179,509,390,grab('bros',0),(0,0,764,584))
        f.pic(1222,179,416,390,grab('nes',8.7),NES)
        for j,(x,name,num,c) in enumerate(((490,'마리오브라더스',24,G),(1432,'슈퍼 마리오브라더스',40,Y))):
            f.text(x,619,name,39,WHITE)
            if k>j:
                for i in range(num//4):
                    a=x-353+i*72
                    f.d.rounded_rectangle((a,668,a+62,735),6,fill=c)
                f.text(x,808,f'{num} KB',51,c)
        if k>=1:f.text(959,630,'한 칸에 4 KB',35,M)
        if k==3:f.text(959,808,'16 KB 차이',42,WHITE)
    elif n==12:
        f.pic(130,172,741,695,grab('nes',min(10.3,6.4+1.6*(k+u))),NES)
        f.text(1390,305,'한 가지 모양',46,Y)
        brick(f,1349,385)
        if k>=2:
            f.arrow(1388,490,1388,582,G)
            for j in range(min(6,1+int(8*u)) if k==2 else 6):
                brick(f,1128+j*89,608)
            f.text(1391,788,'여러 위치에 배치',45,G)
    else:
        f.pic(140,175,736,690,grab('nes',14+2.5*(k+u)),NES)
        f.text(1365,373,'본체 한 대',55,G)
        f.text(1365,514,'넓어지는 놀이',55,WHITE)
        if k:f.text(1365,688,'옆집으로 건너간 팩',44,Y)

def tile(f,x,y,word,c,w=410,h=120):
    f.d.rounded_rectangle((x-w//2,y-h//2,x+w//2,y+h//2),18,outline=c,width=6)
    f.text(x,y,word,42,c)

def hardware(f,n,k,u):
    if n==6:
        for j,label in enumerate(('방향','동작')):
            x=532+853*j
            f.text(x,277,label,48,WHITE)
            f.d.rounded_rectangle((x-325,355,x+325,697),42,outline=M,width=7)
            if not j:
                for box in [(x-52,392,x+52,660),(x-137,474,x+137,578)]:f.d.rectangle(box,fill=G)
            else:
                for a in (x-131,x+131):
                    if k==3:f.dot(a,525,Y,85)
                    elif k==2 and a>x:f.d.rectangle((a-85,440,a+85,610),outline=R,width=12)
                    else:f.d.rectangle((a-85,440,a+85,610),fill=Y)
        f.text(1385,791,('누르기','초기형 고무 버튼','누른 채 걸리는 경우','뒤에 나온 원형 버튼')[k],43,Y)
    elif n in (10,13):
        f.text(960,247,'NES  ·  북미 판매 구성의 예',43,M)
        tile(f,448,512,'본체',G)
        if k:
            f.arrow(699,512,923,512,WHITE)
            if n==10:
                f.d.rounded_rectangle((1025,333,1690,710),32,outline=Y,width=7)
                f.text(1360,457,'슈퍼 마리오브라더스' if k>=2 else '게임 1',47,WHITE)
                f.line(1079,526,1636,526,M)
                f.text(1360,611,'덕 헌트' if k>=2 else '게임 2',47,WHITE)
            else:
                tile(f,1350,456,'로봇  R.O.B.',Y,583)
                if k>=2:f.text(1350,618,'화면 신호 → 팔 동작',42,WHITE)
            f.text(960,803,('액션 세트  ·  합본 팩' if n==10 else '디럭스 세트  ·  로봇'),46,Y)
    elif n in (14,15):
        desk=n==14
        f.text(418,265,'책장' if desk else '팩 안의 자료',48,M)
        f.text(1467,265,'책상' if desk else '본체에서 읽는 창',48,M)
        for j in (0,1):
            page(f,135,431+214*j,desk,j==1)
            tile(f,418,431+214*j,(('책 한 권','다른 책') if desk else ('숲 그림','동굴 그림'))[j],(G,Y)[j])
        f.d.rounded_rectangle((1180,353,1754,719),14,outline=WHITE,width=7)
        if k:
            c=Y if k>=2 else G
            y=645 if k>=2 else 431
            f.line(623,y,827,y,c,7)
            f.line(827,y,827,536,c,7)
            f.arrow(827,536,1180,536,c,7)
            page(f,1467,458,desk,k>=2)
            tile(f,1467,605,(('책 한 권','다른 책') if desk else ('숲 그림','동굴 그림'))[int(k>=2)],c,363)
        if k==3:f.text(960,819,'바꿔 주는 칩' if desk else '뱅크 전환  ·  같은 주소로 다른 자료 읽기',44,Y)
    elif n==16:
        tile(f,429,355,'본체의 소리',G,447)
        f.arrow(653,355,1002,355,G)
        tile(f,1270,355,'출력',WHITE)
        if k:
            tile(f,429,660,'팩의 추가 소리',Y,447)
            f.line(653,660,851,660,Y,8)
            f.arrow(851,660,851,355,Y)
            if k>=2:f.dot(851,355,Y,18)
        if k==3:f.text(1255,709,'일본판의 일부 팩',42,Y)

def neighbors(f,n,k,u):
    if n==18:
        tile(f,340,502,'가게',Y,336,305)
        for j in range(3+round(4*min(1,(k+u)/2))):
            x=678+j*169
            f.dot(x,467,G,39)
            f.d.rounded_rectangle((x-47,520,x+47,623),22,fill=G)
        f.text(952,790,('게임을 사는 줄','가게가 열리기 전','아이에게 비싼 팩','몇 개로 오래 놀려면?')[k],48,WHITE)
        return
    for j in range(3):
        x=428+j*533
        f.text(x,265,('우리 집','옆집','친구 집')[j],45,WHITE)
        if k>=1:f.text(x,391,'패미컴',38,M)
    step=0 if k<2 else (2 if k==3 else min(2,u*2.3))
    for j,c in enumerate((G,Y,R)):
        a=(j+int(step))%3
        progress=step-int(step)
        x=428+533*(a+progress*(1 if a<2 else -2))
        y=555+round(735*progress*(1-progress)) if a==2 else 555
        tile(f,round(x),y,'팩 '+str(j+1),c,224,103)
    if k==3:f.text(960,816,'각자 산 팩 1개  ·  해 본 게임 3개',48,WHITE)

def render(scene,progress,grab):
    n=int(scene)
    span=round(REFERENCE_SECONDS[scene]*60)
    count=2 if n==21 else 4
    starts=CUE_FRAMES.get(scene) or [round(i*span/count) for i in range(count)]
    t=round(progress*span)
    k=sum(t>=a for a in starts[1:])
    u=(t-starts[k])/max(1, (starts+[span])[k+1]-starts[k])
    if n in (1,2,3,4,5,7,17,20):
        f=Frame(TITLES[n-1],OFFICIAL)
        chapter(f,grab,n,k,u)
    elif n in (8,9,11,12,21):
        f=Frame(TITLES[n-1],'코스 분석  ·  슈퍼 마리오브라더스')
        pace(f,grab,n,k,u)
    else:
        f=Frame(TITLES[n-1])
        if n in (18,19):neighbors(f,n,k,u)
        else:hardware(f,n,k,u)
    return f.im
