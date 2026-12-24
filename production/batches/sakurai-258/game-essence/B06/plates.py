"""GE06 · Tricks that players find inside the rules.

The ceiling run is shown at its own speed and the marks follow what was measured in the recording. The course
map in scene 02 is stitched from that same run. Everything else is our own drawing or our own Unity recording.
"""
from math import atan2, cos, pi, sin

from PIL import Image, ImageChops, ImageDraw, ImageEnhance

from kit import (BG, BLUE, CREAM, DEEP, G, GRID, M, PURPLE, R, WHITE, Y, Frame, between, blade, blob, bookmark, bow,
                 bricks, bubble, cave, chest, coin, cross, dashed, die, eased, factory, foe, frame_box, gait, gauge,
                 heart, house, mix, panel, person, pic, pointer, pop, potion, puff, ramp, ring, soldier, tick, traced,
                 tree, wisp)

REFERENCE_SECONDS = {f"{n:02}":v for n,v in enumerate((15,21,18,19,20,18,22,14,25,24,25,9),1)}
CUE_FRAMES = {}
GAME = "Super Mario Bros.   ·   Gameplay Project"
LIVE = "실제 플레이   ·   1배속"
ROOF = (384,0,1536,1080)
PX,PY,PW,PH = 60,20,916,859
K = PW/256
CACHE = {}

# ---- what was measured in the recording, on the console's own 256x240 grid -------------------------
# Mario every tenth of a second: from 93.0 s, and again from 113.3 s. In between he runs at (118, 17).
UP = ("77a177aa77c177c277c277c277c277c276a97698768b759474ad75c073c270c270c26fa96f986e8b6e82737f77807681766d785a7b517b58"
      "7a627a607a627a627a607a60794d793a7945795d79617962796279627962794d793a7946785d7662766276627554754075317426741f741e"
      "7427743e7357717271827171705d704f70456f486b5a6762605c5d47573a524d4b62476146624651463d47414759476243613c543640303f"
      "2b5626602367237c2582258125792563265529552d6233623a60446250625c486132632165146610681169116c127111761178117811")
DOWN = ("78117812771e78367b4e7c667c7e7c967cae7cc67dce7db87da77c9b7c9c7dab7cc07cc07ab87aa37a9c7ab07bc07ac27ac27ac27ac27ab4"
        "7ba07b9f7bb57ac07ac079c278c278c278c078c278c179b0789e78a278ba78c078c277c277c277c276b0769d76a174b674c274c274ad749b"
        "74aa73a4749e73a674bd74c274c274c274c274c274c274c274c174c075a97598778b7982797e78877895788f788a7788747f6d73")
START = 6231                      # frame in which he reaches the top and the picture starts to scroll evenly
SECOND = 1001/60000
COINS = [(256+16*k,137) for k in range(4)]+[(415,137)]+[(672+16*k,89) for k in range(6)]        # on the map
PIT = ((96.4,132,138),(97.3,128,138),(97.5,121,138),(98.,122,138),(98.25,115,138),(98.75,113,138),(98.95,112,138))
FOES = (((103.97,256,198),(104.2,215,198),(104.7,127,198),(105.4,0,198)),
        ((104.33,256,200),(105.75,0,200)),((104.54,256,200),(105.96,0,200)),
        ((105.5,256,72),(105.856,191,72),(106.206,128,85),(106.556,65,151),(106.72,36,200),(106.92,0,200)),
        ((105.9,256,136),(106.3,184,136),(106.406,165,139),(106.707,111,190),(106.78,98,200),(107.32,0,200)),
        ((106.03,256,136),(107.2,45,136),(107.357,17,167),(107.45,0,190)),
        ((108.33,256,200),(109.75,0,200)),((108.46,256,200),(109.88,0,200)),((108.59,256,200),(110.01,0,200)),
        ((108.8,256,150),(110.51,0,150)),((109.45,256,133),(111.16,0,133)),
        ((112.17,256,136),(112.7,181,136),(113.2,91,152),(113.35,65,160),(113.9,14,190)),
        ((112.17,240,140),(112.612,176,162),(112.963,114,168),(113.2,68,184),(113.35,42,184),(113.6,14,190)))
LAST_FOE = ((113.3,246,197),(113.9,199,198),(114.2,182,198),(114.5,165,198),(114.8,148,198),(115.6,145,198),
            (116.1,152,198),(116.6,144,198),(117.4,145,198),(118.2,152,198),(118.6,140,198),(118.95,128,198))
LIFT = ((113.3,172,175),(113.6,150,191),(113.9,139,208),(114.2,113,225))
# The same creatures where the stitched map shows them.
ON_MAP = ((258,198),(311,200),(343,200),(486,72),(547,136),(566,136),(911,200),(931,200),(951,200),(984,148),(1080,131),
          (1487,136),(1506,136))


def track(table,t):
    if not table[0][0]<=t<=table[-1][0]:
        return None
    for a,b in zip(table,table[1:]):
        if t<=b[0]:
            u=(t-a[0])/(b[0]-a[0])
            return mix(a[1],b[1],u),mix(a[2],b[2],u)


def mario(t):
    for base,text in ((93.,UP),(113.3,DOWN)):
        u=(t-base)*10
        last=len(text)//4-1
        if 0<=u<=last:
            k=min(last-1,int(u))
            a,b=[[int(text[q:q+2],16),int(text[q+2:q+4],16)] for q in (4*k,4*k+4)]
            return mix(a[0],b[0],u-k),mix(a[1],b[1],u-k)
    return 118.,17.


def on(x,y):
    """Console pixel to this frame."""
    return PX+x*K,PY+y*K


# ---- time -------------------------------------------------------------------------------------------

def length(s):
    return round(REFERENCE_SECONDS[s]*60)


def cue(s,k,t):
    loc=CUE_FRAMES.get(s,())
    return loc[k-1] if len(loc)>=k else round(t*length(s))


def spans(s):
    """Live footage of a scene: (media, first frame, end frame, source second at the first frame)."""
    c=lambda k,t:cue(s,k,t)
    rows=()
    if s=="01":
        # The run is shown a second time so that he is still running when the sentence says so.
        rows=[("roof",0,c(4,.59),103.75,113.3),("roof",c(4,.59),c(5,.72)+12,106.9,113.3)]
    elif s=="02":
        # The coin that stays behind is on screen while the third sentence talks about it.
        x=max(93.05,96.9-(c(3,.24)-c(2,.1))/60)
        rows=[("roof",c(2,.1),c(6,.72),x,104.55)]
    elif s=="09":
        rows=[("draw",c(4,.42),c(6,.8),2.2,12.8)]
    elif s=="10":
        rows=[("draw",round(.56*c(2,.2)),c(3,.4),14.,21.4)]
    elif s=="11":
        # He touches the moving platform as the sentence about it begins.
        rows=[("roof",0,c(5,.54),max(104.,113.9-c(3,.28)/60),121.3)]
    return [(m,a,min(b,a+round((end-x)*60)),x) for m,a,b,x,end in rows if b>a]


def at(s,i,k=0):
    m,a,b,x=spans(s)[k]
    return m,x+(max(a,min(b-1,i))-a)/60,a<=i<b


def audio_windows(s):
    n=length(s)
    return [(m,a/n,b/n,x,x+(b-a)/60) for m,a,b,x in spans(s) if m=="roof"]


# ---- pieces shared by the game scenes --------------------------------------------------------------

def stage(src,title,tag=LIVE):
    """The console picture at full height, with a column for words on its right."""
    f=Frame("","")
    f.d.rectangle((0,0,1920,1080),fill=BG)
    if src.size==(PW,PH):
        f.im.paste(src,(PX,PY))
    else:
        pic(f,src,PX,PY,PW,PH,ROOF)
    lines=title.split("|")
    for n,line in enumerate(lines):
        f.text(1436,84+n*74,line,56,Y)
    y=84+len(lines)*74
    f.text(1436,y,tag,32,M)
    f.line(1040,y+44,1834,y+44,GRID,3)
    f.text(1436,862,GAME,30,M)
    return f


def cut(grab,t,box):
    """Part of the recording given in console pixels."""
    x0,y0,x1,y1=(round(v*4.5) for v in box)
    return grab("roof",t).crop((384+x0,y0,384+x1,y1))


def foes_at(t):
    return [p for p in (track(q,t) for q in FOES) if p]


def coins_at(t):
    s=(t/SECOND-START)*2.5
    return [(x-s,y) for x,y in COINS if 4<x-s<252 and t>103.9]


def button(f,x,y,label,c,k=1.,on_=False,w=350,h=116):
    if k<=0:
        return
    w,h=w*k,h*k
    f.d.rounded_rectangle((x-w/2,y-h/2,x+w/2,y+h/2),radius=22,fill=c if on_ else DEEP,outline=c,width=6)
    f.text(x,y,label,max(26,round(54*k)),BG if on_ else c)


