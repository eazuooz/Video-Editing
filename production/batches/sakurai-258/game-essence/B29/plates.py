"""GE29 · Why the people who made a game find it easy: tie one hand and look again.

Every recording plays at its own speed; where the picture stands still the heading says so. The five jumpers, the
stage with the pits, the columns and the check list are our own drawings with values we made up.
"""
import json
from math import cos, pi, sin
from pathlib import Path

from PIL import Image

from kit import (BG, BLUE, CREAM, DEEP, G, GRID, HAIR, M, POSES, PURPLE, R, SKIN, WHITE, Y, Frame, bow, bubble, burst,
                 chip, clamp, cross, dashed, eased, flag, foe, frame_box, gait, heart, joints, mix, panel, person, pic,
                 pointer, puff, ramp, ring, shade, shield, smooth, tick, tint, traced)

PAIRS = json.loads(Path(__file__).with_name("subtitle-pairs.json").read_text("utf-8"))["scenes"]


def drafted(cues):
    """Length and cue starts guessed from the number of letters. Only used until a recording sets the clock."""
    w = [len(q["ko"].replace(" ", "").replace("\n", ""))*.1538+.3 for q in cues]
    total = sum(w)+.4
    return total, tuple(sum(w[:k])/total for k in range(len(w)))


# ---- measured in the recordings ----------------------------------------------------------------------
SHOT = (312, 156, 1608, 885)                            # a whole recording as the main picture
B2, N2 = (86, 156, 1382, 885), 1608                     # the same size at the left, and the middle of the notes beside it
OLDTV, N4 = (86, 156, 1098, 885), 1466                  # a recording that is 1500 x 1080
FULL4 = (0, 0, 1500, 1080)
LEFT, RIGHT = (86, 240, 936, 718), (984, 240, 1834, 718)
DROP, BACK, OVER = 321.75, 325.95, 328.5                # she is gone below; stands there again; has crossed
WRONG, GOOD = 321.3, 327.9                              # in the air, too low and high enough
STRIP, BONES, AGAIN = 26.0, 34.4, 36.7                  # the armour flies off; only bones; only bones once more
HOP, TOP = 11.85, 37.7                                  # over the first iron ball; up on the summit
BERRY, EIGHT = 352.5, 358.2                             # she holds the strawberry; the counter shows eight

REFERENCE_SECONDS = {s["id"]: drafted(s["cues"])[0] for s in PAIRS}
CUE_FRAMES = {}
DRAFT = {s["id"]: drafted(s["cues"])[1] for s in PAIRS}

SNOWBY = "셀레스트   ·   UltraPita   ·   Maddy Makes Games"
GHOSTBY = "돌아온 마계촌   ·   소개 영상 Capcom France"
HILLBY = "슈퍼 마리오 64   ·   LongplayArchive   ·   Nintendo"
DRAWN = "우리가 그린 그림"
FAINT = "#7f958c"
NIGHT = "#0c1714"
STEEL = "#8fa1ac"
SAND = "#c9a368"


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
    if s in ("01", "15"):                              # the fall, then the crossing from the same platform
        row = [lead("snow", c[1]-34, 319.3, DROP, c[1], 322.4), ("snow", c[1], c[2], 325.8, 330.2)]
        return [row[0], ("snow", c[1], c[3], 325.8, 330.2)] if s == "01" else [row[0], ("snow", c[1], c[2], 325.8, 329.0)]
    if s == "05":
        return [lead("ghost", c[1]+36, 24.5, STRIP, c[2], 26.5), lead("ghost", c[2]+30, 33.9, BONES, c[3], 35.25),
                ("ghost", c[3], n, 35.36, 37.45)]
    if s == "11":
        return [lead("hill", c[2]+24, 5.5, HOP, c[4], 17.6), lead("hill", c[4]+66, 36.6, TOP, n, 39.9)]
    if s == "13":
        return [lead("snow", c[1]+6, 349.6, BERRY, n, 360.2)]
    return []


def at(s, i, k=None):
    """(media, source second, still running) of one span; before and after it the nearest frame stands still."""
    table = spans(s)
    if k is None:
        k = max([0]+[j for j, r in enumerate(table) if r[1] <= i])
    m, a, b, x, end = table[k]
    b = min(b, a+max(1, round((end-x)*60)))
    return m, x+(max(a, min(b-1, i))-a)/60, a <= i < b and end > x


SOUND = {"hill": "hill"}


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


def faded(f, u, draw):
    """Draws with the strength u."""
    if u <= 0:
        return
    if u >= 1:
        draw()
        return
    keep = f.im.copy()
    draw()
    blended(f, keep, u)


def ground(f, y=830, x0=86, x1=1834):
    f.line(x0, y+4, x1, y+4, GRID, 6)


def pad(f, x, y, k=1., off=False):
    f.d.rounded_rectangle((x-34*k, y-20*k, x+34*k, y+20*k), radius=round(15*k), fill="#cfd8da")
    f.d.ellipse((x-22*k, y-9*k, x-6*k, y+7*k), fill="#3c4a4c")
    f.d.ellipse((x+8*k, y-8*k, x+20*k, y+4*k), fill=FAINT if off else R)


