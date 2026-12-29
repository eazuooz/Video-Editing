from early import CaptureFrame as Frame,G,M,WHITE,Y,GRID,R,BG,ink
from kit import ramp
REFERENCE_SECONDS={f"{i:02}":17 if i!=17 else 10 for i in range(1,18)}
TITLES=["고장 난 게임기에서 무엇을 챙길까?","가격표를 붙이기 어려운 물건","리모컨을 뒤집어 보세요","본인은 누가 만들었는지 모른다","두 화면에 나뉜 두 사람","게임기에서 축제 거리로","큰 등을 만들기 전에","작은 모형을 남긴 이유","감사의 말이 오가는 방향","내가 읽던 사람이 내 게임을 그린다면","앞판에 남은 것","게임기를 바꿔도 따라간 앞판","인증서에 적힌 번호","차례가 오는 동안","다시 찾아간 세가","움직이는 조종석을 어떻게 남길까?","그 물건으로 했던 일"]
CUE_FRAMES={}
FULL=(0,0,1920,1080)
def audio_windows(scene):return ()


from math import sin,cos,pi


def lens(f,x,y,c=G):
    f.d.rounded_rectangle((x-26,y-45,x+26,y+45),20,outline=c,width=5)
    f.dot(x,y,c,12)


def panel(f,x,y,c,writing,broken=False):
    f.d.rounded_rectangle((x-95,y-246,x+95,y+246),28,fill=c,outline=BG,width=4)
    f.d.rounded_rectangle((x-68,y-205,x-40,y+31),9,fill=BG)
    f.dot(x+23,y+116,BG,33)
    f.dot(x+23,y+116,R if broken else G,23,True)
    if writing:f.text(x+23,y-99,writing,36,BG)
    f.line(x-41,y+187,x+41,y+187,BG,7)


def machine(f,x,y,c):
    f.d.polygon([(x-115,y-202),(x+97,y-250),(x+245,y-218),(x+245,y+233),(x+97,y+249),(x-115,y+224)],fill=c)
    for i in range(7):f.line(x+141,y-119+i*13,x+207,y-132+i*13,BG,5)


def console(f,n,k,u):
    a,b=451,1337
    if n==12 and k==3:
        z=min(1,u*2)
        z=z*z*(3-2*z)
        machine(f,round(b+870*z),498,'#96ADB0')
        machine(f,round(a-750*z),498,'#425165')
        panel(f,round(b+(960-b)*z),498,Y,'이름')
        if z==1:f.text(960,812,'기기 모양이 달라져 앞판만 보관',41,G)
        return
    for i,x in enumerate((a,b)):
        machine(f,x,498,'#425165' if not i else '#96ADB0' if k>0 else GRID)
    f.text(a+50,808,'처음 쓰던 기기',38)
    f.text(b+50,808,'교체한 기기',38)
    label='?' if n==1 else '이름'
    if n==1:
        off=0 if k<2 else min(1,(u+k-2)*1.6)
    else:off=(0,min(1,u*1.5)*.45,.45+.55*min(1,u*1.5),1)[k]
    px=round(a+(b-a)*off)
    panel(f,px,498,Y,label,off==0)
    if 0<off<1:f.text(896,193,'떼어 낸 앞판',40,Y)


def remote(f,n,k):
    back=n==4 or k>0
    x=581
    f.d.rounded_rectangle((x-106,212,x+106,774),40,fill=WHITE)
    if not back:
        f.line(x-54,351,x+54,351,BG,34)
        f.line(x,297,x,405,BG,34)
        f.dot(x,486,BG,44)
        for i in range(3):f.dot(x+(i-1)*57,672,BG,10)
    else:
        f.d.rounded_rectangle((x-82,392,x+82,729),19,outline='#688382',width=6)
        f.dot(x,512,BG,57,True)
        for j in (-1,1):f.dot(x+21*j,501,BG,6)
        f.d.arc((x-22,499,x+22,540),10,170,fill=BG,width=4)
        f.text(x,641,'Mii',43,BG)
    f.text(x,824,'뒤쪽' if back else '앞쪽',37,G)
    if n==3:
        f.text(1237,415,['Wii 리모컨','뒤집어 보면','사용자를 닮은 얼굴','레이저 각인'][k],61,Y)
        if back:f.arrow(1010,496,705,512,Y,6)
    elif k<2:
        f.text(1237,445,'그려진 사람' if k==0 else '누가 만들었을까?',57,G)
        f.text(1237,569,'선물 받은 사람' if k==0 else '기록에 남지 않은 손길',40,M)
    else:
        for i in range(8):
            for j in range(5):
                x=972+80*i
                y=312+80*j
                c=(Y,G,R,WHITE)[(i+2*j)%4]
                f.dot(x,y,c,32)
                f.dot(x-11,y-6,BG,4)
                f.dot(x+11,y-6,BG,4)
                f.line(x-8,y+11,x+8,y+11,BG,4)
        f.text(1250,739,'한 사람씩 모인 얼굴',42,Y)


