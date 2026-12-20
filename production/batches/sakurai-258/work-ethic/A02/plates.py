"""WE02. Pitch the same jump twice, then demonstrate the one extra input.

Load with sakurai-258 on PYTHONPATH. Fill REFERENCE_SECONDS with final plate
durations (frames / 60) before reading audio_windows or rendering. Progress is
local output frame / plate frame count. All clips use their own local clock.
"""
from early import BG, G, GRID, M, WHITE, Y, Frame, clamp
from PIL import Image


CUE_FRAMES = {}
REFERENCE_SECONDS = {"01":14, "02":15, "03":12, "04":10, "05":13, "06":12, "07":16, "08":15, "09":10}
BRIDGE = "첫 징검돌에 자동 점프를 넣읍시다."
QUESTION = "점프 버튼은 언제 가르칠까?"


def audio_windows(scene):
    if scene != "01":
        return ()
    duration = REFERENCE_SECONDS[scene]
    return (("ocarina", 0., 4.8/duration, 93., 97.8),
            ("ocarina", 4.8/duration, 10./duration, 260., 265.2))


def glide(u, start, end):
    x = clamp((u-start)/(end-start))
    return x*x*(3-2*x)


def opening(u, grab):
    second = REFERENCE_SECONDS["01"]*u
    if second < 10:
        f = Frame("","")
        f.d.rectangle((0,0,1919,889), fill=BG)
        src = grab("ocarina",93+second if second<4.8 else 260+second-4.8)
        f.im.paste(src.resize((1176,882), Image.Resampling.BILINEAR),(372,4))
        f.text(186,130,"젤다의 전설",45,Y)
        f.text(186,196,"시간의 오카리나",39,WHITE)
        f.text(186,264,"닌텐도 64",34,M)
        if second>=4.8:
            f.text(1734,373,"발판 끝에서",43,G)
            f.text(1734,449,"자동 점프",51,Y)
        return f
    f=Frame("이 동작을 우리 게임에 넣는다면?","징검돌  ·  정지 화면")
    for i, (t,label) in enumerate(((263.3,"다음 돌로 뛰기"),(264.1,"착지하기"))):
        x=96+i*880
        f.im.paste(grab("ocarina",t).resize((848,636),Image.Resampling.BILINEAR),(x,166))
        # The live camera follows the jump. Annotate the stills at the
        # take-off edge and the touched stone, avoiding the moving feet.
        a,b,yy=((132,214,209),(151,202,181))[i]
        for color,weight in ((BG,14),((G,Y)[i],7)):
            f.line(x+round(a*848/360),166+round(yy*636/270),
                   x+round(b*848/360),166+round(yy*636/270),color,weight)
        f.text(x+424,847,label,45,(G,Y)[i])
    return f


def player(f, src, x, right=False):
    # Retain the entire jump from the apex down through the platform. The
    # original labels sit outside the crop. Both sides have identical scale.
    left=1035 if right else 244
    f.pic(x,381,780,456,src,(left,358,left+640,732))


def cue(scene, number, fallback):
    starts=CUE_FRAMES.get(scene,())
    return starts[number-1]/(60*REFERENCE_SECONDS[scene]) if len(starts)>=number else fallback


def meeting(u,grab):
    f=Frame("우리 게임 기획 회의","장면으로 설명하기")
    # Start with the player's view, then put the question beside the prototype.
    question=cue("02",2,.26)
    compare=cue("02",4,.61)
    if u<compare:
        first=u<question
        f.text(510,247,"플레이어가 본 동작",49,G)
        f.text(1410,247,"우리 게임의 첫 구간",49,Y)
        f.pic(116,324,788,460,grab("ocarina",94.5),(0,120,1440,960))
        src=grab("jump",120/60)
        f.pic(1016,324,788,460,src,(244,358,884,732))
        f.arrow(915,558,1005,558,Y,7)
        f.text(960,839,"팀원은 무엇을 만들까요?" if first else "친구에게 어디를 봐 달라고 할까요?",44)
        if u>=cue("02",3,.44):
            f.line(1466,786,1754,786,G,7)
    else:
        f.text(960,256,"같은 제안을 두 번 들어 보세요",54,Y)
        for j,(i,name) in enumerate(((120,"출발"),(235,"점프"),(300,"착지"))):
            x=94+584*j
            f.pic(x,342,560,327,grab("jump",i/60),(244,358,884,732))
            f.text(x+280,725,name,43,M)
        if u>=cue("02",5,.77):
            f.text(960,835,"언제부터 이 장면이 떠올랐나요?",47,G)
    return f


