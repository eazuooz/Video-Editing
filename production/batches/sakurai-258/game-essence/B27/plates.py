"""GE27 · Two goals, three thousand points apart: rewards and losses follow how good the action was.

Every recording plays at its own speed; where the picture stands still the heading says so. The two doors, the three ways
back, the reward bars, the lizard and the list are our own drawings with rules we made up.
"""
import json
from math import atan2, cos, pi, sin
from pathlib import Path

from PIL import Image

from kit import (BG, BLUE, CREAM, DEEP, G, GRID, HAIR, M, POSES, PURPLE, R, SKIN, WHITE, Y, Frame, between, blade, bow,
                 bricks, burst, chip, clamp, coin, cross, dashed, eased, frame_box, gait, glow, hammer, heart, joints,
                 key, mix, ore, panel, person, pic, potion, puff, ramp, ring, shield, signboard, smooth, tick, tint, traced)

PAIRS = json.loads(Path(__file__).with_name("subtitle-pairs.json").read_text("utf-8"))["scenes"]


def drafted(cues):
    """Length and cue starts guessed from the number of letters. Only used until a recording sets the clock."""
    w = [len(q["ko"].replace(" ", "").replace("\n", ""))*.1538+.3 for q in cues]
    total = sum(w)+.4
    return total, tuple(sum(w[:k])/total for k in range(len(w)))


# ---- measured in the recordings ----------------------------------------------------------------------
SHOT = (312, 156, 1608, 885)                            # a whole recording as the main picture
B2, N2 = (86, 156, 1382, 885), 1608                     # the same size at the left, and the middle of the notes beside it
LEFT, RIGHT = (250, 156, 890, 756), (1030, 156, 1670, 756)
OLD = (384, 0, 1536, 1080)                              # the game picture inside the recording, without its black sides
POLE, APART = 133.86, 194.28-133.86                     # the first Mario grabs the pole, and how much later the second does
TOPS = ((700, 120, 1180, 570), (720, 120, 1200, 570))   # the top of both poles, the same height in both pictures
GRAB = (235, 280)                                       # how high the two hands are, in the recording
BIG = (86, 156, 864, 885)                               # the old picture alone, at the left
CLOSE = (640, 410, 1280, 1010)
STOMP, KICK = 93.12, 93.24                              # 100 comes up, then 500 twice
SMALL, SWING, FAR = 31.05, 28.85, 30.2                  # smash: the first small hit, the big one, the landing
COUNT = (690, 880, 1070, 1050)                          # the second fighter's number
HUNT = (480, 270, 1920, 1080)                           # the hunt without the names at the upper left
HORNS, UPWARD, TWO = 12.08, 12.95, 16.3                 # one long horn left, the blow, both short
NEWS = (1468, 460, 1762, 524)                           # the news that a part broke
TAIL = 32.75                                            # the tail hits
LIFE = (170, 76, 700, 124)                              # the health bar without the name above it
POT = (1530, 880, 1740, 1030)                           # the potions left

REFERENCE_SECONDS = {s["id"]: drafted(s["cues"])[0] for s in PAIRS}
CUE_FRAMES = {}
DRAFT = {s["id"]: drafted(s["cues"])[1] for s in PAIRS}

NESBY = "슈퍼 마리오브라더스   ·   Gameplay Project   ·   Nintendo"
SMASHBY = "스매시 얼티밋   ·   LongplayArchive   ·   Nintendo"
HUNTBY = "몬스터 헌터 월드   ·   MidTier Gamer   ·   CAPCOM"
DRAWN = "우리가 그린 그림"
FAINT = "#7f958c"
NIGHT = "#0c1714"
ROAD = "#4a5d55"
STEEL, PLATE = "#8fa1ac", "#5d6f7b"
HIDE, DARK, BONE = "#6f8f7e", "#4f6c5e", "#d9cfb0"
WOOD = "#8a6243"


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
    if s == "01":                                      # the left picture; the right one runs beside it
        return [lead("nes", c[1]+20, 130.6, POLE, c[3], 136.4)]
    if s == "03":                                      # once to the stomp, then again through the kick
        return [lead("nes", c[1]+66, 90.6, STOMP, c[2], 93.17), lead("nes", c[3]-4, 92.3, KICK, n, 93.95)]
    if s == "04":
        return [lead("smash", c[1]+16, 30.3, SMALL, c[2], 32.2),
                ("smash", c[2], n, max(26.3, SWING-(c[3]-30-c[2])/60), FAR)]
    if s == "06":
        return [("hunt", 0, c[2], 10.6, HORNS), lead("hunt", c[3]-2, HORNS, UPWARD, c[4], 14.6), ("hunt", c[4], n, 15.7, TWO+.03)]
    if s == "08":
        return [lead("hunt", c[1]+66, 31., TAIL, c[3], 34.5), ("hunt", c[3], n, 34.55, 36.3)]
    if s == "14":
        return [lead("nes", c[1]-40, 132.6, POLE, c[2], 136.4), lead("hunt", c[2]+50, 12.1, UPWARD, c[3], 14.4),
                ("hunt", c[3], c[4], 32.1, 34.5)]
    return []


