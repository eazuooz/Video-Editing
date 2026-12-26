"""GE21 · What a game made from another work has to keep, and where it may add.

Every recording plays at its own speed; where the picture stands still the heading says so. Marks follow positions and
seconds read from the recordings. The two people with one ability and one shared object are our own Unity demonstration with
its own words cut away. The detective, the comic, the puzzle boards, the demons, the monster between the cliffs, the wave of
interest, the two fighters and the notebook are our own drawings; their sizes belong to the drawing only, and none of them is
a picture from the works that are named.
"""
import json
from math import cos, pi, sin
from pathlib import Path

from PIL import Image

from kit import (BG, BLUE, CREAM, DEEP, G, GRID, HAIR, M, POSES, PURPLE, R, SKIN, WHITE, Y, Frame, between, bow, bricks,
                 burst, chip, clamp, cross, dashed, eased, face, frame_box, gait, gauge, glow, hand, joints, mix, panel, person,
                 pic, racer, ramp, ring, shade, smooth, tick, tint, traced)

PAIRS = json.loads(Path(__file__).with_name("subtitle-pairs.json").read_text("utf-8"))["scenes"]


def drafted(cues):
    """Length and cue starts guessed from the number of letters. Only used until a recording sets the clock."""
    w = [len(q["ko"].replace(" ", "").replace("\n", ""))*.1538+.3 for q in cues]
    total = sum(w)+.4
    return total, tuple(sum(w[:k])/total for k in range(len(w)))


# ---- measured in the recordings ----------------------------------------------------------------------
SHOT = (312, 156, 1608, 885)                            # a whole recording as the main picture
B2, N2 = (86, 156, 1382, 885), 1608                     # the same size at the left, and the middle of the notes beside it
TOP, COL = (86, 160, 906, 621), 1370                    # a smaller picture at the top left, and the middle beside it
LEFT, RIGHT = (86, 196, 946, 680), (974, 196, 1834, 680)   # two recordings side by side
SPLASHED, RAISED = 9.1, 8.68                            # splatoon: the roller lands; it is held up high
HELD = (700, 420, 1240, 600)                            # the roller at 8.68
BURIED, LIFTED = 11.95, (440, 120, 900, 360)            # smash: the rival is in the ground; the roller at 11.95
RIVAL = (700, 500, 1400, 1060)                          # and the rival in the ground
TANK = (1114, 565)                                      # splatoon: the tank beside the squid, 3.2 to 8.1
TANK2 = ((7.72, 600, 604), (7.88, 579, 604), (8.04, 570, 610), (8.20, 588, 649), (8.36, 651, 676), (8.52, 735, 655), (8.68, 780, 650))
AIMED = ((9.7, 10.9), (12.6, 13.5), (15.65, 16.12), (17.65, 18.5))   # battlefield: looking down the sights
MIC, INTRO = (235, 340), (610, 672, 1230, 712)          # hades: the microphone; the line under the name
SEA = (0, 0, 1920, 1024)                                # hades without the strip of chat
BIG, BEAM = 26.05, 27.2                                 # cuphead: the screen goes dark; the beam comes out
STRIP, LBOX, LK = (76, 330, 1844, 796), (86, 196, 1834, 657), 1748/1768   # the Unity capture without its own words
ORB, OBJECT, WALK = 6.17, 13.0, 15.25                   # the left ability; the shared object; both walk up to it
PUNCH = 15.8                                            # smash: the flaming punch lands

REFERENCE_SECONDS = {s["id"]: drafted(s["cues"])[0] for s in PAIRS}
CUE_FRAMES = {}
DRAFT = {s["id"]: drafted(s["cues"])[1] for s in PAIRS}

SPLATBY = "스플래툰 3   ·   Squid, Kid, Salmonid   ·   Nintendo"
SMASHBY = "슈퍼 스매시브라더스 얼티밋   ·   공식 소개 영상   ·   Nintendo"
PAIRBY = "스플래툰 3   |   슈퍼 스매시브라더스 얼티밋"
FRONTBY = "배틀필드 1   ·   Gameplay Only   ·   Electronic Arts"
SEABY = "하데스 II   ·   Jamaiplays   ·   Supergiant Games"
CUPBY = "컵헤드   ·   LongplayArchive   ·   Studio MDHR"
OURS = "우리가 만든 Unity 시연"
DRAWN = "우리가 그린 그림"
FAINT = "#7f958c"
NIGHT = "#0c1714"
PAPER = "#f1e9d2"
INKY = "#33261a"
SEPIA = "#a88f62"
COAT = "#a7774c"
LAMP = "#8fc7ff"
KEEP, ADD = G, Y                                        # what is kept; what is added


def tagged(by, on):
    return f"{by}   ·   {'실제 플레이 1배속' if on else '정지 화면'}"


# ---- time ----------------------------------------------------------------------------------------------

def length(s):
    return round(REFERENCE_SECONDS[s]*60)


def starts(s):
    """First frame of every cue, and the end of the scene."""
    n, loc = length(s), CUE_FRAMES.get(s, ())
    given = [loc[k] if len(loc) > k else round(u*n) for k, u in enumerate(DRAFT[s])]
    return [0]+given[1:]+[n]


def cue(s, i):
    """Which cue the frame i is in, how far through it, and all the cue starts."""
    c = starts(s)
    k = max(q for q in range(len(c)-1) if i >= c[q])
    return c, k, (i-c[k])/max(1, c[k+1]-c[k])


def lead(m, j, lo, hi, end=None, last=None):
    """A span that shows the source second hi at frame j and starts no earlier in the source than lo.
    Where the scene has more room than the recording, the first picture waits."""
    x = max(lo, hi-j/60)
    return m, j-round((hi-x)*60), j if end is None else end, x, hi if last is None else last


def spans(s):
    """Footage: (media, first frame, end frame, source second at the first frame, last usable second)."""
    c = starts(s)
    n = c[-1]
    if s == "01":                                      # the roller lands in cue 0; then the other game, and the burying
        go = c[3]+20
        return [lead("dynamo", 100, 7.2, SPLASHED, c[2], 16.4), ("ink", c[2], go, 2.2, 5.2), ("ink", go, n, 11.25, 13.5)]
    if s == "05":
        return [("front", 0, c[2], 21.7, 27.95), lead("front", c[4]+40, 7.5, 15.7, n, 23.4)]
    if s == "07":                                      # the talk first; the stage as cue 2 names it
        return [("siren", 0, c[2], 5.0, 12.8), ("siren", c[2], n, 14.5, 30.)]
    if s == "10":                                      # the screen goes dark as cue 4 begins
        return [lead("cup", c[4]+50, 18., BIG, n, 28.85)]
    if s == "11":                                      # the light late in cue 1; the object early in cue 3
        cut = c[3]+30
        return [lead("boost", c[1]+90, 4.6, ORB, cut, 12.3), ("boost", cut, n, 12.6, 20.4)]
    if s == "12":                                      # one picture runs, then the other
        return [("dynamo", c[2]+20, n, 14., 17.), ("ink", c[3]+70, n, 11.25, 11.98)]
    if s == "13":                                      # the tank is nearly full as cue 2 begins
        return [lead("dynamo", c[2]+2, 3.2, 5.35, n, 8.1), ("ink", c[3]+30, n, 7.45, 8.5)]
    if s == "14":                                      # the punch lands late in cue 3
        go = c[3]+42
        return [("falcon", 0, c[1], 2.15, 4.2), ("falcon", c[1], go, 8., 11.5), ("falcon", go, n, 15.2, 18.85)]
    if s == "16":                                      # one scene again for every line of the answer
        return [("ink", 0, c[2], 11.25, 13.5), ("dynamo", c[2], c[3], 14., 17.), ("front", c[3], c[4], 15.2, 19.),
                ("falcon", c[4], c[5], 15.3, 18.8), ("ink", c[5], n, 11.25, 11.98)]
    return []


def at(s, i, k=None):
    """(media, source second, still running) of one span; before and after it the nearest frame stands still."""
    table = spans(s)
    if k is None:
        k = max([0]+[j for j, r in enumerate(table) if r[1] <= i])
    m, a, b, x, end = table[k]
    b = min(b, a+max(1, round((end-x)*60)))
    return m, x+(max(a, min(b-1, i))-a)/60, a <= i < b and end > x


SOUND = {"dynamo": "dynamoAudio", "ink": "ink", "cup": "cupAudio"}


def audio_windows(s):
    """The game's own sound, at the same second as the picture, where a recording runs."""
    n, out = length(s), []
    for m, a, b, x, end in spans(s):
        b = min(b, a+round((end-x)*60))
        if m in SOUND and b-a >= 84:
            out.append((SOUND[m], max(0, a)/n, b/n, x+(max(0, a)-a)/60, x+(b-a)/60))
    return out


# ---- pieces ---------------------------------------------------------------------------------------------------

def blended(f, keep, u):
    """Show what was drawn since keep was copied at the opacity u."""
    if u < 1:
        f.im.paste(Image.blend(keep, f.im, clamp(u)), (0, 0))


def said(f, x, y, s, size, color, i, start, align="c", frames=12):
    """Words that fade in at the frame start."""
    u = ramp(i, start, frames)
    if u <= 0:
        return
    keep = f.im.copy() if u < 1 else None
    f.text(x, y, s, size, color, align)
    if keep is not None:
        blended(f, keep, u)


def shot(f, src, box=SHOT, crop=None):
    """A recording in a box."""
    pic(f, src, box[0], box[1], box[2]-box[0], box[3]-box[1], crop)
    frame_box(f, box, GRID, 5, 6)


def on(p, box=SHOT, crop=(0, 0, 1920, 1080)):
    """Where a point of a recording lands in its box."""
    k = (box[2]-box[0])/(crop[2]-crop[0])
    return box[0]+(p[0]-crop[0])*k, box[1]+(p[1]-crop[1])*k


def area(q, box=SHOT, crop=(0, 0, 1920, 1080), grow=0):
    """Where a rectangle of a recording lands in its box."""
    a, b = on(q[:2], box, crop)
    x, y = on(q[2:], box, crop)
    return round(a-grow), round(b-grow), round(x+grow), round(y+grow)


def named(f, i, start, end, en, ko, meaning, tone=Y, x=960, y=846, align="c"):
    """The card of a term during its cue; near the end it shrinks into a chip that stays."""
    u = ramp(i, start+2, 10)*(1-ramp(i, end-18, 12)) if i < end else 0.
    if u > 0:
        keep = f.im.copy()
        shade(f, (0, 150, 1920, 900), .74)
        panel(f, (330, 290, 1590, 650), DEEP, tone, 5, 26)
        f.text(960, 356, en, 42, M)
        f.text(960, 458, ko, 92, tone)
        f.text(960, 576, meaning, 40, WHITE)
        blended(f, keep, u)
    chip(f, x, y, f"{ko} ({en})   ·   {meaning}", 28, tone, align, ramp(i, end-12, 12), .84)