def proposal(scene,u,grab):
    if scene=="02":
        return meeting(u,grab)
    before=scene=="03"
    f=Frame("첫 번째 발표" if before else "두 번째 발표","같은 징검돌  ·  다른 설명 순서")
    duration=REFERENCE_SECONDS[scene]
    if before:
        script=[("첫 구간",0),("돌 간격을 좁힐까?",cue(scene,2,.22)),
                ("점프 버튼은 언제?",cue(scene,4,.48)),("자동 점프",cue(scene,5,.75))]
    else:
        script=[("첫 구간",0),("자동 점프",cue(scene,2,.13)),
                ("앞으로 밀면",cue(scene,3,.43)),("다음 돌로 건너기",cue(scene,4,.79))]
    active=sum(u>=edge for _,edge in script)-1
    # No input data is added to the original game. Animated annotations stay
    # on the separate Unity take and track the presenter's actual wording.
    start=max(0,min(script[2][1],1-200/(60*duration)))
    k=120 if before else 120+min(199,max(0,round(60*duration*(u-start))))
    src=grab("jump",k/60)
    x,y=100,272
    f.pic(x,y,976,570,src,(244,358,884,732))
    if before and active==1:
        f.arrow(586,736,505,736,Y,7)
        f.arrow(586,736,674,736,Y,7)
        f.line(492,772,492,825,Y,6)
        f.line(687,772,687,825,Y,6)
    elif before and active==2:
        f.text(755,421,"점프",51,Y)
        f.d.rounded_rectangle((616,354,894,488),radius=12,outline=Y,width=6)
        f.text(933,420,"?",64,Y)
    elif active>0:
        f.text(588,208,"첫 징검돌에 자동 점프를 넣읍시다.",47,Y)
        if not before and k>=125:
            f.arrow(474,744,536+round(165*clamp((k-125)/72)),744,G,7)
    f.line(1153,232,1153,819,GRID,3)
    for j,(label,edge) in enumerate(script):
        if u<edge:break
        yy=282+146*j
        if j:f.line(1254,yy-123,1254,yy-22,GRID,6)
        color=Y if label=="자동 점프" else G if j==active else M
        f.dot(1254,yy,color,14 if j==active else 9)
        f.text(1300,yy,label,49 if j==active else 43,color,"l")
    return f


def order(u):
    # This is sentence order. No stopwatch or estimated audience response time.
    f=Frame("자동 점프를 처음 꺼낸 순간","발표 문장 순서")
    for row,(y,terms) in enumerate(((317,("돌 간격","버튼을 가르칠 때","자동 점프")),
                                    (557,("자동 점프","앞으로 밀기","건너기")))):
        if row and u<cue("05",2,.24):
            continue
        f.text(100,y,("첫 번째","두 번째")[row],46,M,"l")
        for col,label in enumerate(terms):
            x=538+478*col
            key=label=="자동 점프"
            f.text(x,y,label,56 if key else 44,Y if key else WHITE)
            if key:
                f.line(x-128,y+62,x+128,y+62,Y,8)
            if col<2:
                f.arrow(x+186,y,x+274,y,M,5)
    if u>=cue("05",3,.56):
        f.line(1494,389,1494,432,Y,6)
        f.line(1494,432,538,432,Y,6)
        f.arrow(538,432,538,500,Y,6)
    if u>=cue("05",4,.78):
        f.text(960,785,QUESTION,56,G)
    return f


