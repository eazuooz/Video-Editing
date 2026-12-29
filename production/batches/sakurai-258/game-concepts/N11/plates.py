from early import CaptureFrame as Frame,G,M,WHITE,Y,GRID,R,BG,ink
from kit import ramp
REFERENCE_SECONDS={f"{i:02}":17 if i!=31 else 10 for i in range(1,32)}
TITLES=["다 같이 보는 화면에서 길을 갈라 보세요","처음으로 손에 들고 나가는 대난투","한쪽은 작고 한쪽은 선명하고","내가 보는 길과 친구가 보는 길","같이 만들 수 있는 부분부터","한 명을 골랐는데 둘이 나온다면","작은 화면에서 눈으로 따라가기","동작 하나의 속도와 경기의 속도","각자 기억하는 무대","스쳐 간 사람과 거실에 모인 사람","각자 움직이는 5분","같은 시간에 서로 다른 곳에서","한 화면으로 모으는 방법","강해지는 방식까지 선택하게 하려면","같은 버튼에서 나가는 세 가지 불꽃","내 얼굴을 한 선수가 경기장에","피규어를 올려놓으면","친구 집에 데려가는 내 선수","똑같은 조건으로 겨루고 싶을 때","그 많은 숫자를 누가 맞출까","한 번의 공격을 고치는 팀","어디까지 맡길 수 있을까요","화면 한 장에 주어진 시간","싸우는 중에 손님이 늘어나면","발매한 뒤에도 고칠 수 있다면","선택 화면의 빈자리가 남긴 일","새 선수를 소개하는 순간도 놀이로","하나씩 기다리는 재미","먼저 나온 기종과 나중에 끝난 개발","마지막 선수를 발표하던 날","여럿이 한 화면을 쓸 때 생기는 재미"]
CUE_FRAMES={}
FULL=(0,0,1920,1080)
def audio_windows(scene):return ()


PAGES={int(key):value for key,value in {"2":["pad7","pad1"],"3":["run2","max2"],"10":["pass1","pass5","max1"],"11":["run1","run4","run5"],"12":["run3","run2","run6"],"14":["run5","run6"],"15":["custom1"],"16":["custom8","custom9"],"17":["ami8","ami1"],"18":["ami4","ami6","ami5"],"23":["run3","run4"],"24":["item1","poke1","assist2"]}.items()}
LABELS={int(key):value for key,value in {"2":["가지고 다니는 3DS","거실의 Wii U 게임패드"],"3":["개인의 화면","거실에서 보는 무대"],"10":["엇갈림 통신","상대의 말 밀기","Wii U  ·  8인 대전"],"11":["적과 전투","힘을 모으고","여섯 가지 강화"],"12":["흩어진 네 명","각자 보고 움직이기","모아 온 힘"],"14":["어떤 능력일까?","길이가 달라지는 막대"],"15":["기본 파이어볼","빠른 불꽃","느린 불덩이"],"16":["싸우는 방식","모자와 복장"],"17":["책상 위의 피규어","게임 속의 선수"],"18":["레벨 변화","능력치 조절","다른 선수와 대전"],"23":["휴대기 속 네 명","여기에 효과가 더해지면?"],"24":["아이템 등장","포켓몬 등장","도우미 등장"]}.items()}
SLOTS={int(key):value for key,value in {"1":[192.35,201.7],"5":[43.55,52.25],"7":[101.6,107.15],"19":[192.42,204.4],"25":[133.28,147.5],"26":[1.06,9.3],"27":[31.32,34.06],"30":[216,222.1]}.items()}
PULSE={
    2:[0,0,1,-1],3:[0,0,1,-1],10:[0,1,2,2],11:[0,0,1,2],12:[0,0,1,2],14:[-1,0,1,1],
    15:[-1,0,-1,2],16:[0,0,1,-1],17:[0,0,0,1],18:[0,1,2,-1],23:[0,0,-1,1],24:[1,2,0,-1]
}
FOCUS={
    1:['화면 아래 여섯 칸','양쪽 끝의 선수','멀어질수록 작은 선수','화면을 따로 준다면?'],
    5:['두 기종에서 같은 공격','버튼과 동작','얼마나 멀리 날아갈까?','같이 쓰는 규칙'],
    7:['위쪽으로 날아가는 순간','선수를 따라가 보세요','작은 화면의 가독성','설계에서 조절한 속도'],
    19:['실력만 보고 싶다면?','힘이 다른 상황을 상상','예상 밖의 조합','친구의 선택에 대응'],
    25:['출시 직전의 균형','새로 발견한 강한 기술','출시 뒤에도 조정 가능','새 선수도 추가 가능'],
    26:['추가 콘텐츠','기다리던 한 명','다음으로 붙여 볼 상대','모든 조합을 다시 검토'],
    27:['게임 속 등장 장면','Wii Fit 트레이너','어떤 동작을 쓸까요?','운동에서 대전으로'],
    30:['추가 선수 발표','다음 작품의 기획','얼티밋으로','각자 볼까, 같이 볼까?']
}
def still(f,src,x,y,maxw,maxh):
    scale=min(maxw/src.width,maxh/src.height)
    w=round(src.width*scale)
    h=round(src.height*scale)
    f.pic(round(x-w/2),round(y-h/2),w,h,src,(0,0,*src.size))