def at(s, i, k=None):
    """(media, source second, still running) of one span; before and after it the nearest frame stands still."""
    table = spans(s)
    if k is None:
        k = max([0]+[j for j, r in enumerate(table) if r[1] <= i])
    m, a, b, x, end = table[k]
    b = min(b, a+max(1, round((end-x)*60)))
    return m, x+(max(a, min(b-1, i))-a)/60, a <= i < b and end > x


SOUND = {"nes": "nes", "smash": "smash"}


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


def bar(f, x, y, w, u, tone, h=20):
    f.d.rounded_rectangle((x, y-h, x+w, y+h), radius=h, fill=DEEP)
    if u > 0:
        f.d.rounded_rectangle((x, y-h, x+max(2*h, w*u), y+h), radius=h, fill=tone)


def poles(f, src, src2, i, start, zoom=False):
    """Two goals side by side."""
    for q, (im, box) in enumerate(((src, LEFT), (src2, RIGHT))):
        shot(f, im, box, TOPS[q] if zoom else OLD)
        if zoom:
            u = ramp(i, start+10*q, 14)
            y = on((0, GRAB[q]), box, TOPS[q])[1]
            if u > 0:
                f.line(box[0]+6, y, mix(box[0]+6, box[2]-6, u), y, (G, R)[q], 8)


@smooth(-420, -330, 430, 30)
def beast(f, x, y, k=1., tail=1., horn=1., hurt=0.):
    """A horned beast facing left. tail and horn go from 1 (whole) to 0 (short)."""
    d = f.d
    p = lambda a, b: (x+a*k, y+b*k)
    e = lambda a, b, u, v, c: d.ellipse((*p(a, b), *p(u, v)), fill=c)
    w = lambda n: max(2, round(n*k))
    pts = [(150+q*(130+110*tail)/10, -120-10*sin(q*.5)-q*3) for q in range(11)]
    for q, (a, b) in enumerate(pts):
        r = 62-q*4.2
        e(a-r, b-r, a+r, b+r, DARK)
    if tail > .6:
        a, b = pts[-1]
        d.polygon([p(a-4, b-44), p(a+66, b-26), p(a+66, b+34), p(a-4, b+36)], fill=BONE)
    for a in (-110, 70):
        d.rounded_rectangle((*p(a, -90), *p(a+66, 4)), radius=w(20), fill=DARK)
    e(-190, -240, 190, -30, HIDE)
    for a in (-90, -20, 50, 116):
        d.polygon([p(a-26, -216), p(a+4, -286), p(a+30, -212)], fill=DARK)
    e(-330, -232, -150, -84, HIDE)
    d.polygon([p(-330, -150), p(-352, -96), p(-240, -92)], fill=HIDE)
    for s in (0, 1):
        a = -276+74*s
        l = mix(.3, 1., horn) if s == 0 else 1.
        d.polygon([p(a-20, -212), p(a+20, -216), p(a-30*l, -216-104*l)] if l > .5 else
                  [p(a-20, -212), p(a+20, -216), p(a+8, -246), p(a-18, -244)], fill=BONE)
    e(-296, -186, -262, -152, WHITE)
    e(-292, -178, -274, -160, BG)
    if hurt > 0:
        d.line([p(-300, -120), p(-280, -108), p(-262, -120), p(-244, -108)], fill=BG, width=w(7), joint="curve")
    else:
        d.line([p(-322, -114), p(-250, -108)], fill=BG, width=w(7))


@smooth(-230, -130, 230, 24)
def lizard(f, x, y, k=1., step=0., face=-1, shell=False):
    """A lizard carrying a jewel."""
    d = f.d
    p = lambda a, b: (x-face*a*k, y+b*k)
    def e(a, b, u, v, c):
        (m, n), (o, q) = p(a, b), p(u, v)
        d.ellipse((min(m, o), n, max(m, o), q), fill=c)
    for q in range(12):
        r = 30-q*2.2
        a, b = 70+q*12, -44-14*sin(q*.42+step)
        e(a-r, b-r, a+r, b+r, "#4f9c74")
    for a, s in ((-54, 1), (50, -1)):
        m = 20*s*sin(step)
        d.line((*p(a, -34), *p(a+m, 0)), fill="#3d7d5c", width=max(3, round(18*k)))
    e(-92, -86, 92, -16, "#4f9c74")
    if shell:
        e(-84, -112, 84, -30, STEEL)
        for a in (-44, 0, 44):
            d.line((*p(a, -106+abs(a)*.2), *p(a, -36)), fill=PLATE, width=max(2, round(7*k)))
    e(-160, -98, -72, -30, "#5fb487")
    e(-138, -86, -118, -66, WHITE)
    e(-135, -82, -123, -70, BG)
    g = [p(-196, -58), p(-176, -80), p(-152, -58), p(-176, -30)]
    d.polygon(g, fill="#ff6f8d")
    d.line([g[0], g[1], g[2]], fill=WHITE, width=max(2, round(4*k)))


