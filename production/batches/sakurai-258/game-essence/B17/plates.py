"""GE17. The game windows preserve each recording's aspect and state at the cue."""
from PIL import Image
from early import Frame, G, R, M, Y, WHITE, GRID

REFERENCE_SECONDS=dict(zip((f"{j:02d}" for j in range(1,14)),
                           (23,24,19,21,20,19,22,18,21,21,22,24,10)))
CUE_FRAMES={}
CREDIT={"nes":"슈퍼 마리오브라더스  ·  Gameplay Project",
        "puff":"별의 커비  ·  Terua / LongplayArchive"}
# (source, scene offset, local source time, duration) in 60Hz master ticks.
LIVE={"01":[("nes",0,8910,450)],
      "03":[("nes",180*j,414,180) for j in range(3)],
      "04":[("puff",150*j,1728,150) for j in range(3)],
      "06":[("puff",0,5094,300)],
      "10":[("nes",0,9150,270),("puff",270,5130,120)],
      "11":[("puff",0,1380,360),("puff",360,1944,324)]}


def cue(scene,n,ratio):
    marks=CUE_FRAMES.get(scene,())
    return marks[n-1] if len(marks)>=n else round(60*REFERENCE_SECONDS[scene]*ratio)


def spit_start():
    return min(cue("05",4,.47),round(60*REFERENCE_SECONDS["05"])-234)


def audio_windows(scene):
    total=round(60*REFERENCE_SECONDS[scene])
    takes=[("puff",spit_start(),1872,120)] if scene=="05" else LIVE.get(scene,())
    return tuple((key,i/total,(i+n)/total,a/60,(a+n)/60) for key,i,a,n in takes)


def picture(f,grab,key,t,x=121,y=176,h=693):
    raw=grab(key,t)
    if key=="nes":
        raw=raw.crop((384,0,1536,1080))
    w=round(raw.width*h/raw.height)
    f.im.paste(raw.resize((w,h),Image.Resampling.NEAREST),(x,y))


def watch(grab,key,t,title,top,bottom,tag="1배속"):
    f=Frame(title,CREDIT[key]+"  ·  "+tag)
    picture(f,grab,key,t)
    f.text(1379,347,top,47,G)
    f.line(1079,478,1679,478,GRID,5)
    f.text(1379,615,bottom,52,WHITE)
    return f


def invitation(i,grab):
    if i<450:
        return watch(grab,"nes",148.5+i/60,"저 동전까지 챙길까요?","높은 길을 그대로 갈까?","아래 발판을 노릴까?")
    f=watch(grab,"nes",153,"같은 동전, 다른 첫 질문","다시 해 볼까?",
            "점프가 어느 버튼이지?" if i>=cue("01",5,.45) else "한 번만 더!","정지")
    f.dot(535,704,Y,59,True)
    return f


def challenge(i,grab):
    f=Frame("여기서 말하는 게임성","가상 규칙  ·  발판은 실제 장면")
    picture(f,grab,"nes",153)
    f.text(987,251,"위험",47,R,"l")
    f.arrow(1115,251,1227,251,M)
    f.text(1270,251,"판단",47,WHITE,"l")
    f.arrow(1405,251,1516,251,M)
    f.text(1567,251,"보람",47,G,"l")
    f.dot(535,704,Y,59,True)
    if i>=cue("02",4,.33):
        f.text(991,413,"좁은 발판 착지",44,Y,"l")
        f.text(991,490,"성공하면 보너스",43,WHITE,"l")
    if i>=cue("02",5,.49):
        f.text(991,629,"여기에 시간제한까지?",44,R,"l")
    if i>=cue("02",7,.70):
        f.text(991,743,"처음 익힐 시간도 짧아집니다.",43,WHITE,"l")
    return f


def goomba(i,grab):
    if i<540:
        return watch(grab,"nes",6.9+i%180/60,"첫 굼바와 마주치는 순간",
                     "옆으로 부딪힐 때","위에서 밟을 때",f"1배속  {i//180+1}/3")
    if i<780:
        return watch(grab,"nes",7.87+(i-540)/240,"발밑의 굼바를 보세요",
                     "옆으로 닿으면 위험","위로 넘어가서 반격","1/4배속")
    f=Frame("위에서 내려앉으면 생기는 일",CREDIT["nes"]+"  ·  확대")
    for j,(t,label) in enumerate(((8.32,"굼바 위로 내려오는 중"),(8.45,"밟고 100점"))):
        x=87+922*j
        f.pic(x,181,818,549,grab("nes",t),(638,549,1293,989))
        f.text(x+409,805,label,48,G if not j else Y)
    return f


