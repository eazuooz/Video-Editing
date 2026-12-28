"""J03: Accessibility choices on the channel's Unity and Unreal test scenes."""
from early import CaptureFrame as Frame, G, Y, R, WHITE, GRID, M, BG, ink
from kit import ramp
from PIL import Image, ImageEnhance, ImageOps, ImageDraw
from math import cos, sin, pi

REFERENCE_SECONDS={f"{i:02}":19 if i!=38 else 10 for i in range(1,39)}
TITLES=["건너편 문까지 갈 수 있을까요?","어디에서 막혔는지부터","설정에 들어가는 두 개의 길","체력이 얼마나 남았죠?","글자가 길바닥에 묻힐 때","색을 구분하기 어려운 상황","배경을 눌러서 대상을 찾기","한 부분만 더 크게","시야에서 무엇이 움직일까","어느 쪽으로 돌면 될까","길을 알아도 발을 헛디딜 때","가까운 물건부터 훑어보기","숨이 다하기 전에","메뉴를 읽어 주는 목소리","말이 한마디도 없는 장면","이 소리의 뜻을 어디서 배우지?","대사가 손에도 전해집니다","전투를 어렵게 만드는 게 뭘까","몰래 지나가고 싶은 구간","조준할 때만 느리게","첫 설정부터 길을 잃는다면","누구 손에 맞춘 버튼일까","패드를 돌려 잡으면","바꾸려다 엉뚱한 곳으로 이동했어요","실수했을 때 돌아갈 곳","메뉴에서도 바뀌어야 할까","활을 당기면서 손에 걸리는 힘","책상 위에 패드를 내려놓았을 때","조준점이 바닥에 묻히면","자막을 읽다가 놓치는 일","왼쪽에서 누가 불렀죠?","부드럽게 볼까, 또렷하게 볼까","우리 화면에서 켤 수 있는 옵션","대사가 잘 안 들린다면","밤에 할 때 유난히 큰 소리","설정이 적어서 편할 때도 있죠","같은 문에 도착하는 두 가지 도움","설정을 바꾸고 다시 해 보는 것까지"]
CUE_FRAMES={}
FULL=(0,0,1920,1080)
BLUE='#7ac7fa'
INK='#211d17'
SLATE='#18312b'
SAND='#d89e68'
GOLD='#f5c254'


def audio_windows(scene):
    return ()


def panel(f,x,y,w,h,color=G):
    f.d.rounded_rectangle((x,y,x+w,y+h),radius=15,fill=SLATE,outline=color,width=4)


def check(f,x,y):
    f.line(x-26,y,x-5,y+19,G,9)
    f.line(x-5,y+19,x+29,y-24,G,9)


def slider(f,x,y,w,label,fraction,color):
    f.text(x,y,label,37,WHITE,'l')
    a=x+261; end=x+w
    f.line(a,y,end,y,GRID,16)
    cur=a+(end-a)*fraction
    f.line(a,y,cur,y,color,16)
    f.dot(cur,y,color,17)


def door(f,n,t,k,starts,grab):
    j=min(629,t)
    if n==1:j=min(245,t)
    if n==10 and k<2:j=min(231,t)
    if n==10 and k>=2:j=min(629,231+t-starts[2])
    if n==37:j=min(629,205+int(t*.64))
    f.pic(230,212,1460,512,grab('path',.5+j/60),(190,221,1480,673))
    if n==1 and k==1:f.dot(989,544,Y,117,True)
    if n in (1,37) and k>=1:
        panel(f,333,272,482,142)
        f.text(383,341,'이동',35,WHITE,'l')
        f.text(541,339,'↑',52,Y)
        f.text(645,339,'+',40,M)
        f.text(729,337,'B' if n==1 else 'L',53,G)
        if n==37:f.text(571,467,'엄지에서 검지로',34,G)
    if (n==10 and k>=2) or n==37:
        f.arrow(977,626,977,361,Y,10)
        f.arrow(977,361,1270,361,Y,10)
    if n in (1,37):
        left='꺾이는 지점' if n==1 else '방향을 짚어 주기'
        right='한꺼번에 누르는 버튼' if n==1 else '누르기 쉬운 위치'
        for i,label in enumerate((left,right)):
            x=560+800*i
            f.text(x,791,label,44,(G,Y)[i])
            if n==37 and j>=604:check(f,x-269,791)
    else:f.text(960,792,'시선을 돌리는 원리   ·   진행 방향 예시',39,Y)