def pair(f, a, b, ga=1., gb=1.):
    """Two recordings side by side; ga and gb show each of them."""
    for src, box, u in ((a, LEFT, ga), (b, RIGHT, gb)):
        if u <= 0:
            continue
        keep = f.im.copy() if u < 1 else None
        shot(f, src, box)
        if keep is not None:
            blended(f, keep, u)


def _sleuth(f, x, y, k=1., pose="stand", face=1, hat=True, lit=0., tone=COAT, lamp=False):
    """Our own detective: a brown coat, a cap with two peaks, and a lamp when asked."""
    p = POSES[pose] if isinstance(pose, str) else pose
    person.__wrapped__(f, x, y, k, p, face, tone, None, HAIR)
    j = joints(x, y, k, p, face)
    if hat:
        h = j["head"]
        at_ = lambda a, b: (h[0]+face*a*k, h[1]+b*k)
        f.d.polygon([at_(36*cos(q*pi/12), -5-37*sin(q*pi/12)) for q in range(13)], fill="#7a5433")
        f.d.polygon([at_(a, b) for a, b in ((20, -12), (56, -4), (54, 4), (20, 0))], fill="#5f4027")
        f.d.polygon([at_(a, b) for a, b in ((-20, -12), (-52, -2), (-50, 6), (-20, 0))], fill="#5f4027")
        a, b = at_(0, -42)
        f.d.ellipse((a-6*k, b-6*k, a+6*k, b+6*k), fill="#5f4027")
    if lamp:
        a, b = j["hand"]
        f.d.rounded_rectangle((a-13*k, b-14*k, a+13*k, b+22*k), radius=max(1, round(5*k)), fill=LAMP if lit > 0 else "#5a6b75",
                              outline="#2d3b42", width=max(1, round(4*k)))
        f.d.line((a, b-26*k, a, b-14*k), fill="#2d3b42", width=max(2, round(5*k)))


sleuth = smooth(-190, -300, 190, 30)(_sleuth)


def comic(f, x, y, k, i=0, open_=True):
    """A page of our own comic: three panels with the detective."""
    w, h = 150*k, 200*k
    f.d.rectangle((x-w, y-h, x+w, y+h), fill=PAPER, outline=SEPIA, width=max(3, round(5*k)))
    for a, b, c, d in ((-138, -188, 138, -40), (-138, -28, -6, 188), (6, -28, 138, 188)):
        f.d.rectangle((x+a*k, y+b*k, x+c*k, y+d*k), fill="#dfd3b2", outline=INKY, width=max(2, round(4*k)))
    sleuth(f, x-60*k, y-46*k, .46*k, "point", 1)
    f.d.ellipse((x+36*k, y-168*k, x+126*k, y-108*k), fill=WHITE, outline=INKY, width=max(2, round(3*k)))
    f.text(x+81*k, y-138*k, "!", max(18, round(40*k)), INKY)
    sleuth(f, x-72*k, y+182*k, .62*k, "think", 1)
    person(f, x+72*k, y+182*k, .62*k, "stand", -1, PURPLE)


def film(f, x, y, k, i=0):
    """A strip of film with the detective in its frames."""
    f.d.rectangle((x-210*k, y-84*k, x+210*k, y+84*k), fill="#20302a", outline=GRID, width=max(2, round(4*k)))
    for q in range(3):
        a = x+(-140+140*q)*k
        f.d.rectangle((a-60*k, y-50*k, a+60*k, y+50*k), fill="#cfd8c8")
        sleuth(f, a-14*k+10*q*k, y+48*k, .34*k, gait((i/40+q/3) % 1), 1)
    for q in range(11):
        a = x+(-195+39*q)*k
        for b in (-70, 70):
            f.d.rectangle((a-8*k, y+(b-7)*k, a+8*k, y+(b+7)*k), fill=PAPER)


def novel(f, x, y, k, title="소설", c="#7b4b52"):
    """A closed book."""
    f.d.rounded_rectangle((x-92*k, y-124*k, x+92*k, y+124*k), radius=max(2, round(10*k)), fill=c, outline=PAPER, width=max(2, round(5*k)))
    f.d.rectangle((x-92*k, y-124*k, x-70*k, y+124*k), fill=tint(c, "#000000", .3))
    f.text(x+10*k, y-20*k, title, max(20, round(46*k)), PAPER)
    f.d.line((x-40*k, y+30*k, x+60*k, y+30*k), fill=PAPER, width=max(2, round(4*k)))


def monitor(f, box, c=GRID, fill=NIGHT):
    """A screen on a stand; the inside is free."""
    x0, y0, x1, y1 = box
    m = (x0+x1)/2
    f.d.polygon([(m-40, y1), (m+40, y1), (m+66, y1+44), (m-66, y1+44)], fill="#4c5f58")
    f.d.rounded_rectangle((m-110, y1+40, m+110, y1+54), radius=7, fill="#4c5f58")
    panel(f, box, fill, c, 8, 18)


# ---- 01 · the roller you know at once ------------------------------------------------------------------------------

def s01(grab, i, n):
    c, k, v = cue("01", i)
    m, t, run = at("01", i)
    small = ramp(i, c[4], 16)
    f = Frame("한눈에 알아본 롤러", tagged(SPLATBY if m == "dynamo" else SMASHBY, run) if k < 4 else PAIRBY+"   ·   정지 화면")
    if small < 1:
        shot(f, grab(m, t))
        if m == "dynamo":
            if 8.45 <= t < 8.95 and k == 0:
                box = area(HELD)
                chip(f, 960, box[1]-44, "커다란 롤러", 42, G, "c", ramp(t*60, 8.45*60, 6), .84)
            if k == 1:
                chip(f, 960, 830, "스플래툰 3   ·   2022   ·   닌텐도", 36, Y, "c", ramp(i, c[1]+4, 10), .84)
        elif k == 2:
            chip(f, 960, 830, "슈퍼 스매시브라더스 얼티밋   ·   대전 게임", 38, Y, "c", ramp(i, c[2]+4, 10), .84)
        elif k == 3 and t >= 11.9 and t < 13.2:
            chip(f, 960, 830, "롤러에 밀린 상대가 땅에 묻혔다", 42, Y, "c", ramp(t*60, 11.9*60, 8), .84)
    if small <= 0:
        return f.im
    keep = f.im.copy() if small < 1 else None
    if keep is not None:
        f.d.rectangle((0, 150, 1920, 900), fill=BG)
    pair(f, grab("dynamo", RAISED), grab("ink", BURIED))
    if k == 4:
        u = ramp(i, c[4]+round(.45*(c[5]-c[4])), 12)
        if u > 0:
            frame_box(f, area(HELD, LEFT), KEEP, 7, 14)
            frame_box(f, area(LIFTED, RIGHT), KEEP, 7, 14)
        f.text(516, 736, "바닥을 칠하고 적을 치는 롤러", 38, WHITE)
        f.text(1404, 736, "상대를 땅에 묻는 롤러", 38, WHITE)
        said(f, 960, 822, "하는 일이 달라도 누구인지 보인다", 52, KEEP, i, c[4]+round(.45*(c[5]-c[4])))
    elif k == 5:
        said(f, 960, 742, "결말을 다 아는 팬은", 50, WHITE, i, c[5]+4)
        said(f, 960, 826, "원작이 있는 게임을 왜 살까?", 64, Y, i, c[5]+round(.4*(c[6]-c[5])))
    elif k == 6:
        for q, (x, s, tone) in enumerate(((516, "지켜야 할 것", KEEP), (1404, "더할 것", ADD))):
            u = ramp(i, c[6]+6+34*q, 12)
            if u > 0:
                k2 = f.im.copy() if u < 1 else None
                panel(f, (x-330, 716, x+330, 846), tint(DEEP, tone, .16), tone, 6, 22)
                f.text(x, 780, s, 62, tone)
                if k2 is not None:
                    blended(f, k2, u)
    if keep is not None:
        blended(f, keep, small)
    return f.im


# ---- 02 · a borrowed name ---------------------------------------------------------------------------------------------

def gamebox(f, x, y, k, known, c=BLUE):
    """A box on a shelf; a known one carries the detective."""
    f.d.rounded_rectangle((x-92*k, y-250*k, x+92*k, y), radius=max(2, round(8*k)), fill=PAPER if known else tint(DEEP, c, .35),
                          outline=Y if known else GRID, width=max(3, round((7 if known else 4)*k)))
    if known:
        sleuth(f, x-6*k, y-44*k, .68*k, "point", 1)
        f.text(x, y-24*k, "탐정", max(18, round(30*k)), INKY)
    else:
        f.d.ellipse((x-40*k, y-190*k, x+40*k, y-110*k), fill=tint(DEEP, c, .7))
        f.d.line((x-56*k, y-50*k, x+56*k, y-50*k), fill=tint(DEEP, c, .7), width=max(2, round(8*k)))


