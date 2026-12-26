"""GE24 · A wall with only one way over makes people quit; help they can choose on the spot leaves the wall and adds a door.

Every recording plays at its own speed; where the picture stands still the heading says so. Marks follow positions and
seconds read from the recordings. The road, the wall, the bars, the curves and the menus are our own drawings and copy
no game's screen. The ledge in scene 04 is a line we added to our own Unity capture at the height 1.20.
"""
import json
from functools import lru_cache
from math import cos, pi, sin
from pathlib import Path

from PIL import Image, ImageDraw

from kit import (BG, BLUE, CREAM, DEEP, G, GRID, HAIR, M, POSES, PURPLE, R, SKIN, WHITE, Y, Frame, between, bow, bricks,
                 burst, chip, clamp, coin, cross, dashed, eased, flag, foe, frame_box, gait, glow, heart, house, joints, lock, mix,
                 panel, person, pic, pointer, puff, ramp, ring, shade, shield, smooth, tick, tint, traced)

PAIRS = json.loads(Path(__file__).with_name("subtitle-pairs.json").read_text("utf-8"))["scenes"]


def drafted(cues):
    """Length and cue starts guessed from the number of letters. Only used until a recording sets the clock."""
    w = [len(q["ko"].replace(" ", "").replace("\n", ""))*.1538+.3 for q in cues]
    total = sum(w)+.4
    return total, tuple(sum(w[:k])/total for k in range(len(w)))


# ---- measured in the recordings ----------------------------------------------------------------------
SHOT = (312, 156, 1608, 885)                            # a whole recording as the main picture
B2, N2 = (86, 156, 1382, 885), 1608                     # the same size at the left, and the middle of the notes beside it
COL = 1370                                              # the middle of the notes beside a smaller picture
TOP = (86, 160, 906, 621)                               # and that picture
TWO, ONE = 11.35, 13.70                                 # cuphead: the card turns to 2, and to 1
CARD = (18, 984, 270, 1056)                             # the card with the health
JUMP, PEAK = 1.5167, 2.0833                             # our capture: they leave the ground; the right one is at its highest
STRIP, JBOX = (100, 300, 1700, 770), (86, 196, 1834, 709)   # the part of it that is shown, and where
LEDGE = 757-1.20*101                                    # the height 1.20 in the capture
SIX, HIT, BACK = 911.60, 2097.12, 2099.0                # odyssey: the life turns to 6; the spines; the number is back in the corner
LIFE = (1700, 34, 1866, 186)
CLEAN = (50, 0, 1870, 1024)                             # hades: without the chat at the bottom
NOBLES = (44, 530, 300, 662)                            # elden ring: the name and the three bars of the spirits

REFERENCE_SECONDS = {s["id"]: drafted(s["cues"])[0] for s in PAIRS}
CUE_FRAMES = {}
DRAFT = {s["id"]: drafted(s["cues"])[1] for s in PAIRS}

CUPBY = "컵헤드   ·   LongplayArchive   ·   Studio MDHR"
HADESBY = "하데스 2   ·   Jamaiplays   ·   Supergiant Games"
MARIOBY = "슈퍼 마리오 오디세이   ·   Fox   ·   Nintendo"
RINGBY = "엘든 링   ·   Teal Nation Ent.   ·   FromSoftware"
OURS = "얌얌코딩 유니티 시연"
DRAWN = "우리가 그린 그림"
FAINT = "#7f958c"
NIGHT = "#0c1714"
ROAD = "#4a5d55"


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
    if s == "01":                                      # the card shows 1 as cue 0 ends
        return [lead("forest", c[1]-24, 9., ONE, c[4], 24.)]
    if s == "04":                                      # they jump inside cue 2; the picture stops when the right one is highest
        return [lead("jump", c[2]+104, .6, PEAK, n, PEAK)]
    if s == "09":                                      # the ring spreads as the 80 is named
        return [lead("hades", c[4], 20., 37.4, n, 43.)]
    if s == "10":                                      # 6 inside cue 1; the spines at the end of cue 2
        return [lead("odyssey", c[1]+66, 906., SIX, c[2], 913.4), ("odyssey", c[2], n, HIT-(c[3]-20-c[2])/60, 2102.9)]
    if s == "12":
        return [("goopy", 0, c[2], 0., 7.), ("goopy", c[2], c[3], 17.9, 27.)]
    if s == "13":
        return [("margit", 0, c[3], 23.3, 35.)]
    if s == "15":
        return [("margit", c[2], c[3], 27.6, 34.)]
    return []


def at(s, i, k=None):
    """(media, source second, still running) of one span; before and after it the nearest frame stands still."""
    table = spans(s)
    if k is None:
        k = max([0]+[j for j, r in enumerate(table) if r[1] <= i])
    m, a, b, x, end = table[k]
    b = min(b, a+max(1, round((end-x)*60)))
    return m, x+(max(a, min(b-1, i))-a)/60, a <= i < b and end > x


SOUND = {"goopy": "goopyAudio", "odyssey": "odyssey", "margit": "margitAudio"}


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


# ---- our own drawings ------------------------------------------------------------------------------------------

def when(c, k, u):
    """The frame at the part u of cue k."""
    return c[k]+round(u*(c[k+1]-c[k]))


def aside(f, y, s, size=40, color=WHITE):
    f.text(N2, y, s, size, color)


def wall(f, x, y, h, w=150, door=0.):
    """The wall across the road. (x, y) is the middle of its foot; door opens a way through."""
    if h < 6:
        return
    box = (x-w/2, y-h, x+w/2, y)
    bricks(f, box)
    f.d.rectangle((x-w/2-10, y-h-14, x+w/2+10, y-h+8), fill="#a86d56")
    if door > 0:
        a, t = w*.36, min(h-40, 250)
        f.d.pieslice((x-a, y-t, x+a, y-t+2*a), 180, 360, fill="#f3dfa0")
        f.d.rectangle((x-a, y-t+a, x+a, y), fill="#f3dfa0")
        if door < 1:                                                        # the leaf slides up
            q = y-(t-a)*door
            f.d.rectangle((x-a, y-t+a, x+a, q), fill="#6b4f39")
            f.d.pieslice((x-a, y-t, x+a, y-t+2*a), 180, 360, fill="#6b4f39")


def road(f, y, walked=None, x0=86, x1=1834, tone=G):
    f.line(x0, y+8, x1, y+8, ROAD, 16)
    if walked and walked > x0+8:
        f.line(x0, y+8, walked, y+8, tone, 16)


def ending(f, x, y, i=0, k=1.2, lit=True):
    flag(f, x, y, k, Y, i/14, lit)
    f.text(x+44*k, y-212*k, "엔딩", 44, Y if lit else FAINT)


