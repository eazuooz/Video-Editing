"""GE26 · Two equal armies, one big win: who meets whom and who stands where change how strong a side is.

Every recording plays at its own speed; where the picture stands still the heading says so. The three roads, the ring of
four units, the chess board and the arrow check are our own drawings with rules we made up.
"""
import json
from math import atan2, cos, pi, sin
from pathlib import Path

from PIL import Image

from kit import (BG, BLUE, CREAM, DEEP, G, GRID, HAIR, M, POSES, PURPLE, R, WHITE, Y, Frame, between, blade, bow, burst,
                 chip, clamp, coin, cross, dashed, dog, eased, foe, frame_box, gait, glow, hand, joints, mix, panel,
                 person, pic, puff, ramp, ring, shield, smooth, tick, tint, traced, trooper)

PAIRS = json.loads(Path(__file__).with_name("subtitle-pairs.json").read_text("utf-8"))["scenes"]


def drafted(cues):
    """Length and cue starts guessed from the number of letters. Only used until a recording sets the clock."""
    w = [len(q["ko"].replace(" ", "").replace("\n", ""))*.1538+.3 for q in cues]
    total = sum(w)+.4
    return total, tuple(sum(w[:k])/total for k in range(len(w)))


# ---- measured in the recordings ----------------------------------------------------------------------
SHOT = (312, 156, 1608, 885)                            # a whole recording as the main picture
B2, N2 = (86, 156, 1382, 885), 1608                     # the same size at the left, and the middle of the notes beside it
NINE, SEVENTEEN = 134.8, 136.5                          # rescue team: the two numbers come up
EGGS = (440, 50, 1640, 725)                             # where the eggs, the two partners and the numbers are
LANE = (440, 160, 1400, 700)                            # the narrow path
LEAF, EMBER = 159.2, 161.3                              # the leaves and the flames reach the bird
THROW, EMPTY = 474.6, 477.9                             # pikmin: the first throw, and nobody left at hand
TAIL = 482.6                                            # the tail burns
FIRE = 480.5                                            # the enemy breathes fire
COUNT = (1680, 940, 1910, 1062)                         # the number at the lower right
MARK, WEAK, BURN = 7.35, 36.7, 38.1                     # clair obscur: the mark, the fire hit, the burn
WIDE33 = (0, 0, 2400, 1350)                             # that recording is wider than 16:9

REFERENCE_SECONDS = {s["id"]: drafted(s["cues"])[0] for s in PAIRS}
CUE_FRAMES = {}
DRAFT = {s["id"]: drafted(s["cues"])[1] for s in PAIRS}

PMDBY = "구조대 DX   ·   LongplayArchive   ·   Nintendo"
PIKBY = "피크민 4   ·   Royalty Free Gameplay Footage   ·   Nintendo"
CLAIRBY = "33 원정대   ·   Zutch Korr   ·   Sandfall"
DRAWN = "우리가 그린 그림"
FAINT = "#7f958c"
NIGHT = "#0c1714"
ROAD = "#4a5d55"
STEEL, PLATE = "#8fa1ac", "#5d6f7b"
ROCK, CUT, WRAP = "rock", "scissors", "paper"
KO = {ROCK: "바위", CUT: "가위", WRAP: "보"}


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
    if s == "01":                                      # the 9 comes up inside cue 1
        return [("rescue", 0, c[3], max(130.6, NINE-(c[1]+54)/60), 138.4), ("rescue", c[3], c[4], 139.9, 143.3)]
    if s == "07":
        return [("pik", 0, c[3], max(470.5, THROW-(c[2]+10)/60), 478.5), ("pik", c[3], c[4], 481.2, 484.6),
                ("pik", c[4], n, 478.7, 481.6)]
    if s == "08":
        return [("pik", 0, c[2], max(473.6, EMPTY-(c[1]+80)/60), 478.5)]
    if s == "11":                                      # the flames reach the bird inside cue 2
        return [("rescue", 0, c[3], max(155.5, LEAF-(c[1]+60)/60), 163.)]
    if s == "12":
        return [("rescue", c[4], n, 135.8, 138.4)]
    if s == "13":
        return [("goblu", 0, c[2], max(3.7, MARK-(c[1]+40)/60), 9.1), ("goblu", c[2], c[4], WEAK-1.8, 39.)]
    if s == "15":
        half = (c[1]+c[2])//2
        return [("rescue", c[1], half, 160.1, 162.4), ("pik", half, c[2], 474.7, 478.4)]
    return []


def at(s, i, k=None):
    """(media, source second, still running) of one span; before and after it the nearest frame stands still."""
    table = spans(s)
    if k is None:
        k = max([0]+[j for j, r in enumerate(table) if r[1] <= i])
    m, a, b, x, end = table[k]
    b = min(b, a+max(1, round((end-x)*60)))
    return m, x+(max(a, min(b-1, i))-a)/60, a <= i < b and end > x


SOUND = {"rescue": "rescue", "pik": "pik", "goblu": "goblu"}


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


def unit(f, x, y, sign, tone, k=1., glory=0.):
    """A round badge with a hand sign: one soldier of the hand game."""
    if glory > 0:
        glow(f, x, y, 130*k, tone, glory)
    f.d.ellipse((x-86*k, y-86*k, x+86*k, y+86*k), fill=DEEP, outline=tone, width=max(3, round(9*k)))
    hand(f, x, y+(4 if sign == ROCK else 16)*k, .68*k, sign)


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


def lanes(f, ys=(280, 510, 740), x0=330, x1=1590):
    for y in ys:
        f.d.rounded_rectangle((x0, y-22, x1, y+22), radius=22, fill="#16241f")