def s02(grab, i, n):
    c, k, v = cue("02", i)
    f = Frame("이름을 빌려 온 게임", DRAWN)
    if k <= 2:
        gy = 790
        for q, (fn, y, s) in enumerate(((comic, 290, "만화"), (film, 512, "영화"), (novel, 700, "소설"))):
            u = ramp(i, c[0]+6+26*q, 12)
            if u <= 0:
                continue
            keep = f.im.copy() if u < 1 else None
            fn(f, 262, y, (.56, .78, .70)[q])
            f.text(478, y, s, 48, CREAM)
            if keep is not None:
                blended(f, keep, u)
        monitor(f, (1240, 330, 1810, 690), G if k >= 1 else GRID)
        f.text(1525, 288, "게임", 48, G)
        f.line(560, gy, 1840, gy, GRID, 5)
        # the gate with the stamp
        for a in (820, 1040):
            f.d.rectangle((a-14, 400, a+14, gy), fill="#6b7f78")
        f.d.rectangle((790, 376, 1070, 410), fill="#6b7f78")
        u = 0. if k < 1 else clamp((i-c[1])/max(1, .8*(c[2]-c[1])))
        stamp = ramp(i, c[1]+round(.18*(c[2]-c[1])), 10)
        if stamp > 0:
            r = mix(120, 74, stamp)
            f.d.ellipse((930-r, 300-r, 930+r, 300+r), outline=R, width=8)
            f.text(930, 300, "허락", 50, R)
        else:
            f.text(930, 330, "권리를 가진 쪽", 34, M)
        x = mix(640, 1420, eased(u))
        if x < 1200:
            sleuth(f, x, gy, 1.0, gait(i/34) if 0 < u < 1 else "stand", 1)
        else:
            sleuth(f, clamp((x-1200)/220)*110+1400, 664, 1.0, gait(i/34) if u < 1 else "point", 1)
        named(f, i, c[2], c[3], "Licensed Game", "라이선스 게임", "허락을 받고 다른 작품의 이름과 인물로 만든 게임", Y)
        return f.im
    if k == 3:
        gy = 760
        f.d.rectangle((120, gy, 1800, gy+22), fill="#8a6a4a")
        for q in range(7):
            gamebox(f, 260+234*q, gy, 1.15, q == 3, (BLUE, PURPLE, R, G, M, BLUE, PURPLE)[q])
        u = ramp(i, c[3]+8, 16)
        for q, a in enumerate((330, 700, 1220, 1590)):
            traced(f, [(a, 268), (962+(a-962)*.10, 420)], u, Y, 7, True)
        said(f, 960, 212, "모르는 상자들 사이에서 아는 얼굴이 먼저 보인다", 46, Y, i, c[3]+8)
        return f.im
    f.text(960, 230, "1980년대부터 따라다닌 평가", 54, Y if k == 4 else M)
    for q, (s, y) in enumerate((("알아보는 힘", 360), ("하는 재미", 560))):
        f.text(420, y, s, 50, WHITE, "r")
        for e, (name, tone, a) in enumerate((("원작이 있는 게임", Y, (.92, .48)[q]), ("보통 게임", BLUE, (.40, .78)[q]))):
            u = ramp(i, c[4]+20 if q == 0 else c[5]+6, 26)
            gauge(f, 480, y-44+56*e, 1000, 36, a*u, tone, DEEP)
            f.text(1510, y-26+56*e, name, 34, tone, "l")
    if k == 5:
        frame_box(f, (170, 480, 1834, 660), R, 6, 16)
    said(f, 960, 760, "좋은 작품도 있다   ·   그래도 만들기는 까다롭다", 48, G, i, c[6]+4)
    chip(f, 960, 846, "막대의 길이는 그림   ·   잰 값 아님", 26, M, "c", 1., .6)
    return f.im


# ---- 03 · a finished picture ----------------------------------------------------------------------------------------------

PIECES = ("성격", "말투", "능력", "관계", "사건 순서", "결말")