def gamepad(f, x, y, k=1.):
    f.d.rounded_rectangle((x-34*k, y-20*k, x+34*k, y+20*k), radius=round(15*k), fill="#cfd8da")
    f.d.ellipse((x-22*k, y-9*k, x-6*k, y+7*k), fill="#3c4a4c")
    f.d.ellipse((x+8*k, y-8*k, x+20*k, y+4*k), fill=R)


def walker(f, i, x, y, k=1., going=True, face=1, tone=G, run=False):
    person(f, x, y, k, gait(i/(26 if run else 40), 46 if run else 28, 8 if run else 4) if going else "stand", face, tone)


def switch(f, x, y, k, u, tone=G):
    """A switch: off at 0, on at 1."""
    w, h = 92*k, 48*k
    f.d.rounded_rectangle((x-w, y-h, x+w, y+h), radius=round(h), fill=tint("#33443d", tone, .75*u), outline=tint(M, tone, u), width=max(3, round(6*k)))
    a = mix(x-w+h, x+w-h, u)
    f.d.ellipse((a-h*.74, y-h*.74, a+h*.74, y+h*.74), fill=WHITE)


def dialog(f, box, title, tone=WHITE):
    x0, y0, x1, y1 = box
    f.d.rounded_rectangle((x0+10, y0+12, x1+10, y1+12), radius=24, fill="#050a08")
    panel(f, box, DEEP, tone, 6, 24)
    if title:
        f.text((x0+x1)/2, y0+66, title, 52, tone)


def button(f, x, y, w, s, tone, hot=False):
    f.d.rounded_rectangle((x-w/2, y-40, x+w/2, y+40), radius=16, fill=tint(DEEP, tone, .35 if hot else .08), outline=tone, width=7 if hot else 4)
    f.text(x, y, s, 44, WHITE if hot else tone)


@lru_cache(None)
def stamped(s, color):
    """A rubber stamp, turned a little."""
    f = Frame.__new__(Frame)
    f.im = Image.new("RGB", (460, 240), BG)
    f.d = ImageDraw.Draw(f.im)
    f.d.rounded_rectangle((20, 40, 440, 200), radius=18, outline=color, width=12)
    f.text(230, 120, s, 96, color)
    mask = f.im.convert("L").point(lambda v: 255 if v > 60 else 0)
    im = f.im.convert("RGBA")
    im.putalpha(mask)
    return im.rotate(11, Image.Resampling.BICUBIC, expand=True)


def stamp(f, x, y, s, u, color=R):
    if u <= 0:
        return
    im = stamped(s, color)
    k = mix(1.7, 1., eased(u))
    im = im.resize((round(im.width*k), round(im.height*k)), Image.Resampling.LANCZOS)
    f.im.paste(im, (round(x-im.width/2), round(y-im.height/2)), im)


def life(f, x, y, r, n, most, tone=G):
    """A heart with a number in a ring of parts."""
    f.d.ellipse((x-r, y-r, x+r, y+r), fill="#1d2926")
    for q in range(most):
        a = -90+q*360/most
        f.d.arc((x-r, y-r, x+r, y+r), a+3, a+360/most-3, fill=tone if q < n else GRID, width=max(6, round(r*.16)))
    heart(f, x, y-r*.05, r*.36, WHITE)
    f.text(x, y-r*.02, str(n), round(r*.56), BG)


def ghost(f, x, y, k, pose, face=1):
    """A summoned spirit: our person, pale and see-through."""
    keep = f.im.copy()
    person(f, x, y, k, pose, face, "#bcd0dc", None, "#e6eef2")
    a, b = joints(x, y, k, pose, face)["hand"]
    f.line(a, b+16*k, a+face*10*k, b-44*k, "#a7774c", max(3, round(9*k)))
    glow(f, a+face*11*k, b-58*k, 26*k, "#ffb35c", 1.)
    f.im.paste(Image.blend(keep, f.im, .62), (0, 0))


# ---- 01 · one hit left ----------------------------------------------------------------------------------------

def s01(grab, i, n):
    c, k, v = cue("01", i)
    if k <= 3:
        m, t, run = at("01", i)
        f = Frame("이길 듯 질 듯", tagged(CUPBY, run))
        src = grab(m, t)
        shot(f, src, B2)
        have = 3 if t < TWO else 2 if t < ONE else 1
        aside(f, 220, "남은 체력", 42, M)
        for q in range(3):
            heart(f, N2-130+130*q, 320, 30, R if q < have else GRID)
        pic(f, src, N2-168, 420, 336, 96, CARD)
        frame_box(f, (N2-168, 420, N2+168, 516), Y, 5, 8)
        frame_box(f, area(CARD, B2, grow=4), Y, 5, 8)
        if k == 1:
            said(f, N2, 660, "그래도 달린다", 56, WHITE, i, c[1]+4)
        elif k == 2:
            said(f, N2, 660, "숲속 길", 56, WHITE, i, c[2]+4)
        elif k == 3:
            said(f, N2, 640, "이길까?", 60, G, i, c[3]+4)
            said(f, N2, 730, "질까?", 60, R, i, when(c, 3, .3))
        return f.im
    f = Frame("엔딩이 코앞인데", DRAWN)
    y = 830
    road(f, y, 900)
    ending(f, 1600, y, i, 1.5)
    opened = eased(ramp(i, c[6]+16, 36)) if k == 6 else 0.
    wall(f, 1240, y, 470, 190, opened)
    x = 860
    if k == 4:
        off = ramp(i, when(c, 4, .5), 26)
        person(f, x, y, 1.6, between("ready", "stand", off), 1 if off < 1 else -1, G)
        a, b = joints(x, y, 1.6, "ready", 1)["hand"]
        gamepad(f, mix(a+18, a+30, off), mix(b, y-28, off*off), 1.5)
        said(f, 480, 330, "여기서 접는다", 64, R, i, when(c, 4, .6))
    else:
        person(f, x, y, 1.6, "think" if k == 5 or opened < 1 else "cheer", 1, G)
        if k == 5:
            traced(f, bow((940, 420), (1540, 420), 190), ramp(i, c[5]+10, 30), R, 11, True)
            said(f, 480, 330, "넘을 길이", 60, WHITE, i, c[5]+8)
            said(f, 480, 420, "하나뿐인 벽", 72, R, i, c[5]+14)
        else:
            said(f, 480, 330, "길을 하나 더", 72, G, i, c[6]+30)
            traced(f, [(980, y-90), (1400, y-90)], ramp(i, c[6]+50, 24), G, 12, True)
    return f.im


# ---- 02 · the last wall ---------------------------------------------------------------------------------------

