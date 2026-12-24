"""GE05 · A gate that asks for difficulty.

Recordings always run at their own speed. spans() is the one table for both picture and sound, so a cut
moves with the sentence that starts it. Dials, the cauldron, doors and hearts are our own drawings.
"""
from math import cos, pi, sin

from kit import (BG, BLUE, CREAM, DEEP, G, GRID, M, R, WHITE, Y, Frame, blade, bow, dashed, dial, dimmed, eased,
                 envelope, foe, frame_box, heart, key, lock, mix, pic, pointer, pop, portal, pot, ramp, ring,
                 shield, side, traced)

REFERENCE_SECONDS = {f"{n:02}":v for n,v in enumerate(
    (19,24,21,23,25,23,22,23,25,17,22,24,23,19,23,17,20,12),1)}
CUE_FRAMES = {}
ICARUS = "Kid Icarus: Uprising   ·   SpectreBull / LongplayArchive"
SMASH = "Super Smash Bros. Ultimate   ·   SpectreBull / LongplayArchive"
UPPER = (0,0,1080,648)
LOWER = (100,648,980,1296)
# Centre and radius of the numbered disc on the upper screen, matched every quarter second.
DISC = ((73.5,620,252,75),(73.75,617,245,86),(74.,586,250,96),(74.25,581,245,96),(75.,576,245,98),(75.25,566,241,100),
        (75.5,540,240,107),(75.75,530,240,107),(76.25,530,240,107),(76.5,485,240,107),(77.25,480,240,107),(77.5,505,240,107),
        (77.75,550,240,107),(78.,585,240,107),(78.75,595,240,107),(79.25,600,240,107),(79.5,610,240,107),(80.,620,240,107),
        (80.25,625,240,107),(80.5,610,240,107),(80.75,585,240,107),(81.,570,240,107))


def length(s):
    return round(REFERENCE_SECONDS[s]*60)


def cue(s,k,t):
    loc=CUE_FRAMES.get(s,())
    return loc[k-1] if len(loc)>=k else round(t*length(s))


def spans(s):
    """Live footage of a scene: (media, first frame, end frame, source second at the first frame)."""
    c=lambda k,t:cue(s,k,t)
    last=length(s)
    table={
        "01":[("pit",0,c(4,.5),71.,80.4)],
        "02":[("pit",c(4,.4),c(6,.62),26.,33.4)],
        "04":[("pit",0,c(6,.56),36.,49.4),("pit",c(6,.56),c(7,.71),44.6,49.4)],
        "05":[("pit",0,c(5,.45),71.3,80.9)],
        "08":[("pit",0,c(4,.42),82.,93.9)],
        "09":[("pit",0,c(6,.55),55.,68.9),("pit",c(7,.7),c(8,.85),50.,54.9)],
        "13":[("hero",c(3,.23),c(5,.5),43.2,52.),("hero",c(5,.5),c(6,.66),29.45,33.),
              ("hero",c(8,.88),last,38.2,41.9)],
        "14":[("hero",0,c(2,.13),72.6,79.9),("hero",c(3,.26),c(5,.63),81.6,85.05)],
        "15":[("hero",0,c(2,.11),566.4,571.),("hero",c(2,.11),c(3,.3),451.15,454.2),("hero",c(3,.3),c(4,.37),574.6,577.4),
              ("hero",c(4,.37),c(5,.47),577.5,578.15),("hero",c(5,.47),c(6,.58),578.15,578.7),("hero",c(6,.58),c(7,.72),578.7,580.3),
              ("hero",c(8,.82),last,580.65,586.4)],
        "17":[("pit",0,length(s),74.6,80.4)],
    }
    return [(m,a,min(b,a+round((end-x)*60)),x) for m,a,b,x,end in table.get(s,()) if b>a]


def at(s,i,k):
    """Source second of the k-th span at frame i, held on its last frame once the span is over."""
    m,a,b,x=spans(s)[k]
    return m,x+(max(a,min(b-1,i))-a)/60,i<b


def audio_windows(scene):
    n=length(scene)
    if scene=="17":
        return []
    return [(m,a/n,b/n,x,x+(b-a)/60) for m,a,b,x in spans(scene)]


def disc(t):
    t=max(DISC[0][0],min(DISC[-1][0],t))
    for p,q in zip(DISC,DISC[1:]):
        if t<=q[0]:
            u=(t-p[0])/(q[0]-p[0])
            return tuple(mix(a,b,u) for a,b in zip(p[1:],q[1:]))
    return DISC[-1][1:]


def uprising(grab,t,title,live=True):
    """Upper screen at its recorded size; the column from x=1200 is free."""
    f=Frame(title,"실제 플레이   ·   1배속" if live else "정지 화면")
    pic(f,grab("pit",t),86,178,1080,648,UPPER)
    f.text(626,857,ICARUS,30,M)
    return f


def lower(f,img,x,y,w):
    pic(f,img,x,y,w,round(w*648/880),LOWER)


