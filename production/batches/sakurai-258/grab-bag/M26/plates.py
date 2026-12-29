from early import CaptureFrame as Frame,G,M,WHITE,Y,GRID,R,BG,ink
from kit import ramp
REFERENCE_SECONDS={f"{i:02}":17 if i!=19 else 10 for i in range(1,20)}
TITLES=["이 모험은 언제 시작됐을까?","검 한 자루를 들고","모험을 이어 가는 말","높이 올라가고 싶다면","계단 아래의 적","다른 무대에서 다시 만나다","긴 모험을 담을 자리","내일 다시 켠다면","게임 팩에 쓰인 단위","한 칸이 더 생기면","길이 갈라지는 드라이브","도착지는 같아도","집에 있는 컴퓨터에서는","누군가에겐 첫 게임기","옆자리 친구만 아는 것","그 얘기를 못 들었다면","발견할 기회를 남기는 법","그해의 다른 실험","다음 갈림길"]
CUE_FRAMES={}
FULL=(0,0,1920,1080)
def audio_windows(scene):return ()


def calendar(f,n,k,grab):
    month={2:2,3:5,4:8,5:9,7:2}[n]
    key={2:'zel' if k<2 else 'zel4',3:'dq',4:'met2' if not k else 'met3',5:'cast2',7:'disk'}[n]
    title,date,labels={
        2:('젤다의 전설','2월 21일',['첫 모험','동굴에서 검을 얻고','숲으로 나가면','어디로 갈까요?']),
        3:('드래곤 퀘스트','5월 27일',['패미컴판','오늘은 여기까지','종이에 주문을 적고','다시 입력해 이어 가기']),
        4:('메트로이드','8월 6일',['위로 가려면?','점프 높이','하이 점프','높아지는 도달 지점']),
        5:('악마성 드라큘라','9월 26일',['첫 작품','아래층의 적','공격할 순간','한 해에 시작한 네 시리즈']),
        7:('디스크 시스템','2월 21일',['기록할 곳이 필요하다','본체 아래를 보세요','젤다와 같은 날','디스크 카드의 양면'])
    }[n]
    f.text(491,243,title,50,Y)
    photo=grab(key,0)
    w,h=photo.size
    ratio=min(1,465/h)
    a,b=int(w*ratio),int(h*ratio)
    f.pic(491-a//2,528-b//2,a,b,photo,(0,0,w,h))
    f.text(1354,277,'일본   ·   1986년 '+date,44,G)
    f.text(1354,399,labels[k],49,WHITE)
    if key=='cast2' and k>=1:
        f.dot(491,580,Y,34,True)
        f.arrow(320,680,456,603,Y,6)
        f.text(491,721,'위치 비교  →',37,M)
        f.line(1105,546,1348,546,M,10)
        for j in range(5):
            x=1348+44*j
            y=546+29*j
            f.line(x,y,x,y+29,M,8)
            f.line(x,y+29,x+44,y+29,M,8)
        f.line(1105,691,1610,691,M,10)
        for y,col,role in ((507,G,'나'),(651,Y,'적')):
            f.dot(1295,y,col,27)
            f.text(1180,y,role,41,col)
        if k>=2:f.arrow(1448,651,1345,651,Y,9)
    if key=='zel' and k==1:f.dot(491,560,G,31,True)
    if key=='zel4' and k==3:
        for x,x2 in ((450,292),(530,690)):
            f.arrow(x,526,x2,498,BG,15)
            f.arrow(x,526,x2,498,'#b43221',9)
    if key=='disk' and k>=1:f.arrow(846,694,580,573,Y,8)
    if n==3 and k>=2:
        for i in range(4):
            x=1154+134*i
            f.line(x-41,577,x+41,577,G,5)
            f.dot(x,535,Y,13)
        if k==3:f.text(1354,670,'기록  →  입력  →  재개',36,M)
    if n==4 and k>=1:
        for j in range(2 if k>1 else 1):
            x=1210+300*j
            f.d.rectangle((x-71,645-110-55*j,x+71,645),fill=Y if j else G)
            f.text(x,696,['기본','1.5배'][j],38)
    for m in range(1,13):
        x=168+(m-1)*144
        f.line(x-57,790,x+57,790,Y if m==month else GRID,12)
        f.text(x,838,str(m)+'월',30,Y if m==month else M)

def route(f,n,k):
    def point(i,j):
        return 302+305*i,515+(j*2-i)*72
    for i in range(4):
        for j in range(i+1):
            for d in (0,1):f.line(*point(i,j),*point(i+1,j+d),GRID,7)
    paths=[([0,0,1,1,2],G),([0,1,1,1,2],Y)]
    for a,(path,c) in enumerate(paths):
        if a and (n==11 or k==0):continue
        end=(0,1,4,4)[k] if n==11 else 2
        for i in range(end):f.line(*point(i,path[i]),*point(i+1,path[i+1]),c,10)
        f.dot(*point(end,path[end]),c,17)
    for i in range(5):
        for j in range(i+1):
            x,y=point(i,j)
            f.dot(x,y,WHITE,12)
            if i==4:f.text(x+81,y,'ABCDE'[j],34,Y)
    if n==11:
        f.text(485,237,['출발','왼쪽과 오른쪽','2 × 2 × 2 × 2 = 16','경로 16가지  ·  도착지 5곳'][k],44,Y)
    else:
        f.text(473,236,'왼쪽 → 오른쪽',44,G)
        if k>=1:f.text(473,808,'오른쪽 → 왼쪽',44,Y)
        if k>=2:
            f.dot(*point(2,1),WHITE,36,True)
            f.text(897,410,'다시 만나요',35)
    f.text(1669,833,'경로 설명도',28,M)

def maze(f,n,k,u):
    glowing=n==17 and k>=1
    unlocked=n==15 and k>=3
    for x in range(9):
        for y in range(6):
            left,top=207+x*99,225+y*99
            wall=x in [0,8] or y in (0,5)
            c='#52645d' if wall else '#1d2d2d'
            if (unlocked and (x,y)==(4,0)) or (n==17 and (x,y)==(8,3)):c='#1d2d2d'
            f.d.rectangle((left,top,left+95,top+95),fill=c)
    if glowing:
        f.line(607,314,688,314,Y,9)
        f.line(624,325,672,325,Y,4)
    if unlocked:f.arrow(650,350,650,201,Y,11)
    if n==17 and k>=2:f.arrow(920,570,1146,570,G,12)
    x,y=650,415
    if n==16:
        x=int(650+(-1)**k*238*(1-2*u))
        y=410+int(88*ramp(u,0,1)) if k%2==0 else 498-int(88*ramp(u,0,1))
    f.dot(x,y,Y,20)
    f.dot(x,y,BG,8)
    if n==15 and k>=2:
        for pos in (1350,1500)[:1+int(k==3 or u>=.58)]:f.arrow(pos,712,pos,600,Y,11)
    f.text(1431,371,{15:'벽 앞에서',16:'힌트 없이 혼자',17:'빛이 새는 틈'}[n],58,Y)
    f.text(1431,492,{15:'비밀의 문',16:'여기에 문이 있을까?',17:'지나가도 괜찮은 곳'}[n],40)

def render(scene,progress,grab):
    n=int(scene)
    span=round(REFERENCE_SECONDS[scene]*60)
    count=2 if n==19 else 4
    starts=CUE_FRAMES.get(scene) or [round(i*span/count) for i in range(count)]
    t=round(progress*span)
    k=sum(t>=a for a in starts[1:])
    u=(t-starts[k])/max(1, (starts+[span])[k+1]-starts[k])
    source={1:'야생의 숨결  ·  지금의 모험',2:'닌텐도  ·  공식 화면',3:'스퀘어 에닉스  ·  제품 사진',4:'닌텐도  ·  공식 화면',5:'코나미  ·  공식 화면',6:'대난투  ·  용사 선택과 대전',7:'닌텐도  ·  패미컴 연혁',8:'닌텐도  ·  디스크 양면 합계',11:'아웃런  ·  경로의 수',12:'아웃런  ·  경로의 수',13:'팔콤  ·  재너두 시나리오 II',14:'닌텐도  ·  지역별 연혁',18:'픽사  ·  닌텐도'}.get(n,'얌얌코딩  ·  설명용 예시')
    f=Frame(TITLES[n-1],source)
    if n in (1,6):
        if n==1:
            sec=16+7*min(1,t/max(1,starts[3]))
            f.pic(384,163,1152,648,grab('enter',sec),FULL)
            f.text(960,849,'1986년으로' if k==3 else '다음 갈림길은 어디일까요?',38,Y)
        else:
            sec=9 if k<3 else 45.57+min((t-starts[3])/60,2.43)
            f.pic(384,163,1152,648,grab('hero',sec),FULL)
            if k==2:f.d.rounded_rectangle((395,571,712,790),12,outline=Y,width=7)
            f.text(960,849,'슈퍼 스매시브라더스 얼티밋   ·   후대의 대전 화면',33,Y)
    elif n in (2,3,4,5,7):calendar(f,n,k,grab)
    elif n==8:
        for row in range(1+(k>0)):
            y=340+243*row
            f.text(442,y,['게임 팩','양면 디스크'][row],43)
            for j in range(3 if row else 1):
                x=712+302*j
                f.d.rectangle((x,y-57,x+283,y+57),fill=G if row else Y)
        if k>=1:f.text(1061,205,'당시 일반적인 게임 팩과 비교',35,M)
        if k>=1:f.text(1697,581,'약 3배',36,G)
        if k>=2:f.text(1055,768,'진행 기록   →   내일 이어 하기',45,G)
    elif n==9:
        f.text(960,288,'메가비트 롬',61,Y)
        for i in range(8):
            x=339+i*177
            c=Y if i==0 and k==1 else G if k>=2 else M
            f.d.rounded_rectangle((x-64,425,x+64,552),11,outline=c,width=6)
            f.text(x,489,(1 if u>.4 else 0) if not i else int(i in [3,4,6]),53,c)
        if k:f.text(960,711,'스위치 하나   ·   1비트' if k==1 else '8비트   =   1바이트',57,G)
    elif n in (10,19):
        for j in range(2+int(n==10 and k==2)):
            x=482+j*480
            f.d.rounded_rectangle((x-163,365,x+163,692),12,outline=G if j<2 else Y,width=9)
            f.text(x,518,'방 '+str(j+1),50)
            if j:f.arrow(x-300,528,x-187,528,G,7)
        if n==19 or k==3:
            f.arrow(930,731,517,731,Y)
            f.text(1395,515,'열쇠로 다시 열기' if n==10 else '다음 선택은?',44,Y)
        if k==0 and n==10:f.text(960,256,'더 담을 수 있을 때',43,Y)
    elif n in (11,12):route(f,n,k)
    elif n==13:
        for j,(name,symbol) in enumerate([('지도','＋'),('괴물','!'),('아이템','★')]):
            x=446+j*514
            if j and k<2:continue
            f.d.rounded_rectangle((x-172,324,x+172,626),21,outline=G,width=8)
            if not j:
                for a,b in [(0,0),(1,0),(1,1),(1,2),(2,1),(3,1),(3,0)]:
                    xx=x-106+a*54
                    yy=393+54*b
                    f.d.rectangle((xx,yy,xx+50,yy+50),fill=Y)
            elif j==1:
                f.dot(x,478,Y,77)
                f.dot(x-29,468,BG,14)
                f.dot(x+29,468,BG,14)
            else:
                f.d.polygon([(x,399),(x+73,478),(x,558),(x-73,478)],fill=Y)
            f.text(x,711,name,47,WHITE)
        f.text(960,222,'1986년   ·   컴퓨터 게임',39,Y)
    elif n==14:
        f.text(490,293,'1985년',56,G)
        f.text(1332,293,'1986년',56,Y)
        f.line(260,418,1640,418,GRID,7)
        if k>=1:
            f.dot(490,418,G,28)
            f.text(490,547,'북미   ·   NES',48)
        if k>=2:
            f.dot(1332,418,Y,28)
            f.text(1332,547,'유럽   ·   NES',48)
        if k>=3:f.text(1332,709,'일본   ·   디스크 시스템',42,Y)
    elif n in (15,16,17):maze(f,n,k,u)
    elif n==18:
        f.text(419,349,'1986년',61,G)
        f.text(419,481,'픽사',48)
        f.text(419,595,'Luxo Jr.',64,Y)
        if k>=2:
            f.pic(963,314,698,400,grab('zel4',0),(0,0,698,400))
            f.text(1312,799,'젤다의 전설',41,Y)
        else:
            f.line(815,257,815,739,GRID,6)
            for j in range(6):
                x=971+j*134
                f.d.rectangle((x-62,382,x+62,626),outline=GRID,width=6)
                f.dot(x,557-[0,76,123,123,76,0][j],Y if j==int(u*6)%6 else G,23)
            f.text(1302,720,'움직임을 설명하는 예시',33,M)
    return f.im