def s02(grab, i, n):
    c, k, v = cue("02", i)
    f = Frame("마지막 벽", DRAWN)
    y, foot = 800, 1240
    walk = eased(clamp((i-4)/max(1, c[2]-10)))
    x = mix(150, foot-190, walk)
    lost = eased(ramp(i, c[4]+20, max(30, n-c[4]-60)))
    for q in range(1, 31):                                                  # one post for every hour
        a = 86+q*31
        u = x >= a
        f.line(a, y+22, a, y+(52 if q % 10 else 66), (tint(G, ROAD, lost) if u else ROAD), 6)
        if q % 10 == 0:
            f.text(a, y+88, f"{q}시간" if q == 30 else str(q), 32, M if u else FAINT) if y+88 < 870 else None
    road(f, y, min(x, 1016)+(0 if x < 1016 else x-1016), tone=tint(G, ROAD, lost))
    ending(f, 1590, y, i, 1.4, lost < .9)
    h = 480*eased(ramp(i, c[2]+16, 22))
    wall(f, foot, y, h, 180)
    if k == 2 and 0 < h < 470:
        for q in (-1, 1):
            puff(f, foot+q*130, y-14, 1.2)
    if k <= 1:
        walker(f, i, x, y, 1.15, walk < 1)
    elif k == 2:
        person(f, x-30*ramp(i, c[2]+20, 12), y, 1.15, "stand" if i < c[2]+16 else "back", 1, G)
    elif k == 3:                                                            # one try after another
        z = ((i-c[3]) % 48)/48
        a = x-60+70*sin(pi*min(1., z*1.25))
        person(f, a, y-150*sin(pi*min(1., z*1.25)), 1.15, "strike" if z < .5 else "fall" if z < .8 else "stand", 1, G)
        if .35 < z < .6:
            burst(f, foot-110, y-260, .7, R, i/20)
        said(f, 560, 330, f"{1+(i-c[3])//48}번째 도전", 56, WHITE, i, c[3])
        cross(f, 560, 440, 40, R, 14)
    else:
        a = x-120*eased(ramp(i, c[4], 40))
        person(f, a, y, 1.15, "stand", -1, G)
    if k == 0:
        said(f, 620, 330, "서른 시간", 84, G, i, 20)
    elif k == 1:
        said(f, 620, 330, "엔딩이 보인다", 64, Y, i, c[1]+4)
    elif k == 2:
        said(f, 620, 330, "갑자기?", 76, R, i, c[2]+22)
    elif k >= 4:
        said(f, 560, 330, "서른 시간이", 60, tint(G, M, lost), i, c[4]+4)
        said(f, 560, 420, "끝을 못 보고 멈춘다", 60, R, i, c[5]+4)
    return f.im


# ---- 03 · the wall that levels climb --------------------------------------------------------------------------

def s03(grab, i, n):
    c, k, v = cue("03", i)
    f = Frame("레벨로 넘는 벽", DRAWN)
    y = 830
    f.line(86, y+4, 1834, y+4, GRID, 6)
    level = 1 if i < c[2] else 1+min(3, int(3.999*clamp((i-c[2])/max(1, c[3]-8-c[2]))))
    own = 430+110*sum(eased(ramp(i, c[2]+round((q+1)*(c[3]-c[2]-8)/4), 12)) for q in range(3))
    hit = 560
    struck = ramp(i, when(c, 1, .35), 16) if k == 1 else 0. if k == 2 else ramp(i, when(c, 3, .3), 16) if k >= 3 else 0.
    f.text(330, 236, "한 대의 피해", 44, R, "r")
    f.d.rounded_rectangle((370, 206, 370+hit, 266), radius=12, fill=R)
    f.text(330, 336, "내 체력", 44, G, "r")
    f.d.rounded_rectangle((370, 306, 370+own, 366), radius=12, fill=tint(DEEP, G, .25), outline=G, width=4)
    left = max(0, own-hit*struck)
    if left > 6:
        f.d.rounded_rectangle((370, 306, 370+left, 366), radius=12, fill=G)
    f.line(370+hit, 190, 370+hit, 384, R, 5)
    chip(f, 1500, 236, f"레벨 {level}", 64, Y, "c", 1., .0)
    if k == 2:                                                              # small fights
        z = ((i-c[2]) % 30)/30
        person(f, 700, y, 1.55, "strike" if z < .4 else "ready", 1, G)
        foe(f, 1010+30*z, y-66*.8, .8, PURPLE, i/6)
        if z < .4:
            burst(f, 950, y-110, .8, Y, i/20)
        said(f, 1500, 330, "싸울수록 오른다", 46, WHITE, i, c[2]+8)
        return f.im
    dead = k == 1 and struck >= .5
    beat = sin(pi*clamp(struck)) if 0 < struck < 1 else 0.
    won = k == 4 and i > when(c, 4, .55)
    fx = 1230-230*beat
    if not won:
        foe(f, fx, y-150, 2.1, R, i/9)
    else:
        for q in range(3):
            puff(f, 1130+110*q, y-60-46*(q % 2), 1.5, M)
        burst(f, 1230, y-190, 1.5, Y, i/30)
    if dead:
        person(f, 700, y-30, 1.55, "fall", 1, G, None, HAIR, -72*eased(ramp(i, when(c, 1, .35)+8, 14)))
        said(f, 330, 560, "쓰러진다", 60, R, i, when(c, 1, .55))
    else:
        pose = "cheer" if won else "back" if beat > .4 else "strike" if k == 4 and (i-c[4]) % 34 < 12 else "ready"
        person(f, 700, y, 1.55, pose, 1, G)
    if k == 3:
        said(f, 330, 560, "버틴다!", 64, G, i, when(c, 3, .45))
        if struck >= 1:
            frame_box(f, (370, 300, 370+own, 372), Y, 6, 12)
            f.text(370+own+30, 336, "이만큼 남는다", 40, Y, "l")
    if k == 4:
        said(f, 1500, 330, "솜씨는 그대로", 48, WHITE, i, c[4]+4)
        said(f, 330, 560, "그래도 이긴다", 60, Y, i, when(c, 4, .55))
    if k == 0:
        said(f, 330, 560, "힘을 키운다", 60, Y, i, when(c, 0, .4))
    return f.im


# ---- 04 · the wall that hands climb ---------------------------------------------------------------------------

