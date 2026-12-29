from early import CaptureFrame as Frame,G,M,WHITE,Y,GRID,R,BG,ink
from kit import ramp
REFERENCE_SECONDS={f"{i:02}":17 if i!=56 else 10 for i in range(1,57)}
TITLES=["한밤에 찍은 서른 편을 못 쓴다면","마지막 편에서 밝혀진 첫날","오늘 우리 손으로 남길 한 장면","게임 하나가 끝나 갈 무렵","반년 가까이 달력이 비었어요","빈 달력에 무얼 남길까","한 팀에서 배운 걸 어떻게 나눌까","한 팀의 길모퉁이를 고친 뒤에","한 번의 강연이 끝나면","질문이 검색어가 되는 순간","준비의 첫 달","질문을 나눌 때 편해지는 일","설명을 쓰기 전부터 순서를 바꿔요","첫 편이 나오기도 전에","미리 정해서 놓치는 것","한 달에 쓴 분량","한 번에 한 가지씩","이어 보고 싶어지는 순서","세 편만 끝까지 만들기","어떤 장면을 어디까지 보여 줄까","혼자 찍는 밤","첫날의 잡음이 들어온 길","다음 서른 편을 살리는 십 초","나중에 돌아갈 수 없는 방","쓸 수 있는 말만 남기기","대본을 다시 여는 이유","대사 한 줄에 필요한 장면 수","보기 좋은 장면에서 놓친 것","돌아 나가는 궤적만 남기면","내일도 찾을 수 있는 이름","봄까지 남겨 둬야 할 세 가지","완성된 한 편으로 이야기를 시작해요","한 칸이 보이는 순간","목소리 위에 쌓이는 일","손짓 하나를 살려 준 편집","보기 전에 만나는 한 장","회복을 눌러야 하는데","번역이 바꾸는 화면","검색하는 순간부터","사진을 올리던 다음 날","저녁 여덟 시가 되면","밤 열한 시에 도착한 메일","다시 보니 답을 먼저 써 뒀어요","고쳐 달라는 말을 바꾸면","더 잘 보이는 예시가 나왔다면","짧은 한 편에 석 달","설명이 통했는지 알고 싶을 때","이제 속도를 바꿔 볼게요","좋아요와 그다음 행동","구천만 엔은 어디에 쓰였을까","한 편 값을 구하려면","값을 매기지 않은 시간","돈도 시간도 쓰면서","몇 년 뒤 찾아오는 한 사람","여러분이 남길 마지막 장면","다음 사람이 써 볼 수 있게"]
CUE_FRAMES={}
FULL=(0,0,1920,1080)
def audio_windows(scene):return ()


from math import sin,pi
SHOTS={int(k):v for k,v in {"10":["jump",0,4],"15":["choice",8,13],"17":["jump",0,4],"20":["hero",8.65,9],"21":["room",78.4,80.4],"24":["sofa-entry",1,5],"26":["jump",0,4],"27":["peach",19,22],"28":["kart",35,40.5],"29":["corner",0,4],"33":["jump",0,4],"35":["impact",0,1.75],"36":["jump",0,4],"37":["choice",8,13],"41":["room",22,26],"43":["jump",0,4],"45":["path",1,12],"46":["sofa-entry",10,20],"48":["jump",0,4],"53":["room",51,66],"55":["jump",0,4],"01":["room",39,45],"03":["jump",0,4],"04":["hero",43,57],"06":["cat-motion",1,10],"07":["sofa-entry",1,20],"08":["street",1,9]}.items()}
TAGS={'jump':'두 점 실험  ·  Unity','corner':'커브 비교  ·  Unity','impact':'화살과 수정  ·  Unity','choice':'메뉴 시연  ·  Unity','street':'야간 통로  ·  Unreal','hero':'대난투  ·  플레이 예시','peach':'대난투  ·  플레이 예시','kart':'마리오 카트  ·  플레이 예시','path':'길 찾기  ·  Unity'}
def graph(f,x,y,width,count,c,level):
    for j in range(count):
        dx=x+round(j*width/count)
        h=round((9+42*abs(sin(j*.18)*sin(j*.63)))*level)
        f.line(dx,y-h,dx,y+h,c,5)