def play(f,n,t,k,u,grab):
    x=596
    pos=.13+t/60%3.46 if n==5 else 54.02+t/60%2.93
    f.pic(x-275,188,550,660,grab('pit',pos),(0,0,1080,1296))
    if n==5:
        y=350 if k<2 else 666
        f.arrow(1045,y,889,y,Y)
        f.text(1391,y,['닌텐도 3DS','위에서 전투','아래에서 대화','거리에서는 함께'][k],52,G)
    else:
        f.text(1361,358,'독자  →  게임 개발자',50,Y)
        f.text(1361,537,'만화가  →  게임 그림',50,G)
        if k>=2:f.text(1361,702,'후쿠미쓰 시게유키',39)
        f.text(1370,808,'왼쪽은 게임 실황',33,M)


def festival(f,n,k,grab):
    tag='float' if n==6 else 'parade'
    im=grab(tag,0)
    w,h=im.size
    f.pic(104,491-h//2,w,h,im,(0,0,w,h))
    x=1452
    if n==6:
        f.text(x,291,'고쇼가와라',50,G)
        if k>=1:f.text(x,397,'2011년 8월',41,WHITE)
        if k>=2:
            f.text(x,552,'높이 약 10m',63,Y)
            f.line(1100,325,1100,690,Y,5)
            for y in [325,690]:f.line(1083,y,1117,y,Y,5)
        if k==3:f.text(x,714,'받침대의 Mii 모자이크',41,G)
    else:
        f.text(x,281,['날개와 몸의 거리','옆에서 보는 모양','제작팀에 전달할 모형','3D 프린팅'][k],44,Y)
        if k<2:
            f.d.rounded_rectangle((1230,413,1351,634),42,fill=G)
            f.text(1291,697,'몸',37,G)
            x=1292 if not k else 1595
            f.d.polygon([(x-38,583),(x-7,425),(x+72,350),(x+41,511)],fill=Y)
            if k:
                f.arrow(1367,530,1543,530,WHITE,6)
                f.text(1595,697,'날개',37,Y)
            else:
                f.text(1535,520,'겹쳐 보이면?',40,WHITE)
        for i in range(3 if k>=2 else 0):
            x=1255+195*i
            f.d.polygon([(x,435),(x+78,482),(x,529),(x-78,482)],fill=G)
            f.d.polygon([(x,535),(x+78,489),(x+78,599),(x,644)],fill='#478C84')
            f.d.polygon([(x,535),(x-78,489),(x-78,599),(x,644)],fill='#30565B')
            if k>1:
                for y in range(545,646,14):f.line(x,y,x+78,y-46,M,2)
        if k>1:f.text(1452,718,'모형은 약 세 점',37,G)
    f.text(584,821,'닌텐도  ·  2011년 축제 안내 자료',31,M)


def cabinet(f,n,k,u,t):
    if n==14:
        f.text(962,234,'기다리는 동안에도 흐르는 시간',49,WHITE)
        for j in range(2):
            y=401+221*j
            r=(t/(260+73*j)+.28*j)%1
            c=Y if not j else G
            f.text(276,y,('아군','상대')[j],47,c)
            f.line(484,y,1496,y,GRID,25)
            f.line(484,y,484+int(1012*r),y,c,25)
            if r>.83:f.text(1657,y,'곧 행동',33,c)
        f.note('공모전 기획안을 상상해 그린 예시')
        return
    f.text(560,220,'조종석이 기울어지는 방향',46,G)
    f.line(161,716,942,716,M,7)
    f.d.polygon([(508,556),(614,556),(699,713),(422,713)],fill=GRID)
    angle=.34*sin(t/60*2.2)
    def point(x,y):
        return (round(560+x*cos(angle)-y*sin(angle)),round(481+x*sin(angle)+y*cos(angle)))
    def poly(coords,c):
        f.d.polygon([point(*p) for p in coords],fill=c)
    poly([(-267,7),(-159,-119),(140,-119),(261,11),(191,142),(-192,142)],G)
    poly([(-100,-97),(105,-97),(190,9),(-179,9)],BG)
    poly([(-111,65),(111,65),(76,94),(-76,94)],BG)
    for x in (-179,179):f.dot(*point(x,55),Y,15)
    f.dot(560,481,WHITE,12)
    f.text(1383,315,['애프터 버너','앞뒤와 좌우','부품이 닳으면','교체용 부품을 출력'][k],49,Y)
    if k==1:
        f.text(560,786,'앞에서 본 좌우 기울기',36,WHITE)
        x,y=1383,539
        f.d.polygon([(x-72,y+160),(x+72,y+160),(x,y+8)],fill=GRID)
        a=.31*sin(t/60*2.7)
        def side(dx,dy):
            return round(x+dx*cos(a)-dy*sin(a)),round(y+dx*sin(a)+dy*cos(a))
        f.d.polygon([side(*pt) for pt in ((-210,-88),(-128,-88),(-79,-37),(35,-37),(53,-90),(152,-90),(202,32),(-180,32))],fill=Y)
        f.dot(x,y,BG,11)
        f.line(x-225,y+160,x+225,y+160,M,6)
        f.text(x,786,'옆에서 본 앞뒤 기울기',36,WHITE)
        return
    for i in range(3):
        r=73 if i==1 else 46
        x=1200+180*i
        f.dot(x,543,Y if i==1 and k>1 else M,r,True)
        f.dot(x,543,GRID,r//3)
    f.note('조종석 움직임을 설명하는 그림')


def objects(f,n,k,u,t):
    if n in (1,12):console(f,n,k,u)
    elif n in (3,4):remote(f,n,k)
    elif n in (14,16):cabinet(f,n,k,u,t)
    elif n in (11,17):
        machine(f,481,497,GRID)
        panel(f,481,497,Y,'이름' if k>0 or n==17 else '?',n==11 and k==3)
        if n==11:f.text(1294,490,['떼어 둔 물건','Xbox 360  ·  각인','2005년 12월','갑작스러운 고장'][k],56,G)
        else:
            f.text(1315,430,'앞판에는 이름',56,Y)
            f.text(1315,595,'모형에는 제작 과정',56,G)
    elif n==13:
        f.d.rounded_rectangle((492,209,1428,754),14,fill='#F3E8CA')
        f.text(960,339,'게임 기획안 공모',61,BG)
        f.line(625,426,1295,426,BG,4)
        if k:f.text(960,521,'준기획자  ·  004',55,BG)
        if k>1:f.text(960,654,'1980년대 말',42,'#526A64')
        f.note('세가  ·  설명용 도식')
    elif n==9:
        for x,name,c in [(493,'미야모토 시게루',G),(1427,'받은 사람',Y)]:
            f.dot(x,417,c,59)
            f.d.rounded_rectangle((x-92,488,x+92,603),27,fill=c)
            f.text(x,710,name,47,c)
        if k>=1:f.arrow(636,425,1271,425,G,8)
        if k>=2:f.arrow(1271,540,636,540,Y,8)
        f.text(960,318,'감사한 마음',41)
    elif n==2:
        for j,word in enumerate(['게임기','트로피','리모컨']):
            x=403+j*559
            c=(G,Y,WHITE)[j]
            if j==0:
                machine(f,x-72,494,GRID)
                lens(f,x,510,Y)
            elif j==1:
                f.d.polygon([(x-119,332),(x+119,332),(x+43,506),(x-43,506)],fill=c)
                f.line(x,502,x,606,c,20)
                f.line(x-92,606,x+92,606,c,20)
                if k>0:f.line(x-143,616,x+142,322,R,11)
            else:
                f.d.rounded_rectangle((x-49,323,x+49,639),15,fill=c)
                f.dot(x,415,BG,21)
            f.text(x,797,word,42,c)

def render(scene,progress,grab):
    n=int(scene)
    span=round(REFERENCE_SECONDS[scene]*60)
    count=2 if n==17 else 4
    starts=CUE_FRAMES.get(scene) or [round(i*span/count) for i in range(count)]
    t=round(progress*span)
    k=sum(t>=a for a in starts[1:])
    u=(t-starts[k])/max(1, (starts+[span])[k+1]-starts[k])
    tag='파르테나의 거울  ·  SpectreBull' if n in (5,10) else '닌텐도  ·  고쇼가와라' if n in (6,7,8) else 'SEGA  ·  PlayablePassion' if n==15 else '소장품 이야기  ·  설명 그림'
    f=Frame(TITLES[n-1],tag)
    if n in (5,10):play(f,n,t,k,u,grab)
    elif n in (6,7):festival(f,n,k,grab)
    elif n==8:
        f.pic(832,208,960,580,grab('parade',0),(0,0,960,580))
        f.text(427,294,'모형 약 세 점',47,Y)
        for j in range(3):
            x=222+204*j
            f.d.ellipse((x-62,402,x+62,547),outline=G,width=5)
            f.d.rectangle((x-73,555,x+73,573),fill=G)
            f.dot(x,472,G,12)
        f.text(427,681,['형태를 전달','사진으로 보관','멀리서 보는 실물','작업에 쓰인 모형'][k],41)
        f.text(1312,833,'2011년 축제  ·  닌텐도 안내에 실린 등',32,M)
    elif n==15:
        f.pic(383,159,1152,648,grab('coast',13.02+(t/60)%8.39),FULL)
        f.text(960,857,'소닉 더 헤지혹  ·  2006년 게임 실황',36,G)
    else:objects(f,n,k,u,t)
    return f.im
