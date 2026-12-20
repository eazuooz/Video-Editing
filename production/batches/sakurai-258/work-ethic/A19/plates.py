"""WE19. Follow a complaint from a player's intention to a repeatable test."""
from functools import lru_cache
from hashlib import sha256
import json
from pathlib import Path

from PIL import Image
from early import Frame, M, G, Y, R, GRID, BG, WHITE

BOARD = json.loads(Path(__file__).with_name("edit-blueprint.json").read_text(encoding="utf-8"))
MIN_ACTION = BOARD["minActionFrames"]
REFERENCE_SECONDS = {f"{k:02}":v for k,v in enumerate((18,18,17,16,20,19,22,21,20,19,10), 1)}
CUE_FRAMES = {}


def audio_windows(scene):
    # External recording has not been cleared for production sound.
    return []


def mark(scene, k, frac):
    starts = CUE_FRAMES.get(scene, ())
    return starts[k-1] if len(starts) >= k else round(60*REFERENCE_SECONDS[scene]*frac)


@lru_cache(maxsize=1)
def measured():
    decision = BOARD["nativeDecision"]
    body = Path(decision["evidence"]).read_bytes()
    if sha256(body).hexdigest() != decision["evidenceSha256"]:
        raise ValueError("Unexpected stick capture")
    frames = []
    for i, line in enumerate(body.decode("utf-8-sig").splitlines()[:481]):
        row = json.loads(line)
        v = row["state"]
        assert i == row["frame"] and v["episode"] == "DS11" and v["scene"] == "06"
        assert v["leftInput"] == v["rightInput"]
        frames.append(v)
    assert next(i for i,v in enumerate(frames) if v["leftInput"] > .05) == 146
    assert next(i for i,v in enumerate(frames) if v["leftInput"] >= .8) == 176
    assert next(i for i,v in enumerate(frames) if v["rightPassed"]) == 176
    assert not any(v["leftPassed"] for v in frames)
    assert frames[400]["rightX"] == 2.0
    return frames


def paste(f, src, x, y, w, h, crop=None):
    if crop:
        src = src.crop(crop)
    f.im.paste(src.resize((w,h), Image.Resampling.BILINEAR), (x,y))


def credit(f):
    f.text(960,823,"록맨 제로   ·   LongplayArchive   /   Terua",34,M)


def game(scene,i,grab):
    intro = scene == "01"
    off, span = (1260,480) if intro else (2550,540)
    if i < span:
        f = Frame("","")
        paste(f,grab("zero",(off+i)/60),0,0,1302,868)
        f.d.rectangle((1302,0,1919,880),fill=BG)
        f.text(1611,100,"록맨 제로",58,Y)
        f.text(1611,187,"실제 플레이   ·   1배속",36,M)
        pair = ("지금 대시하고","싶었다면?") if intro else ("무슨 동작을","원했을까요?")
        for j,s in enumerate(pair):
            f.text(1611,377+j*86,s,56,WHITE)
        f.line(1380,618,1842,618,GRID,7)
        f.line(1380,618,1380+462*i/span,618,G,7)
        f.text(1611,735,"LongplayArchive",37,M)
        f.text(1611,795,"플레이   Terua",32,M)
    elif intro:
        f = Frame("같은 대시를 두고도","록맨 제로   ·   의도는 가정")
        for j,(t,label) in enumerate(((25,"빠르게 피하고 싶었다면?"),(28,"딱 한 발만 가고 싶었다면?"))):
            x = 86+j*919
            paste(f,grab("zero",t),x,188,826,434,(198,289,1437,940))
            f.text(x+413,701,label,49,(G,Y)[j])
        credit(f)
    else:
        f = Frame("장면을 멈추고 물어볼 한마디","록맨 제로   ·   정지 화면")
        paste(f,grab("zero",50),82,232,982,491,(280,330,1450,915))
        f.text(1460,295,"보이는 것",37,M)
        f.text(1460,382,"몸을 낮춘 순간",55,G)
        f.line(1150,470,1770,470)
        f.text(1460,554,"물어볼 것",37,M)
        f.text(1460,646,"어디까지 가고 싶었나요?",49,Y)
        credit(f)
    return f


def meeting(i,grab):
    f = Frame("조작감이 별로예요","가상 상황   ·   테스트 회의")
    paste(f,grab("zero",25),86,240,782,391,(138,322,1370,938))
    f.text(477,698,"참고 장면    LongplayArchive  /  Terua",33,M)
    spoken = i >= mark("02",3,.38)
    f.text(959,228,"동료의 한마디",38,M,"l")
    f.text(959,338,"우리 팀은 원래 손맛을 못 살려." if spoken else "…",52,R,"l")
    f.line(959,419,1816,419)
    f.text(959,524,"내일 아침에 할 일",40,G,"l")
    f.line(959,675,1816,675)
    if i >= mark("02",4,.6):
        f.line(970,587,970,650,Y,6)
        f.note("이 말을 듣고 제일 먼저 뭘 바꾸시겠어요?")
    return f