def jewel(f, x, y, k=1., c="#ff6f8d"):
    f.d.polygon([(x-34*k, y-8*k), (x-18*k, y-32*k), (x+18*k, y-32*k), (x+34*k, y-8*k), (x, y+34*k)], fill=c)
    f.d.line([(x-34*k, y-8*k), (x+34*k, y-8*k)], fill=WHITE, width=max(2, round(4*k)))


@smooth(-120, -330, 120, 16)
def door(f, x, y, k=1., opened=0., c=WOOD, inside=NIGHT):
    d = f.d
    d.rounded_rectangle((x-104*k, y-316*k, x+104*k, y+4*k), radius=round(26*k), fill="#5f6f69")
    d.rounded_rectangle((x-84*k, y-296*k, x+84*k, y+4*k), radius=round(16*k), fill=inside)
    w = mix(168, 34, opened)
    if opened < 1 or w > 0:
        d.rounded_rectangle((x-84*k, y-296*k, x+(-84+w)*k, y+4*k), radius=round(10*k), fill=c)
        if opened < .5:
            d.ellipse((x+42*k, y-158*k, x+66*k, y-134*k), fill=Y)


def swing(f, x, y, k, pose, t, face=1, tone=G):
    """A person with a big hammer; t is the angle of the shaft."""
    person(f, x, y, k, pose, face, tone)
    a, b = joints(x, y, k, pose, face)["hand"]
    hammer(f, a, b, .9*k, t)


# ---- 01 · five thousand and two thousand -----------------------------------------------------------------------

def s01(grab, i, n):
    c, k, v = cue("01", i)
    f = Frame("5000점과 2000점", tagged(NESBY, k <= 2 and at("01", i)[2]))
    if k <= 2:
        m, t, run = at("01", i)
        poles(f, grab(m, t), grab(m, min(196.4, max(191., t+APART))), i, 0)
        if t >= POLE:
            f.text(570, 822, "5000", 100, G)
            f.text(1350, 822, "2000", 100, R)
        if k == 2:
            said(f, 960, 822, "3천 점 차이", 60, Y, i, c[2]+8)
    else:
        poles(f, grab("nes", POLE), grab("nes", POLE+APART), i, c[3]+6, True)
        said(f, 570, 822, "더 높이", 80, G, i, c[3]+18)
        said(f, 1350, 822, "조금 낮게", 80, R, i, c[3]+28)
        if k == 4:
            said(f, 960, 822, "잘한 만큼", 60, Y, i, c[4]+4)
    return f.im


# ---- 02 · one question -----------------------------------------------------------------------------------------

def s02(grab, i, n):
    c, k, v = cue("02", i)
    f = Frame("정할 것 셋", DRAWN)
    items = (("어려움", R), ("보상", Y), ("손해", BLUE))
    for q, (word, tone) in enumerate(items):
        x = 400+560*q
        start = 6+q*14 if k == 0 else 0
        y = 330
        def draw():
            f.d.rounded_rectangle((x-210, y-130, x+210, y+130), radius=24, fill=DEEP, outline=tone, width=7)
            f.text(x, y-60, word, 72, WHITE)
            u = .5
            if k >= 1:
                u = .5+.36*sin((i-c[1])/22+q*2.1)*(1-ramp(i, c[2], 20))
            f.line(x-140, y+48, x+140, y+48, GRID, 14)
            f.dot(mix(x-140, x+140, u), y+48, tone, 26)
        faded(f, ramp(i, start, 12) if k == 0 else 1., draw)
        if k >= 2:
            traced(f, [(960+(q-1)*150, 640), (x, 484)], ramp(i, c[2]+6+q*8, 22), tone, 9, True)
    if k == 1:
        for q, (word, tone) in enumerate((("얼마나 어렵게", R), ("무엇을 주고", Y), ("무엇을 빼앗을지", BLUE))):
            said(f, 400+560*q, 560, word, 58, tone, i, when(c, 1, q*.3)+4)
    if k >= 2:
        faded(f, ramp(i, c[2]+4, 12), lambda: panel(f, (430, 650, 1490, 830), NIGHT, G, 8, 26))
        if k == 2:
            said(f, 960, 740, "한 가지 질문", 80, G, i, c[2]+10)
        else:
            f.text(960, 740, "얼마나 잘한 행동인가?", 84, WHITE)
    return f.im


# ---- 03 · one more thing ---------------------------------------------------------------------------------------

def s03(grab, i, n):
    c, k, v = cue("03", i)
    m, t, run = at("03", i)
    again = i >= spans("03")[1][1]
    f = Frame("한 동작 더", tagged(NESBY, run))
    shot(f, grab(m, t), BIG, CLOSE if again else OLD)
    xx = 1350
    if t >= STOMP or again:
        f.text(1090, 330, "밟기", 72, WHITE, "l")
        f.text(1690, 330, "100", 110, G, "r")
    if again and t >= KICK:
        for q, word in enumerate(("등껍질 차기", "적 맞히기")):
            f.text(1090, 480+150*q, word, 72, WHITE, "l")
            f.text(1690, 480+150*q, "500", 110, Y, "r")
        if k == 4:
            said(f, xx, 790, "한 동작 더 = 1000점", 76, Y, i, c[4]+6)
    elif k == 0:
        said(f, xx, 480, "1-2 지하", 84, WHITE, i, 6)
    elif again:
        said(f, xx, 560, "다시 한번", 64, M, i, spans("03")[1][1])
    return f.im