def track(f,lines,k,u):
    # Four edits on one continuous scale.
    for j,(left,right) in enumerate(lines):
        y=263+j*164;x=270
        c=Y if j==k else G if j<k else GRID
        f.line(x,y,x,y+164 if j<len(lines)-1 else y,GRID,4)
        f.dot(x,y,c,22,j>k)
        f.text(x+73,y,left,50,c if j<=k else M,'l')
        if k>=j:
            f.line(900,y,900+round(165*(ramp(u,0,.28) if k==j else 1)),y,c,4)
            f.text(1160,y,right,45,WHITE,'l')

def pair(f,a,b,c=Y):
    f.text(1580,392,a,42,M)
    f.line(1410,470,1750,470,GRID)
    f.text(1580,567,b,48,c)

def view_jump(f,grab,n,k,t,u,starts):
    sec=min(3.35,t/60)
    if n==3:
        # The viewer first sees the jump when the narrator introduces the two dots.
        sec=.48 if k==0 else .48+2.52*ramp(u,0,.86) if k==1 else 3.1
    elif n==55:
        sec=.2+.4*u if k==0 else .6+min(1,u*1.75) if k==1 else 1.6+min(1,u*2.2) if k==2 else 2.6
    elif n==48:
        sec=.6+min(1,1.7*u) if k==0 else 1.6+min(1,1.6*u) if k==1 else 2.6
    elif n==43:
        sec=min(3.1,t/60) if k<3 else .52+2.55*ramp(u,0,.8)
    elif n==33:
        sec=min(.54,t/60) if k==0 else (.55+u*2.03 if k==1 else 2.6)
    elif n==10:
        sec=.53 if k==0 else .6+min(1,1.95*u) if k==1 else 1.6+1.5*ramp(u,0,.78) if k==2 else 3.1
    elif n==17 and k==3:sec=.52+2.55*ramp(u,0,.8)
    f.pic(90,163,1248,702,grab('jump',sec),FULL)
    if n in (10,48,55) and 1.59<=sec<=1.63:
        for y in (239,577):f.line(196,y,1220,y,Y,3)
    if n in (33,48,55) and k>=2 and sec>=2.6:
        for x,y,c in [(963,414,R),(1116,752,G)]:
            f.dot(x,y,c,43,True)
        f.line(963,478,963,555,R,3)
        f.arrow(963,536,1116,536,Y,6)
        f.line(1116,478,1116,555,G,3)
    if n==48:f.text(1580,264,'가상 댓글',31,G)
    labels={
        3:('지켜볼 곳','발판의 끝'),10:('높이가 같은데','왜 떨어질까?'),
        17:('편집 전','수평 이동량') if k<3 else ('편집 후','한 칸 더'),
        26:('처음 쓴 말','한 뼘') if k==0 else ('실제로 한 말','한 칸'),
        33:('출발선','왼쪽 끝') if k<2 else ('도착점의 차이','한 칸'),
        36:('후보 화면','같은 높이') if sec<2.6 else ('후보 화면','갈린 결과'),
        43:('미리 보인 답','아래가 한 칸 더') if k<3 else ('한번 더','어디서 갈릴까?'),
        48:('높이를 고치다','옆으로 가는 속도'),
        55:('같은 자리','같은 높이') if sec<2.6 else ('한 칸의 차이','옆으로 가는 속도')}
    pair(f,*labels[n],R if n==43 and k<3 else Y)

