"""WE01. Read the real capture at source seconds, then add only the lesson's cues.

Render with the batch directory on PYTHONPATH. Timestamp zero is the start of
each local file, including the separate audio for pillar. Range ends are open.
The last 190 rows are reserved for clean vs. captioned master assembly.
"""
from functools import lru_cache
import json
from math import pi, sin
from pathlib import Path

from PIL import Image, ImageDraw
from early import BG, G, GRID, M, WHITE, Y, Frame, clamp, ink

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
SOURCE = json.loads((HERE / "source-review.json").read_text("utf-8"))["media"]
PLAN = json.loads((HERE / "edit-blueprint.json").read_text("utf-8"))

# Map each native-audio clip to exactly the same source clock as the visual.
# Tailor the scene lengths to speech. If a window is time-scaled, stretch
# the matching audio interval with pitch preservation, never extend by looping.
# The voice assembly may instead warp progress so these spans play at 1x.
_SOUNDS = {
    "05": ("mansion", .58, 1., 55.5, 61.2),
    "06": ("mansion", 0., 1., 61.2, 86.1),
    "07": ("pillar", .78, 1., 22.1, 27.6),
    "08": ("pillar", 0., .57, 27.6, 34.9),
}
REFERENCE_SECONDS = {s: (b-a)/(end-start) for s, (_,start,end,a,b) in _SOUNDS.items()}


def audio_windows(scene):
    """(visual source key, phase start, phase end, source start s, source end s).

    mansion has embedded audio, pillarAudio is synchronized with pillar at zero.
    All other plates use the voice and music mix only, including freeze frames.
    """
    if scene not in _SOUNDS:
        return ()
    key, start, stop, lo, hi = _SOUNDS[scene]
    duration = REFERENCE_SECONDS[scene]
    seconds = (stop-start)*duration
    if scene == "06" and seconds < hi-lo-.01:
        # Keep both doors at 1x. Omit part of the walk across the dining room.
        assert 13.6 <= seconds < 24.9
        split = 7.2
        second = min(75.65,hi-(seconds-split))
        return ((key,0.,split/duration,lo,lo+split),
                (key,split/duration,1.,second,second+seconds-split))
    # The short pickups must end at the cut into the next action.
    if seconds < hi-lo:
        lo = hi-seconds
    return ((key,start,stop,lo,hi),)


def portion(t, start, end):
    return clamp((t-start)/(end-start))


def glide(t, start, end):
    u = portion(t, start, end)
    return u*u*(3-2*u)


def at(u, lo, hi, fps=60):
    # Last frame with a presentation time strictly before the next clip.
    return min(lo + clamp(u)*(hi-lo), hi - 1/fps)


class Screen(Frame):
    def __init__(self):
        self.im = Image.new("RGB", (1920,1080), BG)
        self.d = ImageDraw.Draw(self.im)


def tag(f, label, x=96, y=76, color=WHITE):
    glyph = ink(label, 43, color)
    f.d.rectangle((x-22,y-39,x+glyph.width+22,y+39),fill=BG)
    f.text(x,y,label,43,color,"l")


@lru_cache(1)
def ui():
    # The real menu is a still, never a fabricated in-game button or click.
    with Image.open(ROOT / SOURCE["ui"]["file"]) as src:
        return src.convert("RGB")


def room(grab, key, moment, label=None, color=WHITE):
    f = Screen()
    # Same pixel spacing as the native mobile pilot. Leave captions clear.
    f.im.paste(grab(key,moment).crop((0,0,1920,890)),(0,0))
    if label:
        tag(f,label,color=color)
    return f


def opening(u,grab):
    if u < .49:
        f = room(grab,"sofa",at(u/.49,0,8.7))
        if u < .16:
            # Only the control strip, not the already-seated web still.
            controls=ui().crop((765,880,997,932)).resize((580,130),Image.Resampling.LANCZOS)
            f.im.paste(controls,(88,64))
            f.d.rectangle((310,74,453,182),outline=Y,width=6)
        return f
    if u < .65:
        return room(grab,"room",at(portion(u,.49,.65),12.5,15))
    return room(grab,"bean",at(portion(u,.65,1),12.1,15.8),"이전 버전  ·  빈백",Y)