@smooth(-190, -190, 190, 20)
def tank(f, x, y, k=1., face=1, c=STEEL):
    d = f.d
    p = lambda a, b: (x+face*a*k, y+b*k)
    box = lambda a, b, u, v: (min(x+face*a*k, x+face*u*k), y+b*k, max(x+face*a*k, x+face*u*k), y+v*k)
    d.line((*p(30, -128), *p(176, -140)), fill=PLATE, width=max(3, round(17*k)))
    d.rounded_rectangle(box(-64, -160, 62, -98), radius=round(20*k), fill=c)
    d.polygon([p(-140, -58), p(-116, -104), p(108, -104), p(146, -58)], fill=c)
    d.rounded_rectangle(box(-156, -64, 156, 2), radius=round(32*k), fill="#3a4850")
    for q in range(5):
        a, b = p(-112+56*q, -31)
        d.ellipse((a-22*k, b-22*k, a+22*k, b+22*k), fill=PLATE)
        d.ellipse((a-8*k, b-8*k, a+8*k, b+8*k), fill="#2b363c")


@smooth(-200, -200, 200, 60)
def heli(f, x, y, k=1., i=0, face=1, c="#7ea88f"):
    """(x, y) is the middle of the cabin."""
    d = f.d
    p = lambda a, b: (x+face*a*k, y+b*k)
    w = lambda n: max(2, round(n*k))
    d.polygon([p(-30, -26), p(-170, -34), p(-170, -16), p(-30, 22)], fill=c)
    d.polygon([p(-150, -28), p(-184, -74), p(-164, -78), p(-134, -30)], fill=PLATE)
    d.ellipse((x-80*k, y-54*k, x+80*k, y+44*k), fill=c)
    d.pieslice((x-74*k, y-48*k, x+74*k, y+38*k), *((-80, 20) if face > 0 else (160, 260)), fill="#cfe8f2")
    d.line((*p(0, -50), *p(0, -84)), fill=PLATE, width=w(10))
    r = 30+140*abs(cos(i*.9))
    d.line((x-r*k, y-86*k, x+r*k, y-86*k), fill=WHITE, width=w(8))
    for a in (-34, 34):
        d.line((*p(a, 38), *p(a, 58)), fill=PLATE, width=w(6))
    d.line((*p(-72, 58), *p(76, 58)), fill=PLATE, width=w(8))


@smooth(-150, -230, 150, 16)
def flak(f, x, y, k=1., face=1, c="#b7a269"):
    """An anti-air gun looking up."""
    d = f.d
    p = lambda a, b: (x+face*a*k, y+b*k)
    for a in (0, 22):
        d.line((*p(-10+a, -92), *p(84+a, -214)), fill=PLATE, width=max(3, round(13*k)))
    d.polygon([p(-70, -58), p(-46, -124), p(42, -124), p(64, -58)], fill=c)
    d.rectangle((x-104*k, y-62*k, x+104*k, y-36*k), fill="#7f7046")
    for a in (-70, 70):
        d.ellipse((x+(a-34)*k, y-62*k, x+(a+34)*k, y+6*k), fill="#3a4850")
        d.ellipse((x+(a-13)*k, y-41*k, x+(a+13)*k, y-15*k), fill=PLATE)


def bar(f, x, y, w, u, tone):
    f.d.rounded_rectangle((x, y-20, x+w, y+20), radius=20, fill=DEEP)
    f.d.rounded_rectangle((x, y-20, x+max(40, w*u), y+20), radius=20, fill=tone)


def rook(f, x, y, k=1., c=CREAM):
    d = f.d
    d.polygon([(x-30*k, y+38*k), (x-22*k, y-22*k), (x+22*k, y-22*k), (x+30*k, y+38*k)], fill=c)
    d.rectangle((x-34*k, y-40*k, x+34*k, y-20*k), fill=c)
    for a in (-34, -9, 16):
        d.rectangle((x+a*k, y-54*k, x+(a+18)*k, y-36*k), fill=c)
    d.rounded_rectangle((x-42*k, y+34*k, x+42*k, y+52*k), radius=round(6*k), fill=c)


def bishop(f, x, y, k=1., c=CREAM):
    d = f.d
    d.polygon([(x-28*k, y+38*k), (x-13*k, y-6*k), (x+13*k, y-6*k), (x+28*k, y+38*k)], fill=c)
    d.ellipse((x-25*k, y-52*k, x+25*k, y+6*k), fill=c)
    d.ellipse((x-7*k, y-66*k, x+7*k, y-50*k), fill=c)
    d.line((x-2*k, y-20*k, x+16*k, y-42*k), fill="#6b5f47", width=max(2, round(6*k)))
    d.rounded_rectangle((x-40*k, y+34*k, x+40*k, y+52*k), radius=round(6*k), fill=c)


def pawn(f, x, y, k=1., c=R):
    d = f.d
    d.polygon([(x-26*k, y+40*k), (x-9*k, y-6*k), (x+9*k, y-6*k), (x+26*k, y+40*k)], fill=c)
    d.ellipse((x-21*k, y-42*k, x+21*k, y), fill=c)
    d.rounded_rectangle((x-34*k, y+34*k, x+34*k, y+50*k), radius=round(6*k), fill=c)


def flame(f, x, y, k=1., i=0):
    for r, c in ((1., "#ff7a3c"), (.62, Y)):
        h = 1+.12*sin(i/4+r*5)
        f.d.polygon([(x-44*k*r, y), (x-50*k*r, y-46*k*r), (x-18*k*r, y-84*k*r*h), (x-8*k*r, y-60*k*r), (x+14*k*r, y-124*k*r*h),
                     (x+48*k*r, y-50*k*r), (x+44*k*r, y)], fill=c)


# ---- 01 · nine and seventeen -----------------------------------------------------------------------------------