def slogans(i):
    f = Frame("두 말에 똑같이 빠진 것","가상 상황   ·   회의에서")
    compare = i >= mark("03",3,.43)
    need = i >= mark("03",4,.61)
    for j,(x,s,c) in enumerate(((514,"우리는 원래 못해",R),(1406,"우리 게임은 최고야",G))):
        if j and not compare:
            continue
        f.text(x,292,s,61,M if need else c)
        f.line(x-339,381,x+339,381,c,6)
        f.line(x,388,x,497,c)
        f.line(x,497,960,497,c)
    if need:
        f.arrow(960,497,960,587,Y)
        f.text(960,695,"어느 순간에 뭐가 답답했지?",70,Y)
    else:
        f.text(960,660,"다음에 할 일은?",51,M)
    return f


def chest(f,x,y):
    # A hypothetical stopping point. No game measurement is implied.
    f.d.rounded_rectangle((x-83,y-74,x+83,y+62),radius=23,fill="#92572d",outline=Y,width=7)
    f.line(x-80,y-17,x+80,y-17,Y,8)
    f.d.rectangle((x-17,y-29,x+17,y+9),fill=Y)
    f.dot(x,y-11,BG,5)


def stop(i):
    f = Frame("어디서 멈추고 싶었어요?","가상 예시   ·   상자 앞")
    wants = i >= mark("04",3,.34)
    starts = mark("04",4,.58)
    x = 322 + round(min(1,max(0,(i-starts)/58))*1230)
    f.line(168,626,1762,626,GRID,9)
    chest(f,1000,387)
    f.dot(322,626,WHITE,17,True)
    f.text(322,710,"출발",40,M)
    if wants:
        for h in range(331,604,34):
            f.line(774,h,774,h+16,G)
        f.text(774,252,"한 걸음",54,G)
        f.dot(774,626,G,25,True)
        f.text(774,710,"멈추고 싶은 곳",43,G)
    if x > 322:
        f.line(322,626,x,626,Y,9)
    f.dot(x,626,Y,18)
    if x == 1552:
        f.text(x,511,"훌쩍 지나침",50,R)
        f.text(x,710,"도착한 곳",43,Y)
    f.note("실제 테스트에서 다시 볼 건 첫걸음입니다." if x==1552 else "얼마나 움직이고 싶었을까요?")
    return f


def setup(i,grab):
    f = Frame("오늘은 같은 손동작으로 비교해 볼게요","유니티   ·   입력 표시")
    n = 162 if i >= mark("05",5,.78) else 30
    src = grab("flick",n/60)
    see = i >= mark("05",4,.61)
    for j,(cx,c,label) in enumerate(((480,G,"왼쪽"),(1440,Y,"오른쪽"))):
        x = 508+904*j
        f.text(x,214,label,40,c)
        if see:
            paste(f,src,x-211,280,422,422,(cx-59,266,cx+59,384))
        else:
            paste(f,src,x-415,270,830,438,(cx-437,271,cx+437,732))
        f.line(x-340,746,x+340,746,c,6)
    f.note("두 점은 같은 방향으로 같은 만큼 움직입니다." if see else "스틱을 똑같이 밀면 어떤 동작이 나올까요?")
    return f