def s04(grab, i, n):
    c, k, v = cue("04", i)
    m, t, run = at("04", i)
    f = Frame("손으로 넘는 벽", f"{OURS}   ·   {'1배속' if run else '정지 화면'}")
    pic(f, grab(m, t), JBOX[0], JBOX[1], JBOX[2]-JBOX[0], JBOX[3]-JBOX[1], STRIP)
    frame_box(f, JBOX, GRID, 5, 6)
    at_ = lambda x, y: on((x, y), JBOX, STRIP)
    if k >= 1:
        u = ramp(i, c[1]+6, 24)
        for a, b in ((250, 640), (1160, 1560)):
            x0, y0 = at_(a, LEDGE)
            x1, _ = at_(b, LEDGE)
            w = mix(x0, x1, u)
            for q in range(int(x0), int(w), 34):
                f.line(q, y0, min(w, q+20), y0, Y, 8)
        a, b = at_(860, LEDGE)
        chip(f, a, b, "우리가 그은 턱", 38, Y, "c", ramp(i, c[1]+20, 12), .84)
    if k == 1:                                                              # more health, the same feet
        for q, x in enumerate((398, 1312)):
            a, b = at_(x, 440)
            w = 120+150*clamp((i-c[1])/max(1, c[2]-c[1]-20))
            f.d.rounded_rectangle((a-w/2, b-76, a+w/2, b-46), radius=10, fill=G)
            f.text(a, b-106, "체력", 36, G)
    if k >= 2:
        for x, s, tone, long in ((398, "짧게", BLUE, 14), (1312, "길게", Y, 40)):
            a = at_(x, 0)[0]
            hold = clamp((i-(c[2]+70))/long)
            f.text(a, 762, s, 50, tone)
            f.d.rounded_rectangle((a-170, 800, a+170, 826), radius=12, fill=GRID)
            f.d.rounded_rectangle((a-170, 800, a-170+max(24, 340*hold*long/40), 826), radius=12, fill=tone)
    if k >= 3:
        for x, h, s, tone in ((398, .30, "못 미친다", R), (1312, 2.08, "넘었다", G)):
            a, b = at_(x+(250 if x < 900 else 250), 757-101*(2.05 if x < 900 else 2.05))
            chip(f, a, b, s, 46, tone, "c", ramp(i, c[3]+(4 if x < 900 else 50), 12), .84)
    if k == 0:
        said(f, 960, 790, "액션 게임이라면?", 62, WHITE, i, c[0]+6)
    elif k == 1:
        said(f, 960, 790, "체력은 높이를 바꾸지 않는다", 54, G, i, c[1]+30)
    elif k == 4:
        said(f, 960, 770, "레벨이 아니라", 46, M, i, c[4]+4)
        said(f, 960, 834, "손끝의 감각", 60, Y, i, when(c, 4, .45))
    return f.im


# ---- 05 · everybody levels off somewhere ----------------------------------------------------------------------

def shop(f, x, y, k, u):
    """A small shop whose earnings grow with practice."""
    house(f, x, y, k, BLUE)
    for q in range(1+int(4.99*u)):
        coin(f, x+150*k, y-20-34*q, 28)


def s05(grab, i, n):
    c, k, v = cue("05", i)
    f = Frame("누구에게나 한계가 있다", DRAWN)
    x0, y0, x1, y1 = 330, 290, 1500, 800
    f.line(x0, y1, x1+40, y1, M, 6)
    f.line(x0, y0-20, x0, y1, M, 6)
    f.text((x0+x1)/2, 846, "연습한 시간", 42, M)
    f.text(x0-26, 340, "솜씨", 42, M, "r")
    ends = ((.94, 2.6, G, "가"), (.56, 3.4, BLUE, "나"), (.2, 4.4, PURPLE, "다"))
    grow = clamp((i-6)/max(1, c[2]+40-6))
    for q, (top, bend, tone, name) in enumerate(ends):
        u = grow if q == 0 or k >= 2 else 0.
        if q and k >= 2:
            u = eased(ramp(i, c[2]+4+q*14, 50))
        if u <= 0:
            continue
        pts = [(x0+(x1-x0)*t/60, y1-(y1-y0)*top*(1-2.718**(-bend*t/60))/(1-2.718**(-bend))) for t in range(61)]
        a, b = traced(f, pts, u, tone, 10)
        below = k >= 3 and top < .75
        person(f, a+6, b-4, .52, "cheer" if k >= 3 and not below else "think" if below else gait(i/36, 24, 3), 1, tone)
    if k == 0:
        said(f, 1690, 330, "연습", 60, WHITE, i, 8)
        said(f, 1690, 410, "= 는다", 60, G, i, 26)
    elif k == 1:
        shop(f, 1660, 640, 1.3, v)
        said(f, 1680, 330, "가게 놀이도", 50, WHITE, i, c[1]+4)
        said(f, 1680, 400, "늘어난다", 54, G, i, when(c, 1, .5))
    elif k == 2:
        said(f, 1690, 330, "멈추는 자리", 50, WHITE, i, when(c, 2, .3))
        said(f, 1690, 400, "저마다 다르다", 48, Y, i, when(c, 2, .5))
    if k >= 3:
        y = y1-(y1-y0)*.75
        u = ramp(i, c[3]+4, 26)
        f.line(x0, y, mix(x0, x1+40, u), y, R, 9)
        if u >= 1:
            f.text(x1+70, y, "벽의 높이", 46, R, "l")
        if k == 3:
            for q, top in enumerate((.94, .56, .2)):
                w = ramp(i, when(c, 3, .45)+q*10, 12)
                b = y1-(y1-y0)*top
                if w > 0 and q == 0:
                    tick(f, x1+90, b, 26, G, 11, w)
                elif w >= 1:
                    cross(f, x1+90, b, 22, R, 10)
        else:
            said(f, 1690, 560, "“더 연습하세요”", 40, M, i, c[4]+4)
            said(f, 1690, 640, "모두에게", 48, WHITE, i, when(c, 4, .5))
            said(f, 1690, 706, "통하지는 않는다", 44, R, i, when(c, 4, .5))
    return f.im


# ---- 06 · the question that stings ----------------------------------------------------------------------------

def ask(f, x, y, u=1., hot=None):
    if u <= 0:
        return
    keep = f.im.copy() if u < 1 else None
    dialog(f, (x-430, y-170, x+430, y+170), "난이도를 낮출까요?", WHITE)
    button(f, x-190, y+70, 300, "예", G, hot == 0)
    button(f, x+190, y+70, 300, "아니요", M, hot == 1)
    if keep is not None:
        blended(f, keep, u)