def inhale(i,grab):
    if i<450:
        return watch(grab,"puff",28.8+i%150/60,"아래쪽 방에서 생기는 일",
                     "커비는 오른쪽","적은 왼쪽",f"1배속  {i//150+1}/3")
    if i<690:
        return watch(grab,"puff",30.24+(i-450)/240,"다가오기 전에 빨아들이기",
                     "입을 여는 순간","둘 사이의 거리는?","1/4배속")
    f=Frame("부딪히기 전에 먼저",CREDIT["puff"]+"  ·  확대")
    for j,(t,label) in enumerate(((30.4,"아직 남은 거리"),(31.28,"입 안에 머금은 뒤"))):
        x=96+912*j
        f.pic(x,191,808,541,grab("puff",t),(35,327,843,868))
        f.text(x+404,802,label,46,G if not j else Y)
    return f


def star(i,grab):
    start=spit_start()
    if i<start:
        f=Frame("실수한 뒤에 한 번 더",CREDIT["puff"]+"  ·  체력 표시")
        picture(f,grab,"puff",30.4)
        f.text(1368,300,"체력 여섯 칸",53,Y)
        f.pic(1020,399,723,92,grab("puff",30.4),(338,1028,732,1078))
        f.text(1370,711,"남은 체력으로 다시 시도",44,G)
        return f
    if i<start+120:
        return watch(grab,"puff",31.2+(i-start)/60,"머금은 적을 뱉으면",
                     "입에서 나온 별이","왼쪽으로 날아갑니다")
    f=Frame("별이 어디까지 갈까요?",CREDIT["puff"]+"  ·  연속 관찰")
    for j,(t,label) in enumerate(((31.32,"머금기"),(31.84,"뱉기"),(32.04,"더 멀리"))):
        x=89+593*j
        f.pic(x,248,553,391,grab("puff",t),(0,257,904,896))
        f.text(x+276,753,label,47,(M,G,Y)[j])
    return f


def float_pair(grab,title):
    f=Frame(title,"Gameplay Project  ·  Terua / LongplayArchive")
    picture(f,grab,"nes",153,166,180,574)
    picture(f,grab,"puff",86.7,1103,180,574)
    f.text(471,814,"마리오  ·  발판으로",43,Y)
    f.text(1422,814,"커비  ·  공중으로",43,G)
    return f


def hover(i,grab):
    if i<300:
        return watch(grab,"puff",84.9+i/60,"발판을 떠나고 나서도",
                     "부풀어 오르는 몸","기둥보다 높은 곳으로")
    if i<cue("06",5,.62):
        f=Frame("호버링  ·  공중에 떠서 이동",CREDIT["puff"]+"  ·  높이 비교")
        for j,t in enumerate((86.2,87)):
            x=138+897*j
            picture(f,grab,"puff",t,x,172,620)
            f.text(x+345,844,("기둥 옆","기둥 위")[j],41,(M,G)[j])
        return f
    return float_pair(grab,"공중에서 다시 길을 고를 시간")


def tougher(i,grab):
    f=Frame("커비의 규칙을 바꾼다면?","가정  ·  왼쪽은 실제 게임")
    f.pic(122,186,619,307,grab("puff",30.4),(8,348,1050,865))
    f.pic(122,510,619,307,grab("puff",86.2),(59,47,1101,564))
    for j,(a,b) in enumerate((("빨아들이기","코앞에서만"),("남은 체력","한 번 맞으면 끝"),
                                ("호버링","떠오를 수 없음"),("관성","더 멀리 밀림"))):
        if i<cue("07",j+2,.14*(j+1)):
            break
        y=246+j*145
        f.text(897,y,a,43,G,"l")
        f.arrow(1173,y,1282,y,M)
        f.text(1331,y,b,45,WHITE,"l")
    if i>=cue("07",6,.75):
        f.text(1359,829,"누구에게 더 짜릿할까요?",44,Y)
    return f

def edge(grab,index,tag,left,right,note):
    f=Frame("같은 속도로 달리면", "Unity 직접 시연  ·  "+tag)
    f.text(511,222,left,46,G)
    f.text(1404,222,right,46,Y)
    # Retain both take-off and landing surfaces. Hide the old chapter's labels.
    raw=grab("edge",index/60)
    f.pic(115,266,1690,512,raw,(75,285,1845,821))
    for x in (195,1090):
        f.d.rectangle((x,599,x+441,682),fill="black")
    if index>=270:
        for x,color in ((750,G),(1509,Y)):
            f.line(x,505,x,539,color,8)
    f.note(note)
    return f


