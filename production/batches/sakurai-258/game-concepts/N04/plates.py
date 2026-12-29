from early import CaptureFrame as Frame,G,M,WHITE,Y,GRID,R,BG,ink
from kit import ramp
REFERENCE_SECONDS={f"{i:02}":17 if i!=29 else 10 for i in range(1,30)}
TITLES=["숫자가 오르면 어디로 날아갈까","처음 네 사람이 만난 날","평면 그림에서 움직이는 카메라로","네 사람이 보는 곳","카메라를 갈아타는 모험","어디까지 만들면 시험할 수 있을까","격투 게임 용왕","먼저 남긴 움직임","공중에서 갈리는 다섯 방향","좋은 반응을 얻고도 기다린 이유","둘 중 무엇부터 끝낼까","한 발 먼저 다가가면","한 대 맞은 뒤엔 누가 고를까","쌓이는 피해와 달라지는 거리","같은 자리에서 같은 힘으로","발판을 벗어난 뒤의 한 수","처음 장면을 거꾸로 읽기","생각한 기술을 바로 쓰려면","끝 위치가 같은 두 입력","손끝에서 속도를 읽는다","여덟 얼굴과 네 개의 물음표","한 명을 먼저 알게 되는 길","우리 집에서 처음 켠 게임","익숙한 얼굴의 대가","말로 먼저 풀어야 했던 규칙","눈을 감아도 떠오르는 목소리","오늘은 어떤 판이 좋을까","둘이 남은 뒤의 한 판","다음 한 수를 두 사람에게"]
CUE_FRAMES={}
FULL=(0,0,1920,1080)
def audio_windows(scene):return ()


# Editorial excerpts of the later release. Keep the HUD and a consistent scale.
REPLAY={
    1: ([27.82,28.55,29.06,29.45,29.80],['러플레의 누적 대미지','21.3%  →  40.5%','왼쪽으로 난 흔적','다음 공격은 어디로?']),
    12:([25.67,25.67,27.16,27.92,28.06],['두 사람 사이의 거리','오른쪽 위에서 내려온다','빨간 실드를 켠다','기다릴까, 파고들까?']),
    17:([28.23,28.60,29.32,30.21,31.31],['맞기 직전','40.5%로 계속하는 대전','왼쪽에 착지','양쪽에서 거리 재기']),
    28:([27.75,27.75,27.85,29.92,31.37],['두 사람만 남은 판','아이템을 끈다고 가정','실드가 풀린 뒤','다음에 닿을 자리'])
}

def replay(f,n,k,t,u,grab):
    beats,labels=REPLAY[n]
    # The preview fits inside the first line. Restart at the lead-in, even on a fast read.
    start,end={17:(28.23,30.21),28:(27.75,30.16)}.get(n,(beats[0],beats[-1]))
    length=round(60*(end-start))
    split=CUE_FRAMES.get(f'{n:02}',[0,255])[1]
    preview=t<min(length,split)
    if preview:
        at=start+t/60
        caption='기본 속도'
    else:
        phase=u if k else (t-length)/max(1,split-length)
        at=beats[k]+(beats[k+1]-beats[k])*min(1,phase*1.35)
        if n in (12,28) and k==0:at=end
        caption='구간별 관찰'
    f.text(1546,265,caption,34,M)
    label=labels[k]
    if n==1 and k==1 and at<28.94:label='피치가 공격하면?'
    if n==17 and k==1 and at<28.94:label='다시 보는 한 대'
    if n==28 and k==2:
        # Let the viewer see the shield go out before returning to the wider exchange.
        if u<.28:
            at=27.85+.17*(u/.28)
        else:
            at=28.02+1.90*min(1,(u-.28)/.67)
        if int(at*60000/1001+1e-6)<1676:label='실드가 보일 때'
    f.pic(73,195,1184,666,grab('peach',at),FULL)
    f.text(1546,376,'두 사람의 위치' if preview else label,41,Y)
    if n in (1,17):
        f.d.rounded_rectangle((619,713,763,836),radius=18,width=6,outline=Y)
        if n==1 or k<2:
            f.text(1546,588,'맞기 직전   21.3%',37,WHITE)
            if not preview and k>=1 and at>=28.94:f.text(1546,685,'맞은 뒤   40.5%',39,G)
        else:
            f.text(1546,590,'러플레      피치',34,WHITE)
            f.arrow(1520,675,1360,675,G)
            f.arrow(1570,675,1730,675,Y)
    else:
        f.text(1546,565,'공격을 재는 순간',34,M)
        # The shield is visible from frame 1665 through 1675 at 60000/1001 fps.
        src=int(at*60000/1001+1e-6)
        stage=0 if src<1665 else 1 if src<1676 else 2
        for j,what in enumerate(['접근','실드','해제']):
            x=1386+j*164
            f.dot(x,654,G if j==stage else GRID,17)
            f.text(x,730,what,32,WHITE)

