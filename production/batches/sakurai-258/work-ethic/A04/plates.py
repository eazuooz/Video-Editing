"""WE04 plates. Progress = local output frame / action frame count at 60 fps.
Only the named recordings carry game audio. Unreal supplies the original
punches. The demonstration target and collision signals are editorial aids.
"""
from math import cos, sin, tau
from PIL import Image, ImageDraw
from early import BG, WHITE, M, G, Y, R, GRID, Frame, clamp

REFERENCE_SECONDS = dict(zip((f"{i:02}" for i in range(1,16)),
                             (16,16,15,17,16,17,16,14,18,18,16,18,16,19,10)))
CUE_FRAMES = {}
MIN_ACTION = {"01":600, "05":720, "07":360, "08":720, "09":240, "10":360, "15":480}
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
        # The question marks appear around 19 seconds in the second excerpt.
        split=max(240,min(count-360,444,cue(scene,3,.35)-25))
        return (("goopy",0,split,24),("goopy",split,min(count,split+385),1110))
    if scene=="05":
        # Let the question land before the first blow. Then replay the
        # same windup, not an unrelated attack later in the battle.
        start=min(count-594, max(60, cue("05",2,.19)))
        return (("margit",start,start+294,24),("margit",start+294,start+474,180))
    if scene=="07":
        return (("goopy",0,min(count,600,cue(scene,5,.70)),1440),)
    if scene=="08":
        # Keep a single continuous climb. Floor, moving rail, then upper fire.
        stop=max(588,min(count-216,cue(scene,4,.70),1278))
        return (("kraid",0,stop,630),)
    if scene=="09":
        return (("kraid",0,min(count,450,max(240,cue(scene,3,.36))),1500),)
    if scene=="10":
        start=min(count-360,max(0,cue(scene,4,.53)-80))
        return (("margit",start,min(count,start+900),1050),)
    if scene=="15":
        return (("goopy",0,474,1128),)
    return ()


def pace(scene,source_start):
    return .5 if scene=="05" and source_start==180 else 1


def audio_windows(scene):
    count=round(REFERENCE_SECONDS[scene]*60)
    return tuple((SOUNDS[k],a/count,b/count,x/60,(x+(b-a)*pace(scene,x))/60) for k,a,b,x in shots(scene))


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
    t=(x+(i-a)*pace(scene,x))/60
    src=grab(k,t)
    if scene=="01":
        title="크기를 보세요"
        step=0 if a==0 else 1 if t<20.5 else 2
        labels=["처음 크기","물음표","몸집 변화"]
    elif scene=="05":
        title="구를 순간은?" if x==24 else "다시 · 0.5배속"
        step=0 if t<3.30 else 1 if t<4.17 else 2
        labels=["접근","무기를 들 때","내려칠 때"]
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
    if scene=="01" and 18.55<=t<20.35:
        f.dot(1016,421,Y,191,True)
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


# The left mannequin is the 1.0x native performance. The practice pad and
# collision times belong to this lesson, not to the source animation.
FIRST, SECOND, DELAY = 32, 58, 12
PAD_X = 655


def fighter(f, grab, x, y, tick, delayed=False, early=False):
    # Delay the second windup with a hold at 49. Leave camera, limbs and
    # the rest of the photographed motion unchanged.
    n = tick - (min(DELAY, max(0, tick-49)) if delayed else 0)
    assert 0 <= n < 84
    f.im.paste(grab("combo", n/60).crop((177, 175, 907, 623)), (x,y))
    second = SECOND + (DELAY if delayed and not early else 0)
    age = tick - (second if tick>=second else FIRST)
    active = 0 <= age < 16
    wrong = early and tick>=second
    color = "#c24531" if wrong else "#11725d"
    line = x + PAD_X-177
    recoil = round(98 * sin(tau*age/32)) if active else 0
    for dy in range(14,410,22):
        f.line(line, y+dy, line, y+dy+10, "#506065", 3)
    a = line + recoil
    f.d.rounded_rectangle((a,y+92,a+110,y+242),radius=22,fill=color if active else "#34587a")
    f.d.rectangle((a+20,y+242,a+90,y+261),fill=DARK)
    f.d.rounded_rectangle((a+4,y+258,a+106,y+447),radius=30,fill="#456787")
    f.line(a+17,y+153,a+37,y+153,WHITE,7)
    f.line(a+63,y+153,a+83,y+153,WHITE,7)
    if active and recoil>36:
        f.arrow(line+3,y+114,a-3,y+114,color,6)


def punches(f,grab,left,right,tick,change_left,wrong_right):
    for j,(title,late) in enumerate(((left,change_left),(right,True))):
        x=133+j*924
        f.text(x+365,222,title,46,G if not j else Y)
        fighter(f,grab,x,282,tick,late,wrong_right and j==1)
    return f