# ---- 04 · small and big ----------------------------------------------------------------------------------------

def s04(grab, i, n):
    c, k, v = cue("04", i)
    m, t, run = at("04", i)
    f = Frame("작은 공격과 큰 공격", tagged(SMASHBY, run))
    src = grab(m, t)
    shot(f, src, B2)
    f.text(N2, 270, "받은 피해", 56, M)
    pic(f, src, N2-190, 320, 380, 170, COUNT)
    frame_box(f, (N2-190, 320, N2+190, 490), Y, 6, 10)
    if k == 0:
        said(f, N2, 640, "스매시", 72, WHITE, i, 6)
        said(f, N2, 725, "얼티밋", 72, WHITE, i, 10)
    elif k == 1:
        said(f, N2, 640, "작은 공격", 72, WHITE, i, c[1]+4)
        if t >= SMALL+.35:
            f.text(N2, 740, "조금씩", 72, G)
    else:
        f.text(N2, 552, "앞서 녹화된 장면", 46, M)
        said(f, N2, 640, "큰 공격", 72, WHITE, i, c[2]+4)
        if t >= SWING+.12:
            f.text(N2, 740, "20 가까이", 72, R)
        if k == 3:
            said(f, N2, 830, "멀리 날아간다", 60, Y, i, c[3]+4)
    return f.im


# ---- 05 · the risk ---------------------------------------------------------------------------------------------

def s05(grab, i, n):
    c, k, v = cue("05", i)
    f = Frame("위험한 만큼 크게", DRAWN)
    y = 830
    if k == 0:
        for q, (word, w, tone) in enumerate((("작은 공격", 170, G), ("큰 공격", 900, R))):
            yy = 320+300*q
            f.text(150, yy, word, 72, tone, "l")
            f.text(560, yy-92, "준비", 48, M, "l")
            u = clamp((i-8)/60)*900/w
            bar(f, 560, yy, w, clamp(u), tone, 34)
            if u >= 1:
                burst(f, 560+w+80, yy, 1. if q == 0 else 1.7, Y, .3)
                f.text(560+w+170 if q == 0 else 1720, yy if q == 0 else yy-140, "맞음" if q == 0 else "한 방", 56, WHITE, "l" if q == 0 else "c")
        return f.im
    ground(f, y)
    ax, ox = 620, 1000
    if k == 1:
        z = eased(ramp(i, when(c, 1, .3), 26))
        swing(f, ax, y, 1.6, "ready", -.9)
        person(f, mix(ox, 1330, z), y, 1.6, gait(z*2, 40, -6) if 0 < z < 1 else "ready", -1, R)
        said(f, 620, 250, "힘을 모으는 중", 60, WHITE, i, c[1]+4)
        said(f, 1330, 250, "피한다", 72, R, i, when(c, 1, .4))
    elif k == 2:
        z = ramp(i, c[2]+2, 12)
        hit = eased(ramp(i, when(c, 2, .55), 14))
        swing(f, ax-120*hit, y, 1.6, "strike" if hit < .3 else "fall", mix(-.9, 1.9, z))
        person(f, mix(1330, 900, eased(ramp(i, when(c, 2, .3), 22))), y, 1.6, "strike" if hit > 0 else "ready", -1, R)
        if z >= 1 and hit <= 0:
            puff(f, 880, y-30, 1.3)
        if 0 < hit:
            burst(f, 700, 560, 1.3, Y, i/18)
        said(f, 400, 250, "빗나갔다", 72, WHITE, i, c[2]+8)
        said(f, 1330, 250, "빈틈!", 90, R, i, when(c, 2, .5))
    else:
        z = ramp(i, c[3]+2, 10)
        fly = eased(ramp(i, c[3]+12, 50))
        swing(f, ax, y, 1.6, "strike", mix(-.9, 1.7, z))
        person(f, mix(ox, 1640, fly), y-300*sin(pi*min(fly, .62)), 1.5, "fall" if fly > 0 else "ready", -1, R)
        if 0 < fly < .3:
            burst(f, 900, 560, 2., Y, i/18)
        said(f, 560, 230, "큰 위험  →  큰 보상", 84, Y, i, c[3]+24)
    return f.im


# ---- 06 · the horn ---------------------------------------------------------------------------------------------

