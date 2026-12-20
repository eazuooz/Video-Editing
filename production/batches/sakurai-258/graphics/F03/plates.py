"""GR03. Measured camera views, a screen-space ruler and an illustrative wheel."""
from math import cos, sin, pi
from early import Frame, BG, GRID, M, G, R, Y, WHITE, clamp

REFERENCE_SECONDS={f"{n:02}":d for n,d in enumerate((22,27,25,25,26,29,24,29,26,29,31,10),1)}
CUE_FRAMES={}
EDGE, SKY, CAPE=6.006,14.014,1919*1001/60000
GAME="슈퍼 스매시브라더스 얼티밋  ·  LongplayArchive"
SLATE="#182c30"
BLUE="#98d7ff"
TIRE="#394955"
HUB="#768c92"
WINDOW="#223843"


def audio_windows(scene):
    return ()


def cue(s,k,ratio):
    starts=CUE_FRAMES.get(s,())
    return starts[k-1]/60 if len(starts)>=k else REFERENCE_SECONDS[s]*ratio


def portion(t,start,span):
    u=clamp((t-start)/span)
    return u*u*(3-2*u)


def mark(f,x,y,r,col):
    f.dot(x,y,BG,r+4,True)
    f.dot(x,y,col,r,True)


def ruler(f,x,y,h,col):
    f.line(x,y,x,y+h,BG,12)
    f.line(x,y,x,y+h,col,6)
    for tick in (y,y+h):
        f.line(x-16,tick,x+16,tick,BG,13)
        f.line(x-15,tick,x+15,tick,col,6)


def ledge(t,grab):
    playing=t<5.5
    f=Frame("마리오가 어디로 날아갔을까요?",GAME)
    stamp=4.8+t if playing else EDGE
    f.pic(82,176,1216,684,grab("stage",stamp),(0,0,1920,1080))
    if playing:
        f.text(1575,422,"오른쪽 끝",52,Y)
        f.text(1575,529,"기본 속도",40,M)
        f.arrow(1433,649,1715,649,G,12)
    else:
        mark(f,1100,566,65,Y)
        f.text(1575,333,"손이 닿은 턱",46,Y)
        if t>=cue("01",3,.41):
            mark(f,594,699,78,G)
            f.text(1575,543,"그 아래 받침",46,G)
        if t>=cue("01",4,.62):
            f.line(1365,647,1785,647,GRID)
            f.text(1575,747,"기억나는 쪽은?",43)
    return f


def budget(t,grab):
    f=Frame("초당 60장이라면 한 장에 얼마씩?", "시간 계산")
    for j in range(60):
        x=96+29*j
        f.d.rectangle((x,222,x+21,315),fill=G if j<round(clamp(t/2)*60) else GRID)
    f.text(960,390,"1초  =  1,000밀리초",53,WHITE)
    if t>=cue("02",2,.18):
        f.text(960,518,"1,000  ÷  60  ≈  16.7밀리초",62,Y)
    if t>=cue("02",3,.34):
        for j,(name,col) in enumerate((("캐릭터",G),("무대",BLUE),("하늘",M))):
            x=399+561*j
            f.line(x-216,646,x+216,646,col,9)
            f.text(x,714,name,47,col)
    if t>=cue("02",5,.68):
        f.note("이 부분을 바꾸면 플레이도 달라질까요?")
    return f


def sky(t,grab):
    f=Frame("하늘을 어디까지 그릴까요?", "스카이 스피어  ·  위에서 본 가상 구조")
    f.pic(86,224,862,485,grab("stage",SKY),(0,0,1920,1080))
    f.text(517,775,"대전 화면  ·  LongplayArchive",37,M)
    cx,cy,r=1400,494,278
    start=cue("03",2,.18)
    if t<start:
        return f
    f.d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=SLATE,outline=M,width=7)
    visible=t>=cue("03",4,.54)
    if visible:
        f.d.pieslice((cx-r,cy-r,cx+r,cy+r),225,315,fill="#214f50",outline=G,width=6)
        f.d.arc((cx-r,cy-r,cx+r,cy+r),225,315,Y,14)
        f.text(cx,321,"정면",43,Y)
        f.text(cx,677,"화면 밖",40,M)
    f.arrow(cx,cy+10,cx,cy-75,WHITE,9)
    f.text(cx,cy+75,"카메라",38)
    f.text(cx,825,"하늘을 감싼 구의 단면",37,M)
    return f