def photos(f,grab,n,k):
    if n==15:
        still(f,grab('custom1',0),960,448,1575,494)
        # Center each label on the corresponding third of the official strip.
        src=grab('custom1',0)
        third=round(min(1575,494*src.width/src.height)/3)
        xs=[960-third,960,960+third]
    else:
        keys=PAGES[n]
        spacing=882 if len(keys)==2 else 588
        xs=[round(960+spacing*(i-(len(keys)-1)*.5)) for i in range(len(keys))]
        for x,key in zip(xs,keys):
            still(f,grab(key,0),x,443,spacing-44,501)
    for j,x in enumerate(xs):
        c=Y if PULSE[n][k]==j or (n==15 and k==3 and j==1) else G if PULSE[n][k]<0 else M
        half=(third-31)//2 if n==15 else 207
        f.line(x-half,731,x+half,731,c,7)
        f.text(x,786,LABELS[n][j],40,c)
    if n==23:f.text(960,863,'1초 ÷ 60장  ≈  한 장에 16.7ms',36,Y)
    if n==24:f.text(960,863,'그림 자료는 Wii U 판  ·  등장하는 요소의 예',32,M)

def play(f,grab,n,k,t,starts):
    a,b=SLOTS[n]
    video=a+t/60%(b-a)
    speed='기본 속도'
    if n==7 and t/60>=b-a:
        video=104+((t/60-(b-a))/3)%3.1
        speed='1/3 속도  ·  재생'
    if n==27:
        if k<2:video=a+t/60%(b-a)
        elif k==2:
            video=32.61
            speed='등장 자세  ·  정지'
        else:video=41+((t-starts[3])/60)%7.45
    raw=grab('stock',video)
    f.pic(93,174,1192,670,raw,FULL)
    x=1560
    f.text(x,301,speed,35,G)
    if n==1:
        for j in range(6):
            pos=1347+j*86
            f.dot(pos,421,WHITE,24,True)
            f.text(pos,421,j+1,24)
            if k==0:
                left=132+184*j
                f.line(left,850,left+153,850,Y,7)
    elif n==7:
        f.arrow(x,481,x,375,G,8)
        if t/60>=b-a and 105.4<=video<=106.25:
            # Keep the pointer clear of the fighter and the launch flash.
            rise=max(0,min(1,(video-105.74)/.18))
            sx=93+round(1192*(.61-.07*rise))
            sy=174+round(670*(.44-.34*rise))
            f.arrow(sx-198,sy+55,sx-78,sy+8,BG,16)
            f.arrow(sx-198,sy+55,sx-78,sy+8,Y,9)
    elif n==26:
        for j in range(3):
            f.line(1371,413,1472+j*93,369+48*j,GRID,5)
            f.dot(1472+j*93,369+48*j,G,17)
        f.dot(1371,413,Y,19)
    else:
        for j in range(4):
            f.line(x-190+j*99,431,x-109+j*99,431,Y if k==j else GRID,11)
    f.text(x,596,FOCUS[n][k],37,Y)
    note={1:'실제 여섯 명의 대전',7:'날아가는 순간',27:'게임 속 등장과 대전'}.get(n,'같은 구간 반복')
    f.text(x,777,note,33,M)

def badge(f,x,y,r,c):
    f.dot(x,y-r*.27,c,r*.27)
    f.line(x,y-r*.07,x,y+r*.38,c,round(r*.54))
    f.dot(x,y,c,r,True)

def views(f,progress):
    # Compare two independently scrolling playfields to the same shared board.
    for j in range(2):
        x=220+j*374
        for dx in range(0,278,32):
            dy=(dx*.15)*(-1 if j else 1)
            f.line(x+dx,580+dy,x+dx+27,580+dy,GRID,9)
        center=x+139
        f.d.rectangle([x-10,315,x+287,652],outline=M,width=4)
        f.arrow(center,369,center+92*(2*j-1),369,G)
        badge(f,center+(2*j-1)*70*progress,489,47,G if j==0 else Y)
    for j in range(7):
        x=1110+j*99
        f.d.rectangle([x,446,x+91,537],outline=Y if j==3 else GRID,width=5)
    for j in range(2):
        x=1452+(1-progress)*(2*j-1)*250
        badge(f,x,351+275*j,43,G if j==0 else Y)
        f.line(x,405+275*j,x,438+110*j,G if j==0 else Y,6)
    f.text(539,740,'각자 보고 탐험',45,G)
    f.text(1452,740,'같은 칸을 두고 경쟁',45,Y)