def s06(grab, i, n):
    c, k, v = cue("06", i)
    m, t, run = at("06", i)
    f = Frame("뿔을 부러뜨리다", tagged(HUNTBY, run))
    src = grab(m, t)
    shot(f, src, B2, HUNT)
    if k == 0:
        for q, s in enumerate(("몬스터 헌터", "월드")):
            said(f, N2, 470+90*q, s, 72, WHITE, i, 6+4*q)
    elif k in (1, 2) and t <= HORNS+.02:
        ring(f, *on((1287, 392), B2, HUNT), 100, R, ramp(i, c[1]+8, 16), 9)
        ring(f, *on((1640, 470), B2, HUNT), 150, G, ramp(i, when(c, 1, .5), 16), 9)
        said(f, N2, 380, "부러진 뿔", 64, R, i, c[1]+8)
        said(f, N2, 560, "남은 뿔", 64, G, i, when(c, 1, .5))
    elif k in (2, 3):
        if t >= 13.05:
            frame_box(f, area(NEWS, B2, HUNT, 4), Y, 6, 8)
            pic(f, src, N2-205, 330, 410, 89, NEWS)
            frame_box(f, (N2-205, 330, N2+205, 419), Y, 6, 8)
            f.text(N2, 510, "부위 파괴", 76, Y)
        if t >= 13.35:
            f.text(N2, 640, "+30점", 100, G)
        if t < 13.05:
            f.text(N2, 510, "올려치기", 72, WHITE)
    elif k == 4:
        if t >= TWO-.02:
            ring(f, *on((1162, 448), B2, HUNT), 92, R, ramp(i, c[4]+38, 16), 9)
            ring(f, *on((1629, 690), B2, HUNT), 130, R, ramp(i, c[4]+48, 16), 9)
        said(f, N2, 470, "둘 다", 72, WHITE, i, c[4]+30)
        said(f, N2, 560, "짧아졌다", 72, R, i, c[4]+36)
    return f.im


# ---- 07 · more than points -------------------------------------------------------------------------------------

def s07(grab, i, n):
    c, k, v = cue("07", i)
    f = Frame("점수 말고 다른 보상", DRAWN)
    ground(f, 800)
    x, y, s = 860, 800, 1.5
    p = lambda a, b: (x+a*s, y+b*s)
    cut = eased(ramp(i, when(c, 2, .3), 16)) if k == 2 else 1. if k == 3 else 0.
    off = eased(ramp(i, when(c, 1, .5), 20)) if k == 1 else 1. if k >= 2 else 0.
    beast(f, x, y, s, 1-cut, 0. if off > 0 else 1., 1. if k else 0.)
    if k == 0:
        for q, (a, r, word, tone, at_) in enumerate((((20, -150), 104, "조금", M, 0.), ((-230, -130), 62, "더", BLUE, .33), ((-298, -286), 32, "가장 많이", Y, .66))):
            u = ramp(i, when(c, 0, at_)+6, 16)
            ring(f, *p(*a), r, tone, u, 10)
            ring(f, *p(*a), r*.45, tone, u, 7)
            if u >= 1:
                z = ((960, 300), (200, 640), (200, 330))[q]
                f.text(*z, word, 68, tone)
    elif k == 1:
        said(f, 210, 420, "더 큰 피해", 64, R, i, c[1]+4)
        burst(f, *p(-300, -140), 1.2, R, i/22) if v < .5 else None
        if off > 0:
            a, b = mix(p(-298, -270)[0], 1560, off), mix(p(-298, -270)[1], 330, off)-140*sin(pi*off)
            f.d.polygon([(a-34, b+66), (a+34, b+60), (a-30, b-74)], fill=BONE)
        said(f, 1560, 460, "뿔 1개", 64, Y, i, when(c, 1, .7))
    elif k == 2:
        for q, (reach, tone) in enumerate(((1560, M), (1240, G))):
            if q == 0 or cut >= 1:
                yy = 250+80*q
                f.line(p(120, 0)[0], yy, reach+30, yy, tone, 9)
                f.line(reach+30, yy-24, reach+30, yy+24, tone, 9)
        f.text(p(120, 0)[0]-24, 250, "꼬리가 닿는 곳", 52, M, "r")
        if cut > 0:
            a = mix(1250, 1640, cut)
            f.d.ellipse((a-90, 700, a+60, 780), fill=DARK)
            f.d.polygon([(a+40, 700), (a+130, 690), (a+130, 780), (a+40, 776)], fill=BONE)
    else:
        said(f, 960, 230, "잘한 보람이 남는다", 84, Y, i, c[3]+4)
        f.d.polygon([(250, 690), (318, 684), (254, 550)], fill=BONE)
        f.text(286, 740, "재료", 50, WHITE)
    return f.im


# ---- 08 · the price of a mistake -------------------------------------------------------------------------------

