"""WE07. 60 Hz output clock, verified 1x recordings and an original tea-table storyboard."""
from math import sin
from PIL import Image
from early import BG, WHITE, M, G, Y, R, GRID, Frame, clamp

REFERENCE_SECONDS = {f"{k:02}": s for k, s in enumerate(
    [17, 17, 16, 15, 15, 17, 16, 16, 14, 19, 17, 18, 19, 10], 1)}
CUE_FRAMES = {}
MIN_ACTION = {"01":720, "03":360, "04":585, "05":300, "09":666, "12":840, "14":600}
NAMES = {"luigi":"루이지 맨션 3", "hug":"스피릿페어러", "door":"얌얌코딩  ·  Unity 시연"}
# source, first frame, duration in sixtieths. The door uses the same single recording on both sides.
CUTS = {"01":("luigi",147,600), "03":("luigi",2400,300), "04":("door",0,585),
        "05":("door",240,300), "09":("hug",306,666)}
CHEST, CHAIR, WOOD, RIM = "#653c2b", "#a46942", "#8c5036", "#fff1d0"


def cue(scene, n, u):
    starts=CUE_FRAMES.get(scene, ())
    return starts[n-1] if len(starts)>=n else round(u*60*REFERENCE_SECONDS[scene])


def cut(scene):
    count=round(REFERENCE_SECONDS[scene]*60)
    if count < MIN_ACTION.get(scene,0):
        raise ValueError((scene,count,MIN_ACTION[scene]))
    return CUTS.get(scene)


def equipment_shots():
    """Play each gesture once at 1x. Keep the corresponding sound with each cut."""
    shoulder = min(186, max(134, cue("12",2,.14)+40))
    light = min(364, max(shoulder+93, cue("12",3,.32)-9))
    stop = light+246
    return ((0, shoulder, 1050),
            (shoulder, light, 1557-(light-shoulder)),
            (light, stop, 1662))


def audio_windows(scene):
    if scene=="12":
        count=round(REFERENCE_SECONDS[scene]*60)
        return [("luigiAudio",a/count,b/count,x/60,(x+b-a)/60)
                for a,b,x in equipment_shots()]
    shot=cut(scene)
    if not shot or shot[0]=="door":
        return []
    name,offset,length=shot
    return [(name+"Audio",0.,length/round(REFERENCE_SECONDS[scene]*60),
             offset/60,(offset+length)/60)]


def panel(f,src,x,y,w,h,crop=None):
    if crop:
        src=src.crop(crop)
    f.im.paste(src.resize((w,h),Image.Resampling.BILINEAR),(x,y))