def feet(u,grab):
    if u < .27:
        return room(grab,"walk",at(u/.27,.1,5.6),"게임을 만드는 이유")
    if u < .43:
        return room(grab,"sofa",at(portion(u,.27,.43),6.5,8.7),"발을 보세요",G)
    # Three 560x670 source patches, not square tiles that cut off the face.
    f = Screen()
    f.text(960,58,"탁자에 걸리지 않으려면?" if u<.79 else "내가 잘하는 일은 누구에게 도움이 될까?",56,Y)
    for j,(sec,label) in enumerate(((7.0,"앉기"),(7.75,"발 들기"),(8.5,"올려놓기"))):
        x = 96+584*j
        crop = grab("sofa",sec).crop((794,236,1354,906))
        f.im.paste(crop,(x,119))
        f.text(x+280,832,label,48,G)
        if int(3*portion(u,.44,.78)) == j:
            f.line(x,110,x+560,110,Y,8)
    return f


def promise(u,grab):
    if u < .21:
        return room(grab,"room",at(u/.21,37.2,42.6),"하고 싶은 일을 직접 만든다면")
    f = Frame("플레이어와 약속한 하루","가상의 판매 상황")
    # Each original camera has different framing. Include hands and monitor
    # together, the full record deck, and the book in front of the reader.
    subjects = [("책상에서 일하기",37.2,42.6,(350,246,1218,1021)),
                ("음악 틀기",77.1,83.6,(590,228,1318,878)),
                ("책 읽으며 쉬기",12.2,16.7,(792,236,1464,836))]
    for j,(label,lo,hi,box) in enumerate(subjects):
        x = 96+584*j
        t = portion(u,.20+j*.135,.44+j*.135)
        src = grab("room",at(t,lo,hi))
        f.im.paste(src.resize((560,500),Image.Resampling.BILINEAR,box),(x,190))
        f.text(x+280,744,label,43,G if t else M)
        if t:
            f.line(x,692,x+round(560*t),692,Y,7)
    if u>.65:
        f.note("게임을 산 사람이 세 가지를 모두 할 수 있을까요?")
    return f


def back_to_work(u,grab):
    if u < .38:
        f = Frame("출시까지 하루, 어디부터 손볼까요?","가상의 제보")
        f.text(483,228,"새 음악 한 곡 더",46,G)
        f.text(1423,228,"독서 후에 자리로 돌아갈 수 없다면?",42,Y)
        f.im.paste(grab("room",81).crop((573,262,1373,742)),(86,292))
        f.im.paste(grab("room",at(u/.38,13.2,16.0)).crop((684,316,1484,796)),(1034,292))
        f.im.paste(ui().crop((1558,80,1924,170)),(99,310))
        f.line(960,212,960,788,GRID)
        if u>.27:
            f.line(1034,774,1834,774,Y,8)
        return f
    # Listen for the decision before showing the test. Feet at 10 s, standing
    # at 12 s and the chair at 14 s are all played from the native clock.
    duration = REFERENCE_SECONDS.get("04", 16.88)
    if u < .54:
        return room(grab,"room",17.1+(u-.38)*duration,"독서를 마친 다음은?",Y)
    elapsed = (u-.54)*duration
    t = 20.75+elapsed if elapsed < 4.22 else 33.6+elapsed-4.22
    label = ("탁자에서 발 내리기" if t<22.6 else "일어나기" if t<24.8 else
             "책상으로 이동" if t<33.5 else "자리에 앉기" if t<37 else "다시 작업 시작")
    f = room(grab,"room",t)
    tag(f,"정상 복귀 예  ·  "+label,color=G)
    # Read the action from the live wide shot. Mark the contact with the
    # table, then the destination chair, leaving the moving body uncovered.
    if t < 22.5:
        f.line(775,706,891,706,BG,15)
        f.line(775,706,891,706,Y,7)
        f.arrow(613,765,762,711,Y,7)
    elif 33.6 <= t < 36.4:
        f.arrow(935,682,1053,630,Y,7)
    return f


