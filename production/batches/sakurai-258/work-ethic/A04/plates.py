"""WE04 plates. Progress = local output frame / action frame count at 60 fps.
Only the named recordings carry game audio. A synthetic boxing diagram is
deliberately separate from both the Unity sword poses and the commercial games.
"""
from math import cos, sin, tau
from PIL import Image, ImageDraw
from early import BG, WHITE, M, G, Y, R, GRID, Frame, clamp

REFERENCE_SECONDS = dict(zip((f"{i:02}" for i in range(1,16)),
                             (16,16,15,17,16,17,16,14,18,18,16,18,16,19,10)))
CUE_FRAMES = {}
MIN_ACTION = {"01":600, "05":600, "07":360, "08":720, "09":240, "10":360, "15":480}
NAMES = {"goopy":"컵헤드", "margit":"엘든 링", "kraid":"메트로이드 드레드"}
SOUNDS = {"goopy":"goopyAudio", "margit":"margitAudio", "kraid":"kraid"}
DARK = "#15251f"
BLUE = "#99c2f6"


def cue(scene, n, u):
    points = CUE_FRAMES.get(scene, [])
    return points[n-1] if len(points)>=n else round(REFERENCE_SECONDS[scene]*60*u)


def ease(x):
    t=clamp(x)
    return t*t*(3-2*t)


def shots(scene):
    """(video key, plate in, out, file in) all in integer sixtieths."""
    count=round(REFERENCE_SECONDS[scene]*60)
    if count<MIN_ACTION.get(scene,0):
        raise ValueError(f"WE04/{scene} needs {MIN_ACTION[scene]} action frames")
    if scene=="01":
        # The two question marks appear around 19 seconds in the second excerpt.
        split=max(240,min(count-360,444,cue(scene,3,.35)-25))
        return (("goopy",0,split,24),("goopy",split,min(count,split+385),1110))
    if scene=="05":
        return (("margit",0,min(count,744),24),)
    if scene=="07":
        return (("goopy",0,min(count,600,cue(scene,5,.70)),1440),)
    if scene=="08":
        # Keep a single continuous climb. Floor, moving rail, then upper fire.
        stop=max(720,min(count-108,cue(scene,4,.70),1278))
        return (("kraid",0,stop,630),)
    if scene=="09":
        return (("kraid",0,min(count,450,max(240,cue(scene,3,.36))),1500),)
    if scene=="10":
        start=min(count-360,max(0,cue(scene,4,.53)-80))
        return (("margit",start,min(count,start+900),1050),)
    if scene=="15":
        return (("goopy",0,474,1128),)
    return ()


def audio_windows(scene):
    count=round(REFERENCE_SECONDS[scene]*60)
    return tuple((SOUNDS[k],a/count,b/count,x/60,(x+b-a)/60) for k,a,b,x in shots(scene))


def wide(src,k,headline,labels,index,t):
    """Live game area stays undistorted and the captions never hide the action."""
    f=Frame("","")
    f.d.rectangle((0,0,1920,889),fill=BG)
    f.im.paste(src.resize((1408,792),Image.Resampling.BILINEAR),(62,47))
    f.text(1692,125,NAMES[k],37,G)
    f.text(1692,206,headline,44,Y)
    for j,label in enumerate(labels):
        y=374+122*j
        c=Y if index==j else WHITE if index>j else M
        f.dot(1542,y,c,11,j!=index)
        f.text(1582,y,label,39,c,"l")
    f.line(1535,798,1850,798,GRID,5)
    f.line(1535,798,1535+315*t,798,Y,5)
    return f