def s01(grab, i, n):
    c, k, v = cue("01", i)
    if k <= 3:
        m, t, run = at("01", i)
        f = Frame("9와 17", tagged(PMDBY, run))
        src = grab(m, t)
        if k <= 2:
            shot(f, src, B2, EGGS)
            if k == 0:
                said(f, N2, 500, "아라리", 76, "#f3a9b8", i, 16)
            for q, (at_, num, word, tone) in enumerate(((NINE, "9", "잎날가르기", G), (SEVENTEEN, "17", "불꽃세례", R))):
                if t >= at_ or (k > q+1):
                    f.text(N2, 270+300*q, word, 52, tone)
                    f.text(N2, 380+326*q, num, 150 if q == 0 else 190, WHITE if q == 0 else Y)
        else:
            shot(f, src, B2)
            for q, s in enumerate(("포켓몬", "불가사의 던전", "구조대 DX")):
                said(f, N2, 440+80*q, s, (56, 56, 68)[q], (WHITE, WHITE, Y)[q], i, c[3]+4+4*q)
        return f.im
    f = Frame("똑같은 병력인데", DRAWN)
    lanes(f)
    ours, theirs = (WRAP, ROCK, CUT), (ROCK, CUT, WRAP)
    z = eased(ramp(i, c[4]+6, 60))
    won = k == 5 or v > .62
    for q, y in enumerate((280, 510, 740)):
        a, b = mix(300, 850, z), mix(1620, 1070, z)
        push = eased(clamp((i-when(c, 4, .62))/40)) if won else 0.
        unit(f, a+90*push, y, ours[q], G, 1., .7*push)
        if push < 1:
            unit(f, b+520*push, y, theirs[q], R, 1.)
    f.text(150, 510, "우리", 54, G)
    f.text(1770, 510, "상대", 54, R)
    if won and k == 4:
        said(f, 1400, 510, "압승", 130, Y, i, when(c, 4, .7))
    if k == 5:
        for q, (word, tone) in enumerate((("누구와 만나는가", G), ("어디에 서는가", BLUE))):
            said(f, 1400, 390+210*q, word, 76, tone, i, when(c, 5, (0., .35)[q])+4)
    return f.im


# ---- 02 · the bar that changes ---------------------------------------------------------------------------------

def s02(grab, i, n):
    c, k, v = cue("02", i)
    f = Frame("전투력은 변한다", DRAWN)
    y = 830
    if k <= 1:
        side = 1 if k == 1 and v > .5 else 0
        f.line(86, y+4, 1834, y+4, GRID, 6)
        u = .55 if k == 0 else mix(.55, .95, eased(ramp(i, c[1]+4, 24))) if side == 0 else mix(.95, .2, eased(ramp(i, when(c, 1, .5), 24)))
        person(f, 560, y, 1.7, "ready", 1, G)
        a, b = joints(560, y, 1.7, "ready")["hand"]
        blade(f, a+30, b-60, .7, .5)
        bar(f, 310, 300, 500, u, G if u > .5 else R)
        f.text(560, 226, "전투력", 60, WHITE)
        if k == 1:
            x = 1390
            if side == 0:
                foe(f, x, y-150, 1.9, PURPLE, i/7)
                said(f, x, 300, "잘 통하는 상대", 60, G, i, c[1]+6)
            else:
                f.d.rounded_rectangle((x-210, y-380, x+210, y+2), radius=70, fill=PLATE)
                for q in (-1, 1):
                    f.d.ellipse((x+q*80-32, y-270, x+q*80+32, y-206), fill=WHITE)
                    f.dot(x+q*80-8, y-236, BG, 14)
                f.d.rectangle((x-70, y-140, x+70, y-118), fill=BG)
                said(f, x, 300, "잘 안 통하는 상대", 60, R, i, when(c, 1, .5)+6)
        else:
            f.text(1390, 560, "?", 260, GRID)
        return f.im
    for q in range(2):
        a = 86+930*q
        u = ramp(i, when(c, 2, (0., .4)[q])+4, 14) if k == 2 else 1.
        def draw():
            f.d.rounded_rectangle((a, 190, a+818, 700), radius=22, fill=NIGHT, outline=(Y, BLUE)[q], width=6)
            f.text(a+409, 250, ("카드 게임", "팀 대전")[q], 60, (Y, BLUE)[q])
            if q == 0:
                for e, s in enumerate((ROCK, CUT, WRAP)):
                    x = a+190+220*e
                    f.d.rounded_rectangle((x-90, 340, x+90, 630), radius=18, fill="#17261f", outline=CREAM, width=6)
                    hand(f, x, 500, .8, s)
            else:
                for e in range(5):
                    person(f, a+130+140*e, 640, 1.05, ("stand", "ready", "point", "stand", "ready")[e], 1, (G, BLUE, Y, PURPLE, R)[e])
        faded(f, u, draw)
    if k == 3:
        said(f, 960, 800, "누구를 내보낼까?", 84, WHITE, i, c[3]+4)
    return f.im


# ---- 03 · three draws ------------------------------------------------------------------------------------------

def s03(grab, i, n):
    c, k, v = cue("03", i)
    f = Frame("똑같이 나가면", DRAWN)
    lanes(f)
    f.text(150, 510, "우리", 54, G)
    f.text(1770, 510, "상대", 54, R)
    for q, (s, y) in enumerate(zip((ROCK, CUT, WRAP), (280, 510, 740))):
        a = 330
        b = 1590
        u = ramp(i, 8+q*round(.28*c[1]), 12)
        w = ramp(i, c[1]+6+q*14, 12)
        z = eased(ramp(i, c[2]-24, 40)) if i > c[2]-24 else 0.
        bump = 14*abs(sin((i-c[2])/9))*(1-ramp(i, c[2]+40, 20)) if i > c[2]+16 else 0
        faded(f, u, lambda: unit(f, mix(a, 850, z)-bump, y, s, G))
        faded(f, w, lambda: unit(f, mix(b, 1070, z)+bump, y, s, R))
        if u >= 1 and z <= 0:
            f.text(a+150, y, KO[s], 56, WHITE, "l")
        if k >= 2:
            said(f, 1360, y, "비김", 72, Y, i, c[2]+22+q*8)
    if k == 3:
        chip(f, 480, 395, "힘이 똑같다", 72, WHITE, "c", ramp(i, c[3]+6, 14), .92, Y)
    return f.im