def native(scene,u,grab):
    sequence = audio_windows(scene)
    key,start,stop,lo,hi = next((w for w in sequence if u<w[2]),sequence[-1])
    t = at(portion(u,start,stop),lo,hi,30000/1001 if key=="mansion" else 60)
    src = grab(key,t)
    f = Screen()
    if key=="mansion":
        # Retain the PlayStation recording's own aspect and dark transitions.
        f.im.paste(src.resize((1181,882),Image.Resampling.BILINEAR),(370,4))
        f.text(189,100,"바이오하자드",41,Y)
        f.text(189,160,"1996",35,M)
        # Don't reveal a location before it is actually shown.
        labels = ["저택의 홀","양문","식당","다음 문","복도"]
        step = sum(t>=cut for cut in (61.35,68.3,75.65,82.9))
        for j in range(step+1):
            y=313+102*j
            if j: f.line(94,y-102,94,y,GRID,5)
            color = G if j==step else M
            f.dot(94,y,color,12 if j==step else 8)
            f.text(129,y,labels[j],39,color,"l")
        if 62.3<t<67.15:
            f.text(1735,385,"문틈을",42,G)
            f.text(1735,449,"보세요",42,G)
            # Point into the seam without covering the handle or gap.
            if t>=65.6:
                f.arrow(1125,339,985,393,Y,7)
        elif 75.8<t<81:
            f.text(1735,385,"이번엔",42,Y)
            f.text(1735,449,"어디로?",42,Y)
    else:
        # Remove only the existing pillarbox. Keep the full Game Boy HUD.
        pixel = src.crop((672,0,3168,2160))
        f.im.paste(pixel.resize((1019,882),Image.Resampling.NEAREST),(450,4))
        f.text(218,110,"별의 커비",52,Y)
        f.text(218,183,"게임보이",39,M)
        if scene=="08" and t>=30.15:
            f.text(1699,348,"기둥 위로",43,G)
            f.text(1699,417,"올라가기",43,G)
            if t>30.75:
                f.arrow(1699,746,1699,746-235*glide(t,30.4,31.95),Y,8)
    return f


def assignment(u,grab):
    edge=_SOUNDS["05"][1]
    if u>=edge:
        return native("05",u,grab)
    f=room(grab,"room",at(u/edge,45.1,52.2))
    if u>.26:
        tag(f,"좋아하는 그림  ·  잠든 고양이",color=G)
    return f


def choices(u,grab):
    if u>=.78:
        return native("07",u,grab)
    f=Frame("내가 고를 수 있는 것과 맡게 되는 일","예를 들어 본다면")
    if u<.38:
        for j,(t,label) in enumerate(((66,"낡은 문을 그리는 일"),(71,"다음 방을 설계하는 일"))):
            x=96+880*j
            f.pic(x,194,848,534,grab("mansion",t),(83,126,1363,932))
            f.text(x+424,808,label,44,(G,Y)[j])
        return f
    f.text(385,281,"기획자가 고른 한 구간",44,G)
    f.text(1428,281,"처음 해 보는 사람",44,Y)
    for j,cx in enumerate((385,1428)):
        f.line(cx-263,663,cx+263,663,M,6)
        f.d.rectangle((cx+65,408,cx+185,660),fill=GRID)
        f.line(cx+65,408,cx+185,408,Y,8)
        f.dot(cx-159,634,G,24)
        if not j:
            f.arrow(cx-113,569,cx+72,356,G)
        else:
            f.text(cx-26,507,"?",80,Y)
    f.arrow(758,507,1095,507,M)
    f.note("어디에서 발이 묶일까요?")
    return f

def pillar(u,grab):
    if u<_SOUNDS["08"][2]:
        return native("08",u,grab)
    f=Frame("처음 하는 사람도 기둥을 넘을 수 있게","별의 커비  ·  높이 비교")
    # Use the landing at 32.7. At 32.4 the top of the subject leaves the frame.
    for j,(t,label) in enumerate(((30.4,"기둥 앞"),(31.6,"높이 올리기"),(32.7,"기둥 위"))):
        x=96+584*j
        # Identical vertical range. The camera scrolls horizontally.
        src=grab("pillar",t)
        focus=(2072,2056,1824)[j]
        crop=src.crop((focus-856,0,focus+856,1712))
        f.im.paste(crop.resize((560,560),Image.Resampling.NEAREST),(x,184))
        f.text(x+280,805,label,44,G if u>=.57+.10*j else M)
        if u>=.62+.10*j:
            # Align the guide with the level's upper edge, leaving the path clear.
            edge=x+(438,269,175)[j]
            f.line(edge,344,edge+74,344,BG,15)
            f.line(edge,344,edge+74,344,G,7)
    return f