def footing(t,grab):
    back=t>=max(6.,cue("04",4,.52))
    stamp=10.55+t if t<6 else EDGE if back else SKY
    f=Frame("바닥과 받침, 어느 쪽부터 다듬을까?",GAME)
    f.pic(88,178,1216,684,grab("stage",stamp),(0,0,1920,1080))
    if back:
        mark(f,1112,570,64,Y)
        f.line(780,569,1040,569,BG,16)
        f.line(780,569,1040,569,G,8)
        f.text(1570,350,"손이 닿는 턱",45,Y)
        f.text(1570,477,"올라설 바닥",45,G)
        f.text(1570,725,"가장자리  ·  정지",35,M)
    elif t>=6:
        f.line(224,828,715,828,R,8)
        f.text(1570,447,"화면에 잘린",44,M)
        f.text(1570,537,"아래쪽 구조",47,R)
    else:
        f.text(1570,416,"두 사람 사이",44,G)
        f.text(1570,516,"기본 속도",40,M)
    return f


def camera(t,grab):
    # Equal scale for both extraction rectangles. Never stretch the narrower render.
    offset=round(t*60)-round(60*max(0,min(cue("05",2,.19)-.45,REFERENCE_SECONDS["05"]-9.5)))
    play=0<=offset<424
    ix=110 if offset<0 else 110+offset if play else 514
    f=Frame("같은 사람, 같은 걸음, 다른 화면 폭","Unity  ·  "+("기본 속도" if play else "정지"))
    src=grab("width",ix/60)
    for x0,mid,w,lab,col in ((220,448,520,"좁은 화면",G),(1050,1324,780,"넓은 화면",Y)):
        width=round(w*1.16)
        left=mid-width//2
        f.text(mid,201,lab,45,col)
        f.pic(left,256,width,499,src,(x0,285,x0+w,715))
        f.d.rectangle((left,256,left+width-1,754),outline=col,width=4)
    note="이동을 시작하는 지점도 같습니다."
    if ix>=120:
        note="사람의 크기와 속도는 같습니다."
    if ix>=461:
        note="좁은 쪽에서만 몸의 중심이 화면 밖으로 나갔습니다."
        if t>=cue("05",5,.66):
            for x in (1022,1626):
                f.line(x,257,x,753,Y,6)
            f.arrow(1627,303,1740,303,Y,8)
            note="노란 선 바깥은 넓은 화면에서만 보입니다."
    f.note(note)
    return f


def height_pair(f,grab):
    for x,stamp,px,y0,h,label,col in ((86,SKY,1160,130,100,"약 100 px",G),
                                     (986,CAPE,1280,480,315,"약 315 px",Y)):
        f.pic(x,220,848,477,grab("stage",stamp),(0,0,1920,1080))
        ruler(f,x+round((px+243)*848/1920),220+round(y0*477/1080),round(h*477/1080),col)
        f.text(x+424,747,label,49,col)
    f.note("모자부터 신발까지  ·  원래 화면 높이 1,080 px  ·  자세도 다릅니다")


def height(t,grab):
    start=max(0,min(cue("06",3,.31)-3.4,REFERENCE_SECONDS["06"]-7))
    dt=(round(t*60)-round(start*60))/60
    f=Frame("주인공은 늘 크게 보일까요?",GAME)
    if dt>=5.45:
        height_pair(f,grab)
        return f
    playing=dt>=0
    f.pic(86,176,1216,684,grab("stage",28+dt if playing else SKY),(0,0,1920,1080))
    if not playing:
        mark(f,820,289,58,Y)
    f.text(1571,397,"모자와 망토" if playing else "빨간 모자",47,Y)
    f.text(1571,520,"기본 속도" if playing else "화면 위쪽",39,M)
    return f


def wheel(f,x,y,r,sides,angle=0.,spot=True):
    # A tire seen face on. The outline and rim really have the requested side count.
    def disc(radius,fill):
        points=[(x+round(radius*cos(2*pi*j/sides)),y+round(radius*sin(2*pi*j/sides))) for j in range(sides)]
        f.d.polygon(points,fill=fill)
    disc(r,M)
    disc(r*.94,TIRE)
    disc(r*.67,HUB)
    disc(r*.52,SLATE)
    disc(r*.18,BLUE)
    if spot:
        f.dot(x+round(.79*r*cos(angle)),y+round(.79*r*sin(angle)),WHITE,max(1,round(.068*r)))