# ---- 04 · only the places --------------------------------------------------------------------------------------

def s04(grab, i, n):
    c, k, v = cue("04", i)
    f = Frame("자리만 바꾸면", DRAWN)
    ys = (280, 510, 740)
    lanes(f)
    f.text(150, 510, "우리", 54, G)
    f.text(1770, 510, "상대", 54, R)
    move = {ROCK: (0, 1, when(c, 2, 0.)), CUT: (1, 2, when(c, 2, .5)), WRAP: (2, 0, c[1]+4)}
    fight = eased(ramp(i, c[3]-14, 26)) if i > c[3]-14 else 0.
    push = eased(ramp(i, c[3]+14, 40)) if k >= 3 else 0.
    for q, s in enumerate((ROCK, CUT, WRAP)):
        if push < 1:
            unit(f, mix(1590, 1070, fight)+520*push, ys[q], s, R)
    for s, (p, r, start) in move.items():
        z = eased(ramp(i, start, 26))
        x = 330+210*sin(pi*z)
        unit(f, mix(x, 850, fight)+90*push, mix(ys[p], ys[r], z), s, G, 1., .7*push)
    if k == 0:
        said(f, 960, 510, "수는 그대로", 84, WHITE, i, 14)
    if k in (1, 2) and fight <= 0:
        for q, (s, w, at_) in enumerate(((WRAP, ROCK, c[1]+26), (ROCK, CUT, when(c, 2, 0.)+26), (CUT, WRAP, when(c, 2, .5)+26))):
            said(f, 960, ys[q], f"{KO[s]}  >  {KO[w]}", 72, Y, i, at_)
    if k >= 3:
        for q, y in enumerate(ys):
            said(f, 1360, y, "승리", 84, Y, i, c[3]+20+q*10)
    if k == 4:
        chip(f, 470, 625, "만나는 상대를 바꿨다", 58, WHITE, "c", ramp(i, c[4]+30, 14), .94, G)
    return f.im


# ---- 05 · something of its own ---------------------------------------------------------------------------------