def trade(f,i,a,cost,b,gain,y=812):
    """What is given up now, and what it may bring."""
    for start,x,head,text,c in ((a,500,"감수",cost,R),(b,1420,"노림",gain,G)):
        u=ramp(i,start,16)
        if u<=0:
            continue
        v=y+26*(1-eased(u))
        f.d.rounded_rectangle((x-400,v-50,x+400,v+50),radius=24,fill=DEEP,outline=c,width=5)
        f.d.rounded_rectangle((x-400,v-50,x-250,v+50),radius=24,fill=c)
        f.text(x-325,v,head,42,BG)
        f.text(x+72,v,text,46,WHITE)
    traced(f,[(914,y),(1002,y)],ramp(i,b,20),Y,9,True)


# ---- 01 where is he ----------------------------------------------------------------------------------

def spot(i,grab):
    s="01"
    low,top,run,ask=[cue(s,k,t) for k,t in ((2,.16),(3,.4),(4,.59),(5,.72))]
    _,t,live=at(s,i,0 if i<run else 1)
    title="마리오가|어디 갔을까요?" if i<top else "천장 위를|달리는 마리오" if i<ask else "이 길,|막으시겠어요?"
    f=stage(grab("roof",t),title,LIVE if live else "정지 화면")
    x,y=on(*mario(t))
    if i<low:
        f.text(1436,520,"?",round(250+18*sin(i/11)),Y)
    elif i<top:
        n=top-low
        marks=((low+4,"적",R,foes_at(t),(178,188,202,212),104.905),
               (low+round(.3*n),"동전",Y,coins_at(t),(118,125,142,149),104.905))
        for k,(start,name,c,spots,box,when) in enumerate(marks):
            u=ramp(i,start,16)
            if u<=0:
                continue
            for p in spots:
                ring(f,*on(*p),46,c,u,7)
            pic(f,cut(grab,when,box),1150,296+k*178,150,150)
            frame_box(f,(1146,292+k*178,1304,450+k*178),c,5,12)
            f.text(1370,371+k*178,name,62,WHITE,"l")
            tick(f,1660,371+k*178,30,c,11,ramp(i,start+10,16))
        start=low+round(.62*n)
        if i>=start:
            dashed(f,(1146,650,1304,808),Y,5)
            f.text(1225,729,"?",round(96*pop(i,start)) or 30,Y)
            f.text(1370,729,"마리오",62,Y,"l")
    else:
        if i<run:
            # Everything but the top strip steps back.
            y1=PY+round(40*K)
            part=f.im.crop((PX,y1,PX+PW,PY+PH))
            f.im.paste(ImageEnhance.Brightness(part).enhance(1-.68*ramp(i,top,18)),(PX,y1))
        else:
            line=ramp(i,run,40)
            traced(f,[on(0,32),on(mix(0,112,line),32)],1,Y,9)
        ring(f,x,y,66,G,ramp(i,top+22,24),10)
        if i<ask:
            pic(f,cut(grab,t,(60,0,176,38)),1040,318,794,260)
            frame_box(f,(1036,314,1838,582),G,5,12)
            f.text(1436,640,"동전 개수 바로 옆",46,WHITE)
            if i>=run:
                f.text(1436,734,"천장이 곧 길이 됩니다",54,G)
        else:
            u=eased(ramp(i,ask+8,34))
            a,b=on(140,32)
            bricks(f,(a,b-32*K*u,a+92,b)) if u>.05 else None
            if u>.05:
                frame_box(f,(a-6,b-32*K*u-6,a+98,b+4),R,6,6)
            q=(i-ask-30)%96
            left=q<48
            button(f,1230,470,"막는다",R,pop(i,ask+10),left and i>ask+30)
            button(f,1640,470,"남긴다",G,pop(i,ask+22),not left and i>ask+30)
            if i>ask+30:
                go=eased(ramp(q%48,0,14))
                a=mix(1640,1230,go) if left else mix(1230,1640,go)
                pointer(f,a+66,505,1.)
            f.text(1436,650,"내가 만든 게임이라면?",50,WHITE)
    return f


# ---- 02 what it costs, what it gives ----------------------------------------------------------------

def reel(grab,a,b,n=34):
    """Pictures for a quick rewind, read forwards once and shown backwards."""
    key=(round(a,2),round(b,2))
    if key not in CACHE:
        CACHE[key]=[grab("roof",a+(b-a)*k/(n-1)).crop(ROOF).resize((PW,PH),Image.Resampling.BILINEAR) for k in range(n)]
    return CACHE[key]