def street(f,left,top,right,ground):
    """Harbor silhouettes keep the car at the scale of a background detail."""
    f.d.rectangle((left,top,right,ground),fill=SLATE)
    h=ground-top
    for j,x in enumerate(range(left,right,81)):
        y=ground-round(h*(.26+.045*((j*7+3)%9)))
        f.d.rectangle((x,y,min(x+82,right),ground),fill="#253e46")
        if j%4==1:
            mx=min(right,x+18)
            f.line(mx,y-34,mx,y,M,2)
            f.dot(mx,y-34,Y,3)
    for j,x in enumerate(range(left,right,120)):
        y=ground-round(h*(.17+.048*((j*3+5)%6)))
        f.d.rectangle((x,y,min(x+120,right),ground),fill="#13262f")
        for dx in (14,41,68,95):
            if x+dx+11<right:
                tint="#95754a" if (dx+j)%5==0 else "#2f4d55"
                f.d.rectangle((x+dx,y+16,x+dx+11,y+27),fill=tint)
    f.d.rectangle((left,ground-36,right,ground),fill="#0c1920")
    f.line(left,ground-35,right,ground-35,HUB,2)
    f.line(left,ground,right,ground,M,4)


def garage(t,grab):
    f=Frame("같은 부품을 어디서 또 볼까요?", "가상 예시  ·  차량 장비")
    street(f,91,262,898,611)
    car(f,308+round(291*portion(t,0,6)),590,20,0.)
    f.text(492,779,"주행 중",48,G)
    if t>=cue("07",2,.21):
        f.d.rectangle((1022,262,1829,697),fill=SLATE)
        scale=portion(t,cue("07",3,.38),2.2)
        wheel(f,1424,480,round(20+170*scale),32,-scale*4)
        f.text(1424,779,"장비 선택",48,Y)
    return f


def rims(t,grab):
    f=Frame("테두리는 몇 조각이면 될까요?", "LOD  ·  Level of Detail  ·  세부 수준")
    shrink=portion(t,cue("08",3,.34),2.5)
    for x,n,c in ((508,32,G),(1412,8,Y)):
        f.text(x,218,str(n)+"변",48,c)
        radius=round(226-213*shrink)
        if shrink<1:
            wheel(f,x,514,radius,n,-pi/3)
        else:
            street(f,x-403,284,x+403,639)
            car(f,x,626,13,-pi/3,n)
            if t>=cue("08",5,.64):
                mark(f,x+38,626,28,c)
                f.arrow(x+38,743,x+38,669,c,7)
    if shrink<1:
        f.note("바퀴의 지름과 색은 그대로 두고 외곽만 비교합니다.")
    else:
        f.note("지름 26픽셀에서 두 바퀴를 다시 보세요.")
    return f


def lod(t,grab):
    f=Frame("언제 단순한 모양으로 바꿀까요?","LOD 전환 예시  ·  가상 기준")
    # A scaled 16:9 viewport, not a measured engine threshold.
    u=portion(t,cue("09",4,.57)-.7,3.5)
    height=round(590-450*u)
    sides=32 if height>=216 else 8
    f.d.rectangle((87,190,1239,838),fill=SLATE)
    for m in range(1,10):
        y=190+round(648*m/10)
        f.line(97,y,1229,y,GRID,2)
    ruler(f,177,191,646,M)
    f.text(323,495,"100%",43,M)
    ruler(f,1094,449,130,Y)
    f.text(1100,681,"20%",41,Y)
    radius=round(height*.3)
    wheel(f,660,514,radius,sides,-pi/3)
    ruler(f,928,514-radius,radius*2,G)
    f.text(1528,256,"세로 1,080 px",44,M)
    f.text(1528,376,"20% = 216 px",47,Y)
    f.line(1309,462,1759,462,GRID,5)
    f.text(1528,564,f"지금 {height} px",49,G)
    f.text(1528,674,str(sides)+"변",53)
    if u==1:
        f.text(1528,789,"교체 순간도 확인",37,M)
    return f