def photo(f,grab,key,t,x,y,w,h):
    src=grab(key,t)
    cx,cy,width={"luigi":(960,540,1920),"door":(960,507,1728),
                 "hug":(1220,623,1120)}[key]
    if key=="door":
        # Use the waiting character, gem and door only when this is an illustrative still.
        cx,cy,width=493,582,656
    height=round(width*h/w)
    top=max(0,min(src.height-height,cy-height//2))
    panel(f,src,x,y,w,h,(cx-width//2,top,cx+width//2,top+height))


def strips(f,grab,shots,stage):
    for j,(key,t,label) in enumerate(shots):
        x=84+598*j
        photo(f,grab,key,t,x,245,554,312)
        color=Y if j==stage else M
        f.line(x,569,x+554,569,color,7)
        f.text(x+277,640,label,43,color)


def live(scene,i,source,n):
    f=Frame("", "")
    # Full width for movement. The annotation stays off the image, including text in the recording.
    if scene=="09":
        panel(f,source,0,0,1920,880,(660,408,1812,936))
        title="스피릿페어러  ·  포옹  ·  1배속 확대"
    else:
        panel(f,source,86,0,1536,864)
        title="루이지 맨션 3"
        f.text(1728,462,"1배속",39,M)
        f.text(1728,374,{"01":"표정","03":"빛","12":"장비"}[scene],48,Y)
        f.line(1680,245,1776,245,GRID,4)
        f.line(1680,245,1680+96*i/n,245,Y,5)
    # Place the identifier above the action. On the 03 excerpt leave the hearts unobstructed.
    if scene!="09":
        f.d.rectangle((1208,8,1622,77),fill=BG)
        f.text(1598,41,title,34,WHITE,"r")
    else:
        f.d.rectangle((86,8,710,77),fill=BG)
        f.text(106,41,title,34,WHITE,"l")
    return f


def triptych(scene,i,grab):
    if scene=="03":
        f=Frame("빛이 모이다가 퍼지는 순간",NAMES["luigi"]+"  ·  정지 비교")
        stage=int(i>=cue(scene,3,.34))+int(i>=cue(scene,4,.52))
        strips(f,grab,[("luigi",41.2,"버튼 안내"),("luigi",43.7,"손전등 끝"),
                       ("luigi",44.5,"바퀴까지 밝아짐")],stage)
        x,y=[(505,386),(868,440),(1687,458)][stage]
        f.dot(x,y,Y,39 if stage!=2 else 72,True)
        f.note("다음 동작으로 옮겨 가도 될까?")
    elif scene=="12":
        f=Frame("친구에게 먼저 들려줄 이야기는?",NAMES["luigi"]+"  ·  장면 회상")
        stage=int(i>=cue(scene,5,.80))+int(i>=cue(scene,6,.88))
        strips(f,grab,[("luigi",21,"장비를 꺼내고"),("luigi",31.7,"불을 비췄다"),
                       ("luigi",5.55,"놀라서 넘어졌다")],stage)
        f.note("무엇을 얻었는지, 무슨 일이 있었는지")
    elif scene=="02" and i>=cue(scene,3,.32):
        f=Frame("출시 전 반나절, 어디에 쓸까요?", "가상의 개발팀  ·  작업 선택")
        once=cue(scene,5,.66)<=i<cue(scene,6,.84)
        many=i>=cue(scene,6,.84)
        for x,title,label,active,color in (
                (487,"매번 여는 문","문 앞에서 기다리는 시간",many,G),
                (1433,"한 번 보는 작별","빈자리를 돌아보는 순간",once,Y)):
            f.text(x,230,title,49,color if active else WHITE)
            f.line(x-266,660,x+266,660,color if active else GRID,9)
            f.text(x,733,label,41,color if active else M)
        photo(f,grab,"door",6.5,221,286,532,344)
        tea(f,1167,286,1)
        f.text(960,462,"또는",40,M)
    else:
        f=Frame("루이지가 마음을 놓는 순간",NAMES["luigi"]+"  ·  정지 비교")
        strips(f,grab,[("luigi",4.1,"강아지 등장"),("luigi",4.95,"화들짝"),("luigi",10.5,"안심")],
               2 if scene=="01" else min(2,i//max(1,round(REFERENCE_SECONDS[scene]*10))))
        if scene=="01":
            f.note("몇 년 뒤에도 남는 한 컷")
        else:
            f.note("짧은 표정에도 여러 사람의 손이 갑니다.")
    return f


def doors(f,grab,stamp,marks=False):
    src=grab("door",stamp/60)
    for j in range(2):
        x=86+900*j
        allow=stamp>=(300 if j else 480)
        c=G if allow else R if stamp>=300 else M
        label=("왼쪽","오른쪽")[j]
        state=("입력 허용" if allow else "입력 대기" if stamp>=300 else "문 열기")
        f.text(x+411,219,label+"   ·   "+state,46,c)
        # Both panels sample the same native capture and the same time. No artificial movement.
        dx=960*j
        panel(f,src,x,274,822,384,(dx+24,366,dx+932,790))
        if marks:
            # Original native indicator at y=355. Scale a strip rather than recoloring the recording.
            panel(f,src,x+71,677,680,19,(dx+347,349,dx+774,361))
        else:
            f.line(x,682,x+822,682,c,5)


def compare(scene,i,grab):
    actual=scene=="04"
    # The first green bar is one second into the five-second replay.
    lead = 0 if actual else max(0, min(cue(scene,3,.34)-60, round(60*REFERENCE_SECONDS[scene])-300))
    if i < lead:
        f=Frame("어디를 보면 될까요?", "Unity  ·  재생 전")
        doors(f,grab,240,True)
        for x in (497,1397):
            f.arrow(x,780,x,709,Y,8)
        f.note("발밑의 막대가 초록색으로 바뀌는 순간을 보세요.")
        return f
    stamp=i if actual else i-lead+240
    end=585 if actual else 540
    f=Frame("문을 연 뒤, 누가 먼저 걸어갈까요?" if actual else "입력 허용 표시를 보면 몇 초 차이일까?",
            "Unity  ·  "+("1배속" if stamp<end else "같은 시점 비교"))
    if stamp<end:
        doors(f,grab,stamp,not actual)
        f.note("보석이 보이면 두 사람의 발을 보세요." if actual else "초록색 막대가 다음 입력을 받는 시점입니다.")
    elif actual:
        doors(f,grab,405)
        f.note("같은 시점  ·  보석은 양쪽에서 이미 보입니다.")
    else:
        doors(f,grab,480,True)
        for x,msg in [(497,"처음 초록색   8초 · 480프레임"),(1397,"처음 초록색   5초 · 300프레임")]:
            f.text(x,739,msg,36,G)
        f.note("차이   180프레임   ÷   초당 60프레임   =   3초" if i>=cue("05",6,.72) else "오른쪽이 먼저 움직입니다.")
    return f


def total(i,grab):
    f=Frame("우리 팀이 한 번 고치면","가정  ·  한 사람당 문 열 번")
    photo(f,grab,"door",6.5,86,274,680,382)
    f.text(426,726,"문을 열 때마다 3초",42,Y)
    phase=int(i>=cue("06",2,.21))+int(i>=cue("06",3,.4))+int(i>=cue("06",4,.6))
    f.text(1310,233,"한 사람   3초 × 10번"+("  =  30초" if phase else ""),49)
    count=60 if phase>=2 else 1
    for k in range(count):
        x,y=918+87*(k%10),337+56*(k//10)
        c=Y if k==0 else G
        f.dot(x,y,c,11)
        f.d.rounded_rectangle((x-17,y+15,x+17,y+34),8,fill=c)
    if phase>=2:
        f.text(1310,714,"60명이 기다린 시간의 합",40,G)
    if phase>=3:
        f.note("30초 × 60명  =  총 1,800초  =  30분")
    return f


def arrange(i,grab):
    f=Frame("반나절 안에 끝낼 일","가상 사례  ·  출시 전날")
    photo(f,grab,"door",6.5,86,229,792,445)
    f.text(480,741,"보석을 본 다음, 바로 이동하기",40)
    j=int(i>=cue("07",4,.48))+int(i>=cue("07",5,.69))
    f.text(994,241,"오늘 근무 시간",44,Y,"l")
    for n,(name,active) in enumerate([("입력 허용 시점 조정",True),
                                      ("동료가 직접 문 열어 보기" if j==2 else "다음 작업으로 이동" if j else "보석 색 한 가지 추가",j!=1)]):
        y=360+124*n
        c=G if active else M
        f.dot(1014,y,c,13,True)
        f.text(1057,y,name,43,c,"l")
    f.line(992,570,1820,570)
    if j:
        f.text(994,651,"다음 작업   ·   보석 색 추가",41,M,"l")
    f.note("테스트할 시간까지 남겨 둡니다." if j==2 else "시간이 모자라면 어느 일을 미룰 수 있을까?")
    return f

def tea(f,x,y,cups,empty=False,frame=0):
    """An imaginary ending in three stills. The empty chair and window stay in place."""
    d=f.d
    d.rectangle((x,y,x+532,y+343),fill="#253337")
    d.rectangle((x+303,y+15,x+483,y+194),fill="#564b57")
    d.ellipse((x+332,y+53,x+405,y+126),fill="#f4cf94")
    d.polygon([(x+303,y+174),(x+353,y+131),(x+419,y+164),(x+483,y+94),
               (x+483,y+194),(x+303,y+194)],fill="#243639")
    for dx in (301,392,485):
        f.line(x+dx,y+12,x+dx,y+199,CHAIR,9)
    f.line(x+295,y+203,x+495,y+203,CHAIR,10)
    for dx in (68,210):
        f.line(x+dx,y+140,x+dx,y+264,WOOD,15)
    d.rounded_rectangle((x+54,y+112,x+225,y+180),radius=13,fill=CHAIR)
    d.rectangle((x,y+246,x+532,y+343),fill=CHEST)
    for dy in (247,287,329):
        f.line(x,y+dy,x+532,y+dy,WOOD,4)
    for j,dx in enumerate((373,156)):
        mid=x+dx
        col=(RIM,G)[j]
        if j>=cups:
            if empty:
                d.ellipse((mid-65,y+260,mid+62,y+289),outline=Y,width=5)
            continue
        d.ellipse((mid-72,y+259,mid+83,y+296),fill="#36231c")
        d.ellipse((mid-73,y+250,mid+73,y+284),fill=RIM)
        d.ellipse((mid+18,y+208,mid+71,y+251),outline=col,width=11)
        d.rounded_rectangle((mid-50,y+207,mid+50,y+272),23,fill=col)
        d.ellipse((mid-50,y+194,mid+50,y+221),fill=col)
        d.ellipse((mid-39,y+200,mid+39,y+216),fill="#86502e")
        for dx in (-10,12):
            d.line([(mid+dx+round(sin(t*.18-frame*.052+j)*5),y+183-t) for t in range(39)],fill=M,width=4)


def story(scene,i):
    single=scene=="10"
    f=Frame("한 잔의 뜻이 달라집니다" if single else "둘이 차를 마시던 자리","가상 엔딩  ·  식탁 콘티")
    # Hold the same view on both readings so the missing cup is the only change.
    if i < (cue(scene,3,.36) if single else cue(scene,4,.51)):
        tea(f,0,180,1 if single else 2,frame=i)
        still=f.im.crop((0,180,533,524)).resize((906,585), Image.Resampling.LANCZOS)
        f.d.rectangle((0,180,532,523),fill=BG)
        f.im.paste(still,(507,185))
        f.note("한 잔만 보이면 누구의 자리일까요?" if single else "어제까지는 두 사람이 함께 마셨습니다.")
        return f
    if single:
        stage=int(i>=cue(scene,3,.36))+int(i>=cue(scene,4,.55))
    else:
        stage=int(i>=cue(scene,5,.64))+int(i>=cue(scene,6,.82))
    # Show the last image first on the second pass, then expose the missing gesture.
    cups=(1,2,1) if single else (0,2,1)
    labels=("한 잔만 보이면", "두 잔을 꺼내고", "한 잔을 다시 넣으면") if single else (
        "오늘은 혼자", "늘 하던 대로 두 잔", "다시 한 잔")
    for j in range(stage+1):
        x=98+j*596
        tea(f,x,261,cups[j],j==2)
        f.text(x+266,691,labels[j],43,Y if j==stage else M)
        if j>0:
            if not single or j==2:
                f.arrow(x-53,439,x-11,439,M,5)
            elif single:
                f.line(x-33,246,x-33,681,M,4)
    if single:
        f.note("한 사람의 일상" if stage==0 else "같은 한 잔이 그리움으로 읽힙니다." if stage==2 else "무심코 놓은 두 번째 잔")
    elif stage==2:
        f.note("한 번만 보는 이 장면에 얼마만큼 시간을 쓸까요?")
    return f


def question(i,grab):
    f=Frame("마감 전 반나절, 결정을 바꾼 이유","가상 사례  ·  동료의 첫 반응")
    photo(f,grab,"door",6.5,101,259,640,360)
    tea(f,970,277,2)
    f.text(420,212,"문을 지나갈 수 있을까?",41,G)
    f.text(1240,212,"작별이 전해졌을까?",41,Y)
    if i>=cue("11",3,.40):
        f.text(420,703,"조금 기다리면 통과",40,G)
    f.text(1240,703,"“차 마시는 장면이야?”",40,Y)
    if i>=cue("11",5,.81):
        f.d.ellipse((1018,448,1231,583),outline=Y,width=6)
        f.arrow(1002,337,1082,446,Y)
        f.note("이번에는 두 번째 잔을 남깁니다.")
    return f


def memory(scene,i,grab):
    if scene=="09":
        f=Frame("안고 있는 사이에 떠오르는 기억",NAMES["hug"]+"  ·  같은 장면")
        strips(f,grab,[("hug",5.15,"가까이"),("hug",10,"포옹"),("hug",16.1,"다시 일어설 때")],2)
        return f
    if scene=="13":
        f=Frame("다음 날, 화면을 다시 틀기 전에","한 사람에게 물어보기")
        f.text(960,203,"“어제 뭐가 제일 기억에 남았어요?”" if i>=cue(scene,3,.4)
               else "먼저 떠오르는 장면을 기다려 보세요.",40,G)
        if i>=cue(scene,4,.54):
            strips(f,grab,[("luigi",4.95,"깜짝 놀란 순간"),("door",6.5,"문 앞의 기다림"),
                           ("hug",10,"말없이 안아 줄 때")],int(i>=cue(scene,5,.68))+int(i>=cue(scene,6,.81)))
        else:
            tea(f,694,298,0)
            for k in range(3):
                f.dot(878+82*k,719,Y if k==(i//45)%3 else M,11)
        if i>=cue(scene,6,.81):
            f.note("함께 웃었던 한 컷은 오래 남습니다.")
        return f
    f=Frame("게임이 끝난 다음에도 남는 것","한눈에 정리")
    stop=int(i>=cue("14",2,.32))+int(i>=cue("14",3,.65))
    for j,label in enumerate(("반복되는 기다림","마음이 움직일 때","기억에 남는 한 컷")):
        x=98+j*596
        if j==2:
            tea(f,x,255,1,True)
        else:
            photo(f,grab,("door","hug")[j],(6.5,10)[j],x,278,532,299)
        c=Y if stop==j else M
        f.line(x,612,x+532,612,c,5)
        f.text(x+266,682,label,42,c)
    f.note(("줄이기","지키기","내일 누군가에게 물어보세요.")[stop])
    return f


def render(scene, u, grab):
    i=round(60*REFERENCE_SECONDS[scene]*u)
    shot=cut(scene)
    if scene=="12":
        for a,b,x in equipment_shots():
            if a <= i < b:
                return live(scene,i-a,grab("luigi",(x+i-a)/60),b-a).im
    if shot and shot[0]!="door" and i<shot[2]:
        name,offset,n=shot
        frame=live(scene,i,grab(name,(offset+i)/60),n)
    elif scene in ("01","02","03","12"):
        frame=triptych(scene,i,grab)
    elif scene in ("04","05"):
        frame=compare(scene,i,grab)
    elif scene=="06":
        frame=total(i,grab)
    elif scene=="07":
        frame=arrange(i,grab)
    elif scene in ("08","10"):
        frame=story(scene,i)
    elif scene=="11":
        frame=question(i,grab)
    elif scene in ("09","13","14"):
        frame=memory(scene,i,grab)
    else:
        raise KeyError(scene)
    return frame.im
