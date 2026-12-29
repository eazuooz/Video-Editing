from early import CaptureFrame as Frame,G,M,WHITE,Y,GRID,R,BG,ink
from kit import ramp
REFERENCE_SECONDS={f"{i:02}":17 if i!=35 else 10 for i in range(1,36)}
TITLES=["오늘은 한 판만 하려 했는데","꺼내는 시간부터 재 보기","처음에는 보였던 제목","상자를 보관할지 고르기","카세트테이프 칸에 게임을","꺼내지 않고 읽는 법","조금만 커져도 달라져요","얇은 디스크가 쌓일 때","디스크마다 맞는 케이스","또 꺼낼 것과 한동안 둘 것","작은 디스크와 빌려준 자리","모양이 다르면 칸도 바꿔요","조종기를 꺼내는 횟수","오래 쉬던 게임기","어디에 꽂았더라?","찾을 때 필요한 단서","한곳에서 바꿔 가며 놀기","위에서 아래로 열어 볼까요?","자주 바꾸는 칸","손을 뻗는 자리","닫았을 때와 열었을 때","뒤로 돌면 보이는 선들","저 선 하나만 따라가 보기","오늘은 어디에서 할까요?","어느 기기에 연결됐을까","방을 옮겨도 같은 자리","우리 방에 맞춘다면","작을수록 바깥에 크게","양쪽 끝이 보여야 해요","꺼내 두어야 하는 물건","스스로 자리를 고르는 친구","그 한 장면을 다시 찾으려고","파일에도 남겨 둘 이름","드디어 두 사람이 앉을 차례","다시 찾을 수 있나요?"]
CUE_FRAMES={}
FULL=(0,0,1920,1080)
def audio_windows(scene):return ()


# Coordinates in the diagrams are explanatory. No electrical installation is shown.
WOOD='#674735'
SHELF='#a97c4f'
PAPER='#dde6db'
SLATE='#263734'
SKY='#7dbbfc'
PALETTE=[G,Y,SKY,R,WHITE,M]
NAMES=['달빛','행성','정원','해변','배달','새벽','광장']
ROOMS=['Series X   ·   PS5','Switch','PS4','PS3','Wii U','미니 게임기']
def box(f,x,y,w,h,body=SLATE,edge=None,r=12):
    f.d.rounded_rectangle((x,y,x+w,y+h),r,fill=body,outline=edge,width=4)

def slide(u):
    v=max(0,min(1,u*1.85))
    return v*v*(3-2*v)

def pad(f,x,y,c,s=1):
    a=round(109*s)
    b=round(47*s)
    for sign in (-1,1):
        f.dot(x+sign*(a-b),y+round(14*s),c,b)
    box(f,x-a,y-b,2*a,b*2,c,None,round(b*.9))
    ox=x-round(60*s)
    f.line(ox-round(21*s),y,ox+round(21*s),y,BG,round(10*s))
    f.line(ox,y-round(21*s),ox,y+round(21*s),BG,round(10*s))
    for i in (0,1):f.dot(x+round((44+26*i)*s),y+round((10-22*i)*s),BG,round(9*s))

