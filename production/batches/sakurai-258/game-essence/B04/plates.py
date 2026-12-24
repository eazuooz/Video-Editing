"""GE04 · Seven questions about fun. Every event waits for the sentence that names it.

Listening scenes (11, 12, 17, 18) play their sound after the last word. TAIL is that time in frames;
minActionFrames in the storyboard is the recorded voice plus TAIL.
"""
import json
from math import atan2, cos, hypot, pi, sin
from pathlib import Path

from PIL import Image
import kit
from early import Frame, M, G, Y, R, GRID, BG, WHITE

BOARD = json.loads(Path(__file__).with_name("edit-blueprint.json").read_text(encoding="utf-8"))
MIN_ACTION = BOARD["minActionFrames"]
REFERENCE_SECONDS = {f"{n:02}":v for n,v in enumerate(
    (21,23,19,22,21,22,20,20,21,23,18,12,17,21,19,21,14,20,14,22,19,20,23,10),1)}
CUE_FRAMES = {}
TAIL = {"11":150,"12":282,"17":372,"18":372}
SOLO_AUDIO_SCENES = tuple(TAIL)
BLUE, CREAM = "#97cdeb", "#efe7cf"
CASES = ("조작","대화","연출","팬의 기억","현실감","만들기","박자")
ROOM = "얌얌코딩   ·   유니티 로파이 방"
HOSPITAL = "Ghostwire: Tokyo   ·   N00B13   /   CC BY   ·   발췌"
S = 1408/1920


def length(s):
    n=round(REFERENCE_SECONDS[s]*60)
    if n < MIN_ACTION.get(s,0):
        raise ValueError((s,n))
    return n


def quiet(s):
    """First frame after the last word of a listening scene."""
    return length(s)-TAIL[s]


def audio_windows(scene):
    if scene not in TAIL:
        return []
    n=length(scene)
    if scene=="11":
        a=cue("11",3,.42)
        return [("fire",a/n,1.,1.,1.+(n-a)/60)]
    media,x,frames={"12":("sound",0.,276),"17":("sound",12.,360),"18":("sound",6.,360)}[scene]
    a=quiet(scene)+6
    return [(media,a/n,(a+frames)/n,x,x+frames/60)]


def cue(s,k,t):
    loc=CUE_FRAMES.get(s,())
    return loc[k-1] if len(loc)>=k else round(t*length(s))


def between(a,b,u):
    return round(a+u*(b-a))


def eased(u):
    u=max(0.,min(1.,u))
    return u*u*(3-2*u)


def pic(f,img,x,y,w,h,crop=None):
    if crop:
        img=img.crop(crop)
    f.im.paste(img.resize((w,h),Image.Resampling.BILINEAR),(x,y))


def pair(f,a,b,labels,tints=(G,Y),lit=(True,True)):
    for j,img in enumerate((a,b)):
        x=85+j*924
        if img is not None:
            pic(f,img,x,210,828,466)
        else:
            f.d.rectangle((x,210,x+828,676),outline=GRID,width=4)
        c=tints[j] if lit[j] else GRID
        f.line(x,680,x+828,680,c,6)
        if lit[j]:
            f.text(x+414,745,labels[j],45,tints[j])


def side(src,title,lines,by,sub="실제 플레이   ·   1배속"):
    f=Frame("","")
    pic(f,src,0,0,1408,792)
    f.d.rectangle((1408,0,1920,822),fill=BG)
    f.text(1664,106,title,42,Y)
    f.text(1664,182,sub,32,M)
    for j,line in enumerate(lines):
        f.text(1664,351+j*77,line,45,G if j==0 else WHITE)
    f.text(960,846,by,34,M)
    return f


def traced(f,points,u,color,width=7,head=False):
    """Draw a polyline up to the fraction u of its length."""
    parts=[hypot(b[0]-a[0],b[1]-a[1]) for a,b in zip(points,points[1:])]
    left=max(0.,min(1.,u))*sum(parts)
    if left<=0:
        return points[0]
    done=[points[0]]
    for (a,b),n in zip(zip(points,points[1:]),parts):
        k=min(1.,left/n)
        done.append((a[0]+k*(b[0]-a[0]),a[1]+k*(b[1]-a[1])))
        left-=n
        if left<=0:
            break
    f.d.line(done,fill=color,width=width,joint="curve")
    if head and len(done)>1:
        (x,y),(a,b)=done[-2:]
        angle=atan2(b-y,a-x)
        f.d.polygon([(a+10*cos(angle),b+10*sin(angle))]+
                    [(a-24*cos(angle+q),b-24*sin(angle+q)) for q in (-.55,.55)],fill=color)
    return done[-1]


def ring(f,box,color,u=1.,width=7):
    if u>0:
        f.d.arc(box,-90,-90+360*min(1.,u),fill=color,width=width)


# ---- pictures drawn by us ----------------------------------------------------------------------

def envelope(f,x,y,k=1.):
    """An opened letter: the flap is up and the sheet sticks out."""
    p=lambda *v:[(x+k*a,y+k*b) for a,b in v]
    f.d.polygon(p((-100,-30),(0,-104),(100,-30)),fill="#cbbf9d",outline=BG)
    f.d.rectangle(p((-76,-84),(76,20)),fill=WHITE,outline=BG,width=3)
    for j in range(3):
        f.d.line(p((-54,-62+j*22),(54 if j<2 else 8,-62+j*22)),fill="#8d9a92",width=max(2,round(5*k)))
    f.d.polygon(p((-100,-30),(0,36),(100,-30),(100,98),(-100,98)),fill=CREAM,outline=BG)
    f.d.line(p((-100,98),(-22,22)),fill="#8e7243",width=max(2,round(4*k)))
    f.d.line(p((100,98),(22,22)),fill="#8e7243",width=max(2,round(4*k)))


def key(f,x,y,k=1.):
    r=round(30*k)
    f.dot(x-50*k,y,Y,r,True)
    f.line(x-20*k,y,x+84*k,y,Y,max(4,round(12*k)))
    for a in (54,80):
        f.line(x+a*k,y,x+a*k,y+32*k,Y,max(4,round(12*k)))