def sack(f, x, y, k=1.):
    """A sand bag tied to a limb."""
    f.d.rounded_rectangle((x-26*k, y-18*k, x+26*k, y+30*k), radius=round(14*k), fill=SAND)
    f.line(x-20*k, y-16*k, x+20*k, y-16*k, "#7a5c33", max(3, round(7*k)))


def sacked(f, x, y, k, pose, face=1, tone=G):
    """Our maker with sand bags on both feet and one hand."""
    person(f, x, y, k, pose, face, tone)
    j = joints(x, y, k, pose, face)
    sack(f, *j["hand"], .8*k)
    a, b = j["toe"]
    sack(f, a-face*16*k, b-34*k, .8*k)


STOPS = (300, 760, 1160, 1600)                          # where a jumper lands on our stage


def stage(f, y, hard=0., sel=None, foes=True):
    """Ground, two platforms in a pit, ground, flag. hard goes from 0 to 1."""
    w = mix(250, 104, hard)
    f.d.rectangle((100, y, 470, y+150), fill=DEEP)
    f.line(100, y, 470, y, M, 8)
    f.d.rectangle((1420, y, 1820, y+150), fill=DEEP)
    f.line(1420, y, 1820, y, M, 8)
    for q, x in enumerate(STOPS[1:3]):
        f.d.rounded_rectangle((x-w/2, y, x+w/2, y+34), radius=10, fill=Y if sel == q else M)
    if hard > .05:
        for q in range(23):
            x = 492+40*q
            f.d.polygon([(x-16, y+150), (x+16, y+150), (x, y+150-46*min(1, hard*1.4))], fill=STEEL)
    flag(f, 1750, y, 1., R, 0)
    if foes and hard > .3:
        u = clamp((hard-.3)/.5)
        foe(f, 960, y-150, .62*u, R)
        foe(f, 560, y-190, .5*u, R)


def hopper(f, u, y, k=.8, last=3., tone=G, bags=False, face=1, miss=None):
    """Somebody on our stage. u counts the stops from 0 to 3; miss is the stop whose jump ends in the pit."""
    u = min(u, last)
    q = min(2, int(u))
    z = u-q
    a, b = STOPS[q], STOPS[q+1]
    hop = clamp((z-.18)/.7)
    x = mix(a, b, hop)
    yy = y-190*sin(pi*hop)
    pose = "strike" if 0 < hop < 1 else "ready"
    if miss is not None and q == miss and hop > .5:
        yy = y-190+(hop-.5)*2*330
        x = mix(a, b, .5+(hop-.5)*.5)
        pose = "fall"
    (sacked if bags else person)(f, x, yy, k, pose, face, tone)
    return x, yy, hop


def star(f, x, y, r, tone):
    f.d.polygon([(x+(r if q % 2 == 0 else r*.45)*sin(q*pi/5), y-(r if q % 2 == 0 else r*.45)*cos(q*pi/5)) for q in range(10)], fill=tone)


# ---- 01 · the same platform twice ------------------------------------------------------------------------------

def s01(grab, i, n):
    c, k, v = cue("01", i)
    if k <= 2:
        m, t, run = at("01", i)
        f = Frame("같은 자리, 두 번째", tagged(SNOWBY, run))
        shot(f, grab(m, t), B2)
        said(f, N2, 380, "셀레스트", 72, WHITE, i, 6)
        if k == 0 and t >= 321.6:
            f.text(N2, 510, "떨어졌다", 72, R)
        elif k >= 1:
            said(f, N2, 510, "두 번째", 60, M, i, c[1]+4)
            if t >= OVER:
                f.text(N2, 600, "건넜다", 80, G)
        return f.im
    f = Frame("같은 자리, 두 번째", tagged(SNOWBY, False))
    shot(f, grab("snow", WRONG), LEFT)
    shot(f, grab("snow", GOOD), RIGHT)
    if k == 3:
        chip(f, 960, 200, "왜 다들 포기할까?", 68, Y, "c", ramp(i, when(c, 3, .4), 12))
        said(f, 511, 790, "처음", 72, R, i, c[3]+4)
        said(f, 1409, 790, "길을 안 뒤", 72, G, i, c[3]+14)
    else:
        f.text(511, 790, "처음 하는 사람", 72, R)
        f.text(1409, 790, "만든 사람", 72, G)
    return f.im


# ---- 02 · it can be beaten -------------------------------------------------------------------------------------

def s02(grab, i, n):
    c, k, v = cue("02", i)
    f = Frame("깰 수는 있다", DRAWN)
    y = 640
    hard = eased(ramp(i, c[1]+4, 70)) if k <= 1 else 1.
    stage(f, y, hard)
    if k == 0:
        hopper(f, 3*v, y)
        said(f, 950, 770, "어렵게 만들기", 76, WHITE, i, 8)
    elif k == 1:
        person(f, STOPS[0], y, .8, "stand", 1, G)
        said(f, 640, 230, "적을 늘리고", 68, R, i, c[1]+4)
        said(f, 1280, 230, "발판은 좁게", 68, Y, i, when(c, 1, .45))
    elif k == 2:
        tries = [(0, 0), (1, 1), (2, None)]
        q = min(2, int(v*3))
        z = v*3-q
        if q < 2:
            hopper(f, tries[q][0]+z, y, miss=tries[q][1])
        else:
            hopper(f, 1.6+1.4*z, y)
        for p in range(q):
            cross(f, 300+80*p, 250, 26, R, 11)
        if v > .95:
            tick(f, 470, 250, 34, G, 14)
        f.text(200, 250, "도전", 52, M)
    else:
        for p in range(2):
            cross(f, 300+80*p, 250, 26, R, 11)
        tick(f, 470, 250, 34, G, 14)
        f.text(200, 250, "도전", 52, M)
        person(f, 1600, y, .8, "cheer", 1, G)
        said(f, 1080, 230, "깰 수 있다", 72, G, i, c[3]+4)
        said(f, 1080, 330, "누구나 깰 수 있다 ?", 60, R, i, when(c, 3, .45))
    return f.im