def board(f, x, y, changed, pinned, now=(), stranger=0.):
    """A portrait and six pieces; changed puts a new piece in the third place, pinned gives how far the pins are in."""
    panel(f, (x, y, x+840, y+440), DEEP, GRID, 5, 22)
    u = clamp(stranger)
    panel(f, (x+20, y+20, x+300, y+420), NIGHT, R if u > .5 else GRID, 5, 14)
    if u < 1:
        sleuth(f, x+150, y+400, 1.32, "point", 1)
    if u > 0:
        keep = f.im.copy()
        panel(f, (x+20, y+20, x+300, y+420), NIGHT, R if u > .5 else GRID, 5, 14)
        person(f, x+160, y+400, 1.32, "strike", 1, PURPLE, None, "#d8c26a")
        blended(f, keep, u)
    for q, s in enumerate(PIECES):
        a, b = x+322+254*(q % 2), y+20+136*(q//2)
        new = q == 2 and changed > 0
        tone = ADD if new else CREAM
        drop = -70*(1-eased(changed)) if new else 0
        lit = q in now
        panel(f, (a, round(b+drop), a+242, round(b+124+drop)), tint(DEEP, tone, .34 if lit or new else .14), tone if lit or new else GRID, 5, 12)
        f.text(a+121, b+66+drop, "벽 타기" if new else s, 42, tone if lit or new else M)
        if pinned > q/6 and not new:
            f.d.ellipse((a+105, b-4, a+137, b+28), fill=R, outline=CREAM, width=3)
            f.d.ellipse((a+113, b+2, a+121, b+10), fill=WHITE)


def s03(grab, i, n):
    c, k, v = cue("03", i)
    f = Frame("이미 완성된 그림", DRAWN)
    pins = ramp(i, c[0]+20, 60)
    free = ramp(i, c[3]+round(.45*(c[4]-c[3])), 16)
    odd = ramp(i, c[4]+round(.25*(c[5]-c[4])), 16)
    now = (0, 4, 5) if k == 1 else tuple(range(6)) if k == 5 else ()
    f.text(480, 206, "새로 만드는 게임", 46, G if k in (2, 3, 5) else M)
    f.text(1440, 206, "원작이 있는 게임", 46, Y if k in (0, 1, 4) else M)
    left = ramp(i, c[2], 14)
    if left > 0:
        keep = f.im.copy() if left < 1 else None
        board(f, 60, 250, free, 0., tuple(range(6)) if k == 5 else (2,) if k == 2 else ())
        if keep is not None:
            blended(f, keep, left)
    else:
        dashed(f, (60, 250, 900, 690), GRID)
        f.text(480, 470, "?", 150, FAINT)
    board(f, 1020, 250, odd, pins, (0, 4) if k == 1 else (), odd)
    if k == 0:
        said(f, 1440, 760, "모든 조각에 못이 박혀 있다", 44, R, i, c[0]+60)
    elif k == 1:
        f.text(1440, 760, "성격도 순서도 정해져 있다", 44, Y)
    elif k == 2:
        said(f, 480, 760, "아직 못이 없다", 44, G, i, c[2]+14)
    elif k == 3:
        said(f, 480, 760, "바꿔도 이 게임의 주인공", 44, G, i, c[3]+round(.5*(c[4]-c[3])))
    elif k == 4:
        said(f, 1440, 760, "낯선 사람이 됐다", 48, R, i, c[4]+round(.3*(c[5]-c[4])))
    elif k == 5:
        said(f, 480, 760, "움직일 수 있는 조각이 많다", 42, G, i, c[5]+4)
        said(f, 1440, 760, "거의 움직일 수 없다", 42, R, i, c[5]+round(.35*(n-c[5])))
    return f.im


# ---- 04 · readers who know the answer ----------------------------------------------------------------------------------------

SUSPECTS = ((PURPLE, "#d8d8d2"), (BLUE, "#2b1f1a"), (R, "#8a5a33"))


def lineup(f, x, y, k, picked=None, u=1., gap=190):
    """Three suspects; picked is circled."""
    for q, (tone, hair) in enumerate(SUSPECTS):
        person(f, x+(q-1)*gap*k, y, .9*k, ("stand", "think", "ready")[q], 1 if q < 1 else -1, tone, None, hair)
    if picked is not None and u > 0:
        ring(f, x+(picked-1)*gap*k, y-120*k, 128*k, R, u, max(4, round(9*k)))


DOCS = ("장부", "편지", "영수증")


def paper(f, x, y, q, shown):
    """One of the three papers on the desk; shown reveals the erased writing."""
    f.d.polygon([(x-130, y-150), (x+124, y-158), (x+136, y+150), (x-122, y+156)], fill=PAPER, outline=SEPIA)
    f.text(x, y-116, DOCS[q], 40, INKY)
    for e in range(4):
        f.d.line((x-88, y-66+38*e, x+(70, 30, 84, 10)[e], y-66+38*e), fill="#b9a986", width=7)
    if shown > 0:
        keep = f.im.copy() if shown < 1 else None
        f.text(x, y+104, ("빈 칸", "밤 9시, 부두", "빈 칸")[q], 38, "#1f5fae" if q == 1 else "#9a8c6a")
        if keep is not None:
            blended(f, keep, shown)


def s04(grab, i, n):
    c, k, v = cue("04", i)
    f = Frame("답을 아는 독자", "우리가 지어낸 만화")
    if k <= 1:
        u = ramp(i, c[1], 14)
        comic(f, 560, 530, 1.62, i)
        f.text(560, 236-46, "탐정 만화", 44, CREAM)
        if k == 0:
            said(f, 1330, 440, "정해진 이야기", 60, WHITE, i, 6)
            said(f, 1330, 540, "= 이미 아는 이야기", 60, Y, i, 40)
        else:
            traced(f, [(840, 530), (1010, 530)], u, Y, 12, True)
            keep = f.im.copy()
            monitor(f, (1050, 320, 1770, 730), G)
            lineup(f, 1410, 690, 1.12)
            f.text(1410, 372, "범인은 누구?", 46, Y)
            blended(f, keep, u)
        return f.im
    if k <= 4:
        monitor(f, (590, 180, 1330, 560), G)
        changed = k == 4
        known = 2 if not changed else 1
        lineup(f, 960, 536, 1.02, known if (k == 3 or k == 4) else None, ramp(i, c[k]+round(.45*(c[k+1]-c[k])), 14) if k >= 3 else 0)
        f.text(960, 222, "범인은 누구?" if not changed else "범인을 바꾼다면", 42, Y)
        gy = 850
        for x, s, tone in ((330, "처음 보는 사람", BLUE), (1590, "만화를 다 읽은 팬", R)):
            person(f, x, gy, 1.18, "think" if x < 900 else "point", 1 if x < 900 else -1, tone, None, HAIR if x < 900 else "#5a3a22")
            f.text(x, 470, s, 38, tone)
        a = ramp(i, c[2]+8, 12)
        if k in (2, 3):
            if a > 0:
                f.text(520, 660, "?", 120, BLUE)
            if k == 3 or i > c[2]+round(.5*(c[3]-c[2])):
                panel(f, (1220, 640, 1480, 790), PAPER, R, 6, 14)
                f.text(1350, 690, "답", 40, INKY)
                person(f, 1350, 782, .28, "ready", -1, R, None, "#8a5a33")
            if k == 3:
                said(f, 520, 770, "수수께끼", 48, BLUE, i, c[3]+8)
                said(f, 1350, 836, "답안지", 48, R, i, c[3]+round(.5*(c[4]-c[3])))
        else:
            u = ramp(i, c[4]+round(.5*(c[5]-c[4])), 12)
            said(f, 960, 760, "그 만화가 아니게 된다", 52, R, i, c[4]+round(.5*(c[5]-c[4])))
            if u > 0:
                cross(f, 1590, 610-250, 46, R, 14)
        return f.im
    # the lamp
    d = c[6]+round(.10*(n-c[6]))
    where = 0 if i < d else mix(0, 2, eased(clamp((i-d)/max(1, .32*(n-d))))) if i < d+.4*(n-d) else mix(2, 1, eased(clamp((i-d-.4*(n-d))/max(1, .25*(n-d)))))
    xs = lambda q: 760+390*q
    gy = 850
    f.d.rectangle((560, 690, 1800, 716), fill="#6b4f39")
    for q in (620, 1740):
        f.d.rectangle((q-12, 716, q+12, gy), fill="#5a422f")
    f.line(90, gy, 1830, gy, GRID, 5)
    on_ = ramp(i, c[5]+round(.5*(c[6]-c[5])), 14)
    sleuth(f, 300, gy, 1.55, "point", 1, True, on_, COAT, True)
    tip = joints(300, gy, 1.55, "point", 1)["hand"]
    for q in range(3):
        near = clamp(1-abs(where-q)*1.7) if k == 6 else 0.
        paper(f, xs(q), 510, q, near*on_)
    if on_ > 0:
        layer = Image.new("RGBA", f.im.size, (0, 0, 0, 0))
        from PIL import ImageDraw
        g = ImageDraw.Draw(layer)
        tx = xs(where) if k == 6 else 640
        g.polygon([(tip[0]+16, tip[1]), (tx-150, 350), (tx+150, 350), (tx+150, 672), (tx-150, 672)], fill=(143, 199, 255, round(70*on_)))
        f.im.paste(Image.alpha_composite(f.im.convert("RGBA"), layer).convert("RGB"), (0, 0))
    if k == 5:
        said(f, 1150, 240, "탐정만 가진 등   ·   지워진 글씨가 보인다", 46, LAMP, i, c[5]+round(.35*(c[6]-c[5])))
    else:
        said(f, 1150, 240, "어디를 비출까?", 62, Y, i, c[6]+round(.3*(n-c[6])))
    return f.im


# ---- 05 · a war whose end is known ---------------------------------------------------------------------------------------------

def s05(grab, i, n):
    c, k, v = cue("05", i)
    m, t, run = at("05", i)
    f = Frame("끝을 아는 전쟁", tagged(FRONTBY, run))
    shot(f, grab(m, t), B2)
    if k == 1:
        chip(f, 734, 210, "배틀필드 1   ·   2016   ·   일렉트로닉 아츠", 34, Y, "c", ramp(i, c[1]+4, 10), .84)
    if k == 3:
        chip(f, 734, 210, "원작이 있는 게임은 아니다", 40, WHITE, "c", ramp(i, c[3]+4, 10), .84)
    if k >= 2 and any(a <= t < b for a, b in AIMED):
        a, b = on((958, 590), B2)
        ring(f, a, b, 96, Y, 1., 7)
    if k == 4:
        chip(f, 734, 210, "지금 무엇을 할지는 내가 정한다", 40, Y, "c", ramp(i, c[4]+round(.4*(c[5]-c[4])), 10), .84)
    # the line of time beside the picture
    x = 1500
    f.d.line((x, 230, x, 800), fill=GRID, width=10)
    u = ramp(i, c[2]+4, 14)
    f.d.ellipse((x-20, 800-20, x+20, 800+20), fill=R if u > 0 else GRID)
    if u > 0:
        said(f, 1545, 776, "전쟁의 끝", 42, R, i, c[2]+4, "l")
        said(f, 1545, 828, "누구나 안다", 32, M, i, c[2]+20, "l")
    f.d.ellipse((x-14, 230-14, x+14, 230+14), fill=GRID)
    f.text(1545, 230, "1차 세계 대전", 38, WHITE, "l")
    w = 440+60*sin(i/50)
    if k >= 4:
        glow(f, x, 480, 70, Y, .8)
        f.d.ellipse((x-26, 454, x+26, 506), fill=Y)
        said(f, 1545, 456, "지금 이 순간", 42, Y, i, c[4]+4, "l")
        said(f, 1545, 510, "내 손에 있다", 34, WHITE, i, c[4]+16, "l")
    if k == 5:
        frame_box(f, (1428, 400, 1836, 556), Y, 6, 16)
        frame_box(f, (1428, 740, 1836, 866), R, 6, 16)
        chip(f, 734, 210, "결말은 그대로   ·   그 안에 할 일", 42, WHITE, "c", ramp(i, c[5]+4, 10), .84)
    return f.im


# ---- 06 · a setting that became play --------------------------------------------------------------------------------------------

@smooth(-120, -230, 120, 12)
def demon(f, x, y, k=1., c=PURPLE, kind=0, sway=0.):
    """A horned spirit, our own drawing: 0 tall horns, 1 round with wings, 2 both together."""
    d = f.d
    p = lambda a, b: (x+(a+sway*(-b/200)*10)*k, y+b*k)
    if kind in (1, 2):
        for s in (-1, 1):
            d.polygon([p(s*40, -120), p(s*112, -178), p(s*104, -120), p(s*84, -112), p(s*78, -84), p(s*40, -76)], fill=tint(c, "#000000", .3))
    d.polygon([p(-58, -140), p(58, -140), p(66, -70), p(44, -16), p(24, -40), p(4, -4), p(-20, -40), p(-46, -12), p(-66, -70)], fill=c)
    a, b = p(0, -140)
    d.ellipse((a-60*k, b-54*k, a+60*k, b+54*k), fill=c)
    horn = 78 if kind != 1 else 36
    for s in (-1, 1):
        d.polygon([p(s*22, -184), p(s*52, -168), p(s*(58 if kind != 1 else 44), -170-horn*.62)], fill=CREAM)
        a, b = p(s*22, -146)
        d.ellipse((a-13*k, b-11*k, a+13*k, b+11*k), fill=Y)
        d.ellipse((a-5*k, b-7*k, a+5*k, b+7*k), fill="#201410")
    d.line([p(-26, -112), p(-10, -102), p(10, -102), p(26, -112)], fill="#201410", width=max(2, round(6*k)), joint="curve")
    if kind == 2:
        d.polygon([p(-14, -78), p(14, -78), p(0, -50)], fill=Y)


SPIRITS = ((PURPLE, 0), ("#4f9e8c", 1), ("#c4674f", 0))


def computer(f, x, y, k, i, lit):
    """An old computer with a circle on its screen."""
    f.d.rounded_rectangle((x-150*k, y-220*k, x+150*k, y), radius=round(16*k), fill="#c9c2ae", outline="#8d8670", width=5)
    f.d.rectangle((x-120*k, y-194*k, x+120*k, y-36*k), fill="#10231c")
    f.d.rounded_rectangle((x-180*k, y+8*k, x+180*k, y+52*k), radius=round(8*k), fill="#b5ae9a", outline="#8d8670", width=4)
    for q in range(9):
        f.d.rectangle((x+(-160+36*q)*k, y+18*k, x+(-136+36*q)*k, y+40*k), fill="#8d8670")
    if lit > 0:
        ring(f, x, y-115*k, 62*k, G, lit, max(4, round(7*k)))
        for q in range(5):
            t = -pi/2+q*4*pi/5
            t2 = -pi/2+(q+1)*4*pi/5
            if lit > q/5:
                f.d.line((x+58*k*cos(t), y-115*k+58*k*sin(t), x+58*k*cos(t2), y-115*k+58*k*sin(t2)), fill=G, width=max(3, round(4*k)))


def s06(grab, i, n):
    c, k, v = cue("06", i)
    f = Frame("설정이 놀이가 될 때", "우리가 그린 그림   ·   실제 게임 화면 아님")
    gy = 790
    if k == 0:
        for q, (s, tone) in enumerate((("이야기", M), ("인물", M), ("설정", Y))):
            panel(f, (180+540*q, 250, 660+540*q, 400), tint(DEEP, tone, .15), tone if q == 2 and i > c[0]+50 else GRID, 6, 20)
            f.text(420+540*q, 326, s, 58, tone)
        u = ramp(i, c[0]+60, 24)
        traced(f, [(1500, 410), (1500, 520), (960, 520), (960, 580)], u, Y, 10, True)
        if u >= 1:
            panel(f, (560, 596, 1360, 756), DEEP, G, 6, 22)
            f.text(960, 678, "게임의 뼈대", 66, G)
    elif k <= 2:
        f.line(120, gy, 1800, gy, GRID, 5)
        novel(f, 420, gy-126*1.7-6, 1.7, "소설")
        said(f, 420, 262, "여신전생의 출발점", 44, CREAM, i, c[1]+10)
        if k == 1:
            said(f, 420, 850, "1986", 48, CREAM, i, c[1]+20)
            u = ramp(i, c[1]+round(.45*(c[2]-c[1])), 24)
            traced(f, [(640, 560), (1180, 560)], u, Y, 12, True)
            if u >= 1:
                pad(f, 1430, 540, 2.1, G)
                said(f, 1430, 262, "1987년 게임으로", 44, G, i, c[1]+round(.45*(c[2]-c[1]))+24)
                said(f, 1430, 850, "1987", 48, G, i, c[1]+round(.45*(c[2]-c[1]))+24)
        if k == 2:
            lit = ramp(i, c[2]+8, 40)
            traced(f, [(610, 560), (760, 560)], ramp(i, c[2], 14), CREAM, 9, True)
            person(f, 860, gy, 1.2, "point", 1, BLUE)
            computer(f, 1150, gy-56, 1.05, i, lit)
            u = ramp(i, c[2]+round(.45*(c[3]-c[2])), 24)
            if u > 0:
                keep = f.im.copy()
                glow(f, 1560, 600, 210, PURPLE, .7)
                demon(f, 1560, gy-20+60*(1-u), 1.75, PURPLE, 0, sin(i/16))
                blended(f, keep, u)
            said(f, 1150, 262, "컴퓨터로 악마를 불러낸다", 46, Y, i, c[2]+round(.35*(c[3]-c[2])))
    elif k <= 4:
        monitor(f, (150, 200, 1770, 760), G)
        f.line(200, 700, 1720, 700, GRID, 4)
        person(f, 330, 698, 1.1, "point", 1, BLUE)
        pick = k == 4
        turn = 0 if not pick else min(2, int((i-c[4])/max(1, (c[5]-c[4]))*5)) if i < c[4]+.6*(c[5]-c[4]) else 1
        if not pick:
            u = ramp(i, c[3]+10, 24)
            demon(f, 640+0*u, 698, 1.35*max(.05, u), SPIRITS[1][0], SPIRITS[1][1], sin(i/16))
            demon(f, 1480, 698, 1.5, "#8d979b", 0, sin(i/19))
            f.text(640, 258, "내 편", 46, G)
            f.text(1480, 258, "맞서는 적", 46, R)
            hit = ramp(i, c[3]+round(.55*(c[4]-c[3])), 16)
            traced(f, [(780, 560), (1320, 560)], hit, Y, 12, True)
            if hit >= 1:
                burst(f, 1370, 560, 1.2, Y, i/9)
        else:
            f.text(960, 262, "누구를 부를까?", 58, Y)
            for q, (tone, kind) in enumerate(SPIRITS):
                x = 760+330*q
                lit = q == turn
                panel(f, (x-145, 320, x+145, 688), tint(NIGHT, tone, .2 if lit else .05), Y if lit else GRID, 8 if lit else 4, 18)
                demon(f, x, 670, 1.25, tone, kind, sin(i/16+q))
        said(f, 960, 850, "읽던 장면이 손으로 고르는 일이 됐다" if pick else "소설의 소환이 게임의 전투로", 44, Y if pick else G, i, c[k]+round(.4*(c[k+1]-c[k])))
    elif k == 5:
        u = eased(clamp((i-c[5])/max(1, .5*(c[6]-c[5]))))
        f.line(200, gy, 1720, gy, GRID, 5)
        if u < 1:
            demon(f, mix(480, 900, u), gy, 1.7, SPIRITS[0][0], 0, sin(i/16))
            demon(f, mix(1440, 1020, u), gy, 1.7, SPIRITS[1][0], 1, sin(i/16+1))
        else:
            glow(f, 960, 580, 300, Y, .7)
            demon(f, 960, gy, 2.1, "#b06fd0", 2, sin(i/16))
        f.text(480 if u < .5 else 330, 262, "소설에서 온 것   ·   소환", 40, CREAM, "c" if u < .5 else "c")
        said(f, 1480, 262, "게임이 더한 것   ·   합체", 40, ADD, i, c[5]+round(.45*(c[6]-c[5])))
    else:
        u = ramp(i, c[6]+4, 30)
        traced(f, [(560, 800), (560, 640), (700, 500), (1500, 500)], 1., "#6b7f78", 26)
        traced(f, [(960, 500), (1100, 340), (1500, 300)], u, Y, 18)
        novel(f, 360, 690, .9, "소설")
        f.text(1240, 560, "여신전생", 60, WHITE)
        said(f, 1620, 300, "페르소나", 60, Y, i, c[6]+24)
        f.text(960, 212, "한 줄기에서 갈라져 나온 시리즈", 44, M)
    return f.im


# ---- 07 · a sea monster with a microphone -------------------------------------------------------------------------------------------

@smooth(-230, -330, 230, 170)
def scylla(f, x, y, k=1., phase=0.):
    """The monster of the myth between two cliffs, our own drawing."""
    d = f.d
    p = lambda a, b: (x+a*k, y+b*k)
    w = lambda n: max(2, round(n*k))
    d.rectangle((*p(-230, 90), *p(230, 170)), fill="#274b61")
    for q in range(6):
        a = -210+80*q+8*sin(phase/14+q)
        d.arc((*p(a, 84), *p(a+60, 112)), 180, 360, fill="#6fa9c4", width=w(5))
    d.polygon([p(-230, -330), p(-150, -300), p(-120, -120), p(-140, 90), p(-230, 90)], fill="#59646a")
    d.polygon([p(230, -300), p(168, -260), p(150, -60), p(170, 90), p(230, 90)], fill="#4c565b")
    for q in range(6):
        bx, tip = -128+16*q, (-96+46*q, -196+34*abs(q-2.5)+10*sin(phase/12+q))
        pts = [p(bx, -60+10*q), p(mix(bx, tip[0], .4)-14, -150+16*q), p(*tip)]
        d.line(pts, fill="#4f9e8c", width=w(18), joint="curve")
        a, b = pts[-1]
        d.ellipse((a-20*k, b-16*k, a+24*k, b+16*k), fill="#4f9e8c")
        d.ellipse((a+2*k, b-9*k, a+11*k, b), fill=Y)
        d.polygon([p(tip[0]+14, tip[1]+2), p(tip[0]+40, tip[1]-6), p(tip[0]+40, tip[1]+14)], fill="#8c3b36")
    d.polygon([p(-40, 92), p(120, 92), p(98, 122), p(-18, 122)], fill="#8a5a3a")
    d.line([p(40, 92), p(40, 6)], fill="#6b4f39", width=w(8))
    d.polygon([p(46, 10), p(46, 78), p(104, 78)], fill=CREAM)
    for a in (-8, 18):
        d.ellipse((*p(a-9, 66), *p(a+9, 84)), fill=SKIN)


def s07(grab, i, n):
    c, k, v = cue("07", i)
    m, t, run = at("07", i)
    f = Frame("마이크를 쥔 바다 괴물", tagged(SEABY, run))
    box = (86, 170, 1382, 861)
    shot(f, grab(m, t), box, SEA)
    if m == "siren" and t < 13:
        if k == 0:
            q = area(INTRO, box, SEA, 6)
            frame_box(f, q, G, 5, 8)
            chip(f, (q[0]+q[2])/2, q[3]+34, "스킬라   ·   바다의 재앙", 34, G, "c", ramp(i, 12, 12), .86)
        if k == 1:
            a, b = on(MIC, box, SEA)
            u = ramp(i, c[1]+round(.45*(c[2]-c[1])), 12)
            ring(f, a, b, 100, Y, u, 8)
            chip(f, a+118, b-20, "마이크", 44, Y, "l", u, .86)
    if k == 2:
        chip(f, 734, 826, "공연장   ·   노래하는 스킬라와 악단", 40, Y, "c", ramp(i, c[2]+14, 12), .84)
    x = 1610
    keep = f.im.copy()
    if k <= 3:
        scylla(f, x, 466, .9, i)
        f.text(x, 654, "신화 속 스킬라", 38, CREAM)
        f.text(x, 696, "우리가 그린 그림", 26, FAINT)
        blended(f, keep, ramp(i, 4, 14))
    if k == 3:
        said(f, x, 768, "그대로   ·   바다 괴물", 34, KEEP, i, c[3]+8)
        said(f, x, 824, "새로 지음   ·   공연", 36, ADD, i, c[3]+round(.5*(c[4]-c[3])))
    if k >= 4:
        f.text(x, 226, "바꿔도 되는 폭", 42, M)
        for q, (s, sub, tone, u0, w) in enumerate((("신화", "여러 모습으로 이어졌다", G, c[4]+6, 380), ("또렷한 원작", "한 모습을 기억한다", R, c[5]+6, 130))):
            y = 360+250*q
            u = ramp(i, u0, 20)
            if u <= 0:
                continue
            f.text(x, y, s, 48, tone)
            a = w*eased(u)/2
            f.d.line((x-a, y+66, x+a, y+66), fill=tone, width=16)
            for z in (-1, 1):
                f.d.line((x+z*a, y+44, x+z*a, y+88), fill=tone, width=10)
            f.text(x, y+126, sub, 32, WHITE)
        f.text(x, 838, "폭은 그림   ·   잰 값 아님", 24, FAINT)
    return f.im


# ---- 08 · what fans came to buy ----------------------------------------------------------------------------------------------------

def tipping(i):
    """The detective's habit: a hand that goes up to the cap now and then."""
    u = clamp(1.6*sin(i/22)-.4)
    base = POSES["stand"]
    up = (6, 2, -6, -2, 120, 168, -8, 4, 2)
    return tuple(mix(a, b, u) for a, b in zip(base, up))


def flashy(i):
    """A hero in quick, showy moves."""
    q = (i//22) % 3
    a, b = (("strike", "cheer"), ("cheer", "ready"), ("ready", "strike"))[q]
    return between(a, b, (i % 22)/21)


def s08(grab, i, n):
    c, k, v = cue("08", i)
    f = Frame("팬이 사러 온 것", DRAWN)
    gy = 862
    L, Q = (86, 190, 706, 590), (1214, 190, 1834, 590)
    lean = 0. if k < 3 else 1. if k == 3 else -1.
    show = ramp(i, c[1], 14) if k >= 1 else 0.
    monitor(f, L, R if k == 3 else GRID)
    monitor(f, Q, G if k in (1, 2, 4, 5) else GRID)
    if k >= 3:
        jump = 34*abs(sin(i/11))
        person(f, 370, 572-jump, .92, flashy(i), 1, PURPLE, None, "#d8c26a")
        burst(f, 520, 420, .9, Y, i/10)
        f.text(396, 232, "움직임은 화려하다", 36, WHITE)
        said(f, 396, 688, "그 사람 같지 않다", 42, R, i, c[3]+round(.45*(c[4]-c[3])))
    else:
        f.text(396, 390, "새로운 규칙" if k >= 1 else "?", 56 if k >= 1 else 130, FAINT)
    if show > 0:
        keep = f.im.copy() if show < 1 else None
        sleuth(f, 1524, 576, 1.02, tipping(i) if k != 2 or v < .6 else "point", 1, True, 1. if k == 2 and v >= .6 else 0., COAT, k == 2 and v >= .6)
        f.text(1524, 232, "좋아하던 그대로", 40, G)
        if keep is not None:
            blended(f, keep, show)
        if k == 2:
            for q, (s, x, y) in enumerate((("말투", 1330, 330), ("버릇", 1330, 420), ("필살기", 1330, 510))):
                chip(f, x, y, s, 38, Y, "c", ramp(i, c[2]+round((.12+.26*q)*(c[3]-c[2])), 10), .84)
        if k >= 4:
            said(f, 1524, 688, "딱 그 사람이다", 42, G, i, c[4]+round(.4*(c[5]-c[4])))
    else:
        f.text(1524, 390, "?", 130, FAINT)
    x = 960+(0 if k < 3 else -70*ramp(i, c[3], 24) if k == 3 else mix(-70, 90, ramp(i, c[4], 26)))
    person(f, x, gy, 1.24, "think" if k < 1 else "point" if k in (1, 2, 4) else "stand" if k == 3 else "cheer", 1 if k != 3 else -1, BLUE, None, "#5a3a22")
    smile = 1. if k in (1, 2, 4, 5) else 0.
    face(f, 960, 330, .62, smile*ramp(i, c[max(1, k)], 12) if k else 0., 1. if k == 3 else 0., shirt=BLUE)
    f.text(960, 480, "원작 팬", 40, BLUE)
    if k <= 5:
        named(f, i, c[5]+round(.3*(n-c[5])), n+40, "Faithfulness", "원작 충실도", "팬이 좋아하던 모습을 지키는 정도", G)
    return f.im


# ---- 09 · one of many ways -------------------------------------------------------------------------------------------------------------

def figure(f, x, y, k):
    """A small statue of the detective on a stand."""
    f.d.ellipse((x-70*k, y-14*k, x+70*k, y+18*k), fill="#6b7f78")
    sleuth(f, x, y, .62*k, "point", 1)


def fair(f, x, y, k):
    """An event: a small stage with flags."""
    f.d.rectangle((x-110*k, y-10*k, x+110*k, y+18*k), fill="#8a6a4a")
    f.d.line((x-100*k, y-10*k, x-100*k, y-150*k), fill=M, width=max(3, round(6*k)))
    f.d.line((x+100*k, y-10*k, x+100*k, y-150*k), fill=M, width=max(3, round(6*k)))
    for q in range(5):
        a = x+(-80+40*q)*k
        f.d.polygon([(a-18*k, y-150*k), (a+18*k, y-150*k), (a, y-116*k)], fill=(R, Y, G, BLUE, PURPLE)[q])
    f.d.line((x-100*k, y-150*k, x+100*k, y-150*k), fill=M, width=max(3, round(5*k)))
    for q in range(3):
        person(f, x+(-52+52*q)*k, y-10*k, .36*k, "cheer", 1, (BLUE, G, R)[q])


def pad(f, x, y, k, c=G):
    """A game controller."""
    f.d.rounded_rectangle((x-90*k, y-44*k, x+90*k, y+40*k), radius=round(38*k), fill=c)
    for s in (-1, 1):
        f.d.ellipse((x+s*74*k-34*k, y-10*k, x+s*74*k+34*k, y+74*k), fill=c)
    f.d.rectangle((x-64*k, y-12*k, x-28*k, y), fill=NIGHT)
    f.d.rectangle((x-52*k, y-24*k, x-40*k, y+12*k), fill=NIGHT)
    for a, b, tone in ((40, -20, Y), (60, -2, R), (40, 14, BLUE), (22, -2, WHITE)):
        f.d.ellipse((x+(a-8)*k, y+(b-8)*k, x+(a+8)*k, y+(b+8)*k), fill=tone)


def wave(u):
    """Interest over time in our drawing."""
    return .12+.86*max(0., sin(pi*clamp((u-.12)/.52)))**1.4


def s09(grab, i, n):
    c, k, v = cue("09", i)
    f = Frame("작품을 즐기는 여러 길", DRAWN)
    if k <= 2:
        spots = ((330, 330, "만화"), (330, 700, "영상"), (960, 760, "모형"), (1590, 700, "행사"), (1590, 330, "게임"))
        step = -1 if k == 0 else 4 if k == 2 else min(3, int(v*4.2))
        panel(f, (750, 220, 1170, 640), DEEP, Y, 6, 210)
        sleuth(f, 960, 616, .98, "point", 1)
        f.text(960, 290, "좋아하는 작품", 32, Y)
        for q, (x, y, s) in enumerate(spots):
            lit = q == step or k == 0 and q == 4 and v > .45
            seen = k == 2 or k == 0 or q <= step
            traced(f, [(mix(960, x, .40), mix(430, y, .40)), (mix(960, x, .62), mix(430, y, .62))] if q != 2 else [(960, 644), (960, 664)],
                   1., Y if lit else GRID, 8)
            if q == 0:
                comic(f, x, y-14, .56)
            elif q == 1:
                film(f, x, y-10, .86, i)
            elif q == 2:
                figure(f, x, y+72, 1.0)
            elif q == 3:
                fair(f, x, y+62, 1.0)
            else:
                pad(f, x, y-16, 1.25, G if lit or k == 2 else "#4d6a62")
            f.text(x if q != 2 else x+150, y+(130 if q != 2 else 20), s, 42, Y if lit else WHITE if seen else M)
            if lit:
                frame_box(f, (x-250, y-150, x+250, y+168) if q != 2 else (x-230, y-96, x+230, y+110), Y, 6, 18)
        return f.im
    x0, x1, yb, h = 180, 1740, 720, 320
    pts = [(mix(x0, x1, q/80), yb-h*wave(q/80)) for q in range(81)]
    f.d.polygon([(x0, yb)]+pts+[(x1, yb)], fill="#143029")
    traced(f, pts, 1. if k > 3 else ramp(i, c[3], 40), G, 8)
    f.line(x0, yb, x1, yb, GRID, 6)
    f.text(x0, 766, "처음", 34, M, "l")
    f.text(x1, 766, "시간", 34, M, "r")
    f.text(190, 230, "작품에 쏠린 관심", 40, G, "l")
    f.text(780, 766, "영상이 나오는 때", 36, CREAM)
    places = ((.38, "한창일 때", Y, 4), (.80, "식은 뒤", R, 5))
    for u0, s, tone, when in places:
        if k < when:
            continue
        x, y = mix(x0, x1, u0), yb-h*wave(u0)
        drop = 40*(1-eased(ramp(i, c[when]+4, 18)))
        pad(f, x, y-84-drop, 1.05, tone)
        said(f, x, y-176, s, 44, tone, i, c[when]+12)
        if ramp(i, c[when]+4, 18) >= 1:
            person(f, x+190, yb, .92, "cheer" if when == 4 else "stand", -1, BLUE, None, "#5a3a22")
            person(f, x+290, yb, .92, "cheer" if when == 4 else "think", -1, PURPLE)
    if k == 3:
        said(f, 960, 850, "같은 게임도 나오는 때에 따라 다르게 맞는다", 42, WHITE, i, c[3]+20)
    chip(f, 960, 850, "물결의 높이는 우리가 정한 그림   ·   잰 값 아님", 26, M, "c", ramp(i, c[4], 12), .6)
    return f.im


# ---- 10 · to own and to play ----------------------------------------------------------------------------------------------------------------

def showdown(f, box, i, u):
    """Two drawn fighters; at the hit the picture turns into a wide film-like close-up."""
    x0, y0, x1, y1 = box
    panel(f, box, NIGHT, GRID, 5, 14)
    mid, gy = (x0+x1)/2, y1-26
    near = eased(clamp(u*1.6))
    k = mix(.8, 1.18, near)
    if near > .3:
        for q in range(14):
            t = q/14*2*pi+i/40
            f.d.line((mid+130*cos(t), (y0+y1)/2+80*sin(t), mid+330*cos(t), (y0+y1)/2+150*sin(t)), fill="#5b4a22", width=6)
    person(f, mid-mix(190, 88, near), gy, k, between("ready", "strike", near), 1, "#e98a3a", None, "#e6c34f")
    person(f, mid+mix(190, 110, near), gy, k, between("ready", "fall", near), -1, "#4a78b5", None, "#24344a")
    if near >= 1:
        burst(f, mid+18, gy-170, 1.3, Y, i/8)
    bar = round(46*near)
    if bar > 0:
        f.d.rectangle((x0+4, y0+4, x1-4, y0+4+bar), fill="#000000")
        f.d.rectangle((x0+4, y1-4-bar, x1-4, y1-4), fill="#000000")


def s10(grab, i, n):
    c, k, v = cue("10", i)
    m, t, run = at("10", i)
    f = Frame("갖고 싶은 것과 하고 싶은 것", tagged(CUPBY, run) if k >= 2 else DRAWN)
    if k <= 1:
        for q, (x, s, sub, tone) in enumerate(((500, "하는 재미", "손으로 고르고 움직인다", Y), (1420, "보는 매력", "갖고 싶고 보고 싶다", BLUE))):
            u = ramp(i, c[1]+4 if q == 0 else c[1]+round(.38*(c[2]-c[1])), 12) if k else 0.
            panel(f, (x-370, 220, x+370, 780), tint(DEEP, tone, .16*u), tone if u > .5 else GRID, 6, 24)
            if q == 0:
                pad(f, x, 440, 2.0, tone if u > .5 else "#4d6a62")
            else:
                figure(f, x, 560, 1.7)
            if u > 0:
                said(f, x, 660, s, 62, tone, i, c[1]+4 if q == 0 else c[1]+round(.38*(c[2]-c[1])))
                said(f, x, 730, sub, 36, WHITE, i, c[1]+4 if q == 0 else c[1]+round(.38*(c[2]-c[1])))
            else:
                f.text(x, 680, "?", 90, FAINT)
        return f.im
    src = grab(m, t)
    small = ramp(i, c[5], 16)
    if small < 1:
        shot(f, src)
        if k == 2:
            chip(f, 960, 212, "컵헤드   ·   2017   ·   원작이 있는 게임은 아니다", 36, Y, "c", ramp(i, c[2]+4, 10), .84)
        elif k == 3:
            chip(f, 960, 212, "한 장씩 손으로 그린 움직임", 44, WHITE, "c", ramp(i, c[3]+round(.4*(c[4]-c[3])), 10), .84)
        elif k == 4 and t >= BIG:
            chip(f, 960, 212, "화면이 어두워진다" if t < BEAM else "흰 줄기가 뿜어져 나온다", 44, Y, "c", ramp(t*60, (BIG if t < BEAM else BEAM)*60, 8), .84)
    if small <= 0:
        return f.im
    keep = f.im.copy() if small < 1 else None
    if keep is not None:
        f.d.rectangle((0, 150, 1920, 900), fill=BG)
    shot(f, src, (86, 190, 906, 651))
    showdown(f, (1010, 190, 1830, 651), i, clamp((i-c[5]-20)/70))
    f.text(496, 160+534, "컵헤드의 큰 기술", 38, WHITE)
    f.text(1420, 694, "대전 게임의 필살기   ·   우리가 그린 그림", 34, WHITE)
    if k == 5:
        said(f, 960, 800, "보는 것만으로 즐거운 한 순간", 50, BLUE, i, c[5]+round(.5*(c[6]-c[5])))
    else:
        for q, (s, tone, a) in enumerate((("하는 재미", Y, .72), ("보는 매력", BLUE, .86))):
            x = 300+840*q
            f.text(x-20, 790, s, 40, tone, "r")
            gauge(f, x, 772, 520, 36, a*ramp(i, c[6]+6+12*q, 26), tone, DEEP)
            f.d.line((x+520, 758, x+520, 822), fill=WHITE, width=6)
        said(f, 960, 858, "두 칸 모두 만점은 드물다", 40, WHITE, i, c[6]+round(.5*(n-c[6])))
    if keep is not None:
        blended(f, keep, small)
    return f.im


# ---- 11 · theirs and everyone's ----------------------------------------------------------------------------------------------------------------

def s11(grab, i, n):
    c, k, v = cue("11", i)
    m, t, run = at("11", i)
    f = Frame("그 사람의 것, 모두의 것", tagged(OURS, run))
    shot(f, grab(m, t), LBOX, STRIP)
    a, b = on((474, 500), LBOX, STRIP)
    if k in (1, 2) and ORB <= t < OBJECT:
        ox, oy = on((mix(600, 960, clamp((t-ORB)/1.85)), 521), LBOX, STRIP)
        ring(f, ox, oy, 44, KEEP, ramp(t*60, ORB*60, 10), 7)
        if k == 2:
            traced(f, [(ox-50, oy-34), (mix(ox, a, .5), b-180), (a+50, b-90)], ramp(i, c[2]+16, 20), KEEP, 8, True)
            said(f, 280, 250, "이 사람이 쏘았다", 40, KEEP, i, c[2]+30)
    if k in (3, 4) and t >= OBJECT:
        ox, oy = on((960, 586), LBOX, STRIP)
        ring(f, ox, oy, 60, ADD, ramp(t*60, OBJECT*60, 12), 7)
        if k == 4:
            u = ramp(i, c[4]+10, 20)
            traced(f, [(ox-420, oy+110), (ox-90, oy+110)], u, ADD, 9, True)
            traced(f, [(ox+420, oy+110), (ox+90, oy+110)], u, ADD, 9, True)
    rows = ((480, "한 사람만의 능력", "원작에서 온다", KEEP, c[1]+20), (1440, "누구나 쓰는 물건", "게임에서 온다", ADD, c[3]+44))
    if k < 6:
        for x, s, sub, tone, start in rows:
            u = ramp(i, start, 12)
            lit = k == 5
            panel(f, (x-400, 690, x+400, 830), tint(DEEP, tone, .18*u), tone if u > .5 else GRID, 7 if lit else 5, 20)
            if u <= 0:
                f.text(x, 758, "?", 70, FAINT)
                continue
            if lit:
                f.text(x, 730, s, 38, WHITE)
                said(f, x, 790, sub, 48, tone, i, c[5]+4 if x < 960 else c[5]+round(.5*(c[6]-c[5])))
            else:
                said(f, x, 760, s, 52, tone, i, start)
    else:
        keep = f.im.copy()
        f.d.rectangle((0, 150, 1920, 900), fill=BG)
        for q in range(5):
            x = 320+320*q
            person(f, x, 640, 1.3, "point", 1, tint(M, DEEP, .35), None, "#5a665f")
            f.d.ellipse((x+128, 640-206, x+168, 640-166), fill=G)
        f.text(960, 240, "모두가 같은 빛을 쏘면", 50, WHITE)
        said(f, 960, 760, "누구인지 알 수 없다", 60, R, i, c[6]+round(.45*(n-c[6])))
        blended(f, keep, ramp(i, c[6], 14))
    if k < 6:
        chip(f, 960, 862, "설명용으로 만든 두 사람   ·   실제 게임의 값 아님", 24, M, "c", 1., .6)
    return f.im


# ---- 12 · a painting roller that buries -------------------------------------------------------------------------------------------------------------

def s12(grab, i, n):
    c, k, v = cue("12", i)
    ma, ta, ra = at("12", i, 0)
    mb, tb, rb = at("12", i, 1)
    f = Frame("칠하던 롤러로 묻기", PAIRBY+("   ·   실제 플레이 1배속" if ra or rb else "   ·   정지 화면"))
    pair(f, grab(ma, ta), grab(mb, tb))
    if k <= 1:
        keep = f.im.copy()
        shade(f, LEFT, .62)
        blended(f, keep, 1.)
        frame_box(f, RIGHT, Y, 7, 8)
    if k == 0:
        said(f, 960, 750, "여러 게임의 인물이 한자리에", 52, Y, i, c[0]+30)
    elif k == 1:
        said(f, 960, 750, "빌려 온 인물로 만든 게임", 52, Y, i, c[1]+6)
        said(f, 960, 826, "크게 바꾸면 그 인물이 아니게 된다", 42, WHITE, i, c[1]+round(.45*(c[2]-c[1])))
    if k == 2:
        frame_box(f, LEFT, KEEP, 7, 8)
    if k == 3:
        frame_box(f, RIGHT, ADD, 7, 8)
    if k == 3 and tb >= 11.95 or k >= 4:
        if not rb:
            tail = area(RIVAL, RIGHT)
            frame_box(f, tail, ADD, 6, 12)
    if k >= 2:
        f.text(516, 728, "원래 게임", 34, M)
        said(f, 516, 782, "칠하고, 친다", 50, KEEP, i, c[2]+20)
    if k >= 3:
        f.text(1404, 728, "얼티밋", 34, M)
        said(f, 1404, 782, "칠하고, 묻는다", 50, ADD, i, c[3]+round(.4*(c[4]-c[3])))
    if k == 4:
        said(f, 1404, 846, "움직임을 묶어 다음 공격을 돕는다", 38, WHITE, i, c[4]+round(.45*(c[5]-c[4])))
    elif k == 5:
        said(f, 516, 846, "롤러와 잉크   ·   그대로", 40, KEEP, i, c[5]+4)
        said(f, 1404, 846, "묻기   ·   하나 더", 40, ADD, i, c[5]+round(.5*(n-c[5])))
    return f.im


# ---- 13 · a promise that came along ---------------------------------------------------------------------------------------------------------------------

def tankpos(t):
    for (a, x, y), (b, p, q) in zip(TANK2, TANK2[1:]):
        if t <= b:
            u = clamp((t-a)/(b-a))
            return mix(x, p, u), mix(y, q, u)
    return TANK2[-1][1:]


def vessel(f, x, y, k, u, c):
    """A tank with ink up to u."""
    f.d.rounded_rectangle((x-34*k, y-90*k, x+34*k, y+70*k), radius=round(12*k), fill=NIGHT, outline=CREAM, width=max(3, round(6*k)))
    f.d.rectangle((x-12*k, y-106*k, x+12*k, y-90*k), fill=CREAM)
    if u > .02:
        f.d.rectangle((x-25*k, y+61*k-142*k*clamp(u), x+25*k, y+61*k), fill=c)


def s13(grab, i, n):
    c, k, v = cue("13", i)
    ma, ta, ra = at("13", i, 0)
    mb, tb, rb = at("13", i, 1)
    f = Frame("따라온 약속", PAIRBY+("   ·   실제 플레이 1배속" if ra or rb else "   ·   정지 화면"))
    small = ramp(i, c[4], 16)
    if small < 1:
        pair(f, grab(ma, ta), grab(mb, tb))
        if k < 3:
            shade(f, RIGHT, .62)
        if k in (1, 2):
            frame_box(f, LEFT, KEEP, 7, 8)
        if k == 3:
            frame_box(f, RIGHT, KEEP, 7, 8)
        if k in (1, 2, 3) and 3.24 <= ta <= 8.1:
            a, b = on(TANK, LEFT)
            ring(f, a, b, 50, Y, ramp(i, c[2]-10, 12), 7)
        if k == 3 and 7.72 <= tb:
            a, b = on(tankpos(tb), RIGHT)
            ring(f, a, b, 58, Y, ramp(tb*60, 7.72*60, 8), 7)
        if k == 0:
            said(f, 960, 760, "모습만이 아니라", 56, WHITE, i, 6)
        elif k == 1:
            said(f, 516, 750, "잠겨서 헤엄친다", 46, KEEP, i, c[1]+20)
        elif k == 2:
            f.text(516, 750, "헤엄치는 동안", 42, WHITE)
            said(f, 516, 816, "잉크 통이 찬다", 52, Y, i, c[2]+10)
        elif k == 3:
            f.text(516, 780, "헤엄치면 찬다", 46, WHITE)
            said(f, 1404, 780, "잠기면 찬다", 46, Y, i, c[3]+round(.5*(c[4]-c[3])))
    if small > 0:
        keep = f.im.copy() if small < 1 else None
        if keep is not None:
            f.d.rectangle((0, 150, 1920, 900), fill=BG)
        shot(f, grab("dynamo", 5.8), (86, 190, 606, 482))
        shot(f, grab("ink", 8.36), (86, 524, 606, 816))
        f.text(346, 850, "두 게임에 같은 통", 34, M)
        go = i-c[4]
        ph = (go/150) % 1.
        using = ph < .5
        level = 1-1.6*ph if using else .2+1.6*(ph-.5)
        vessel(f, 1230, 450, 2.1, level, Y if using else G)
        f.text(1230, 646, "잉크 통", 40, CREAM)
        for x, s, tone, lit in ((880, "쓰면 준다", Y, using), (1580, "잠기면 찬다", G, not using)):
            panel(f, (x-170, 390, x+170, 510), tint(DEEP, tone, .25 if lit else .05), tone if lit else GRID, 6, 20)
            f.text(x, 452, s, 46, tone if lit else M)
        traced(f, bow((880, 380), (1580, 380), 90), 1., Y if using else GRID, 9, True)
        traced(f, bow((1580, 520), (880, 520), -160), 1., G if not using else GRID, 9, True)
        if k == 5:
            said(f, 1230, 760, "해 본 사람은 바로 안다", 52, WHITE, i, c[5]+round(.35*(n-c[5])))
        else:
            said(f, 1230, 760, "모습   +   약속", 56, KEEP, i, c[4]+round(.6*(c[5]-c[4])))
        chip(f, 1230, 846, "통의 양은 우리가 그린 그림", 26, M, "c", 1., .6)
        if keep is not None:
            blended(f, keep, small)
    return f.im


# ---- 14 · an empty space ----------------------------------------------------------------------------------------------------------------------------------

def pistol(f, x, y, k, c=M):
    f.d.polygon([(x-60*k, y-22*k), (x+74*k, y-22*k), (x+74*k, y+4*k), (x-10*k, y+4*k), (x-22*k, y+56*k), (x-54*k, y+56*k), (x-46*k, y+2*k), (x-60*k, y-2*k)], fill=c)
    f.d.arc((x-22*k, y-2*k, x+16*k, y+30*k), 0, 180, fill=c, width=max(2, round(6*k)))


def s14(grab, i, n):
    c, k, v = cue("14", i)
    m, t, run = at("14", i)
    f = Frame("비어 있던 자리", tagged("얼티밋   ·   캡틴 팔콘 공식 소개 영상   ·   Nintendo", run))
    shot(f, grab(m, t), B2)
    x0, x1, xm = 1420, 1834, 1627
    # what the original showed
    panel(f, (x0, 172, x1, 432), DEEP, G if k <= 2 else GRID, 6, 20)
    f.text(xm, 212, "원작이 보여 준 것", 32, G)
    if k >= 1:
        keep = f.im.copy()
        racer(f, xm, 342+4*sin(i/12), .8, 0., BLUE)
        blended(f, keep, ramp(i, c[1]+4, 14))
        said(f, xm, 402, "경주하는 조종사", 34, WHITE, i, c[1]+20)
    else:
        f.text(xm, 320, "조금뿐", 48, M)
    born = k >= 3 and (t >= PUNCH-.02 and m == "falcon" or k >= 4)
    if k >= 2:
        q = (x0, 470, x1, 730)
        if born:
            panel(f, q, tint(DEEP, ADD, .22), ADD, 7, 20)
            hand(f, xm-20, 566, .86, "rock")
            for e in range(3):
                f.d.polygon([(xm+30+34*e, 534-14*e), (xm+80+34*e, 566), (xm+30+34*e, 598+14*e)], fill=(R, "#f0a04a", Y)[e])
            f.text(xm, 688, "팔콘 펀치", 44, ADD)
        else:
            dashed(f, q, Y, 5)
            f.text(xm, 510, "차 밖에서 싸우는 모습", 32, Y)
            f.text(xm, 620, "?", 130, FAINT)
    if k == 1:
        chip(f, 734, 210, "캡틴 팔콘   ·   F-ZERO의 조종사", 40, Y, "c", ramp(i, c[1]+6, 10), .84)
    elif k == 2:
        said(f, xm, 790, "폭스도 조종사라", 32, M, i, c[2]+round(.5*(c[3]-c[2])))
        said(f, xm, 834, "사정이 비슷했다", 32, M, i, c[2]+round(.5*(c[3]-c[2])))
    elif k == 3 and t >= PUNCH and m == "falcon":
        chip(f, 734, 830, "팔콘 펀치", 54, ADD, "c", ramp(t*60, PUNCH*60+20, 8), .84)
    elif k == 4:
        keep = f.im.copy()
        shade(f, (0, 150, 1400, 900), .78)
        f.text(734, 236, "만약 원작에서 총을 자주 쏘았다면", 48, WHITE)
        dashed(f, (180, 330, 580, 700), M, 5)
        pistol(f, 370, 470, 2.0, CREAM)
        f.text(380, 650, "채워진 자리", 40, M)
        traced(f, [(610, 515), (800, 515)], ramp(i, c[4]+round(.35*(c[5]-c[4])), 16), M, 9, True)
        u = ramp(i, c[4]+round(.45*(c[5]-c[4])), 14)
        if u > 0:
            k2 = f.im.copy()
            dashed(f, (830, 330, 1300, 700), Y, 5)
            person(f, 940, 636, .95, "point", 1, BLUE)
            pistol(f, 1058, 444, .55, CREAM)
            for e in range(3):
                a = 1110+((i*7+e*70) % 180)
                f.d.line((a, 440, a+26, 440), fill=Y, width=8)
            f.text(1065, 670, "멀리서 쏘는 인물?", 38, Y)
            blended(f, k2, u)
        said(f, 734, 790, "우리가 해 본 가정", 34, M, i, c[4]+20)
        blended(f, keep, ramp(i, c[4], 14))
    elif k == 5:
        keep = f.im.copy()
        shade(f, (0, 150, 1400, 900), .78)
        u = clamp((i-c[5]-10)/max(1, .7*(n-c[5])))
        dashed(f, (330, 300, 1130, 700), Y, 6)
        top = round(mix(690, 330, eased(u)))
        bricks(f, (350, top, 1110, 690), "#b98a4a", "#6b4a2a")
        f.text(734, 230, "비어 있는 자리", 52, Y)
        said(f, 734, 790, "새로 지어도 되는 자리", 56, ADD, i, c[5]+round(.45*(n-c[5])))
        blended(f, keep, ramp(i, c[5], 14))
    return f.im


# ---- 15 · three lines to write first --------------------------------------------------------------------------------------------------------------------------

ROWS = (("지킬 것", "모자, 말투, 범인", KEEP), ("해 보고 싶은 것", "등으로 글씨 찾기", BLUE), ("빈자리", "만화에 없는 밤 순찰", ADD))


def night(f, x, y, k, i):
    """The detective on a walk at night: the place the comic never showed."""
    f.d.rectangle((x-190*k, y-150*k, x+190*k, y+10*k), fill="#101c33")
    f.d.ellipse((x+104*k, y-134*k, x+150*k, y-88*k), fill="#f1e6b8")
    for a, h in ((-180, 70), (-116, 100), (-40, 60), (40, 88)):
        f.d.rectangle((x+a*k, y-h*k, x+(a+56)*k, y), fill="#1d2c49")
        f.d.rectangle((x+(a+18)*k, y-(h-18)*k, x+(a+34)*k, y-(h-36)*k), fill=Y)
    sleuth(f, x+mix(-110, 110, (i/260) % 1)*k, y+6*k, .5*k, gait(i/34), 1, True, 1., COAT, True)


def s15(grab, i, n):
    c, k, v = cue("15", i)
    f = Frame("내 게임에 적어 볼 세 가지", DRAWN)
    f.d.rounded_rectangle((86, 176, 1060, 806), radius=18, fill=PAPER, outline=SEPIA, width=6)
    for q in range(10):
        f.d.ellipse((104, 214+60*q, 130, 240+60*q), fill=BG)
    f.text(590, 226, "만들기 전에 먼저 적을 것", 40, INKY)
    now = {1: 0, 2: 1, 3: 2, 4: 0 if v < .4 else 1, 5: 2}.get(k)
    for q, (s, sub, tone) in enumerate(ROWS):
        y = 300+168*q
        dark = ("#1f7a68", "#2f6f9e", "#9a6b12")[q]
        f.d.line((160, y+142, 1020, y+142), fill="#cdbf98", width=4)
        u = ramp(i, c[q+1]+4, 12)
        if now == q:
            f.d.rounded_rectangle((150, y-24, 1036, y+130), radius=14, fill="#fff3c4")
        f.text(196, y+52, str(q+1), 74, dark)
        if u > 0:
            said(f, 250, y+24, s, 58, dark, i, c[q+1]+4, "l")
            said(f, 250, y+94, sub, 38, INKY, i, c[q+1]+26, "l")
    x = 1450
    if k == 0:
        sleuth(f, x, 800, 2.0, "think", 1)
    elif k in (1, 2, 3):
        panel(f, (1110, 200, 1810, 780), DEEP, ROWS[k-1][2], 6, 24)
        if k == 1:
            sleuth(f, x, 744, 1.5, tipping(i), 1)
            said(f, x, 256, "이 모습이 아니면 그 사람이 아니다", 36, KEEP, i, c[1]+20)
        elif k == 2:
            sleuth(f, 1270, 740, 1.6, "point", 1, True, 1., COAT, True)
            paper(f, 1640, 520, 1, ramp(i, c[2]+40, 20))
            said(f, x, 256, "내 손으로 비춰 보고 싶다", 40, BLUE, i, c[2]+12)
        else:
            night(f, x, 640, 1.7, i)
            said(f, x, 256, "만화가 보여 주지 않은 밤", 40, ADD, i, c[3]+12)
    elif k in (4, 5):
        for q, (s, tone) in enumerate((("못을 박아 지킨다", KEEP), ("가장 먼저 쥐여 준다", BLUE), ("새 규칙을 짓는다", ADD))):
            y = 300+168*q
            u = ramp(i, c[4]+6 if q == 0 else c[4]+round(.42*(c[5]-c[4])) if q == 1 else c[5]+6, 12)
            if u <= 0:
                continue
            keep = f.im.copy() if u < 1 else None
            panel(f, (1110, y-24, 1834, y+130), tint(DEEP, tone, .18), tone, 6, 20)
            if q == 0:
                f.d.ellipse((1160, y+18, 1224, y+82), fill=R, outline=CREAM, width=5)
            elif q == 1:
                hand(f, 1192, y+44, .74, "paper")
            else:
                bricks(f, (1146, y+10, 1238, y+96), "#b98a4a", "#6b4a2a")
            f.text(1276, y+54, s, 48, tone, "l")
            if keep is not None:
                blended(f, keep, u)
    else:
        for q, (a, s, tone) in enumerate(((1270, "내 게임", M), (1630, "후속작", Y))):
            u = ramp(i, c[6]+6+24*q, 12)
            if u > 0:
                keep = f.im.copy() if u < 1 else None
                f.d.rounded_rectangle((a-130, 330, a+130, 700), radius=14, fill=tint(DEEP, tone, .22), outline=tone, width=7)
                sleuth(f, a-6, 640, .95, "point", 1)
                f.text(a, 670, s, 40, tone)
                if keep is not None:
                    blended(f, keep, u)
        traced(f, [(1420, 515), (1480, 515)], ramp(i, c[6]+30, 12), Y, 10, True)
        said(f, x, 260, "앞선 내 게임이 원작이 된다", 42, WHITE, i, c[6]+30)
    chip(f, 960, 852, "탐정 만화는 우리가 지어낸 보기", 26, M, "c", 1., .6)
    return f.im


# ---- 16 · what they loved, in their own hands --------------------------------------------------------------------------------------------------------------------

ANSWERS = (("원작의 모습을 먼저 지킨다", KEEP), ("그 안에서 고를 일을 만든다", BLUE), ("빈자리에 새 놀이를 더한다", ADD))


def s16(grab, i, n):
    c, k, v = cue("16", i)
    m, t, run = at("16", i)
    f = Frame("좋아하던 그대로, 내 손으로", tagged({"ink": SMASHBY, "dynamo": SPLATBY, "front": FRONTBY,
                                               "falcon": "얼티밋   ·   캡틴 팔콘 공식 소개 영상   ·   Nintendo"}[m], run))
    box = (86, 170, 906, 631)
    last = k == 5
    shot(f, grab(m, t), box)
    chip(f, 496, 204, "다시 보기", 26, WHITE, "c", 1., .7)
    f.text(1370, 214, "처음 질문", 34, M)
    f.text(1370, 290, "결말을 다 아는 팬은", 48, WHITE)
    f.text(1370, 364, "왜 게임을 살까?", 56, Y)
    said(f, 1370, 492, "좋아하던 그대로를", 52, G, i, c[1]+4)
    said(f, 1370, 568, "직접 해 보려고", 60, G, i, c[1]+round(.4*(c[2]-c[1])))
    for q, (s, tone) in enumerate(ANSWERS):
        u = ramp(i, c[q+2]+4, 12)
        x = 86+590*q
        panel(f, (x, 668, x+568, 798), tint(DEEP, tone, .2*u), tone if u > .5 else GRID, 6, 20)
        if u > 0:
            said(f, x+284, 733, s, 40, tone, i, c[q+2]+4)
        else:
            f.text(x+284, 733, str(q+1), 60, FAINT)
    if last:
        if t >= 11.93:
            frame_box(f, area(LIFTED, box), KEEP, 7, 12)
        said(f, 960, 852, "그 약속을 지켰기에 롤러 하나로 알아본다", 44, KEEP, i, c[5]+round(.4*(n-c[5])))
    return f.im


SCENES = {f"{q:02}": globals()[f"s{q:02}"] for q in range(1, 17)}


def render(scene, progress, grab):
    n = length(scene)
    return SCENES[scene](grab, min(n-1, max(0, round(progress*n))), n)
