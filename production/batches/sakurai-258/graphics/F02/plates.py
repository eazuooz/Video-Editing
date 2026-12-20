"""GR02. Check the two contact surfaces in the game, then compare a drawn example."""
from functools import lru_cache
from PIL import Image, ImageDraw
from early import Frame, Y, R, G, M, WHITE, GRID

REFERENCE_SECONDS = dict(zip((f"{n:02d}" for n in range(1, 13)),
                             (20, 20, 23, 22, 20, 21, 20, 19, 20, 19, 21, 10)))
CUE_FRAMES = {}
RAY = "레이맨 레전드  ·  NoCopyrightGameplays"
DREAD = "메트로이드 드레드  ·  LongplayArchive"
RAY_BOX = (0, 0, 1920, 1080)
ROCK_BOX = (0, 0, 1920, 912)
# The native left trial excludes the other actor and all original guide text.
LEDGE_BOX = (562, 285, 947, 819)


def cue(scene, number, default):
    times = CUE_FRAMES.get(scene, ())
    return times[number-1] if len(times) >= number else round(60*REFERENCE_SECONDS[scene]*default)


def release():
    return min(round(60*REFERENCE_SECONDS["11"])-285, max(240, cue("11", 5, .54)))


def audio_windows(scene):
    length = REFERENCE_SECONDS[scene]
    if scene == "11":
        t = release()/60
        return (("dreadAudio", 0., .7/length, 27.3, 28),
                ("dreadAudio", t/length, (t+3.5)/length, 28, 31.5))
    takes = {"05": ("dreadAudio", 7.4, 13.3),
             "06": ("dreadAudio", 22.5, 24.8),
             "10": ("ray", 37.5, 50.5)}
    if scene not in takes:
        return ()
    key, start, end = takes[scene]
    return ((key, 0., (end-start)/length, start, end),)


def play(grab, game, t, title, freeze=False):
    ray = game=="ray"
    f = Frame(title, (RAY if ray else DREAD) + ("  ·  정지" if freeze else "  ·  1배속"))
    raw = grab(game,t)
    if ray:
        f.im.paste(raw.resize((1248,702),Image.Resampling.BILINEAR),(336,167))
    else:
        f.im.paste(raw.crop(ROCK_BOX).resize((1440,684),Image.Resampling.BILINEAR),(240,175))
    return f


def bridge(i,grab):
    start = min(round(60*REFERENCE_SECONDS["01"])-355, max(240,cue("01",4,.46)-153))
    if start <= i < start+276:
        return play(grab,"ray",26.625+(i-start)/60,"다리와 풀밭, 발은 어디에 닿을까?")
    f = play(grab,"ray",26.625,"저 다리까지 길이 이어질까요?",True)
    if i>=cue("01",2,.19):
        f.arrow(1308,413,1308,522,Y,10)
        f.line(1115,551,1545,551,Y,8)
    if i>=start+276:
        f.line(805,611,1019,611,R,9)
    return f