SHAPES = {"○":G,"△":Y,"□":"#c7b9ed","◇":"#eca996"}


def shape(f,x,y,kind):
    x,y=round(x),round(y)
    c=SHAPES[kind]
    if kind=="○":
        f.dot(x,y,c,30)
    elif kind=="△":
        f.d.polygon([(x,y-34),(x+33,y+25),(x-33,y+25)],fill=c)
    elif kind=="□":
        f.d.rectangle((x-28,y-28,x+28,y+28),fill=c)
    else:
        f.d.polygon([(x,y-35),(x+32,y),(x,y+35),(x-32,y)],fill=c)


def puzzle(f,cx,swap=0.,lift=0.,intent=False,linked=False):
    # An original six-row diagram, not a reconstruction of the game's UI.
    base,step=766,90
    for j in range(4):
        f.line(cx-135+step*j,271,cx-135+step*j,811,GRID,3)
    for j in range(7):
        f.line(cx-135,811-step*j,cx+135,811-step*j,GRID,3)
    for row,kinds in enumerate(PLAN["meteosDiagram"]["topToBottom"]):
        for col,kind in enumerate(kinds):
            if not kind: continue
            x=cx+step*(col-1)
            y=base-step*(5-row)
            if col==1 and row>=4:
                direction = 1 if row==4 else -1
                y+=direction*step*swap
                x+=direction*39*sin(pi*swap)
            moves = row<4 or (row==4 and col!=1) or (row==5 and col==1)
            if moves: y-=180*lift
            shape(f,x,y,kind)
    if intent and swap==0:
        f.d.ellipse((cx-37,729,cx+37,803),outline=WHITE,width=4)
        f.arrow(cx+46,760,cx+46,679,WHITE,6)
    if linked:
        y=round(base-step-180*lift)
        f.d.rounded_rectangle((cx-133,y-41,cx+133,y+41),radius=21,outline=WHITE,width=5)
    if lift>.01:
        f.arrow(cx+181,666,cx+181,615-172*lift,Y,8)


def second_genre(u):
    f=Frame("게임을 잘해야 그 재미도 만들 수 있을까?","원리 도식")
    f.text(468,224,"익숙한 액션 게임",43,G)
    f.line(156,781,820,781,M)
    f.d.rectangle((549,487,711,780),fill=GRID)
    f.line(549,487,711,487,Y,7)
    lift=glide(u,0,.28)
    if lift>.06:
        f.line(340,744,340,744-lift*330,G,6)
    f.dot(340+glide(u,.27,.43)*277,744-lift*330,G,26)
    if lift==1:
        f.text(471,342,"처음 하는 사람도 넘게",38)
    if u>.35:
        f.arrow(823,534,823+round(258*glide(u,.35,.47)),534,M,7)
    if u>.44:
        f.text(1436,224,"낯선 블록 퍼즐",43,Y)
        puzzle(f,1436,intent=u>.82)
    return f


def launch(u):
    f=Frame("세 개를 나란히 놓으면 무엇이 올라갈까?","메테오스  ·  규칙 설명도")
    # First isolate a single swap, then carry the same three pieces and load.
    for j,(cx,label) in enumerate(((358,"한 칸 위로"),(960,"세 개가 만나면"),(1562,"함께 솟구친다"))):
        active = u >= (0,.115,.29)[j]
        f.text(cx,211,label,46,(G if j==0 else Y) if active else M)
    puzzle(f,358,intent=True)
    if u>.08:
        f.arrow(559,534,559+round(192*glide(u,.08,.15)),534,G)
    if u>.115:
        puzzle(f,960,swap=glide(u,.115,.22),linked=u>.22)
    if u>.235:
        f.arrow(1161,534,1161+round(192*glide(u,.235,.31)),534,Y)
    if u>.29:
        puzzle(f,1562,swap=1.,lift=glide(u,.31,.43),linked=True)
        if u>.50:
            f.d.rounded_rectangle((1427,278,1697,540),radius=16,outline=Y,width=4)
    if u>.70:
        f.text(1562,627,"위에 쌓였던 블록",35,Y)
    return f