def pair(src, title, tag, labels, mark=False):
    f=Frame(title,tag)
    f.line(960,185,960,863,GRID,3)
    for i,(cx,box) in enumerate(((522,(302,292,658,358)),
                                 (1398,(1222,292,1638,358)))):
        f.text(cx,205,labels[i],46,(G,Y)[i])
        # 350×60 and 190×60 native buttons reproduced at exactly 2×.
        w=2*(box[2]-box[0])
        f.pic(cx-w//2,252,w,132,src,box)
        player(f,src,cx-390,i==1)
    if mark:
        f.d.rectangle((1418,242,1820,394),outline=Y,width=6)
    return f


def compare(scene,u,grab):
    count=round(60*REFERENCE_SECONDS[scene])
    out=min(count-1,round(u*count))
    labels=("방향만","방향 + 점프")
    if scene=="06":
        if count<600:
            raise ValueError("WE02/06 requires ten seconds for three complete jumps.")
        start=min(84,(count-600)//2)
        step=max(0,min(599,out-start))
        k=120+step%200
        title=QUESTION if step<200 else "손은 뭘 했을까요?"
        tag=f"조작 시연  ·  기본 속도  {step//200+1}/3"
        mark=step>=400 and 176<=k<=241
    elif scene=="07":
        if count<252:
            raise ValueError("WE02/07 requires a full half-speed pass plus a pause.")
        # 175..203 at two output frames each, then hold the real frame 204.
        # Resume on 205 so the light goes out at 211, then land at 300.
        resume=min(count-192,max(60,round(count*.30)))
        paused=58<=out<resume
        k=175+out//2 if out<58 else 204 if paused else min(300,205+(out-resume)//2)
        tag="조작 시연  ·  정지" if paused or k==300 else "조작 시연  ·  0.5배속"
        title="버튼이 켜지는 순간" if k<300 else QUESTION
        mark=199<=k<=210
        if k==300 and u>=cue("07",4,.64):
            right=u>=cue("07",5,.81)
            f=Frame("첫 구간을 이렇게 나누면 어떨까요?", "같은 시연으로 만든 기획안")
            for side,(cx,label) in enumerate(((522,"첫 돌에서 방향만"),(1398,"다음 돌은 직접 점프"))):
                if side and not right: break
                p=grab("jump",204/60)
                f.text(cx,209,label,49,Y if side else G)
                box=(1222,292,1638,358) if side else (302,292,658,358)
                f.pic(cx-(box[2]-box[0]),252,2*(box[2]-box[0]),132,p,box)
                player(f,p,cx-390,side)
            if right:f.arrow(902,592,1018,592,Y,8)
            return f
    else:
        k=120+min(199,max(0,out-round(count*.34)))
        title=BRIDGE if k<319 else QUESTION
        tag="발표 한 장"
        mark=False
    return pair(grab("jump",k/60),title,tag,labels,mark)


def gaps(u,grab):
    f=Frame("돌 간격을 다시 얘기할 때","구간 설계안")
    start=cue("08",3,.44)
    right=round(1510-158*glide(u,start,start+.13))
    for cx in (348,882,right):
        f.d.rectangle((cx-126,577,cx+126,670),fill=GRID)
        f.line(cx-126,577,cx+126,577,M,8)
    if u<cue("08",4,.70):
        f.text(615,311,"자동 점프",48,G)
        f.text((882+right)//2,311,"직접 점프",48,Y)
        f.arrow(476,460,748,460,G,7)
        mid=(right+882)//2
        f.arrow(mid,605,1025,605,Y,7)
        f.arrow(mid,605,right-143,605,Y,7)
        f.text(mid,478,"돌 간격",46,Y)
        if u>.2:
            f.note("여기서 자꾸 물에 빠진다면?" if u<start else "직접 뛰는 구간만 조금 좁혀 봅니다.")
    else:
        f.text(960,258,"처음 점프를 누른 곳을 보여 줄래?",58)
        if u>=cue("08",5,.8):
            f.d.rectangle((0,351,1919,884),fill=BG)
            for j,k in enumerate((165,204,300)):
                left=94+584*j
                frame=grab("jump",k/60)
                f.pic(left,382,560,327,frame,(1035,358,1675,732))
                f.text(left+280,784,("다가갈 때","뛸 때","착지할 때")[j],46,M)
    return f


def render(scene,progress,grab):
    u=clamp(progress)
    if scene=="01": return opening(u,grab).im
    if scene in ("02","03","04"): return proposal(scene,u,grab).im
    if scene=="05": return order(u).im
    if scene in ("06","07","09"): return compare(scene,u,grab).im
    if scene=="08": return gaps(u,grab).im
    raise KeyError(scene)