def on_site(f,n,k,u,t,starts,span,grab):
    key,a,b=SHOTS[n]
    if key=='jump':
        view_jump(f,grab,n,k,t,u,starts)
        return
    sec=min(b-.02,a+(b-a)*t/span)
    if n in (15,37):
        sec=8.5+min(t/60,3.95) if n==15 else 8.5 if k<3 else 10.22+min(2.12,3*u)
        f.pic(96,260,1100,515,grab(key,sec),(979,324,1834,724))
        if (n==15 and k>=2) or (n==37 and k==3 and u>.52):
            f.d.rectangle((119,464,1170,554),outline=Y,width=7)
            f.arrow(1310,509,1182,509,G,7)
        pair(f,'예시 댓글' if n==15 else '영어 자막','회복은 어디에?' if n==15 else 'Select Heal')
        return
    if n==45:
        f.pic(86,221,1250,597,grab(key,sec),(250,238,1486,830))
        pair(f,'다시 찍기','더 잘 보이는 길')
        return
    if n==28:
        sec=min(40.38,35.8+t/60) if k<2 else 37.63+1.62*ramp(u,0,.85) if k==2 else 39.25+min(1.13,(t-starts[3])/60)
    if n==29:sec=min(3.96,(t-starts[2] if k>1 else t)/60)
    if n==35:sec=min(1.66,t/60) if k==0 else (.27+.36*u if k==1 else 38/60 if k==2 else min(1.65,(t-starts[3])/60))
    if n in (4,20,27):sec=min(b-.04,a+t/60)
    f.pic(90,163,1248,702,grab(key,sec),FULL)
    if n==28 and k==2:
        f.d.rectangle((118,774,261,859),outline=Y,width=7)
        f.arrow(343,709,247,772,Y,7)
    if n==35 and k==2:f.dot(770,525,R,130,True)
    if n==8 and k>=1:
        f.arrow(1288,278,903,423,Y,6)
        f.dot(877,439,Y,42,True)
    legend={
        1:('첫날 녹음','1편  ·  2편  ·  …' if k<3 else '약 30편'),
        4:('2021년 여름','추가 파이터'),
        6:('달력이 비었다면','여행을 갈까?'),
        7:('2003년','다른 팀과 감수'),
        8:('예시','어두운 모퉁이'),
        20:('협의 대상','개발 화면 사용'),
        21:('낮에는','빛의 변화') if k<2 else ('비 오는 밤','빗소리'),
        24:('촬영이 끝난 뒤','달라진 공간'),
        27:('무대 분석 한 편','200개 이상') if k<3 else ('미사용분 포함','300개 이상 추정'),
        28:('먼저 본 것','굽은 길') if k in (0,3) else ('왼쪽 아래','동전 07 → 09' if k==2 and sec>=39.1 else '동전은 몇 개?'),
        29:('같은 커브','충돌과 통과'),
        35:('강조 표시','닿는 순간만' if k>=2 else '어디를 볼까?'),
        41:('아침 8시','게임 개발') if k<3 else ('저녁 8시','영상 검수'),
        46:('주 3편 → 2편','한 편에 약 석 달'),
        53:('채널 수익 창출','사용하지 않음')}
    pair(f,*legend[n])
    if n in (1,6,7,21,24,41,46,53):
        f.text(1580,800,'상황 예시  ·  로파이 방',32,G)

