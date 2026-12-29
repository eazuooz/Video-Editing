from early import CaptureFrame as Frame,G,M,WHITE,Y,GRID,R,BG,ink
from kit import ramp
REFERENCE_SECONDS={f"{i:02}":17 if i!=25 else 10 for i in range(1,26)}
TITLES=["속도를 줄이고 더 빨리 나가는 법","왜 커비가 경주를 하게 됐을까","같은 시기에 여러 게임을 준비한다면","무엇부터 재미있어야 할까","벽이 눈앞으로 다가오는 순간","위험을 넘겼을 때의 보상","누르는 동안 줄어드는 숫자","줄어든 만큼 무엇이 차오를까","같은 코너에서 먼저 손을 떼면","한 번에 이어지는 세 동작","경주에서 기록만 노린다면","같은 도시에서 다른 준비","더 좋은 기체가 보이면","결승전이 무엇인지 모른다면","첫 칸이 열리는 순간","다음 목표를 어디까지 보여 줄까","이름이 같은 기획","어디까지 직접 챙길까","탈것 하나가 마음대로 움직이지 않으면","다시 짜는 데 걸린 시간","남아 있던 작업","다른 기체를 만들 때 바꿀 숫자","같은 계산에서 다른 손맛으로","같은 시기에 나온 세 작품","한 버튼에서 시작된 선택"]
CUE_FRAMES={}
FULL=(0,0,1920,1080)
def audio_windows(scene):return ()