def rest(u,grab):
    if u<.24:
        return room(grab,"room",at(u/.24,39.5,44.8))
    if u<.55:
        return room(grab,"room",at(portion(u,.24,.55),69.1,76.8),"하루 종일 앉아 있었다면")
    if u<.75:
        return room(grab,"room",at(portion(u,.55,.75),84.1,89.8),"나도 좀 기대고 싶다")
    f=room(grab,"room",15)
    for start,label,x,y,tipx,tipy in [(.75,"등받이",240,287,712,456),(.82,"펼친 책",1580,362,1200,562),(.9,"낮은 탁자",324,695,715,777)]:
        if u<start: continue
        tag(f,label,x,y,G)
        base=x-23 if tipx<x else x+ink(label,43,G).width+23
        f.arrow(base,y,tipx,tipy,G,7)
    return f


def pair(grab,moment,near,mark=False):
    f=Screen()
    for j,(key,label) in enumerate((("bean","빈백"),("room","소파"))):
        x,y=((432,176),(624,222))[j] if near else (398,294)
        left=96+880*j
        f.im.paste(grab(key,moment).crop((x,y,x+848,y+704)),(left,142))
        f.text(left+424,75,label,58,(G,Y)[j])
        if near and mark:
            bx,by=((581,580),(1442,537))[j]
            f.line(bx-80,by,bx+80,by,BG,14)
            f.line(bx-80,by,bx+80,by,(G,Y)[j],7)
    return f


def posture(u,grab):
    if u<.20:
        return room(grab,"bean",at(u/.20,9,11.8))
    if u<.43:
        return pair(grab,at(portion(u,.2,.43),9,11.8),False)
    if u<.8:
        return pair(grab,at(portion(u,.43,.8),12,16.8),True,u>.56)
    return room(grab,"sofa",at(portion(u,.8,1),7.2,8.7),"발이 놓이는 순간",G)


def playtest(u,grab):
    if u<.18:
        return room(grab,"bean",at(u/.18,9,11.7))
    if u<.37:
        return room(grab,"room",at(portion(u,.18,.37),7.1,11.7))
    if u<.73:
        f=pair(grab,13.5,True,mark=u>.55)
        # Let viewers interpret the two poses before prompting a closer look.
        f.d.rectangle((0,0,1919,138),fill=BG)
        f.text(960,74,"지금 뭐 하는 것 같아요?" if u<.55 else "책과 팔이 겹치는 부분을 보세요",56,Y)
        return f
    return room(grab,"sofa",at(portion(u,.73,1),10.2,15.1),"나도 저렇게 쉬고 싶다면",G)


def closing(u,grab):
    if u<.27:
        f=room(grab,"room",at(u/.27,16.8,19.9))
    elif u<.59:
        f=room(grab,"room",at(portion(u,.27,.59),69.3,73.2))
    else:
        f=room(grab,"room",at(portion(u,.59,1),4.8,9.3))
    tag(f,"내가 풀고 싶은 문제" if u<.44 else "플레이어에게 어떤 즐거움이 전해졌나요?",color=Y)
    return f


def render(scene,progress,grab):
    """Return one 1920x1080 RGB picture. `grab` must leave source frames unmodified."""
    u=clamp(progress)
    if scene=="01":
        i = min(995, round(996*u))
        if i<522: return opening(i/522*.49, grab).im
        if i<672: return opening(.49+(i-522)/150*.16, grab).im
        if i<820: return opening(.65+(i-672)/222*.35, grab).im
        return pair(grab,12.5+(i-820)/60,True).im
    if scene=="06": return native(scene,u,grab).im
    if scene=="09": return second_genre(u).im
    if scene=="10": return launch(u).im
    return {
        "02":feet, "03":promise, "04":back_to_work, "05":assignment,
        "07":choices, "08":pillar, "11":rest, "12":posture, "13":playtest, "14":closing
    }[scene](u,grab).im