def reels(f,k,u,n):
    if n==16:
        f.text(160,265,'먼저 준비한 대본',44,M,'l')
        for j in range(256):
            x,y=164+(j%32)*35,350+(j//32)*49
            color=G if j<256*(ramp(u,0,.78) if not k else 1) else GRID
            f.d.rectangle((x,y,x+20,y+30),outline=color,width=4)
        f.text(1540,359,'256편',83,Y)
        if k>=1:f.text(1540,508,'일본어 약 30만 자',46)
        if k>=2:f.text(1540,629,'약 한 달',58,G)
        f.note('32편씩 여덟 줄. 한 편을 한 장으로 그렸습니다.')
    elif n==18:
        labels=['움직임','움직임','움직임','안내','안내','소리']
        f.text(270,246,'공개 순서',38,Y)
        for j,l in enumerate(['주제','대본','촬영','편집']):
            if j==0 or k>=2:f.text(646+j*330,246,l,39,M)
        for i,name in enumerate(labels):
            y=340+88*i
            f.text(270,y,str(i+1),41)
            f.line(165,y+43,1735,y+43,GRID,2)
            p=ramp(u,0,.65) if k==1 else int(k>1)
            slot=[0,2,4,1,5,3][i]
            f.text(646+int((78 if i<3 else -155 if i<5 else 343)*sin(p*pi)),340+88*(i+p*(slot-i)),name,43,{'움직임':G,'안내':Y,'소리':R}[name])
            if k>=2:
                for j in range(3):
                    f.dot(976+330*j,y,G if k==3 and i<5-j*2 else GRID,14,k!=3 or i>=5-j*2)
    elif n==13:
        # Move the picture with its caption. Keep the landing on a separate track during the swap.
        p=ramp(u,.06,.88) if k==0 else 1
        for i,word in enumerate(['출발점','높이','착지']):
            x=360+i*590+(590 if i<2 else -1180)*p
            step=sin(p*pi)
            y=456+(211 if i==2 else -122)*step
            color=(G,Y,R)[i]
            f.text(x,y-92,word,52,color)
            for j in range(51):f.dot(x-165+j*6.6,y+100-round(137*sin(pi*j/50)),M,4)
            f.line(x-182,y+119,x+182,y+119,GRID,6)
            f.dot(x+[-165,0,165][i],y+(100,-37,100)[i],color,19)
            if i==1 and k>=2:f.line(x-181,y-37,x+181,y-37,Y,3)
        if p==1:
            for i in range(3):
                f.text(360+590*i,705,str(i+1),60,Y if (i==0 and k<2 or i>0 and k>=2) else M)
                if i<2:f.arrow(526+i*590,705,793+i*590,705,G,5)
    elif n==51:
        f.text(217,253,'회고에서 사용한 편수  ·  모음집 제외',40,M,'l')
        f.text(214,396,'256',118,G,'l')
        if k>0:f.text(515,396,'+   3   +   1',100,WHITE,'l')
        if k>=2:f.text(1200,396,'=   260편',103,Y,'l')
        f.line(211,540,1710,540,GRID,4)
        if k==3:
            f.text(960,646,'약 9,000만 엔   ÷   260편',61)
            f.text(960,788,'한 편에 약 35만 엔',70,Y)

def sound_edit(f,n,k,u):
    if n==22:
        f.text(224,248,'전파 간섭을 줄인 사례',46,Y,'l')
        f.d.rounded_rectangle((182,326,369,530),55,outline=WHITE,width=8)
        for y in range(369,505,36):f.line(224,y,327,y,M,7)
        f.line(276,529,276,615,G,13)
        f.line(276,615,1710,615,G,13)
        f.text(276,715,'마이크',46)
        f.text(1540,715,'녹음 장치',46)
        graph(f,609,410,750,92,R,1 if k<2 else .18)
        if k>=2:
            f.d.rounded_rectangle((871,566,1098,663),30,fill=GRID,outline=Y,width=6)
            f.text(980,748,'페라이트 코어',49,Y)
    elif n==23:
        for i,(x,seconds,msg,level) in enumerate([(208,'0~3초','주변 소리',.14),(716,'3~7초','평소 말투',.75),(1226,'7~10초','크게 말하기',1.35)]):
            f.text(x+236,288,seconds,50,M)
            graph(f,x,486,461,64,(M,G,Y)[i] if k>i or (k==2 and i==2 and u>.5) else GRID,level)
            f.text(x+236,658,msg,48)
        if k==3:f.note('파일을 열고 왼쪽과 오른쪽을 각각 확인합니다.')
    elif n==25:
        for i in range(3):
            x=167+555*i
            graph(f,x,336,345,44,G,.83)
            if i<2:
                f.text(x+431,216,['말실수','차 소리'][i],34,R)
                graph(f,x+354,336,166,25,R,.45)
        f.line(160,494,1704,494,GRID)
        if k>=1:
            for i in range(3):
                x=167+555*i-204*i*ramp(u,0,.6) if k==1 else 167+351*i
                graph(f,x,596,345,44,G,.83)
        if k>=2:f.note('남은 말의 길이  →  점프를 몇 번 보여 줄 수 있을까?')
    elif n==34:
        for j,(name,c,w) in enumerate([('목소리',G,[4,3,5]),('게임 화면',Y,[6,6]),('표시와 자막',WHITE,[3,4,5]),('수정 장면',R,[5,4,3])]):
            y=280+j*154
            f.text(143,y,name,44,c if j<=k else M,'l')
            if j>k:continue
            if j==0:graph(f,461,y,1260,140,G,1.05)
            else:
                x=461
                for width in w:
                    f.d.rectangle((x,y-38,x+width*105-10,y+38),outline=c,width=6)
                    x+=105*width
        x=461+(k+u)*315
        f.line(x,176,x,831,Y,3)

def breakdown(f,n,k,u):
    if n==5:
        f.text(960,265,'기획이 끝나고 팀이 모이기 전',52,WHITE)
        f.line(207,520,1713,520,GRID,7)
        for i,name in enumerate(['2021년 10월','11월','12월','2022년 1월','2월','3월','4월']):
            x=207+i*251
            f.text(x,617,name,36,G if i in (0,6) else M)
            f.dot(x,520,G if i in (0,6) else GRID,15)
        f.text(207,416,'추가 콘텐츠 마무리',37,G)
        if k>=1:f.text(1713,416,'팀 합류',42,G)
        if k>=2:
            f.arrow(246,520,246+int(1435*ramp(u,0,.47)) if k==2 else 1681,520,Y,7)
            f.text(960,435,'비어 있던 몇 달',46,Y)
        if k==3:f.note('보통은 이전 작품 마무리와 새 기획이 겹쳤습니다.')
    elif n==12:
        for j,name in enumerate(['첫 도약이 짧다','발판에 못 닿는다','어디로 가지?']):
            y=304+208*j
            f.text(327,y,name,49,WHITE)
            if k>=j:
                x,y2=1276,724 if j==2 else 410
                c=Y if j==2 else G
                f.arrow(624,y,x,y2,c,7)
                f.text(1508,y2,'길 안내' if j==2 else '움직임',58,c)
        if k==3:f.text(1495,520,'점프 한 편으로',44,M)
    elif n==30:
        f.text(96,253,'다시 찾기 힘든 이름',44,R,'l')
        f.text(1080,253,'질문과 순간으로 찾기',44,G,'l')
        for i,name in enumerate(['점프 1','점프 2','점프 3']):
            f.text(194,411+i*142,name+'.mp4',57,M,'l')
        f.line(906,259,906,775,GRID,4)
        if k>=1:f.text(640,553,'착지는?',49,Y)
        if k>=2:f.text(1076,407,'D03   점프의 물리',55,G,'l')
        if k==3:
            f.line(1115,493,1115,716,M,4)
            for i,name in enumerate(['출발','착지']):
                y=573+i*143
                f.line(1115,y,1210,y,M,4)
                f.text(1250,y,name+'.mp4',52,Y if i else WHITE,'l')
    elif n==38:
        for i,word in enumerate(['회복','Heal']):
            x=496+i*927
            f.text(x,259,['한국어','영어'][i],47,G if not i else Y)
            for j,label in enumerate([['방어','빠른 탄','회복','넓은 탄'],['Guard','Quick shot','Heal','Wide shot']][i]):
                y=379+j*112
                if i==1 and k<2:continue
                if j==2:f.d.rectangle((x-291,y-48,x+291,y+49),outline=G if not i else Y,width=6)
                f.text(x,y,label,51)
        if k>=1:f.arrow(829,603,1088,603,Y,7)
        f.text(966,843,'메뉴 번역 예시  ·  같은 자리의 동작을 확인',35,M)
    elif n==50:
        f.text(473,326,'공개한 전체 제작비',41,M)
        f.text(473,480,'약 9,000만 엔',87,Y)
        f.line(919,263,919,777,GRID,4)
        for j,(topic,amount) in enumerate([('편집','가장 큰 몫'),('공연 사용료','약 22만 엔'),('합동 방송 세 편','약 150만 엔')]):
            if k<=j:continue
            y=318+j*183
            f.text(1026,y,topic,40,M,'l')
            f.text(1795,y+61,amount,54,G,'r')
        f.text(470,650,'오른쪽은 일부 항목',36,M)

OUTLINE={int(k):v for k,v in {"2":[["첫날 밤","약 30편"],["촬영 파일","잡음으로 사용 불가"],["제작비","약 9,000만 엔"],["게임 개발 채널","무엇을 남기려고?"]],"5":[["2021년 가을","이전 게임 마무리"],["다음 기획","승인"],["두 프로젝트 사이","빈 몇 달"],["2022년 4월","다음 팀 합류"]],"9":[["강연을 준비한다","자료와 이동"],["현장에서 듣는다","참석한 사람"],["책을 꺼낸다","몇 쪽이더라?"],["문제가 생긴 날","바로 검색"]],"11":[["2021년 11월","첫 대본"],["출발점","칼럼과 경험"],["주제 하나","질문 한 줄"],["전체 목록","몇백 줄"]],"12":[["첫 도약이 짧다","움직임"],["발판에 못 닿는다","움직임"],["어디로 가지?","길 안내"],["앞의 두 질문","점프 한 편으로"]],"14":[["대본 쓰기","미리 끝내기"],["게임 시작","시간을 비우기"],["매주 할 일","검수와 게시"],["마지막 편","미리 보이는 끝"]],"19":[["시험 제작","세 편"],["보상과 칭찬","두 가지 상황"],["점프의 물리","같은 높이, 다른 거리"],["편집 후 확인","말과 게임 장면"]],"30":[["점프 1","점프 2    점프 3"],["착지는 어디에?","다시 열어 보기"],["D03  점프의 물리","번호로 묶기"],["D03   /   점프","출발      착지"]],"31":[["대본","문장과 번호"],["촬영분","말한 장면"],["게임 화면","맞는 장면"],["4월 전까지","다른 사람의 손으로"]],"32":[["2022년 2월","외주 편집 문의"],["제작사","QBIST → HIKE"],["이미 만든 세 편","의도 전달"],["편집팀의 시안","계약과 본 제작"]],"38":[["일본어판","영어판"],["현지화 회사","8-4"],["옛 게임 영어판","화면도 준비"],["편집팀","새 영상에 맞추기"]],"39":[["소개문","게임 속 점프"],["알림 글","점프를 살펴봐요"],["제목과 화면","점프    도약?"],["같은 표현","점프    점프"]],"40":[["2022. 8. 24.","첫 영상"],["하루 전까지","매일 게임 사진"],["익숙한 게임","어떻게 만들었지?"],["같은 관심사","만드는 과정으로"]],"44":[["첫 요청","더 잘 보이게"],["고친 요청","착지까지 답 숨기기"],["확인할 곳","착지 직전 한 컷"],["영상과 썸네일","보통 6~8차례"]],"47":[["채널 개설 뒤","2년 넘게"],["개발자의 반응","도움이 됐어요"],["플레이어의 반응","보는 재미"],["하나 더 묻기","무엇을 바꿨나요?"]],"49":[["CEDEC 2023","최우수상 두 부문"],["게임 디자인","비주얼 아트"],["대부분의 영상","좋아요 비율 ≥ 99.5%"],["다음 질문","실제로 써 본 사람은?"]],"50":[["전체 제작비","약 9,000만 엔"],["가장 큰 비용","영상 편집"],["PRESS START","사용료 약 22만 엔"],["협업 세 편 합계","약 150만 엔"]],"52":[["직접 들인 시간","비용 집계 밖"],["준비와 촬영","기획   대본   녹화"],["운영과 검수","수정   확인   게시"],["외주비에 더할 것","직접 하는 일"]],"54":[["추천에서 사라져도","남아 있는 문제"],["발판에 못 닿는다","점프를 찾아본다"],["제목에 남길 말","질문 하나"],["높이가 같은데","왜 한쪽만 떨어질까?"]]}.items()}

def render(scene,progress,grab):
    n=int(scene)
    span=round(REFERENCE_SECONDS[scene]*60)
    count=2 if n==56 else 4
    starts=CUE_FRAMES.get(scene) or [round(i*span/count) for i in range(count)]
    t=round(progress*span)
    k=sum(t>=a for a in starts[1:])
    u=(t-starts[k])/max(1, (starts+[span])[k+1]-starts[k])
    key=SHOTS[n][0] if n in SHOTS else None
    tag=TAGS.get(key,'상황 예시  ·  Unity' if key else '제작 과정' if n!=56 else '정리')
    f=Frame(TITLES[n-1],tag)
    if key:
        on_site(f,n,k,u,t,starts,span,grab)
    elif n in (13,16,18,51):
        reels(f,k,u,n)
    elif n in (22,23,25,34):
        sound_edit(f,n,k,u)
    elif n in (5,12,30,38,50):breakdown(f,n,k,u)
    elif n==42:
        f.text(960,258,'당일 검수 요청을 받는 시각',48,M)
        for i in range(6):
            x=257+283*i
            f.line(x,405,x,485,M,5)
            f.text(x,573,['19시','20시','21시','22시','23시','자정'][i],45)
        f.line(257,445,1672,445,GRID,6)
        x=1389-round(849*ramp(u,0,.45)) if k==3 else 1389
        f.line(x,445,1672,445,G if k==3 else R,22)
        f.dot(x,445,Y,28)
        f.note('저녁 8시까지 도착한 영상은 그날 확인' if k==3 else '밤 11시에 도착하면 자정까지 한 시간')
    elif n==56:
        for j,label in enumerate(['막힌 순간','눈에 보이는 차이','바꿔 볼 한 가지']):
            x=361+j*602
            c=G if j<2 else Y
            if j<2 or k:
                f.text(x,350,label,54,c)
                f.text(x,630,['왜 떨어질까?','가로 한 칸','옆으로 가는 속도'][j],49)
                f.line(x-199,478,x+199,478,c,7)
                if j:f.arrow(x-358,478,x-226,478,M,6)
    else:
        track(f,OUTLINE[n],k,u)
    return f.im