def windup(i,grab):
    # Three real-time passes of the same pair of punches before the comparison.
    if i<252:
        f=Frame("어느 손부터 나갈까요?", "언리얼 시연  ·  가상 표적")
        tick=i%84
        fighter(f,grab,154,265,tick)
        f.text(1362,327,"기본 속도   "+str(i//84+1)+" / 3",55,G)
        for j,(n,label) in enumerate(((FIRST,"첫 주먹"),(SECOND,"두 번째 주먹"))):
            x=1180+j*365
            color=Y if tick>=n else M
            f.dot(x,497,color,14,tick<n)
            f.text(x,580,label,43,color)
        f.note("점선까지 손이 나오는 순간을 보세요.")
        return f
    f=Frame("두 번째 주먹을 조금 늦춘다면?", "언리얼 시연  ·  1/4배속 후 정지")
    tick=min(65,24+(i-252)//4)
    if i>=max(440,cue("02",4,.59)):
        tick=min(78,65+(i-max(440,cue("02",4,.59)))//5)
    punches(f,grab,"기존 동작","준비를 0.2초 더 길게",tick,False,False)
    if i>=cue("02",5,.69):
        f.note("사양  ·  게임이 어떻게 작동할지 정한 약속")
    else:
        f.note("오른쪽은 두 번째 주먹을 내기 전에 12프레임 더 기다립니다.")
    return f


def mismatch(i,grab):
    # At 60fps, twelve frames buy only 0.2s. Run through the difference
    # at a quarter speed and freeze before the new contact point.
    freeze = max(156,cue("03",2,.24)+48)
    release = max(freeze+60,cue("03",4,.54)+55)
    tick = max(24,65-max(0,freeze-i)//4) if i<release else min(76,65+(i-release)//5)
    f=Frame("두 번째 주먹과 피격 판정", "언리얼 시연  ·  가상 판정  ·  느리게 보기")
    punches(f,grab,"동작과 판정을 함께 수정","동작만 수정",tick,True,True)
    if tick<58:
        f.note("양쪽 모두 두 번째 준비 자세를 0.2초 늘렸습니다.")
    elif tick<70:
        f.note("오른쪽 표적은 주먹이 닿기도 전에 밀립니다." if i>=cue("03",3,.37)
               else "같은 순간에 멈춰서 두 표적을 보세요.")
    else:
        f.note("왼쪽은 주먹이 점선에 닿을 때 표적이 반응합니다.")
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


def roll(i,grab):
    if i<shots("05")[0][1]:
        f=Frame("피할 시간은 몇 초면 될까요?", "엘든 링  ·  공격 직전")
        f.pic(143,187,1120,630,grab("margit",.4),(0,0,1920,1080))
        f.text(1567,422,"언제 구를지",52,G)
        f.text(1567,518,"골라 보세요",52,G)
        return f
    f=Frame("어느 순간 구르고 싶었나요?","엘든 링  ·  정지 화면")
    for j,(t,label) in enumerate(((2.7,"가까워질 때"),(3.49,"무기를 들 때"),(4.30,"내려칠 때"))):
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


def heights(frame,grab):
    elapsed=frame-shots("08")[0][2]
    f=Frame("공격하는 높이가 달라집니다","메트로이드 드레드  ·  "+("0.5배속" if elapsed<144 else "정지 비교"))
    # Each side advances by the same 72 source frames before the targets settle.
    for j,start in enumerate((10.5,18.0)):
        t=start+min(144,elapsed)/120
        x=90+j*900
        f.text(x+420,232,("아래쪽 약점","올라간 뒤 머리")[j],45,(G,Y)[j])
        f.im.paste(grab("kraid",t).resize((840,473),Image.Resampling.BILINEAR),(x,289))
        cx=x+(501 if not j else 516)
        cy=289+(246 if not j else 228)
        if elapsed>=144:
            radius=58+round(22*(1-ease((elapsed-144)/14)))
            f.dot(cx,cy,(G,Y)[j],radius,True)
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


def double(i,u,hit,grab):
    if i<cue("11",4,.55):
        f=Frame("소리를 붙이다가 발견한 차이","언리얼 시연  ·  가상 판정 정지 화면")
        for j,(tick,label) in enumerate(((32,"첫 주먹  ·  닿을 때 반응"),(65,"두 번째  ·  닿기 전에 반응"))):
            x=133+924*j
            f.text(x+365,222,label,44,(G,Y)[j])
            fighter(f,grab,x,282,tick,True,True)
        f.note("같은 공격을 맞는 쪽에서 한번 보세요.")
        return f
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
    if scene=="02":return windup(i,grab).im
    if scene=="03":return mismatch(i,grab).im
    if scene=="04":return downstream(u,hit).im
    if scene=="05":return roll(i,grab).im
    if scene=="06":return wait_graph(u,hit,grab).im
    if scene=="07":return counter(u,hit,grab).im
    if scene=="08":return heights(i,grab).im
    if scene=="09":return dependency(u,hit,grab).im
    if scene=="10":return effects(u,hit).im
    if scene=="11":return double(i,u,hit,grab).im
    if scene=="12":return report(u,hit).im
    if scene=="13":return options(u,hit).im
    if scene=="14":return test_plan(u,hit).im
    raise ValueError(scene)