def review(t,grab):
    f=Frame("들인 시간만큼 화면이 빨라졌을까요?", "검증 순서  ·  가상 예시")
    phase=clamp((t-1)/6)
    x=495
    radius=round(180-120*sin(pi*phase))
    wheel(f,x,463,radius,32 if radius>=94 else 8,-pi/3)
    f.text(x,747,"가까이  ↔  멀리",44,G)
    f.line(915,204,915,787,GRID,4)
    rows=(("두 모델을 준비",0),("같은 기기와 경로",cue("10",3,.36)),("프레임 시간 비교",cue("10",4,.52)))
    for j,(label,start) in enumerate(rows):
        y=275+165*j
        if t>=start:
            f.text(1049,y,f"0{j+1}",43,G)
            f.text(1149,y,label,46,WHITE,"l")
    if t>=cue("10",5,.69):
        f.text(1390,785,"변화가 작다면 다른 원인을 찾기",38,Y)
    return f


def car(f,x,y,r,angle,sides=32):
    def pt(a,b):
        return x+round(r*a),y+round(r*b)
    f.d.polygon([pt(a,b) for a,b in ((-4.8,-1.9),(-3.5,-2.2),(-2.6,-3.5),(1.4,-3.5),
                                           (3,-2.0),(4.8,-1.45),(4.8,-.20),(-4.8,-.20))],fill=Y)
    for shape in (((-2.35,-3.1),(-.65,-3.1),(-.65,-2.14),(-3.04,-2.14)),
                  ((-.28,-3.1),(1.26,-3.1),(2.36,-2.14),(-.28,-2.14))):
        f.d.polygon([pt(*p) for p in shape],fill=WINDOW)
    f.line(*pt(3.9,-1.1),*pt(4.75,-1.1),WHITE,max(1,round(r*.4)))
    f.line(*pt(-4.75,-1.1),*pt(-4.05,-1.1),R,max(1,round(r*.35)))
    for d in (-2.91,2.91):
        wheel(f,*pt(d,0),r,sides,angle)


def detail(t,grab):
    start=cue("11",4,.49)
    reveal=cue("11",5,.66)
    if t<start:
        f=Frame('배경 속 자동차의 바퀴, 보이나요?', '개발 일화  ·  설명용 재구성')
        street(f,85,184,1835,658)
        x=285+round(1350*t/max(.01,start))
        car(f,x,646,12,(x-285)/12)
        if t>=cue('11',2,.14):
            f.arrow(x,486,x,575,Y,8)
        f.note('작은 바퀴에 흰 점을 하나 찍었습니다.')
        return f
    phase=portion(t,reveal,.9)
    radius=round(10+40*phase)
    f=Frame("어느 차의 바퀴가 돌아갈까요?", "직접 그린 비교  ·  배경 자동차")
    moving=5*clamp((t-start)/max(.01,reveal-start))
    for j,road in enumerate((464,790)):
        centre=round(521+moving*175)
        centre=round(centre*(1-phase)+972*phase)
        street(f,85,181+326*j,1835,road)
        f.text(213,260+326*j,("위","아래")[j],44,M)
        # At full size the camera tracks the body. The white valve is the only moving detail.
        angle=0 if j==0 else 175*moving/10+max(0,t-reveal)*2.35
        car(f,centre,road-radius,radius,angle)
        if phase==1:
            f.text(1486,292+326*j,"고정" if j==0 else "회전",48,M if j==0 else G)
    f.text(960,849,"흰 점을 보세요." if phase>0 else "두 차는 같은 속도로 움직입니다.",37,WHITE)
    return f


def recap(t,grab):
    f=Frame("어디부터 공들일까요?","오늘의 정리")
    for x,stamp,label,col in ((86,EDGE,"자주 보는 곳",G),(683,CAPE,"크게 쓰는 순간",Y)):
        f.pic(x,249,555,312,grab("stage",stamp),(0,0,1920,1080))
        f.text(x+277,650,label,45,col)
    wheel(f,1555,404,118,8,-pi/3)
    f.text(1555,650,"아낀 시간 확인",45,BLUE)
    f.text(662,792,"슈퍼 스매시브라더스 얼티밋  ·  LongplayArchive",36,M)
    return f


SHOTS=(ledge,budget,sky,footing,camera,height,garage,rims,lod,review,detail,recap)


def render(scene,progress,grab):
    length=REFERENCE_SECONDS[scene]
    t=min(round(progress*length*60)/60,length-1/60)
    return SHOTS[int(scene)-1](t,grab).im