def s06(grab, i, n):
    c, k, v = cue("06", i)
    f = Frame("난이도를 낮출까요?", DRAWN)
    y = 830
    if k <= 2:
        f.line(86, y+4, 1834, y+4, GRID, 6)
        x = 420
        lost = min(3, 1+int(3*clamp((i-4)/max(1, c[1]-10)))) if k == 0 else 3
        if k == 0:
            z = ((i-4) % max(1, (c[1]-6)//3))/max(1, (c[1]-6)//3)
            foe(f, 960-240*sin(pi*clamp(z*1.6)), y-140, 1.9, R, i/8)
            person(f, x, y-(16 if z > .4 else 0), 1.5, "ready" if z < .3 else "fall", 1, G, None, HAIR, 0 if z < .3 else -58*eased(ramp(z, .3, .3)))
            for q in range(3):
                if q < lost:
                    cross(f, 1430+130*q, 330, 40, R, 14)
                else:
                    f.dot(1430+130*q, 330, GRID, 26, True)
            f.text(1560, 440, "진 횟수", 48, M)
        else:
            sad = eased(ramp(i, c[2]+10, 30)) if k == 2 else 0.
            person(f, x, y, 1.6, between("stand", "duck", .55*sad), 1, G)
            ask(f, 1210, 440, ramp(i, c[1]+2, 12))
            if k == 2:
                stamp(f, 1210, 700, "졌음", ramp(i, when(c, 2, .4), 10))
        return f.im
    for q, x in enumerate((0, 930)):                                        # nothing at all, or the question
        a = 86+x
        f.d.rounded_rectangle((a, 190, a+818, 860), radius=22, fill=NIGHT, outline=(R, G)[q], width=6)
        f.text(a+409, 246, ("아무 길도 없다", "물어봐 준다")[q], 52, (R, G)[q])
        f.line(a+30, 802, a+788, 802, ROAD, 14)
        opened = q*eased(ramp(i, c[3]+30, 26))
        ending(f, a+670, 796, i, .8, q == 1)
        wall(f, a+520, 796, 380, 160, opened)
        if q == 1 and k == 4:
            w = eased(clamp((i-c[4])/max(1, n-c[4]-14)))
            px = mix(a+200, a+640, w)
            walker(f, i, px, 796, .86, w < 1, 1, G)
            if a+440 < px < a+600:                                          # inside the wall only the doorway shows him
                pass
        else:
            person(f, a+200, 796, .86, "think" if q == 0 else "stand", 1, G)
    if k == 4:
        said(f, 1425, 346, "길이 하나 더", 56, Y, i, c[4]+10)
    return f.im


# ---- 07 · skipping --------------------------------------------------------------------------------------------

def star(f, x, y, r, tone, full=True):
    pts = [(x+(r if q % 2 == 0 else r*.45)*sin(q*pi/5), y-(r if q % 2 == 0 else r*.45)*cos(q*pi/5)) for q in range(10)]
    f.d.polygon(pts, fill=tone if full else BG, outline=tone, width=5)


def s07(grab, i, n):
    c, k, v = cue("07", i)
    f = Frame("건너뛰기", DRAWN)
    y, xs = 620, [250, 605, 960, 1315, 1670]
    f.line(xs[0], y, xs[-1], y, ROAD, 18)
    jump = eased(ramp(i, when(c, 0, .5), 44))
    back = eased(ramp(i, c[4]+4, 40))
    win = i >= when(c, 4, .7)
    f.line(xs[0], y, xs[2], y, G, 18)
    if i >= c[1]+20:
        for q in range(int(xs[2]), int(xs[4]), 46):
            f.line(q, y, q+24, y, Y, 10)
    for q, x in enumerate(xs):
        hard = q == 3
        open_ = q < 3 or (q == 4 and i >= c[1]+20)
        tone = R if hard and not win else G if open_ or win and hard else GRID
        f.d.ellipse((x-84, y-84, x+84, y+84), fill=tint(DEEP, tone, .18), outline=tone, width=9)
        f.text(x, y, str(q+1), 76, WHITE if open_ or hard else FAINT)
        star(f, x, y+136, 34, Y if (q < 3 or hard and win) else M if hard else GRID, q < 3 or hard and win)
    if not win:
        foe(f, xs[3], y-164, .85, R, i/8)
    if jump <= 0:
        px, py = xs[2], y-92
    elif back <= 0:
        px, py = mix(xs[2], xs[4], jump), y-92-240*sin(pi*jump)
    else:
        px, py = mix(xs[4], xs[3]-130, back), y-92-(180*sin(pi*back))
    if back <= 0 and jump < 1 and k == 0:
        traced(f, bow((xs[2]+20, y-240), (xs[4]-20, y-240), 150), jump, Y, 9, True)
    pose = "strike" if back >= 1 and not win else "cheer" if win or (k == 2 and v > .5) else "stand"
    person(f, px, py, .96, pose, -1 if 0 < back < 1 else 1, G)
    if k == 1:
        said(f, xs[3], y+214, "이긴 셈 친다", 48, Y, i, c[1]+4)
        said(f, xs[4], y+214, "열렸다", 48, G, i, c[1]+20)
    elif k == 2:
        said(f, 520, 850, "줄어드는 것   해내는 재미", 50, R, i, c[2]+4)
        said(f, 1400, 850, "남는 것   뒷이야기", 50, G, i, when(c, 2, .45))
    if k >= 3 and not win:
        flag(f, xs[3]+66, y-62, .72*max(.05, ramp(i, c[3]+8, 14)), Y, i/12)
    if k == 3:
        said(f, 960, 850, "건너뛴 자리에 표시", 56, Y, i, c[3]+10)
    elif k == 4:
        said(f, 960, 850, "나중에 다시", 60, G, i, c[4]+6)
    return f.im


# ---- 08 · all over again --------------------------------------------------------------------------------------

def settings(f, x, y, note, tone, picked, i, start):
    dialog(f, (x-520, y-170, x+520, y+166), "난이도", WHITE)
    for q, s in enumerate(("쉬움", "보통", "어려움")):
        button(f, x+(q-1)*320, y-14, 280, s, G if q == 0 else M, q == picked)
    said(f, x, y+94, note, 46, tone, i, start)


def s08(grab, i, n):
    c, k, v = cue("08", i)
    f = Frame("처음부터 다시?", DRAWN)
    y = 810
    gone = eased(clamp((i-c[2]-6)/max(1, c[3]-c[2]-20))) if k == 2 else 1. if k == 3 else 0.
    x = mix(1090, 180, gone)
    road(f, y, x)
    for q in range(1, 31):
        a = 86+q*31
        f.line(a, y+22, a, y+(46 if q % 10 else 58), G if x >= a else ROAD, 6)
    wall(f, 1300, y, 330, 150, eased(ramp(i, when(c, 4, .55), 24)) if k == 4 else 0.)
    ending(f, 1580, y, i, 1.2, k != 3)
    if k == 2 and 0 < gone < 1:
        person(f, x, y-20, 1., "fall", 1, G, None, HAIR, -14)
        puff(f, x+90, y-20, .9)
    else:
        go = eased(ramp(i, when(c, 4, .78), 40)) if k == 4 else 0.
        person(f, mix(x, 1480, go), y, 1., gait(i/34, 28, 4) if 0 < go < 1 else "duck" if k == 3 else "stand", 1, G)
    if k == 0:
        settings(f, 640, 334, "쉽게 하고 싶다", WHITE, 0, i, 20)
        pointer(f, mix(600, 424, ramp(i, 10, 20)), mix(500, 344, ramp(i, 10, 20)), 1.4, sin(pi*ramp(i, 34, 16)))
    elif k == 1:
        settings(f, 640, 334, "새 게임에서만 바꿀 수 있습니다", R, 0, i, c[1]+4)
    elif k == 2:
        said(f, 700, 330, f"{round(30*(1-gone))}시간", 130, tint(G, R, gone), i, c[2])
    elif k == 3:
        shade(f, (0, 150, 1920, 890), .62*ramp(i, c[3]+10, 20))
        said(f, 960, 360, "끈다", 110, WHITE, i, c[3]+14)
        said(f, 960, 490, "쌓아 온 재미도 여기서 끝", 56, R, i, when(c, 3, .5))
    else:
        settings(f, 640, 334, "지금 이 자리에서 바뀝니다", G, 0, i, c[4]+10)
    return f.im


# ---- 09 · tougher with every loss -----------------------------------------------------------------------------

def s09(grab, i, n):
    c, k, v = cue("09", i)
    m, t, run = at("09", i)
    f = Frame("질수록 단단해진다", tagged(HADESBY, run))
    pic(f, grab(m, t), B2[0], B2[1], B2[2]-B2[0], B2[3]-B2[1], CLEAN)
    frame_box(f, B2, GRID, 5, 6)
    if k == 0:
        said(f, N2, 440, "창피하지 않게", 52, WHITE, i, c[0]+8)
        said(f, N2, 520, "돕는 법", 68, G, i, c[0]+14)
        return f.im
    if k == 1:
        said(f, N2, 420, "God Mode", 46, M, i, c[1]+6)
        said(f, N2, 510, "갓 모드", 92, Y, i, c[1]+12)
        return f.im
    a, b, e = c[3]+4, c[4], when(c, 4, .75)
    falls = 0 if i < a else int(7*(i-a)/max(1, b-a)) if i < b else round(mix(7, 30, clamp((i-b)/max(1, e-b))))
    now = min(80, 20+2*falls)
    aside(f, 196, "우리가 그린 규칙", 32, FAINT)
    aside(f, 262, "줄어드는 피해", 44, WHITE)
    aside(f, 356, f"{now}%", 110, G)
    x, y0, y1 = N2, 450, 800
    f.d.rounded_rectangle((x-70, y0, x+70, y1), radius=20, fill=NIGHT, outline=GRID, width=5)
    h = (y1-y0-12)*now/100
    f.d.rounded_rectangle((x-64, y1-6-h, x+64, y1-6), radius=14, fill=G)
    f.line(x-94, y1-6-(y1-y0-12)*.8, x+94, y1-6-(y1-y0-12)*.8, Y, 6)
    f.text(x+104, y1-6-(y1-y0-12)*.8, "80", 34, Y, "l")
    if k >= 3:
        aside(f, 846, f"쓰러짐 {falls}번", 44, R if k < 5 else WHITE)
    if k == 2:
        said(f, N2, 846, "골라서 켠다", 46, Y, i, c[2]+4)
    if k == 5:
        shield(f, x-130, 640, .52, G)
    return f.im


# ---- 10 · room for mistakes -----------------------------------------------------------------------------------

def s10(grab, i, n):
    c, k, v = cue("10", i)
    m, t, run = at("10", i)
    f = Frame("실수할 여유", tagged(MARIOBY, run))
    src = grab(m, t)
    shot(f, src, B2)
    have = (3 if t < SIX else 6) if t < 1500 else 6 if t < HIT+.03 else 5
    aside(f, 210, "라이프", 44, M)
    life(f, N2, 370, 116, have, 3 if have == 3 else 6, G if have == 3 else BLUE)
    if t < HIT-.25 or t >= BACK:
        frame_box(f, area(LIFE, B2, grow=2), Y, 5, 8)
    if k == 0:
        said(f, N2, 590, "상자 속", 52, WHITE, i, c[0]+10)
        said(f, N2, 660, "왕관 하트", 58, Y, i, c[0]+16)
    elif k == 1:
        said(f, N2, 620, "3  →  6", 84, BLUE, i, c[1]+66)
    elif k == 2:
        said(f, N2, 620, "가시!", 84, R, i, c[3]-20)
    elif k == 3:
        said(f, N2, 620, "6  →  5", 84, WHITE, i, c[3])
        said(f, N2, 730, "다시 뛴다", 56, G, i, when(c, 3, .5))
    elif k == 4:
        said(f, N2, 600, "실수해도", 56, WHITE, i, c[4]+4)
        said(f, N2, 680, "괜찮은 여유", 60, G, i, c[4]+12)
    else:
        said(f, N2, 600, "못 찾은", 56, WHITE, i, c[5]+4)
        said(f, N2, 680, "사람은?", 72, Y, i, c[5]+10)
    return f.im


# ---- 11 · help that can be switched on ------------------------------------------------------------------------

def s11(grab, i, n):
    c, k, v = cue("11", i)
    f = Frame("언제든 켜는 도움", DRAWN)
    if k <= 2:
        marks = (c[1]+4, when(c, 1, .5), c[2]+4)
        names = ("처음부터 여섯", "갈 곳을 알려 준다", "구덩이에서 데려온다")
        for q in range(3):
            a = 86+590*q
            u = ramp(i, marks[q], 14)
            panel(f, (a, 270, a+568, 860), NIGHT, G if u > .5 else GRID, 6 if u > .5 else 4, 22)
            if u <= 0:
                f.text(a+284, 560, "?", 130, GRID)
                continue
            keep = f.im.copy()
            if q == 0:
                life(f, a+284, 520, 150, 6, 6, BLUE)
            elif q == 1:
                f.line(a+40, 720, a+528, 720, ROAD, 14)
                person(f, a+130, 712, .98, gait(i/40, 26, 4), 1, G)
                for e in range(3):
                    z = ((i/40+e/3) % 1)
                    x = a+250+190*z
                    f.d.polygon([(x, 670), (x+62, 695), (x, 720), (x+18, 695)], fill=tint(NIGHT, Y, sin(pi*z)))
                star(f, a+490, 640, 40, Y)
            else:
                f.line(a+40, 640, a+190, 640, ROAD, 14)
                f.line(a+400, 640, a+528, 640, ROAD, 14)
                f.line(a+190, 636, a+190, 752, ROAD, 14)
                f.line(a+400, 636, a+400, 752, ROAD, 14)
                z = clamp((i-marks[2])/max(1, c[3]-marks[2]-30))
                px, py = (mix(a+200, a+296, z*4), mix(632, 742, z*4)) if z < .25 else (mix(a+296, a+116, eased((z-.25)/.75)), mix(742, 616, eased((z-.25)/.75))-150*sin(pi*eased((z-.25)/.75)))
                person(f, px, py, .62, "fall" if z < .25 else "duck" if z < 1 else "stand", 1, G)
                if .25 <= z < 1:
                    ring(f, px, py-74, 118, BLUE, 1., 7)
            f.text(a+284, 800, names[q], 48, G)
            blended(f, keep, u)
        said(f, 960, 210, "어시스트 모드 (Assist Mode)", 56, Y, i, when(c, 0, .3))
        return f.im
    y = 810
    on_ = eased(ramp(i, when(c, 3, .55), 14))
    dialog(f, (330, 180, 1290, 470), "메뉴", WHITE)
    f.text(420, 372, "어시스트 모드", 52, G if on_ > .5 else WHITE, "l")
    switch(f, 1130, 372, .86, on_)
    if k == 3:
        pointer(f, mix(1240, 1140, ramp(i, c[3]+10, 24)), mix(560, 384, ramp(i, c[3]+10, 24)), 1.4, sin(pi*ramp(i, when(c, 3, .55), 14)))
    save, here = 1010, 1330
    back = eased(ramp(i, c[4]+10, 36)) if k == 4 else 0.
    x = mix(here, save, back)
    road(f, y, x)
    flag(f, save, y, .9, BLUE, i/14)
    f.text(save, y+48, "저장 자리", 36, BLUE)
    f.line(176, y-26, 176, y+30, M, 8)
    f.text(176, y+48, "처음", 36, M)
    person(f, x, y, 1.06, "stand" if back in (0., 1.) else "back", 1, G)
    if k == 4:
        traced(f, bow((here-20, y-300), (save+50, y-300), 60), ramp(i, c[4]+8, 30), BLUE, 9, True)
        w = ramp(i, when(c, 4, .55), 12)
        if w > 0:
            keep = f.im.copy()
            dashed(f, (230, y-130, 900, y-30), M, 5, 26)
            f.text(565, y-80, "여기까지는 안 돌아간다", 46, WHITE)
            blended(f, keep, w)
    return f.im


# ---- 12 · being pushed ----------------------------------------------------------------------------------------

def s12(grab, i, n):
    c, k, v = cue("12", i)
    if k <= 2:
        m, t, run = at("12", i)
        f = Frame("몰아붙이는 맛", tagged(CUPBY, run))
        shot(f, grab(m, t), B2)
        if k == 0:
            said(f, N2, 440, "모두", 60, WHITE, i, c[0]+6)
            said(f, N2, 530, "쉬워야 할까?", 64, Y, i, c[0]+14)
            return f.im
        aside(f, 196, "우리가 그린 규칙", 32, FAINT)
        for q, (y, en, ko, tone) in enumerate(((330, "Simple", "심플로 이기면", M), (640, "Regular", "레귤러로 이기면", G))):
            u = ramp(i, (when(c, 1, .4), c[2]+6)[q], 14)
            if u <= 0:
                continue
            keep = f.im.copy()
            panel(f, (1420, y-100, 1834, y+170), DEEP, tone, 5, 20)
            f.text(N2, y-52, ko, 44, WHITE)
            opened = q*ramp(i, when(c, 2, .55), 16)
            lock(f, N2-90, y+62, .72, Y if q else R, opened)
            f.text(N2+76, y+64, "잠김" if opened < .5 else "앞으로", 46, R if opened < .5 else G)
            blended(f, keep, u)
        return f.im
    f = Frame("바라는 싸움은 저마다", DRAWN)
    y = 830
    f.line(86, y+4, 1834, y+4, GRID, 6)
    wall(f, 560, y, 330, 210)
    up = eased(ramp(i, c[3]+6, 40))
    person(f, mix(330, 560, up), y-344*up, 1.1, "cheer" if up >= 1 else "strike", 1, R)
    if up >= 1:
        for q in (-1, 1):
            burst(f, 560+170*q, 260, .55, Y, i/26+q)
        chip(f, 560, 700, "넘었다!", 56, Y, "c", 1., .8)
    if k == 4:
        u = ramp(i, c[4]+6, 16)
        keep = f.im.copy()
        f.d.rounded_rectangle((1130, 300, 1640, 600), radius=18, fill="#26332f")
        f.d.rectangle((1150, 320, 1620, 580), fill="#17342c")
        house(f, 1290, 560, .9, R)
        person(f, 1440, 566, .56, gait(i/40, 24, 3), 1, BLUE)
        f.d.rectangle((1360, 600, 1410, 650), fill="#26332f")
        f.d.rounded_rectangle((1690, 700, 1760, 830), radius=16, fill="#3d7365")
        f.d.rounded_rectangle((1530, 760, 1750, 830), radius=20, fill="#4c8a78")
        person(f, 1650, 818, 1., "duck", -1, BLUE)
        blended(f, keep, u)
        said(f, 1385, 236, "오늘은 이야기만", 54, BLUE, i, c[4]+14)
    return f.im


# ---- 13 · the player chooses ----------------------------------------------------------------------------------

def s13(grab, i, n):
    c, k, v = cue("13", i)
    if k <= 2:
        m, t, run = at("13", i)
        f = Frame("고르는 사람은 나", tagged(RINGBY, run))
        src = grab(m, t)
        shot(f, src, B2)
        if k == 0:
            said(f, N2, 440, "보스", 54, M, i, c[0]+6)
            said(f, N2, 530, "멀기트", 84, R, i, c[0]+12)
        else:
            u = ramp(i, c[1]+6, 12)
            keep = f.im.copy()
            frame_box(f, area(NOBLES, B2, grow=4), G, 6, 8)
            aside(f, 230, "불러낸 영체", 52, G)
            pic(f, src, N2-190, 290, 380, 196, NOBLES)
            frame_box(f, (N2-190, 290, N2+190, 486), G, 5, 8)
            blended(f, keep, u)
            if k == 2:
                said(f, N2, 610, "부르지 않으면", 52, WHITE, i, c[2]+20)
                said(f, N2, 690, "혼자 싸운다", 60, Y, i, when(c, 2, .5))
        return f.im
    f = Frame("같은 보스, 다른 길", "우리가 그린 그림   ·   보스는 상징")
    for q in range(2):
        a = 86+930*q
        f.d.rounded_rectangle((a, 190, a+818, 800), radius=22, fill=NIGHT, outline=(Y, G)[q], width=6)
        f.line(a+30, 762, a+788, 762, ROAD, 12)
        foe(f, a+620, 762-160, 2.1, R, i/9)
        person(f, a+(200 if q == 0 else 335), 756, 1.12, "ready", 1, G)
        if q == 1:
            ghost(f, a+86, 750, .94, "point")
            ghost(f, a+205, 736, .86, "point")
        f.text(a+240, 250, ("혼자", "영체와 함께")[q], 56, (Y, G)[q])
        chip(f, a+620, 250, "같은 보스", 44, R, "c", ramp(i, c[3]+8, 12), 0.)
    if k == 3:
        said(f, 960, 846, "고르는 것은 도움뿐", 56, WHITE, i, when(c, 3, .45))
    else:
        said(f, 495, 846, "어려운 싸움", 56, Y, i, c[4]+4)
        said(f, 1425, 846, "쉬운 길", 56, G, i, when(c, 4, .35))
    return f.im


# ---- 14 · three questions -------------------------------------------------------------------------------------

def s14(grab, i, n):
    c, k, v = cue("14", i)
    f = Frame("도움을 넣을 때 세 가지", DRAWN)
    if k <= 3:
        heads = ("이 자리에서?", "다시 끌 수도?", "창피하지 않게?")
        for q in range(3):
            a = 86+590*q
            u = ramp(i, c[q+1]+4, 14) if k >= q+1 else 0.
            tone = (G, BLUE, Y)[q]
            panel(f, (a, 210, a+568, 860), NIGHT, tone if u > .5 else GRID, 6 if u > .5 else 4, 22)
            f.text(a+284, 286, heads[q] if u > 0 else str(q+1), 56 if u > 0 else 90, tone if u > 0 else FAINT)
            if u <= 0:
                continue
            keep = f.im.copy()
            f.line(a+30, 778, a+538, 778, ROAD, 12)
            if q == 0:
                wall(f, a+430, 772, 330, 130, eased(ramp(i, c[1]+40, 24)))
                person(f, a+190, 772, 1.05, "point", 1, G)
                h = joints(a+190, 772, 1.05, "point")["hand"]
                switch(f, h[0]+34, h[1], .4, ramp(i, c[1]+30, 10))
            elif q == 1:
                s = .5-.5*cos(pi*clamp(((i-c[2]) % 80)/40 if (i-c[2]) % 80 < 40 else 2-((i-c[2]) % 80)/40))
                switch(f, a+284, 540, 1.7, s, BLUE)
                f.text(a+284, 690, "켠다" if s > .5 else "끈다", 54, BLUE if s > .5 else M)
            else:
                person(f, a+284, 772, 1.35, "stand", 1, G)
                b = joints(a+284, 772, 1.35, "stand")["head"]
                w = ramp(i, c[3]+20, 14)
                if w > 0:
                    im = stamped("졌음", R)
                    im = im.resize((round(im.width*.5), round(im.height*.5)), Image.Resampling.LANCZOS)
                    f.im.paste(im, (a+30, 380), im)
                    cross(f, a+30+im.width//2, 380+im.height//2, 60*w, WHITE, 10)
                tick(f, b[0]+150, b[1], 40, Y, 14, ramp(i, c[3]+34, 14))
            blended(f, keep, u)
        return f.im
    y = 790
    road(f, y, 86+1748*clamp((i-c[4])/max(1, n-c[4])))
    x = 86+1748*clamp((i-c[4])/max(1, n-c[4]))
    walker(f, i, min(1780, max(130, x)), y, 1.05)
    s = .5+.42*sin((i-c[4])/34)
    f.text(960, 250, "난이도", 54, WHITE)
    f.line(520, 370, 1400, 370, GRID, 18)
    f.line(520, 370, 520+880*s, 370, tint(G, R, s), 18)
    f.dot(520+880*s, 370, WHITE, 30)
    f.text(480, 370, "쉽게", 46, G, "r")
    f.text(1440, 370, "어렵게", 46, R, "l")
    said(f, 960, 470, "가다가 언제든", 60, Y, i, c[4]+10)
    return f.im


# ---- 15 · one more way ----------------------------------------------------------------------------------------

def s15(grab, i, n):
    c, k, v = cue("15", i)
    if k == 2:
        m, t, run = at("15", i)
        f = Frame("벽은 그대로, 길은 하나 더", tagged(RINGBY, run))
        shot(f, grab(m, t), B2)
        said(f, N2, 420, "막힌 자리에서", 54, WHITE, i, c[2]+2)
        said(f, N2, 500, "고르는 도움", 62, G, i, c[2]+10)
        return f.im
    f = Frame("벽은 그대로, 길은 하나 더" if k > 2 else "엔딩이 코앞인데", DRAWN)
    y, w = 830, 1100
    road(f, y, 800)
    ending(f, 1560, y, i, 1.5)
    opened = eased(ramp(i, c[3]+20, 30)) if k >= 3 else 0.
    if k == 4:
        u = eased(clamp((i-c[4])/max(1, n-c[4]-30)))
        a = mix(560, 1330, u)
        b = mix(760, 1470, u)
        over = 540*sin(pi*clamp((b-820)/520)) if 820 < b < 1340 else 0.
        if w-90 < a < w+90:
            wall(f, w, y, 500, 210, 1.)
        walker(f, i, a, y, .98, u < 1, 1, BLUE) if u < 1 else person(f, a, y, .98, "cheer", 1, BLUE)
        if not w-90 < a < w+90:
            wall(f, w, y, 500, 210, 1.)
        person(f, b, y-over, .98, "cheer" if u >= 1 else "strike" if over else gait(i/30, 40, 6), 1, G)
        said(f, 480, 290, "끝을 보는 사람이", 58, WHITE, i, c[4]+4)
        said(f, 480, 370, "더 많아진다", 68, Y, i, c[4]+12)
        return f.im
    wall(f, w, y, 500, 210, opened)
    person(f, 760, y, 1.5, "think" if k < 3 else "stand", 1, G)
    if k == 0:
        said(f, 440, 300, "왜 접게 될까?", 72, Y, i, 14)
    elif k == 1:
        traced(f, bow((800, 420), (1430, 420), 180), ramp(i, c[1]+6, 30), R, 11, True)
        said(f, 440, 300, "길이 하나뿐", 72, R, i, c[1]+10)
    else:
        traced(f, bow((800, 420), (1430, 420), 180), 1., R, 11, True)
        traced(f, [(900, y-100), (1330, y-100)], ramp(i, c[3]+44, 20), G, 12, True)
        said(f, 440, 300, "벽은 그대로", 60, WHITE, i, c[3]+4)
        said(f, 440, 390, "길은 하나 더", 72, G, i, c[3]+30)
    return f.im


SCENES = {f"{q:02}": globals()[f"s{q:02}"] for q in range(1, 16)}


def render(scene, progress, grab):
    n = length(scene)
    return SCENES[scene](grab, min(n-1, max(0, round(progress*n))), n)
