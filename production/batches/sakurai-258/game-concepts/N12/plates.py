from early import CaptureFrame as Frame,G,M,WHITE,Y,GRID,R,BG,ink
from kit import ramp
REFERENCE_SECONDS={f"{i:02}":17 if i!=37 else 10 for i in range(1,38)}
TITLES=["메탈 소닉을 고를 수 있을까?","다음 작품에서 누구를 남길까요?","새 기계가 공개되기 전","선수 한 명이 떠나면 무엇이 남을까?","같은 팀이 다음 작품을 맡는다면","빠진 선수를 세어 보세요","한 명이 돌아온다는 약속","팀이 흩어지기 전에","두꺼운 기획서 속 한 줄","한 동작을 고치려고 멈춰 보면","빨라지면 누가 먼저 힘들까요?","두 작품 사이에서 고른 속도","점프 하나로 달라지는 거리","쫓아갈 수 있는 시간을 그려 보면","두 기종에서 놀던 무대를 한곳에","같은 풍경에서 발판만 바꾼다면","더 많이 담아야 하는데 자리는 줄어요","음악을 따로 내려받게 할까?","혼자 시작한 밤에 할 일","수집품을 전투에 쓸 수 있다면","무슨 힘을 데려갈지 고르세요","처음 만난 상대의 이름표","몸과 무대와 규칙을 한데 묶으면","모으려고 싸우고 다시 데려가고","다음 한 판을 내가 골라요","강한 친구를 데려갈수록","전투 하나를 더 만들 때 생기는 일","세 번에 걸쳐 달라진 기대","선택 창에 다시 빈자리가 생긴 날","새 파이터에 따라붙는 규칙","문을 닫아 두고 함께 만드는 일","방금 늦은 건 내 손일까요?","발매 뒤에도 3년","빈칸 하나를 더 만들기 전에","아홉 번째 손님을 부른다면","선택 창 밖에서 만난 한 명","한 칸에 담긴 일"]
CUE_FRAMES={}
FULL=(0,0,1920,1080)
def audio_windows(scene):return ()


SHOTS={int(k):v for k,v in {"1":["smash",12.15,13.1],"7":["tie",2.35,4.35],"10":["peach",19.32,22.56],"11":["hero",42.85,52.5],"13":["peach",28.55,31.42],"21":["smash",29.2,38.72],"22":["smash",44.05,45.31],"23":["smash",47.2,60.5],"24":["smash",65.5,78.9],"25":["smash",1.25,10.1],"29":["hero",8,9.22],"30":["hero",53.25,64.38],"32":["hero",62,71.35],"34":["hero",8,9.22],"36":["smash",81,96.2]}.items()}
PHOTOS={int(k):v for k,v in {"2":["info4","info12"],"4":["info31","rules9"],"6":["info12","info4","info5"],"12":["what1","what2"],"15":["stage9","stage8"],"16":["stage2"],"19":["rules1","sp2"],"27":["sp3","sp4"]}.items()}
LABEL={"info4":"얼음 타기","info12":"스네이크","info5":"울프","info31":"불꽃과 타격","rules9":"위로 날아가는 선수","what1":"위를 노린 공격","what2":"공중에서 주고받기","stage9":"움직이는 얼음","stage8":"집 안에서 대전","stage2":"평평한 바닥과 발판","rules1":"원래 대전의 구성","sp1":"간식으로 레벨 올리기","sp2":"유적 탐색","sp3":"도장에서 배우기","sp4":"새로 얻은 스피릿"}
OBSERVE={
    1:['상대의 이름','선택 창에서 찾기','모든 선수가 돌아왔다면','어디서 온 상대일까?'],
    7:['몸을 돌리고','두 팔을 들고','기억하던 동작','선수마다 다른 권리자'],
    10:['불꽃이 닿는 순간','얼마나 뜰까요?','동작과 소리까지','평균 70~100개 후보'],
    11:['용사 한 명과 커비 넷','다음 타격','내 위치는 어디죠?','어떤 속도가 좋을까?'],
    13:['다시 내려오는 순간','한 발 더 갈 시간','떠 있는 시간','다음 타격의 시점'],
    21:['스피릿','대전에 가져갈 힘','이브이  ·  Lv.31','시크와 함께'],
    23:['금속이 된 몸','체크무늬 언덕','선수 + 무대 + 규칙','메탈 소닉전'],
    24:['승리하면 얻는 힘','성장하는 스피릿','출전 전 선택','다음 전투의 동료'],
    25:['등불의 별','동료를 잃은 시작','한 명씩 되찾기','다음에 갈 곳'],
    29:['조커 참전 소식','특전 뻐끔플라워','추가 파이터','선택된 선수  ·  용사'],
    32:['점심시간 대전 검사','연결 상태의 영향','입력과 화면 사이','함께 보던 한 장면'],
    34:['다음 게임을 만든다면','선수 한 명 추가','모두와 새로 만나요','무대와 규칙까지'],
    36:['다시 만난 메탈 소닉','누구를 만들까?','어떤 한 판을 만들까?','한 자리의 가치']
}