def s05(grab, i, n):
    c, k, v = cue("05", i)
    f = Frame("저마다 다른 쓸모", DRAWN)
    trio = ((ROCK, "값이 싸다"), (WRAP, "한 번에 둘"), (CUT, "뛰어넘는다"))
    if k in (0, 4):
        for q, (s, word) in enumerate(trio):
            x = 400+560*q
            unit(f, x, 440, s, (Y, BLUE, G)[q], 1.8, .5 if k == 4 else 0)
            if k == 4:
                said(f, x, 690, word, 68, (Y, BLUE, G)[q], i, c[4]+4+q*8)
            else:
                f.text(x, 690, "+ ?", 72, M)
        return f.im
    s, word = trio[k-1]
    tone = (Y, BLUE, G)[k-1]
    f.text(290, 250, KO[s], 80, tone)
    said(f, 290, 350, word, 60, WHITE, i, c[k]+8)
    unit(f, 290, 580, s, tone, 1.7)
    if k == 1:
        cheap = i >= when(c, 1, .3)
        for q in range(2):
            x = 640+110*q
            if q == 0 or not cheap:
                coin(f, x, 300, 46)
        count = 3 if not cheap else 3+min(3, (i-when(c, 1, .3))//10)
        for q in range(count):
            unit(f, 720+330*(q % 3), 500+230*(q//3), ROCK, tone, 1.1)
        f.text(1060, 300, "같은 돈으로" if cheap else "값 둘", 60, WHITE, "l")
        if cheap:
            said(f, 1480, 300, "두 배", 72, Y, i, when(c, 1, .5))
    elif k == 2:
        z = eased(ramp(i, when(c, 2, .2), 26))
        for q in range(2):
            unit(f, 1220+230*q, 520, ROCK, R, 1.1)
        x = mix(760, 1335, z)
        if z < 1:
            unit(f, x, 520, WRAP, tone, 1.3)
        else:
            f.d.rounded_rectangle((1080, 350, 1590, 690), radius=60, fill="#1c3442", outline=BLUE, width=9)
            hand(f, 1335, 535, 1.45, WRAP)
            said(f, 1335, 780, "바위 둘을 한꺼번에", 60, WHITE, i, when(c, 2, .5))
    else:
        gone = eased(ramp(i, when(c, 3, .15)+44, 26))
        for q, s2 in enumerate((ROCK, WRAP)):
            unit(f, 1160+400*q+170*q*gone, 620, s2, R, 1.2)
            f.text(1160+400*q+170*q*gone, 780, ("앞줄", "뒷줄")[q], 50, M)
        z = eased(ramp(i, when(c, 3, .15), 44))
        pts = [(mix(700, 1500, q/20), 600-1160*(q/20)*(1-q/20)) for q in range(21)]
        traced(f, pts, z, G, 9, False)
        unit(f, mix(700, 1500, z), 600-1160*z*(1-z), CUT, tone, 1.1)
        if 0 < gone < 1:
            burst(f, 1610, 600, 1.2*(1-gone)+.1, Y, i/20)
    return f.im


# ---- 06 · the ring ---------------------------------------------------------------------------------------------

RING = ((620, 320, "보병"), (1300, 320, "전차"), (1300, 700, "헬리콥터"), (620, 700, "대공포"))


def s06(grab, i, n):
    c, k, v = cue("06", i)
    f = Frame("돌고 도는 상성", DRAWN)
    marks = (4, c[1]+4, when(c, 1, .5), c[2]+6)        # tank > infantry, heli > tank, flak > heli, infantry > flak
    arrows = (((1120, 290), (800, 290), marks[0]), ((1300, 590), (1300, 440), marks[1]),
              ((800, 700), (1110, 700), marks[2]), ((620, 440), (620, 580), marks[3]))
    def show(q):
        x, y, word = RING[q]
        if q == 0:
            trooper(f, x, y+100, .84, "ready", 1, G)
        elif q == 1:
            tank(f, x, y+80, .92, -1)
        elif q == 2:
            heli(f, x, y, .92, i, -1)
        else:
            flak(f, x, y+96, .86, 1)
        f.text(x+(-230 if q in (0, 3) else 250 if q == 1 else 330), y+20, word, 56, WHITE)
    seen = (0, 0, c[1], when(c, 1, .5))
    for q in range(4):
        faded(f, ramp(i, seen[q], 10) if seen[q] else 1., lambda q=q: show(q))
    for q, (a, b, start) in enumerate(arrows):
        z = ramp(i, start+8, 26)
        lit = (q == 0 and k == 0) or (q == 1 and k == 1 and i < marks[2]) or (q == 2 and k == 1 and i >= marks[2]) or (q == 3 and k == 2) or k >= 3
        traced(f, [a, b], z, Y if lit else FAINT, 14 if lit else 10, True)
    if k == 0:
        said(f, 960, 236, "이긴다", 46, Y, i, 30)
    if k >= 3:
        said(f, 960, 490, "상성", 100, Y, i, c[3]+8)
        said(f, 960, 580, "Counter", 50, M, i, c[3]+14)
    if k == 4:
        said(f, 960, 846, "가장 센 부대는 없다", 54, WHITE, i, c[4]+6)
    return f.im


# ---- 07 · the ones that do not burn ----------------------------------------------------------------------------

def s07(grab, i, n):
    c, k, v = cue("07", i)
    m, t, run = at("07", i)
    f = Frame("불에 타지 않는 대원", tagged(PIKBY, run))
    shot(f, grab(m, t), B2)
    if k == 0:
        said(f, N2, 510, "피크민 4", 84, WHITE, i, 6)
    elif k == 1:
        a, b = on((835, 385), B2)
        flame(f, N2, 500, 1.7, i)
        said(f, N2, 590, "불을 뿜는 적", 60, R, i, c[1]+4)
    elif k == 2:
        said(f, N2, 440, "빨강피크민", 56, R, i, c[2]+4)
        said(f, N2, 560, "20", 170, WHITE, i, c[2]+8)
    elif k == 3:
        flame(f, N2+92, 470, .9, i)
        dog(f, N2+20, 560, .95, sin(i/3), -1, Y)
        said(f, N2, 660, "꼬리가 탄다", 58, R, i, c[3]+8)
    else:
        flame(f, N2, 450, 1.5, i)
        cross(f, N2, 380, 84*ramp(i, c[4]+20, 14)+.01, WHITE, 16)
        said(f, N2, 540, "빨강피크민", 56, R, i, c[4]+4)
        said(f, N2, 620, "타지 않는다", 60, WHITE, i, c[4]+16)
        if k == 5:
            said(f, N2, 740, "꼭 맞는 상대", 56, Y, i, c[5]+4)
    return f.im


# ---- 08 · nobody left ------------------------------------------------------------------------------------------

def s08(grab, i, n):
    c, k, v = cue("08", i)
    if k <= 1:
        m, t, run = at("08", i)
        f = Frame("모두 보내고 나면", tagged(PIKBY, run))
        src = grab(m, t)
        shot(f, src, B2)
        frame_box(f, area(COUNT, B2, grow=2), Y, 6, 8)
        pic(f, src, N2-200, 330, 400, 212, COUNT)
        frame_box(f, (N2-200, 330, N2+200, 542), Y, 6, 10)
        f.text(N2, 270, "곁에 있는 수", 54, WHITE)
        if t >= EMPTY-.05:
            f.text(N2, 660, "아무도 없다", 62, R)
        return f.im
    f = Frame("모두 보내고 나면", DRAWN)
    ys = (280, 510, 740)
    lanes(f, ys, 420, 1640)
    split = eased(ramp(i, c[3]+6, 40)) if k == 3 else 0.
    person(f, 250, 640, 1.5, "point" if k == 3 else "stand", 1, BLUE)
    for q in range(20):
        row = 1 if q < 8 else 0 if q < 14 else 2
        idx = q if q < 8 else q-8 if q < 14 else q-14
        a = (1000+56*(q % 10), 488+46*(q//10))
        b = (1000+62*idx, ys[row])
        f.dot(mix(a[0], b[0], split), mix(a[1], b[1], split), R, 21)
    come = eased(ramp(i, c[2]+10, 70))
    for q, y in enumerate(ys):
        if q == 1:
            foe(f, 1700, y, .95, PURPLE, i/7)
        else:
            foe(f, mix(1760, 1000 if k == 2 else 1560, come) if k == 2 else mix(1000, 1660, split), y, .95, PURPLE, i/7)
    if k == 2:
        for y in (280, 740):
            said(f, 700, y, "빈 길", 70, R, i, when(c, 2, .5))
    else:
        said(f, 700, 510, "나눈다", 84, G, i, c[3]+20)
    return f.im


# ---- 09 · a little luck ----------------------------------------------------------------------------------------

def s09(grab, i, n):
    c, k, v = cue("09", i)
    f = Frame("운을 섞을까", DRAWN)
    y = 830
    if k <= 2:
        f.line(86, y+4, 1834, y+4, GRID, 6)
        flak(f, 420, y, 1.3)
        base = c[k] if k else 0
        turn = (i-base)//84
        z = ((i-base) % 84)/84
        dodge = k == 1 or k == 0 and turn % 2 == 1 or k == 2
        hx, hy = mix(1500, 1180, z), 400
        if dodge and z > .3:
            hy -= 130*sin(pi*clamp((z-.3)/.6))
        hit = not dodge and z > .55
        if hit:
            hy += 260*(z-.55)
        heli(f, hx, hy, 1.35, i, -1)
        s = clamp((z-.2)/.35)
        if 0 < s < 1:
            a, b = mix(545, 1330, s), mix(550, 400, s)
            f.line(a-40, b+8, a, b, Y, 12)
        elif dodge and .55 <= z < .75:
            f.line(1330+900*(z-.55), 390-170*(z-.55), 1375+900*(z-.55), 382-170*(z-.55), Y, 12)
        if hit and z < .75:
            burst(f, hx, hy, 1.4, R, i/16)
        if k == 0:
            if dodge and z > .4:
                f.text(1180, 640, "피했다!", 84, Y)
            elif hit:
                f.text(1180, 760, "명중", 84, G)
        elif k == 1:
            said(f, 1240, 680, "끝까지 두근두근", 76, Y, i, c[1]+6)
        else:
            person(f, 780, y, 1.4, "fall" if v > .4 else "stand", 1, G)
            said(f, 1300, 640, "잘 골랐는데…", 72, WHITE, i, c[2]+6)
            said(f, 1300, 740, "졌다", 84, R, i, when(c, 2, .45))
        return f.im
    if k == 3:
        for q, (word, tone) in enumerate((("상성", Y), ("자리", BLUE), ("나누기", G), ("값", PURPLE))):
            x = 330+420*q
            faded(f, ramp(i, c[3]+4+q*10, 10), lambda: (panel(f, (x-180, 340, x+180, 560), DEEP, tone, 6, 24), f.text(x, 450, word, 76, WHITE)))
        said(f, 960, 710, "운이 없어도 충분하다", 72, WHITE, i, when(c, 3, .4))
        return f.im
    f.text(960, 250, "운", 90, Y)
    f.d.rounded_rectangle((820, 330, 1100, 800), radius=36, fill=DEEP, outline=CREAM, width=8)
    h = 390*mix(0., .2, eased(ramp(i, c[4]+6, 40)))
    f.d.rounded_rectangle((834, 786-h, 1086, 788), radius=24, fill=Y)
    said(f, 1360, 700, "조금만", 90, Y, i, c[4]+20)
    return f.im


# ---- 10 · squares ----------------------------------------------------------------------------------------------

def s10(grab, i, n):
    c, k, v = cue("10", i)
    f = Frame("닿는 칸이 힘이다", DRAWN)
    q, x0, y0 = 88, 150, 164
    X = lambda a: x0+q*a+q/2
    Z = lambda b: y0+q*b+q/2
    for a in range(8):
        for b in range(8):
            f.d.rectangle((x0+q*a, y0+q*b, x0+q*a+q-1, y0+q*b+q-1), fill="#22352e" if (a+b) % 2 else "#33493f")
    rx, ry = 0, 7
    if k == 4:
        rx = mix(0, 4, eased(ramp(i, c[4]+4, 36)))
    bx, by = 2, 5
    lit = lambda a, b, tone, u: f.d.rectangle((x0+q*a+7, y0+q*b+7, x0+q*a+q-8, y0+q*b+q-8), fill=tint("#22352e", tone, .62*u)) if u > 0 else None
    foes = ((4, 1), (6, 1)) if k >= 2 else ()
    rook_on = k in (0, 2, 3, 4)
    bishop_on = k in (1, 2, 3)
    if rook_on:
        s = 0 if k == 0 else c[k]-60
        a0 = round(rx)
        still = k != 4 or rx >= 4
        if still:
            for e in range(1, 8):
                if ry-e >= (1 if a0 == 4 and k == 4 else 0):
                    lit(a0, ry-e, G, ramp(i, (c[4]+44 if k == 4 else s)+16+5*e, 8))
                for w in (a0+e, a0-e):
                    if 0 <= w < 8:
                        lit(w, ry, G, ramp(i, (c[4]+44 if k == 4 else s)+16+5*e, 8))
    if bishop_on:
        s = c[1] if k == 1 else c[k]-60
        for e in range(1, 8):
            for g, h in ((1, -1), (1, 1), (-1, -1), (-1, 1)):
                a, b = bx+g*e, by+h*e
                if 0 <= a < 8 and 0 <= b < 8:
                    lit(a, b, BLUE, ramp(i, s+8+5*e, 8))
    for a, b in foes:
        pawn(f, X(a), Z(b), .74)
    rook(f, X(rx), Z(ry), .74)
    bishop(f, X(bx), Z(by), .74)
    xx = 1400
    if k == 0:
        rook(f, xx, 380, 2.4, G)
        said(f, xx, 600, "룩", 90, WHITE, i, 6)
        said(f, xx, 700, "가로와 세로", 64, G, i, 30)
    elif k == 1:
        bishop(f, xx, 380, 2.4, BLUE)
        said(f, xx, 600, "비숍", 90, WHITE, i, c[1]+4)
        said(f, xx, 700, "대각선", 64, BLUE, i, c[1]+20)
    elif k == 2:
        pawn(f, xx, 400, 2.4)
        cross(f, xx, 400, 120*ramp(i, when(c, 2, .4), 14)+.01, WHITE, 18)
        said(f, xx, 640, "닿으면 잡는다", 72, WHITE, i, c[2]+6)
    elif k == 3:
        said(f, xx, 380, "힘은 같다", 72, M, i, c[3]+6)
        said(f, xx, 510, "닿는 칸이 다르다", 76, Y, i, when(c, 3, .4))
    else:
        said(f, xx, 420, "좋은 자리", 96, Y, i, c[4]+30)
        said(f, xx, 540, "먼저 차지하기", 64, WHITE, i, c[4]+40)
    return f.im


# ---- 11 · from the back row ------------------------------------------------------------------------------------

def s11(grab, i, n):
    c, k, v = cue("11", i)
    if k <= 2:
        m, t, run = at("11", i)
        f = Frame("뒷줄에서 쏘기", tagged(PMDBY, run))
        shot(f, grab(m, t), B2, LANE)
        if k == 0:
            said(f, N2, 500, "좁은 길", 80, WHITE, i, 6)
        else:
            f.text(N2, 300, "앞줄", 48, M)
            f.text(N2, 372, "치코리타", 64, G)
            if t >= LEAF:
                f.text(N2, 450, "10", 80, WHITE)
            if k == 2:
                f.text(N2, 590, "뒷줄", 48, M)
                f.text(N2, 662, "아차모", 64, "#ffab5e")
                if t >= EMBER:
                    f.text(N2, 740, "13", 80, WHITE)
        return f.im
    f = Frame("뒷줄에서 쏘기", DRAWN)
    for r in range(2):
        y = 480+350*r
        lit = k == 4 and r == 1 or k == 3 and r == 0
        if r == 1 and k == 3:
            continue
        tone = (R, G)[r]
        f.d.rounded_rectangle((86, y-290, 1834, y+34), radius=20, fill=NIGHT, outline=tone if lit else GRID, width=6 if lit else 4)
        f.d.rectangle((420, y+2, 1500, y+12), fill=ROAD)
        z = (i % 60)/60
        foe(f, 640, y-72, 1.05, PURPLE, i/7)
        person(f, 930, y, .92, "strike" if z < .35 else "ready", -1, G)
        a, b = joints(930, y, .92, "strike" if z < .35 else "ready", -1)["hand"]
        blade(f, a-22, b-22 if z >= .35 else b, .42, -1.45 if z < .35 else -.4)
        if z < .3:
            burst(f, 735, y-120, .6, Y, i/18)
        if r == 0:
            person(f, 1230, y, .92, "think", -1, M)
            f.text(1230, y-256, "…", 60, M)
            f.text(260, y-130, "기다린다", 56, R)
        else:
            person(f, 1230, y, .92, "point", -1, BLUE)
            a, b = joints(1230, y, .92, "point", -1)["hand"]
            f.d.arc((a-26, b-54, a+26, b+54), 90, 270, fill="#c08b56", width=8)
            s = clamp((z-.1)/.5)
            if 0 < s < 1:
                px, py = mix(a, 690, s), mix(b, y-110, s)-130*sin(pi*s)
                f.line(px+54, py, px, py, CREAM, 6)
                f.dot(px-4, py, Y, 9)
            f.text(260, y-130, "둘 다 싸운다", 56, G)
    if k == 4:
        said(f, 1640, 700, "멀리 닿는다", 50, BLUE, i, c[4]+6)
    return f.im


# ---- 12 · let the computer count -------------------------------------------------------------------------------

def s12(grab, i, n):
    c, k, v = cue("12", i)
    if k == 4:
        m, t, run = at("12", i)
        f = Frame("까닭이 보이게", tagged(PMDBY, run))
        shot(f, grab(m, t), B2, (420, 260, 1860, 1070))
        said(f, N2, 440, "“효과가", 60, WHITE, i, c[4]+4)
        said(f, N2, 530, "굉장했다!”", 72, Y, i, c[4]+8)
        said(f, N2, 660, "까닭 한 줄", 54, G, i, when(c, 4, .5))
        return f.im
    f = Frame("계산은 컴퓨터에게", DRAWN)
    items = (("값", PURPLE), ("상성", Y), ("거리", BLUE), ("운", R))
    into = eased(ramp(i, c[1]+4, 40)) if k >= 1 else 0.
    if into > 0:
        x0, y0, x1, y1 = 700, 300, 1220, 640
        f.d.polygon([(920, 640), (1000, 640), (1030, 700), (890, 700)], fill="#4c5f58")
        f.d.rounded_rectangle((840, 694, 1080, 712), radius=8, fill="#4c5f58")
        panel(f, (x0, y0, x1, y1), NIGHT, G if k == 1 else GRID, 8, 18)
        if k == 1:
            for q in range(5):
                w = 120+90*((q*3+i//10) % 4)
                f.d.rounded_rectangle((740, 344+54*q, 740+w, 366+54*q), radius=10, fill=tint(DEEP, G, .7))
        elif k >= 2:
            f.text(960, 470, "승리" if k == 3 else "?", 110, Y if k == 3 else M)
    for q, (word, tone) in enumerate(items):
        x, y = mix(330+420*q, 230, into), mix(480, 270+150*q, into)
        k2 = mix(1., .62, into)
        faded(f, ramp(i, 6+q*round(.2*c[1]), 12), lambda: (panel(f, (x-180*k2, y-105*k2, x+180*k2, y+105*k2), DEEP, tone, 6, 22),
                                                            f.text(x, y, word, round(80*k2), WHITE)))
        if k == 1:
            f.arrow(360, y, 660, mix(y, 470, .6), tone, 6)
    if k == 0:
        said(f, 960, 740, "따질수록 깊어진다", 72, WHITE, i, when(c, 0, .5))
    if k >= 2:
        person(f, 1560, 830, 1.6, "think" if k == 2 else "point" if v < .5 else "cheer", -1, G)
        if k == 2:
            said(f, 1560, 300, "고르는 사람", 60, G, i, c[2]+6)
        else:
            said(f, 960, 780, "왜 이겼을까?", 64, WHITE, i, c[3]+4)
            said(f, 1560, 300, "보인다!", 72, Y, i, when(c, 3, .5))
    return f.im


# ---- 13 · it all comes together --------------------------------------------------------------------------------

def s13(grab, i, n):
    c, k, v = cue("13", i)
    if k <= 3:
        m, t, run = at("13", i)
        f = Frame("맞물리는 순간", tagged(CLAIRBY, run))
        shot(f, grab(m, t), B2, WIDE33)
        if k == 0:
            for q, s in enumerate(("클레르", "옵스퀴르", "33 원정대")):
                said(f, N2, 430+84*q, s, 60 if q < 2 else 68, WHITE if q < 2 else Y, i, 6+4*q)
        else:
            f.text(N2, 250, "첫 번째", 46, M)
            f.text(N2, 330, "표식", 80, R)
            cross(f, N2, 430, 40, R, 12) if t >= MARK or k > 1 else None
            if k >= 2:
                f.arrow(N2, 490, N2, 550, M, 9)
                f.text(N2, 610, "두 번째", 46, M)
                f.text(N2, 690, "불", 80, "#ff9a5c")
                if t >= WEAK:
                    f.text(N2, 790, "약점!", 72, Y)
        return f.im
    f = Frame("맞물리는 순간", DRAWN)
    z = eased(ramp(i, c[4]+4, 34))
    turn = max(0, i-c[4]-38)/26
    for s, x, tone, word in ((-1, mix(560, 762, z), R, "표식"), (1, mix(1360, 1158, z), "#ff9a5c", "불")):
        r = 170
        for q in range(12):
            t = 2*pi*q/12+s*-turn+(pi/12 if s > 0 else 0)
            f.d.polygon([(x+(r+a)*cos(t+b), 500+(r+a)*sin(t+b)) for a, b in ((-8, -.15), (44, -.08), (44, .08), (-8, .15))], fill=tone)
        f.d.ellipse((x-r, 500-r, x+r, 500+r), fill=tone)
        f.d.ellipse((x-112, 388, x+112, 612), fill=BG)
        f.text(x, 500, word, 76, WHITE)
    said(f, 960, 800, "생각한 대로!", 92, Y, i, c[4]+40)
    return f.im


# ---- 14 · draw the arrows --------------------------------------------------------------------------------------

def s14(grab, i, n):
    c, k, v = cue("14", i)
    f = Frame("화살표 그려 보기", DRAWN)
    f.d.rounded_rectangle((150, 180, 1150, 860), radius=16, fill="#efe8d4")
    ink, blue = "#33413b", "#2f6f8f"
    P = ((650, 300), (330, 690), (970, 690))
    names = ("궁수", "창병", "기사")
    for q, (x, y) in enumerate(P):
        u = ramp(i, 8+q*22, 12)
        bad = q == 2 and k in (2, 3)
        def draw():
            f.d.ellipse((x-104, y-74, x+104, y+74), fill="#ffd9d0" if bad else "#fffaf0", outline="#d0563f" if bad else ink, width=8)
            f.text(x, y, names[q], 62, ink)
        faded(f, u, draw)
    # the knight beats both others; only the spearman loses to the archer
    for q, (a, b) in enumerate((((560, 372), (402, 594)), ((900, 604), (742, 372)), ((850, 700), (452, 700)))):
        z = ramp(i, c[1]+6+q*24, 22) if k >= 1 else 0.
        traced(f, [a, b], z, ink, 11, True)
    if k == 4:
        z = eased(ramp(i, when(c, 4, .25), 28))
        traced(f, bow((410, 768), (890, 768), -64), z, "#d0563f", 14, True)
    xx = 1500
    person(f, xx, 850, 1.55, ("ready", "point", "think", "think", "cheer")[k] if v < .9 or k != 4 else "cheer", -1, G)
    word = ("부대를 적는다", "이기는 쪽 → 지는 쪽", "들어온 화살표 0", "모두 기사만", "약한 상대 하나")[k]
    said(f, xx, 300, word, 60, (WHITE, WHITE, R, R, Y)[k], i, c[k]+6)
    return f.im


# ---- 15 · look, change, and it works ---------------------------------------------------------------------------

def s15(grab, i, n):
    c, k, v = cue("15", i)
    if k == 1:
        m, t, run = at("15", i)
        first = m == "rescue"
        f = Frame("힘을 바꾼 두 가지", tagged(PMDBY if first else PIKBY, run))
        shot(f, grab(m, t), B2, LANE if first else (0, 0, 1920, 1080))
        half = (c[1]+c[2])//2
        said(f, N2, 470, "어디에" if first else "누구와", 72, BLUE if first else G, i, (c[1] if first else half)+4)
        said(f, N2, 560, "서는가" if first else "만나는가", 72, BLUE if first else G, i, (c[1] if first else half)+4)
        return f.im
    f = Frame("똑같은 병력인데" if k == 0 else "보고, 바꾸고, 통한다", DRAWN)
    ys = (280, 510, 740)
    lanes(f)
    f.text(150, 510, "우리", 54, G)
    f.text(1770, 510, "상대", 54, R)
    order = {ROCK: (0, 1), CUT: (1, 2), WRAP: (2, 0)}
    z = 0. if k == 0 else eased(ramp(i, when(c, 2, .3), 26)) if k == 2 else 1.
    push = 0. if k < 2 else eased(ramp(i, when(c, 2, .72), 34)) if k == 2 else 1.
    for q, s in enumerate((ROCK, CUT, WRAP)):
        if push < 1:
            unit(f, 1070+520*push, ys[q], s, R)
    for s, (p, r) in order.items():
        unit(f, 850+90*push-190*sin(pi*z), mix(ys[p], ys[r], z), s, G, 1., .7*push)
    if k == 0:
        said(f, 1400, 510, "왜?", 130, Y, i, 20)
    elif k == 2:
        for q, (word, u) in enumerate((("본다", 0.), ("바꾼다", .3), ("통한다", .7))):
            said(f, 480, ys[q], word, 76, (WHITE, BLUE, Y)[q], i, when(c, 2, u)+4)
    else:
        said(f, 1420, 460, "전략 게임의", 72, WHITE, i, c[3]+4)
        said(f, 1420, 570, "재미", 120, Y, i, c[3]+12)
    return f.im


SCENES = {f"{q:02}": globals()[f"s{q:02}"] for q in range(1, 16)}


def render(scene, progress, grab):
    n = length(scene)
    return SCENES[scene](grab, min(n-1, max(0, round(progress*n))), n)