def spill(f,x,y,k,i,start,count=6,c=R):
    """Hearts jump over the right edge of the rim one after another."""
    for j in range(count):
        u=(i-start-j*9)/54
        if u<=0:
            continue
        u=min(1.,u)
        a=(x+120*k,y-6*k)
        b=(x+(246+62*(j%3))*k,y+(150+62*(j//3)+18*(j%2))*k)
        heart(f,mix(a[0],b[0],u),mix(a[1],b[1],u)-4*90*k*u*(1-u),round(12*k),c)


def pour(f,a,b,i,start,count=5,step=10,span=34,r=15):
    """Hearts fly from a to b."""
    for j in range(count):
        u=(i-start-j*step)/span
        if 0<=u<1:
            x,y=mix(a[0],b[0],u),mix(a[1],b[1],u)-4*70*u*(1-u)
            heart(f,x,y,r)


# ---- scenes -------------------------------------------------------------------------------------

def arrive(i,grab):
    s="01"
    num,keys,path,hard,why=[cue(s,k,t) for k,t in ((2,.16),(3,.31),(4,.5),(5,.6),(6,.83))]
    if i<path:
        _,t,live=at(s,i,0)
        f=uprising(grab,t,"이 문을 열려면 뭐가 필요할까?",live)
        if i>=num and t>=73.5:
            x,y,r=disc(t)
            ring(f,86+x,178+y,r+16,G,(i-num)/26,10)
        if i<keys:
            pic(f,grab("pit",t),1292,196,450,540)
            f.text(1517,785,"위아래 두 화면으로",40,M)
            f.text(1517,840,"하는 게임입니다",40,M)
        else:
            for j in range(5):
                key(f,1500,244+j*98,1.1*pop(i,keys+j*11))
            if i>=keys+66:
                f.text(1517,790,"열쇠 다섯 개?",56,Y)
        return f
    f=Frame("출발하기 전에 할 일이 있습니다","원리 도식")
    up=ramp(i,hard+18,80)
    dial(f,470,530,228,mix(2,5,up),Y if up<1 else G,mark=(5,"5",G))
    f.text(470,708,"출발하기 전에 고른 난이도",45,WHITE)
    if i>=hard+60:
        traced(f,[(800,430),(1160,430)],ramp(i,hard+60,40),G,11,True)
    portal(f,1420,450,.95,.32*ramp(i,hard+104,40))
    f.text(1420,708,"지상전에서 만난 문",45,WHITE)
    if i>=why:
        q=58+8*sin((i-why)/9)
        f.dot(980,430,BG,52)
        ring(f,980,430,52,Y,ramp(i,why,20),6)
        f.text(980,430,"?",round(q),Y)
        f.text(960,806,"난이도와 문이 무슨 상관일까?",50,Y)
    return f


def button(f,x,y,label,k,on=False,w=390,h=128):
    if k<=0:
        return
    w,h=w*k,h*k
    f.d.rounded_rectangle((x-w/2,y-h/2,x+w/2,y+h/2),radius=22,fill=G if on else DEEP,outline=G if on else M,width=5)
    f.text(x,y,label,max(24,round(56*k)),BG if on else WHITE)


def choices(i,grab):
    s="02"
    press,unknown,name,title,each,pick,kettle=[cue(s,k,t) for k,t in ((2,.18),(3,.28),(4,.41),(5,.49),(6,.62),(7,.71),(8,.84))]
    if i<name:
        f=Frame("무엇을 누르시겠어요?","난이도 선택   ·   예시")
        go=ramp(i,press-26,26)
        on=i>=press+4
        for j,(x,label) in enumerate(((470,"쉬움"),(960,"보통"),(1450,"어려움"))):
            button(f,x,322,label,pop(i,8+j*30),on and j==1)
        if i>=press-26:
            pointer(f,mix(1360,1072,go),mix(620,346,go),1.1,(i-press-4)/16 if press+4<=i<press+24 else 0)
        if i>=unknown:
            f.text(960,498,"앞으로 만날 장면은 얼마나 어려울까?",45,M)
            for j in range(5):
                k=pop(i,unknown+10+j*13)
                if k>0:
                    x=430+j*265
                    dashed(f,(x-92,570,x+92,770),M,4)
                    f.text(x,670,"?",max(30,round(96*k)),Y)
        return f
    if i<each:
        _,t,live=at(s,i,0)
        f=uprising(grab,t,"난이도를 매번 새로 고르는 게임",live)
        f.text(1517,270,"닌텐도 3DS",50,G)
        if i>=title:
            f.text(1517,392,"신 광신화",60,WHITE)
            f.text(1517,476,"파르테나의 거울",60,WHITE)
            f.line(1290,556,1744,556,GRID)
            f.text(1517,626,"新・光神話 パルテナの鏡",38,M)
            f.text(1517,700,"Kid Icarus: Uprising",46,BLUE)
        return f
    if i<kettle:
        f=Frame("장마다 새로 고르는 난이도","원리 도식")
        goals=(2.,3.4,1.2,4.6)
        for j,v in enumerate(goals):
            x=330+j*420
            k=pop(i,each+6+j*16)
            if k<=0:
                continue
            moving=ramp(i,pick+j*30,34)
            frame_box(f,(x-180,216,x+180,742),G if pick+j*30<=i<pick+j*30+40 else GRID,5,20)
            f.text(x,280,f"{j+1}장",54,WHITE)
            dial(f,x,560,132,mix(2,v,moving),Y if v>2 else G if v<2 else WHITE,shown=False)
            f.text(x,672,"어디까지?",40,M if i<pick+j*30 else Y)
        return f
    f=Frame("한 장을 시작할 때 만나는 것","우리가 그린 그림")
    pot(f,560,392,1.35,.7,i)
    for j in range(5):
        u=((i-kettle)/96+j*.2)%1
        heart(f,430+66*j,mix(196,372,u),15)
    k=pop(i,kettle+20)
    if k>0:
        f.text(1330,400,"악마의 솥",max(40,round(108*k)),Y)
    if i>=kettle+46:
        f.text(1330,530,"The Fiend’s Cauldron",56,G)
        f.text(1330,640,"하트를 넣어 난이도를 바꿉니다",46,WHITE)
    return f


def money(i,grab):
    s="03"
    two,base,have,buy,save,put=[cue(s,k,t) for k,t in ((2,.18),(3,.33),(4,.43),(5,.56),(6,.72),(7,.8))]
    if i<two:
        f=Frame("문을 만나기 전으로","시간 되감기   ·   정지 화면")
        u=ramp(i,20,max(40,two-50))
        x=mix(1564,356,u)
        for j,(stamp,label) in enumerate(((24.,"지상전 시작"),(42.,"첫 전투"),(77.,"숫자 문"))):
            cx=356+j*604
            pic(f,grab("pit",stamp),cx-240,204,480,576)
            near=abs(x-cx)<200
            frame_box(f,(cx-244,200,cx+244,784),Y if near else GRID,8 if near else 4,8)
            f.text(cx,826,label,40,Y if near else M)
        for k in range(3):
            a=x-k*26
            f.d.polygon([(a+20,176),(a+20,152),(a-4,164)],fill=Y)
        return f
    if i<buy:
        f=Frame("출발할 때 정해진 숫자","아래 화면   ·   중간 기록 정지")
        lower(f,grab("pit",24.),86,186,880)
        if i<have:
            box=(436,468,752,546)
            f.d.rectangle((box[0],box[1],box[0]+(box[2]-box[0])*ramp(i,two+34,26),box[3]),outline=Y,width=7)
            if i>=base-10:
                dial(f,1420,470,250,2.,Y)
                f.text(1420,690,"기본 난이도",58,WHITE)
        else:
            box=(286,712,766,786)
            f.d.rectangle((box[0],box[1],box[0]+(box[2]-box[0])*ramp(i,have+10,26),box[3]),outline=R,width=7)
            heart(f,1420,360,54*pop(i,have+20))
            if i>=have+28:
                f.text(1420,600,"모은 하트",52,WHITE)
                f.text(1420,712,"279",96,R)
        f.text(526,858,ICARUS,30,M)
        return f
    f=Frame("하트는 어디에 쓸까?","원리 도식   ·   우리가 그린 그림")
    n=9 if i>=save else 4
    kept=0
    for j in range(n):
        start=buy-30 if j<4 else save+(j-4)*11
        k=pop(i,start)
        gone=j>=4 and i>=put+20+(8-j)*9
        if k>0 and not gone:
            heart(f,250+102*(j%3),320+118*(j//3),21*k)
            kept+=1
    f.text(352,720,"모은 하트",50,R)
    traced(f,[(620,400),(900,318),(1130,318)],ramp(i,buy+16,38),G,9,True)
    if i>=buy+40:
        blade(f,1290,322,1.2*pop(i,buy+40),.55)
        f.text(1580,318,"무기 사기",58,WHITE)
    if i>=save:
        f.line(980,466,1790,466,GRID)
    if i>=put-20:
        traced(f,[(620,520),(840,600),(980,600)],ramp(i,put-20,32),Y,9,True)
        pot(f,1190,572,.74,.25+.6*ramp(i,put+20,90),i)
        pour(f,(444,556),(1190,560),i,put+20,5,9,40,20)
        dial(f,1610,690,150,mix(2,4.2,ramp(i,put+40,90)),Y,shown=False)
        f.text(1610,762,"난이도 바꾸기",50,Y)
    return f


def higher(i,grab):
    s="04"
    raise_,rush,power,more,better,ready=[cue(s,k,t) for k,t in ((3,.26),(4,.36),(5,.46),(6,.56),(7,.71),(8,.86))]
    if i<more:
        _,t,live=at(s,i,0)
        f=uprising(grab,t,"기본 난이도에서의 지상전" if i<raise_ else "여기서 난이도를 더 올린다면",live)
        up=ramp(i,raise_+6,60)
        dial(f,1517,400,190,mix(2,6.4,up),Y if up<.05 else R,shown=i<raise_)
        if i<raise_:
            f.text(1517,552,"기본 난이도",46,WHITE)
        else:
            f.text(1517,470,"올리면",46,WHITE)
        if i>=rush:
            for j in range(3):
                u=ramp(i,rush+j*10,60)
                foe(f,mix(1800,1376+j*142,u),610,.62*pop(i,rush+j*10),R,i/4)
        if i>=power:
            for j,label in enumerate(("공격력","방어력")):
                y=726+j*72
                f.text(1290,y,label,42,WHITE)
                f.d.rectangle((1386,y-17,1800,y+17),fill=GRID)
                f.d.rectangle((1386,y-17,1386+round(414*mix(.38,.9,ramp(i,power+j*16,54))),y+17),fill=R)
        return f
    if i<better:
        _,t,live=at(s,i,1)
        f=uprising(grab,t,"같은 전투   ·   이번엔 하트만 보세요",live)
        pic(f,grab("pit",t),1218,262,598,239,(745,690,975,782))
        frame_box(f,(1212,256,1822,507),R,7,8)
        f.text(1517,574,"아래 화면의 하트",44,M)
        heart(f,1517,660,34+3*sin(i/6))
        f.text(1517,800,"적을 잡을 때마다 늘어납니다",42,WHITE)
        return f
    f=Frame("높이 올릴수록 얻는 것","원리 도식")
    if i<ready:
        for j,(k0,label) in enumerate(((.8,"기본"),(1.15,"더 높게"),(1.55,"더 더 높게"))):
            x=360+j*600
            k=pop(i,better+j*26)
            if k<=0:
                continue
            f.text(x,238,label,46,(M,WHITE,Y)[j])
            blade(f,x-70,470,k0*k,.5,(M,CREAM,Y)[j])
            r=(30,46,64)[j]*k
            for q in range(8):
                f.line(x+130+r*.55*cos(q*pi/4),470+r*.55*sin(q*pi/4),x+130+r*cos(q*pi/4),470+r*sin(q*pi/4),(M,BLUE,Y)[j],7)
            f.text(x,706,"무기   ·   능력",42,(M,WHITE,Y)[j])
        f.text(960,808,"더 강한 것을 얻을 기회가 늘어납니다",48,G)
        return f
    tilt=.13*sin(min(1.,(i-ready)/70)*pi*1.5)*(1-.4*ramp(i,ready+70,60))+.05*ramp(i,ready+50,40)
    cx,cy=960,330
    a,b=(cx-470*cos(tilt),cy-470*sin(tilt)),(cx+470*cos(tilt),cy+470*sin(tilt))
    f.line(cx,cy,cx,712,M,14)
    f.d.polygon([(cx-120,724),(cx+120,724),(cx,640)],fill=M)
    f.line(*a,*b,WHITE,12)
    f.dot(cx,cy,WHITE,20)
    for (x,y),label,c in ((a,"더 위험한 싸움",R),(b,"더 큰 보상",Y)):
        f.line(x,y,x-120,y+150,GRID,4)
        f.line(x,y,x+120,y+150,GRID,4)
        f.d.chord((x-150,y+80,x+150,y+232),0,180,fill=DEEP,outline=c,width=6)
        f.text(x,y+292,label,48,c)
    foe(f,a[0],a[1]+92,.72,R,i/6)
    blade(f,b[0]-40,b[1]+84,.72,.5)
    heart(f,b[0]+54,b[1]+90,24)
    return f


def goal(i,grab):
    s="05"
    now,five,rim,shut,again,five_up,inside,want=[cue(s,k,t) for k,t in (
        (2,.13),(3,.24),(4,.33),(5,.46),(6,.57),(7,.67),(8,.79),(9,.87))]
    if i<shut:
        _,t,live=at(s,i,0)
        f=uprising(grab,t,"처음에 본 그 문",live)
        if i>=now:
            f.text(1517,232,"지금 고른 난이도",42,M)
            f.text(1517,318,"2.0",92,WHITE)
        if i>=five and t>=73.5:
            x,y,r=disc(t)
            ring(f,86+x,178+y,r+16,G,(i-five)/26,10)
        if i>=five:
            f.line(1290,398,1744,398,GRID)
            f.text(1517,452,"문에 적힌 숫자",42,M)
            f.text(1517,546,"5",112,Y)
        if i>=rim:
            for j in range(5):
                heart(f,1325+j*96,694,20*pop(i,rim+12+j*14),G)
            f.text(1517,806,"불이 켜진 하트도 다섯 개",42,G)
        return f
    f=Frame("문이 열리는 조건","원리 도식   ·   우리가 그린 문")
    up=ramp(i,five_up+10,66)
    v=mix(2,5,up)
    if i>=want:
        v=5+.9*(.5-.5*cos((i-want)/26))
    dial(f,480,540,236,v,G if up>=1 else Y,mark=(5,"5",G))
    f.text(480,716,"이번 도전" if i<again else "다음 도전",50,WHITE)
    opened=.24*ramp(i,five_up+76,30)+.5*ramp(i,inside,60)
    portal(f,1420,454,1.02,opened)
    if i<again:
        f.text(960,806,"2.0은 5보다 낮아서 그냥 지나갑니다",48,R)
        lock(f,1420,640,.8,R)
    elif i<five_up:
        f.text(960,806,"1장을 다시 시작할 때",50,Y)
        traced(f,[(240,826),(150,826),(150,300),(210,300)],ramp(i,again,40),Y,8,True)
    elif i<inside:
        f.text(960,806,"5 이상으로 고르면 문이 열립니다",50,G)
    elif i<want:
        f.text(960,806,"저 안에 뭐가 있을까?",54,Y)
    else:
        f.text(960,806,"내가 먼저 올리고 싶어집니다",54,Y)
        pointer(f,690,340+18*sin((i-want)/12),1.4)
    return f


def stake(i,grab):
    s="06"
    weapon,fall,out,down,easy,less,skill=[cue(s,k,t) for k,t in ((2,.16),(3,.31),(4,.38),(5,.53),(6,.64),(7,.74),(8,.88))]
    f=Frame("많이 걸면, 잃을 것도 많아집니다","원리 도식")
    # climb, hesitate, settle; then drop after the fall
    if i<weapon:
        u=i/max(1,weapon)
        v=mix(2,8,eased(u/.55)) if u<.55 else mix(8,6,eased((u-.55)/.3))
    else:
        v=mix(6,4.2,ramp(i,down+8,46))
    if i>=skill:
        v=4.2+2.2*sin((i-skill)/24)
    full=.9-.4*ramp(i,out,60)
    pot(f,440,352,1.18,full,i)
    f.text(440,752,"솥에 넣은 하트",48,R)
    if out<=i:
        spill(f,440,352,1.18,i,out,7)
    dial(f,1400,392,220,v,R if v>5 else Y,shown=False)
    f.text(1400,462,"난이도",46,WHITE)
    if weapon<=i<fall:
        blade(f,850,430,1.35*pop(i,weapon+10),.5)
        dashed(f,(748,270,952,600),M)
        f.text(850,660,"살 수 있던 무기",42,WHITE)
    if fall<=i<easy:
        f.d.rounded_rectangle((1090,560,1710,640),radius=16,fill=GRID)
        life=1-ramp(i,fall,24)
        if life>.02:
            f.d.rounded_rectangle((1090,560,1090+620*life,640),radius=16,fill=G)
        f.text(1400,700,"도중에 쓰러짐",50,R) if i<down else f.text(1400,700,"낮아진 눈금으로 이어하기",50,G)
    if i>=easy:
        k=mix(1.15,.62,ramp(i,easy+6,40))
        foe(f,1200,640,k,R,i/6)
        f.text(1200,790,"덜 버거운 적",44,G)
    if i>=less:
        k=mix(1.15,.5,ramp(i,less+6,40))
        blade(f,1590,630,k,.5,CREAM if k>.8 else M)
        f.text(1590,790,"줄어든 기회",44,Y)
    if i>=skill:
        f.text(850,240,"나는",50,Y)
        f.text(850,310,"어디까지?",50,Y)
    return f


def lowering(i,grab):
    s="07"
    below,pay,zero,safe,hard,easy,back=[cue(s,k,t) for k,t in ((2,.17),(3,.32),(4,.39),(5,.53),(6,.68),(7,.79),(8,.87))]
    if i<hard:
        f=Frame("2.0보다 아래로 내리면","원리 도식")
        v=2-.5*ramp(i,24,50)-.7*ramp(i,below+20,50)
        v=mix(v,0,ramp(i,zero+10,60))
        dial(f,620,520,330,v,G,mark=(2,"2.0",WHITE))
        f.text(620,734,"기본보다 쉽게",50,G)
        if i<safe:
            for j in range(6):
                gone=i>=pay-6+j*11
                if not gone:
                    heart(f,1330+(j%3)*120,350+(j//3)*124,25)
            pour(f,(1330,410),(880,410),i,pay-6,6,11,40,24)
            f.text(1450,640,"이쪽도 하트가 듭니다" if i>=pay else "내 하트",50,R)
        else:
            shield(f,1330,450,1.5*pop(i,safe+4))
            foe(f,1730,450,.8,R,i/5)
            u=((i-safe)%46)/46
            x=mix(1660,1500,u/.6) if u<.6 else mix(1500,1610,(u-.6)/.4)
            y=440 if u<.6 else 440-170*((u-.6)/.4)
            f.dot(x,y,Y,13)
            f.text(1450,720,"0.0에서는 거의 무적",54,G)
        return f
    f=Frame("어려운 장 하나만 쉽게","원리 도식")
    values=(2.,2.,mix(2,.6,ramp(i,easy+4,40)),mix(2,4.4,ramp(i,back+14,46)))
    for j,v in enumerate(values):
        x=330+j*420
        c=R if j==2 and i<easy else G if j==2 else Y if j==3 and i>=back else GRID
        frame_box(f,(x-184,214,x+184,744),c,8 if c!=GRID else 4,20)
        f.text(x,276,f"{j+1}장",52,WHITE)
        dial(f,x,550,128,v,G if v<1.95 else Y if v>2.05 else M,shown=False)
        f.text(x,672,("지나온 장","지나온 장","유난히 어려운 장" if i<easy else "여기만 쉽게","다음 장" if i<back else "다시 힘주기")[j],40,
               c if c!=GRID else M)
    if j and i>=hard:
        for q in range(7):
            if i<easy:
                a=330+840-140+q*46
                f.d.polygon([(a-16,212),(a+16,212),(a,212-round(38*pop(i,hard+q*4)))],fill=R)
    return f


def after(i,grab):
    s="08"
    lost,scene,ask,no,leak,fine,retry=[cue(s,k,t) for k,t in ((2,.13),(3,.26),(4,.39),(5,.54),(6,.69),(7,.8),(8,.92))]
    if i<ask:
        _,t,live=at(s,i,0)
        f=uprising(grab,t,"싸움에서 지고 나면",live)
        if i>=lost:
            f.text(1517,330,"지고 난 뒤에",60,Y)
            f.text(1517,420,"무엇이 보일까?",60,WHITE)
        if i>=scene:
            f.line(1290,512,1744,512,GRID)
            f.text(1517,584,"여기서 졌다고",44,M)
            f.text(1517,644,"가정해 볼게요",44,M)
        return f
    if i<leak:
        f=Frame("이 질문이 뜬다면?","가상의 확인창")
        pic(f,dimmed(grab("pit",93.8).crop(UPPER),.3),156,172,1608,648,(0,100,1080,535))
        f.d.rounded_rectangle((420,270,1500,700),radius=26,fill=BG,outline=WHITE,width=5)
        f.text(960,390,"쉬움으로 바꾸시겠어요?",72,WHITE)
        go=ramp(i,no,30)
        hit=i>=no+36
        button(f,740,566,"예",1.)
        button(f,1180,566,"아니요",1.,hit)
        pointer(f,mix(1420,1312,go),mix(780,592,go),1.15,(i-no-36)/16 if no+36<=i<no+56 else 0)
        return f
    f=Frame("걸었던 하트가 흘러나온다면?","악마의 솥   ·   원리 도식")
    pot(f,470,352,1.18,.9-.45*ramp(i,leak,70),i)
    spill(f,470,352,1.18,i,leak+8,7)
    f.text(470,752,"내가 걸었던 하트",48,R)
    dial(f,1390,452,230,mix(6,4,ramp(i,fine+6,50)),Y,shown=False)
    f.text(1390,524,"눈금이 내려간 이유가 보인다" if i>=fine else "난이도",46,G if i>=fine else WHITE)
    if i>=retry:
        traced(f,[(1660,640),(1660,752),(1120,752),(1120,640)],ramp(i,retry,34),G,9,True)
        f.text(1390,684,"한 번 더!",64,G)
    return f


def burden(i,grab):
    s="09"
    quick,much,ground,many,back,busy,newcomer=[cue(s,k,t) for k,t in ((2,.13),(3,.23),(4,.37),(5,.46),(6,.56),(7,.71),(8,.86))]
    if i<back:
        _,t,live=at(s,i,0)
        f=uprising(grab,t,"가볍게 한 판 하려고 했는데" if i<ground else "넓은 지상전",live)
        if quick<=i<much:
            f.text(1517,430,"오늘은",50,M)
            f.text(1517,520,"가볍게 한 판",64,WHITE)
        if much<=i<ground:
            pot(f,1517,330,.72,.4,i)
            dial(f,1517,770,150,4+2.6*sin((i-much)/17),Y,shown=False)
            f.text(1517,834,"또 얼마나 걸까?",44,Y)
        if i>=many:
            for j in range(6):
                foe(f,1330+(j%3)*186,400+(j//3)*200,.78*pop(i,many+j*11),R,i/5+j)
            f.text(1517,740,"사방에서 오는 적",46,R)
        return f
    if i<busy:
        f=Frame("쓰러지면 어디서 다시 시작할까?","원리 도식")
        road=[(200,640),(620,640),(760,520),(1180,520),(1320,640),(1720,640)]
        f.d.line(road,fill=GRID,width=26,joint="curve")
        f.line(620,632,620,470,WHITE,8)
        f.d.polygon([(624,470),(740,506),(624,542)],fill=G)
        f.text(640,720,"다시 시작하는 자리",44,G)
        u=ramp(i,back+4,46)
        x=mix(620,1480,u)
        y=640 if x<620 else mix(640,520,(x-620)/140) if x<760 else 520 if x<1180 else mix(520,640,(x-1180)/140) if x<1320 else 640
        if i<back+60:
            f.dot(x,y-28,BLUE,24)
        else:
            for d in (-1,1):
                f.line(1480-26,612-26*d,1480+26,612+26*d,R,12)
            f.text(1480,720,"쓰러진 자리",44,R)
            traced(f,bow((1480,560),(660,440),150),ramp(i,back+72,60),Y,9,True)
            if i>=back+130:
                f.text(1060,300,"여기까지 다시",54,Y)
        for j,x in enumerate((900,1040,1250)):
            foe(f,x,(456,456,520)[j],.5,R,i/6+j)
        return f
    if i<newcomer:
        _,t,live=at(s,i,1)
        f=Frame("두 화면을 오가는 손","실제 플레이   ·   1배속" if live else "정지 화면")
        pic(f,grab("pit",t),86,172,570,684)
        f.d.rectangle((86,172,656,514),outline=G,width=6)
        f.d.rectangle((86,514,656,856),outline=Y,width=6)
        pic(f,grab("pit",t),716,196,1000,600,UPPER)
        f.text(1216,846,"위에서 피하고, 아래에서 조준하고",44,WHITE)
        return f
    f=Frame("이미 있는 쉬운 길","원리 도식")
    dial(f,960,560,340,2.,Y,hide=(0,2),mark=(2,"2.0",WHITE))
    k=.5+.5*sin((i-newcomer)/11)
    f.text(545,430,"?",round(120+18*k),G)
    f.text(380,560,"여기도 고를 수",44,G)
    f.text(380,618,"있다는 걸",44,G)
    f.text(960,800,"처음 하는 사람에게 보였을까?",54,Y)
    return f


LAND=300   # both runners are in the air here


def runners(grab,frame,title,tag,look=None,shots=None):
    f=Frame(title,"Unity   ·   우리 시연   ·   "+tag)
    shot=grab("hint",frame/60)
    for j,(a,label,c,active) in enumerate(((116,"미리 안내",G,frame<150),(1076,"장애물 앞에서 안내",Y,188<=frame<421))):
        x=86+j*918
        dark=look is not None and look!=j
        f.text(x+414,214,label,46,GRID if dark else c)
        part=shot.crop((a,318,a+728,758))
        pic(f,dimmed(part,.35) if dark else part,x,276,828,501)
        if active:
            f.d.rectangle((x+143,700,x+685,775),fill=BG,outline=GRID if dark else c,width=5)
            f.text(x+414,737,"점프",44,GRID if dark else c)
    return f


def jumps(i,grab):
    s="10"
    go,watch,left,gone,right,stay=[cue(s,k,t) for k,t in ((2,.19),(3,.34),(4,.53),(5,.62),(6,.77),(7,.88))]
    if i<left:
        return runners(grab,min(60,i) if i<go else min(420,60+i-go),"‘점프’가 뜨는 순간을 보세요","1배속 1/3" if i>=go else "출발 전")
    if i<right:
        # the left prompt goes out (source frame 150) a little after the sentence about it starts
        return runners(grab,max(0,min(420,150+i-(gone+34))),"왼쪽   ·   뛰기 전에 이미 사라진 안내" if i>=gone+34 else "이번엔 왼쪽만","1배속 2/3",0)
    return runners(grab,max(0,min(420,244+i-(stay+20))),"오른쪽   ·   뛰는 순간에도 남은 안내" if i>=stay else "이번엔 오른쪽만","1배속 3/3",1)


def hint_place(i,grab):
    s="11"
    same,only,where,under,easy,heart_,line_,first=[cue(s,k,t) for k,t in (
        (2,.08),(3,.2),(4,.32),(5,.46),(6,.57),(7,.67),(8,.79),(9,.88))]
    if i<where:
        f=runners(grab,LAND,"같은 순간, 다른 안내","정지")
        if i>=same:
            u=ramp(i,same,30)
            y=474
            for x in range(110,round(110+1700*u),34):
                f.line(x,y,x+18,y,WHITE,4)
        if i>=only:
            f.d.rectangle((1141,692,1697,783),outline=Y,width=9)
            f.d.rectangle((229,700,771,775),fill=BG)
            dashed(f,(229,700,771,775),R,5)
            f.text(500,737,"안내 없음",42,R)
        return f
    f=Frame("난이도를 고를 때 보여 줄 한 줄","안내 문구 제안")
    dial(f,960,480,270,2.-1.2*ramp(i,heart_+20,60),G if i>=heart_ else Y,mark=(2,"2.0",WHITE))
    if i<under:
        for j,(x,y) in enumerate(((420,330),(1500,330),(960,760))):
            k=pop(i,where+10+j*16)
            if k>0:
                dashed(f,(x-190,y-54,x+190,y+54),M,4)
                f.text(x,y,"여기?",max(24,round(46*k)),M)
        return f
    f.d.rounded_rectangle((330,650,1590,838),radius=22,fill=DEEP,outline=G,width=5)
    traced(f,[(960,650),(960,600)],ramp(i,under,20),G,7)
    if i>=easy:
        f.text(960,704,"이번 장만 쉽게 하고 싶으면",50,WHITE)
    if i>=heart_:
        heart(f,520,772,19)
        f.text(990,784,"하트를 써서 왼쪽으로 낮춰 보세요",48,G)
    if i>=line_:
        frame_box(f,(318,638,1602,850),Y,6,28)
    if i>=first:
        f.text(1560,330,"처음 하는 사람에게",42,Y)
        f.text(1560,390,"가장 필요한 정보",42,Y)
    return f


def redesign(i,grab):
    s="12"
    spare,mine,free,hard,weapon,door,both=[cue(s,k,t) for k,t in ((2,.16),(3,.31),(4,.4),(5,.56),(6,.67),(7,.76),(8,.9))]
    if i<mine:
        f=Frame("그 한 줄에서 걸리는 말","안내 문구 다시 보기")
        f.d.rounded_rectangle((330,214,1590,402),radius=22,fill=DEEP,outline=G,width=5)
        f.text(960,268,"이번 장만 쉽게 하고 싶으면",50,M)
        f.text(960,348,"하트를 써서 왼쪽으로 낮춰 보세요",48,WHITE)
        u=ramp(i,34,26)
        if u>0:
            f.line(630,384,630+round(222*u),384,R,9)
        if i>=spare:
            f.text(960,484,"막 시작한 사람의 하트",46,M)
            for j in range(7):
                k=pop(i,spare+8+j*6)
                if j<2:
                    heart(f,540+j*140,600,25*k)
                elif k>0:
                    dashed(f,(488+j*140,566,592+j*140,674),M,4,20)
            f.text(960,776,"낮추고 싶어도 낼 돈이 모자랄 수 있습니다",48,Y)
        return f
    f=Frame("낮추는 쪽과 올리는 쪽을 다르게","얌얌코딩의 설계 제안")
    beat=(i-both)//26%2 if i>=both else -1
    for j,(x,label,c) in enumerate(((500,"쉽게 바꿀 때",G),(1420,"어렵게 도전할 때",Y))):
        lit=(j==0 and i>=free) or (j==1 and i>=hard)
        frame_box(f,(x-400,196,x+400,846),c if lit else GRID,10 if beat==j else 5,26)
        f.text(x,258,label,54,c if lit else M)
    if i>=free:
        dial(f,500,560,200,mix(2,.4,ramp(i,free+10,60)),G,shown=False)
        f.text(500,650,"언제든",50,WHITE)
        f.text(500,746,"무료",max(40,round(96*max(.3,pop(i,free+44)))),G) if i>=free+44 else None
    if i>=hard and i<weapon:
        dial(f,1420,560,200,mix(2,6,ramp(i,hard+10,60)),Y,shown=False)
    if i>=weapon:
        blade(f,1230,500,1.35*pop(i,weapon),.5)
        f.text(1230,746,"더 좋은 무기",46,WHITE)
    if i>=door:
        pic(f,grab("pit",77),1440,380,340,272,(255,20,705,380))
        frame_box(f,(1434,374,1786,658),Y,6,8)
        f.text(1610,746,"숫자 문",46,WHITE)
    return f


def climb(i,grab):
    s="13"
    wiiu,nxt,mode,push,score,mural,won=[cue(s,k,t) for k,t in ((2,.12),(3,.24),(4,.34),(5,.5),(6,.65),(7,.75),(8,.88))]
    if i<nxt:
        f=Frame("같은 생각이 이어진 게임들","발매 해")
        rows=((300,"2012","신 광신화","파르테나의 거울","닌텐도 3DS"),(960,"2014","스매시브라더스","닌텐도 3DS / Wii U",""),(1620,"2018","슈퍼 스매시브라더스","얼티밋","닌텐도 스위치"))
        traced(f,[(300,360),(960,360),(1620,360)],ramp(i,14,max(30,wiiu)),GRID,9)
        for j,(x,year,a,b,c) in enumerate(rows):
            start=(0,18,wiiu+40)[j]
            k=pop(i,start)
            if k<=0:
                continue
            col=(M,Y,WHITE)[j]
            f.dot(x,360,col,round(22*k))
            f.text(x,268,year,62,col)
            f.text(x,460,a,46,col)
            f.text(x,526,b,46,col)
            if c:
                f.text(x,594,c,38,M)
        f.text(960,744,"출발 전에 난이도를 숫자로 고릅니다",50,G)
        return f
    if i<push:
        _,t,live=at(s,i,0)
        return side(grab("hero",t),"그다음 작품" if i<mode else "클래식 모드",("이번엔","스매시브라더스","얼티밋"),SMASH,"실제 플레이   ·   1배속" if live else "정지 화면")
    if i<score:
        _,t,live=at(s,i,1)
        f=side(grab("hero",t),"출발 전 눈금",("위쪽 숫자를","2.0에서","3.0까지"),SMASH,"실제 플레이   ·   1배속" if live else "정지 화면")
        frame_box(f,(560,30,842,160),G,7,14)
        return f
    if i<won:
        f=Frame("숫자를 올리면 함께 커지는 것","같은 화면   ·   정지")
        for j,(t,n) in enumerate(((29.6,"2.0"),(31.6,"3.0"))):
            x=86+j*924
            pic(f,grab("hero",t),x,196,824,464)
            f.text(x+412,728,n,70,(M,Y)[j])
            if score<=i<mural:
                frame_box(f,(x+308,548,x+516,592),G,6,10)
                f.text(x+412,806,("26,540점","39,560점")[j],54,(M,G)[j])
            if i>=mural:
                if j:
                    frame_box(f,(x+500,236,x+716,560),G,7,10)
                f.text(x+412,806,("여기까지 보이던 그림","오른쪽이 더 나타남")[j],46,(M,G)[j])
        traced(f,[(760,728),(1170,728)],ramp(i,score,30),Y,9,True)
        return f
    _,t,live=at(s,i,2)
    return side(grab("hero",t),"첫 라운드",("한 판","이기고 나면","어떻게 될까?"),SMASH,"실제 플레이   ·   1배속" if live else "정지 화면")


def win(i,grab):
    s="14"
    mural,watch,rose,better,reward=[cue(s,k,t) for k,t in ((2,.13),(3,.25),(4,.46),(5,.63),(6,.82))]
    if i<mural:
        _,t,live=at(s,i,0)
        return side(grab("hero",t),"첫 라운드",("통과!",),SMASH,"실제 플레이   ·   1배속" if live else "정지 화면")
    if i<watch:
        f=side(grab("hero",34.5),"다시 나온 그림",("출발할 때","3.0이었죠"),SMASH,"출발 직전   ·   정지 화면")
        frame_box(f,(176,2,352,72),G,7,10)
        return f
    if i<better:
        _,t,live=at(s,i,1)
        done=t>=83.45
        f=side(grab("hero",t),"이긴 다음",("3.0",) if not done else ("3.7","+0.7"),SMASH,"실제 플레이   ·   1배속" if live else "정지 화면")
        frame_box(f,(176,2,352,72),G,7,10)
        if done:
            f.text(1664,560,"점수도",45,M)
            f.text(1664,637,"47,060",56,Y)
        return f
    f=Frame("출발 화면에 적힌 설명","실제 화면   ·   글자만 확대")
    pic(f,grab("hero",31.6),190,186,1540,262,(500,900,1420,1056))
    frame_box(f,(184,180,1736,454),GRID,5,8)
    dial(f,400,720,190,mix(3,5.4,ramp(i,better+8,70)),Y,shown=False)
    f.text(400,790,"잘 싸우면 오르는 눈금",42,Y)
    k=mix(.7,1.2,ramp(i,better+30,60))
    foe(f,960,640,k,R,i/5)
    f.text(960,802,"더 강해지는 적",46,R)
    if i>=reward:
        for j in range(3):
            h=round((60+58*j)*pop(i,reward+j*14))
            f.d.rounded_rectangle((1370+j*110,716-h,1450+j*110,716),radius=8,fill=Y)
        f.text(1520,802,"함께 커지는 보상",46,Y)
    return f


def drop(i,grab):
    s="15"
    high,lost,ask,gold,fall,points,again=[cue(s,k,t) for k,t in ((2,.11),(3,.3),(4,.37),(5,.47),(6,.58),(7,.72),(8,.82))]
    hero=lambda k,title,lines,boxes=():(lambda a:_boxed(side(grab("hero",a[1]),title,lines,SMASH,"실제 플레이   ·   1배속" if a[2] else "정지 화면"),boxes))(at(s,i,k))
    number,score,purse=(874,72,1056,150),(700,452,1096,520),(1140,20,1408,76)
    if i<high:
        return hero(0,"마지막 라운드",("도전하다","지면?"))
    if i<lost:
        return hero(1,"같은 도전의 뒤쪽",("눈금이","6.4까지","올랐습니다"),((176,2,352,72),))
    if i<ask:
        return hero(2,"마지막 라운드",("여기서","졌습니다"))
    if i<gold:
        return hero(3,"계속할까?",("골드","티켓","그만두기"))
    if i<fall:
        return hero(4,"이어하기",("골드 100을","내고","이어 하기"),(purse,))
    if i<points:
        return hero(5,"이어하기",("6.4에서","5.7로"),(number,))
    if i<again:
        f=Frame("골드 100을 내고 이어 하면","같은 화면   ·   정지")
        for j,(t,n,p) in enumerate(((578.,"6.4","361,890점"),(580.2,"5.7","289,280점"))):
            x=86+j*924
            pic(f,grab("hero",t),x,196,824,464)
            frame_box(f,(x+408,518-196+142,x+642,518-196+188),(M,R)[j],6,10)
            f.text(x+412,728,n,70,(M,G)[j])
            f.text(x+412,806,p,54,(M,R)[j])
        traced(f,[(760,728),(1170,728)],ramp(i,points,30),R,9,True)
        return f
    return hero(6,"바로 이어지는 싸움",("5.7로","낮아진 채","다시 한 판"))


def _boxed(f,boxes):
    for b in boxes:
        frame_box(f,b,G,7,12)
    return f


def regret(i,grab):
    s="16"
    differ,coin,record,yours=[cue(s,k,t) for k,t in ((2,.19),(3,.36),(4,.52),(5,.7))]
    f=Frame("지면 무엇이 아까울까?","두 게임 비교")
    for j,(x,name,c) in enumerate(((500,"신 광신화 파르테나의 거울",R),(1420,"스매시브라더스 얼티밋",Y))):
        f.text(x,206,name,44,WHITE)
        dial(f,x,436,170,mix(6,4,ramp(i,20+j*14,56)),G,shown=False)
        f.text(x,502,"지면 내려가는 눈금",40,M)
        f.line(x-380,556,x+380,556,GRID)
    f.line(960,190,960,846 if i<yours else 730,GRID,4)
    if differ<=i<coin:
        for x in (500,1420):
            f.text(x,670,"?",120,Y)
    if i>=coin:
        for q in range(4):
            heart(f,320+q*76,628,16*pop(i,coin+q*7))
        traced(f,[(612,640),(690,640)],ramp(i,coin+30,18),M,7,True)
        blade(f,756,638,.58*pop(i,coin+44),.5)
        f.text(500,764 if i<yours else 722,"무기를 살 돈",50,R)
    if i>=record:
        pic(f,grab("hero",580.2),1180,590,480,94,(1000,626,1498,724))
        f.text(1420,764 if i<yours else 722,"이번 도전의 점수",50,Y)
    if i>=yours:
        f.d.rounded_rectangle((330,776,1590,876),radius=20,fill=DEEP,outline=G,width=5)
        f.text(790,826,"내 게임에서 지면 아까운 것은",46,WHITE)
        dashed(f,(1220,792,1550,860),Y,4,20)
        if (i-yours)//24%2:
            f.line(1246,808,1246,844,Y,5)
    return f


def home(i,grab):
    s="17"
    numbers,read,pass_,better,up=[cue(s,k,t) for k,t in ((2,.19),(3,.38),(4,.53),(5,.66),(6,.8))]
    f=Frame("큰 화면에서 이 문을 만난다면","화면 구성 제안   ·   우리가 그린 텔레비전")
    _,t,live=at(s,i,0)
    d=f.d
    d.rounded_rectangle((250,176,1330,832),radius=22,fill="#1a1f1d",outline=M,width=6)
    pic(f,grab("pit",t),274,200,1032,608,(0,0,1080,636))
    d.rectangle((640,832,940,846),fill=M)
    d.rectangle((560,846,1020,860),fill=M)
    k=pop(i,numbers+16)
    if k>0:
        x,y,_=disc(t)
        x,y=274+x*1032/1080,200+y*608/636
        x0=max(560,min(1010,x))
        d.rounded_rectangle((x0-250,640,x0+250,784),radius=18,fill=BG,outline=G,width=5)
        f.text(x0-125,676,"지금",36,M)
        f.text(x0+125,676,"이 문",36,M)
        v=mix(2,5,ramp(i,up+30,60))
        f.text(x0-125,740,f"{v:.1f}",max(30,round(66*k)),G if v>=4.95 else WHITE)
        f.text(x0+125,740,"5",max(30,round(66*k)),Y)
        f.line(x0,662,x0,764,GRID,4)
    notes=((read,"지금은 2.0",WHITE),(read+50,"이 문은 5부터",Y),(pass_,"오늘은 지나가도",M),(better,"더 좋은 무기로",CREAM),(up,"다시 와서 5까지",G))
    shown=[n for n in notes if i>=n[0]]
    for j,(_,words,c) in enumerate(shown):
        f.text(1620,280+j*112,words,46,c)
    if i>=better:
        blade(f,1408,618,.5*pop(i,better+8),.5)
    if i<read:
        f.text(1620,470,"두 숫자를",46,M) if i>=numbers else f.text(1620,470,"거실에서 다시",46,M)
        f.text(1620,536,"붙여 놓기",46,WHITE) if i>=numbers else f.text(1620,536,"보고 싶은 장면",46,WHITE)
    return f


def recap(i,grab):
    s="18"
    gain,five,letter=[cue(s,k,t) for k,t in ((2,.24),(3,.5),(4,.68))]
    f=Frame("이 문을 열려면 왜 더 어렵게 해야 할까?","한 번 더 정리")
    if i<five:
        v=2-1.5*ramp(i,14,60) if i<gain else mix(.5,5,ramp(i,gain+10,70))
        dial(f,960,610,290,v,G if v<2 else Y,mark=(5,"5",Y))
        f.text(360,360,"막히면",50,M)
        f.text(360,430,"낮출 길",64,G)
        if i>=gain:
            f.text(1560,360,"올리면",50,M)
            f.text(1560,430,"얻을 것",64,Y)
            blade(f,1470,600,.8*pop(i,gain+20),.5)
            portal(f,1650,610,.42*max(.3,pop(i,gain+36)),0) if i>=gain+36 else None
        return f
    pic(f,grab("pit",77),86,196,700,572,(120,4,855,604))
    x,y=86+(480-120)*700/735,196+(240-4)*572/600
    ring(f,x,y,112,G,ramp(i,five,26),10)
    f.text(436,822,ICARUS,28,M)
    if i<letter:
        lock(f,1340,440,2.4*pop(i,five+14),M)
        f.text(1340,720,"자물쇠일까?",60,M)
    else:
        u=ramp(i,letter,40)
        envelope(f,1340,450,2.5*max(.3,pop(i,letter+4,16)),"5")
        f.text(1340,760,"더 어렵게 와 보라는 초대장",58,G if u>=1 else Y)
    return f


SCENES={"01":arrive,"02":choices,"03":money,"04":higher,"05":goal,"06":stake,"07":lowering,"08":after,"09":burden,
        "10":jumps,"11":hint_place,"12":redesign,"13":climb,"14":win,"15":drop,"16":regret,"17":home,"18":recap}


def render(scene,progress,grab):
    total=length(scene)
    return SCENES[scene](min(total-1,round(progress*total)),grab).im