def actual(scene,k,i,a,b,x,grab):
    t=(i-a+x)/60
    src=grab(k,t)
    if scene=="01":
        title="크기를 보세요"
        step=0 if a==0 else 1 if t<21 else 2
        labels=["처음 크기","물음표","몸집 변화"]
    elif scene=="05":
        title="구를 순간은?"
        step=0 if t<4.8 else 1 if t<8.8 else 2
        labels=["접근","몸의 움직임","무기"]
    elif scene=="07":
        title="반격할 틈은?"
        labels=["뛰어오를 때","땅에 닿을 때","그다음"]
        step=0 if t<26.7 else 1 if t<28 else 2
    elif scene in ("08","09"):
        title="공격 높이"
        labels=["아래쪽","함께 상승","머리 높이"]
        step=0 if t<15.45 else 1 if t<17.5 else 2
    elif scene=="10":
        title="겹치는 효과"
        labels=["인물","주변 불빛","동시에 볼 때"]
        step=0 if t<19.4 else 1 if t<22.8 else 2
    else:
        title="무엇을 지킬까?"
        labels=["재미 정하기","바로 공유","다시 시험"]
        step=int(i>=cue("15",2,.33))+int(i>=cue("15",3,.61))
    f=wide(src,k,title,labels,step,(i-a)/(b-a))
    if scene=="08":
        # Trace only the vertical travel in the margin. Camera scrolls after takeoff.
        y=670-318*ease((t-15.45)/2.05)
        f.line(33,352,33,670,GRID,5)
        f.line(33,y,33,670,Y,6)
        f.dot(33,y,Y,11)
        if 15.48<t<17.4:
            f.arrow(239,635,239,545-176*ease((t-15.5)/1.6),Y,6)
    if scene=="01" and 18.8<=t<20.72:
        f.dot(1016,475,Y,150,True)
    return f


def size_compare(grab,recap):
    f=Frame("피할 수 있는 자리가 달라질까?" if not recap else "다시 플레이해서 확인할 것","컵헤드  ·  같은 배율")
    for j,t in enumerate((5.1,22.5)):
        x=80+j*902
        f.text(x+426,226,("처음 크기","커진 뒤")[j],44,(G,Y)[j])
        f.im.paste(grab("goopy",t).resize((848,477),Image.Resampling.LANCZOS),(x,280))
        f.line(x+42,723,x+806,723,(G,Y)[j],4)
    f.note("피한 다음, 반격할 틈이 생겼나?" if recap else "크기 하나가 바뀌면 피하는 위치도 다시 보게 됩니다.")
    return f


def sword(f,grab,highlight):
    # Four genuine static pose samples. Treat the blade as a blade.
    src=grab("strike",.03)
    for j,(x,y,label) in enumerate(((384,345,"준비"),(1308,345,"접촉"),
                                    (384,677,"중간 반응"),(1308,677,"피격 자세"))):
        left=86+j*444
        patch=src.crop((x-164,y-128,x+164,y+112))
        f.im.paste(patch.resize((420,307),Image.Resampling.LANCZOS),(left,242))
        color=Y if j==highlight else M
        f.line(left,564,left+420,564,color,6)
        f.text(left+210,626,label,43,color)
    f.note("사양  ·  동작과 판정이 언제 일어날지 정한 약속")
    return f


def glove(f,x,y,scale=1):
    """Side-view symbolic glove, pointing to the right."""
    def box(a,b,c,d):
        return (x+a*scale,y+b*scale,x+c*scale,y+d*scale)
    f.d.rounded_rectangle(box(-75,-22,-26,24),radius=5,fill="#943932")
    f.d.rounded_rectangle(box(-42,-43,45,35),radius=round(25*scale),fill=R)
    f.d.rounded_rectangle(box(-65,6,-8,38),radius=round(12*scale),fill="#de6758")
    f.line(x-24*scale,y-28*scale,x+13*scale,y-28*scale,WHITE,4)


def punch_pair(f,x,y,fist,hurt,scale=1):
    contact=x+138*scale
    center=x+184*scale
    if hurt and not fist:
        center+=26*scale
    f.d.ellipse((center-46*scale,y-46*scale,center+46*scale,y+46*scale),fill=BLUE)
    f.dot(center-20*scale,y-9*scale,BG,5)
    glove(f,x+(93 if fist else -49)*scale,y,scale)
    if hurt:
        for n in (-1,0,1):
            f.line(contact+12*scale,y+n*14*scale,contact-17*scale,y+n*36*scale,Y,6)