SIZE={'four':(256,193),'shield':(256,192),'throw':(256,192),
      'launch':(540,210),'returning':(540,229),'stick':(540,155),
      'roster':(540,282),'profile':(256,191),'edge':(256,191),
      'start':(256,192),'rule':(256,193),'stage':(256,192),'fire':(270,192)}
def still(f,grab,key,cx,cy,w):
    iw,ih=SIZE[key]
    h=round(w*ih/iw)
    f.pic(cx-w//2,cy-h//2,w,h,grab(key,0),(0,0,iw,ih))

def archive(f,n,k,u,grab):
    if n==22 and k==0:
        still(f,grab,'four',556,528,881)
        f.dot(866,542,Y,97,True)
        f.text(1447,398,'한 명에게서 출발',41,Y)
        f.text(1447,552,'링크',46,G)
        return
    if n==8:
        for i,(key,what) in enumerate([('shield','실드'),('throw','던지기')]):
            x=508+i*897
            still(f,grab,key,x,502,797)
            f.text(x,842,what,39,G if k==1 and i==0 else WHITE)
        return
    if n==19:
        still(f,grab,'stick',960,375,1404)
        for j,(label,x,c,travel) in enumerate([('천천히',295,G,.82),('튕기기',1054,Y,.20)]):
            pos=min(1,max(0,(k+u-j-.10)/travel))
            f.text(x+236,659,label,37,c)
            f.line(x,747,x+472,747,GRID,8)
            f.line(x+472,717,x+472,777,WHITE,5)
            if pos:f.line(x,747,x+round(472*pos),747,c,9)
            f.dot(x+round(472*pos),747,c,20)
        f.note('같은 끝 위치까지의 시간  ·  입력 예시')
        return
    if n in (14,16,21):
        key,notes={
           14:('launch',['피해가 쌓인다','아래쪽 퍼센트','멀어지는 착지 지점','다음 공격은 닿을까?']),
           16:('returning',['발판 밖','공중 점프  →  위 필살기','복귀  ·  발판으로 돌아오기','발판의 끝과 탈락 경계는 다르다']),
           21:('roster',['대전 준비','누구를 고를까?','처음 만나는 8명  +  물음표 4개','가장 먼저 눈에 들어온 얼굴은?'])
        }[n]
        still(f,grab,key,960,479,1172 if n==21 else 1412)
        f.text(960,842,notes[k],43,Y)
        return
    if n==27:
        for j,(key,what) in enumerate([('rule','규칙 선택'),('stage','무대 선택'),('fire','아이템 쟁탈')]):
            x=391+j*569
            still(f,grab,key,x,490,512)
            f.text(x,761,what,39,G if j==min(2,k) else WHITE)
        return
    key,notes={
        2:('four',['1999년  ·  첫 대난투','한 무대의 네 사람','아래쪽에 4개의 숫자','얼굴이 먼저였을까?']),
        22:('profile',['한 명에게서 출발','열두 명의 주인공','다른 사람의 플레이','처음 고르고 싶은 인물']),
        23:('four',['집에서 만난 선택 화면','이미 아는 얼굴','닌텐도 주인공의 만남','오른쪽의 링크']),
        25:('edge',['대전 경험이 있어도','발판의 끝을 지키기','공식 공략  ·  스매시브라더스 도장','출시 후의 반응']),
        26:('start',['여럿이 뛰는 화면','성우 기용','커비의 공식 목소리','소리로 기억하는 인물'])
    }[n]
    still(f,grab,key,556,528,881)
    for j,note in enumerate(notes):
        if j<=k:f.text(1447,329+j*135,note,38 if j!=k else 41,Y if j==k else M)
    if n==2 and k>=2:f.d.rounded_rectangle((134,743,983,847),radius=19,width=6,outline=Y)
    if n==23 and k==3:f.dot(866,542,Y,97,True)

def plan(f,n,k,u):
    import math
    v=(k+u)/4
    if n==3:
        # Rotate a three-dimensional set of coordinates around world Y.
        theta=.53+v*math.pi
        def point(x,y,z):
            a=x*math.cos(theta)-z*math.sin(theta)
            b=z*math.cos(theta)+x*math.sin(theta)
            return (round(952+166*a),round(540-158*y+52*b))
        obj=[point(x,y,z) for y in [-1,1] for x,z in [(-1,-1),(1,-1),(1,1),(-1,1)]]
        for i,p in enumerate(obj):
            f.line(*p,*obj[4*(i//4)+(i+1)%4],G if i%4==0 else M,7)
            if i<4:f.line(*p,*obj[i+4],Y if i==0 else M,6)
        f.dot(*obj[4],Y,19)
        f.text(344,523,'같은 꼭짓점',41,Y)
        f.text(1539,523,'시점 이동',41,WHITE)
        f.note('1996년  ·  입체를 보는 연습')
        return
    if n in (4,5):
        if n==4:
            f.d.rectangle((462,241,1458,765),outline=M,width=6)
            for j,(x,y,c) in enumerate([(682,389,Y),(1281,421,R),(589,616,G),(1081,650,WHITE)]):
                x+=round(57*math.sin(j+6*v))
                f.dot(x,y,c,40,True)
                f.text(x,y,str(j+1),37,c)
            f.note('한 대의 카메라 안에 네 사람')
        else:
            f.line(393,691,1129,691,M,7)
            f.line(393,513,949,513,M,7)
            f.line(949,513,949,243,M,7)
            f.line(1129,691,1129,243,M,7)
            f.d.polygon([(338,597),(926,524),(926,680)],fill=GRID)
            f.d.polygon([(1039,180),(956,501),(1121,501)],fill=GRID)
            f.text(256,597,'가',43,G)
            f.text(1218,250,'나',43,Y)
            f.text(1510,540,'감시 카메라',44,M)
            r=max(0,min(1,(v-.04)*1.34))
            x,y=min(1038,421+r*997),601-max(0,r*997-617)*.76
            if x<=926 or y<=501:
                f.dot(x,y,G if x<=926 else Y,22)
            else:
                f.dot(x,y,M,23,True)
                f.text(1510,734,'시야 밖',38,R)
            f.text(1510,630,'나  ·  세로 복도' if k>=2 else '가  ·  가로 복도',38,Y if k>=2 else G)
            f.note('시야 전환을 설명하는 가상의 복도')
        return
    if n==9:
        f.line(391,777,1541,777,M,15)
        for x,y in [(677,658),(1264,658),(970,293)]:
            f.line(x-127,y,x+127,y,G,10)
        f.dot(972,509,Y,60,True)
        f.text(972,508,'중립',34,Y)
        if k>=1:
            for a,b,c,d,x,y,word in [(883,509,645,509,578,509,'뒤'),(1061,509,1299,509,1360,509,'앞'),(972,435,972,370,1040,382,'위'),(972,583,972,692,1041,667,'아래')]:
                f.arrow(a,b,c,d,WHITE)
                f.text(x,y,word,36,WHITE)
        f.note('오른쪽을 향한 상태  ·  공중 공격 다섯 가지')
        return
    if n==13:
        for i,label in enumerate(['공격하는 사람','맞은 사람']):
            y=414+i*225
            f.text(301,y,label,42,WHITE)
            for j in range(6):
                x=627+198*j
                on=6*v>=j
                f.dot(x,y,G if on and i==0 else R if on else GRID,45,True)
                f.text(x,y,str(j+1) if i==0 else '…',34,WHITE if on else M)
        f.note('첫 타가 닿으면 마지막까지 이어진다는 가정')
        return
    if n==15:
        for i,dist in enumerate([238,760]):
            y=392+296*i
            f.text(288,y-28,['피해가 적을 때','피해가 클 때'][i],40,WHITE)
            f.line(522,y+39,1235,y+39,M,14)
            f.dot(640,y,G,21)
            reach=max(0,min(1,(k+u-.28-i*.94)*1.8))
            prev=(743,y)
            for j in range(1,round(51*reach)+1):
                pct=j/51
                pt=(743+dist*pct,y-(111+44*i)*4*pct*(1-pct))
                f.line(*prev,*pt,Y,6)
                prev=pt
            f.dot(*prev,Y,22)
            if k>i:f.text((1188 if not i else 1522),y+(79 if not i else 112),'한 걸음' if not i else '복귀 경로 확인',36,G)
        f.note('같은 힘과 출발점  ·  설명용 거리 비교')
        return

    if n==18:
        for i,(label,buttons) in enumerate([('긴 입력을 예로 들면',['↓','↘','→','↓','↘','→','A']),('지금 고른 동작',['→','A'])]):
            y=379+i*254
            f.text(366,y,label,43,M if not i else G)
            for j,b in enumerate(buttons):
                x=789+j*141
                active=(k+u>i*2+1.5*j/len(buttons))
                c=G if active and i else (Y if active else GRID)
                f.dot(x,y,c,50,True)
                f.text(x,y,b,46,c)
        f.note('방향과 버튼을 조합하는 예')
        return
    if n==20:
        f.text(323,243,'기울임',37,WHITE)
        f.arrow(322,723,322,300,M)
        f.arrow(322,723,1680,723,M)
        f.text(1646,786,'시간',35,M)
        f.line(339,359,1625,359,GRID,4)
        f.text(1471,304,'같은 끝 위치',34,M)
        for j,(period,c,tx,ty,word) in enumerate([(1077,G,1230,591,'천천히'),(270,Y,736,282,'빠르게')]):
            if k<j:continue
            x=min(period,round(1100*min(1,(k+u-j)*1.2)))
            f.line(351,697,351+x,697-338*x/period,c,9)
            f.dot(351+x,697-338*x/period,c,14)
            f.text(tx,ty,word,42,c)
        f.note(['세로축  ·  스틱을 기울인 정도','입력 시간의 차이  ·  설명 모형','옆으로 튕기며 공격  →  스매시 공격','위로 튕기기  →  점프'][k])
        return
    compare={
        6:[('기획과 미술','모델과 동작'),('프로그램','조작과 반응'),('소리','청각 피드백')],
        7:[('시험판','격투 게임 용왕'),('시험할 대상','이름 없는 네 사람'),('아직 없는 것','필살기 · 아이템 · 긴급 회피')],
        10:[('기획 두 가지','모두 좋은 평가'),('이미 진행 중인 일','마더 3  ·  초기 에어라이드'),('새로 필요한 것','함께 만들 사람')],
        11:[('먼저 필요한 것','완성까지 짧은 시간'),('로봇 모험','약 2년으로 예상'),('네 사람 대전','먼저 제작')],
        24:[('익숙한 얼굴','서로 맞붙으면?'),('직접 해본 사람','대전의 재미'),('해보기 전 걱정','좋아하던 인물의 충돌')],
        29:[('쌓인 피해','거리와 다음 수가 바뀐다'),('규칙 고르기','여럿이 난전  ·  둘이 대결')]
    }[n]
    if n==7:
        for i in range(4):
            f.dot(765+130*i,257,G if i<=k else M,29,True)
    for j,(a,b) in enumerate(compare):
        y=(392+157*j) if len(compare)==3 else 404+j*231
        c=G if j==0 else Y if j==1 else WHITE
        f.text(467,y,a,43,WHITE)
        f.arrow(759,y,1033,y,c)
        if (k+u)*len(compare)/(2 if n==29 else 4)>=j:
            f.text(1415,y,b,41,c)

def render(scene,progress,grab):
    n=int(scene)
    span=round(REFERENCE_SECONDS[scene]*60)
    count=2 if n==29 else 4
    starts=CUE_FRAMES.get(scene) or [round(i*span/count) for i in range(count)]
    t=round(progress*span)
    k=sum(t>=a for a in starts[1:])
    u=(t-starts[k])/max(1, (starts+[span])[k+1]-starts[k])
    if n in REPLAY:
        f=Frame(TITLES[n-1],'얼티밋  ·  후속작 대전')
        replay(f,n,k,t,u,grab)
    elif n in (2,8,14,16,19,21,22,23,25,26,27):
        f=Frame(TITLES[n-1],'초대 대난투  ·  정지 자료')
        archive(f,n,k,u,grab)
    else:
        f=Frame(TITLES[n-1],'원리 도식')
        plan(f,n,k,u)
    return f.im