# ---- 03, 04 · one team, five jumps -----------------------------------------------------------------------------

LEAPS = (120, 330, 185, 260, 75)
TEAM = (G, BLUE, PURPLE, "#ffb870", CREAM)
XS = (300, 630, 960, 1290, 1620)


def team(f, i, bar_at=None, lit=None, judge=0.):
    """Five people hop as high as they can. bar_at is a height to clear."""
    ground(f)
    z = abs(sin(i*pi/46))
    for q, x in enumerate(XS):
        ok = bar_at is None or LEAPS[q] >= bar_at-1
        tone = TEAM[q]
        if bar_at is not None and judge > 0 and not ok:
            tone = tint(tone, "#3b4a45", .8*judge)
        yy = 830-LEAPS[q]*z
        person(f, x, yy, .85, "cheer" if z > .3 else "ready", 1, tone)
        if lit == q:
            ring(f, x, yy-110, 150, Y, 1., 8)
        if judge > 0 and bar_at is not None:
            (tick if ok else cross)(f, x+95, 780, 28, G if ok else R, 11)
    if bar_at is not None:
        f.line(140, 830-bar_at, 1780, 830-bar_at, Y, 8)
        for x in (140, 1780):
            f.line(x, 830, x, 830-bar_at, Y, 8)


def s03(grab, i, n):
    c, k, v = cue("03", i)
    f = Frame("가장 잘하는 사람", DRAWN)
    if k == 0:
        team(f, i)
        for q, x in enumerate(XS):
            u = ramp(i, 23+4*q, 12)
            f.line(x-70, 830-LEAPS[q], x-70+140*u, 830-LEAPS[q], TEAM[q], 8)
        said(f, 960, 230, "같은 팀, 다른 실력", 68, WHITE, i, 8)
    elif k == 1:
        team(f, i, 330*eased(ramp(i, c[1]+4, 34)), 1)
        said(f, 1290, 230, "가장 잘하는 사람", 68, Y, i, c[1]+4)
    else:
        team(f, i, 330, None, ramp(i, c[2]+6, 14))
        said(f, 1290, 230, "나머지는 못 넘는다", 68, R, i, c[2]+6)
    return f.im


def s04(grab, i, n):
    c, k, v = cue("04", i)
    f = Frame("가운데도 높다", DRAWN)
    if k == 0:
        team(f, i, mix(330, 185, eased(ramp(i, c[0]+20, 40))), 2)
        said(f, 960, 230, "가운데 사람에게?", 68, Y, i, 8)
    elif k == 1:
        ground(f)
        f.line(140, 645, 1780, 645, Y, 8)
        for x in (140, 1780):
            f.line(x, 830, x, 645, Y, 8)
        z = abs(sin(i*pi/46))
        person(f, 700, 830-185*z, .85, "cheer" if z > .3 else "ready", 1, PURPLE)
        person(f, 1220, 830-50*z, .85, "cheer" if z > .3 else "ready", 1, WHITE)
        f.text(700, 230, "가운데 사람", 60, PURPLE)
        f.text(1220, 230, "처음 하는 사람", 60, WHITE)
        cross(f, 1380, 780, 34, R, 13)
        tick(f, 860, 780, 34, G, 13)
    elif k == 2:
        ground(f, 830, 86, 700)
        person(f, 380, 830, 1.7, "ready", 1, PURPLE)
        a, b = joints(380, 830, 1.7, "ready", 1)["hand"]
        pad(f, a+8, b, 1.4)
        f.text(1250, 220, "이 판을 해 본 횟수", 56, M)
        many = round(60*eased(clamp(v*1.25)))
        for q in range(many):
            x, y = 840+72*(q % 12)+(q % 12)//5*20, 310+108*(q//12)
            f.line(x, y, x, y+70, PURPLE, 11)
    else:
        f.text(960, 220, "손님의 하루", 60, M)
        words = ("학교 · 일", "밥", "친구", "운동", "다른 게임", "이 게임", "잠")
        wide = (4, 1.3, 1.5, 1.3, 1.7, 1.6, 4)
        x = 110
        for q, (word, w) in enumerate(zip(words, wide)):
            b = x+w*110
            u = ramp(i, c[3]+4+5*q, 10)
            mine = q == 5
            faded(f, u, lambda: (f.d.rounded_rectangle((x+5, 380, b-5, 560), radius=16, fill=Y if mine else DEEP),
                                 f.text((x+b)/2, 470, word, 46, BG if mine else WHITE)))
            if mine:
                spot = (x+b)/2
                faded(f, u, lambda: (f.line(spot, 580, spot, 650, Y, 8), f.text(spot, 700, "이 게임은 여기뿐", 60, Y)))
            x = b
    return f.im


