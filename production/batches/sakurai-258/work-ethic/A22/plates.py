"""WE22. A shared quota, a disagreement, and a recorded chance to dodge."""
from functools import lru_cache
from hashlib import sha256
import json
from pathlib import Path

from PIL import Image
from early import Frame, M, G, Y, R, GRID, BG, WHITE

BOARD = json.loads(Path(__file__).with_name("edit-blueprint.json").read_text(encoding="utf-8"))
MIN_ACTION = BOARD["minActionFrames"]
REFERENCE_SECONDS = {f"{j:02}":s for j,s in enumerate((18,19,19,19,21,22,17,18,18,20,18,18,10),1)}
CUE_FRAMES = {}
HYUN = "#9BCBFF"
PAPER = "#E8EDDB"


def audio_windows(scene):
    # Keep gameplay music out of the commentary and channel bed.
    return []


def cue(scene,k,frac):
    a = CUE_FRAMES.get(scene,())
    return a[k-1] if len(a)>=k else round(REFERENCE_SECONDS[scene]*60*frac)


def stage(scene,i,*fractions):
    return sum(i >= cue(scene,n,frac) for n,frac in enumerate(fractions,2))


def ease(u):
    u = max(0.,min(1.,u))
    return u*u*(3-2*u)


@lru_cache(maxsize=1)
def keys():
    data = BOARD["nativeDecision"]
    raw = Path(data["evidence"]).read_bytes()
    if sha256(raw).hexdigest() != data["evidenceSha256"]:
        raise ValueError("Unexpected movement log")
    changes = []
    for n,line in enumerate(raw.decode("utf-8-sig").splitlines()[:541]):
        row = json.loads(line)
        state = row["state"]
        assert row["frame"]==n and state["episode"]=="DS13" and state["cut"]=="03"
        obj = {o["id"]:o for o in state["objects"]}
        assert obj["a"]["position"]["x"]==-4
        assert obj["shotA"]["position"]["z"]==obj["shotB"]["position"]["z"]
        changes.append((obj["shotB"]["active"],obj["b"]["position"]["x"]>4,state["outcome"]=="A hit / B evaded"))
    k = tuple(next(i for i,v in enumerate(changes) if v[j]) for j in range(3))
    assert k==(300,307,464)
    return k


def paste(f,src,x,y,w,h,crop=None):
    if crop:
        src = src.crop(crop)
    f.im.paste(src.resize((w,h),Image.Resampling.BILINEAR),(x,y))


def quota(scene,i,grab):
    intro = scene=="01"
    if i < 480:
        src = grab("salmon",(41 if intro else 64)+i/60)
        f = Frame("","")
        paste(f,src,0,0,1392,783)
        f.d.rectangle((1392,0,1920,780),fill=BG)
        f.text(1656,101,"스플래툰 3",54,Y)
        f.text(1656,184,"새먼 런  ·  1배속",40,M)
        f.text(1656,308,"팀이 납품한 수",42,WHITE)
        paste(f,src,1440,367,432,144,(204,80,468,168))
        f.text(1656,615,"이번 목표   20개",45,G)
        f.line(1460,723,1850,723,GRID,7)
        f.line(1460,723,1460+390*i/480,723,Y,7)
        f.text(960,836,"Splatoon 3   © Nintendo      ·      Squid, Kid, Salmonid      ·      CC BY    /    발췌 · 확대",33,M)
        return f
    f = Frame("이번에 함께 채울 숫자" if intro else "두 사람이 함께 지킬 목표","새먼 런   ·   납품 기록")
    for j,n in enumerate((41,48) if intro else (67,71)):
        x = 85+j*940
        src = grab("salmon",n)
        paste(f,src,x,203,810,455)
        paste(f,src,x+194,585,414,138,(204,80,468,168))
        f.d.rectangle((x+194,585,x+608,723),outline=(M,G)[j],width=5)
    f.arrow(921,439,997,439,Y)
    f.note("게임을 만드는 팀이 같이 바라볼 목표는?" if intro else "조마조마한 순간과 직접 피할 기회를 함께 살리자.")
    return f