def street(f,n,t,k,starts,grab):
    src=grab('street',min(539,t//2)/60)
    if n in (7,8) and (n==8 or k>=2):
        src=ImageOps.grayscale(src).convert('RGB')
        src=ImageEnhance.Brightness(src).enhance(.6)
    dx=dy=0
    if n==9 and k<2:
        dx=round(10*sin(.09*t));dy=round(12*sin(.12*t))
    if n==33 and k>=3:src=ImageEnhance.Brightness(src).enhance(1.6)
    f.pic(140,194,1116,628,src,(40+dx,22+dy,1880+dx,1058+dy))
    if n in (4,5):
        size=2 if n==4 and k>=3 else 1
        x,y=187,254
        if n==5:y=684
        if n==5 and k>=1:f.d.rounded_rectangle((167,633,590,750),16,fill=BG)
        if n==4:
            for i in range(8):
                a=x+i*40*size
                f.d.rectangle((a,y,a+33*size,y+23*size),fill=G if i<5 else GRID,outline=WHITE,width=3)
        else:f.text(x,y,'체력    5 / 8',48,WHITE,'l')
        f.text(1550,314,'HUD',68,G)
        f.text(1550,426,'헤드업 디스플레이',37)
        slider(f,1324,617,470,'크기',.94 if size==2 else .39,G)
        slider(f,1324,735,470,'배경',.94 if n==5 and k>=1 else .05,Y)
        return
    if n in (7,8):
        x,y=951,607
        clear=k>=2 or n==8
        c=Y if clear else '#69503b'
        f.d.arc((x-14,y-39,x+14,y+2),180,360,fill=c,width=6)
        f.d.rounded_rectangle((x-39,y-17,x+39,y+39),9,fill=c,outline=INK,width=3)
        f.text(x,y+8,'27',23,INK)
        f.text(1555,285,'화면 확대' if n==8 else '고대비 표시',50)
        if n==8 and k in (1,2):
            crop=f.im.crop((x-61,y-54,x+61,y+52))
            f.im.paste(crop.resize((488,424),Image.Resampling.NEAREST),(1319,360))
            f.line(1015,y,1319,579,Y,5)
        else:f.text(1555,531,'켬' if n==7 and clear else '끔',59,G if n==7 and clear else M)
        return
    if n==9:
        if k>=2:
            f.dot(698,508,BG,12)
            f.dot(698,508,WHITE,7)
        slider(f,1332,329,450,'흔들림',.12 if k>=2 else .79,Y)
        f.text(1555,567,'화면 가운데 점',38)
        f.text(1555,667,'켬' if k>=2 else '끔',55,G if k>=2 else M)
    if n==29:
        x=933;y=444 if k==0 else 663
        cross=k>=2 and (t-starts[2])//106%2==0
        if cross:
            for i in (-1,1):
                f.line(x+10*i,y,x+34*i,y,WHITE,6)
                f.line(x,y+10*i,x,y+34*i,WHITE,6)
        else:f.dot(x,y,WHITE,5)
        f.text(1555,350,'조준점 미리보기',42)
        f.text(1555,559,'＋' if cross else '·',100,G)
        f.text(1555,698,'십자' if cross else '점',40)
    if n==33:
        for i,s in enumerate(('고주사율','HDR')):
            f.text(1555,294+i*115,s,43,M)
        f.text(1555,534,'연결한 화면 확인',38,Y)
        slider(f,1324,706,478,'밝기',.81 if k>=3 else .45,G)


def lounge(f,n,t,k,grab):
    src=grab('lofi',12+min(359,t//3)/60)
    f.pic(328,174,1264,680,src,(0,23,1920,1056))
    if n==15:
        if k>=2:
            panel(f,549,733,822,91)
            f.text(960,777,'벽난로 옆에서 책을 펴고 있습니다',39)
        return
    if n==28:
        f.d.rounded_rectangle((1104,272,1576,663),16,fill=BG)
        control(f,1340+round(sin(.8*t)*8) if k==1 else 1340,415,.63)
        f.text(1340,543,'영상 진동   '+('켬' if k<2 else '끔'),37,Y)
        f.text(1340,613,'전투 신호   켬',37,G)
    if n==30:
        if k>=2:f.d.rounded_rectangle((406,449,1047,581),14,fill=BG)
        f.text(726,511,'여기 좀 봐!',35 if k==0 else 67)
    if n==31:
        panel(f,595,696,730,112)
        if k>=2:f.arrow(758,750,662,750,Y,7)
        if k>=1:f.text(862,750,'동료',43,Y if k>=2 else WHITE)
        f.text(1102 if k>=1 else 960,750,'이쪽으로 와!',46)
    if n==34:
        f.d.rounded_rectangle((935,237,1544,794),18,fill=BG)
        for i,(a,b) in enumerate((('대사',.86),('음악',.23),('이동 신호',.65),('장면 해설',.75))):
            if k<2 and i>1:break
            slider(f,981,326+128*i,508,a,b if k>0 else .54,(G,Y,BLUE,R)[i])


def arrow_demo(f,n,t,k,starts,grab):
    if n==32:
        tick=min(36,((t-starts[k])//6)%57)
        for i,step in enumerate((6,1)):
            x=109+i*880
            q=tick//step*step
            f.pic(x,287,820,461,grab('impact',q/60),FULL)
            f.text(x+410,213,('여섯 장마다 한 번','모든 장면')[i],41,(Y,G)[i])
            for a in range(6,q+1,step):
                # Tip travels about 26.75 px per tick in the FHD source.
                offset=round((26.75*a-57)*820/1920)
                f.dot(x+offset,788,(Y,G)[i],4)
        f.text(960,853,'같은 화살   ·   중간 그림의 간격 비교',32,M)
        return
    scale=4 if k>=2 and n==20 else 1
    tick=min(86,((t-starts[k])//scale)%93)
    f.pic(362,168,1196,673,grab('impact',tick/60),FULL)
    if n==20:
        panel(f,407,197,306,80)
        f.text(560,233,'느리게  ¼배' if scale==4 else '기본 속도',36,G)
    if n==27:
        panel(f,518,681,884,122)
        slider(f,565,745,759,'저항 예시',.89 if k<2 else .31,G)


def combat(f,t,k,grab):
    f.pic(203,246,885,498,grab('knight',12+((t//2)%179)/60),FULL)
    x=1439
    f.dot(x,496,BLUE,49)
    for i in (0,1,2):
        a=(0,-1.14,pi)[i]
        p=x+round(251*cos(a));q=496+round(224*sin(a))
        if k>=2 and i==2:continue
        f.dot(p,q,R,27)
        f.arrow(p,q,x+round(68*cos(a)),496+round(63*sin(a)),R if k!=1 else GRID,6)
    f.text(x,802,'뒤로 돌아가는 적 줄이기' if k>=2 else '명중률 조절' if k==1 else '여러 방향에서 공격',37,Y)


def control(f,x,y,scale=1.,angle=0,selected=False):
    def pos(a,b):
        return (round(x+scale*(a*cos(angle)-b*sin(angle))),round(y+scale*(a*sin(angle)+b*cos(angle))))
    pts=[(-244,98),(-221,-91),(-153,-145),(151,-145),(223,-89),(246,98),(213,146),(165,138),(100,57),(-100,57),(-159,138),(-217,147)]
    f.d.polygon([pos(a,b) for a,b in pts],fill='#243b42',outline=BLUE,width=5)
    for a in (-77,77):f.dot(*pos(a,8),M,max(7,round(30*scale)),True)
    for a,b in ((-1,0),(1,0),(0,1),(0,-1)):
        f.dot(*pos(133+a*37,-50+b*37),G,round(13*scale))
        f.dot(*pos(-134+a*37,-50+b*37),Y if selected and a==1 else WHITE,round(14*scale))


def directions(f,n,t,k,starts):
    if n==23:
        control(f,492,489,1.48,0,True)
        control(f,1413,489,1.25,-pi*.5*ramp(t,0,65),True)
        f.arrow(933,497,1016,497,G,6)
        f.text(490,809,'기본 방향',43)
        f.text(1413,842,'위로   ·   옆으로 잡기' if k<3 else '조준 중   ·   스틱 맞바꾸기',36,Y)
        if k==3:
            f.arrow(1378,411,1378,577,G,5)
            f.arrow(1436,577,1436,411,G,5)
    elif n in (24,25):
        control(f,502,450,1.5,0,True)
        f.text(496,762,'짧게 눌러 이동' if n==24 and k<2 else '길게 눌러 지정' if n==24 else '버튼 설정',40,Y)
        if n==24:
            slider(f,205,839,596,'누른 시간',ramp(t,starts[2],71) if k>=2 else .05,Y)
        for i,(action,old,new) in enumerate((('열기','A','A'),('줍기','B','↓'),('닫기','X','X'))):
            y=367+i*151
            current=(n==25 or k>0)
            if i==(1 if current else 0):panel(f,978,y-56,728,113)
            f.text(1022,y,action,39,WHITE,'l')
            f.text(1402,y,old,48,M)
            done=n==25 or k>2 or (k==2 and t>=starts[2]+71)
            f.text(1593,y,new if done else old,50,Y if i==1 and done else WHITE)
        f.text(1402,226,'기본',36,M)
        f.text(1593,226,'현재',36,G)
    elif n in (22,26,36):
        control(f,566,482,1.64)
        labels={22:('기본','왼손','두 손'),26:('걷기와 조준','수영','미니게임','메뉴'),36:('기본 동작','자주 쓰는 동작','막힌 동작')}[n]
        for i,word in enumerate(labels):
            y=297+145*i
            active=i==({22:(0,1,2,1),26:(1,2,3,3),36:(0,0,2,2)}[n][k])
            if active:panel(f,1088,y-53,627,108)
            f.text(1398,y,word,41,G if active else M)
        f.text(562,807,{22:'배치에 이름 붙이기',26:'상황별 입력',36:'어디에서 손이 멈췄나요?'}[n],39,Y)


def paths(f,n,t,k,starts):
    if n==11:
        f.d.rectangle((220,534,1082,692),fill=SLATE)
        f.d.rectangle((1487,534,1736,692),fill=SLATE)
        f.line(218,533,1084,533,WHITE,8)
        f.line(1487,533,1736,533,WHITE,8)
        x=round(364+649*ramp(t,starts[k],135))
        f.dot(x,491,Y,38)
        f.line(1078,334,1078,535,R,6)
        f.text(1277,732,'낭떠러지',38,R)
        if k>=2 and x>944:
            f.text(1058,253,'가장자리에서 정지',43,G)
            if k==3:
                for i in range(3):f.d.arc((x-70-i*30,400-i*29,x+70+i*30,568+i*29),-40,40,fill=G,width=5)
    elif n==12:
        x,y=952,517
        r=149+round(153*ramp(t,starts[3],60))
        f.dot(x,y,G,22)
        f.dot(x,y,G,r,True)
        f.dot(x,y,GRID,round(20+(t%120)/120*(r-21)),True)
        for a,b,what in [(-83,-68,'물건'),(241,123,'물건'),(-252,109,'적')]:
            target=a*a+b*b<=r*r and (k<2 or what=='물건')
            f.dot(x+a,y+b,Y if target else M,19)
            f.text(x+a,y+b-57,what,32,WHITE if target else M)
        f.text(410,474,'탐색 거리',43)
        f.text(410,585,'넓게' if k==3 else '좁게',47,G)
        f.text(1490,521,'물건 찾기' if k>1 else '주변 탐색',41,Y)
    elif n==13:
        for j in range(16):
            f.line(175+j*98,520+15*sin(t*.05+j),273+j*98,520+15*sin(t*.05+j+1),BLUE,6)
        f.dot(710+round(187*sin(t*.02)),673,Y,23)
        slider(f,410,332,1096,'호흡',1-min(t/max(1,starts[1]),1) if k==0 else 1,G)
        if k>=2:
            panel(f,609,410,700,316)
            f.text(960,490,'퍼즐  ·  일시 정지',44)
            f.text(960,637,'건너뛰기 허용' if k==2 else '퍼즐 건너뛰기',44,Y)
    elif n==19:
        f.d.polygon([(381,496),(1420,270),(1420,722)],fill='#3a2a26')
        f.dot(380,496,R,32)
        f.text(376,596,'적',38,R)
        f.dot(1030,496,G,45,k in (1,2))
        f.text(1038,619,'시야에 보임' if k in (0,3) else '은신 중',39)
        if k==2:slider(f,455,809,1020,'제한 시간',1-(t-starts[k])%210/210,Y)
        if k==3:f.arrow(968,495,651,495,Y,7)
        f.text(959,213,'조준할 때' if k==3 else '은신이 가능한 구간',39,Y)


def listen(f,n,t,k,starts):
    if n==14:
        f.text(447,375,'설정',44)
        panel(f,188,455,575,151)
        f.text(366,531,'자막 크기',40)
        f.text(665,531,'크게',42,G)
        f.arrow(831,529,1023,529,Y,7)
        f.text(1376,337,'화면 읽기 예시',43,Y)
        if k>=2:
            f.text(1376,523,'“자막 크기, 크게”',56)
            for x in range(47):
                h=round(9+34*abs(sin(t*.09+x)*cos(x*.17)))
                f.line(1112+x*12,687-h,1112+x*12,687+h,G,5)
    if n==16:
        for i,label in enumerate(('오를 수 있는 턱','공격이 닿은 순간')):
            x=558+813*i
            active=(k<2 or i==(t//139)%2)
            c=G if active else M
            if not i:
                f.d.line([(x-214,495),(x-73,495),(x-73,341),(x+212,341)],fill=c,width=10)
                f.arrow(x-164,466,x-164,296,Y,9)
            else:
                for v in range(10):
                    a=v*pi/5
                    f.line(x+63*cos(a),412+63*sin(a),x+142*cos(a),412+142*sin(a),Y,9)
            f.text(x,648,label,45,c)
            if k>=2 and active:f.text(x,788,'목록에서 선택',38,Y)
    if n==17:
        for i,(a,b) in enumerate(((325,457),(563,695),(848,1514))):
            y=367
            f.line(a,y,b,y,G,34)
            if k>=2:
                for x in range(a,b,18):
                    h=round(20+abs(sin(t*.08+x*.027))*39)
                    f.line(x,589-h,x,589+h,Y,7)
        f.text(960,242,'대사  ·  짧게 두 번, 길게 한 번',44)
        f.text(960,762,'리듬을 보여 주는 예시',34,M)
    if n==35:
        for i in range(2):
            y=372+294*i
            f.text(365,y,'폭을 좁히면' if i else '폭이 클 때',41)
            a,b=((743,1474),(1058,1248))[i]
            if i==1 and k<2:continue
            f.line(681,y,1595,y,GRID,6)
            f.line(a,y,b,y,Y,13)
            f.dot(a,y,G,19);f.dot(b,y,R,19)
            f.text(a,y-71,'속삭임',33,G)
            f.text(b,y-71,'폭발',33,R)


def settings(f,n,t,k):
    if n==3:
        for i,title in enumerate(('자막','접근성')):
            y=327+341*i
            panel(f,214,y-66,413,132,G if k==i+1 or k==3 else M)
            f.text(418,y,title,49)
            f.arrow(651,y,1128,515,Y,6)
        f.text(1394,415,'자막 크기',45,Y)
        f.text(1394,584,'크게',63)
    elif n==6:
        for i in range(3):
            x=470+i*484
            c=(G,R,BLUE)[i] if k!=3 else WHITE
            if k==0:c=("#86ad95","#8eaf92","#85a598")[i]
            if i==0 or k<2:f.dot(x,509,c,95,True)
            if k>=2 and i==1:f.d.rectangle((x-95,414,x+95,604),outline=c,width=11)
            if k>=2 and i==2:f.d.polygon([(x,403),(x-103,604),(x+103,604)],outline=c,width=12)
            if k>1:f.text(x,708,('목적지','물건','동료')[i],41,c)
        f.text(960,244,'색 단서' if k<=1 else '같은 밝기로' if k==3 else '모양 단서 추가',39,Y)
    else:
        rows={
         2:[('안 보여요','시각 정보'),('못 들었어요','자막과 신호'),('누르기 어려워요','조작 방법')],
         21:[('시각','화면 읽기'),('청각','자막'),('조작','입력 보조')],
         38:[('어디서','멈췄나요?'),('설정 후','달라졌나요?'),('원할 때','돌아갈 수 있나요?')]
        }[n]
        for j,(a,b) in enumerate(rows):
            y=307+j*196
            c=G if j<=k or n==38 else M
            f.text(522,y,a,50,c)
            f.arrow(844,y,1093,y,Y,7)
            f.text(1408,y,b,48)
            if k==3:check(f,1741,y)


def render(scene,progress,grab):
    n=int(scene);count=2 if n==38 else 4
    span=round(REFERENCE_SECONDS[scene]*60)
    starts=CUE_FRAMES.get(scene) or [round(i*span/count) for i in range(count)]
    t=round(progress*span)
    k=sum(t>=j for j in starts[1:])
    tag='얌얌코딩  ·  원리 예시'
    if n in (4,5,7,8,9,29,33):tag='언리얼  ·  자체 기능 예시'
    if n in (1,10,15,18,20,27,28,30,31,32,34,37):tag='유니티  ·  자체 기능 예시'
    f=Frame(TITLES[n-1],tag)
    if n in (1,10,37):door(f,n,t,k,starts,grab)
    elif n in (4,5,7,8,9,29,33):street(f,n,t,k,starts,grab)
    elif n in (15,28,30,31,34):lounge(f,n,t,k,grab)
    elif n in (20,27,32):arrow_demo(f,n,t,k,starts,grab)
    elif n==18:combat(f,t,k,grab)
    elif n in (22,23,24,25,26,36):directions(f,n,t,k,starts)
    elif n in (11,12,13,19):paths(f,n,t,k,starts)
    elif n in (14,16,17,35):listen(f,n,t,k,starts)
    else:settings(f,n,t,k)
    return f.im