# ---- 05 · what a newcomer sees ---------------------------------------------------------------------------------

def s05(grab, i, n):
    c, k, v = cue("05", i)
    m, t, run = at("05", i)
    f = Frame("처음 하는 사람의 화면", tagged(GHOSTBY, run))
    shot(f, grab(m, t), B2)
    if k == 0:
        said(f, N2, 440, "돌아온", 68, WHITE, i, 6)
        said(f, N2, 530, "마계촌", 80, WHITE, i, 6)
    elif k == 1 and t >= STRIP:
        ring(f, *on((940, mix(585, 680, clamp((t-STRIP)/.5))), B2), 92, Y, ramp(t*60, STRIP*60, 12), 9)
        f.text(N2, 440, "갑옷이", 68, Y)
        f.text(N2, 530, "벗겨졌다", 72, Y)
    elif k == 2 and t >= BONES:
        ring(f, *on((mix(858, 715, clamp((t-BONES)/.55)), mix(715, 800, clamp((t-BONES)/.6))), B2), 92, R, ramp(t*60, BONES*60, 12), 9)
        f.text(N2, 480, "뼈만 남았다", 72, R)
    elif k == 3:
        said(f, N2, 440, "어디서", 72, WHITE, i, c[3]+4)
        said(f, N2, 530, "무엇이 나올까?", 64, R, i, c[3]+12)
    return f.im


# ---- 06 · four steps -------------------------------------------------------------------------------------------

STEPS = (("Legend", R, 330), ("Knight", "#ffb870", 450), ("Squire", Y, 570), ("Page", G, 690))


def knight(f, x, y, k, pose, tone=STEEL):
    person(f, x, y, k, pose, 1, tone)


def s06(grab, i, n):
    c, k, v = cue("06", i)
    f = Frame("네 가지 난이도", "우리가 그린 그림   ·   실제 화면 아님")
    for q, (word, tone, y) in enumerate(STEPS):
        x = 130+415*q
        u = ramp(i, 6+9*q, 14) if k == 0 else 1.
        lit = (k == 0) or (k == 1 and q in (0, 1)) or (k == 2 and q == 3)
        faded(f, u, lambda: (f.d.rounded_rectangle((x, y+100, x+400, 880), radius=14, fill=DEEP),
                             f.line(x+8, y+100, x+392, y+100, tone if lit else GRID, 10),
                             f.text(x+200, y+152, word, 58, tone if lit else FAINT)))
    if k == 0:
        said(f, 1450, 260, "어려운 쪽  →  쉬운 쪽", 56, M, i, 40)
        faded(f, ramp(i, 20, 10), lambda: knight(f, 330, 430, .95, "ready"))
    elif k == 1:
        move = eased(ramp(i, when(c, 1, .78), 26))
        if v < .5:
            z = (v*4) % 1
            knight(f, 330, 430, .95, "ready" if z < .4 else "fall")
            if .4 < z < .7:
                burst(f, 400, 300, .7, R, .4)
            for q in range(int(v*4)+(z > .4)):
                cross(f, 150+66*q, 250, 22, R, 10)
        else:
            knight(f, mix(330, 745, move), mix(430, 550, move)-90*sin(pi*move), .95, "ready" if move in (0, 1) else "strike")
            u = ramp(i, when(c, 1, .5), 8)
            panel(f, (1010, 200, 1790, 480), NIGHT, Y, 6, 22)
            f.text(1400, 270, "난이도를 낮출까요?", 60, WHITE)
            for q, word in enumerate(("예", "아니요")):
                hit = q == 0 and i > when(c, 1, .74)
                f.d.rounded_rectangle((1110+310*q, 340, 1380+310*q, 430), radius=18, fill=G if hit else DEEP)
                f.text(1245+310*q, 386, word, 52, BG if hit else WHITE)
            pointer(f, mix(1420, 1290, eased(ramp(i, when(c, 1, .55), 18))), 400, 1.2)
    else:
        z = v
        pose = "ready" if z < .15 else "fall" if z < .5 else "cheer"
        if .5 <= z < .75:
            ring(f, 1575, 660, 60+260*(z-.5)*2, G, 1., 9)
        knight(f, 1575, 790, .95, pose)
        if .15 <= z < .32:
            burst(f, 1650, 650, .8, R, .4)
        said(f, 760, 260, "쓰러진 그 자리에서", 64, G, i, when(c, 2, .45))
    return f.im


# ---- 07 · only once --------------------------------------------------------------------------------------------

def monitor(f, x, y, w=520, h=300):
    f.d.rounded_rectangle((x-w/2, y-h, x+w/2, y), radius=16, fill=NIGHT, outline=M, width=8)
    f.line(x, y, x, y+70, M, 14)


def little(f, x, y, u, spot=None, line=0.):
    """The stage of the game, small, on a monitor whose bottom middle is (x, y)."""
    for a, b in ((-230, -90), (-40, 50), (110, 230)):
        f.line(x+a, y-80, x+b, y-80, M, 9)
    p = [(-190, 0), (-90, 0), (5, 90), (5, 0), (160, 0)]
    q = min(3, int(u*4))
    z = clamp(u*4-q)
    a, b = x+mix(p[q][0], p[q+1][0], z), y-84-60*sin(pi*z)*(q in (1, 3))
    f.dot(a, b-14, G, 17)
    if spot:
        ring(f, x-65, y-80, 40, R, spot, 7)
    if line:
        pts = bow((x-190, y-120), (x-10, y-120), 70)+bow((x-10, y-120), (x+170, y-120), 70)
        traced(f, pts, line, Y, 8, True)