def windup(scene,u,hit,grab):
    if hit(4,.59):
        return sword(Frame("완성한 동작에서 바꿀 곳","Unity  ·  검격 시연"),grab,
                     min(3,max(0,int((u-.55)*9))))
    f=Frame("주먹을 조금 더 오래 보여 주세요","가상 개발 사례")
    delay=213*ease((u-.27)/.17)
    for j in range(2):
        y=332+j*280
        f.text(98,y,("기존","요청")[j],47,(G,Y)[j],"l")
        f.line(410,y,1720,y,GRID,7)
        end=1075+(delay if j else 0)
        f.line(410,y,end,y,(G,Y)[j],10)
        f.text(707,y-69,"주먹을 당기는 중",40)
        glove(f,410,y,.9)
        f.dot(end,y,WHITE,15)
        f.text(end,y+78,"접촉",37)
    f.note("사양  ·  게임이 어떻게 작동할지 정한 약속")
    return f


def mismatch(u,hit):
    f=Frame("주먹과 피격 판정이 어긋나면","가상 사례  ·  같은 시각 비교")
    for j,label in enumerate(("당기기","더 기다리기","기존 판정 시점","새 접촉 시점")):
        cx=473+388*j
        color=Y if j==2 else M
        f.text(cx,224,label,39,color)
        if j==2 and hit(2,.24):
            f.d.rectangle((cx-191,286,cx+184,785),outline=Y,width=4)
        if j==min(3,int(4*u)):
            f.line(cx-115,268,cx+115,268,G,6)
        for h in (0,1):
            y=385+279*h
            old=h==1 and j==2 and hit(2,.24)
            late = h==1 and j==3 and hit(2,.24)
            punch_pair(f,cx-52,y,j>=3,(j>=3 and not late) or old,.85)
            word="먼저 피격" if old else "뒤늦은 접촉" if late else "접촉" if j==3 else "대기"
            f.text(cx,y+88,word,36,R if old else WHITE)
    f.text(92,390,"함께 수정",40,G,"l")
    f.text(92,665,"동작만 수정",36,R,"l")
    f.note("판정을 옮기지 않으면 닿기 전에 상대가 반응합니다." if hit(3,.37) else "세 번째 칸에서 상대가 어떻게 반응하는지 보세요.")
    return f

def downstream(u,hit):
    f=Frame("처음 끝낸 일도 다시 돌아옵니다","가상 사례  ·  작업 순서")
    for j,(k,name) in enumerate(((1,"판정"),(2,"소리"),(3,"재시험"))):
        x=136+574*j
        active=hit(k,.19*j)
        if active:
            f.d.rectangle((x,236,x+493,412),fill=DARK)
            f.text(x+247,323,name,53,WHITE)
            if j:f.arrow(x-78,323,x-16,323,G)
    f.text(116,596,"이번 주",44,M,"l")
    f.line(343,596,1750,596,GRID,5)
    delay=round(ease((u-.55)/.20)*492)
    if delay>1:
        f.line(740,596,740+delay,596,R,28)
        if delay>280:f.text(742+delay/2,676,"추가 작업",38,R)
    f.line(746+delay,596,1146+delay,596,G,28)
    f.text(946+delay,526,"다음 적",39,G)
    f.note("다른 일을 시작할 수 있는 시간도 밀립니다." if hit(5,.68) else "한 번의 변경에 누가 다시 모일까요?")
    return f


def roll(grab):
    f=Frame("어느 순간 구르고 싶었나요?","엘든 링  ·  정지 화면")
    for j,(t,label) in enumerate(((2.7,"가까워질 때"),(7.5,"몸이 움직일 때"),(10,"무기가 보일 때"))):
        x=86+590*j
        f.pic(x,223,560,442,grab("margit",t),(338,24,1606,1025))
        f.text(x+280,728,label,42,WHITE)
    return f


def wait_graph(u,hit,grab):
    f=Frame("‘잠깐 기다린다’는 어떤 움직임일까?","가상 사례  ·  이동 거리")
    f.pic(96,245,543,419,grab("margit",7.5),(342,46,1638,1046))
    f.text(366,730,"엘든 링  ·  동작 관찰",35,M)
    f.arrow(822,741,822,275,M,5)
    f.arrow(822,741,1764,741,M,5)
    f.text(827,219,"이동 거리",38,M)
    f.text(1740,803,"시간",36,M)
    t=(u*3)%1
    for j in (0,1):
        if j and not hit(3,.33):continue
        color=(G,Y)[j]
        pts=((843,676),(1060,498),(1455,498-103*j),(1690,259))
        for a,b in zip(pts,pts[1:]):f.line(*a,*b,color,6)
        p=min(2,int(t*3));r=3*t-p
        x,y=pts[p];a,b=pts[p+1]
        f.dot(x+r*(a-x),y+r*(b-y),color,14)
        f.text(1238,575 if not j else 347,"멈추기" if not j else "천천히 이동",40,color)
    return f