def still(f,grab,key,x,y,w):
    h=round(w*.75)
    f.pic(x-w//2,y-h//2,w,h,grab(key,0),(0,0,500,375))

def reading(f,n,k,grab):
    images={1:[1,5,6],7:[1,2,3],8:[4,5,6]}[n]
    captions=['진입','푸시','드리프트','차지','출구','가속']
    numbers=['40','30','29','29','25','41']
    active={1:[2,1,0,2],7:[0,1,1,2],8:[0,1,1,2]}[n][k]
    for i,p in enumerate(images):
        x=366+594*i
        m='bend%02d'%p
        c=Y if i==active else M
        still(f,grab,m,x,425,540)
        f.text(x,674,captions[p-1],38,c)
        f.line(x-267,640,x+267,640,c,7 if i==active else 2)
        f.pic(x-175,719,152,146,grab(m,0),(393,269,500,372))
        f.text(x+69,781,numbers[p-1],57,c)
        f.text(x+71,836,'km/h',30,WHITE)

def photos(f,n,k,grab):
    if n in (11,13,25):
        left,right,first,last={
            11:('top02','city04','위에서 보는 경주','도시를 탐색하는 네 사람'),
            13:('city05','city06','보이는 기체까지 걸어서','새 기체에 탑승'),
            25:('bend06','city01','코너에서는 타이밍','도시에서는 준비')
        }[n]
        for i,key in enumerate([left,right]):
            x=511+898*i
            c=G if (i==1)==(k>=(1 if n==25 else 2)) else WHITE
            still(f,grab,key,x,482,820)
            f.text(x,847,(first,last)[i],40,c)
        return
    if n==12:
        for j,cap in enumerate(['도시에 흩어진 아이템','눈앞의 능력','상자를 열어 얻기']):
            x=360+600*j
            still(f,grab,'city0'+str(j+1),x,465,545)
            f.text(x,740,cap,38,G if j==min(2,k) else WHITE)
        return
    key,small,head,tags={
        2:('road01','2001년 10월','일본에서 방송 시작',['커비 애니메이션','대난투 DX 막바지','게임을 찾는 시청자','어떤 작품을 준비할까?']),
        4:('road02','액션에서 경주로','제작 시간을 줄이려면',['새 모험을 하나 더?','경주라는 선택','다시 달릴 이유','길이 꺾이는 자리']),
        15:('grid01','클리어 체커','시티 트라이얼',['초록색으로 열린 칸','아이템 20개 이상','조건을 달성하면 표시','세 모드 합계 360칸']),
        18:('road04','시리즈 총괄','동시에 진행한 작업',['여러 작품을 챙긴다','방송과 게임','에어라이드','화면과 소리의 분위기']),
        19:('road01','완성판 화면','기본 기체  ·  워프스타',['달리는 손맛','1년이 흘렀을 때','원하던 조작감은?','현장 참여 요청']),
        21:('city04','완성판 화면','다시 활용한 것',['코스와 기체','끝까지 남은 팀','움직임에 집중','기체마다 다른 감각']),
        23:('city08','기체의 두 계열','스타  ·  바이크',['각 계열의 동작','규칙을 함께 쓴다','각자 다른 주행 감각','오늘 탈 기체는?'])
    }[n]
    still(f,grab,key,585,520,945)
    f.text(1450,310,small,36,M)
    f.text(1450,439,head,45,G)
    f.text(1450,629,tags[k],40,Y)
    if n==15:
        f.dot(717,646,Y,33,True)
        f.arrow(1119,644,774,644,Y,5)

def turn(f,n,k,t,u,starts,grab):
    # One uninterrupted pass, then return to the actual frames of each cue.
    offset=4 if n==22 else 0
    if n==10:
        for i,(low,high,label) in enumerate([(42,110,'누르고 모으기'),(111,182,'코너에서 방향 전환'),(183,239,'놓으면 가속')]):
            x=365+i*594
            j=round(low+(high-low)*min(1.,u*1.8))
            if k==0 or k==3:j=high
            f.pic(x-272,226,544,612,grab('corner',j/60),(960,0,1920,1080))
            f.text(x,855,label,35,Y if i==max(0,k-1) or k==3 else WHITE)
        return
    if t<240:
        idx=t
    else:
        marks={5:[(70,135),(88,159),(145,180),(165,239)],
               9:[(0,58),(14,111),(112,181),(163,239)],
               22:[(10,239),(123,214),(167,239),(173,239)]}[n]
        a,b=marks[k]
        if starts[k]<240:
            u=max(0,(t-240)/max(1,starts[k+1]-240))
        idx=round(a+(b-a)*min(u*1.55,1))
    f.pic(335,157,1250,683,grab('corner',offset+idx/60),(0,14,1920,1063))
    for i,x in enumerate((648,1272)):
        label=['일찍 놓기','출구에서 놓기'][i]
        if n==22:label=['약한 추진','강한 추진'][i]
        f.text(x,853,label,37,Y if i==0 else G)
        release=112 if i==0 and n!=22 else 183
        text='진입' if idx<58 else '누르는 중' if idx<release else '벽에 닿음' if release==112 and idx>=170 else '손을 뗌'
        f.text(x+100,625,text,30,R if text=='벽에 닿음' else WHITE)
    if n==22 and idx>188:
        # Tick the actual front positions using the same acceleration law as the sled.
        import math
        dt=(idx-183)/60
        for side,strength in enumerate((.07,1.18)):
            pos=.37+dt*2.02+strength*(dt-.16*(1-math.exp(-dt/.16)))
            x=647.5+625*side+pos*1250/19.2
            f.line(x,290,x,350,G if side else Y,6)

def speed(f,k,u):
    for i,(word,end) in enumerate([('천천히 미끄러지면',.63),('더 빨리 미끄러지면',.95)]):
        y=361+i*283
        f.text(133,y,word,38,G if i==0 else Y,'l')
        f.line(631,y,1649,y,GRID,11)
        f.line(1667,y-94,1667,y+94,R,19)
        pos=631+end*min(1,u*1.4)*1018
        f.line(631,y,pos,y,M,5)
        f.dot(pos,y,G if i==0 else Y,26)
    f.text(1666,202,'벽',36,R)
    f.text(960,848,['손에 힘이 들어가는 구간','벽까지 남은 거리를 보세요','같은 시간 동안 움직인 예','방향을 바꿀 시간은?'][k],39,WHITE)

def board(f,k,u):
    labels={(2,2):'첫 바퀴',(1,2):'상자',(3,2):'점프',(2,1):'가속',(2,3):'비행'}
    for x in range(5):
        for y in range(5):
            px=285+x*139
            py=250+y*139
            c=G if x==y==2 else Y if k and (x,y) in labels else GRID
            f.d.rectangle((px-63,py-63,px+63,py+63),outline=c,width=4)
            if c!=GRID:f.text(px,py,labels[x,y],31,c)
    f.text(1376,358,'연습용 과제판',46,G)
    f.text(1376,511,['처음 한 바퀴를 완주했다','바로 붙은 네 칸의 조건','다음에는 점프를 해 볼까?','다음 도전을 고를 수 있다'][k],37,WHITE)
    f.text(1376,686,'대각선은 아직 닫혀 있다',34,M)
    if k==2:f.arrow(1050,528,788,528,Y)

def studio(f,n,k):
    if n in (3,24):
        labels=['꿈의 샘 디럭스','거울의 대미궁','게임큐브 액션 기획','에어라이드']
        notes=['이전 모험을 새로','플래그십이 제작','이후 취소','경주를 넣기로']
        if n==24:
            del labels[2]
            notes=['감수','감수  ·  플래그십 제작','기획과 감독']
        for i,(name,note) in enumerate(zip(labels,notes)):
            y=243+i*145
            c=G if i==k and n==3 or n==24 and i==[2,2,0,1][k] else WHITE
            f.text(798,y,name,42,c,'r')
            f.arrow(879,y,1032,y,c,5)
            f.text(1126,y,note,41,c,'l')
        if n==24 and k>=1:f.text(960,763,'방송 종료와 에어라이드 완성 후 독립',38,Y)
    elif n==14:
        f.text(401,515,'도시에서 쌓은 능력',43,WHITE)
        for i,(thing,cap) in enumerate([('속도','먼저 도착하기'),('비행','멀리 날기'),('공격','상대와 맞붙기')]):
            y=311+205*i
            col=Y if k==2 and i==1 else G if k==3 else M
            f.arrow(672,515,903,y,col,4)
            f.text(1080,y,thing,42,col)
            f.text(1500,y,cap,39,col)
        f.text(960,845,'어떤 경기가 나올까?',36,Y)
    elif n==17:
        for a,(title,cap) in enumerate([('닌텐도 64  ·  개발 취소','스노보드에 가까운 기획'),('게임큐브  ·  발매','코너와 차지 중심의 경주')]):
            x=517+886*a
            f.text(x,264,title,39,WHITE)
            f.text(x,770,cap,37,G if a else Y)
            if not a:
                f.line(x-272,401,x+272,656,Y,12)
                f.line(x-207,363,x-98,414,WHITE,24)
            else:
                f.d.arc((x-139,421,x+149,709),180,270,fill=G,width=14)
                f.line(x-132,564,x-132,668,G,14)
                f.arrow(x+5,428,x+239,428,G,14)
    else:
        f.text(641,320,'초기 작업 약 1년',47,M)
        f.text(1399,320,'이후 3개월 반',47,G)
        f.line(193,501,1085,501,GRID,42)
        f.line(1085,501,1345,501,G,42)
        f.line(1085,436,1085,570,Y,10)
        f.text(1085,657,'현장 복귀와 설계 수정',43,Y)
        f.text(960,818,'코스와 탈것을 미리 준비한 기간까지 봅니다.',37,WHITE)


def render(scene,progress,grab):
    n=int(scene)
    span=round(REFERENCE_SECONDS[scene]*60)
    count=2 if n==25 else 4
    starts=CUE_FRAMES.get(scene) or [round(i*span/count) for i in range(count)]
    t=round(progress*span)
    k=sum(t>=a for a in starts[1:])
    u=(t-starts[k])/max(1, (starts+[span])[k+1]-starts[k])
    if n in (1,7,8):
        f=Frame(TITLES[n-1],'닌텐도 공개 화면  ·  속도계 정수 부분')
        reading(f,n,k,grab)
    elif n in (5,9,10,22):
        f=Frame(TITLES[n-1],'유니티  ·  코너 비교 실험')
        turn(f,n,k,t,u,starts,grab)
    elif n in (3,6,14,16,17,20,24):
        f=Frame(TITLES[n-1],'원리 도식' if n in (6,14,16) else '제작 배경')
        if n==6:speed(f,k,u)
        elif n==16:board(f,k,u)
        else:studio(f,n,k)
    else:
        f=Frame(TITLES[n-1],'커비의 에어라이드  ·  닌텐도 공식 소개')
        photos(f,n,k,grab)
    return f.im