def novel(f,img,box,words,count=None,name="나"):
    """A made-up visual novel: our room with our own line of dialogue."""
    x,y,w,h=box
    pic(f,img,x,y,w,h)
    k=w/1260
    top=y+h-round(178*k)
    f.d.rounded_rectangle((x+round(46*k),top,x+w-round(46*k),y+h-round(24*k)),radius=round(16*k),
                          fill=BG,outline=CREAM,width=max(2,round(4*k)))
    f.d.rectangle((x+round(78*k),top-round(26*k),x+round(178*k),top+round(26*k)),fill=CREAM)
    f.text(x+round(128*k),top,name,max(22,round(40*k)),BG)
    words=words[:count] if count is not None else words
    if words.strip():
        f.text(x+round(100*k),top+round(88*k),words,max(22,round(46*k)),WHITE,"l")


# ---- scenes -------------------------------------------------------------------------------------

def opening(i,grab):
    ask,room=cue("01",4,.52),cue("01",5,.8)
    if i<ask:
        return side(grab("room",min(68.9,51+i/60)),"잠든 삼색이",("점수도 없는데","조금만 더","보고 싶다면?"),ROOM,"실제 녹화   ·   1배속")
    if i<room:
        f=Frame("이 방에서 잠시 더 머무는 이유","얌얌코딩 유니티 방   ·   1배속")
        t=min(7.9,(i-ask)/60)
        pair(f,grab("room",12+t),grab("room",57+t),("쉬고 싶은 자리","다시 보고 싶은 고양이"))
        return f
    return side(grab("room",(i-room)/60),"같은 방 전체",("실마리를","하나씩","찾아봅니다"),ROOM,"실제 녹화   ·   1배속")


def plot(i):
    f=Frame("계속하고 싶은 이유가 뭘까요?","일곱 가지 관찰")
    s2,s3,s4,s5=(cue("02",k,t) for k,t in ((2,.2),(3,.45),(4,.62),(5,.84)))
    if s2<=i<s4:
        gone=eased((i-s3)/50)
        second=between(s2,s3,.5)
        for y,(a,b),start,c in ((345,("위험","보상"),s2,Y),(575,("나","상대"),second,BLUE)):
            if i<start:
                continue
            ink=GRID if gone>.5 else WHITE
            u=eased((i-start)/40)
            f.text(560,y,a,66,ink)
            traced(f,[(720,y),(1190,y)],u,GRID if gone>.5 else c,9,True)
            if b=="상대" and u>=1:
                traced(f,[(1180,y+38),(720,y+38)],eased((i-start-40)/30),GRID if gone>.5 else c,9,True)
            if u>.6:
                f.text(1370,y,b,66,ink)
        if gone>0:
            traced(f,[(400,680),(1530,230)],gone,R,9)
            f.note("오늘은 이 밀고 당기기를 잠깐 덜어 냅니다.")
        return f
    for j,s in enumerate(CASES):
        a=-pi*.5+2*pi*j/7
        x,y=round(960+690*cos(a)),round(501+276*sin(a))
        shown=i>=s4+16*j
        if not shown:
            continue
        first=i>=s5 and j==0
        f.line(round(960+300*cos(a)),round(501+120*sin(a)),round(960+560*cos(a)),round(501+218*sin(a)),Y if first else GRID)
        f.text(x,y,s,58 if first else 48,Y if first else G)
    if i<s2:
        traced(f,[(1316,499),(1500,499),(1500,712),(420,712),(420,499),(592,499)],(i-10)/110,G,9,True)
        f.text(960,762,"한 판 더",46,G)
    f.d.rounded_rectangle((604,405,1316,592),radius=18,fill=BG,outline=GRID,width=4)
    words="다시 하고 싶다" if i<s2 else "다시 손이 가는 이유" if i<s5 else "움직여 보는 즐거움"
    f.text(960,499,words,54,Y)
    return f


def goose(i,grab):
    s2,s3,s4,s5=(cue("03",k,t) for k,t in ((2,.16),(3,.35),(4,.57),(5,.78)))
    by="Untitled Goose Game   ·   LongplayArchive  /  Spazbo4"
    mark=48
    if i<s3:
        f=side(grab("goose",max(0,min(6.4,(i-mark)/60))),"거위 게임",
               ("돗자리에서","부리를","뗍니다") if i>=s2 else ("부리로 물고","뒤로","당깁니다"),by)
        if i<mark:
            ring(f,(372,388,608,586),Y,i/26)
            ring(f,(534,460,620,546),G,(i-12)/26)
        return f
    if i<s4:
        f=side(grab("goose",4.1),"거위 게임",("반대로도","당겨 볼까요?"),by,"정지 화면")
        traced(f,[(452,506),(330,486),(196,414)],(i-s3-20)/60,Y,12,True)
        return f
    f=Frame("손에 맞춰 움직이는 물건","무선 조종 자동차   ·   우리 도식")
    t=(i-s4)/60*1.15+.4
    path=lambda q:(1285+430*sin(q),480+178*sin(2*q))
    x,y=path(t)
    dx,dy=430*cos(t),356*cos(2*t)
    n=hypot(dx,dy)
    ux,uy=dx/n,dy/n
    f.d.rounded_rectangle((116,268,570,700),radius=54,outline=GRID,width=7)
    f.dot(343,484,GRID,132,True)
    f.line(343,484,343+92*ux,484+92*uy,Y,20)
    f.dot(343+92*ux,484+92*uy,Y,50)
    f.text(343,756,"내 손",45,Y)
    f.d.rounded_rectangle((760,230,1810,706),radius=20,outline=GRID,width=5)
    trail=[path(max(.4,t-k*.03)) for k in range(26)]
    f.d.line(trail,fill=GRID,width=16,joint="curve")
    turn=lambda a,b:(x+a*ux-b*uy,y+a*uy+b*ux)
    for a in (-34,34):
        for b in (-36,36):
            f.d.polygon([turn(a+p,b+q) for p,q in ((-15,-8),(15,-8),(15,8),(-15,8))],fill=M)
    f.d.polygon([turn(a,b) for a,b in ((-56,-28),(40,-28),(60,-12),(60,12),(40,28),(-56,28))],fill=G)
    f.d.polygon([turn(a,b) for a,b in ((4,-20),(28,-15),(28,15),(4,20))],fill=BG)
    f.text(1285,756,"움직이는 물건",45,G)
    if i>=s5:
        f.note("내가 튼 쪽으로 곧바로 움직이면 자꾸 만져 보고 싶어집니다.")
    return f