def full(f,src,x,y,w):
    h=round(w*src.height/src.width)
    f.pic(round(x-w/2),round(y-h/2),w,h,src,(0,0,*src.size))

def film(f,grab,n,t,k,starts):
    key,a,b=SHOTS[n]
    second=t/60
    when=a+second%(b-a)
    tag='실황  ·  기본 속도'
    if n in (7,10,13):
        if second>=b-a:
            when=a+(second-(b-a))/3%(b-a)
            tag='다시 보기  ·  1/3 속도'
    if n==7 and second<b-a:tag='소개 영상  ·  기본 속도'
    if n==24 and k in (1,2):
        when=32.8
        tag='전투 전 선택  ·  정지'
    if n in (1,22,34):
        tag='멈춰 보기'
        when={1:12.5,22:44.8,34:8.8}[n]
        if n==1 and k>0:key,when='hero',8.8
        if n==22 and k==0:when=12.5
    if n==29:
        if k<2:
            when=8.8
            tag='발매 후의 명단'
        else:when=13+(t-starts[2])/60%11.2
    if n==21:
        when=(min(32.78,29.2+second) if k<2 else 32.8 if k==2 else 37.28)
        if when>=32.78:tag='선택한 조합  ·  정지'
    if n==30 and k<2:
        when=57.4
        tag='멈춰 보기'
    elif n==30:when=53.25+(t-starts[2])/60%11.1
    frame=grab(key,when)
    full(f,frame,711,511,1240)
    x=1584
    f.text(x,246,tag,32,G)
    if n==22:
        if k<2:
            f.text(x,438,'메탈 소닉',55,Y)
            f.text(x,531,'파이터  ·  소닉',39)
        else:
            # Condition line in the lower left of the battle introduction.
            f.pic(1360,443,455,48,frame,(81,991,510,1036))
            f.d.rectangle([147,803,419,833],outline=Y,width=4)
            f.text(x,615,'상대는 금속 상태',39,Y)
        return
    if n==30:
        if k<2:
            f.pic(1360,348,448,203,frame,(0,894,403,1077))
            f.d.rectangle([95,795,244,858],outline=Y,width=4)
            # The enlarged meter is above the hit points.
            f.line(1366,410 if k else 531,1617,410 if k else 531,Y,5)
        else:
            f.text(x,410,'용사',52,G)
            f.text(x,508,'주문과 마력',39)
        f.text(x,670,['남은 체력  HP','주문에 쓰는 MP','각자의 싸움법','첫 공개 영상'][k],38,Y)
        return
    if n==24 and k in (1,2):
        if k==1:
            f.d.rounded_rectangle((212,622,366,679),10,outline=Y,width=5)
            f.pic(1396,410,375,140,frame,(194,702,439,794))
        else:
            f.d.rounded_rectangle((722,346,1275,605),16,outline=Y,width=6)
            f.text(x,455,'서포터 두 자리',39,G)
    elif n==10 and second>=b-a and 19.88<=when<=20.75:
        f.arrow(386,344,536,477,BG,15)
        f.arrow(386,344,536,477,Y,8)
        f.text(x,432,'피치  ·  불꽃에 맞는 중',34,G)
    elif n==13 and second>=b-a and 28.96<=when<30.09:
        f.text(x,438,'날아가는 시간',36,G)
        f.line(1398,509,1768,509,GRID,9)
        f.line(1398,509,1398+370*(when-28.96)/1.13,509,Y,9)
    elif n==34:
        for j in range(8):
            f.dot(x-150+100*(j%4),413+95*(j//4),G if j<2*k+2 else GRID,28,True)
    elif n==11:
        for j in range(4):f.dot(x-129+j*86,491,G,21)
        f.dot(x,369,Y,28)
    elif n in (23,36):
        for j,word in enumerate(('소닉','언덕','금속')):
            f.text(x-136+j*136,440,word,36,G if k>=j else M)
        f.line(x-195,515,x+195,515,G,5)
    elif n==25:
        for j in range(4):
            if j:f.line(x-180+120*(j-1),430,x-180+120*j,430,GRID)
            f.dot(x-180+120*j,430,Y if j==k else G if k>j else GRID,21)
    else:
        f.line(x-193,459,x+193,459,GRID,5)
        f.dot(x-193+k*128,459,Y,16)
    f.text(x,617,OBSERVE[n][k],36,Y)
    if n==32:f.text(x,777,'전투 예시  ·  지연 미측정',30,M)
    if n==29:f.text(x,777,'용사 선택 화면',31,M)

def pictures(f,grab,n,k):
    if n==6:
        full(f,grab('hero',8.8),575,479,944)
        words=('피츄','스네이크','소년 링크','얼음 타기','울프','꼬부기','이상해풀')
        for j,word in enumerate(words):
            active=k==2 and j<4 or k==3 and j>=4
            color=Y if active else M
            y=227+j*89
            f.text(1236,y,j+1,34,G)
            f.text(1300,y,word,38,color,'l')
            src={1:'info12',3:'info4',4:'info5'}.get(j)
            if src:full(f,grab(src,0),1720,y,150)
        f.text(577,814,'얼티밋의 선택 창  ·  추가 파이터 포함',34,G)
        return
    if n==26:
        for j,at in enumerate((32.8,36.6)):
            src=grab('smash',at)
            x=518+884*j
            c=G if j==0 else Y
            full(f,src,x,425,835)
            f.d.rectangle([x-112,241,x+50,298],outline=c,width=5)
            f.text(x,720,('팀 파워 1,394','팀 파워 1,431')[j],41,c)
        f.text(960,830,'같은 전투에서 약한 조합으로 이기면 보상이 커져요' if k>1 else '같은 이브이  ·  달라진 서포터',36,WHITE)
        return
    if n==16:
        full(f,grab('stage2',0),501,448,830)
        f.text(501,738,'추가된 무대의 예',34,M)
        for j in range(2):
            x=1264+372*j
            c=Y if k==j+1 else G
            f.line(x-156,560,x+156,560,c,18)
            if not j:
                for i in range(-1,2):
                    y=326+abs(i)*120
                    f.line(x+i*100-43,y,x+i*100+43,y,c,14)
            f.text(x,660,('전장','종점')[j],38,c)
        if k==3:f.text(1408,793,'약 100 × 3가지 형태',39,Y)
        return
    keys=PHOTOS[n]
    for j,key in enumerate(keys):
        x=518+884*j
        c=Y if k//2==j else M
        full(f,grab(key,0),x,431,840)
        f.line(x-170,706,x+170,706,c,6)
        f.text(x,761,LABEL[key],39,c)
    tail={2:'복귀 선수의 예',4:'다음 팀에 어떻게 전할까요?',12:'전작과 DX 사이의 속도',
          15:'서로 다른 공간의 예',19:'대전과 별개로 혼자 할 거리',27:'싸움 밖에서도 만나는 스피릿'}
    f.text(960,853,tail[n],35,G)

# Player counts and distances here are worked examples.
def pairs(f,n,k,u):
    from math import cos,sin,pi
    if n==37 and k==1:
        for j,cap in enumerate(('파이터  ·  소닉','무대  ·  그린 힐','규칙  ·  금속 상태')):
            y=270+158*j
            f.line(309,y+62,879,y+62,GRID,5)
            f.text(594,y,cap,44,G)
        f.text(594,765,'메탈 소닉전',53,Y)
        f.text(1413,441,'익숙한 선수와 새 규칙',52,Y)
        f.text(1413,558,'기억에 남을 한 판',42)
        return
    show_extra=(k>=2 and n==35) or (n==37 and k==0)
    center=583
    ring=[(center+int(286*cos(i*pi/4)),499+int(286*sin(i*pi/4))) for i in range(8)]
    for i,p in enumerate(ring):
        for q in ring[i+1:]:f.line(*p,*q,GRID if show_extra or k<1 else G,3)
    if show_extra:
        for p in ring:f.line(center,499,*p,Y,6)
        f.dot(center,499,Y,41)
        f.text(center,499,9,37,BG)
    for j,(x,y) in enumerate(ring):
        f.dot(x,y,G,39)
        f.text(x,y,j+1,34,BG)
    if n==35:
        f.text(1413,340,'8명  ·  서로 다른 두 명씩',43)
        f.text(1413,488,'8 × 7 ÷ 2 = 28쌍' if k else '몇 쌍일까요?',55,G)
        if k>1:f.text(1413,625,'28 + 8 = 36쌍',56,Y)
        f.text(1413,788,'두 사람의 순서를 바꿔도 같은 한 쌍',32,M)
    else:
        f.text(1413,345,'새 선수 한 명',52,G if k==0 else M)
        f.text(1413,427,'기존 선수와 생기는 조합',40)
        f.text(1413,606,'익숙한 선수와 새 규칙',52,Y if k else M)
        f.text(1413,688,'기억에 남을 한 판',40)

def distance(f,k,u):
    for row in range(2):
        y=401+333*row
        c=G if row==0 else Y
        f.text(228,y-20,('네 걸음','세 걸음')[row],42,c)
        f.line(414,y,1630,y,GRID,6)
        for i in range(5):
            x=445+i*272
            f.line(x,y-14,x,y+14,M,5)
            if i:f.text(x,y+56,i,35,M)
        f.line(1533,y-195,1533,y-19,R,5)
        z=min(1,u*1.55) if k==row else (0 if k<row else 1)
        x=445+(4-row)*272*z
        f.line(445,y-53,x,y-53,c,9)
        f.dot(x,y-53,c,24)
        f.dot(1533,y-53-(1-z)*136,R,19,True)
        if row and k>=2:
            f.arrow(1261,y-102,1533,y-102,R)
            f.text(1419,y-161,'한 걸음 부족',33,Y)
    f.text(593,856,'거리 설명용 예  ·  한 걸음의 길이는 일정',31,M)

def budget(f,n,k,u):
    if n==17:
        labels=('Wii U 디스크  ·  최대','이번 게임 카드  ·  약')
        lengths=(25,16)
        unit='GB'
    else:
        labels=('전작의 방식','이번에 압축한 크기')
        lengths=(4,1)
        unit=''
    for i in range(2):
        y=301+i*267
        x=326
        f.text(x,y,labels[i],39,WHITE,'l')
        w=1200/lengths[0]
        c=(G,Y)[i]
        for j in range(lengths[i]):
            f.d.rectangle([x+j*w,y+54,x+(j+1)*w-8,y+130],fill=c if i==0 or k>=2 else GRID)
        if i==0 or k>=2:f.text(1662,y+87,str(lengths[i])+unit,49,c)
    f.text(960,828,('매체 기준  ·  실제 사용 가능 용량은 더 작음' if n==17 else '음악만 비교  ·  전작 방식의 약 1/4'),39,Y if k==3 else M)

FLOW={
    3:('스위치 발표 전','새 대난투 의뢰','마지막 부탁','개발팀은 한곳에'),
    5:('반다이 남코','제작 환경','경험 공유','모델은 새로'),
    8:('전작 마무리','팀이 흩어지기 전','마지막 발표일','새 기획서 완성'),
    9:('기획 200쪽 이상','가상 현실 검토','신규 파이터 투표','약 180만 유효표'),
    20:('장비의 변화','피규어 제작 부담','모은 것을 장착','다음 전투로'),
    28:('3월  ·  첫 발표','6월  ·  전원 참전','12월  ·  출시','출시 직전 추가 소식'),
    31:('첫 공개의 놀라움','재택근무 시작','미공개 정보','집에서도 안전하게'),
    33:('2018년 말 발매','약 3년','2021년 안에','추가 파이터 완성')
}
def path(f,n,k,u):
    for j,word in enumerate(FLOW[n]):
        x=307+433*j
        c=Y if k==j else G if j<k else GRID
        if j:
            f.line(x-405,476,x-33,476,GRID,6)
            if j<=k:f.line(x-405,476,x-405+372*(1 if j<k else min(u*3,1)),476,G,6)
        f.dot(x,476,c,29)
        f.text(x,476,j+1,27,BG if k>=j else WHITE)
        f.text(x,373 if j%2==0 else 580,word,36,WHITE if j!=k else Y)
    if n==8:
        f.line(1173,673,1606,673,G,6)
        f.text(1390,741,'같은 날',39,G)
    if n==28:f.text(960,759,'2018년  ·  공개 순서 되짚기',41,G)
    if n==33:
        for j,item in enumerate(('본편 개발','추가 파이터')):
            x=284+682*j
            f.line(x,705,x+648,705,(G,Y)[j],9)
            f.text(x+324,785,item,39,(G,Y)[j])
        f.text(960,850,'비슷한 기간  ·  팀 규모는 다름',31,M)

def render(scene,progress,grab):
    n=int(scene)
    span=round(REFERENCE_SECONDS[scene]*60)
    count=2 if n==37 else 4
    starts=CUE_FRAMES.get(scene) or [round(i*span/count) for i in range(count)]
    t=round(progress*span)
    k=sum(t>=a for a in starts[1:])
    u=(t-starts[k])/max(1, (starts+[span])[k+1]-starts[k])

    tag='실황 발췌' if n in SHOTS else '닌텐도  ·  공식 자료' if n in PHOTOS else '원리 도식'
    if n in (6,16):tag='공식 자료와 비교'
    if n==26:tag='실황 정지  ·  두 조합'
    if n==7:tag='공식 소개 영상'
    f=Frame(TITLES[n-1],tag)
    if n in SHOTS:film(f,grab,n,t,k,starts)
    elif n==26 or n in PHOTOS:pictures(f,grab,n,k)
    elif n==14:distance(f,k,u)
    elif n in (17,18):budget(f,n,k,u)
    elif n in (35,37):pairs(f,n,k,u)
    else:path(f,n,k,u)
    return f.im