def person(f,x,y,c):
    f.dot(x,y-46,c,29)
    f.d.rounded_rectangle((x-52,y-6,x+52,y+45),radius=21,fill=c)


def paths(i):
    f = Frame("새 회사 첫 회의","가상 이야기   ·   민지와 현우")
    show = stage("02",i,.23,.44,.63,.8)
    for j,(x,label) in enumerate(((340,"몇 년 전"),(950,"서로 다른 팀"),(1570,"오늘"))):
        f.text(x,228,label,47,G if j==2 else M)
    for j,(name,c) in enumerate((("민지",G),("현우",HYUN))):
        p = 1 if j else -1
        y = 479+80*p
        mid = 479+156*p
        if show>=2:
            f.d.line([(329,y),(616,y),(790,mid),(1101,mid),(1286,y),(1471,y)],fill=c,width=9)
            f.dot(329,y,c,20)
            f.dot(950,mid,c,21)
        if j<=show:
            person(f,1516,y,c)
            f.text(1648,y,name,48,c)
    if show>=2:
        f.line(198,362,198,599,M,5)
        f.line(198,362,247,362,M,5)
        f.line(198,599,247,599,M,5)
        f.text(524,479,"같은 전투 팀",41,WHITE)
    if show < 2:
        f.text(775,504,"낯익은 얼굴이 보입니다." if show else "민지의 첫 출근",55,WHITE)
    if show>=4:
        f.text(960,792,"“너랑은 두 번 다시 일 못 하겠다.”",56,R)
    elif show>=1:
        f.note("새 팀에서 낯익은 얼굴을 만났습니다.")
    return f


def dispute(i,grab):
    f = Frame("보스는 누구를 공격할까?","이전 프로젝트   ·   가상 사례")
    step = stage("03",i,.17,.38,.59,.8)
    for j,(t,label,idea,c) in enumerate(((5.2,"현우","누가 뽑힐지 모르는 긴장감",HYUN),(8,"민지","뽑히면 무조건 맞아야 하나?",G))):
        x = 91+j*925
        f.text(x+405,226,label,45,c)
        paste(f,grab("dodge",t),x,291,810,405,(145,314,955,719))
        if step>=2+j:
            f.text(x+405,777,idea,46,c)
    if step<2:
        f.note("표적이 된 뒤에 일어나는 일  ·  유니티 시연")
    return f


def handoff(i):
    f = Frame("싸움은 끝났지만 일은 남았습니다","이전 프로젝트   ·   인계")
    step = stage("04",i,.18,.34,.51,.73)
    if step<3:
        person(f,307,397,G)
        person(f,1613,397,HYUN)
        f.text(307,527,"민지",47,G)
        f.text(1613,527,"현우",47,HYUN)
        f.text(960,384,"“넌 게임을 해 보긴 하냐?”",64,R)
        if step>=1:
            f.text(1613,277,"…",53,M)
        if step>=2:
            f.arrow(307,624,307,717,G)
            f.text(307,785,"다른 팀으로",40,G)
    else:
        f.text(231,243,"민지",45,G)
        f.arrow(373,242,645,242,M)
        f.text(900,243,"남긴 메모",47,Y)
        f.arrow(1156,242,1460,242,M)
        f.text(1631,243,"새 담당자",45,HYUN)
        f.d.rectangle((317,349,1603,673),fill=PAPER)
        f.text(427,453,"보스 공격 수정",66,BG,"l")
        f.line(427,526,1498,526,"#BDCAB9",4)
        f.text(427,605,"이유",39,GRID,"l")
        if step>=4:
            f.text(1394,605,"?",68,"#983921")
            f.note("공격의 무엇을 바꿔야 할까요?")
    return f