def lane(f,y,name,c,x0=486,x1=1755,at=None):
    f.text(88,y,name,44,c,"l")
    f.line(x0,y,x1,y,GRID,11)
    if at is not None:
        f.line(x0,y,at,y,c,11)
        f.dot(at,y,c,36)


def release(i):
    s2,s3,s4,s5=(cue("04",k,t) for k,t in ((2,.23),(3,.44),(4,.53),(5,.73)))
    if i<s4:
        f=Frame("손을 놓는 순간 뭘 느끼나요?","가상 조작 비교")
        f.line(1152,255,1152,690,Y,6)
        f.text(1152,213,"손을 뗀 위치",42,Y)
        def at(n,slide):
            return 489+663*min(1,n/80)+366*slide*eased((n-80)/70)
        again=(i-s3)%190
        a=at(i-16 if i<s3 else again,0) if i<s3 else at(again,0)
        lane(f,369,"바로 멈춤",G,at=max(489,a))
        if i>=s2:
            n=i-s2 if i<s3 else again
            x=at(n,1)
            lane(f,599,"감속 후 멈춤",BLUE,at=x)
            if n>=150:
                traced(f,[(1152,672),(x,672)],1,BLUE,6)
                f.text(1335,728,"더 간 거리",38,BLUE)
        else:
            lane(f,599,"감속 후 멈춤",GRID)
        if i>=s3:
            f.note("어느 쪽을 다시 해 보고 싶나요?")
        return f
    if i<s5:
        f=Frame("작은 점을 선에 맞춰 세워 보세요","가상 도전")
        f.line(1420,300,1420,640,G,8)
        f.text(1420,252,"목표 선",44,G)
        f.line(250,470,1755,470,GRID,11)
        n=i-s4
        step=max(1,(s5-s4)//3)
        k=min(2,n//step)
        stops=(1250,1560,1420)
        for j in range(k):
            f.dot(stops[j],470,R,30,True)
            f.text(stops[j],566,("모자람","지나침")[j],40,R)
        u=(n-k*step)/max(1,step-14)
        x=250+(stops[k]-250)*(1-(1-min(1.,u))**2.2)
        f.dot(x,470,Y if u<1 or k<2 else G,36)
        if k==2 and u>=1:
            f.text(1420,700,"딱!",60,G)
        return f
    f=Frame("멈추는 거리를 다듬기","가상 조작 비교")
    f.line(900,232,900,742,Y,6)
    f.text(900,196,"손을 뗀 위치",38,Y)
    n=(i-s5)%170
    for y,name,slide,c in ((320,"짧게",90,M),(490,"중간",330,G),(660,"길게",760,BLUE)):
        x=489+411*min(1,n/60)+slide*eased((n-60)/70)
        lane(f,y,name,c,at=x)
        if n>=130:
            f.d.rectangle((900,y+44,x,y+52),fill=c)
    f.note("다시 해 보고 싶은 쪽을 찾을 때까지 거리를 바꿔 봅니다.")
    return f


def story(i,grab):
    s2,s3,s4,s5=(cue("05",k,t) for k,t in ((2,.27),(3,.45),(4,.71),(5,.84)))
    if i<s3:
        f=Frame("대사를 읽으며 따라가는 이야기","가상 비주얼 노벨   ·   우리 방으로 만든 예시")
        words,start=("어젯밤 누가 이 방에 다녀간 것 같다.",50) if i<s2 else ("책상 위에 못 보던 게 놓여 있다.",s2+20)
        novel(f,grab("room",69.1+min(7.7,i/60)),(330,168,1260,709),words,max(0,(i-start)//4))
        return f
    f=Frame("돌아온 열쇠","가상 비주얼 노벨   ·   우리 방으로 만든 예시")
    second=between(s3,s4,.52)
    pair(f,grab("room",40),grab("room",56),("책상의 편지","고양이 옆 열쇠"),lit=(True,i>=second))
    envelope(f,700,560)
    ring(f,(576,440,824,684),G,(i-s3-10)/40,6)
    if i>=second:
        key(f,1206,562)
        ring(f,(1106,494,1330,634),Y,(i-second-6)/40,6)
    if s4<=i<s5:
        f.note("누가 이 편지를 열었을까요?")
    elif i>=s5:
        f.note("어느 쪽부터 살펴볼까요?")
        j=(i-s5)//50%2
        x=85+j*924
        f.d.rectangle((x-6,204,x+834,686),outline=(G,Y)[j],width=8)
    return f


def read(i):
    f=Frame("같은 이야기, 다른 순서","대화형 서사   ·   가상 예시")
    s2,s3,s4,s5=(cue("06",k,t) for k,t in ((2,.2),(3,.4),(4,.6),(5,.8)))
    f.d.rectangle((246,182,1674,316),fill=CREAM)
    f.text(960,249,"“두고 간 열쇠를 돌려줄게.”",54,BG)
    for start,y,s,q,c in ((s2,453,"편지부터 읽으면","열쇠가 어디 있지?",G),(s3,622,"열쇠부터 집으면","누가 가져왔지?",Y)):
        on=i>=start
        if c==G:
            envelope(f,250,y-4,.52)
        else:
            key(f,244,y,.72)
        f.text(566,y,s,48,c if on else M)
        if on:
            traced(f,[(830,y),(1070,y)],(i-start-20)/40,c,9,True)
            if i>=start+50:
                f.text(1410,y,q,54,WHITE)
    if s4<=i<s5:
        f.note("증언과 어긋나는 물건을 골라 보세요.")
    elif i>=s5:
        f.note("따라가던 이야기에 맞혀 보는 긴장이 붙습니다.")
    return f


def hospital(i,grab):
    s2,s3,s4,s5=(cue("07",k,t) for k,t in ((2,.24),(3,.45),(4,.63),(5,.8)))
    if i<s2:
        f=Frame("이야기를 만나는 두 방법","가상 비주얼 노벨과 실제 액션 게임   ·   정지 화면")
        second=between(0,s2,.36)
        pair(f,None,grab("hospital",1.4) if i>=second else None,("읽으며 따라가기","직접 걸어 들어가기"),lit=(True,i>=second))
        novel(f,grab("room",73),(85,210,828,466),"어젯밤 누가 이 방에 다녀간 것 같다.")
        f.text(960,849,HOSPITAL+"      |      "+"얌얌코딩 유니티 방",30,M)
        return f
    stop=4.5
    if i<s3:
        return side(grab("hospital",max(.3,stop-(s3-i)/60)),"고스트와이어 도쿄",("어두운","병원 복도를","지납니다"),HOSPITAL)
    if i<s4:
        f=side(grab("hospital",stop),"고스트와이어 도쿄",(),HOSPITAL,"정지 화면")
        u=eased((i-s3)/36)
        f.d.rectangle((32,52,32+194*u,122),outline=Y,width=6)
        if u>=1:
            pic(f,grab("hospital",stop),1438,290,452,140,(56,84,298,159))
            f.d.rectangle((1434,286,1894,434),outline=Y,width=5)
            f.text(1664,500,"마리의 병실로",45,G)
            f.text(1664,577,"가세요",45,WHITE)
        return f
    t=min(12.8,stop+(i-s4)/60)
    return side(grab("hospital",t),"고스트와이어 도쿄",("에스컬레이터로","올라갑니다") if i<s5 else ("저 위에서","무슨 일이","벌어질까요?"),HOSPITAL)


def ward(i,grab):
    s2,s3,s4,s5=(cue("08",k,t) for k,t in ((2,.24),(3,.34),(4,.6),(5,.81)))
    if i<s3:
        return side(grab("hospital",min(22.9,16.5+i/60)),"고스트와이어 도쿄",
                    ("바닥에 남은","옷가지와","빈 복도") if i<s2 else ("누가","여기에","있었을까요?"),HOSPITAL)
    if i<s4:
        f=Frame("보여 주지 않은 일이 궁금해지는 연출","고스트와이어 도쿄   ·   정지 화면")
        second=between(s3,s4,.4)
        pair(f,grab("hospital",16.9),grab("hospital",19.6),("바닥에 남은 옷가지","비어 있는 복도"),lit=(True,i>=second))
        f.text(960,849,HOSPITAL,31,M)
        return f
    t=22.4+(i-s4)/60
    lines=("저 방에","아끼는 사람이","있다면?") if i<s5 else ("무서워도","문 앞까지","가 봅니다")
    return side(grab("hospital",min(28.,t)),"고스트와이어 도쿄",lines,HOSPITAL,"실제 플레이   ·   1배속" if t<28 else "문 앞   ·   정지 화면")


def cover(f,grab,x,w,name,c,t,round_=8):
    f.d.rounded_rectangle((x-w,204,x+w,666),radius=round_,outline=c,width=6)
    pic(f,grab("room",t),x-w+25,309,2*w-50,281,(306,203,1526,1150-203))
    f.text(x,257,name,40,c)


def fan(i,grab):
    s2,s3,s4=(cue("09",k,t) for k,t in ((2,.22),(3,.49),(4,.72)))
    if i<s3:
        f=Frame("좋아하던 작품 속으로","다른 작품을 바탕으로 만드는 게임")
        cover(f,grab,420,206,"원작 만화",BLUE,57)
        f.text(420,750,"보기만 하던 작품",45,BLUE)
        traced(f,[(700,436),(1090,436)],eased((i-60)/50),Y,10,True)
        if i>=100:
            f.d.rectangle((1130,204,1830,666),outline=Y,width=6)
            pic(f,grab("room",3),1136,210,688,450,(200,0,1720,994))
            f.text(1480,750,"직접 들어가는 게임",45,Y)
        if i>=s2:
            f.text(895,360,"이용 권리",48,G)
            f.note("권리를 얻어 만드는 게임을 라이선스 게임이라고 부릅니다.")
        return f
    f=Frame("이 고양이가 만화 주인공이라면?","가상 설정")
    if i<s4:
        pic(f,grab("room",57+min(11.9,(i-s3)/60)),85,210,828,466)
        f.text(499,750,"방에서 자던 고양이",45,M)
        traced(f,[(950,436),(1180,436)],eased((i-s3-30)/40),Y,10,True)
        if i>=s3+66:
            cover(f,grab,1476,206,"삼색이의 하루",BLUE,57)
            f.text(1476,750,"인기 만화",49,BLUE)
        return f
    f.text(349,750,"만화책",49,BLUE)
    cover(f,grab,349,206,"삼색이의 하루",BLUE,57)
    if i>=s4:
        cover(f,grab,960,206,"오후의 낮잠",G,62,43)
        f.text(960,750,"수집 카드",49,G)
    third=between(s4,length("09"),.52)
    if i>=third:
        f.d.rectangle((1364,204,1776,666),outline=Y,width=6)
        pic(f,grab("room",3),1370,277,400,300,(300,0,1620,990))
        f.text(1570,750,"놀러 간 방",49,Y)
        f.note("팬은 어떤 순간을 직접 만나 보고 싶을까요?")
    return f


def place(i,grab):
    s2,s3,s4=(cue("10",k,t) for k,t in ((2,.26),(3,.5),(4,.72)))
    if i<s2:
        f=side(grab("room",i/60),"매일 같은 길",("창가를 지나","늘 눕는","방석까지"),"얌얌코딩 로파이 방   ·   만화의 설정은 가정","유니티   ·   1배속")
        points=[(682,346),(700,428),(748,494),(816,540)]
        traced(f,points,(i-40)/110,Y,9,True)
        ring(f,(766,514,912,590),Y,(i-150)/40)
        return f
    ask=i>=s4
    f=Frame("여기 오면 제일 먼저 뭘 해 보고 싶었어요?" if ask else "같은 방석, 다른 마음","팬에게 묻기" if ask else "가상 설정")
    pair(f,grab("room",3),grab("room",52+min(13.9,(i-s2)/60)),("처음 온 사람에게는 방 한 칸","팬에게는 익숙한 자리"),lit=(i>=s3,True))
    f.d.ellipse((534,512,628,560),outline=Y,width=6)
    f.note("이 답에서 게임에 넣을 행동을 찾습니다." if ask else "방석을 미리 펴 주는 기능   ·   가상 제안")
    return f


def waves(f,x,y,phase,c=Y,count=3):
    for k in range(count):
        r=70+46*((phase+k)%count)
        f.d.arc((x-r,y-r,x+r,y+r),-52,52,fill=c,width=6)


def fireplace(i,grab):
    on=cue("11",3,.42)
    by="얌얌코딩 유니티 방   ·   장작 소리   PagDev  /  CC0"
    if i<on:
        return side(grab("room",12+min(7.9,i/60)),"벽난로 소리",("꺼짐","불꽃은","움직입니다"),by,"소리 비교   ·   1배속")
    t=(i-on)/60
    last=i>=quiet("11")
    lines=("켜짐","장작 소리만","들어 보세요") if last else ("켜짐","타닥타닥","타는 소리")
    f=side(grab("room",12+t) if t<7.95 else grab("room",t-7.95),"벽난로 소리",lines,by,"소리 비교   ·   1배속")
    if t<7.95:
        waves(f,475,210,i/22)
    else:
        waves(f,452,350,i/22)
    return f


BEATS = (30,43,98,144,186,228)  # knock, knock, latch, three steps: frames from the start of the sound


def listen(i,grab):
    look=cue("12",2,.42)
    if i<look:
        f=Frame("소리가 채운 자리","얌얌코딩 유니티 방")
        pic(f,grab("room",16),84,214,945,532)
        f.text(1440,268,"눈으로 본 것",40,M)
        f.text(1440,336,"불꽃",54,Y)
        f.text(1440,454,"귀로 채운 것",40,M)
        f.text(1440,522,"타닥거리는 장작",50,G)
        if i>=round(.3*look):
            f.text(1440,640,"화면에 없는 것",40,M)
            f.text(1440,712,"?",62,WHITE)
        return f
    start=quiet("12")+6
    f=side(grab("room",69.1+min(7.8,(i-look)/60)),"소리만 듣기",
           ("잠깐","귀를 기울여","보세요") if i<start else ("무슨 소리가","들리나요?"),"얌얌코딩 유니티 방   ·   설명용 합성 효과음","창문 화면   ·   1배속")
    if i>=start:
        for k,at in enumerate(BEATS):
            n=i-start-at
            f.dot(1489+70*k,610,Y if n>=0 else GRID,17,n<0)
            if 0<=n<18:
                f.dot(1489+70*k,610,Y,18+n,True)
    return f


def hallway(i,grab):
    s2,s3,s4=(cue("13",k,t) for k,t in ((2,.23),(3,.52),(4,.7)))
    if i<s4:
        f=Frame("문 너머에서 난 소리","설명용 소리   ·   직접 합성")
        f.line(202,477,1710,477,GRID,12)
        marks=((282,2,"노크","두 번",Y,s2),(875,1,"걸쇠","문이 열리는 기척",BLUE,between(s2,s3,.34)),(1431,3,"발걸음","세 걸음",G,between(s2,s3,.64)))
        for start,count,s,t,c,at in marks:
            on=i>=at
            for k in range(count):
                f.dot(start+k*101,477,c if on else M,31,not on)
            x=start+50*(count-1)
            f.text(x,332,s if on else "?",53,c if on else M)
            if on:
                f.text(x,624,t,42,M)
        f.note("이 장면을 위해 우리가 만든 소리입니다." if i>=s3 else "순서대로 떠올려 보세요." if i>=s2 else "누가 온 것 같나요?")
        return f
    f=Frame("화면 밖에 생긴 복도","소리로 그린 상상   ·   우리 도식")
    n=i-s4
    f.d.rectangle((1130,226,1800,740),outline=G,width=7)
    pic(f,grab("room",73),1160,296,610,343)
    f.text(1465,262,"화면에 보이는 방",40,G)
    u=eased((n-20)/70)
    for y in (390,590):
        traced(f,[(1126,y),(130,y)],u,Y,7)
    if u>=1:
        f.text(560,330,"소리로 생긴 복도",48,Y)
    f.line(1130,402,1130,578,BG,12)
    f.line(1130,578,1130-round(120*eased((n-100)/40)),578-round(70*eased((n-100)/40)),BLUE,10)
    for k in range(3):
        if n>=130+26*k:
            x=330+260*k
            f.d.ellipse((x-34,452,x+34,480),fill=M)
            f.d.ellipse((x+36,500,x+104,528),fill=M)
    if n>=100:
        f.text(1010,650,"걸쇠",38,BLUE)
    if n>=130:
        f.text(560,650,"세 걸음",42,M)
    return f


def fish(i,grab):
    s2,s3,s4,s5=(cue("14",k,t) for k,t in ((2,.16),(3,.39),(4,.55),(5,.8)))
    by="모여봐요 동물의 숲   ·   LongplayArchive  /  SpectreBull"
    if i<s4:
        t=max(3.6,7.45-(s2+12)/60)+i/60
        lines=("낚싯줄 끝","물결을","보세요") if i<s2 else ("물결이 일면","당겨서","들어 보입니다") if i<s3 else ("낚시를","흉내 내는","즐거움")
        return side(grab("fish",min(15.9,t)),"동물의 숲",lines,by)
    f=Frame("여섯 번째, 직접 만드는 재미" if i>=s5 else "이 물고기와 어울리는 방은?","동물의 숲 정지 화면과 우리 그림")
    pair(f,grab("fish",13),None,("잡아 온 물고기","꾸며 보고 싶은 방"))
    n=i-s4
    x,y=1009,210
    f.line(x+24,y+392,x+804,y+392,M,6)
    if n>=30:
        f.d.rectangle((x+250,y+130,x+640,y+330),outline=BLUE,width=8)
        f.d.rectangle((x+258,y+170,x+632,y+322),fill="#17303a")
        f.line(x+270,y+330,x+270,y+390,M,8)
        f.line(x+620,y+330,x+620,y+390,M,8)
    if n>=60:
        q=n/46
        a,b=x+445+118*sin(q),y+250+12*sin(2.7*q)
        d=1 if cos(q)>=0 else -1
        f.d.ellipse((a-46,b-20,a+46,b+20),fill=G)
        f.d.polygon(((a-40*d,b),(a-76*d,b-22),(a-76*d,b+22)),fill=G)
        f.dot(a+26*d,b-5,BG,5)
    if n>=100:
        for k,h in ((0,150),(1,190),(2,130)):
            f.d.line(((x+120,y+390),(x+90+34*k,y+390-h)),fill="#5fa774",width=12)
        f.d.polygon(((x+84,y+350),(x+156,y+350),(x+146,y+390),(x+94,y+390)),fill="#a5673f")
    if n>=140:
        f.d.rectangle((x+690,y+70,x+780,y+180),outline=Y,width=6)
        f.line(x+735,y+70,x+735,y+180,Y,4)
        f.line(x+690,y+125,x+780,y+125,Y,4)
    f.text(960,849,by,31,M)
    return f


def couch(f,x,y,vertical=False,ghost=False):
    w,h=(94,219) if vertical else (219,94)
    if ghost:
        f.d.rounded_rectangle((x,y,x+w,y+h),radius=21,outline=GRID,width=5)
        return
    f.d.rounded_rectangle((x,y,x+w,y+h),radius=21,fill="#967447",outline=Y,width=5)
    if vertical:
        f.line(x+17,y+23,x+17,y+h-23,Y,9)
        f.line(x+22,y+h//2,x+w,y+h//2,Y,5)
    else:
        f.line(x+25,y+19,x+w-25,y+19,Y,9)
        f.line(x+w//2,y+21,x+w//2,y+h,Y,5)


def furnish(i,grab):
    f=Frame("어디에 소파를 놓을까요?","유니티 방과 가상 배치도")
    s2,s3,s4,s5=(cue("15",k,t) for k,t in ((2,.16),(3,.38),(4,.6),(5,.84)))
    pic(f,grab("room",3 if i<s3 else 17),80,214,914,514)
    f.d.rectangle((1092,226,1822,711),outline=GRID,width=8)
    f.line(1310,226,1613,226,BLUE,17)
    f.text(1461,289,"창가",44,BLUE)
    f.line(1092,418,1092,610,R,16)
    f.text(1205,382,"벽난로",37,R)
    window,fire=(1352,356),(1185,419)
    if s2<=i<s3:
        couch(f,window[0],window[1]+round(230*(1-eased((i-s2)/40))))
    elif s3<=i<s4:
        u=eased((i-s3)/50)
        couch(f,*window,ghost=True)
        if u<.5:
            couch(f,round(window[0]-167*u),round(window[1]+63*u))
        else:
            couch(f,round(window[0]-167*u),round(window[1]+63*u),True)
    elif i>=s4:
        spots=((window,False),(fire,True),((1560,560),False))
        k=(1 if i<between(s4,s5,.5) else 0) if i<s5 else (1+(i-s5)//34)%3
        for j,(spot,v) in enumerate(spots[:2 if i<s5 else 3]):
            if j!=k:
                couch(f,*spot,v,True)
        couch(f,*spots[k][0],spots[k][1])
    f.note("왼쪽은 실제 방, 오른쪽은 소파를 옮겨 본 구상입니다.")
    return f


def climber(f,x,n):
    """Two footholds, then the climb to the ledge they were built for."""
    f.d.rectangle((x+92,360,x+262,640),fill="#3b4f48")
    f.d.rectangle((x+92,360,x+262,376),fill="#5d766d")
    kit.chest(f,x+204,322,.4)
    steps=((x-116,552),(x-6,456))
    for k,(a,y) in enumerate(steps):
        u=eased((n-24-26*k)/14)
        if u>0:
            w=round(50*u)
            f.d.rounded_rectangle((a-w,y,a+w,y+22),radius=8,fill=G)
    path=[(x-214,640),*steps,(x+128,360)]
    hop=(n-74)/26
    if hop<0:
        return kit.person(f,*path[0],.42,"think")
    k=min(2,int(hop))
    u=min(1.,hop-k)
    (a,y),(c,z)=path[k],path[k+1]
    pose="cheer" if hop>=3 else kit.between("ready","fall",min(1.,2*u)) if u<.5 else kit.between("fall","ready",2*u-1)
    kit.person(f,a+(c-a)*u,y+(z-y)*u-130*u*(1-u),.42,pose)


def defender(f,x,n):
    """A fence goes up between the imp and the front door."""
    kit.house(f,x+176,640,.92)
    for k in range(4):
        u=eased((n-52-16*k)/16)
        if u>0:
            a,top=x-52+34*k,640-round(118*u)
            f.d.polygon(((a-11,640),(a-11,top+14),(a,top),(a+11,top+14),(a+11,640)),fill="#c79a5b")
    if n>=122:
        for y in (560,608):
            f.d.rectangle((x-66,y,x+66,y+11),fill="#a87c42")
    walk=eased(n/70)
    stop=x-250+118*walk
    kit.foe(f,stop+(9*abs(sin(n/9)) if n>=122 else 0),590,.6,R,n/5)


def crossing(f,x,n):
    """The ore is on the far bank, and the water in between is fast."""
    f.d.rectangle((x-92,652,x+92,690),fill="#2b6f8f")
    for k in range(6):
        a=(n*3+k*47)%184
        y=660+(k*13)%26
        f.line(x-92+a,y,min(x+92,x-92+a+30),y,"#a9dcf0",4)
    for c in (x+158,x+214,x+186):
        h=70 if c==x+186 else 46
        f.d.polygon(((c-20,640),(c-24,640-h*.55),(c,640-h),(c+24,640-h*.55),(c+20,640)),fill=BLUE)
        f.d.polygon(((c-24,640-h*.55),(c,640-h),(c-4,640)),fill="#d3ecfa")
    f.d.line((x-118,640,x-118,560),fill=M,width=8)
    f.d.polygon(((x-118,486),(x-166,566),(x-70,566)),fill=Y)
    f.text(x-118,541,"!",50,BG)
    if n<40:
        return kit.person(f,x-250+n*.6,640,.42,kit.gait(n/36))
    kit.person(f,x-226,640,.42,"think")
    if n>=56:
        kit.bubble(f,(x-262,300,x-24,436),(x-214,500),("건널까?",),44,WHITE,BLUE)


def danger(i):
    f=Frame("원하는 것을 만드는 데 조건을 더하면","가상 설계")
    starts=[cue("16",k,t) for k,t in ((2,.13),(3,.33),(4,.54))]
    last=cue("16",5,.77)
    if i<starts[0]:
        kit.house(f,590,560,1.7*kit.pop(i,0))
        f.text(590,660,"직접 만들기",62,G)
        f.text(960,440,"+",96,WHITE)
        u=kit.pop(i,34)
        if u>0:
            kit.panel(f,(1190,276,1470,560),edge=Y)
            for k in range(3):
                kit.tick(f,1246,346+72*k,20,Y,9,eased((i-44-10*k)/12))
                f.line(1292,346+72*k,1422,346+72*k,M,10)
            f.text(1330,660,"규칙",62,Y)
        return f
    for j,(s,t,c,draw) in enumerate((("높은 곳","먼저 발판 놓기",Y,climber),("다가오는 적","울타리 세우기",R,defender),
                                     ("개울 건너 재료","건널지 정하기",BLUE,crossing))):
        x=349+j*610
        n=i-starts[j]
        f.text(x,205,s,46,c if n>=0 else GRID)
        if j==2:
            f.d.rectangle((x-270,640,x-92,690),fill="#33463f")
            f.d.rectangle((x+92,640,x+270,690),fill="#33463f")
        else:
            f.d.rectangle((x-270,640,x+270,690),fill="#33463f")
        if n<0:
            continue
        draw(f,x,n)
        if n>=60:
            f.text(x,732,t,43,WHITE)
    if i>=last:
        u=eased((i-last)/24)
        for a,b,words,c in ((79,1229,"무엇을 만들지",G),(1299,1839,"어디까지 갈지",BLUE)):
            m=(a+b)/2
            f.line(m-(m-a)*u,778,m+(m-a)*u,778,c,8)
            f.text(m,832,words,48,c)
    return f


def beat(f,tick,rest_at_end):
    """The four circles and the twelve small dots, one per half second from the first beat."""
    hit=tick//30
    line=min(2,max(0,hit//4))
    over=tick>=345
    rest=rest_at_end and tick>=330
    f.text(950,246,("준비" if tick<0 else "세 번의 반복" if over else f"{line+1} / 3"),44,M)
    for k in range(4):
        x=360+400*k
        active=0<=hit<12 and k==hit%4 and not (rest_at_end and hit==11)
        silence=rest and k==3
        c=Y if active else R if silence else G
        r=101+round(17*(1-(tick%30)/30)) if active else 101
        f.dot(x,473,c,r,not active)
        f.text(x,473,"쉼" if silence else str(k+1),67,BG if active else c)
    for k in range(12):
        gone=k==11 and rest
        f.dot(402+97*k,693,R if gone else G if k<=hit else GRID,19,k>hit or gone)


def tap(i):
    f=Frame("일곱 번째, 리듬" if i<cue("17",2,.2) else "손가락으로 두드려 보세요","직접 만든 리듬   ·   분당 120박")
    beat(f,i-quiet("17")-6-15,False)
    f.note("소리에 맞춰 함께 짚어 보세요." if i>=quiet("17") else "네 박자가 세 번 나옵니다." if i>=cue("17",2,.2) else "박자를 따라가는 재미")
    return f


NOTES = ((300,620),(620,520),(940,420),(1260,320))


def waiting(i):
    s2,s3,s4=(cue("18",k,t) for k,t in ((2,.2),(3,.36),(4,.53)))
    if i>=s4:
        f=Frame("다시 한 번 네 박자","직접 만든 리듬   ·   분당 120박")
        beat(f,i-quiet("18")-6-15,True)
        f.note("다음에 올 소리를 떠올리며 들어 보세요." if i<quiet("18")+6+345 else "마지막 한 박에는 소리가 없었습니다.")
        return f
    f=Frame("네 소리를 지나 처음으로","방금 들은 순서   ·   우리 도식")
    for k,(x,y) in enumerate(NOTES):
        on=i>=14*k
        f.line(x-90,y+62,x+90,y+62,GRID,8)
        f.dot(x,y,(G,G,G,Y)[k] if on else GRID,46,not on)
        f.text(x,y,str(k+1),50,BG if on else GRID)
    f.text(1260,232,"높은 소리",40,Y)
    f.text(300,744,"낮은 소리",40,G)
    back=between(0,s2,.45)
    if i>=back:
        traced(f,[(1330,332),(1600,470),(1500,690),(960,752),(420,650)],(i-back)/70,Y,8,True)
    if s2<=i<s3:
        f.note("맞힌 횟수   —        점수   —")
    if i>=s3:
        r=60+round(10*sin(i/7))
        f.dot(300,620,Y,r,True)
        f.note("다음 소리가 날 자리는 어디일까요?")
    return f


def silence(i):
    s2,s3,s4=(cue("19",k,t) for k,t in ((2,.25),(3,.51),(4,.72)))
    f=Frame("비어 있던 마지막 박","직접 만든 리듬   ·   우리 도식")
    f.text(180,372,"소리",48,G)
    f.text(180,586,"내 손",48,Y)
    for k in range(12):
        x=362+128*k+(k//4)*14
        f.dot(x,372,R if k==11 else G,40,k==11)
        if i>=s2 and i>=s2+5*k:
            f.dot(x,586,Y,40,k==11)
        if k==11:
            f.text(x,372,"쉼",38,R)
            if i>=s2+60:
                f.text(x,586,"?",50,Y)
    if s3<=i<s4:
        f.d.rounded_rectangle((1734,308,1862,436),radius=20,outline=R,width=6)
        f.note("소리를 뺀 곳은 이 한 칸뿐입니다.")
    elif i>=s4:
        f.note("아는 곡일수록 다음 소리를 먼저 떠올리게 됩니다.")
    return f


def timing(i):
    f=Frame("같은 입력, 다른 판정","설명용 판정 예시   ·   초당 60프레임")
    s2,s3,s4,s5=(cue("20",k,t) for k,t in ((2,.13),(3,.33),(4,.55),(5,.71)))
    mark=945+5*55
    f.text(945,214,"기준 박",39,M)
    u=eased((i-s2-20)/90)
    if u>=1:
        f.text(mark+23,216,"5프레임 늦게",40,Y)
    wide=between(s3,s4,.5)
    for j,(label,w,c,at,start) in enumerate((("좁게  ±3",3,R,s3,s4),("넓게  ±7",7,G,wide,s5))):
        y=379+j*227
        f.text(93,y,label,52,c,"l")
        f.line(382,y,1503,y,GRID,8)
        f.d.rectangle((945-55*w,y-48,945+55*w,y+48),fill=GRID,outline=c,width=5)
        for k in range(-9,10):
            x=945+55*k
            f.line(x,y-11,x,y+11,M,4)
        f.line(945,y-68,945,y+68,WHITE,9)
        if i>=s2:
            f.dot(420+(mark-420)*u,y,Y,26)
        if i>=at:
            f.text(1661,y,"놓침" if j==0 else "성공",57,c)
        if i>=start and (j==1 or i<s5):
            f.d.rounded_rectangle((66,y-92,1814,y+92),radius=18,outline=c,width=6)
    if i>=s5:
        f.note("끊기지 않고 끝까지 흐름을 타는 재미")
    elif i>=s4:
        f.note("좁은 틈을 아슬아슬하게 맞히는 재미")
    else:
        f.note("같은 박자에 조금 늦게 눌렀다고 가정한 예시입니다.")
    return f


def sword(i,grab):
    s3,s4=cue("21",3,.41),cue("21",4,.7)
    by="Nintendo Switch Sports   ·   LongplayArchive  /  SpectreBull"
    if i<s3:
        return side(grab("sport",min(8.4,1.5+i/60)),"스위치 스포츠",("검술 연습","세로로","막는 상대"),by)
    if i<s4:
        return side(grab("sport",min(14.,8.7+(i-s3)/60)),"스위치 스포츠",("이번에는","가로로","막습니다"),by)
    f=Frame("상대의 행동이 내 선택을 바꿉니다","스위치 스포츠   ·   정지 화면")
    pair(f,grab("sport",3.4),grab("sport",10.3),("세로로 막으면 세로로","가로로 막으면 가로로"))
    for j in range(2):
        x=496+924*j
        f.d.rectangle((x-95,318,x+119,556),outline=(G,Y)[j],width=7)
    f.text(960,849,by,31,M)
    return f


def team(i):
    f=Frame("마지막 슛을 직접 찬다면?","가상 경기   ·   응원과 조작")
    s2,s3,s4=(cue("22",k,t) for k,t in ((2,.17),(3,.42),(4,.72)))
    mine=between(s3,s4,.45)
    f.d.rectangle((130,217,1170,755),fill="#173a30",outline=G,width=6)
    f.line(650,221,650,751,G,4)
    f.dot(650,486,G,96,True)
    f.d.rectangle((1007,358,1170,615),outline=G,width=5)
    f.d.rectangle((1165,393,1215,580),outline=WHITE,width=7)
    for x,y in ((283,430),(480,324),(440,618),(811,532)):
        f.dot(x,y,Y,22)
    for x,y in ((795,297),(660,661),(878,414),(1120,490)):
        f.dot(x,y,BLUE,22)
    for k in range(7):
        up=.5-.5*cos(i/14+k*1.9)
        kit.person(f,1332+64*k,762-round(12*up),.38,kit.between("stand","cheer",up),1 if k%2 else -1,Y)
    f.text(1524,800,"응원하는 팬",38,M)
    f.dot(1470,262,Y,18)
    f.text(1580,262,"우리 팀",42,Y)
    if i>=s2:
        f.text(1524,372,"1  :  1",76,WHITE)
        f.text(1524,480,"마지막 공격",46,M)
    ball=(854,522)
    goal,out=(1190,430),(1215,300)
    if mine<=i<s4:
        traced(f,[(880,515),goal],eased((i-mine)/50),Y,7,True)
        f.text(1524,576,"내 손으로 슛",52,G)
    if i>=s4:
        half=between(s4,length("22"),.42)
        first=i<half
        target=goal if first else out
        u=eased((i-(s4 if first else half))/38)
        ball=(round(854+(target[0]-854)*u),round(522+(target[1]-522)*u))
        f.line(854,522,*ball,GRID,5)
        if u>=1:
            f.text(1524,576,"들어갔다!" if first else "빗나갔다",60,G if first else R)
        f.note("응원하던 팀이라 어느 쪽이든 더 크게 남습니다.")
    f.dot(*ball,WHITE,14)
    return f


MARKS = (("꾸미고 싶은 자리",(480,396,695,546),Y),("불이 타는 소리",(372,258,545,452),R),("다시 볼 고양이",(766,514,912,590),G))


def again(i,grab):
    s2,s3,s4,s5=(cue("23",k,t) for k,t in ((2,.13),(3,.38),(4,.54),(5,.79)))
    cat=between(s2,s3,.6)
    if i<s3:
        if i<cat:
            return side(grab("room",12+min(7.9,i/60)),"같은 방의 재미",("내가 꾸밀","자리와","장작 소리") if i>=s2 else ("처음 본","그 방입니다"),ROOM,"실제 녹화   ·   1배속")
        return side(grab("room",55+(i-cat)/60),"같은 방의 재미",("다시","보고 싶은","고양이"),ROOM,"실제 녹화   ·   1배속")
    f=side(grab("room",min(11.9,(i-s3)/60)),"한 장면 속 이유들",(),ROOM,"실제 녹화   ·   1배속")
    drop=(i-s5)//72%3 if i>=s5 else -1
    for j,(name,box,c) in enumerate(MARKS):
        start=s3+30*j
        if i<start:
            continue
        gone=j==drop
        if not gone:
            ring(f,box,c,(i-start)/30)
        f.text(1664,330+j*110,name,42,GRID if gone else c)
        if gone:
            f.line(1470,330+j*110,1858,330+j*110,GRID,5)
    if i>=s5:
        f.text(1664,690,"하나를 지워 보면?",40,WHITE)
    return f


def recap(i,grab):
    f=Frame("점수를 잠깐 가려 보세요","한 번 더 정리")
    pic(f,grab("goose",2.5),88,202,543,305)
    pic(f,grab("room",56),683,202,543,305)
    for j in range(4):
        f.dot(1343+j*134,354,Y if (i//30)%4==j else G,48,True)
    for j,t in enumerate(("당기기","지켜보기","박자 맞추기")):
        f.text(354+610*j,588,t,45,M)
    if i>=cue("24",2,.24):
        f.text(960,721,"그래도 한 번 더 하고 싶은 행동은?",58,Y)
    else:
        f.text(960,721,"점수  1200",58,M)
        w=round(400*eased((i-24)/34))
        if w:
            f.d.rectangle((760,676,760+w,766),fill=GRID)
    f.text(960,842,"Untitled Goose Game   ·   LongplayArchive / Spazbo4      |      얌얌코딩 유니티 방",30,M)
    return f


SCENES = {"01":opening,"02":plot,"03":goose,"04":release,"05":story,"06":read,"07":hospital,"08":ward,"09":fan,"10":place,
          "11":fireplace,"12":listen,"13":hallway,"14":fish,"15":furnish,"16":danger,"17":tap,"18":waiting,"19":silence,
          "20":timing,"21":sword,"22":team,"23":again,"24":recap}
DRAWN = ("02","04","06","16","17","18","19","20","22")


def render(scene,u,grab):
    i=round(u*length(scene))
    return (SCENES[scene](i) if scene in DRAWN else SCENES[scene](i,grab)).im