def pair(f, grab, game, shots):
    ray = game=="ray"
    w,h = (824,464) if ray else (824,391)
    for n,(t,word,line) in enumerate(shots):
        x = 89+n*913
        y = 216 if ray else 230
        f.pic(x,y,w,h,grab(game,t),RAY_BOX if ray else ROCK_BOX)
        u,v,a,b = line
        f.line(x+round(w*u),y+round(h*v),x+round(w*a),y+round(h*b),R,8)
        f.text(x+w//2,y+h+56,word,40,WHITE)


def terrain(i,grab):
    f=Frame("발이 닿은 두 곳",RAY+"  ·  정지")
    pair(f,grab,"ray",((26.625,"뛰기 전  ·  위쪽 풀밭",(.345,.627,.526,.627)),
                       (29.875,"내려온 뒤  ·  아래쪽 풀밭",(.321,.764,.506,.764))))
    if i>=cue("02",6,.66):
        f.text(960,833,"충돌 판정   ·   여기서는 발밑에 지면이 있는지 확인",43,G)
    return f


def walk(i,grab):
    slow = min(round(60*REFERENCE_SECONDS["03"])-267, max(450,cue("03",7,.65)-30))
    if i<450:
        n = 90+i%150
        speed = f"1배속  {1+i//150}/3"
    elif i<slow:
        n = 131
        speed = "위층에서 잠깐 정지"
    elif i<slow+231:
        n = 131+(i-slow)//3
        speed = "1/3배속"
    else:
        n = 202
        speed = "착지  ·  정지"
    f=Frame("받쳐 주는 바닥은 어디까지일까?","Unity 직접 시연  ·  "+speed)
    f.pic(122,170,500,694,grab("edge",n/60),LEDGE_BOX)
    state=0 if n<141 else 1 if n<202 else 2
    for j,(frame,name,color) in enumerate(((140,"위층",G),(180,"낙하",Y),(202,"아래층",G))):
        x=760+j*379
        f.pic(x,260,267,370,grab("edge",frame/60),LEDGE_BOX)
        if j==state:
            f.line(x,636,x+267,636,color,10)
        f.text(x+134,692,name,44,color if j==state else M)
        if j<2:
            f.arrow(x+286,464,x+350,464,GRID,7)
    f.text(1270,813,("위층이 받치는 중","발을 받치던 면을 떠남","아래층에 닿아 멈춤")[state],
           43,Y if state==1 else G)
    return f


# Draw the same ridge and two towers three times. Only the contrast of the distant
# masonry changes. The front rim, its silhouette and the camera remain fixed.
@lru_cache(3)
def landscape(mode):
    im=Image.new("RGB",(1000,538))
    d=ImageDraw.Draw(im)
    def mix(a,b,u):
        return tuple(round(x+(y-x)*u) for x,y in zip(a,b))
    for y in range(538):
        d.line((0,y,1000,y),fill=mix((55,98,129),(246,189,139),min(1,y/370)))
    d.ellipse((102,56,274,228),fill=(250,216,145))
    for j in range(3):
        y=118+j*29
        d.polygon([(32+j*38,y),(214+j*32,y-4),(375-j*25,y+4),(75,y+4)],fill=(242,208,166))
    d.polygon([(0,310),(95,245),(153,258),(252,184),(348,244),(450,221),(585,307),
               (671,200),(810,255),(955,162),(1000,209),(1000,538),(0,538)],fill=(141,142,144))
    d.polygon([(0,371),(143,319),(230,336),(312,279),(401,305),(437,294),(612,359),
               (719,283),(829,313),(1000,266),(1000,538),(0,538)],fill=(103,119,131))
    old=im.copy()
    mist=(184,164,145)
    far=(.04,.95,.29)[mode]
    rail=(0.,.96,.77)[mode]
    def tower(x,y):
        wall=mix((88,60,83),mist,far)
        face=mix((173,107,93),mist,far)
        roof=mix((41,48,75),mist,far)
        d.rectangle((x-44,y,x+44,330),fill=wall)
        d.rectangle((x-42,y,x-4,330),fill=face)
        d.polygon([(x-60,y),(x,y-86),(x+60,y)],fill=roof)
        d.polygon([(x-60,y),(x,y-86),(x-15,y)],fill=mix((149,61,62),mist,far))
        d.line((x,y-85,x,y-118),fill=roof,width=5)
        d.polygon([(x,y-118),(x+43,y-106),(x,y-99)],fill=mix((244,159,88),mist,far))
        for dx in (-21,14):
            d.rounded_rectangle((x+dx-6,y+20,x+dx+7,y+57),radius=6,fill=mix((255,211,128),mist,far))
    d.rectangle((617,248,905,334),fill=mix((87,78,97),mist,far))
    for x in range(666,864,35):
        d.rectangle((x,230,x+19,251),fill=mix((87,78,97),mist,far))
    tower(628,183)
    tower(902,144)
    d.rectangle((459,319,1000,538),fill=mix((44,52,66),mist,rail))
    for x in range(488,1000,178):
        d.rounded_rectangle((x,386,x+123,650),radius=60,fill=(118,133,144))
    for x in range(462,1000,51):
        d.rectangle((x,330,x+45,353),fill=mix((150,132,117),mist,rail))
        d.rectangle((x+16,358,x+60,378),fill=mix((133,118,111),mist,rail))
    d.line((459,319,1000,319),fill=mix((255,233,156),mist,rail),width=12)
    if mode==1:
        im=Image.blend(old,im,.20)
        d=ImageDraw.Draw(im)
    d.polygon([(0,318),(460,318),(451,348),(463,367),(444,375),(431,423),(407,435),
               (424,477),(407,538),(0,538)],fill=(22,47,57))
    for x,y in ((63,364),(170,409),(286,367),(348,435),(6,472),(209,490)):
        d.polygon([(x,y),(x+56,y+9),(x+87,y+54),(x+16,y+41)],fill=(33,70,73))
    d.line((0,330,457,330),fill=(70,140,121),width=18)
    d.line((0,319,457,319),fill=(162,230,168),width=10)
    for x in (21,43,64,68,193,205,214,267,430):
        d.polygon([(x,320),(x-20,285+x%17),(x+6,302),(x+19,281+x%18),(x+11,320)],fill=(52,124,106))
    # A circular player marker, intentionally the same in each study.
    d.ellipse((336,265,389,317),fill=(238,109,78),outline=(254,228,159),width=5)
    d.ellipse((371,283,381,294),fill=(24,39,49))
    return im


def view(f,x,y,w,mode):
    h=round(w*.538)
    f.im.paste(landscape(mode).resize((w,h),Image.Resampling.LANCZOS),(x,y))



def projection(i,grab):
    f=Frame("앞뒤로 떨어져 있어도, 화면에서는?","원근 투영  ·  설명용 그림")
    f.text(461,211,"위에서 내려다본 두 길",44,WHITE)
    f.d.rectangle((365,294,812,370),fill=GRID)
    f.d.rectangle((94,492,425,573),fill=GRID)
    f.line(365,331,812,331,Y,8)
    f.line(94,533,425,533,G,8)
    f.text(605,409,"먼 다리",38,Y)
    f.text(241,628,"가까운 발판",38,G)
    f.dot(330,533,R,16)
    f.dot(485,731,WHITE,15,True)
    f.text(485,814,"카메라",37,M)
    f.line(485,731,365,331,WHITE,4)
    f.dot(365,331,Y,12)
    f.dot(425,533,G,12)
    f.line(905,192,905,832,GRID,3)
    if i<cue("04",3,.33):
        f.pic(1150,181,427,592,grab("edge",140/60),LEDGE_BOX)
        f.text(1363,823,"아까 본 위층 끝  ·  Unity",38,G)
    else:
        f.text(1394,235,"옆에서 본 모습",44,WHITE)
        view(f,972,301,850,0)
        if i>=cue("04",5,.59):
            f.dot(1362,572,R,56,True)
            f.text(1394,826,"다리와 발판이 한 줄로 겹칩니다",39,Y)
    return f


def rock(i,grab):
    if i<354:
        return play(grab,"dread",7.4+i/60,"어느 바위로 올라갈까요?")
    f=Frame("회색 바위 앞에 검은 옆면",DREAD+"  ·  정지")
    pair(f,grab,"dread",((10.35,"오른쪽 턱을 짚고",(.527,.624,.75,.624)),
                         (11.2,"위로 올라 달리기",(.604,.775,.808,.775))))
    if i>=cue("05",4,.47):
        f.text(960,820,"디딜 면 바로 아래의 짙은 부분을 따라가 보세요.",42,G)
    return f


def glare(i,grab):
    if i<138:
        return play(grab,"dread",22.5+i/60,"어디까지 달려갈 수 있을까요?")
    if i<max(182,cue("06",3,.36)):
        f=play(grab,"dread",23,"두 발판 사이의 틈",True)
        f.line(756,713,969,713,R,8)
        f.line(1142,624,1320,624,R,8)
        return f
    f=Frame("멀리 있는 난간까지 선명하게 그리면","같은 다리  ·  설명용 그림")
    view(f,106,208,1188,0)
    f.text(1375,335,"난간의 빛과",48,Y,"l")
    f.text(1375,425,"나란한 돌무늬",48,Y,"l")
    if i>=cue("06",6,.7):
        f.arrow(650,413,650,552,R,12)
        f.text(1375,610,"발판 끝이",48,G,"l")
        f.text(1375,694,"눈에 띄나요?",48,G,"l")
    return f


def forest(i,grab):
    if i<570:
        return play(grab,"ray",8.5+i/60,"성보다 먼저 눈에 들어오는 것")
    f=Frame("거리에 따라 명암의 차이가 달라진다",RAY+"  ·  같은 순간 확대")
    raw=grab("ray",14.5)
    for j,(crop,txt,col) in enumerate((((440,620,1040,1010),"가까운 풀잎  ·  뚜렷한 윤곽",G),
                                       ((679,115,1279,505),"먼 성벽  ·  좁은 명암 차이",Y))):
        x=89+j*908
        f.pic(x,192,818,532,raw,crop)
        f.text(x+409,776,txt,40,col)
    if i>=cue("07",6,.66):
        f.text(960,853,"공기 원근법",41,WHITE)
    return f


def study(i,grab,scene):
    fog=scene=="08"
    modes=(0,1) if fog else ((0,2) if i>=cue(scene,5,.63) else (1,2))
    if i<150:
        f=Frame("풀과 성벽을 다르게 보이게 한다면?" if fog else "멀리 있는 탑도 살리고 싶다면?",
                "실황과 설명용 그림")
        f.pic(91,249,820,461,grab("ray",14.5 if fog else 26.625),RAY_BOX)
        view(f,1000,249,820,modes[0])
        f.text(501,779,"레이맨 레전드  ·  NoCopyrightGameplays",34,M)
        f.text(1410,779,"직접 그린 다리",42,WHITE)
        return f
    title="안개가 너무 짙어지면" if fog else "두 지붕은 살리고 난간만 부드럽게"
    f=Frame(title,"같은 구도  ·  명암 비교")
    labels=("선명한 난간","짙은 안개","탑과 발판의 윤곽을 살린 그림")
    for j,mode in enumerate(modes):
        x=88+j*919
        f.text(x+410,223,labels[mode],42,WHITE)
        view(f,x,294,820,mode)
        if i>=cue(scene,4,.48):
            if fog:
                f.dot(x+515,439,Y,78,True)
                f.dot(x+740,394,Y,78,True)
            else:
                f.arrow(x+376,451,x+376,543,G,10)
    f.note("안개 속에 탑은 몇 개가 보이나요?" if fog else "난간은 은은하게, 발판 끝은 또렷하게 남깁니다.")
    return f


def glow(i,grab):
    if i<780:
        return play(grab,"ray",37.5+i/60,"이번에는 밝은 쪽이 길입니다")
    f=Frame("빛을 따라가면 바닥이 보인다", RAY+"  ·  정지")
    pair(f,grab,"ray",((42,"왼쪽으로 이동",(.23,.677,.505,.677)),
                       (47,"오른쪽으로 도약",(.49,.674,.745,.674))))
    f.note("분위기를 살리는 청록색이 길의 양 끝도 알려 줍니다.")
    return f


def ask(i,grab):
    start=release()
    if i<42:
        return play(grab,"dread",27.3+i/60,"어디에서 뛰고 어디에 내릴까요?")
    if i<start:
        f=play(grab,"dread",28,"어디에서 뛰고 어디에 내릴까요?",True)
        if i>=cue("11",4,.4):
            f.arrow(855,712,973,712,Y,9)
            f.arrow(1259,286,1259,428,G,9)
        return f
    if i<start+210:
        return play(grab,"dread",28+(i-start)/60,"움직이면서도 확인해 보세요")
    f=Frame("짐작한 곳과 실제 디딘 곳",DREAD+"  ·  정지")
    pair(f,grab,"dread",((28,"뛰기 전",(.506,.823,.647,.823)),
                         (28.6,"오른 뒤",(.401,.689,.562,.689))))
    f.note("예상이 빗나갔다면 근처의 밝은 선부터 살펴보세요.")
    return f


def recap(i,grab):
    f=Frame("풍경은 멀리, 발판은 한 걸음 앞에",RAY+"  ·  정리")
    pair(f,grab,"ray",((26.625,"저 멀리 가 보고 싶은 곳",(.588,.558,.924,.558)),
                       (39,"발을 디딜 자리",(.262,.673,.692,.673))))
    if i>=cue("12",3,.57):
        f.text(960,833,"둘이 겹치면 디딜 자리를 먼저 보이게",44,G)
    return f


SHOTS={"01":bridge,"02":terrain,"03":walk,"04":projection,"05":rock,
       "06":glare,"07":forest,"10":glow,"11":ask,"12":recap}


def render(scene,progress,grab):
    count=round(60*REFERENCE_SECONDS[scene])
    i=max(0,min(count-1,round(count*progress)))
    if scene in ("08","09"):
        return study(i,grab,scene).im
    return SHOTS[scene](i,grab).im