def counter(u,hit,grab):
    f=Frame("처음부터 시험할 재미","가상 보스  ·  플레이 테스트")
    f.pic(90,222,670,377,grab("goopy",29.8),(0,0,1920,1080))
    f.text(425,663,"컵헤드  ·  전투 관찰",37,M)
    for j,label in enumerate(("예고 읽기","피하기","반격하기")):
        x=967+325*j
        f.dot(x,397,(M,G,Y)[j],119,True)
        f.text(x,398,label,41)
        if j:f.arrow(x-191,397,x-133,397,G)
    if hit(5,.69):
        for j in range(10):
            x=875+j*88
            f.dot(x,629,R if u>.86 else G,23)
            f.text(x,702,str(j+1),30,M)
        f.note("한 번씩만 다시 봐도 열 번입니다.")
    return f


def heights(grab):
    f=Frame("공격하는 높이가 달라집니다","메트로이드 드레드")
    for j,t in enumerate((10.5,19)):
        x=90+j*900
        f.text(x+420,232,("아래쪽 약점","올라간 뒤 머리")[j],45,(G,Y)[j])
        f.im.paste(grab("kraid",t).resize((840,473),Image.Resampling.BILINEAR),(x,289))
        cx=x+(507 if not j else 536)
        cy=289+(290 if not j else 216)
        f.dot(cx,cy,(G,Y)[j],58,True)
    f.note("머리 위치가 바뀐다면, 누가 알아야 할까요?")
    return f


def dependency(u,hit,grab):
    f=Frame("머리의 위치를 바꾼다면?","가상 변경  ·  참고 화면은 메트로이드 드레드")
    f.im.paste(grab("kraid",27.5).resize((796,448),Image.Resampling.BILINEAR),(95,271))
    f.dot(550,518,Y,74,True)
    for k in range(0,360,30):
        f.d.arc((476,289,624,437),k,k+16,G,6)
    f.arrow(668,518,668,518-155*ease((u-.26)/.24),G,6)
    for j,label in enumerate(("모델의 높이","동작과 목표 위치","피격 효과","플레이 테스트")):
        y=276+j*145
        color=Y if hit(5,.7) and j==3 else WHITE
        f.dot(1069,y,color,13)
        f.text(1138,y,label,43,color,"l")
        if j: f.arrow(1069,y-113,1069,y-34,G,6)
    if hit(5,.68):
        f.line(1602,711,1770,711,R,6);f.line(1770,711,1770,276,R,6)
        f.arrow(1770,276,1550,276,R,6)
        f.text(1632,494,"재작업",39,R)
    return f


def effects(u,hit):
    f=Frame("한 지점을 기준으로 맞춘다면","가상 사례  ·  소리와 효과")
    cx=932+round(295*ease((u-.12)/.34))
    for j,word in enumerate(("접촉","소리","불꽃")):
        y=285+j*193
        f.text(128,y,word,44,WHITE,"l")
        f.line(452,y,1729,y,GRID,7)
        f.dot(cx,y,(Y,G,R)[j],16)
    f.line(cx,232,cx,729,WHITE,4)
    for j in range(9 if hit(5,.72) else 24):
        a=j*tau*.618
        r=(50+61*(1+sin(j+u*35))*.5)
        f.line(cx+r*cos(a),671+r*sin(a),cx+(r+22)*cos(a),671+(r+22)*sin(a),Y,6)
    f.note("한 번 이동하면 세 신호가 함께 움직입니다." if not hit(5,.7) else "불꽃을 줄인 뒤에도 충격이 전해지는지 확인합니다.")
    return f