def s08(grab, i, n):
    c, k, v = cue("08", i)
    m, t, run = at("08", i)
    f = Frame("맞은 값", tagged(HUNTBY, run))
    src = grab(m, t)
    shot(f, src, B2, HUNT)
    f.text(N2, 260, "체력", 60, WHITE)
    pic(f, src, N2-215, 300, 430, 39*430//430, LIFE)
    frame_box(f, (N2-215, 296, N2+215, 343), Y if k == 2 else GRID, 5, 8)
    if k == 0:
        said(f, N2, 560, "실수의 값", 72, R, i, 8)
    elif k == 1:
        if t >= TAIL:
            f.text(N2, 560, "꼬리!", 90, R)
    elif k == 2:
        pic(f, grab("hunt", 32.6), N2-215, 480, 430, 39, LIFE)
        pic(f, grab("hunt", 33.4), N2-215, 640, 430, 39, LIFE)
        f.text(N2, 445, "맞기 전", 50, M)
        f.text(N2, 605, "맞은 뒤", 50, R)
    else:
        u = ramp(i, c[3]+6, 14)
        frame_box(f, area(POT, B2, HUNT, 2), G, 6, 8) if u > .5 else None
        potion(f, N2-110, 520, .9, G)
        f.text(N2+80, 520, "× 9", 80, G)
        said(f, N2, 660, "고양이의 도움", 60, Y, i, when(c, 3, .5))
        if k == 4:
            said(f, N2, 790, "다시 덤빈다", 68, WHITE, i, c[4]+8)
    return f.im


# ---- 09 · no way back ------------------------------------------------------------------------------------------

def s09(grab, i, n):
    c, k, v = cue("09", i)
    f = Frame("되돌릴 수 없는 선택", DRAWN)
    y = 830
    ground(f, y)
    if k <= 2:
        opened = eased(ramp(i, when(c, 1, .35), 24)) if k == 1 else 1. if k == 2 else 0.
        for q, x in enumerate((760, 1360)):
            door(f, x, y, 1.45, opened if q == 0 else 0.)
            if q == 0 and opened > .5:
                bricks(f, (x-66, y-400, x+116, y))
        z = eased(ramp(i, c[1]+4, 30)) if k else 0.
        person(f, mix(260, 520, z), y, 1.5, gait(z*2, 40, 6) if 0 < z < 1 else ("point" if k == 1 else "think" if k == 0 else "fall"), 1, G)
        if k == 0:
            key(f, 300, 330, 1.2)
            said(f, 300, 230, "마지막 열쇠", 60, Y, i, 8)
        elif opened <= 0:
            key(f, 610, 470, .9)
        if k == 1:
            said(f, 760, 260, "막다른 방", 72, R, i, when(c, 1, .6))
        if k == 2:
            f.im.paste(Image.blend(f.im, Image.new(f.im.mode, f.im.size, BG), .6*eased(ramp(i, c[2]+4, 30))), (0, 0))
            said(f, 960, 470, "모험 끝", 150, R, i, c[2]+16)
        return f.im
    person(f, 420, y, 1.7, "ready" if k == 3 else "fall", 1, G)
    if k == 3:
        for q in range(9):
            z = eased(ramp(i, c[3]+4+3*q, 40))
            coin(f, mix(560, 1440+110*(q % 3), z), mix(480, 800-46*(q//3), z)-300*sin(pi*z), 30)
        said(f, 1550, 560, "크게 잃어도", 76, R, i, c[3]+4)
        u = ramp(i, when(c, 3, .5), 26)
        traced(f, bow((640, 760), (1340, 760), 190), u, G, 12, True)
        said(f, 990, 470, "되찾으러 간다", 68, G, i, when(c, 3, .55))
    else:
        dashed(f, (800, 640, 1700, 800), FAINT, 6, 30)
        cross(f, 1250, 720, 96*ramp(i, c[4]+10, 14)+.01, R, 22)
        said(f, 1250, 520, "만회할 길 없음", 76, WHITE, i, c[4]+6)
        said(f, 420, 300, "억울하다", 84, R, i, when(c, 4, .55))
    return f.im


# ---- 10 · how far back -----------------------------------------------------------------------------------------

def s10(grab, i, n):
    c, k, v = cue("10", i)
    f = Frame("만회하는 데 드는 품", DRAWN)
    rows = (("옆방의 열쇠", 420, G), ("던전 한 바퀴", 850, Y), ("처음부터", 1250, R))
    for q, (word, w, tone) in enumerate(rows):
        y = 330+220*q
        lit = k == 0 or (k == 1 and q == 0) or (k == 2 and q == 2) or (k == 3 and q == 0)
        u = ramp(i, 8+q*24, 44) if k == 0 else 1.
        ink = tone if lit else GRID
        f.text(80, y-20, word, 58, tone if lit else FAINT, "l")
        f.line(470, y, 470+w*u, y, ink, 14)
        for e in range(0, int(w*u)+1, 106):
            f.line(470+e, y-18, 470+e, y+18, ink, 6)
        z = u if k == 0 else ((i-c[k]) % 100)/100 if lit else 1.
        px = 470+w*z
        person(f, px, y-8, .58, gait(z*w/90, 40, 6) if 0 < z < 1 else "stand", 1, tone if lit else M)
        if q == 0 and lit:
            key(f, 470+w+66, y-50, .75)
    if k == 1:
        said(f, 1580, 330, "가벼운 손해", 72, G, i, c[1]+8)
    elif k == 2:
        said(f, 960, 846, "아주 무거운 손해", 72, R, i, c[2]+8)
    elif k == 3:
        said(f, 1600, 290, "작은 실수에는", 68, WHITE, i, c[3]+4)
        said(f, 1600, 375, "가벼운 길", 76, G, i, c[3]+14)
    return f.im


# ---- 11 · too fair ---------------------------------------------------------------------------------------------

def s11(grab, i, n):
    c, k, v = cue("11", i)
    f = Frame("딱 맞기만 하면", DRAWN)
    base = 740
    f.line(86, base+4, 1330, base+4, GRID, 6)
    f.text(760, 226, "어려움", 50, M, "l")
    f.dot(950, 226, WHITE, 15)
    f.text(1050, 226, "보상", 50, M, "l")
    f.d.rectangle((1175, 206, 1225, 246), fill=G)
    hard = (.2, .3, .4, .5, .6, .7, .8)
    for q, h in enumerate(hard):
        x = 190+165*q
        u = eased(ramp(i, 4+q*8, 18)) if k == 0 else 1.
        r, tone = h, G
        if q == 4 and k >= 2:
            z = eased(ramp(i, when(c, 2, .5), 22)) if k == 2 else 1.
            r = mix(.06, h, z) if k == 2 else h
            tone = R if k == 2 and z < 1 else G
        if q == 2 and k == 3:
            r, tone = mix(h, 1.12, eased(ramp(i, c[3]+10, 16))), Y
        top = base-390*r*u
        f.d.rounded_rectangle((x-46, top, x+46, base), radius=10, fill=tone)
        f.dot(x, base-390*h*u, WHITE, 13)
        if q == 2 and k == 3 and i > c[3]+22:
            burst(f, x, top-30, .9, Y, i/30)
    f.text(710, 820, "행동 일곱 가지", 50, M)
    x = 1580
    if k <= 1:
        person(f, x, 830, 1.7, "stand" if k == 0 else "think", -1, BLUE)
        if k == 1:
            said(f, x, 300, "다 알겠다…", 72, M, i, c[1]+4)
    elif k == 2:
        person(f, x, 830, 1.7, "point", -1, BLUE)
        said(f, x, 300, "여기만!", 76, R, i, c[2]+4)
    else:
        person(f, x, 830, 1.7, "cheer", -1, BLUE)
        said(f, x, 300, "어, 이건?", 76, Y, i, c[3]+20)
    return f.im


# ---- 12 · the lizard -------------------------------------------------------------------------------------------

def s12(grab, i, n):
    c, k, v = cue("12", i)
    f = Frame("보석을 문 도마뱀", DRAWN)
    if k == 0:
        ground(f)
        z = eased(ramp(i, 4, 60))
        lizard(f, mix(1900, 1040, z), 830, 2.3, i/4 if z < 1 else 0.)
        return f.im
    if k == 1:
        for q, (word, num, tone) in enumerate((("다른 적", 1, M), ("도마뱀", 12, Y))):
            y = 370+300*q
            f.text(120, y, word, 72, tone, "l")
            for e in range(num):
                u = ramp(i, c[1]+6+q*20+3*e, 8)
                if u > 0:
                    coin(f, 520+104*e, y, 44*u+.1)
        jewel(f, 420, 670, 1.3)
        return f.im
    for q, (word, tone) in enumerate((("단단하다", STEEL), ("달아난다", G))):
        x0 = 86+890*q
        f.d.rounded_rectangle((x0, 176, x0+858, 800), radius=22, fill=NIGHT, outline=tone, width=6)
        f.text(x0+429, 240, word, 68, tone)
        f.line(x0+20, 724, x0+838, 724, GRID, 6)
    z = ((i-c[2]) % 50)/50
    lizard(f, 660, 720, 1.3, 0., -1, True)
    person(f, 300, 720, 1.05, "strike" if z < .4 else "ready", 1, G)
    a, b = joints(300, 720, 1.05, "strike" if z < .4 else "ready")["hand"]
    blade(f, a+30, b-(6 if z < .4 else 40), .6, 1.5 if z < .4 else .5)
    if z < .3:
        chip(f, 480, 470, "팅!", 56, WHITE, "c", 1., .9, STEEL)
    f.d.ellipse((1580, 620, 1740, 724), fill="#26352e")
    z = ((i-c[2]) % 90)/90
    lx = mix(1200, 1640, eased(clamp(z*1.5)))
    if z < .75:
        lizard(f, lx, 720, 1.*(1-.5*clamp((z-.58)/.17)), i/2.5, 1)
    f.d.pieslice((1580, 620, 1740, 828), 180, 360, outline=ROAD, width=10)
    person(f, mix(1040, 1190, clamp(z*1.2)), 720, 1., gait(z*3, 46, 10), 1, G)
    if k == 3:
        said(f, 960, 850, "잡기 어려운 만큼 많이 준다", 62, Y, i, c[3]+4)
    return f.im


# ---- 13 · put them in order ------------------------------------------------------------------------------------

def s13(grab, i, n):
    c, k, v = cue("13", i)
    f = Frame("줄을 맞춰 보기", DRAWN)
    f.d.rounded_rectangle((110, 176, 1310, 866), radius=16, fill="#efe8d4")
    ink, soft, red = "#33413b", "#8b8672", "#d0563f"
    deeds = (("보스 이기기", 2, 1), ("문 열기", 0, 0), ("구덩이 넘기", 1, 2))
    prize = (1, 6, 3)                                  # beside the easy, middle and hard deed before the swap
    z = eased(ramp(i, c[1]+6, 34)) if k == 1 else 1. if k > 1 else 0.
    swap = eased(ramp(i, when(c, 3, .35), 28)) if k == 3 else 1. if k > 3 else 0.
    Q = lambda p: 300+150*p
    for q, (word, rank, _) in enumerate(deeds):
        y = mix(Q(q), Q(rank), z)
        faded(f, ramp(i, 6+q*24, 12) if k == 0 else 1., lambda: f.text(330, y, word, 64, ink, "l"))
    if k >= 1:
        f.text(170, 226, "쉬움", 44, soft, "l")
        f.text(170, 660, "어려움", 44, soft, "l")
        f.arrow(205, 270, 205, 620, soft, 8)
    if k >= 2:
        f.text(980, 226, "보상", 48, soft)
        for p, num in enumerate(prize):
            to = {0: 0, 1: 2, 2: 1}[p]
            y = mix(Q(p), Q(to), swap)
            xo = 0 if p == 0 else (60 if p == 1 else -60)*sin(pi*swap)
            for e in range(num):
                u = ramp(i, c[2]+6+4*e, 8) if k == 2 else 1.
                if u > 0:
                    coin(f, 830+68*e+xo, y, 28*u+.1)
        if k == 2 or (k == 3 and swap <= 0):
            f.d.rounded_rectangle((780, 390, 1240, 660), radius=26, outline=red, width=9)
    if k == 4:
        f.line(150, 700, 1270, 700, soft, 4)
        said(f, 170, 780, "떨어짐", 60, red, i, c[4]+4, "l")
        u = ramp(i, when(c, 4, .3), 20)
        traced(f, [(400, 780), (560, 780)], u, "#2f6f8f", 11, True)
        said(f, 600, 780, "바로 앞에서 다시", 60, "#2f6f8f", i, when(c, 4, .45), "l")
    word = ("행동 셋", "쉬운 것부터", "같은 순서?", "바꾼다", "만회할 길")[k]
    person(f, 1580, 850, 1.6, ("ready", "point", "think", "point", "cheer")[k], -1, G)
    said(f, 1580, 300, word, 72, (WHITE, WHITE, R, Y, BLUE)[k], i, c[k]+6)
    return f.im


# ---- 14 · once more --------------------------------------------------------------------------------------------

def s14(grab, i, n):
    c, k, v = cue("14", i)
    if k == 0:
        m, t, run = at("14", i)
        f = Frame("3천 점의 답", tagged(NESBY, run))
        poles(f, grab(m, t), grab(m, min(196.4, max(193., t+APART))), i, 0)
        f.text(570, 822, "5000", 100, G)
        f.text(1350, 822, "2000", 100, R)
        return f.im
    if k == 1:
        f = Frame("3천 점의 답", tagged(NESBY, False))
        poles(f, grab("nes", POLE), grab("nes", POLE+APART), i, c[1]+2, True)
        said(f, 570, 822, "더 높이", 84, G, i, c[1]+8)
        return f.im
    if k <= 3:
        m, t, run = at("14", i)
        f = Frame("잘한 만큼, 다시 한번", tagged(HUNTBY, run))
        shot(f, grab(m, t), B2, HUNT)
        if k == 2:
            if t >= 13.05:
                frame_box(f, area(NEWS, B2, HUNT, 4), Y, 6, 8)
            said(f, N2, 460, "잘한 일은", 60, WHITE, i, c[2]+4)
            said(f, N2, 560, "잘한 만큼", 80, Y, i, c[2]+12)
        else:
            said(f, N2, 460, "실수에는", 60, WHITE, i, c[3]+4)
            said(f, N2, 560, "다시 덤빌 길", 72, G, i, c[3]+12)
        return f.im
    f = Frame("잘한 만큼, 다시 한번", DRAWN)
    ground(f)
    f.d.rectangle((1240, 200, 1254, 830), fill=G)
    f.dot(1247, 196, G, 22)
    z = eased(ramp(i, c[4]+6, 60))
    x, y = mix(420, 1190, z), 830-mix(0, 330, z)-160*sin(pi*z)
    pts = [(mix(420, 1190, q/20)+20, 700-mix(0, 330, q/20)-160*sin(pi*q/20)) for q in range(21)]
    traced(f, pts, z, Y, 7, False)
    person(f, x, y, 1.2, "cheer" if z > .9 else "strike" if z > 0 else "ready", 1, R)
    said(f, 1560, 330, "더 높이!", 90, Y, i, c[4]+50)
    return f.im


SCENES = {f"{q:02}": globals()[f"s{q:02}"] for q in range(1, 15)}


def render(scene, progress, grab):
    n = length(scene)
    return SCENES[scene](grab, min(n-1, max(0, round(progress*n))), n)