def reference(i):
    f = Frame("그분과 일해 보니 어땠어요?","가상 상황   ·   채용 문의")
    step = stage("05",i,.22,.39,.58,.76)
    f.text(375,251,"떠오른 기억",44,M)
    f.text(375,427,"그날의 다툼",56,R)
    f.line(653,427,808,427,R,6)
    f.line(807,329,807,531,R,8)
    if step>=2:
        f.text(1340,275,"사람 전체에 대한 평가",51,M)
        f.line(1062,357,1634,357,GRID)
        f.text(1340,444,"소문과 회사 내부 사정",49,R if step>=3 else M)
    if step>=4:
        f.text(1340,591,"직접 본 일도 공유 범위부터",48,G)
        f.note("말해도 될지 불확실하다면 답을 보류할 수 있습니다.")
    return f


def apology(i):
    f = Frame("먼저 말을 건 사람","새 회사   ·   회의 후")
    step = stage("06",i,.18,.34,.54,.8)
    person(f,203,433,G)
    f.text(203,544,"민지",44,G)
    person(f,1717,433,HYUN)
    f.text(1717,544,"현우",44,HYUN)
    if step<2:
        f.text(960,235,"회의가 끝나고 잠시 뒤",43,M)
    for j,(tag,s) in enumerate((("사과","그렇게 말해서 미안해."),("의견","피할 기회는 남기고 싶어."),("질문","넌 선택의 긴장감이 좋았던 거지?"))):
        y = 294+j*152
        f.text(463,y,tag,43,G if step>=j+2 else M)
        if step>=j+2:
            f.text(616,y,s,49,WHITE,"l")
        f.line(395,y+79,1535,y+79,GRID,4)
    if step>=3:
        f.note("사과한 뒤에도 남아 있는 의견 차이가 있습니다.")
    return f


def split(i,grab):
    f = Frame("두 결정을 떨어뜨려 보면","공격 설계   ·   개념도")
    step = stage("07",i,.17,.37,.6,.8)
    if step==0:
        f.text(960,475,"결정이 두 개예요.",49,Y)
    for j,(x,s,c) in enumerate(((362,"표적 선택",HYUN),(1558,"피해 판정",G))):
        f.dot(x,475,c,177,True)
        if step>=j+1:
            f.text(x,475,s,57,c)
    if step>=3:
        f.arrow(589,474,1335,474,Y,8)
        paste(f,grab("dodge",5),762,183,396,245,(1178,316,1574,561))
    if step>=4:
        f.text(962,593,"옆으로 피할 기회",47,Y)
        f.note("표적이 정해져도 아직 결과가 바뀔 수 있습니다.")
    return f

def motion(f,n,grab):
    start,move,hit = keys()
    paste(f,grab("dodge",n/60),80,183,1760,459,(80,314,1840,773))
    f.line(122,696,1798,696,GRID,7)
    x = lambda a: 122+round(1676*(a-270)/270)
    f.line(122,696,x(n),696,Y,8)
    for at,c in ((start,HYUN),(move,G),(hit,R)):
        f.dot(x(at),696,c,13)
    f.dot(x(n),696,WHITE,15,True)
    f.text(217,772,"공 출현",38,HYUN)
    f.text(566,772,"오른쪽 이동",38,G)
    f.text(1334,772,"왼쪽 피격",38,R)
    f.line(x(start),712,220,739,HYUN,3)
    f.line(x(move),712,566,739,G,3)
    f.line(x(hit),712,1334,739,R,3)


def repeat(i,grab):
    if i>=810:
        f = Frame("표적이 된 뒤 달라진 결과","유니티   ·   같은 순간")
        src = grab("dodge",keys()[2]/60)
        for j,(cx,label,c) in enumerate(((567,"제자리에서 피격",R),(1450,"옆으로 이동해 회피",G))):
            x = 86+j*921
            paste(f,src,x,196,827,436,(cx-332,353,cx+332,703))
            f.text(x+413,731,label,51,c)
        return f
    k = i//270
    n = 270+i%270
    f = Frame(("두 공은 같은 때에 출발합니다","오른쪽 인물에 집중하세요","공은 어느 길로 지나갈까요?")[k],
              f"유니티   ·   1배속   {k+1} / 3")
    motion(f,n,grab)
    if k==0 and keys()[0] <= n < 324:
        for x in (567,1352):
            f.dot(x,232+round((n-300)*.80),HYUN,36,True)
    if k==1 and n>=337:
        f.arrow(1352,588,1352+round(165*ease((n-306)/90)),588,G,6)
    if k==2 and n>=330:
        f.line(1352,513,1352,599,Y,5)
    return f