def double(u,hit):
    f=Frame("두 번째 주먹에서만 어긋납니다","가상 사례  ·  효과음 담당의 발견")
    for j,label in enumerate(("첫 번째 주먹","두 번째 주먹")):
        x=495+905*j
        f.text(x,250,label,48,(G,Y)[j])
        punch_pair(f,x-108,484,j==0,True,1.97)
        f.line(x-320,668,x+320,668,GRID,6)
        f.dot(x+151,668,G,12)
        f.text(x+151,734,"접촉",38,G)
        f.dot(x+151-297*j,668,Y,12)
        f.text(x+151-297*j,609,"소리",38,Y)
        cursor=x-320+640*((u*3)%1)
        f.line(cursor,637,cursor,698,M,3)
    if hit(5,.70):f.note("내일은 화면 흔들림까지 잘못된 소리를 따라갑니다.")
    return f


def report(u,hit):
    f=Frame("지금 본 것부터 알려 주세요","가상 사례  ·  재현 기록")
    punch_pair(f,377,430,False,True,1.92)
    f.text(486,681,"접촉 전 피격",46,R)
    for j,(title,detail) in enumerate((("동작","둘째 주먹"),("조건","같은 거리에서 재현"),("비교","첫 주먹은 정상"),("원인","확인 중"))):
        if not hit((2,3,4,4)[j],(.14,.30,.48,.54)[j]): continue
        y=264+145*j
        f.line(929,y+66,1751,y+66,GRID,3)
        f.text(936,y,title,37,M,"l");f.text(1192,y,detail,44,Y if j==3 else WHITE,"l")
    return f


def options(u,hit):
    f=Frame("어디까지 고칠까요?","가상 사례  ·  세 가지 선택")
    for j,(title,label) in enumerate((("어제 상태","회피가 여전히 어려움"),("두 번째만","다른 공격은 따로 확인"),("접촉 기준","앞으로 함께 이동"))):
        if j and not hit((2,4,5)[j],(.09,.46,.66)[j]):continue
        y=310+200*j
        t=.23 if not j else .58 if j==1 else .42+.25*ease((u-.70)/.24)
        f.text(116,y,title,44,WHITE,"l")
        f.line(472,y,1191,y,GRID,6)
        x=472+719*t
        f.line(x,y-66,x,y+66,(M,Y,G)[j],5)
        for w,dy in (("접촉",-49),("판정",0),("소리",49)):
            f.dot(x,y+dy,(M,Y,G)[j],10)
            f.text(x+34,y+dy,w,30,M,"l")
        f.text(1304,y,label,41,(M,Y,G)[j],"l")
    return f


def test_plan(u,hit):
    f=Frame("피한 뒤 반격까지 가능한가요?","가상 사례  ·  다음 테스트")
    for j,name in enumerate(("바로 앞","한 걸음 뒤")):
        y=353+296*j
        f.text(118,y,name,48,WHITE,"l")
        f.line(470,y+66,1670,y+66,GRID,6)
        glove(f,653,y,1.35)
        cx=830+j*327
        f.dot(cx,y,BLUE,43,True)
        if hit(4,.54):
            f.arrow(cx+68,y,cx+287,y,G,9)
            f.text(cx+153,y-88,"피하기",39,G)
            f.arrow(cx+244,y+139,735,y+139,Y,8)
            f.text(892,y+190,"반격?",37,Y)
    return f


def render(scene,progress,grab):
    count=round(REFERENCE_SECONDS[scene]*60)
    i=max(0,min(count-1,round(progress*count)))
    hit=lambda n,t: i>=cue(scene,n,t)
    for k,a,b,x in shots(scene):
        if a<=i<b:
            return actual(scene,k,i,a,b,x,grab).im
    u=clamp(progress)
    if scene in ("01","15"): return size_compare(grab,scene=="15").im
    if scene=="02":return windup(scene,u,hit,grab).im
    if scene=="03":return mismatch(u,hit).im
    if scene=="04":return downstream(u,hit).im
    if scene=="05":return roll(grab).im
    if scene=="06":return wait_graph(u,hit,grab).im
    if scene=="07":return counter(u,hit,grab).im
    if scene=="08":return heights(grab).im
    if scene=="09":return dependency(u,hit,grab).im
    if scene=="10":return effects(u,hit).im
    if scene=="11":return double(u,hit).im
    if scene=="12":return report(u,hit).im
    if scene=="13":return options(u,hit).im
    if scene=="14":return test_plan(u,hit).im
    raise ValueError(scene)