ZOOM = 2.75
def course(grab):
    """The whole stretch under the ceiling run, joined from strips of the scrolling picture."""
    if "map" not in CACHE:
        wide=6345+1152
        big=Image.new("RGB",(wide,1080),BG)
        when=lambda k:(START+k+.3)*SECOND
        big.paste(grab("roof",when(0)).crop(ROOF),(0,0))
        for k in range(4,565,4):
            big.paste(grab("roof",when(k)).crop((1491,0,1536,1080)),(k*45//4+1107,0))
        big.paste(grab("roof",when(564)).crop((384+530,0,1536,1080)),(6345+530,0))
        ImageDraw.Draw(big).rectangle((0,0,wide,142),fill=BG)
        CACHE["map"]=big.resize((round(wide*ZOOM/4.5),round(1080*ZOOM/4.5)),Image.Resampling.LANCZOS)
    return CACHE["map"]


def skipped(i,grab,start,end,gain,name):
    """He runs along the top while the camera passes everything he does not have to meet."""
    f=Frame("위로 가면 만나지 않는 적" if i<name else "작은 손해로 더 크게 얻기  =  전략 (Strategy)","")
    u=ramp(i,start,end-start)
    view=course(grab)
    him=118+1410*u
    left=max(0.,min(view.width/ZOOM-1920/ZOOM,him-200))
    top=152
    tall=616
    f.im.paste(view.crop((round(left*ZOOM),0,round(left*ZOOM)+1920,tall)),(0,top))
    to=lambda x,y:((x-left)*ZOOM,top+y*ZOOM)
    traced(f,[to(max(left,58),31),to(him-9,31)],1,G,8)
    t=(START+u*560)*SECOND
    sprite=grab("roof",t).crop((384+505,0,384+591,144)).resize((round(19.1*ZOOM),round(32*ZOOM)),Image.Resampling.BILINEAR)
    x,y=to(him-6,0)
    if 0<x<1920-60:
        f.im.paste(sprite,(round(x),round(y)))
    passed=0
    for a,b in ON_MAP:
        gone=him>=a
        passed+=gone
        x,y=to(a,b)
        if -40<x<1960:
            ring(f,x,y,36,G if gone else R,1,7)
    f.text(1834,83,f"건너뛴 적  {passed}",56,G,"r")
    if i<gain[0]+4:
        f.text(960,820,"플레이 화면을 이어 붙인 지도",40,M)
    if i>=gain[0]:
        trade(f,i,gain[0]+4,"게임 시간 18",gain[1],f"적 {passed}마리를 지나침",826)
    return f


def climb(i,grab):
    s="02"
    here,coins,jump,cost,ask,name=[cue(s,k,t) for k,t in ((2,.1),(3,.24),(4,.38),(5,.5),(6,.72),(7,.9))]
    _,t,live=at(s,i)
    if i<here:
        back=reel(grab,t,108.2)
        f=stage(back[max(0,len(back)-1-int(len(back)*i/here))],"조금 전으로","되감기")
        for k in range(3):
            q=1340+k*110-14*((i//6)%3)
            f.d.polygon([(q,520),(q+92,450),(q+92,590)],fill=(M,WHITE,Y)[(k+i//6)%3])
        return f
    _,a,_,x0=spans(s)[0]
    over=max(cost+66,min(ask-60,here+round((104.5-x0)*60)))
    if i>=over:
        return skipped(i,grab,over+6,max(ask+90,name-20),(ask,ask+round(.45*(name-ask))),name)
    f=stage(grab("roof",t),"천장 위로|올라가는 대가" if i>=coins else "슈퍼|마리오브라더스",LIVE if live else "정지 화면")
    if i<coins:
        f.text(1436,430,"첫 번째 지하 코스",58,WHITE)
        frame_box(f,(*on(140,12),*on(190,33)),G,6,8)
        f.text(1436,530,"WORLD 1-2",50,G)
        return f
    # A tail of his last half second shows how often he goes up.
    if i>=jump:
        path=[on(*mario(t-.05*k)) for k in range(14,-1,-1) if t-.05*k>=x0]
        if len(path)>1:
            traced(f,path,1,Y,7)
    ring(f,*on(*mario(t)),62,G,1,8)
    p=track(PIT,t)
    if p:
        ring(f,*on(*p),42,Y,ramp(i,coins,18),8)
    if i<jump:
        coin(f,1190,500,66,(i-coins)/60)
        f.text(1500,470,"밑으로 가면",50,WHITE)
        f.text(1500,546,"동전을 더 줍는다",50,Y)
    elif i<cost:
        traced(f,bow((1180,640),(1420,360),120)[:13],ramp(i,jump,40),Y,12,True)
        f.text(1530,540,"그런데 자꾸",50,WHITE)
        f.text(1530,616,"위로 뛴다",56,Y)
    else:
        frame_box(f,(*on(194,12),*on(236,33)),R,6,8)
        f.text(1436,420,"벽돌을 부수는 동안 쓴",46,WHITE)
        f.text(1436,486,"게임 시간",46,WHITE)
        f.text(1240,610,"351",112,WHITE)
        traced(f,[(1366,612),(1480,612)],ramp(i,cost+10,20),R,10,True)
        if t>=103.4:
            f.text(1636,610,"333",112,R)
            f.text(1436,730,"그사이에 18이 줄었습니다",46,R)
    return f


# ---- 03 and 04 the same trade in other games -------------------------------------------------------

def burst(f,x,y,r,c=Y,n=9):
    if r>4:
        f.d.polygon([(x+(r if k%2 else .46*r)*cos(pi*k/n),y+(r if k%2 else .46*r)*sin(pi*k/n)) for k in range(2*n)],fill=c)


def flank(i,start,end):
    f=Frame("일인칭 슈팅: 멀리 돌아가서 옆을 노린다","위에서 본 그림")
    n=end-start
    u=(i-start)/n
    f.d.rectangle((86,176,1834,736),fill="#16211d",outline=M,width=6)
    done=ramp(i,start+round(.8*n),12)
    if done<1:
        f.d.polygon([(1372,612),(610,520),(610,704)],fill="#4a2f2a")
    bricks(f,(480,352,1090,476))
    f.d.rectangle((330,560,392,664),fill="#8e7243",outline="#5d4a2b",width=5)
    path=[(230,612),(230,262),(1400,262),(1400,330)]
    move=eased(ramp(i,start+round(.24*n),round(.5*n)))
    if u<.3:
        traced(f,[(420,612),(640,612)],ramp(i,start+6,24),R,9)
        if i>start+30:
            cross(f,676,612,26,R,11)
        f.text(980,612,"정면은 상대가 보고 있다",44,R)
    traced(f,path,1,GRID,5)
    here=traced(f,path,max(.002,move),Y,10)
    leg=[(b[0]-a[0],b[1]-a[1]) for a,b in zip(path,path[1:])]
    look=-pi/2 if here[0]<232 and here[1]>264 else 0. if here[0]<1398 else pi/2
    if move<=0:
        look=0.
    aim=ramp(i,start+round(.76*n),14)
    if aim>0:
        traced(f,[(1400,400),(1400,560)],aim,G,8)
    soldier(f,1400,612,1.05,pi,M if done>=1 else R)
    if 0<done:
        burst(f,1400,560,62*(1-abs(2*min(1,ramp(i,start+round(.8*n),30))-1)),Y)
    soldier(f,here[0],here[1],1.05,look,G)
    trade(f,i,start+round(.34*n),"돌아가는 시간",start+round(.74*n),"옆을 쏠 기회")
    return f


def brawl(i,start,end):
    f=Frame("격투: 작은 공격을 맞고 안으로 파고든다","옆에서 본 그림")
    n=end-start
    at_=lambda p:start+round(p*n)
    base=724
    f.line(86,base+8,1834,base+8,M,6)
    hurt=ramp(i,at_(.27),10)
    big=ramp(i,at_(.7),14)
    f.text(120,196,"나",44,G,"l")
    gauge(f,180,178,640,38,1-.1*hurt,G)
    f.text(1800,196,"상대",44,R,"r")
    f.d.rounded_rectangle((1060,178,1700,216),radius=19,fill=GRID)
    f.d.rounded_rectangle((1060+640*.46*big,178,1700,216),radius=19,fill=R)
    walk=ramp(i,start,round(.27*n))
    dash=eased(ramp(i,at_(.36),round(.24*n)))
    x=mix(430,640,walk)+mix(0,520,dash)
    if i<at_(.27):
        pose=gait((i-start)/34,22,4)
    elif i<at_(.36):
        pose=between("ready","back",ramp(i,at_(.27),8))
    elif i<at_(.6):
        pose=gait((i-start)/24,46,16)
    elif i<at_(.67):
        pose="ready"
    else:
        pose=between("ready","strike",ramp(i,at_(.67),7))
    other=1330+150*eased(big)
    foe_pose="point" if at_(.08)<=i<at_(.24) else between("ready","fall",big)
    person(f,other,base,1.42,foe_pose,-1,R,tilt=-24*big)
    person(f,x,base,1.42,pose,1,G)
    fly=(i-at_(.1))/max(1,at_(.27)-at_(.1))
    if 0<=fly<1:
        q=mix(1190,x+40,fly)
        f.dot(q,500,R,24)
        f.dot(q,500,Y,11)
        traced(f,[(q+34,500),(q+96,500)],1,R,8)
    if 0<hurt and i<at_(.27)+20:
        burst(f,x+30,500,58*(1-ramp(i,at_(.27),20)),R)
    if big>0 and i<at_(.7)+34:
        burst(f,other-70,440,150*(1-ramp(i,at_(.7),34)),Y,11)
    trade(f,i,at_(.27),"작은 피해",at_(.67),"큰 기술 한 방")
    return f


def errand(i,start,end):
    f=Frame("역할 수행: 먼 길을 돌아 회복약을 아낀다","옆에서 본 그림")
    n=end-start
    at_=lambda p:start+round(p*n)
    base=730
    for x,k in ((620,.92),(800,.74),(1010,1.),(1230,.8)):
        tree(f,x,base-8,k,"#1f4a3d","#4a382a")
    f.line(86,base,1834,base,M,6)
    house(f,300,base,1.45)
    cave(f,1650,base,1.2)
    go,back=eased(ramp(i,at_(.12),round(.4*n))),eased(ramp(i,at_(.68),round(.34*n)))
    x=mix(1450,470,go)+980*back
    heal=ramp(i,at_(.53),round(.12*n))
    moving=0<go<1 or 0<back<1
    person(f,x,base,.98,gait(i/32,30,5) if moving else "stand",-1 if go<1 or back<=0 and heal<=0 else 1,G)
    hp=mix(.2,1.,heal)
    gauge(f,x-80,base-306,160,24,hp,G if hp>.5 else R)
    if 0<heal<1:
        for k in range(3):
            q=(i/22+k/3)%1
            heart(f,x-70+k*70,base-330-70*q,11,G)
    f.text(690,258,"가방 속 회복약",44,WHITE)
    for k in range(3):
        potion(f,960+k*128,262,.86)
    frame_box(f,(886,164,1290,336),Y if i>=at_(.6) else GRID,5,20)
    trade(f,i,at_(.16),"마을까지 먼 길",at_(.6),"그대로 남은 회복약")
    return f


def genre(i,grab):
    s="03"
    gun,punch,town=[cue(s,k,t) for k,t in ((2,.21),(3,.47),(4,.73))]
    if i>=town:
        return errand(i,town,length(s))
    if i>=punch:
        return brawl(i,punch,town)
    if i>=gun:
        return flank(i,gun,punch)
    f=Frame("한 번 더 뛰던 자리에 다른 행동을 넣으면?",GAME)
    turn=round(.5*gun)
    f.arrow(880,440,1040,440,Y,14)
    when=108.95
    pic(f,grab("roof",when),1130,196,560,525,ROOF)
    for p in foes_at(when):
        ring(f,1130+p[0]*560/256,196+p[1]*560/256,26,R,1,5)
    ring(f,1130+118*560/256,196+17*560/256,40,G,1,7)
    if i<turn:
        pic(f,grab("roof",min(103.45,102.45+i/60)),230,196,560,525,ROOF)
        ring(f,230+mario(min(103.45,102.45+i/60))[0]*560/256,196+mario(min(103.45,102.45+i/60))[1]*560/256,40,Y,1,7)
        f.text(510,790,"한 번 더 뛰기",52,Y)
    else:
        u=pop(i,turn,16)
        dashed(f,(230,196,790,721),Y,6)
        f.text(510,458,"?",max(40,round(240*u)),Y)
        f.text(510,790,"다른 장르의 행동",52,Y)
    f.text(1410,790,"나중에 얻는 것",52,G)
    return f


def army(i,start,end):
    f=Frame("실시간 전략: 병력을 덜 뽑고 시설을 짓는다","같은 시간에 뽑은 수")
    n=end-start
    ticks=8.4*ramp(i,start+round(.06*n),round(.9*n))
    f.line(960,176,960,742,GRID,4)
    for side_,(x0,name,c) in enumerate(((86,"병력부터",M),(996,"시설부터",G))):
        f.text(x0+419,200,name,48,c)
        base=430
        if side_==0:
            factory(f,x0+190,base,1.02,M)
            made=int(ticks)
        else:
            factory(f,x0+190,base,1.02,G)
            grow=min(1.,ticks/3)
            factory(f,x0+470,base,1.02,G,max(.04,grow))
            if grow<1:
                f.text(x0+470,470,"짓는 중",38,Y)
            made=2*max(0,int(ticks)-3)
        f.text(x0+800,340,str(made),96,c if side_ else WHITE,"r")
        for k in range(made):
            col,row=k%5,k//5
            person(f,x0+150+col*140,616+row*124,.44,"stand",1,c if side_ else "#c5d2cc")
    trade(f,i,start+round(.3*n),"지금은 적은 병력",start+round(.76*n),"나중에 더 많이")
    return f


BLOCKS = ("#7fb7e0","#b79bea","#6cc9b8","#e8c56a","#e58a78")
def stack(i,start,end):
    f=Frame("낙하 퍼즐: 한 번에 지우려고 빈칸을 남긴다","원리 도식")
    n=end-start
    at_=lambda p:start+round(p*n)
    c,x0,y1=46,430,742
    f.d.rectangle((x0-8,y1-12*c-8,x0+10*c+8,y1+8),fill="#0f1a16",outline=M,width=6)
    rows=min(8,int(9*ramp(i,at_(.02),round(.4*n))))
    clear=i>=at_(.9)
    wave=ramp(i,at_(.81),round(.09*n))
    def cell(col,row,color):
        x,y=x0+col*c,y1-(row+1)*c
        f.d.rectangle((x+2,y+2,x+c-3,y+c-3),fill=color)
        f.d.line((x+5,y+5,x+c-6,y+5),fill=WHITE,width=2)
    for row in range(rows):
        if clear and row<4:
            continue
        for col in range(9):
            shade=BLOCKS[(col//2+row*2+(col*row)%3)%5]
            if 0<wave and row<4 and not clear:
                shade=WHITE if (i//4)%2 else shade
            cell(col,row-4 if clear else row,shade)
    fall=eased(ramp(i,at_(.6),round(.18*n)))
    if i>=at_(.6) and not clear:
        for k in range(4):
            cell(9,mix(8.,0.,fall)+k if fall<1 else k,WHITE if wave>0 and (i//4)%2 else CREAM)
    dash_y=y1-10*c
    for x in range(x0,x0+10*c,30):
        f.d.line((x,dash_y,x+17,dash_y),fill=R,width=6)
    f.text(x0-30,dash_y,"한계선",40,R,"r")
    if at_(.34)<=i<at_(.62):
        dashed(f,(x0+9*c-3,y1-rows*c,x0+10*c+3,y1),Y,5,20)
        traced(f,[(1180,y1-120),(x0+10*c+26,y1-120)],ramp(i,at_(.34),18),Y,10,True)
        f.text(1210,y1-120,"일부러 비워 둔 한 줄",50,Y,"l")
    if i>=at_(.3) and not clear:
        traced(f,[(1060,y1-30),(1060,mix(y1-60,dash_y+70,ramp(i,at_(.3),20)))],1,R,10,True)
        f.text(1090,dash_y+66,"점점 높아진다",50,R,"l")
    if i>=at_(.8):
        f.text(1210,y1-230,"네 줄이 한꺼번에",56,G,"l")
    trade(f,i,at_(.36),"한계까지 쌓인 줄",at_(.8),"한 번에 많이 지우기")
    return f


def wager(i,start,end):
    f=Frame("운이 따르는 게임: 한 번 더, 아니면 여기서 끝","갈림길")
    n=end-start
    at_=lambda p:start+round(p*n)
    for k,(x,y) in enumerate(((870,300),(960,300),(1050,300),(915,226),(1005,226))):
        coin(f,x,y,46,(i/70+k*.13)%1 if i<at_(.08) else 0)
    again,stop=at_(.16),at_(.56)
    first=i<stop
    traced(f,bow((1130,280),(1420,440),-14),ramp(i,again,20),R if first else GRID,11,True)
    if i>=again:
        n_=1+(i//5*7+i//11)%6 if i<stop else 5
        die(f,1420,560,1.5+(.08*sin(i/3) if i<stop else 0),n_)
        f.text(1420,700,"한 번 더 건다",56,R if first else M)
        f.text(1690,520,"더 많이?",46,WHITE if first else M)
        f.text(1690,600,"빈손?",46,WHITE if first else M)
    if i>=stop:
        traced(f,bow((790,280),(500,440),-14),ramp(i,stop,20),G,11,True)
        u=ramp(i,stop+10,26)
        chest(f,500,570,.98,1-ramp(i,stop+60,20))
        for k in range(5):
            q=ramp(i,stop+16+k*8,24)
            if 0<q<1:
                coin(f,mix(870,500,q),mix(270,520,q)-160*q*(1-q),34)
        f.text(500,700,"챙기고 끝낸다",56,G)
    f.text(960,812,"지금 가진 것  ↔  더 얻을지도 모르는 것",50,Y)
    return f


def overlap(i,start,end,grab):
    s="04"
    gain=cue(s,5,.87)
    f=Frame("규칙이 겹치는 자리에 생긴 빈틈","마리오의 천장 길")
    n=gain-start
    r=208
    spots=((420,396,"벽돌을","부술 수 있다",-62,-62),(748,396,"천장 위에도","설 수 있다",62,-62),(584,642,"적은 아래로","다닌다",0,92))
    masks=[]
    for k,(x,y,a,b,dx,dy) in enumerate(spots):
        begin=start+4+round(k*.17*n)
        u=ramp(i,begin,24)
        ring(f,x,y,r,(BLUE,PURPLE,Y)[k],u,8)
        if u>=.5:
            f.text(x+dx,y+dy-28,a,42,WHITE)
            f.text(x+dx,y+dy+28,b,42,WHITE)
        m=Image.new("L",(1920,1080),0)
        ImageDraw.Draw(m).ellipse((x-r+4,y-r+4,x+r-4,y+r-4),fill=255)
        masks.append(m)
    glow=ramp(i,gain,16)
    if glow>0:
        both=ImageChops.multiply(ImageChops.multiply(masks[0],masks[1]),masks[2]).point(lambda v:round(v*glow))
        f.im.paste(Image.new("RGB",(1920,1080),G),(0,0),both)
        traced(f,[(620,470),(1010,470)],ramp(i,gain+8,20),G,9,True)
    lose=ramp(i,start+round(.55*n),40)
    f.text(1090,214,"잃는 것",46,R,"l")
    gauge(f,1090,252,700,46,mix(.75,.08,eased(lose)),R)
    f.text(1090,352,"얻는 것",46,G,"l")
    gauge(f,1090,390,700,46,mix(.3,1.,eased(ramp(i,gain,30))),G)
    if i>=gain:
        pic(f,cut(grab,108.95,(40,0,232,96)),1090,486,700,350)
        frame_box(f,(1086,482,1794,840),G,6,10)
        ring(f,1090+78*700/192,486+17*700/192,64,G,1,8)
    return f


def more(i,grab):
    s="04"
    drop,luck,over=[cue(s,k,t) for k,t in ((2,.22),(3,.47),(4,.69))]
    if i<drop:
        return army(i,0,drop)
    if i<luck:
        return stack(i,drop,luck)
    if i<over:
        return wager(i,luck,over)
    return overlap(i,over,length(s),grab)


# ---- 05 the stairs beside the cliff ------------------------------------------------------------------

STEP = 46
def P(u,v,z=0.):
    """Along the stairs, across them towards us, and down."""
    return 268+112*u-60*v,336+72*v+z


def tread(u):
    return STEP*max(0.,min(7.,u)) if u>0 else 0.


def hill(f,i,ev,fence=0.,edge=0.):
    """The place: a stair running down to the right with a drop on our side, and a ledge next to its foot."""
    for x,k in ((720,1.5),(960,1.2),(1180,1.7),(1450,1.35),(1700,1.6)):
        tree(f,x,560+30*k,k,"#13241e","#1a2a22")
    rock,light="#26342e","#51635a"
    # the face under the near edge, darker as it goes down
    top=[P(-3,1)]
    for j in range(7):
        top+=[P(j,1,STEP*j),P(j,1,STEP*(j+1))]
    top+=[P(7,1,STEP*7),P(14,1,STEP*7)]
    f.d.polygon(top+[(P(14,1)[0],884),(P(-3,1)[0],884)],fill=rock)
    for n,y in enumerate(range(560,884,54)):
        shade="#%02x%02x%02x"%tuple(round(mix(a,b,(n+1)/6.6)) for a,b in zip((38,52,46),(9,18,15)))
        f.d.polygon([p for p in top if p[1]>=y]+[(P(14,1)[0],884),(P(-3,1)[0],884),(P(-3,1)[0],y)] if any(p[1]>=y for p in top)
                    else [(P(14,1)[0],y),(P(14,1)[0],884),(P(-3,1)[0],884),(P(-3,1)[0],y)],fill=shade)
    f.d.polygon([P(-3,0),P(0,0),P(0,1),P(-3,1)],fill=light)
    for j in range(7):
        z=STEP*(j+1)
        f.d.polygon([P(j,0,z-STEP),P(j,1,z-STEP),P(j,1,z),P(j,0,z)],fill="#33443c")
        f.d.polygon([P(j,0,z),P(j+1,0,z),P(j+1,1,z),P(j,1,z)],fill=light,outline="#6d8076")
    z=STEP*7
    f.d.polygon([P(7,0,z),P(14,0,z),P(14,1,z),P(7,1,z)],fill=light)
    f.d.polygon([P(6.3,2.1,z),P(8.8,2.1,z),(P(8.8,2.1)[0]-14,884),(P(6.3,2.1)[0]+20,884)],fill="#33443c")
    f.d.polygon([P(6.3,1,z),P(8.8,1,z),P(8.8,2.1,z),P(6.3,2.1,z)],fill="#5f7268",outline="#6d8076")
    near=[P(-1.6,1)]+[p for j in range(7) for p in (P(j,1,STEP*j),P(j,1,STEP*(j+1)))][:13]+[P(6.3,1,STEP*7)]
    if edge>0:
        traced(f,near,edge,R,9)
    if fence>0:
        for k in range(9):
            u=-1.2+k*.95
            if k/9<fence:
                x,y=P(u,1,tread(u))
                f.line(x,y,x,y-78,Y,9)
        pts=[(P(u,1,tread(u))[0],P(u,1,tread(u))[1]-68) for u in (-1.2,0,6.4)]
        traced(f,pts,fence,Y,9)


def chaser(f,i,start,falls,k=.72,u0=-1.7,stop=None):
    """A pursuer that heads straight for the waiting player and runs out of floor at the near edge."""
    if i<start:
        return 0.
    n=falls-start
    q=(i-start)/n
    if q<1 or stop is not None:
        u=mix(u0,3.35 if stop is None else stop,min(1.,q))
        v=.5+max(0.,u)*(1.15/7.3)
        x,y=P(u,v,tread(u))
        pose=gait(i/22,44,13) if stop is None or q<1 else "stand"
        person(f,x,y,k,pose,1,R,"sword")
        return 0.
    w=(i-falls)/38
    if w<1:
        x,y=P(3.35,1.06,tread(3.35))
        person(f,x+150*w,y+430*w*w,k,"fall",1,R,tilt=95*w)
        f.d.rectangle((0,884,1920,1080),fill=BG)
    return min(1.,w)


def ledge(i,_):
    s="05"
    come,wait,souls,win=[cue(s,k,t) for k,t in ((2,.2),(3,.38),(4,.63),(5,.79))]
    f=Frame("다크 소울   ·   검은 숲의 정원","상황을 단순하게 그린 도식")
    drop=come+round(.55*(wait-come))
    hill(f,i,None,0,ramp(i,drop,34) if i<win else 0)
    n3,n4=souls-wait,win-souls
    f1,f2=wait+round(.72*n3),souls+round(.3*n4)
    # the player: down the stairs, then round to the ledge beside their foot
    run=ramp(i,0,wait-6)
    aside=eased(ramp(i,wait-4,round(.26*n3)+4))
    u,v=mix(-.9,7.9,run),.5
    z=tread(u)
    if aside>0:
        u,v,z=mix(7.9,7.35,aside),mix(.5,1.62,aside),STEP*7
    px,py=P(u,v,z)
    pose=gait(i/22,42,12) if run<1 else gait(i/30,28,5) if aside<1 else "cheer" if i>=win+12 else "stand"
    if aside>=1:
        spot_=ramp(i,wait+round(.26*n3),20)
        f.d.ellipse((px-70*spot_,py-24*spot_,px+70*spot_,py+24*spot_),outline=G,width=7)
    # three of them wait at the top, two go straight for the player
    first=come+6
    if i>=first:
        for k,(go,falls) in enumerate(((f1-74,f1),(f2-74,f2),(10**9,None))):
            home=-.35-.5*k
            enter=ramp(i,first+k*12,34)
            if falls is None or i<go:
                x,y=P(mix(-3.2,home,eased(enter)),.5)
                person(f,x,y,.72,gait(i/22+k*.3,40 if enter<1 else 14,10 if enter<1 else 4),1,R,"sword")
    if wait+round(.3*n3)<=i<f1:
        traced(f,[P(-.3,.5,-60),(px-30,py-90)],ramp(i,wait+round(.3*n3),26),R,6,True)
    for go,falls in ((f1-74,f1),(f2-74,f2)):
        if i>=go:
            chaser(f,i,go,falls,u0=-.35 if falls==f1 else -.85)
    person(f,px,py,.72,pose,1 if run<1 else -1,G)
    got=0
    for falls in (f1,f2):
        q=ramp(i,falls+40,36)
        if 0<q<1:
            x,y=mix(P(4,1.1,200)[0],px,q),mix(800,py-120,q)-120*q*(1-q)
            wisp(f,x,y,.8)
        got+=q>=1
    f.d.rectangle((0,884,1920,1080),fill=BG)
    if i>=drop:
        f.text(330,800,"절벽",60,R)
    if i>=souls:
        panel(f,(1300,186,1834,430))
        f.text(1340,246,"얻은 소울",46,WHITE,"l")
        for k in range(got):
            wisp(f,1640+k*84,250,.86)
        f.text(1340,360,"휘두른 칼",46,WHITE,"l")
        blade(f,1650,366,.34,1.0)
        f.text(1770,360,"0번",50,G)
    if i>=win:
        k=pop(i,win+6)
        if k>0:
            panel(f,(1210,640,1834,800),DEEP,G)
            f.text(1522,690,"내가 찾은 자리",46,WHITE)
            f.text(1522,754,"= 한 번의 승리",50,G)
    return f


# ---- 06 fix it, or look at the next fight ------------------------------------------------------------

def monitor(f,x,y,w,i,fence):
    """The fall again, on the developer's screen."""
    g=Frame("","")
    g.d.rectangle((0,0,1920,1080),fill=BG)
    hill(g,i,None,fence,0)
    px,py=P(7.35,1.62,STEP*7)
    person(g,px,py,.86,"stand",-1,G)
    q=i%132
    if fence<=0:
        chaser(g,q,0,84,.86,-1.6)
    else:
        chaser(g,min(q,70),0,70,.86,-1.6,2.2)
    h=round(w*.5)
    f.d.rounded_rectangle((x-18,y-18,x+w+18,y+h+18),radius=18,fill="#2b3a34")
    pic(f,g.im,x,y,w,h,(0,130,1500,880))
    f.d.polygon([(x+w/2-70,y+h+18),(x+w/2+70,y+h+18),(x+w/2+110,y+h+78),(x+w/2-110,y+h+78)],fill="#2b3a34")


def arena(f,box,mode,i,c=G,scale=1.):
    """A fight seen from above: moving about, or standing in the corner again."""
    x0,y0,x1,y1=box
    f.d.rounded_rectangle(box,radius=16,fill="#16211d",outline=c,width=6)
    w,h=x1-x0,y1-y0
    if mode=="roam":
        at_=lambda t:(x0+w*(.5+.31*sin(t/31)),y0+h*(.5+.27*sin(t/19+.8)))
        path=[at_(i-k*3) for k in range(26,-1,-1)]
        traced(f,path,1,Y,round(6*scale))
        me=path[-1]
        a,b=path[-3],path[-1]
        look=atan2(b[1]-a[1],b[0]-a[0])
        others=[(x0+w*(.5+.36*cos(i/60+k*2.1)),y0+h*(.5+.34*sin(i/52+k*2.1))) for k in range(3)]
    else:
        me=(x0+w*.13,y1-h*.17)
        look=-.5
        dashed(f,(x0+w*.03,y1-h*.36,x0+w*.25,y1-h*.04),Y,max(3,round(5*scale)),max(12,round(20*scale)))
        others=[(x0+w*(.36+.2*k+.02*sin(i/14+k)),y1-h*(.3+.17*k)) for k in range(3)]
    for a,b in others:
        foe(f,a,b,.36*scale,R,0)
    soldier(f,me[0],me[1],.8*scale,look,G)


def patch(i,_):
    s="06"
    skip,look,again,once=[cue(s,k,t) for k,t in ((2,.27),(3,.43),(4,.57),(5,.74))]
    if i<skip:
        f=Frame("적이 떨어지는 장면을 발견했다면","개발 중")
        fence=ramp(i,round(.62*skip),40)
        monitor(f,110,206,1060,i,fence)
        person(f,1420,836,1.5,"think",-1,G)
        lines=["떨어지지 않게","막아야 하나?"] if fence>0 else ["적이 그냥","떨어지네?"]
        bubble(f,(1330,176,1834,346),(1462,424),lines,46,Y if fence>0 else WHITE)
        return f
    if i<again:
        f=Frame("공들여 만든 전투를 건너뛴다" if i<look else "고치기 전에 한 가지만 더","전투 순서")
        for k in range(3):
            x=130+k*580
            c=GRID if k==0 and i>=skip+30 else M
            panel(f,(x,330,x+500,690),"#16211d",Y if k==1 and i>=look else c,6)
            f.text(x+250,386,f"전투 {k+1}",50,M if k==0 and i>=skip+30 else WHITE)
            for j in range(3):
                foe(f,x+120+j*130,560,.62,(GRID if k==0 and i>=skip+30 else R),(i/9+j)%2 if k else 0)
        u=ramp(i,skip+10,34)
        traced(f,bow((120,300),(730,300),60),u,Y,11,True)
        if u>=1:
            f.text(425,200,"통째로 건너뜀",48,Y)
        if i>=look:
            q=eased(ramp(i,look+4,30))
            x,y=mix(1700,1000,q),mix(780,574,q)
            traced(f,[(x+106,y+106),(x+176,y+176)],1,CREAM,26)
            ring(f,x,y,150,CREAM,1,16)
            f.text(960,812,"그다음 전투에서는 어떻게 하나?",52,Y)
        return f
    if i<once:
        f=Frame("다음 전투에서도 구석에만 서 있나?","전투 2   ·   위에서 본 그림")
        arena(f,(110,210,900,690),"roam",i-again,G,1.35)
        f.text(505,760,"새 방법으로 싸운다",52,G)
        if i>=again+round(.3*(once-again)):
            arena(f,(1020,210,1810,690),"corner",i-again,R,1.35)
            f.text(1415,760,"또 구석에만 선다",52,R)
        return f
    f=Frame("한 번은 묘수, 매번이면 숙제","위에서 본 그림")
    arena(f,(110,250,760,650),"corner",i-once,G,1.1)
    f.text(435,206,"한 번",50,G)
    f.text(435,722,"내가 발견한 묘수",56,G)
    late=once+round(.46*(length(s)-once))
    for k in range(4):
        if i>=late+k*9:
            x,y=1000+(k%2)*420,250+(k//2)*212
            arena(f,(x,y,x+392,y+188),"corner",i-once+k*17,R,.62)
    if i>=late:
        f.text(1402,206,"매번",50,R)
        f.text(1402,722,"해야만 하는 숙제",56,R)
    return f


# ---- 07 the metal creature -----------------------------------------------------------------------------

def field(title,tag="우리가 그린 예시"):
    f=Frame(title,tag)
    f.d.ellipse((760,600,1700,790),fill="#1a2a24")
    f.d.ellipse((200,680,820,806),fill="#1a2a24")
    return f


def metal(i,_):
    s="07"
    prize,flee,turns,plead,after=[cue(s,k,t) for k,t in ((2,.13),(3,.34),(4,.47),(5,.66),(6,.84))]
    if i<prize:
        f=field("드래곤 퀘스트에서 메탈 슬라임을 만나면")
        k=pop(i,10,18)
        if k>0:
            blob(f,1230,716,2.9*k,.35*sin(i/7)*(1-ramp(i,30,40)))
        person(f,520,760,1.72,"ready",1,G,"sword")
        if i>34:
            for q in range(4):
                a=q*pi/2+i/50
                f.dot(1230+300*cos(a),560+150*sin(a),WHITE,5+4*abs(sin(i/9+q)))
        return f
    if i<flee:
        f=Frame("잡기만 하면 여러 번 싸울 수고를 던다","경험치 비교   ·   예시")
        n=flee-prize
        one=prize+round(.12*n)
        many=prize+round(.55*n)
        # the sentence names the one big reward first, then the fights it replaces
        u=ramp(i,one+14,26)
        blob(f,250,392,1.35,0)
        if u>0:
            tick(f,250,340,46,G,14,u)
        f.text(430,268,"이 전투 한 번",50,WHITE,"l")
        gauge(f,430,316,1360,72,eased(u),G)
        for k in range(8):
            x=236+k*204
            done=i>=many+k*8
            foe(f,x,560,.62,GRID if done else R,0)
            if done:
                tick(f,x,556,26,G,9)
        got=min(8,max(0,(i-many)//8+1)) if i>=many else 0
        f.text(430,690,"보통 전투 여러 번",50,WHITE,"l")
        gauge(f,430,738,1360,72,got/8,Y)
        return f
    if i<turns:
        f=field("그런데 도망을 잘 간다")
        n=turns-flee
        go=ramp(i,flee+round(.4*n),round(.34*n))
        x=1230+900*go*go
        for k in range(4):
            q=go-.1*k
            if 0<q<1:
                puff(f,1230+900*(max(0,q-.08))**2-60,700,.8*(1-q*.6),GRID if k>1 else M)
        if x<2050:
            blob(f,x,716-50*abs(sin(go*16)),2.9,.4*sin(i/4) if go<=0 else -.2)
        if go<=0:
            f.text(1230,430,"!",round(130*pop(i,flee+round(.2*n))) or 30,R)
        if go>=1:
            dashed(f,(1050,500,1410,740),R,6)
            f.text(1230,620,"도망",70,R)
        person(f,520,760,1.72,"point" if go>0 else "ready",1,G,None if go>0 else "sword")
        return f
    if i<plead:
        f=Frame("한 턴 한 턴이 아까워진다","전투가 이어지는 동안")
        n=plead-turns
        fast=ramp(i,turns+4,round(.4*n))
        f.text(130,240,"평소 전투",50,M,"l")
        for k in range(8):
            x=470+k*170
            lit=fast*8>k
            f.d.rounded_rectangle((x-66,200,x+66,280),radius=16,fill=GRID if lit else DEEP,outline=GRID,width=4)
            f.text(x,240,str(k+1),42,WHITE if lit else M)
        if 0<fast<1:
            x=470+fast*7*170
            f.d.polygon([(x+80,204),(x+128,240),(x+80,276)],fill=M)
        begin=turns+round(.44*n)
        f.text(130,560,"지금",58,Y,"l")
        for k in range(4):
            x=500+k*370
            u=pop(i,begin+k*round(.13*n),14)
            if u<=0 or k==3 and u<=0:
                continue
            last=k==3
            if last:
                dashed(f,(x-150,400,x+150,710),R,6)
                f.text(x,560,"?",150,R)
            else:
                panel(f,(x-150,400,x+150,710),DEEP,Y,7)
                blob(f,x,628,1.4,.25*sin(i/6+k))
            f.text(x,758,f"{k+1}턴",50,R if last else Y)
            if not last and i<begin+k*round(.13*n)+30:
                ring(f,x,555,150+2*(i-begin-k*round(.13*n)),Y,1,4)
        return f
    if i<after:
        f=field("다음 행동을 고르기 전에")
        n=after-plead
        blob(f,1290,716,2.7,.22*sin(i/3))
        person(f,760,776,1.55,"think",1,G)
        panel(f,(100,236,560,640),DEEP,WHITE,6)
        pick=(i-plead)//34%3
        for k,name in enumerate(("공격","힘 모으기","도구")):
            f.text(220,320+k*116,name,54,Y if k==pick else WHITE,"l")
        f.d.polygon([(150,298+pick*116),(192,320+pick*116),(150,342+pick*116)],fill=Y)
        if i>=plead+round(.42*n):
            bubble(f,(640,176,1240,318),(826,380),["제발 한 번만 더 있어라!"],46,Y,Y)
        return f
    f=Frame("긴 싸움 대신 짧고 강한 긴장","긴장이 이어지는 시간   ·   예시")
    n=length(s)-after
    base=742
    f.line(150,base,1790,base,M,6)
    f.line(150,base,150,210,M,6)
    f.text(1790,790,"시간",42,M,"r")
    f.text(180,214,"긴장",42,M,"l")
    fade=ramp(i,after+round(.32*n),30)
    pts=[(150+k*14,base-96-22*sin(k/5)-12*sin(k/2.3)) for k in range(94)]
    if fade<1:
        f.d.polygon([(150,base-4)]+pts+[(pts[-1][0],base-4)],fill="#22332c")
    traced(f,pts,1,M if fade<1 else GRID,7)
    f.text(1010,560,"여러 번의 긴 싸움",50,M)
    if fade>0:
        traced(f,[(806,562),(1214,562)],fade,R,8)
    u=ramp(i,after+round(.46*n),40)
    if u>0:
        peak=[(180+k*7,base-430*max(0.,sin(pi*min(1.,k/56)))**1.6*(1+.05*sin(k))) for k in range(57)]
        k=max(2,round(len(peak)*u))
        f.d.polygon([(180,base-4)]+peak[:k]+[(peak[k-1][0],base-4)],fill="#6b5a2c")
        traced(f,peak[:k],1,Y,10)
        if u>=.6:
            f.text(620,330,"짧고 강한 긴장",60,Y,"l")
            blob(f,1180,350,1.05,.2*sin(i/5))
    return f


# ---- 08 load, open again --------------------------------------------------------------------------------

def reload(i,_):
    s="08"
    got,need,back,ask=[cue(s,k,t) for k,t in ((2,.27),(3,.45),(4,.6),(5,.83))]
    f=Frame("저장한 게임을 다시 불러오면","원리 도식")
    base=742
    f.line(86,base,1834,base,M,6)
    f.line(240,base,240,470,GRID,5)
    bookmark(f,240,520,1.05,G)
    f.text(240,408,"저장",50,G)
    n=ask-back
    rewind=ramp(i,back+8,round(.36*n))
    again=eased(ramp(i,back+round(.52*n),round(.44*n)))
    walk=eased(ramp(i,20,got-26))
    cx=1330
    x=mix(400,1090,walk)
    if rewind>0:
        x=mix(1090,400,eased(rewind))+690*again
    opened=ramp(i,got-10,20)*(1-ramp(i,back+8,20))+.34*ramp(i,ask-6,20)
    chest(f,cx,650,1.12,opened)
    rise=eased(ramp(i,got+4,26))
    if 0<rise and rewind<=0:
        potion(f,cx,mix(630,430,rise),1.15)
    moving=0<walk<1 and i<got or 0<again<1
    pose=gait(i/30,30,5) if moving else gait(-i/18,30,-4) if 0<rewind<1 else "think" if i>=need and i<back or i>=ask else "stand"
    person(f,x,base,1.22,pose,1,G)
    if need<=i<back+8:
        bubble(f,(620,200,1010,390),(1060,452),[""],46,WHITE,M)
        coin(f,735,295,58,(i-need)/80)
        f.text(890,295,"필요!",50,Y)
    if rewind>0 and i<ask:
        traced(f,[(b,a) for b,a in bow((1190,350),(330,350),84)],rewind,Y,11,True)
        f.text(760,206,"열기 직전으로",50,Y)
    if i>=ask:
        f.text(cx,430,"?",round(190+16*sin(i/8)),Y)
        f.text(780,250,"이번에는 다른 게 나올까?",54,Y)
    return f


# ---- 09 and 10 two draws from Unity ----------------------------------------------------------------------

ROWS = ((213,530,799,650),(998,530,1584,650))
AX,AW,AH = 470,1348,276
TOPS = (196,540)
def slot(k):
    return AX+(60+93.3*k)*AW/586


def table(grab,t,title,tag,seeds,known=True,rows=(0,1)):
    f=Frame(title,tag)
    im=grab("draw",t)
    for r in rows:
        y=TOPS[r]
        pic(f,im,AX,y,AW,AH,ROWS[r])
        f.d.rectangle((AX-4,y-4,AX+AW+4,y+AH+4),outline=(BLUE,Y)[r],width=5)
        f.text(270,y+92,"생성기 "+"AB"[r],54,(BLUE,Y)[r])
        if known:
            f.text(270,y+176,f"시작 상태 {seeds[r]}",42,WHITE)
    for k in range(6):
        f.text(slot(k),506,str(k+1),40,M)
    return f


def marks(f,r,k,c,u=1.,count=1):
    if u<=0:
        return
    w=93.3*AW/586
    x=slot(k)-w/2+8
    frame_box(f,(x,TOPS[r]+16,x+w*count-16,TOPS[r]+AH-16),c,8,18)


THINGS = ((11.5,(233,540,313,640),"물약",PURPLE),(11.5,(326,540,406,640),"보석",R),(11.5,(606,540,686,640),"동전",Y))
def same(i,grab):
    s="09"
    what,name,run,see,keep=[cue(s,k,t) for k,t in ((2,.1),(3,.25),(4,.42),(5,.62),(6,.8))]
    if i<what:
        f=table(grab,2.4,"뽑기 두 개를 나란히","직접 만든 Unity 시연",(123,123),False)
        return f
    if i<run:
        n=name-what
        f=Frame("무엇이 나올 수 있나" if i<name else "난수 생성기   (Random Number Generator, RNG)",
                "직접 만든 Unity 시연" if i<name else "숫자가 보상이 되는 과정")
        if i<name:
            for k,(t,box,word,c) in enumerate(THINGS):
                u=pop(i,what+round((.02,.36,.68)[k]*n),14)
                if u<=0:
                    continue
                x=400+k*560
                pic(f,grab("draw",t),x-184,236,368,460,box)
                frame_box(f,(x-190,230,x+190,702),c,7,18)
                f.text(x,776,word,64,c)
            return f
        m=run-name
        panel(f,(150,300,640,640),DEEP,BLUE,7)
        f.text(395,380,"난수 생성기",58,BLUE)
        for k in range(4):
            a=k*pi/2+(i-name)/16
            f.dot(395+92*cos(a),524+56*sin(a),BLUE,9)
        f.text(395,524,"상태",46,WHITE)
        for k in range(3):
            u=ramp(i,name+round((.24+.2*k)*m),18)
            if u<=0:
                continue
            y=300+k*170
            t,box,word,c=THINGS[k]
            traced(f,[(660,470),(860,y+20)],u,M,7,True)
            if u>=1:
                f.text(960,y+20,str(k),92,WHITE)
                traced(f,[(1040,y+20),(1200,y+20)],1,c,8,True)
                pic(f,grab("draw",t),1250,y-52,115,144,box)
                f.text(1420,y+20,word,56,c,"l")
        return f
    _,t,live=at(s,i)
    if i<keep:
        f=table(grab,t,"같은 상태에서 출발한 두 생성기","직접 만든 Unity 시연   ·   1배속" if live else "직접 만든 Unity 시연",(123,123))
        n=see-run
        if i<see:
            for r in (0,1):
                frame_box(f,(110,TOPS[r]+140,430,TOPS[r]+214),G,6,14)
        else:
            n=keep-see
            for k,(p,first,count,c) in enumerate(((.16,0,1,G),(.36,1,2,G),(.66,4,1,G))):
                u=ramp(i,see+round(p*n),10)
                for r in (0,1):
                    marks(f,r,first,c,u,count)
        return f
    f=Frame("저장할 때 난수 상태까지 함께 보관하면","직접 만든 Unity 시연을 다시 정리")
    n=length(s)-keep
    bookmark(f,250,400,1.7,G)
    f.text(250,560,"저장",56,G)
    panel(f,(420,276,850,420),DEEP,WHITE,5)
    f.text(635,348,"내 위치",52,WHITE)
    panel(f,(420,450,850,594),DEEP,G,7)
    f.text(635,522,"난수 상태 123",50,G)
    im=grab("draw",12.7)
    for k in range(2):
        u=ramp(i,keep+round((.3+.32*k)*n),20)
        y=246+k*280
        if u<=0:
            continue
        traced(f,[(870,522),(984,y+92)],u,Y,9,True)
        if u>=1:
            w=round(800*ramp(i,keep+round((.3+.32*k)*n)+20,40))
            if w>4:
                part=im.crop(ROWS[0]).resize((800,164),Image.Resampling.BILINEAR).crop((0,0,w,164))
                f.im.paste(part,(1010,y+20))
            f.d.rectangle((1006,y+16,1814,y+188),outline=G,width=5)
            f.text(1410,y+222,"처음" if k==0 else "불러온 뒤에도 같은 순서",42,WHITE if k==0 else G)
    return f


def fresh(i,grab):
    s="10"
    first,retry,fun,broken,offer=[cue(s,k,t) for k,t in ((2,.2),(3,.4),(4,.57),(5,.72),(6,.86))]
    if i<retry:
        a=spans(s)[0][1]
        _,t,live=at(s,i)
        if i<a:
            f=table(grab,2.4,"아래쪽의 시작 상태만 바꾸면","직접 만든 Unity 시연",(123,124 if i>=round(.3*a) else 123))
            frame_box(f,(110,TOPS[1]+140,430,TOPS[1]+214),R,7,14) if i>=round(.2*a) else None
            return f
        f=table(grab,t,"첫 칸부터 다른 보상" if i>=first else "아래쪽의 시작 상태만 바꾸면",
                "직접 만든 Unity 시연   ·   1배속" if live else "직접 만든 Unity 시연",(123,124))
        frame_box(f,(110,TOPS[1]+140,430,TOPS[1]+214),R,7,14)
        n=retry-first
        marks(f,0,0,PURPLE,ramp(i,first+round(.1*n),10))
        marks(f,1,0,Y,ramp(i,first+round(.45*n),10))
        return f
    if i<broken:
        f=Frame("원하는 게 나올 때까지 다시","원리 도식" if i<fun else "한 번 더, 하는 마음")
        n=fun-retry
        tries=((THINGS[0],R),(THINGS[1],R),(THINGS[2],G))
        for k,((t,box,word,c),mark) in enumerate(tries):
            start=retry-8+round(.31*k*n)
            u=pop(i,start,14)
            if u<=0:
                continue
            x=370+k*590
            chest(f,x,650,.92,ramp(i,start+6,14))
            pic(f,grab("draw",t),x-72,360,144,180,box)
            frame_box(f,(x-78,354,x+78,546),c,6,12)
            if i>=start+20:
                (tick if mark==G else cross)(f,x+150,440,34,mark)
            f.text(x,274,("첫","두","세")[k]+" 번째",50,WHITE)
            if k<2:
                traced(f,bow((x+130,250),(x+460,250),26),ramp(i,start+round(.17*n),16),Y,9,True)
                if i>=start+round(.17*n):
                    f.text(x+295,192,"불러오기",42,Y)
        if i>=fun:
            q=.5+.5*sin((i-fun)/9)
            ring(f,1550,453,122+10*q,Y,1,8)
            for k in range(6):
                f.dot(1550+146*cos(k*pi/3+(i-fun)/40),453+146*sin(k*pi/3+(i-fun)/40),Y,7)
            f.text(960,812,"\u201c한 번만 더!\u201d 하는 마음도 재미가 된다",54,Y)
        return f
    if i<offer:
        f=Frame("상자마다 불러오느라 끊기는 모험","원리 도식")
        n=offer-broken
        u=ramp(i,broken,n)*4.2
        base=620
        f.line(86,base,1834,base,M,6)
        k=min(3,int(u))
        q=u-k
        for j in range(4):
            chest(f,470+j*400,base-46,.5,1. if j<k or j==k and q>.4 else 0.)
        x=mix(150,470,min(1.,u/.4)) if k==0 else mix(70+k*400,470+k*400,min(1.,q/.4))
        halted=q>.4
        person(f,x-70,base,.86,"think" if halted else gait(i/18,40,10),1,M if halted else G)
        if halted:
            for j in range(8):
                a=j*pi/4
                f.dot(x-60+44*cos(a),base-292+44*sin(a),R if (i//4)%8==j else GRID,9)
            f.text(x-60,base-384,"불러오는 중",46,R)
        f.text(150,716,"모험",44,G,"l")
        for j in range(4):
            a=300+j*380
            go=ramp(int(1000*u),round(1000*j),400) if u>j else 0.
            stop=ramp(int(1000*u),round(1000*(j+.4)),600) if u>j+.4 else 0.
            if go>0:
                f.d.rectangle((a,690,a+150*go,742),fill=G)
            if stop>0:
                f.d.rectangle((a+150,690,a+150+230*stop,742),fill=R)
        f.text(960,812,"초록은 모험, 빨강은 기다린 시간",46,WHITE)
        return f
    f=Frame("그 자리에서 딱 한 번 더","비교해 볼 제안")
    n=length(s)-offer
    press=offer+round(.42*n)
    chest(f,560,520,1.5,1. if i<press or i>=press+26 else 0.)
    t,box,word,c=THINGS[0] if i<press+26 else THINGS[2]
    if i<press or i>=press+26:
        pic(f,grab("draw",t),500,186,120,150,box)
        frame_box(f,(494,180,626,342),c,6,10)
    button(f,560,752,"한 번 더   남은 기회 "+("1" if i<press else "0"),Y,1.,i<press+16 and i>=press-2,620,110)
    if i>=press-24:
        pointer(f,mix(960,846,eased(ramp(i,press-24,22))),mix(860,774,eased(ramp(i,press-24,22))),1.,(i-press)/16 if press<=i<press+20 else 0)
    if i>=offer+round(.6*n):
        for r,(name,cells) in enumerate((("불러오기 반복",(G,R,G,R,G,R,G,R)),("상자에서 한 번 더",(G,G,Y,G,G,G,Y,G)))):
            y=300+r*230
            f.text(1080,y,name,48,(R,G)[r],"l")
            for k,c_ in enumerate(cells):
                f.d.rectangle((1080+k*92,y+50,1080+k*92+88,y+110),fill=c_)
        f.text(1450,752,"어느 쪽이 더 재미있을까?",48,WHITE)
    return f


# ---- 11 where the route ends, and what is left to do ---------------------------------------------------

def finish(i,grab):
    s="11"
    below,land,keep,breath,alone,fair=[cue(s,k,t) for k,t in ((2,.09),(3,.28),(4,.47),(5,.56),(6,.74),(7,.88))]
    _,t,live=at(s,i)
    if i<breath:
        f=stage(grab("roof",t),"천장 길의 끝" if i<land else "내려온 다음" if i<keep else "이 길,|남겨 두겠습니다",LIVE if live else "정지 화면")
        ring(f,*on(*mario(t)),62,G,1,8)
        n=land-below
        if below<=i<land:
            for p in foes_at(t):
                ring(f,*on(*p),42,R,1,6)
            f.text(1436,380,"아래에 있는 적을",52,WHITE)
            f.text(1436,456,"모두 지나친다",56,G)
            if t>113.:
                f.text(1436,640,"천장이 끊긴다",56,Y)
        elif land<=i<keep:
            p=track(LIFT,t)
            if p:
                x,y=on(*p)
                frame_box(f,(x-92,y-22,x+92,y+22),Y,7,8)
            q=track(LAST_FOE,t)
            f.text(1436,380,"움직이는 발판에 착지",54,Y)
            if q and i>=land+round(.42*(keep-land)):
                ring(f,*on(*q),48,R,1,8)
                f.text(1436,520,"바로 앞에 적",54,R)
                f.text(1436,640,"다시 손을 써야 한다",50,WHITE)
        elif i>=keep:
            button(f,1230,480,"막는다",M,1.,False)
            button(f,1640,480,"남긴다",G,1.,i>=keep+22)
            if i>=keep:
                u=eased(ramp(i,keep,20))
                pointer(f,mix(1436,1706,u),mix(700,515,u),1.,(i-keep-22)/16 if keep+22<=i<keep+42 else 0)
        return f
    if i<alone:
        f=Frame("한숨 돌리고, 다시 집중한다",GAME)
        n=alone-breath
        for k,(when,box,word,c) in enumerate(((108.95,None,"내가 찾은 길에서 여유",G),(114.35,None,"다시 손에 힘이 들어가는 순간",R))):
            start=breath+round((0,.42)[k]*n)
            if i<start:
                continue
            x=170+k*860
            pic(f,grab("roof",when),x,180,560,525,ROOF)
            frame_box(f,(x-5,175,x+565,710),c,7,10)
            a,b=mario(when)
            ring(f,x+a*560/256,180+b*560/256,42,c,1,7)
            if k:
                q=track(LAST_FOE,when)
                ring(f,x+q[0]*560/256,180+q[1]*560/256,32,R,1,6)
            f.text(x+280,772,word,48,c)
        if i>=breath+round(.42*n):
            f.arrow(766,440,1000,440,Y,13)
        return f
    f=Frame("혼자 즐길 때와 승부를 가릴 때","")
    o=round(455*(1-eased(ramp(i,fair-14,24))))
    panel(f,(110+o,186,900+o,752),"#101b17",G,6)
    f.text(505+o,250,"혼자 즐길 때",52,G)
    pic(f,cut(grab,108.95,(40,0,232,104)),180+o,310,650,352)
    ring(f,180+o+78*650/192,310+17*650/192,54,G,1,7)
    f.text(505+o,712,"규칙 안에서 찾은 여유",48,WHITE)
    if i>=fair+8:
        n=length(s)-fair
        panel(f,(1020,186,1810,752),"#101b17",Y,6)
        f.text(1415,250,"승부를 가릴 때",52,Y)
        tilt=8*sin((i-fair)/16)*(1-ramp(i,fair+round(.4*n),50))
        f.line(1415,372,1415,640,M,9)
        f.line(1330,640,1500,640,M,9)
        a,b=(1190,372+tilt*3),(1640,372-tilt*3)
        traced(f,[a,b],1,CREAM,10)
        for (x,y),c in ((a,G),(b,R)):
            f.line(x,y,x-70,y+230,GRID,4)
            f.line(x,y,x+70,y+230,GRID,4)
            f.d.pieslice((x-86,y+190,x+86,y+270),0,180,fill=M)
            person(f,x,y+226,.66,"stand",1 if c==G else -1,c)
        f.text(1415,712,"두 사람 모두에게 공정한가?",48,WHITE)
    return f


def recap(i,grab):
    s="12"
    think=cue(s,2,.52)
    f=Frame("그 묘수 뒤에 다음 선택이 남아 있나?",GAME)
    n=think
    for k,(when,word,c) in enumerate(((108.95,"묘수를 찾았다",G),(114.35,"다시 고민할 순간이 온다",Y))):
        start=(0,round(.62*n))[k]
        x=110+k*640
        if i<start:
            dashed(f,(x,196,x+512,676),Y,6)
            f.text(x+256,436,"다음 선택은?",58,Y)
            continue
        pic(f,grab("roof",when),x,196,512,480,ROOF)
        frame_box(f,(x-5,191,x+517,681),c,7,10)
        a,b=mario(when)
        ring(f,x+a*2,196+b*2,40,c,1,7)
        if k:
            q=track(LAST_FOE,when)
            ring(f,x+q[0]*2,196+q[1]*2,30,R,1,6)
        f.text(x+256,748,word,46,c)
    f.arrow(640,436,732,436,Y,12)
    if i>=think:
        f.arrow(1280,436,1372,436,Y,12)
        u=pop(i,think+8,16)
        if u>0:
            panel(f,(1400,266,1810,606),DEEP,G,8)
            tick(f,1605,392,64*u,G,20)
            f.text(1605,530,"남겨 둘 만한 빈틈",46,WHITE)
    return f


SCENES = {"01":spot,"02":climb,"03":genre,"04":more,"05":ledge,"06":patch,"07":metal,"08":reload,"09":same,"10":fresh,
          "11":finish,"12":recap}


def render(scene,progress,grab):
    i=max(0,min(length(scene)-1,round(progress*length(scene))))
    return SCENES[scene](i,grab).im