def paired_run(i,grab):
    n=min(i//270,2)
    note=("오른쪽으로 나아가는 두 사람", "발판 끝에서 누가 멈추나요?", "아래 발판까지 따라가 보세요.")[n]
    tag=f"1배속  {n+1}/3" if i<810 else "정지"
    return edge(grab,120+min(i,809)%270,tag,"경계에서 정지","경계를 통과",note)


def landing(i,grab):
    if i<243:
        return edge(grab,261+i//3,"1/3배속","경계에서 정지","아래로 이동",
                    "발이 끝을 지나는 순간을 보세요.")
    if i<cue("09",3,.34):
        idx=269 if i<282 else 270
        return edge(grab,idx,"같은 시각  ·  "+str(idx)+"번 프레임",
                    "같은 위치" if idx==269 else "정지",
                    "같은 위치" if idx==269 else "낙하 시작",
                    "경계를 처리하는 규칙만 다릅니다.")
    lower=i>=cue("09",5,.58)
    f=edge(grab,332,"착지 순간","위에서 멈춤","아래에 도착",
           "목표가 아래로 내려가기라면?" if lower else "목표가 위쪽을 구경하는 거라면?")
    if lower:
        f.arrow(1710,513,1658,642,Y,10)
    else:
        f.arrow(433,395,593,475,G,10)
    return f


def effort(i,grab):
    if i<270:
        return watch(grab,"nes",152.5+i/60,"누구에게나 똑같이 어려울까?",
                     "작은 발판 하나","도약과 착지")
    if i<390:
        return watch(grab,"puff",85.5+(i-270)/60,"누구에게나 똑같이 어려울까?",
                     "몸을 부풀리고","높이 조절")
    return float_pair(grab,"누군가에겐 오늘 처음 넘은 고비")


def first(i,grab):
    if i<360:
        return watch(grab,"puff",23+i/60,"처음으로 혼자 진행한 방",
                     "다음 길을 찾고","위치를 조절하기")
    if i<684:
        return watch(grab,"puff",32.4+(i-360)/60,"다음 문을 찾아서",
                     "적을 지나","출입구 앞에 서기")
    return watch(grab,"puff",36.9,"커비가 남긴 첫 성공",
                 "나 혼자서","여기까지 왔다","정지")


def mobile(i,grab):
    f=Frame("한 번 눌러 보던 사람이라면", "첫 방 설계  ·  가정")
    f.d.rounded_rectangle((143,224,452,758),39,outline=M,width=8)
    f.line(249,261,347,261,M,9)
    f.dot(297,484,G,66,True)
    f.dot(297,484,G,17)
    f.text(297,645,"한 번 누르기",39,WHITE)
    if i>=cue("12",3,.26):
        f.arrow(500,478,618,478,M)
        if i<cue("12",6,.59):
            f.pic(682,203,540,486,grab("puff",30.4),(0,0,1200,1080))
            for j,word in enumerate(("방향","높이","적의 위치")):
                f.text(1315,282+j*154,word,51,(Y,WHITE,G)[j],"l")
            f.text(1297,791,"세 가지를 한꺼번에 살피기",45,Y)
        else:
            f.pic(718,340,1003,402,grab("edge",4.48),(101,287,936,622))
            f.dot(1519,641,G,40,True)
            f.arrow(881,602,1411,602,G,9)
            f.text(1200,250,"첫 방은 걷기 하나로",50,Y)
            f.text(1200,813,"목표선에 닿아 보기",42,G)
    return f


def finish(i,grab):
    f=Frame("누구의 첫 판인가요?","동전  ·  공격  ·  이동")
    samples=(("nes",153,(626,319,1438,977),"동전 얻기"),
             ("puff",31.84,(0,201,802,851),"별 뱉기"),
             ("edge",5.54,(1128,288,1776,813),"아래에 착지"))
    for j,(key,t,crop,label) in enumerate(samples):
        x=99+j*586
        f.pic(x,206,541,439,grab(key,t),crop)
        if key=="edge":
            f.d.rectangle((x,480,x+336,571),fill="black")
        f.text(x+270,702,label,45,(Y,G,WHITE)[j])
    if i>=cue("13",2,.22):
        f.note("꼭 해냈으면 하는 첫 성공을 정해 주세요.")
    return f


def render(scene,progress,grab):
    ticks=round(REFERENCE_SECONDS[scene]*60)
    i=min(ticks-1,round(ticks*progress))
    draw={"01":invitation,"02":challenge,"03":goomba,"04":inhale,
          "05":star,"06":hover,"07":tougher,"08":paired_run,
          "09":landing,"10":effort,"11":first,"12":mobile,"13":finish}
    return draw[scene](i,grab).im