def passes(i,grab):
    k = min(2,i//360)
    n = 120+min(i,1079)%360
    prompts = ("스틱 두 점을 비교하세요","발밑을 따라가 보세요","먼저 멈추는 쪽은?")
    f = Frame(prompts[k],f"유니티   ·   1배속   {k+1} / 3" if i < 1080 else "유니티   ·   마지막 위치")
    v = measured()[n]
    src = grab("flick",n/60)
    paste(f,src,80,174,1760,456,(80,266,1840,722))
    for j,(cx,c,side) in enumerate(((480,G,"left"),(1440,Y,"right"))):
        if not k:
            f.dot(cx,233,c,60,True)
        x0 = cx-300
        p = (v[side+"X"]+2)/4
        f.line(x0,695,x0+600,695,GRID,9)
        f.line(x0,695,round(x0+600*p),695,c,9)
        f.dot(round(x0+600*p),695,c,14)
        f.text(cx,794,v[side+"State"],46,c)
    return f


def window(i,grab):
    if i < 240:
        f = Frame("스틱을 튕기는 순간","유니티   ·   1/4배속")
        n = 144+i//4
        paste(f,grab("flick",n/60),80,184,1760,456,(80,266,1840,722))
        for side,c,x in (("left",G,480),("right",Y,1440)):
            f.text(x,722,measured()[n][side+"State"],47,c)
        f.note("플릭   ·   스틱을 빠르게 튕기는 동작")
        return f
    f = Frame("대시를 인정하는 시간","유니티   ·   시연용 설정")
    # Advance the white line using 60 Hz samples, not the 120 Hz solver clock.
    until = max(300,mark("07",3,.52))
    step = min(30,(i-240)*30//(until-240))
    src = grab("flick",(146+step)/60)
    cursor = 701+round(870*step/60)
    f.text(1150,235,"같은 입력이 기준에 닿을 때까지 약 0.5초" if step==30 else "흰 선을 따라 시간을 재 볼게요",46,Y)
    for j,(x,label,frac,c,answer) in enumerate(((480,"왼쪽   0.25초",.25,G,"걷기"),(1440,"오른쪽   0.90초",.90,Y,"대시"))):
        y = 391+j*237
        paste(f,src,92,y-91,182,182,(x-59,266,x+59,384))
        f.text(324,y,label,42,c,"l")
        f.line(701,y,1571,y,GRID,15)
        f.line(701,y,round(701+870*frac),y,c,26)
        if step == 30:
            f.text(1724,y,answer,55,c)
    f.line(cursor,311,cursor,706,WHITE,6)
    for y in (391,628):
        f.dot(cursor,y,WHITE,14)
    if i >= mark("07",4,.65):
        f.note("긴 판정 구간 안에 들어온 오른쪽에서만 대시가 나갑니다.")
    else:
        f.note("흰 선은 같고, 색 띠의 길이만 달라요.")
    return f


def outcomes(i,grab):
    dash = i >= mark("08",3,.4)
    f = Frame("공격을 피하고 싶었다면?" if dash else "상자 앞에 멈추고 싶었다면?","유니티   ·   두 가지 목표")
    start = mark("08",3,.4) if dash else 0
    n = min(420,300+(i-start)//2)
    src = grab("flick",n/60)
    f.text(960,184,"0.5배속으로 다시 보기" if n<420 else "같은 이동의 마지막 위치",32,M)
    for j,(cx,label,c) in enumerate(((510,"걷기",G),(1495,"대시",Y))):
        left = 82+912*j
        paste(f,src,left,222,842,414,(cx-352,387,cx+352,733))
        f.text(left+421,714,label,52,c)
        if j == int(dash):
            f.line(left,643,left+842,643,c,9)
    f.note("피하려던 순간에 한 발씩 걷는다면 어떨까요?" if dash else "원하는 만큼만 움직이고 싶은 상황입니다.")
    return f


def logbook(i,grab):
    f = Frame("두 상황을 따로 기록하기","다음 테스트   ·   기록지 예시")
    f.text(102,235,"원한 동작",41,M,"l")
    src = grab("flick",5)
    for j,(cx,goal,c) in enumerate(((470,"실제로 걸음",G),(1450,"실제로 대시",Y))):
        x = 725+579*j
        paste(f,src,x-60,178,120,116,(cx-139,390,cx+139,659))
        f.text(x+102,235,goal,45,c,"l")
    f.line(93,345,1810,345)
    for j,s in enumerate(("상자 앞에 한 걸음","공격을 피해 대시")):
        y = 441+193*j
        f.text(102,y,s,47,WHITE,"l")
        for k in range(2):
            x = 862+k*579
            highlight = j!=k and i >= mark("09",3+j,.4+j*.18)
            if highlight:
                f.d.rounded_rectangle((x-182,y-53,x+182,y+53),radius=14,outline=R,width=5)
            f.text(x,y,"따로 기록" if highlight else "—",44,R if highlight else M)
        f.line(93,y+96,1810,y+96,GRID,3)
    f.note("아직 관찰하기 전입니다. 테스트에서 두 칸을 구별해 보세요.")
    return f


def end(i,grab):
    f = Frame("답답함에서 오늘 할 일까지","한 번 더 정리")
    paste(f,grab("flick",5),80,197,1760,348,(80,386,1840,734))
    now = int(i >= mark("11",2,.29))+int(i >= mark("11",3,.56))
    for k,s in enumerate(("조작감이 별로야","어디서 꼬였지?","다시 해 볼게요")):
        x = 353+k*608
        color = Y if now == k else M
        f.line(x-239,622,x+239,622,color,7)
        f.text(x,708,s,51,color)
        if k < 2:
            f.arrow(x+265,708,x+336,708,G,7)
    f.note("한 걸음을 원했는데 대시가 나온 순간을 다시 봅니다.")
    return f


def render(scene,u,grab):
    n = round(60*REFERENCE_SECONDS[scene])
    if n < MIN_ACTION.get(scene,0):
        raise ValueError((scene,n,MIN_ACTION[scene]))
    i = round(u*n)
    if scene in ("01","10"):
        return game(scene,i,grab).im
    figures = {"02":meeting,"05":setup,"06":passes,"07":window,"08":outcomes,"09":logbook,"11":end}
    if scene in figures:
        return figures[scene](i,grab).im
    if scene == "03":
        return slogans(i).im
    if scene == "04":
        return stop(i).im
    raise KeyError(scene)