def s07(grab, i, n):
    c, k, v = cue("07", i)
    f = Frame("처음은 한 번뿐", DRAWN)
    if k == 3:
        for q, (word, u, tone) in enumerate((("게임 전체", 1., M), ("지켜볼 수 있는 시간", .34, Y))):
            y = 380+230*q
            f.text(200, y-70, word, 60, tone, "l")
            f.d.rounded_rectangle((200, y-26, 1720, y+34), radius=30, fill=DEEP)
            w = u*eased(ramp(i, c[3]+6+16*q, 34))
            if w > .03:
                f.d.rounded_rectangle((200, y-26, 200+1520*w, y+34), radius=30, fill=tone)
        said(f, 1230, 760, "뒤쪽은 못 본다", 64, R, i, when(c, 3, .6))
        return f.im
    ground(f)
    monitor(f, 420, 600)
    f.d.rectangle((120, 670, 720, 690), fill="#6b4f39")
    for x in (160, 680):
        f.line(x, 690, x, 830, "#6b4f39", 14)
    second = k == 2
    prog = (i % 150)/150
    stuck = k == 1 or (k == 0 and prog > .28)
    little(f, 420, 580, min(prog, .28)+.012*sin(i/4) if not second and stuck else prog, ramp(i, c[1]+4, 14) if k == 1 else None,
           ramp(i, c[2]+10, 30) if second else 0.)
    person(f, 860, 830, 1.35, "ready", -1, WHITE)
    a, b = joints(860, 830, 1.35, "ready", -1)["hand"]
    pad(f, a-4, b, 1.2)
    person(f, 1420, 830, 1.35, "think" if k else "stand", -1, G)
    f.text(860, 440, "처음 하는 사람" if not second else "두 번째", 50, WHITE if not second else Y)
    f.text(1420, 440, "만든 사람", 50, G)
    if k == 0:
        said(f, 1140, 230, "첫 번째 판", 72, WHITE, i, 8)
    elif k == 1:
        panel(f, (1540, 520, 1800, 800), CREAM, "#8b8672", 5, 12)
        for q, word in enumerate(("구덩이 앞", "멈칫", "세 번")):
            said(f, 1670, 580+72*q, word, 44, "#33413b", i, c[1]+20+16*q)
        said(f, 1140, 230, "막힌 곳이 보인다", 72, R, i, c[1]+6)
    else:
        said(f, 1140, 230, "이제 길을 안다", 72, Y, i, c[2]+10)
    return f.im


# ---- 08 · a handicap -------------------------------------------------------------------------------------------

def s08(grab, i, n):
    c, k, v = cue("08", i)
    f = Frame("핸디캡", DRAWN)
    ground(f, 830, 86, 800)
    u = ramp(i, 30, 20)
    if u < 1:
        person(f, 420, 830, 2., "ready", 1, G)
        j = joints(420, 830, 2., "ready", 1)
        faded(f, u, lambda: (sack(f, *j["hand"], 1.6), sack(f, j["toe"][0]-32, j["toe"][1]-68, 1.6)))
    else:
        sacked(f, 420, 830+3*sin(i/9), 2., "ready", 1, G)
    base = 780
    f.line(930, base, 1800, base, GRID, 6)
    for q, (word, h, tone) in enumerate((("만든 사람", 480, G), ("처음 하는 사람", 190, WHITE))):
        x = 1120+460*q
        f.text(x, base+48, word, 50, tone)
        grow = eased(ramp(i, 8+8*q, 24))
        if q == 0 and k == 2:
            z = eased(ramp(i, c[2]+6, 40))
            f.d.rounded_rectangle((x-90, base-480, x+90, base-190), radius=14, outline=SAND, width=6)
            f.d.rounded_rectangle((x-84, base-474, x+84, base-196-278*(1-z)+0), radius=10, fill=SAND)
            f.d.rounded_rectangle((x-90, base-190, x+90, base), radius=14, fill=tone)
            f.text(x, base-335, "핸디캡", 52, BG) if z > .6 else None
        else:
            f.d.rounded_rectangle((x-90, base-h*grow, x+90, base), radius=14, fill=tone) if grow > .05 else None
    if k == 2:
        dashed(f, (1000, base-194, 1740, base-186), Y, 5, 26)
        said(f, 1600, 330, "비슷한 높이", 60, Y, i, when(c, 2, .5))
    elif k == 0:
        said(f, 1600, 330, "익숙함의 차이", 60, M, i, 30)
    named(f, i, c[1]+2, c[2], "Handicap", "핸디캡", "나에게 거는 불리한 조건", Y, 960, 868) if k == 1 else None
    return f.im


# ---- 09 · one hand ---------------------------------------------------------------------------------------------