def board(f,k,u):
    for j in range(2):
        f.text(250,358+j*235,['나','친구'][j],40,G if j==0 else Y)
        f.line(403,358+j*235,1584,358+j*235,GRID,4)
    amount=min(1,(k+u)/3)
    for j in range(2):
        x=976+528*(1-amount)*(2*j-1)
        y=317+318*j
        f.arrow(x,y,976,476,GRID)
        badge(f,x,y,58,G if j==0 else Y)
    f.d.rectangle([906,406,1046,546],fill=BG,outline=Y,width=6)
    f.text(976,476,'강화',42,Y)
    f.text(960,800,'같은 판에서 서로의 목표가 보입니다',43)

def people(f,k,u):
    f.text(960,236,'네 사람이 같은 조합을 고른 경우' if k>1 else '한 사람이 조종하는 캐릭터 수',43)
    for j in range(4):
        x=399+j*374
        badge(f,x,393,61,G)
        f.line(x,462,x,534,GRID,6)
        for sign in (-1,1):
            if sign==1 and (k==0 or k==1 and j>0):continue
            f.line(x,534,x+sign*66,589,GRID,6)
            f.dot(x+sign*73,625,Y,39)
    f.text(960,789,'동시에 움직이는 대상이  4 × 2 = 8' if k>1 else '첫 번째 플레이어가 둘을 조종' if k==1 else '플레이어 네 명',48,Y)

STEPS={
 8:['반다이 남코 스튜디오','초기에 협업 발표','전체 경기의 속도','X와 DX의 사이'],
 20:['수치 입력','감독 한 사람','다른 작품에서도 반복','검토 · 홍보까지'],
 21:['너무 멀리 밀려난 선수','기획자들이 수치 조절','대전으로 확인','다시 거리 비교'],
 22:['수치 입력에 참여','얼티밋에서 결과 감독','기획팀이 입력','처리 시간으로'],
 28:['선수 등장','발표를 하나의 행사로','친구와 공유','다음 작품까지'],
 29:['2014년 가을과 겨울','일본에서 두 기종의 순서','제품 생산과 유통','2016년 봄까지']
}
def task(f,n,k,u):
    if n==8:
        f.text(960,258,STEPS[n][k],45)
        f.line(375,481,1545,481,GRID,12)
        for j,txt in enumerate(['X','3DS / Wii U','DX']):
            x=375+j*585
            f.dot(x,481,G if j!=1 else Y,26)
            f.text(x,590,txt,51,Y if j==1 else WHITE)
        f.text(960,795,'경기의 템포를 상대적으로 비교한 예',35,M)
    elif n==21:
        for j in range(2):
            y=357+j*235
            f.text(238,y,['처음','조절 후'][j],42,M)
            f.line(401,y+54,1733,y+54,GRID)
            if j==1 and k<1:continue
            amt=ramp(u,0,.74) if k==j else 1
            x=440+(1160 if j==0 else 667)*amt
            f.line(440,y,x,y,(Y,G)[j],6)
            f.dot(x,y,(Y,G)[j],28)
            f.line(x,y-58,x,y+55,WHITE)
        f.text(960,811,STEPS[n][k]+'  ·  거리 예시',38)
    else:
        for j,phrase in enumerate(STEPS[n]):
            x=193+j*410
            yg=431 if j%2==0 else 561
            if j<3:f.line(x+113,488,x+523,488,GRID,7)
            f.dot(x+113,488,Y if j==k else G if j<k else GRID,18)
            f.text(x+113,yg,phrase,34,Y if j==k else WHITE if j<k else M)
        f.text(960,775,{20:'일이 한 사람에게 모일 때',22:'수치 입력과 검토의 분담',
                    28:'소식을 기다리는 시간도 놀이로',29:'추가 콘텐츠까지 이어진 제작'}[n],44,G)

def render(scene,progress,grab):
    n=int(scene)
    span=round(REFERENCE_SECONDS[scene]*60)
    count=2 if n==31 else 4
    starts=CUE_FRAMES.get(scene) or [round(i*span/count) for i in range(count)]
    t=round(progress*span)
    k=sum(t>=a for a in starts[1:])
    u=(t-starts[k])/max(1, (starts+[span])[k+1]-starts[k])

    tag='Wii U  ·  실황' if n in SLOTS else '닌텐도  ·  공식 자료' if n in PAGES else '원리 도식'
    if n==9:tag='공식 사진과 실황'
    f=Frame(TITLES[n-1],tag)
    if n==9:
        still(f,grab('arena1',0),519,471,843,490)
        f.pic(994,227,844,475,grab('stock',73.8+(t/60)%8.6),FULL)
        f.text(519,786,'3DS  ·  휴대기 무대',45,G)
        f.text(1416,786,'Wii U  ·  거실에서 하는 대전',45,Y)
    elif n in PAGES:photos(f,grab,n,k)
    elif n in SLOTS:play(f,grab,n,k,t,starts)
    elif n in (4,31):views(f,ramp(t,0,span*.81))
    elif n==13:board(f,k,u)
    elif n==6:people(f,k,u)
    else:task(f,n,k,u)
    return f.im
