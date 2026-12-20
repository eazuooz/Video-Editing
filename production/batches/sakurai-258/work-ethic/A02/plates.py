"""WE02. Pitch the same jump twice, then demonstrate the one extra input.

Load with sakurai-258 on PYTHONPATH. Fill REFERENCE_SECONDS with final plate
durations (frames / 60) before reading audio_windows or rendering. Progress is
local output frame / plate frame count. All clips use their own local clock.
"""
from early import BG, G, GRID, M, WHITE, Y, Frame, clamp
from PIL import Image


REFERENCE_SECONDS = {"01": 14, "04": 10, "06": 12, "07": 16, "09": 10}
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
    for i, (t,label) in enumerate(((94.5,"다음 돌로 뛰기"),(95.0,"착지하기"))):
        x=96+i*880
        f.im.paste(grab("ocarina",t).resize((848,636),Image.Resampling.BILINEAR),(x,166))
        f.text(x+424,847,label,45,(G,Y)[i])
    return f


def player(f, src, x, right=False):
    # Retain the entire jump from the apex down through the platform. The
    # original labels sit outside the crop. Both sides have identical scale.
    left=1035 if right else 244
    f.pic(x,381,780,456,src,(left,358,left+640,732))


def proposal(scene, u, grab):
    before = scene=="03"
    heading={"02":"우리 게임 기획 회의", "03":"첫 번째 발표", "04":"두 번째 발표"}[scene]
    f=Frame(heading,"첫 구간  ·  기획안")
    k=120
    if scene=="04":
        duration=REFERENCE_SECONDS[scene]
        start=min(duration*.52, duration-200/60)
        k+=min(199,max(0,round(60*(duration*u-start))))
    src=grab("jump",k/60)
    player(f,src,570)
    if scene=="02":
        caption=("팀원은 무엇을 만들까?" if u<.29 else
                 "친구는 어디를 봐 줄까?" if u<.62 else
                 "언제부터 장면이 그려지나요?")
        f.text(960,283,caption,64)
    elif before and u<.72:
        if u<.2:
            f.text(960,283,"지난번에 얘기한 첫 구간",60)
        elif u<.46:
            f.text(960,283,"돌 간격을 좁힐까요?",62)
            f.arrow(960,760,889,760,Y,6)
            f.arrow(960,760,1027,760,Y,6)
        else:
            f.text(960,283,"점프 버튼은 언제 가르칠까요?",60)
    elif before or u>.16:
        f.text(960,271,BRIDGE,63,Y)
        if not before and u>.51:
            f.text(960,349,"앞으로 밀기만 하면",45,G)
            if u>.54:
                f.arrow(890,760,890+round(139*glide(u,.51,.68)),760,G,7)
    return f


def order(u):
    # This is sentence order. No stopwatch or estimated audience response time.
    f=Frame("자동 점프를 처음 꺼낸 순간","발표 문장 순서")
    for row,(y,terms) in enumerate(((317,("돌 간격","버튼을 가르칠 때","자동 점프")),
                                    (557,("자동 점프","앞으로 밀기","건너기")))):
        if row and u<.22:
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
    if u>.56:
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
        if k==300 and u>.60:
            tag="첫 구간  ·  기획안"
            labels=("첫 돌에서 방향만","다음 구간에서 직접 점프")
    else:
        k=120+min(199,max(0,out-round(count*.34)))
        title=BRIDGE if k<319 else QUESTION
        tag="발표 한 장"
        mark=False
    return pair(grab("jump",k/60),title,tag,labels,mark)


def gaps(u):
    f=Frame("돌 간격을 다시 얘기할 때","구간 설계안")
    right=round(1510-158*glide(u,.44,.61))
    for cx in (348,882,right):
        f.d.rectangle((cx-126,577,cx+126,670),fill=GRID)
        f.line(cx-126,577,cx+126,577,M,8)
    if u<.71:
        f.text(615,311,"자동 점프",48,G)
        f.text((882+right)//2,311,"직접 점프",48,Y)
        f.arrow(476,460,748,460,G,7)
        mid=(right+882)//2
        f.arrow(mid,605,1025,605,Y,7)
        f.arrow(mid,605,right-143,605,Y,7)
        f.text(mid,478,"돌 간격",46,Y)
        if u>.2:
            f.note("여기서 자꾸 물에 빠진다면?" if u<.44 else "직접 뛰는 구간만 조금 좁혀 봅니다.")
    else:
        f.text(960,315,"처음 점프를 누른 곳을 보여 줄래?",62)
    return f


def render(scene,progress,grab):
    u=clamp(progress)
    if scene=="01": return opening(u,grab).im
    if scene in ("02","03","04"): return proposal(scene,u,grab).im
    if scene=="05": return order(u).im
    if scene in ("06","07","09"): return compare(scene,u,grab).im
    if scene=="08": return gaps(u).im
    raise KeyError(scene)