def bigpad(f, x, y, one=0., left=False, right=False):
    """A large pad with the player's two hands. one takes the right hand away."""
    f.d.rounded_rectangle((x-300, y-130, x+300, y+130), radius=110, fill="#cfd8da")
    f.d.rectangle((x-200, y-26, x-88, y+26), fill=G if left else "#3c4a4c")
    f.d.rectangle((x-170, y-56, x-118, y+56), fill=G if left else "#3c4a4c")
    f.d.ellipse((x+100, y-50, x+200, y+50), fill=Y if right else "#a04a42")
    for s in (-1, 1):
        a = x+s*(330+240*(one if s > 0 else 0))
        b = y+70+160*(one if s > 0 else 0)
        tone = SKIN if s < 0 or one < .05 else tint(SKIN, BG, .55*one)
        f.d.rounded_rectangle((a-70, b-70, a+70, b+110), radius=60, fill=tone)
        f.line(a-s*30, b-30, a-s*(150 if s < 0 or one < .05 else 90), b-66, tone, 46)
        f.d.rectangle((a-62, b+90, a+62, b+190), fill=G)


def s09(grab, i, n):
    c, k, v = cue("09", i)
    f = Frame("한 손으로", DRAWN)
    one = eased(ramp(i, 40, 34)) if k == 0 else 1.
    if k == 0:
        bigpad(f, 960, 480, one)
        said(f, 960, 240, "첫째  ·  한 손", 76, Y, i, 8)
        if one >= 1:
            cross(f, 1640, 420, 44, R, 14)
        return f.im
    if k == 3:
        ground(f)
        person(f, 560, 830, 2., "ready", 1, WHITE)
        a, b = joints(560, 830, 2., "ready", 1)["hand"]
        pad(f, a+12, b, 1.7)
        person(f, 1360, 830, 2., "ready", -1, G)
        a, b = joints(1360, 830, 2., "ready", -1)["hand"]
        pad(f, a-12, b, 1.7)
        f.text(560, 220, "처음 잡은 사람", 60, WHITE)
        f.text(1360, 220, "한 손을 묶은 나", 60, G)
        said(f, 960, 420, "머뭇", 72, Y, i, c[3]+8)
        said(f, 960, 510, "머뭇", 72, Y, i, c[3]+20)
        return f.im
    beat = (i//22) % 2
    y = 560
    stage(f, y, .25, foes=False)
    if k == 1:
        z = v
        hopper(f, z*1.0, y, miss=0 if z > .3 else None)
        f.text(1000, 230, "이동", 72, G if beat else FAINT)
        f.text(1240, 230, "↔", 72, M)
        f.text(1480, 230, "뛰기", 72, FAINT if beat else Y)
        ring(f, 1000 if beat else 1480, 230, 92, WHITE, 1., 6)
    else:
        z = (sin(v*4*pi)+1)/2
        a = mix(300, 420, z)
        person(f, a, y, .8, gait(i/26, 24) if v < .8 else "think", 1, G)
        said(f, 960, 230, "…지금 뛸까?", 76, Y, i, c[2]+6)
        ring(f, 460, y, 60, R, ramp(i, c[2]+10, 14), 8)
    bigpad_small(f, 960, 800, beat, k)
    return f.im


def bigpad_small(f, x, y, beat, k):
    """The pad under the stage: one thumb runs between two buttons."""
    f.d.rounded_rectangle((x-190, y-62, x+190, y+62), radius=56, fill="#cfd8da")
    f.d.rectangle((x-130, y-14, x-70, y+14), fill="#3c4a4c")
    f.d.rectangle((x-114, y-30, x-86, y+30), fill="#3c4a4c")
    f.d.ellipse((x+70, y-28, x+126, y+28), fill="#a04a42")
    a = x-100 if beat else x+98
    f.dot(a, y+8, SKIN, 32)
    f.line(a, y+20, a-20, y+84, SKIN, 40)


# ---- 10 · one heart --------------------------------------------------------------------------------------------

def hearts(f, x, y, full, total=3):
    for q in range(total):
        heart(f, x+92*q, y, 19, R if q < full else "#33443f")


def lane(f, y, z, full, name, tone):
    """A walk with one hit on the way. Returns what is left."""
    f.line(300, y+4, 1800, y+4, GRID, 6)
    flag(f, 1740, y, .8, G, 0)
    hit = .42
    foe(f, 960, y-260 if z < 0 else mix(y-260, y-180, clamp(z/hit)) if z < hit else mix(y-180, y-260, clamp((z-hit)/.3)), .5, R)
    left = full-(z >= hit)
    f.text(180, y-190, name, 48, tone)
    hearts(f, 90, y-100, left)
    if left == 0:
        person(f, 960, y, .8, "fall", 1, G)
    else:
        person(f, mix(360, 1660, clamp(z)), y, .8, gait(z*9, 34), 1, G)
    if hit <= z < hit+.1:
        burst(f, 960, y-130, .8, Y, .3)
    return left


def s10(grab, i, n):
    c, k, v = cue("10", i)
    f = Frame("체력을 한 칸으로", DRAWN)
    if k == 0:
        person(f, 480, 830, 2., "ready", 1, G)
        ground(f)
        said(f, 1250, 280, "둘째  ·  체력", 76, Y, i, 8)
        gone = int(clamp((i-34)/40)*2.01)
        for q in range(3):
            heart(f, 1010+240*q, 520, 46, R if q < 3-gone else "#33443f")
        return f.im
    if k == 3:
        ground(f, 700)
        spots = ((420, 5), (820, 1), (1180, 2), (1560, 0))
        for q, (x, m) in enumerate(spots):
            f.d.rectangle((x-90, 560 if q % 2 else 610, x+90, 700), fill=DEEP)
            for p in range(m):
                a, b = x-64+44*(p % 4), (500 if q % 2 else 550)-54*(p//4)
                u = ramp(i, c[3]+4*p+6*q, 8)
                if u > 0:
                    cross(f, a, b, 18*u, R, 9)
        ring(f, 420, 520, 150, Y, ramp(i, when(c, 3, .45), 18), 10)
        said(f, 960, 260, "여기서 자꾸 쓰러진다", 72, Y, i, when(c, 3, .45))
        return f.im
    lane(f, 470, v if k == 1 else 1., 3, "세 칸", WHITE)
    lane(f, 830, -.01 if k == 1 else v, 1, "한 칸", Y)
    if k == 1 and v > .55:
        f.text(1400, 200, "맞은 줄도 모른다", 52, M) if v > .62 else None
    if k == 2 and v > .5:
        f.text(1300, 640, "바로 보인다", 60, R)
        cross(f, 960, 690, 26, R, 11)
    return f.im


# ---- 11 · never touch the ball ---------------------------------------------------------------------------------

def s11(grab, i, n):
    c, k, v = cue("11", i)
    m, t, run = at("11", i)
    f = Frame("조건을 더 걸기", tagged(HILLBY, run))
    shot(f, grab(m, t), OLDTV, FULL4)
    if k == 0:
        said(f, N4, 420, "셋째", 64, M, i, 6)
        said(f, N4, 520, "더 엄한 조건", 76, Y, i, 12)
    elif k == 1:
        said(f, N4, 420, "슈퍼 마리오 64", 72, WHITE, i, c[1]+4)
    elif k in (2, 3):
        panel(f, (1170, 260, 1762, 420), NIGHT, Y, 6, 20)
        f.text(N4, 310, "우리가 건 조건", 40, M)
        f.text(N4, 372, "쇠공에 닿지 않기", 58, Y)
        tries = sum(t >= x for x in (12.3, 14.2))
        for q in range(tries):
            tick(f, 1370+190*q, 540, 42, G, 15)
        if k == 3:
            said(f, N4, 680, "걷던 길이", 60, WHITE, i, c[3]+4)
            said(f, N4, 762, "아슬아슬", 76, R, i, c[3]+12)
    else:
        for q in range(2):
            tick(f, 1370+190*q, 540, 42, G, 15)
        if t >= TOP:
            f.text(N4, 380, "꼭대기", 84, G)
        said(f, N4, 700, "아직 넉넉하다", 64, G, i, when(c, 4, .5))
    return f.im


# ---- 12 · read the result --------------------------------------------------------------------------------------

def s12(grab, i, n):
    c, k, v = cue("12", i)
    f = Frame("묶고 해 본 결과", DRAWN)
    y = 620
    stage(f, y, .3, foes=False)
    if k == 0:
        x, _, hop = hopper(f, 1.05*v, y, bags=True)
        if v > .9:
            tick(f, 560, 400, 44, G, 15)
        said(f, 960, 230, "묶고도 넘었다", 72, G, i, when(c, 0, .35))
    elif k == 1:
        tick(f, 560, 400, 44, G, 15)
        hopper(f, 1+clamp(v*1.5)*.98, y, bags=True, miss=1)
        if v > .55:
            cross(f, 960, 500, 48, R, 16)
        said(f, 960, 230, "여기서 막힌다", 72, R, i, when(c, 1, .5))
    else:
        tick(f, 560, 400, 44, G, 15)
        u = eased(ramp(i, c[2]+4, 22))
        f.d.rounded_rectangle((960-70*u, y+0, 960+70*u, y+34), radius=10, fill=Y)
        z = clamp((v-.3)/.7)
        hop = z*2
        q = min(1, int(hop))
        w = clamp((hop-q-.1)/.8)
        a, b = ((760, 960), (960, 1160))[q]
        person(f, mix(a, b, w), y-110*sin(pi*w), .8, "strike" if 0 < w < 1 else "ready", 1, WHITE)
        said(f, 700, 230, "발판 하나 더", 72, Y, i, c[2]+4)
        said(f, 1300, 230, "처음 하는 사람도", 60, WHITE, i, when(c, 2, .4))
    return f.im


# ---- 13 · a hard thing to choose -------------------------------------------------------------------------------

def s13(grab, i, n):
    c, k, v = cue("13", i)
    m, t, run = at("13", i)
    f = Frame("어려움은 고르게", tagged(SNOWBY, run))
    shot(f, grab(m, t), B2)
    if k == 0:
        said(f, N2, 440, "어려운 일을", 64, WHITE, i, c[0]+6)
        said(f, N2, 530, "해내는 기쁨", 68, Y, i, c[0]+14)
    elif k == 1:
        said(f, N2, 480, "딸기", 88, R, i, c[1]+4)
    elif k == 2:
        said(f, N2, 440, "안 먹어도", 68, WHITE, i, c[2]+4)
        said(f, N2, 530, "갈 수 있다", 72, G, i, c[2]+12)
    else:
        said(f, N2, 440, "어려움은", 64, WHITE, i, c[3]+4)
        said(f, N2, 530, "고르게", 84, Y, i, c[3]+10)
    if t >= EIGHT:
        ring(f, *on((80, 90), B2), 62, Y, ramp(t*60, EIGHT*60, 12), 8)
    return f.im


# ---- 14 · the check list ---------------------------------------------------------------------------------------

def s14(grab, i, n):
    c, k, v = cue("14", i)
    f = Frame("오늘 해 볼 일", DRAWN)
    ink, soft, red = "#33413b", "#8b8672", "#d0563f"
    if k == 3:
        f.text(960, 240, "난이도", 60, M)
        x0, x1, y = 300, 1620, 520
        f.line(x0, y, x1, y, GRID, 18)
        f.text(x0, y+90, "쉽다", 56, G)
        f.text(x1, y+90, "어렵다", 56, R)
        z = eased(ramp(i, when(c, 3, .3), 40))
        a = mix(1180, 720, z)
        f.dot(1180, y, FAINT, 30)
        f.text(1180, y-90, "내 짐작", 52, FAINT)
        f.dot(a, y, Y, 42)
        if z > .1:
            traced(f, bow((1180, y+60), (760, y+60), -60), z, Y, 10, True)
        if z >= 1:
            f.text(720, y-90, "딱 맞는 곳", 64, Y)
        return f.im
    f.d.rounded_rectangle((110, 180, 900, 850), radius=20, fill="#efe8d4")
    f.text(505, 240, "내 게임  ·  1-1", 56, ink)
    f.line(150, 296, 860, 296, soft, 4)
    rows = ("한 손으로", "체력 한 칸으로", "적에 닿지 않기")
    if k >= 1:
        for q, word in enumerate(rows):
            y = 390+120*q
            at0 = when(c, 1, .05+.3*q)
            faded(f, ramp(i, at0, 10), lambda: (f.d.rounded_rectangle((170, y-30, 230, y+30), radius=10, outline=soft, width=6),
                                               f.text(270, y, word, 60, ink, "l")))
            if i > at0+26:
                tick(f, 200, y, 30, "#3f7d6c", 12, ramp(i, at0+26, 10))
    if k == 2:
        said(f, 505, 770, "막힌 곳: 둘째 구덩이", 56, red, i, c[2]+6)
    y = 640
    for a, b in ((980, 1200), (1290, 1370), (1560, 1830)):
        f.line(a, y, b, y, M, 12)
    if k == 0:
        ring(f, 1400, 560, 230, Y, ramp(i, 20, 24), 9)
        person(f, 1080, y, .9, "ready", 1, G)
        said(f, 1400, 240, "한 판만", 72, Y, i, 24)
    elif k == 1:
        z = (v*3) % 1
        (sacked if v < .67 else person)(f, mix(1040, 1160, z), y, .9, gait(z*3, 26), 1, G)
        said(f, 1400, 240, "하나씩 바꿔 가며", 60, WHITE, i, c[1]+6)
    else:
        cross(f, 1465, 700, 32, R, 13)
        u = eased(ramp(i, when(c, 2, .5), 20))
        if u > 0:
            f.line(1465-36*u, y, 1465+36*u, y, Y, 14)
        person(f, 1330 if u < 1 else 1465, y, .9, "ready" if u < 1 else "stand", 1, G)
        said(f, 1400, 240, "쉴 자리 하나", 68, Y, i, when(c, 2, .5))
    return f.im


# ---- 15 · through a newcomer's eyes ----------------------------------------------------------------------------

def s15(grab, i, n):
    c, k, v = cue("15", i)
    m, t, run = at("15", i)
    if k <= 1:
        f = Frame("눈높이", tagged(SNOWBY, run))
        shot(f, grab(m, t), B2)
        if k == 0:
            said(f, N2, 440, "왜 다들", 72, WHITE, i, 6)
            said(f, N2, 540, "포기할까?", 80, Y, i, 10)
        else:
            said(f, N2, 440, "길을 아는", 68, WHITE, i, c[1]+4)
            said(f, N2, 530, "우리에게만", 68, G, i, c[1]+4)
            said(f, N2, 620, "쉬웠다", 80, G, i, c[1]+12)
        return f.im
    f = Frame("눈높이", DRAWN)
    ground(f)
    low = eased(ramp(i, c[3]+4, 40)) if k == 3 else 0.
    h = mix(330, 120, low)
    f.line(420, 830-h, 1500, 830-h, Y, 9)
    for x in (420, 1500):
        f.line(x, 830, x, 830-h, Y, 9)
    if k == 2:
        sacked(f, 700, 830, 1.3, "ready", 1, G)
        person(f, 1220, 830, 1.3, "stand", -1, WHITE)
        said(f, 960, 222, "한 손을 묶고 다시", 72, Y, i, c[2]+4)
    else:
        z = abs(sin(max(0, i-c[3]-40)*pi/46))
        sacked(f, 700, 830-165*z, 1.3, "cheer" if z > .3 else "ready", 1, G)
        person(f, 1220, 830-165*z, 1.3, "cheer" if z > .3 else "ready", -1, WHITE)
        said(f, 960, 222, "처음 하는 사람의 눈높이", 72, G, i, c[3]+8)
    return f.im


SCENES = {f"{q:02}": globals()[f"s{q:02}"] for q in range(1, 16)}


def render(scene, progress, grab):
    n = length(scene)
    return SCENES[scene](grab, min(n-1, max(0, round(progress*n))), n)
