from early import CaptureFrame as Frame,G,M,WHITE,Y,GRID,R,BG,ink
from kit import ramp
REFERENCE_SECONDS={f"{i:02}":17 if i!=15 else 10 for i in range(1,16)}
TITLES=["대전 규칙을 그대로 가져온다면","게임을 켜고 끌 때까지","한 사람을 그리는 데 쓴 면","회전하는 우승컵","위에서 보면 보이는 것","표면에 그릴 수 있는 칸","새 기계에 담을 수 있던 것","디스크에서 이어지는 연주","오케스트라에서 공연장까지","처음 몇 초에 보여 줄 것","싸우지 않아도 만나는 얼굴","같은 수고가 다르게 보이는 곳","구경하는 재미","출시 직후와 그 뒤","후속작에서 달라진 순간"]
CUE_FRAMES={}
FULL=(0,0,1920,1080)
def audio_windows(scene):return ()


STILLS={'blow':(132,115),'damage':(132,115),'out':(162,141),
        'choose':(132,111),'stage':(132,111),'four':(118,101),
        'four64':(256,193),'travel':(147,126)}
def still(f,grab,key,cx,cy,w):
    iw,ih=STILLS[key]
    h=round(w*ih/iw)
    f.pic(cx-w//2,cy-h//2,w,h,grab(key,0),(0,0,iw,ih))

def history(f,n,k,grab):
    if n in (1,2):
        keys,labels,footer={
         1:(['blow','damage','out'],['맞는 순간','피해가 쌓인다','더 멀리 날아간다'],
            ['장면마다 아래쪽 피해율을 보세요','같은 대전 규칙','지금 보이는 장면은 DX','후속작에서 어디를 바꿀까?']),
         2:(['choose','stage','four'],['선수 고르기','무대 고르기','네 사람이 맞붙는 순간'],
            ['곳곳을 바꾼다','시작 전에 고르는 것','부딪힐 때 보고 듣는 것','한 사람을 만들 때부터'])
        }[n]
        for i,key in enumerate(keys):
            x=372+588*i
            hot=(n==1 and k in (0,2,3)) or (n==2 and (not k or (k==1)==(i<2)))
            still(f,grab,key,x,458,496)
            col=G if hot else M
            f.line(x-242,691,x+242,691,col,6 if hot else 2)
            f.text(x,745,labels[i],37,col)
            if i!=2:f.arrow(x+266,460,x+312,460,Y,5)
        f.text(960,850,footer[k],40,Y)
    elif n==3:
        still(f,grab,'four64',578,514,880)
        f.text(1459,285,'캐릭터 한 명당',40,WHITE)
        for i,(s,limit) in enumerate([('평소  약 300개',3),('3인 이상  약 200개',2)]):
            if k<=i:continue
            y=393+i*170
            col=(Y,G)[i]
            f.text(1194,y,s,38,col,'l')
            f.line(1198,y+62,1717,y+62,GRID,30)
            f.line(1198,y+62,1198+173*limit,y+62,col,30)
        if k==3:
            for a,b in zip([(1197,799),(1260,704),(1323,799)],[(1260,704),(1323,799),(1197,799)]):
                f.line(*a,*b,Y,5)
            f.text(1530,760,'면 하나가 폴리곤',35,Y)
    else:
        still(f,grab,'travel',589,515,810)
        f.text(1449,315,'닌텐도 게임큐브',46,G)
        f.text(1449,443,'2001년  일본 발매',38,WHITE)
        if k>0:f.text(1449,586,['','개발 환경의 변화','발판 뒤로 펼쳐진 풍경','게임을 담는 매체까지'][k],39,Y)
        if k==3:
            f.dot(1450,749,Y,104,True)
            f.dot(1450,749,Y,21,True)

def cup(f,n,k,t,u,grab,starts):
    if n==10:
        for i,(at,cap) in enumerate([(1.1,'옆선'),(4.15,'위에서 본 입구'),(8.6,'면의 경계')]):
            x=370+i*590
            f.pic(x-252,268,504,420,grab('cups',at),(1008,140,1912,893))
            f.text(x,751,f'{i+1}   {cap}',39,G if i<=k else M)
        f.text(960,853,'시연을 위한 스토리보드',37,Y)
        return
    if n==11 or n==12 and k in (1,2):
        at=(t%240)/60
        if n==11:
            f.pic(174,185,716,665,grab('cups',at),(998,130,1882,951))
            f.text(1370,314,'수집 화면을 만든다면',45,G)
            for i,s in enumerate(['이름     우승컵','등장 작품     태엽 권투','첫 승리를 거두면 획득']):
                if i<=k:f.text(1143,439+i*93,s,39,WHITE,'l')
            if k==3:f.text(1370,801,'DX 제작 협력   크리처스 등',35,Y)
        else:
            f.line(116,238,1804,238,GRID,3)
            f.pic(1473,261,308,173,grab('cups',at),FULL)
            f.text(960,553,'구석에 작게 쓰면',57,WHITE)
            f.arrow(1230,551,1495,445,G,5)
            f.text(960,684,'반짝이는 면이 몇 개 보이나요?',45,Y)
        return
    if n==5:
        # Hold the top view for both counts. Unfold the band as the narration moves to faces.
        at=4+1.35*(k+u)/2 if k<2 else 8+((t-starts[2])%240)/60
        labels=('3변','12변') if k<2 else ('띠 하나   3 × 2 = 6','띠 하나   12 × 2 = 24')
    else:
        at=(4 if n==13 and k==0 else 0)+(t%240)/60
        labels={4:('둘레 3변','둘레 12변'),
                12:('전시 화면','돌려 보세요'),13:('꺾이는 테두리','움직이는 빛') if k<2 else ('처음 보던 옆선','한결 매끈해진 옆선'),
                15:('한 판을 즐기고','구경하는 시간까지')}[n]
    if n==4:
        if k>=1:f.text(960,188,'두 컵의 높이와 최대 반지름은 같아요',38,WHITE)
        f.pic(336,228,1248,607,grab('cups',at),(0,20,1920,954))
    else:
        f.pic(276,148,1368,706,grab('cups',at),(0,20,1920,1011))
    for i,s in enumerate(labels):f.text(616+688*i,852,s,35,[Y,G][i])

def texture(f,k):
    for i,side in enumerate((64,32)):
        if i>0 and k<2:continue
        x=270+847*i
        for j in range(side+1):
            s=j*(512//side)
            f.line(x+s,260,x+s,772,GRID,2)
            f.line(x,260+s,x+512,260+s,GRID,2)
        for j in range(side):
            y=side//4+int(abs(j-side*.48)*.73)
            step=512//side
            a=x+j*step
            b=260+y*step
            f.d.rectangle((a,b,a+step-2,b+step-2),(Y,G)[i])
        f.text(x+256,198,f'{side} × {side}',39,WHITE)
        if k==3:f.text(x+256,837,f'{side*side:,}칸',42,(Y,G)[i])
    if k==3:f.text(951,508,'¼',64,Y)

def playback(f,k,u):
    import math
    f.dot(430,505,G,257,True)
    f.dot(430,505,G,51,True)
    for i in range(4):
        a=math.radians(90*(u+k)+90*i)
        f.line(430+72*math.cos(a),505+72*math.sin(a),430+235*math.cos(a),505+235*math.sin(a),GRID,6)
    f.text(430,838,'광디스크',37,G)
    if not k:
        f.text(1280,478,'카트리지에서 광디스크로',50,Y)
        return
    f.arrow(728,499,853,499,Y)
    for j in range(3):
        x=941+295*j
        active=k-1==j
        if j>k:continue
        f.text(x+119,311,f'구간  {j+1}',38,WHITE)
        for a in range(45):
            h=8+abs(42*math.sin(a*.44+j)+55*math.cos(a*.11+j))
            col=Y if active and a/45<u else G if active else M
            f.line(x+5*a,499-h,x+5*a,499+h,col,3)
        if active:
            f.text(x+119,674,'재생 중',41,Y)
            f.line(x+u*225,363,x+u*225,625,Y,4)
        elif j==k:f.text(x+119,674,'다음 준비',38,G)
    f.text(1330,826,'스트리밍 재생' if k==3 else '한 구간씩 미리 읽는다',39,WHITE)

def branches(f,n,k,u):
    if n==9:
        f.text(450,237,'오케스트라 편곡',48,Y)
        import math
        for j in range(3):
            r=150+j*100
            for i in range(7+j*2):
                a=math.radians(207+126*i/(6+j*2))
                f.dot(450+r*math.cos(a),735+r*math.sin(a),[G,Y,WHITE][j],23)
        f.dot(450,735,R,28)
        f.text(450,817,'지휘',33,M)
        if k:
            f.arrow(816,526,1053,526,G)
            f.text(1420,339,'PRESS START',59,G)
            if k>=2:
                for j in range(10):f.dot(1180+j*53,469,Y if k>2 or j<=u*10 else GRID,15)
                f.text(1420,567,'10년간 이어진 공연',43,Y)
            if k>=3:f.text(1420,764,'후속작에서 여러 작곡가와 협업',37,WHITE)
    else:
        f.line(264,402,1654,402,GRID,8)
        for i,(x,s,detail) in enumerate([(284,'일본','2001년 11월'),(705,'미국','2001년 12월'),(1168,'결산','2002년 3월'),(1618,'유럽','2002년 5월')]):
            if i==2 and k==0:continue
            c=G if i!=2 else Y
            f.dot(x,402,c,21)
            f.text(x,264,s,43,c)
            f.text(x,334,detail,33,WHITE)
        if k:
            f.text(520,605,'100만 장 돌파',64,Y)
            f.text(520,719,'닌텐도 2002년 3월기 보고서',35,WHITE)
        if k>=2:
            f.line(955,542,955,786,GRID,4)
            f.text(1404,605,'누적 판매 1위' if k==3 else '그 후의 판매 순위는?',57,G)
            f.text(1404,719,'게임큐브 전체 작품  ·  개발 회고',35,WHITE)


def render(scene,progress,grab):
    n=int(scene)
    span=round(REFERENCE_SECONDS[scene]*60)
    count=2 if n==15 else 4
    starts=CUE_FRAMES.get(scene) or [round(i*span/count) for i in range(count)]
    t=round(progress*span)
    k=sum(t>=a for a in starts[1:])
    u=(t-starts[k])/max(1, (starts+[span])[k+1]-starts[k])
    if n in (1,2,3,7):
        f=Frame(TITLES[n-1],('초대 대난투' if n==3 else '대난투 DX')+'  ·  닌텐도 공식 소개')
        history(f,n,k,grab)
    elif n in (4,5,10,11,12,13,15):
        f=Frame(TITLES[n-1],'유니티  ·  우승컵 실험')
        cup(f,n,k,t,u,grab,starts)
    else:
        f=Frame(TITLES[n-1],{6:'텍스처  ·  같은 크기로 확대',8:'재생 원리',9:'편곡에서 공연으로',14:'대난투 DX'}[n])
        if n==6:texture(f,k)
        elif n==8:playback(f,k,u)
        else:branches(f,n,k,u)
    return f.im