def shelves(f,n,k,u):
    # The two copies of the same title become hard to spot in the rear row.
    if n in (2,3,4):
        f.text(965,226,['친구에게 부탁하기','맨 뒤에 있는 게임','상자의 그림부터 고르기'][n-2],42,M)
        for front in range(1+int(n==3 and k>=2)):
            shift=round((1-slide(u))*110+8) if front and k==2 else 8 if front else 0
            y=317+shift
            for i in range(7):
                color=PALETTE[(i+front+1)%6]
                x=338+178*i
                target=i==4 and not front
                h=267 if front else 297
                if target and n==4 and k>=2:y-=round(43*(slide(u) if k==2 else 1))
                box(f,x,y,142,h,color if front else SLATE,WHITE if front else color)
                if front:
                    f.dot(x+71,y+91,BG,29,True)
                else:
                    for j,ch in enumerate(NAMES[i]):f.text(x+71,y+88+63*j,ch,41,color)
                    f.text(x+71,y+250,'%02d'%(i+1),29,M)
                if target and n==2 and k==3:f.d.rectangle((x-12,y-12,x+154,y+h+12),outline=Y,width=8)
                y=317+shift
            box(f,285,y+h+6,1346,24,WOOD)
        f.text(960,828,{2:'「배달」을 찾아보세요',3:'앞줄이 가린 이름' if k>=2 else '한눈에 보이는 제목',4:'보관할 상자부터 결정합니다'}[n],43,Y)
        return
    if n in (5,6,7):
        f.text(929,235,'위에서 내려다본 정리함   ·   예시',39,M)
        box(f,257,463,1406,208,WOOD)
        for i in range(5):
            x=283+275*i
            box(f,x,483,247,166,BG)
            if i==2:continue
            box(f,x+9,502,229,129,SLATE,G)
            f.text(x+124,568,NAMES[i],40)
        wide=n==7
        top=316 if not k else 316+int((68 if wide else 186)*(slide(u) if k==1 else 1))
        if n==6:top=502
        if wide and k>=2:top=384-int(68*(slide(u) if k==2 else 1))
        w=336 if wide else 229
        box(f,956-w//2,top,w,129,PAPER,R if wide else Y)
        if k>=2 and n==6:
            f.text(956,top+38,'정원',36,BG)
            f.text(956,top+91,'1986. 10. 1',29,BG)
        elif wide and k==3:
            f.text(956,top+38,'정원 2',36,BG)
            f.text(956,top+91,'1994. 10. 1',29,BG)
        elif n!=6:f.dot(956,top+64,BG,31,True)
        if wide and k==1 and u>.38:
            for x in (808,1103):f.dot(x,491,R,20,True)
        if n==5:q='한 개만 먼저 넣어 봅니다'
        elif n==6:q='보이는 쪽에 제목과 날짜' if k>=2 else '어느 게임이었을까요?'
        else:q='다른 크기는 따로 보관합니다'
        f.text(960,784,q,43,Y)

def discs(f,n,k,u):
    def disc(x,y,r,c):
        f.dot(x,y,c,r)
        f.dot(x,y,BG,r//5)
        f.dot(x,y,BG,r-12,True)
    if n==8:
        for i in range(10):
            x=289+141*i
            y=430 if k>=2 and i>4 else 315
            box(f,x,y,108,272,SLATE,SKY if i<5 or k<2 else Y)
            f.text(x+54,y+146,str(i+1),39)
        if k>=2:
            f.text(626,234,'기종 A',40,SKY)
            f.text(1314,345,'기종 B',40,Y)
        f.text(960,792,'어떤 기기로 할까요?' if k>=2 else '케이스 열 개가 차지하는 폭',43)
    elif n==9:
        for i in range(2):
            x=495+890*i
            box(f,x-194,262,388,388,SLATE,R if i==0 else G)
            disc(x,456,166,SKY)
            if i==0:
                for j in range(-156,180,26):
                    f.line(x-155,456+j,x+155,456+j,M,3)
                if k>=1:f.line(x-198,655,x+198,259,R,12)
            f.text(x,753,['일반 CD용 부직포','블루레이용 케이스'][i],41,R if i==0 else G)
        f.text(940,451,'BD',59,SKY)
    elif n==10:
        for i in range(3):
            x=428+532*i
            box(f,x-137,343,274,305,SLATE,GRID)
            disc(x,498,112,[G,Y,SKY][i])
            f.text(x,734,['지금 하는 게임','오래 보관할 게임','음악 CD'][i],40)
        f.arrow(252+532*min(2,max(0,k-1)),285,603+532*min(2,max(0,k-1)),285,Y)
    elif n==11:
        disc(486,492,214,SKY)
        f.line(272,492,700,492,BG,7)
        box(f,370,448,232,88,BG)
        f.text(486,492,'8 cm',44,Y)
        for j in range(3):
            x=969+j*298
            box(f,x-132,352,264,275,SLATE,GRID)
            if j!=1 or k<2:disc(x,491,106,G)
            elif k==3:
                f.text(x,448,'대여 중',37,Y)
                f.text(x,532,'친구에게',34)
        f.text(1267,760,'빌려준 자리에 표시' if k>=2 else '작은 디스크용 칸',43)
    elif n==12:
        box(f,261,370,410,284,PAPER,None,79)
        disc(465,506,124,SKY)
        f.text(465,744,'PSP  ·  UMD',42,Y)
        box(f,890,319,796,381,WOOD)
        width=round(223-62*(0 if k<2 else slide(u) if k==2 else 1))
        for i in range(4 if k>=2 else 3):
            x=930+width*i
            if x+width>1680:continue
            box(f,x,348,width-10,316,BG)
            box(f,x+22,407,94,180,G)
            f.line(x+44,440,x+91,440,BG,10)
        f.text(1280,767,'손가락이 들어갈 틈',40)
def drawer(f,x,y,opened):
    for i in range(2):
        ty=y+172*i
        box(f,x,ty,515,161,WOOD,SHELF)
        if not i and opened:
            box(f,x+12,y+10,491,141,BG)
            pad(f,x+259,y+78,Y,.85)
        else:box(f,x+199,ty+69,117,21,SHELF)
    if opened:f.text(x+257,y+414,'첫 번째 서랍',43,Y)

def controls(f,n,k,u):
    if n==13:
        drawer(f,1031,310,k>=2)
        f.text(537,240,'매일 쓰는 조종기',40,G)
        pad(f,530,469,G,1.32)
        f.line(245,622,801,622,SHELF,29)
        if k<2:pad(f,530,710,Y,.86)
    elif n==14:
        drawer(f,301,344,True)
        f.text(1290,255,'손에 닿는 곳',40,G)
        pad(f,1289,497,Y,2.38)
        if k>=1:
            for sign in (-1,1):f.dot(1289+sign*159,591,WHITE,70,True)
            f.text(1290,737,'손잡이 확인',42)
    elif n==15:
        f.text(452,305,'컴포지트 영상',45,Y)
        box(f,310,491,222,97,Y)
        box(f,525,517,105,43,M)
        f.line(181,535,312,535,M,17)
        box(f,1015,307,576,408,SLATE,M)
        for x in (1188,1423):
            f.d.polygon([(x-73,439),(x+73,439),(x+73,480),(x+49,503),(x-50,503),(x-73,480)],fill=BG)
            f.text(x,564,'HDMI',36,M)
        if k>=2:f.text(841,535,'?',93,R)
        f.text(1300,788,'우리 집 TV의 단자 예시',35)
    elif n==16:
        for i,label in enumerate(['기기','영상선','보관 상자']):
            x=412+547*i
            box(f,x-188,346,376,264,[SLATE,SLATE,WOOD][i],SHELF)
            if i<=k+1:f.text(x,464,'03',75,Y)
            f.text(x,710,label,44)
        if k>=2:f.text(965,226,'목록에서 03번을 찾습니다',41,G)

def rack(f,x,focus,closed=False,openair=False):
    box(f,x,182,546,619,WOOD,SHELF)
    for j,name in enumerate(ROOMS):
        y=197+92*j
        c=Y if j==focus else M
        box(f,x+16,y,514,82,SLATE if closed else BG,c if j==focus else None,5)
        f.text(x+69,y+41,str(j+1),36,c)
        if closed:box(f,x+450,y+35,47,14,SHELF)
        else:f.text(x+310,y+41,name,36,c)
    box(f,x+16,749,514,34,SHELF)
    f.line(x+234,765,x+313,765,WOOD,9)
    if openair:
        for j in range(3):f.arrow(x+553,276+j*144,x+689,218+j*144,G,9)

def cable(f,x,y,end,colour,width=9):
    # Right angle turns remain at the same positions when highlighted.
    f.line(x,y,end,y,colour,width)
    f.line(end,y,end,745,colour,width)

def cabinet(f,n,k,u):
    if n in (17,18,19,20,21,26):
        focus={17:0,18:[0,1,2,2][k],19:(3 if u<.46 else 4) if k==0 else 5,20:1,21:0,26:4}[n]
        rack(f,280,focus,n==17 and k<2 or n==21 and not k,n==21 and k>0)
        if n==26:
            rack(f,1121,focus)
            f.text(545,848,'서재',37,G)
            f.text(1394,848,'거실',37,G)
            if k>=2:f.arrow(853,610,1090,610,Y)
        elif n==20:
            if k>=1:
                f.line(837,429,990,429,M,13)
                f.line(990,429,990,377,M,13)
                pad(f,993,511,G,1)
            f.text(1412,416,'자주 쓰면 걸이에',43,G)
            f.text(1412,536,'여분은 첫 서랍에',41,Y)
        elif n==21:
            f.text(1376,320,'통풍 공간',50,G)
            f.text(1376,483,['닫힌 문','열린 뒤판과 윗면','사용할 때는 문 열기','기기별 설명서 확인'][k],42)
            f.text(1376,666,'개인의 배치 사례',34,M)
        elif n==17:
            f.text(1356,339,'장 하나  ·  문 여섯 개',44,G)
            if k>=2:
                box(f,1130,502,448,136,SLATE,WHITE)
                for i in range(6):f.dot(1180+69*i,570,Y if i==focus else GRID,18)
                f.text(1354,742,'영상 입력 선택기',41)
        else:
            if n==19 and k==0:
                f.text(1368,340,'4   PS3',46,Y if focus==3 else WHITE)
                f.text(1368,492,'5   Wii U',46,Y if focus==4 else WHITE)
            else:
                f.text(1366,293,'선반 '+str(focus+1),46,Y)
                f.text(1366,458,ROOMS[focus],55)
                if n==19:f.text(1368,647,'비워 두는 자리 하나',40,G)
                else:f.arrow(1180,607,845,234+92*focus,Y,8)
        return
    if n in (22,23,25):
        box(f,198,188,796,525,WOOD,SHELF)
        focus=3 if n==25 else 1
        for j in range(6):
            y=216+j*81
            active=j==focus and n!=22
            box(f,219,y,348,63,BG,Y if active else None,5)
            f.text(389,y+32,ROOMS[j] if n!=25 or k>=2 else '선반 '+str(j+1),30,Y if active else WHITE)
            for i,c in enumerate([Y,SKY,G]):
                colour=c if n==22 or active and (i==0 if n==23 else i==1) else GRID
                cable(f,567,y+14+16*i,623+j*58+i*14,colour,5)
        if n==23 or n==25:
            pos=623+focus*58+(14 if n==25 else 0)
            colour=SKY if n==25 else Y
            cable(f,567,230+focus*81+(16 if n==25 else 0),pos,colour,10)
            port=1160+focus*91
            f.line(pos,745,port,745,colour,9)
            f.arrow(port,745,port,625,colour,9)
            box(f,1108,443,572,174,SLATE,M)
            for i in range(6):f.dot(1160+i*91,530,colour if i==focus and k>=2 else GRID,22)
            f.text(1390,342,'영상 입력 선택기' if n==23 else '전원별 표시 예시',44)
            f.text(1618,747,ROOMS[focus] if k>=2 else '어느 기기?',46,Y)
        else:
            for i,(name,c) in enumerate([('HDMI 영상',Y),('전원',SKY),('통신',G)]):
                f.line(1179,320+i*119,1276,320+i*119,c,13)
                f.text(1322,320+i*119,name,40,c,'l')
            f.text(1394,730,'뒤에서 본 장',40,M)
    elif n==24:
        f.text(960,217,'같은 기기',38,G)
        box(f,851,299,216,117,SLATE,G)
        pad(f,960,354,G,.63)
        for i,(label,x,w) in enumerate([('책상',463,195),('큰 화면',1444,309)]):
            c=Y if k%2==i else M
            box(f,x-w,487,2*w,248,SLATE,c)
            f.text(x,608,label,44,c)
            if k%2==i:f.arrow(960,426,x,470,c,9)

def tabletop(f,n,k,u):
    if n==28:
        for i,name in enumerate(['스포츠','퍼즐','액션','모험']):
            x=376+i*386
            f.d.polygon([(x-116,327),(x+33,327),(x+116,409),(x+116,668),(x-116,668)],fill=SLATE)
            f.line(x-81,390,x+9,390,PALETTE[i],10)
            box(f,x-94,468,188,114,PAPER)
            f.text(x,524,name if k>=3 else '?',35,BG)
        f.text(960,777,'분류 예시   ·   SD 카드',38,M)
    elif n==29:
        for j in range(3):
            y=296+195*j
            c=[M,Y,SKY][j]
            f.line(454,y,1012,y,c,13)
            f.line(1012,y,1012,y+91,c,13)
            f.line(1012,y+91,1497,y+91,c,13)
            for x,py in [(379,y),(1531,y+91)]:
                box(f,x-125,py-45,252,88,PAPER)
                f.text(x,py,['서재','스위치','어댑터'][j] if k>=2 else '?',36,BG)
        if k>=2:f.text(960,192,'같은 이름을 두 곳에',42,Y)
    elif n==30:
        f.line(264,694,1666,694,SHELF,31)
        for j in range(1+(k>=2)):
            x=601+j*695
            box(f,x-93,462,186,164,SLATE,G)
            f.dot(x,394,G,108)
            for sign in (-1,1):
                box(f,x+sign*60-20,611,40,64,G)
                f.line(x+sign*97,498,x+sign*136,570,G,29)
                if not j:f.dot(x+sign*37,398,BG,14)
            if j:
                box(f,x-66,455,133,134,Y)
                f.line(x-64,515,x+64,515,WOOD,8)
            f.text(x,792,'뒤쪽 가방' if j else '정면',42)
        if k>=2:f.arrow(825,478,1066,478,Y,9)
    elif n==33:
        box(f,238,291,1444,361,SLATE)
        f.text(960,399,'녹화 파일',41,M)
        for i,label in enumerate(['로파이 방','거실','소파에서 일어나기']):
            x=484+448*i
            if k>=2 or k==1 and not i:
                f.text(x,524,label,42,PALETTE[i])
                f.line(x-193,597,x+193,597,PALETTE[i],7)
        if k>=3:f.text(960,763,'로파이방_거실_소파에서일어나기.mp4',45,Y)
    elif n==35:
        drawer(f,995,309,True)
        pad(f,508,470,G,1.36)
        f.text(508,723,'자주 쓰는 것은 가까이',40,G)
        if k:f.arrow(704,465,938,410,Y,10)

def lofi(f,n,k,u,t,span,grab,starts):
    start,end={1:(.2,8),27:(24,35.9),31:(0,11.8),32:(37,43.9),34:(12,18.9)}[n]
    pos=start+(end-start)*(t/max(1,span))
    name='cat-motion' if n==31 else 'room'
    if n in (1,34) and k>0:
        f.pic(120,254,960,540,grab(name,pos),FULL)
        drawer(f,1228,301,n==34 and k>=1)
        if n==1:f.text(1480,220,'어디 있을까요?',39,G)
    elif n==27 and k>=2:
        f.pic(103,224,960,540,grab(name,pos),FULL)
        for i in range(2):box(f,1112+313*i,357,284,229,SLATE,SHELF)
        x=round(1552-293*(slide(u) if k==2 else 1))
        pad(f,x,463,G)
        f.text(1244,695,'가까운 자리',37,G)
        if k==3:f.text(1574,695,'빈칸',37,Y)
    else:
        f.pic(384,170,1152,648,grab(name,pos),FULL)
        if n==32 and k>=2:f.text(960,853,'어느 장면이었지?',39,G)

def render(scene,progress,grab):
    n=int(scene)
    span=round(REFERENCE_SECONDS[scene]*60)
    count=2 if n==35 else 4
    starts=CUE_FRAMES.get(scene) or [round(i*span/count) for i in range(count)]
    t=round(progress*span)
    k=sum(t>=a for a in starts[1:])
    u=(t-starts[k])/max(1, (starts+[span])[k+1]-starts[k])
    source='얌얌코딩  ·  유니티 로파이 방' if n in (1,27,31,32,34) else '가상 수납장  ·  위치 설명도' if n in range(17,27) else '얌얌코딩  ·  수납 예시'
    f=Frame(TITLES[n-1],source)
    if n in (1,27,31,32,34):lofi(f,n,k,u,t,span,grab,starts)
    elif n<=7:shelves(f,n,k,u)
    elif n<=12:discs(f,n,k,u)
    elif n<=16:controls(f,n,k,u)
    elif n<=26:cabinet(f,n,k,u)
    else:tabletop(f,n,k,u)
    return f.im