def question(i,grab):
    if i < 384:
        f = Frame("동료가 발견한 빈틈","유니티   ·   0.5배속")
        motion(f,300+i//2,grab)
        return f
    f = Frame("처음 하는 사람도 피할 수 있을까?","유니티   ·   같은 순간")
    src = grab("dodge",keys()[2]/60)
    for j,(cx,s,c) in enumerate(((567,"왼쪽   ·   피격",R),(1450,"오른쪽   ·   회피",G))):
        x = 86+j*921
        paste(f,src,x,212,827,415,(cx-383,340,cx+383,724))
        f.text(x+413,694,s,45,c)
    if i>=cue("09",3,.46):
        f.note("회피는 미리 넣은 움직임입니다. 사람의 반응은 따로 확인해야 합니다.")
    else:
        f.note("옆으로 피한 모습을 보면 충분할까요?")
    return f


def memo(i):
    f = Frame("다음 사람이 이어받는 메모","보스 공격 수정안")
    step = stage("10",i,.18,.37,.59,.79)
    f.d.rectangle((163,190,1757,723),fill=PAPER)
    for j,(k,s,c) in enumerate((("지킬 것","누가 표적이 될지 모르는 긴장감",HYUN),
                               ("바꿀 것","표적이 된 뒤에도 옆으로 피할 수 있게",G),
                               ("다음 확인","언제 공이 보였는지 처음 해 본 사람에게 묻기",Y))):
        y = 301+j*160
        f.d.rectangle((239,y-45,512,y+45),fill=BG)
        f.text(375,y,k,42,c)
        if step>=j+1:
            f.text(562,y,s,46,BG,"l")
        if j<2:
            f.line(243,y+78,1667,y+78,"#ACBBA7",3)
    if step>=4:
        f.note("다음 담당자도 의도와 확인할 일을 함께 볼 수 있습니다.")
    return f


def distance(i):
    f = Frame("모욕이 반복된다면","함께 일하기")
    step = stage("11",i,.2,.5,.79)
    x = round(494+650*ease((i-cue("11",2,.2))/96))
    person(f,255,406,R)
    person(f,x,406,G)
    if step>=1:
        f.arrow(434,565,1068,565,G,7)
        f.text(744,650,"잠시 자리를 벗어나기",47,G)
    if step>=2:
        person(f,1655,406,HYUN)
        f.text(1655,268,"도움을 청할 사람",40,HYUN)
        f.line(1247,406,1543,406,HYUN)
        f.text(1511,590,"언제, 무슨 일이 있었는지",41,WHITE)
        f.text(1511,662,"기록하고 알리기",42,WHITE)
    if step>=3:
        f.note("거리를 두는 것도 나를 지키는 방법입니다.")
    return f


def summary(i,grab):
    f = Frame("다시 같은 팀이 된다면","한 번 더 정리")
    paste(f,grab("dodge",8),80,171,1760,449,(80,314,1840,763))
    k = stage("13",i,.35,.79)
    for j,s in enumerate(("문제를 분명하게","함께 지킬 목표를","다음 동료에게")):
        x = 352+608*j
        f.line(x-231,670,x+231,670,Y if k==j else GRID,7)
        f.text(x,756,s,49,Y if k==j else WHITE)
    return f


def render(scene,u,grab):
    length = round(60*REFERENCE_SECONDS[scene])
    if length < MIN_ACTION.get(scene,0):
        raise ValueError((scene,length,MIN_ACTION[scene]))
    i = round(u*length)
    if scene in ("01","12"):
        return quota(scene,i,grab).im
    cuts = {"03":dispute,"07":split,"08":repeat,"09":question,"13":summary}
    if scene in cuts:
        return cuts[scene](i,grab).im
    cards = {"02":paths,"04":handoff,"05":reference,"06":apology,"10":memo,"11":distance}
    return cards[scene](i).im
