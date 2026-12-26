"""GE28 · Why nobody makes the slow giant faster: a strength and its weakness grow together.

Every recording plays at its own speed; where the picture stands still the heading says so. The bars, the peaks and
valleys, the time lines and the weapon cards are our own drawings with values we made up.
"""
import json
from math import cos, pi, sin
from pathlib import Path

from PIL import Image

from kit import (BG, BLUE, CREAM, DEEP, G, GRID, HAIR, M, POSES, PURPLE, R, SKIN, WHITE, Y, Frame, between, blade, bow,
                 bubble, burst, chip, clamp, cross, dashed, eased, frame_box, gait, hammer, joints, lock, mix, panel,
                 person, pic, pointer, puff, ramp, ring, shield, smooth, tick, tint, traced)

PAIRS = json.loads(Path(__file__).with_name("subtitle-pairs.json").read_text("utf-8"))["scenes"]


def drafted(cues):
    """Length and cue starts guessed from the number of letters. Only used until a recording sets the clock."""
    w = [len(q["ko"].replace(" ", "").replace("\n", ""))*.1538+.3 for q in cues]
    total = sum(w)+.4
    return total, tuple(sum(w[:k])/total for k in range(len(w)))


# ---- measured in the recordings ----------------------------------------------------------------------
SHOT = (312, 156, 1608, 885)                            # a whole recording as the main picture
B2, N2 = (86, 156, 1382, 885), 1608                     # the same size at the left, and the middle of the notes beside it
CLEAN = (0, 0, 1920, 850)                               # the fight without the line of French at the bottom
WIDE = (160, 156, 1760, 864)                            # that part of the fight, large
LEFT, RIGHT = (86, 220, 936, 596), (984, 220, 1834, 596)
GRAB, SLAM = 26.24, 27.97                               # the giant takes hold, and lands
LEAP, FALL = 9.72, 11.12                                # the same with the other move
RAISED, DOWN = 8.96, 9.12                               # the roller is up with an enemy beside it; the ink bursts
GUNS, TOP = 9.85, 15.75                                 # the first shot, on the ground and on the pillar
POKE, SWEEP = 3.3, 4.92                                 # the staff hits the first man, then the second
MENU = 28.5                                             # the menu names weapon durability
WORDS = (600, 630, 920, 840)

REFERENCE_SECONDS = {s["id"]: drafted(s["cues"])[0] for s in PAIRS}
CUE_FRAMES = {}
DRAFT = {s["id"]: drafted(s["cues"])[1] for s in PAIRS}

ZANGBY = "스트리트 파이터 6   ·   소개 영상 Capcom France"
SPLATBY = "스플래툰 3   ·   Squid, Kid, Salmonid   ·   Nintendo"
SIFUBY = "시푸   ·   AAAndThisGuy   ·   Sloclap"
DRAWN = "우리가 그린 그림"
FAINT = "#7f958c"
NIGHT = "#0c1714"
STEEL = "#8fa1ac"
INK = "#e2e044"
WOOD = "#a7774c"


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
    if s == "01":                                      # the throw, then the walk from earlier in the same film
        return [lead("zang", c[1]+6, 23.9, GRAB, c[2], 29.4), ("zang", c[2], n, 20.0, 21.35)]
    if s == "06":                                      # it waits with the roller up until the voice brings it down
        return [("dynamo", 0, c[1], 27.9, 31.2), lead("dynamo", c[2]-60, 7.0, RAISED, c[2]+2, RAISED+.02)[:1]
                + (max(c[1], lead("dynamo", c[2]-60, 7.0, RAISED)[1]),)
                + lead("dynamo", c[2]-60, 7.0, RAISED, c[2]+2, RAISED+.02)[2:], ("dynamo", c[2]+2, n, RAISED, 11.4)]
    if s == "07":
        return [lead("fire", c[1]+4, 13.4, TOP, c[2], 17.2), lead("fire", c[2]+20, 9.5, GUNS, n, 11.3)]
    if s == "12":
        return [lead("zang", c[2]+60, 19.9, 21.25, c[3]-66, 21.35), lead("zang", c[3], 8.6, LEAP, n, 12.4)]
    if s == "13":
        return [lead("sifu", c[1]+30, 2.6, POKE, c[2], 6.0), ("sifu", c[2], n, 28.3, 29.0)]
    if s == "15":                                      # the roller; the guns run beside it
        return [lead("zang", c[1]+90, 25.7, SLAM, c[2], 29.4), ("dynamo", c[2], n, 8.3, 9.9)]
    return []


def at(s, i, k=None):
    """(media, source second, still running) of one span; before and after it the nearest frame stands still."""
    table = spans(s)
    if k is None:
        k = max([0]+[j for j, r in enumerate(table) if r[1] <= i])
    m, a, b, x, end = table[k]
    b = min(b, a+max(1, round((end-x)*60)))
    return m, x+(max(a, min(b-1, i))-a)/60, a <= i < b and end > x


SOUND = {"dynamo": "dynamoAudio", "fire": "fireAudio", "sifu": "sifuAudio"}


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


def bar(f, x, y, w, u, tone, h=16):
    f.d.rounded_rectangle((x, y-h, x+w, y+h), radius=h, fill="#24352f")
    if u > 0:
        f.d.rounded_rectangle((x, y-h, x+max(2*h, w*u), y+h), radius=h, fill=tone)


@smooth(-90, -120, 90, 120)
def bowed(f, x, y, k=1., face=1, pull=0.):
    f.d.arc((x-34*k, y-66*k, x+34*k, y+66*k), -90 if face > 0 else 90, 90 if face > 0 else 270, fill="#c08b56", width=max(3, round(9*k)))
    f.line(x, y-64*k, x-face*22*k*pull, y, CREAM, max(2, round(3*k)))
    f.line(x-face*22*k*pull, y, x, y+64*k, CREAM, max(2, round(3*k)))


CAST = {"giant": ("거인", R, 1.25), "ninja": ("닌자", PURPLE, .92), "archer": ("궁수", G, 1.02)}


def hero(f, who, x, y, k=1., hit=0., face=1, tone=None, bare=False):
    """One of our three fighters. hit goes from 0 (ready) to 1 (struck); 2 is the hammer still on the ground."""
    _, own, size = CAST[who]
    k, tone = k*size, tone or own
    pose = "strike" if .45 < hit < 1.5 else "ready"
    person(f, x, y, k, pose, face, tone)
    if bare:
        return
    a, b = joints(x, y, k, pose, face)["hand"]
    if who == "giant":
        hammer(f, a+face*14*k, b, .95*k, face*(2.55 if hit >= 1.5 else mix(.42, 1.6, hit)))
    elif who == "ninja":
        t = face*mix(.3, 1.6, hit)
        blade(f, a+face*2*k+52*k*sin(t), b-52*k*cos(t), .5*k, t)
    else:
        bowed(f, a, b, k, face, 1-hit)


def roller(f, x, y, k=1., t=0., c=INK):
    """An ink roller; (x, y) is the hand, t the angle of the shaft (0 is up)."""
    a, b = sin(t), -cos(t)
    ex, ey = x+130*k*a, y+130*k*b
    f.line(x-30*k*a, y-30*k*b, ex, ey, STEEL, max(3, round(13*k)))
    f.line(ex-74*k*b, ey+74*k*a, ex+74*k*b, ey-74*k*a, c, max(6, round(40*k)))
    for s in (-1, 1):
        f.dot(ex+s*74*k*b, ey-s*74*k*a, STEEL, max(4, round(22*k)))


def gun(f, x, y, k=1., face=1, c=INK):
    f.d.polygon([(x-face*12*k, y-14*k), (x+face*54*k, y-14*k), (x+face*54*k, y+6*k), (x+face*12*k, y+8*k), (x+face*4*k, y+42*k), (x-face*18*k, y+40*k)], fill=STEEL)
    f.line(x+face*4*k, y-22*k, x+face*34*k, y-22*k, c, max(3, round(13*k)))


def pad(f, x, y, k=1.):
    f.d.rounded_rectangle((x-34*k, y-20*k, x+34*k, y+20*k), radius=round(15*k), fill="#cfd8da")
    f.d.ellipse((x-22*k, y-9*k, x-6*k, y+7*k), fill="#3c4a4c")
    f.d.ellipse((x+8*k, y-8*k, x+20*k, y+4*k), fill=R)


SHAPE = (0, .15, .95, .2, -.75, -.1, .6, .05, -.5, 0)


def ridge(f, i, u, x0=160, x1=1760, y=520, h=230, cut=None, fill=True, u0=0.):
    """Peaks and valleys. u is their size, cut the height the peaks stop at."""
    pts = []
    m = 120
    for q in range(m+1):
        t = q/m*(len(SHAPE)-1)
        a = min(int(t), len(SHAPE)-2)
        z = t-a
        z = z*z*(3-2*z)
        v = mix(SHAPE[a], SHAPE[a+1], z)*u
        if cut is not None:
            v = min(v, cut)
        pts.append((mix(x0, x1, q/m), y-h*v))
    f.line(x0, y, x1, y, GRID, 5)
    for a, b in zip(pts, pts[1:]):
        tone = G if (a[1]+b[1])/2 < y-2 else BLUE if (a[1]+b[1])/2 > y+2 else M
        if fill:
            f.d.polygon([(a[0], y), a, b, (b[0], y)], fill=tint(BG, tone, .28))
    for a, b in zip(pts, pts[1:]):
        tone = G if (a[1]+b[1])/2 < y-2 else BLUE if (a[1]+b[1])/2 > y+2 else M
        f.line(a[0], a[1], b[0], b[1], tone, 11)
    return pts


def tops(u, x0=160, x1=1760, y=520, h=230):
    """The highest peak and the deepest valley."""
    s = (x1-x0)/(len(SHAPE)-1)
    return (x0+2*s, y-h*.95*u), (x0+4*s, y+h*.75*u)


def three(f, y, x, w, parts, tone, h=22, words=False, short=False):
    """One attack as three times: wind-up, hit, recovery. parts are lengths in the same unit."""
    names = (("준비 (Startup)", BLUE), ("판정 (Active)", Y), ("회수 (Recovery)", R))
    a = x
    for (name, c), p in zip(names, parts):
        b = a+w*p
        f.d.rectangle((a, y-h, b-5, y+h), fill=c)
        if words:
            f.text((a+b)/2, y-h-32, name.split()[0] if short else name, 38 if short else 40, c)
        a = b
    return a


# ---- 01 · the slow giant ---------------------------------------------------------------------------------------

def s01(grab, i, n):
    c, k, v = cue("01", i)
    m, t, run = at("01", i)
    f = Frame("느린 거인", tagged(ZANGBY, run and k < 4))
    if k < 4:
        shot(f, grab(m, t), WIDE, CLEAN)
        if k == 0:
            chip(f, 960, 230, "장기에프 (Zangief)", 60, Y, "c", ramp(i, 8, 12))
        elif k == 2:
            chip(f, 1420, 226, "느린 걸음", 60, BLUE, "c", ramp(i, c[2]+6, 12))
            chip(f, 1420, 318, "먼 공격 없음", 60, BLUE, "c", ramp(i, when(c, 2, .5), 12))
        elif k == 3:
            chip(f, 960, 230, "왜 고치지 않을까?", 76, Y, "c", ramp(i, c[3]+4, 12))
    else:
        shot(f, grab("zang", 20.9), LEFT, CLEAN)
        faded(f, ramp(i, when(c, 4, .4), 12), lambda: shot(f, grab("zang", SLAM), RIGHT, CLEAN))
        said(f, 511, 690, "약점  느린 접근", 72, BLUE, i, c[4]+4)
        said(f, 1409, 690, "강점  큰 한 방", 72, G, i, when(c, 4, .45))
        traced(f, bow((640, 770), (1280, 770), -60), ramp(i, when(c, 4, .55), 22), Y, 11, True)
    return f.im


# ---- 02 · who wins too much ------------------------------------------------------------------------------------

def s02(grab, i, n):
    c, k, v = cue("02", i)
    f = Frame("누가 너무 셀까", DRAWN)
    ground(f, 830, 86, 850)
    f.d.rounded_rectangle((240, 210, 700, 480), radius=18, fill=NIGHT, outline=M, width=8)
    f.line(470, 480, 470, 540, M, 14)
    z = (i % 44)/44
    left = (i//44) % 2 == 0
    hero(f, "giant", 370, 460, .62, z if left else 0., 1)
    hero(f, "ninja", 575, 460, .7, 0. if left else z, -1)
    if z > .5:
        burst(f, 500 if left else 440, 330, .55, Y, i/20)
    for q, (x, face) in enumerate(((190, 1), (750, -1))):
        person(f, x, 830, 1.35, "ready", face, (G, BLUE)[q])
        a, b = joints(x, 830, 1.35, "ready", face)["hand"]
        pad(f, a+face*6, b, 1.1)
    if k == 0:
        said(f, 470, 690, "직접 겨루기", 48, WHITE, i, 8)
        if i > 30:
            f.text(470, 768, f"{min(99, 1+(i-30)//3)}판째", 52, Y)
        return f.im
    f.text(1350, 200, "이긴 비율", 52, M)
    f.line(960, 770, 1800, 770, GRID, 6)
    for q, (word, u, tone) in enumerate((("거인", .92, R), ("닌자", .5, PURPLE), ("궁수", .47, G), ("기사", .53, BLUE))):
        x = 1050+200*q
        w = .5*eased(ramp(i, c[1]+8+8*q, 24))
        if q == 0 and k >= 2:
            w = mix(.5, u, eased(ramp(i, c[2]+4, 40)) if k == 2 else 1.)
        elif w >= .5 and q:
            w = u
        f.d.rounded_rectangle((x-56, 770-520*w, x+56, 770), radius=12, fill=tone if q == 0 or k < 2 else tint(BG, tone, .6))
        f.text(x, 820, word, 50, tone)
    dashed(f, (960, 508, 1800, 512), WHITE, 4, 26)
    f.text(1800, 470, "절반", 44, M, "r")
    if k == 1:
        said(f, 470, 720, "온라인 대전 기록", 48, WHITE, i, c[1]+4)
    elif k == 2:
        said(f, 470, 720, "거인만 이긴다", 52, R, i, c[2]+6)
    else:
        said(f, 470, 720, "어떻게 고칠까?", 52, Y, i, c[3]+4)
        ring(f, 1050, 330, 120, Y, ramp(i, c[3]+8, 18), 9)
    return f.im


# ---- 03 · trim and fill ----------------------------------------------------------------------------------------

RAW = (("giant", (.95, .22, .4)), ("ninja", (.3, .95, .22)), ("archer", (.38, .42, .95)))


def s03(grab, i, n):
    c, k, v = cue("03", i)
    f = Frame("깎고 채우기", DRAWN)
    for q, (who, raw) in enumerate(RAW):
        x = 86+596*q
        panel(f, (x, 268, x+556, 850), NIGHT, GRID, 5, 22)
        hero(f, who, x+230, 578, .78, 0., 1)
        f.text(x+460, 326, CAST[who][0], 52, CAST[who][1])
        for p, (word, r) in enumerate(zip(("힘", "빠르기", "거리"), raw)):
            y = 636+82*p
            u = r*eased(ramp(i, 6+6*q+5*p, 20)) if k == 0 else r
            tone = WHITE
            if q == 0 and p < 2 and k >= 1:
                z = eased(ramp(i, c[1]+8 if p == 0 else when(c, 1, .5), 26)) if k == 1 else 1.
                u, tone = mix(r, .55, z), R if p == 0 else G
            if k == 3:
                u = mix(u, .55, eased(ramp(i, c[3]+4+10*q, 34)))
                tone = M if i > c[3]+40+10*q else tone
            f.text(x+34, y, word, 46, M, "l")
            bar(f, x+190, y, 330, u, tone)
            if q == 0 and p < 2 and k == 1 and i > (c[1]+30 if p == 0 else when(c, 1, .5)+24):
                f.text(x+520, y-40, ("깎기", "채우기")[p], 38, tone, "r")
    if k == 0:
        chip(f, 960, 208, "장점은 깎고  ·  약점은 채우고", 56, Y, "c", ramp(i, 40, 12))
    elif k == 2:
        chip(f, 960, 208, "꼭 필요할 때도 있다", 56, WHITE, "c", ramp(i, c[2]+4, 12))
    elif k == 3:
        chip(f, 960, 208, "모두 평평해진다", 56, R, "c", ramp(i, c[3]+36, 12))
    return f.im


# ---- 04 · all the same -----------------------------------------------------------------------------------------

def s04(grab, i, n):
    c, k, v = cue("04", i)
    f = Frame("누굴 골라도", DRAWN)
    if k == 2:
        ground(f)
        z = (i % 50)/50
        hero(f, "giant", 760, 830, 1.35, z, 1)
        hero(f, "giant", 1160, 830, 1.35, ((i+25) % 50)/50, -1, "#ffb870")
        said(f, 960, 230, "일부러 고른 같은 캐릭터", 68, WHITE, i, c[2]+4)
        said(f, 960, 320, "누가 더 잘 쓰나", 60, G, i, c[2]+16)
        return f.im
    xs = (384, 960, 1536)
    grey = eased(ramp(i, 20, 40)) if k == 0 else 1.
    z = (i % 60)/60
    for q, who in enumerate(("giant", "ninja", "archer")):
        x = xs[q]
        lit = k == 1 and ((i-c[1])//26) % 3 == q
        panel(f, (x-250, 190, x+250, 800), NIGHT, Y if lit else GRID, 8 if lit else 5, 22)
        tone = tint(CAST[who][1], M, grey)
        hero(f, who, x-30, 700, 1.25/CAST[who][2], z, 1, tone)
        f.text(x, 750, CAST[who][0], 50, tone)
        if z > .5:
            burst(f, x+165, 480, .7, tint(CAST[who][1], M, grey), .3)
        if k == 1:
            f.text(x, 250, "같은 맛", 56, Y if lit else FAINT)
        if k == 0 and grey >= 1:
            f.text(x, 250, "탁!", 56, WHITE if z > .5 else FAINT)
    if k == 1:
        q = ((i-c[1])//26) % 3
        pointer(f, xs[q]+150, 640, 1.3)
    if k == 3:
        f.im.paste(Image.blend(f.im, Image.new(f.im.mode, f.im.size, BG), .55*ramp(i, c[3], 16)), (0, 0))
        said(f, 960, 500, "고를 까닭이 없다", 110, R, i, c[3]+8)
    return f.im


# ---- 05 · peaks and valleys ------------------------------------------------------------------------------------

def s05(grab, i, n):
    c, k, v = cue("05", i)
    f = Frame("산과 골짜기", DRAWN)
    u = .7*eased(ramp(i, 10, 60)) if k == 0 else .7
    if k >= 2:
        u = mix(.7, 1.12, eased(ramp(i, c[2]+4, 60)) if k == 2 else 1.)
    ridge(f, i, u)
    (a, b), (p, q) = tops(u)
    if k >= 1:
        said(f, a, b-56, "장점", 72, G, i, c[1]+4)
        said(f, p, q+56, "약점", 72, BLUE, i, when(c, 1, .5))
    if k == 2:
        traced(f, [(a+120, 380), (a+120, 250)], ramp(i, c[2]+6, 24), G, 13, True)
        traced(f, [(p+130, 640), (p+130, 770)], ramp(i, when(c, 2, .45), 24), BLUE, 13, True)
    if k == 3:
        said(f, 1390, 780, "둘을 함께 키운다", 84, Y, i, c[3]+4)
    return f.im


# ---- 06 · the roller -------------------------------------------------------------------------------------------

def s06(grab, i, n):
    c, k, v = cue("06", i)
    m, t, run = at("06", i)
    f = Frame("커다란 롤러", tagged(SPLATBY, run and k < 3))
    if k == 3:
        shot(f, grab("dynamo", RAISED), (86, 230, 936, 708))
        faded(f, ramp(i, when(c, 3, .35), 12), lambda: shot(f, grab("dynamo", DOWN+.06), (984, 230, 1834, 708)))
        said(f, 511, 780, "기다림", 80, BLUE, i, c[3]+4)
        said(f, 1409, 780, "한 방", 80, G, i, when(c, 3, .4))
        traced(f, [(700, 780), (1240, 780)], ramp(i, when(c, 3, .3), 20), Y, 11, True)
        return f.im
    src = grab(m, t)
    shot(f, src, B2)
    if k == 0:
        said(f, N2, 440, "스플래툰 3", 72, WHITE, i, 6)
        said(f, N2, 540, "새먼 런", 64, M, i, 12)
    elif k == 1:
        said(f, N2, 440, "들어 올린다", 68, BLUE, i, c[1]+6)
        if t >= RAISED-.03:
            ring(f, *on(FOE, B2), 92, R, ramp(i, c[2]-54, 14), 9)
            said(f, N2, 560, "적은 코앞", 72, R, i, c[2]-50)
    else:
        said(f, N2, 440, "내리친다", 68, G, i, c[2]+4)
        said(f, N2, 560, "앞이 온통", 72, Y, i, c[2]+20)
        said(f, N2, 650, "잉크", 72, Y, i, c[2]+20)
    return f.im


# ---- 07 · a gun in each hand -----------------------------------------------------------------------------------

def s07(grab, i, n):
    c, k, v = cue("07", i)
    m, t, run = at("07", i)
    f = Frame("양손에 든 총", tagged(SPLATBY, run and k < 3))
    shot(f, grab("fire", CLOSE) if k == 3 else grab(m, t), B2)
    if k == 0:
        said(f, N2, 440, "같은 사람의", 60, M, i, 6)
        said(f, N2, 530, "다른 판", 72, WHITE, i, 10)
    elif k == 1:
        said(f, N2, 440, "준비가 짧다", 68, G, i, c[1]+4)
    elif k == 2:
        said(f, N2, 440, "쏘면서", 68, WHITE, i, c[2]+4)
        said(f, N2, 530, "움직인다", 72, G, i, c[2]+10)
    else:
        a, b = on(HER, B2), on(PREY, B2)
        traced(f, [a, b], ramp(i, c[3]+8, 18), R, 9, True)
        said(f, N2, 400, "이 총은", 56, M, i, c[3]+4)
        said(f, N2, 490, "아주 짧게", 72, R, i, c[3]+10)
        said(f, N2, 580, "닿는다", 72, R, i, c[3]+10)
    return f.im


# ---- 08 · let them argue ---------------------------------------------------------------------------------------

def s08(grab, i, n):
    c, k, v = cue("08", i)
    f = Frame("의견이 갈릴 때", DRAWN)
    y = 830
    ground(f, y)
    if k < 3:
        same = k == 2
        for q, (x, face, tone) in enumerate(((560, 1, G), (1360, -1, BLUE))):
            person(f, x, y, 1.55, "point" if k == 0 else "ready", face, tone)
            a, b = joints(x, y, 1.55, "point" if k == 0 else "ready", face)["hand"]
            if q == 0 or same:
                roller(f, a, b, 1.05, face*.5)
            else:
                gun(f, a, b, 1.3, face)
        if k == 0:
            faded(f, ramp(i, 6, 10), lambda: bubble(f, (180, 210, 760, 340), (520, 420), ["롤러가 더 좋아!"], 60, WHITE, G))
            faded(f, ramp(i, when(c, 0, .5), 10), lambda: bubble(f, (1160, 210, 1740, 340), (1400, 420), ["총이 더 좋아!"], 60, WHITE, BLUE))
        elif k == 1:
            bubble(f, (180, 210, 760, 340), (520, 420), ["롤러가 더 좋아!"], 60, WHITE, G)
            bubble(f, (1160, 210, 1740, 340), (1400, 420), ["총이 더 좋아!"], 60, WHITE, BLUE)
            tick(f, 960, 270, 64, G, 18, ramp(i, c[1]+8, 18))
            said(f, 960, 740, "괜찮다", 80, G, i, c[1]+14)
        else:
            for x0, tip, tone in ((180, 520, G), (1160, 1400, BLUE)):
                bubble(f, (x0, 210, x0+580, 340), (tip, 420), ["롤러죠.", ], 60, FAINT, FAINT)
            said(f, 960, 740, "모두 롤러만?", 72, R, i, c[2]+10)
        return f.im
    f.d.rounded_rectangle((660, 200, 1260, 560), radius=18, fill=NIGHT, outline=M, width=8)
    f.line(960, 560, 960, 640, M, 14)
    z = ((i-c[3]) % 40)/40
    turn = ((i-c[3])//40) % 2
    f.d.polygon([(700, 540), (1220, 540), (1160, 480), (760, 480)], fill=DEEP)
    person(f, 820, 530, .8, "strike" if turn == 0 and z > .4 else "ready", 1, G)
    person(f, 1100, 530, .8, "strike" if turn == 1 and z > .4 else "ready", -1, BLUE)
    if z > .5:
        burst(f, 1030 if turn == 0 else 890, 400, .7, Y, i/20)
    f.text(800, 250, f"{1+((i-c[3])+40)//80}", 64, G)
    f.text(1120, 250, f"{1+(i-c[3])//80}", 64, BLUE)
    for q, (x, face, tone) in enumerate(((470, 1, G), (1450, -1, BLUE))):
        person(f, x, y, 1.55, "ready", face, tone)
        a, b = joints(x, y, 1.55, "ready", face)["hand"]
        pad(f, a+face*8, b, 1.3)
    said(f, 960, 720, "직접 겨뤄 보기", 72, Y, i, c[3]+4)
    return f.im


# ---- 09 · the loud voice ---------------------------------------------------------------------------------------

def post(f, x, y, word, tone, u=1.):
    def draw():
        panel(f, (x-150, y-48, x+150, y+48), DEEP, tone, 5, 18)
        f.dot(x-108, y, tone, 20)
        f.text(x+24, y, word, 42, WHITE)
    faded(f, u, draw)


OTHERS = {(0, 1): ("활이 좋아", G), (2, 2): ("검이 좋아", PURPLE), (1, 3): ("롤러 좋아", BLUE)}


def s09(grab, i, n):
    c, k, v = cue("09", i)
    f = Frame("커지는 목소리", DRAWN)
    if k in (0, 1, 3):
        for q in range(12):
            col, row = q % 3, q//3
            x, y = 240+330*col, 250+140*row
            u = ramp(i, 6+q*9, 8) if k == 0 else 1.
            if (col, row) in OTHERS and k == 3:
                word, tone = OTHERS[(col, row)]
                post(f, x, y, "총이 최고", Y, 1-ramp(i, c[3]+6, 12))
                post(f, x, y, word, tone, ramp(i, c[3]+18, 14))
            else:
                post(f, x, y, "총이 최고", Y if k < 3 else FAINT, u)
        person(f, 1480, 850, 1.7, "stand" if k == 0 else "think" if k == 1 else "ready", -1, G)
        if k == 1:
            faded(f, ramp(i, c[1]+4, 10), lambda: bubble(f, (1190, 200, 1790, 330), (1480, 400), ["다들 그렇구나…"], 60, WHITE, M))
        elif k == 3:
            a, b = joints(1480, 850, 1.7, "ready", -1)["hand"]
            pad(f, a-8, b, 1.4)
            said(f, 1490, 260, "직접 확인", 80, G, i, when(c, 3, .5))
        return f.im
    z = eased(ramp(i, when(c, 2, .3), 40))
    ridge(f, i, 1., cut=mix(1., .18, z))
    (a, b), _ = tops(1.)
    dashed(f, (a-190, b, a+190, 480), R, 5, 26) if z > .3 else None
    said(f, 1250, 250, "한쪽 말만 듣고 깎으면", 64, WHITE, i, c[2]+4)
    said(f, a+20, 390, "사라진 산", 60, R, i, when(c, 2, .7))
    return f.im


# ---- 10 · the dials of one attack ------------------------------------------------------------------------------

def s10(grab, i, n):
    c, k, v = cue("10", i)
    f = Frame("공격 하나의 손잡이", DRAWN)
    gy = 640
    ground(f, gy, 86, 1834)
    x = 760
    parts = (.42, .13, .45)
    z = ((i-(c[1] if k else 0)) % 110)/110
    hit = 0. if z < parts[0] else clamp((z-parts[0])/.08) if z < .6 else 1-eased((z-.6)/.4)
    if k == 2:
        hit = 1.
    hero(f, "giant", x, gy, 1.25, hit)
    if k == 0:
        chip(f, 1330, 330, "망치 한 번", 64, WHITE, "c", ramp(i, 6, 12))
    if k == 1:
        three(f, 760, 260, 1400, parts, WHITE, 26, True)
        f.line(260+1400*z, 716, 260+1400*z, 804, WHITE, 8)
    if k == 2:
        u = ramp(i, c[2]+6, 18)
        f.line(x, 690, mix(x, x+330, u), 690, Y, 9)
        f.line(mix(x, x+330, u), 668, mix(x, x+330, u), 712, Y, 9)
        said(f, x+165, 750, "닿는 거리", 56, Y, i, c[2]+10)
        ring(f, x+258, 362, 112, G, ramp(i, when(c, 2, .3), 18), 9)
        said(f, x+258, 530, "맞는 넓이", 56, G, i, when(c, 2, .3))
        traced(f, [(x+400, 380), (x+800, 380)], ramp(i, when(c, 2, .6), 20), R, 13, True)
        said(f, x+800, 310, "날려 보내는 힘", 56, R, i, when(c, 2, .6))
    if k == 3:
        words = ("준비 시간", "판정 시간", "회수 시간", "닿는 거리", "맞는 넓이", "날려 보내는 힘", "피해")
        for q, word in enumerate(words):
            col, row = q % 4, q//4
            xx, yy = 300+440*col+(220 if row else 0), 732+92*row
            last = q == 6
            faded(f, ramp(i, c[3]+2*q, 8), lambda: chip(f, xx, yy, word, 50, Y if last else M, "c", 1., .9, Y if last else GRID))
    return f.im


# ---- 11 · leave the power alone --------------------------------------------------------------------------------

OLDP, NEWP = (.3, .08, .22), (.3, .08, .5)


def s11(grab, i, n):
    c, k, v = cue("11", i)
    f = Frame("힘은 그대로", DRAWN)
    if k <= 1:
        ground(f)
        z = clamp((i % 90)/30) if k == 0 else 1.
        hero(f, "giant", 620, 830, 1.7, z)
        if k == 0 and z >= 1:
            burst(f, 1080, 560, 2.2, Y, i/24)
            person(f, 1330, 800, 1.45, "fall", -1, BLUE)
        elif k == 0:
            person(f, 1100, 830, 1.45, "ready", -1, BLUE)
        if k == 1:
            f.text(1330, 330, "피해", 72, Y)
            bar(f, 1080, 440, 500, .92, Y, 26)
            lock(f, 1330, 610, 1.5, G, 1-ramp(i, c[1]+10, 14))
        else:
            said(f, 1330, 260, "너무 세다", 80, R, i, 34)
        return f.im
    if k == 4:
        ground(f)
        hero(f, "giant", 620, 830, 1.7, 1.)
        z = eased(ramp(i, c[4]+10, 40))
        ring(f, 1010, 420, mix(220, 115, z), G, 1., 12)
        dashed(f, (788, 198, 1232, 642), FAINT, 4, 26)
        said(f, 1500, 400, "피해 그대로", 60, Y, i, c[4]+4)
        said(f, 1500, 500, "맞는 넓이 좁게", 60, G, i, c[4]+16)
        return f.im
    grow = eased(ramp(i, c[2]+10, 44)) if k == 2 else 1.
    low = tuple(mix(a, b, grow) for a, b in zip(OLDP, NEWP))
    w = 1150
    z = 0. if k == 2 else clamp((i-c[3]-4)/82)
    for q, (y, parts, word) in enumerate(((440, OLDP, "고치기 전"), (780, low, "고친 뒤"))):
        f.line(86, y+4, 700, y+4, GRID, 6)
        done = sum(parts)
        t = z*.8                                       # both run on one clock
        hit = 0. if t < parts[0] else clamp((t-parts[0])/.05) if t < parts[0]+parts[1] else 2. if t < done else 0.
        hero(f, "giant", 230, y, .84, hit)
        free = t >= done
        jab = k == 3 and t >= .7
        person(f, 600 if not jab else 420, y, .95, "strike" if jab else "ready", -1, BLUE)
        if jab and free:
            shield(f, 320, y-128, .42, G)
        elif jab:
            burst(f, 285, y-175, .65, R, i/20)
        f.text(760, y-220, word, 52, (M, WHITE)[q], "l")
        three(f, y-90, 760, w, parts, WHITE, 24, True, True)
        if k == 3:
            x = 760+w*t
            f.line(x, y-140, x, y-40, WHITE, 8)
            f.line(760+w*.7, y-132, 760+w*.7, y-48, BLUE, 5)
            if jab:
                f.text(760+w*.7, y+8, "막는다" if free else "맞는다", 56, G if free else R)
    return f.im


# ---- 12 · the giant again --------------------------------------------------------------------------------------

def s12(grab, i, n):
    c, k, v = cue("12", i)
    m, t, run = at("12", i)
    f = Frame("다시 보는 거인", tagged(ZANGBY, run))
    shot(f, grab(m, t), WIDE, CLEAN)
    if k == 1:
        a, b = on((800, 420), WIDE, CLEAN), on((1420, 420), WIDE, CLEAN)
        u = ramp(i, c[1]+6, 20)
        f.line(a[0], a[1], mix(a[0], b[0], u), a[1], R, 10)
        for x in (a[0], mix(a[0], b[0], u)):
            f.line(x, a[1]-26, x, a[1]+26, R, 10)
        chip(f, (a[0]+b[0])/2, 300, "손이 안 닿는다", 60, R, "c", ramp(i, c[1]+16, 12))
    elif k == 2 and i < spans("12")[1][1]:
        chip(f, 1330, 230, "한 걸음마다 조마조마", 56, BLUE, "c", ramp(i, c[2]+6, 12))
    elif k == 3 and t >= LEAP:
        chip(f, 1400, 240, "붙잡았다!", 84, Y, "c", 1.)
    return f.im


# ---- 13 · playing alone ----------------------------------------------------------------------------------------

def s13(grab, i, n):
    c, k, v = cue("13", i)
    m, t, run = at("13", i)
    f = Frame("혼자 하는 게임에도", tagged(SIFUBY, run and k < 2))
    if k == 2:
        src = grab("sifu", MENU)
        pic(f, src, 300, 190, 960, 630, WORDS)
        frame_box(f, (300, 190, 1260, 820), GRID, 5, 6)
        said(f, 1550, 420, "무기 내구도", 72, Y, i, c[2]+6)
        said(f, 1550, 520, "버티는 한계", 64, BLUE, i, when(c, 2, .4))
        return f.im
    shot(f, grab("sifu", 3.66) if k == 3 else grab(m, t), B2)
    if k == 0:
        said(f, N2, 480, "시푸 (Sifu)", 72, WHITE, i, 6)
    elif k == 1:
        said(f, N2, 340, "긴 막대", 72, G, i, c[1]+6)
        if t >= 4.4:
            f.text(N2, 480, "한 사람", 64, WHITE)
        if t >= 5.2:
            f.text(N2, 570, "두 사람", 64, WHITE)
    else:
        said(f, N2, 440, "지금 휘두를까,", 58, WHITE, i, c[3]+4)
        said(f, N2, 530, "아껴 둘까?", 68, Y, i, c[3]+16)
    return f.im


# ---- 14 · a few words ------------------------------------------------------------------------------------------

def s14(grab, i, n):
    c, k, v = cue("14", i)
    f = Frame("한마디 적기", DRAWN)
    ink, soft, red, blue = "#33413b", "#8b8672", "#d0563f", "#2f6f8f"
    for q, x in enumerate((110, 740)):
        def card():
            f.d.rounded_rectangle((x, 180, x+590, 850), radius=20, fill="#efe8d4")
            if q == 0:
                hammer(f, x+295, 370, 1.3, .5)
            else:
                blade(f, x+295, 320, 1.15, .7)
            f.text(x+295, 470, ("망치", "칼")[q], 56, ink)
            f.line(x+40, 520, x+550, 520, soft, 4)
        faded(f, ramp(i, 4+16*q, 12) if k == 0 else 1., card)
        if k >= 1:
            f.text(x+40, 566, "자랑", 40, soft, "l")
            if q == 0 or k == 1:
                said(f, x+295, 630, "힘이 세다", 68, ink, i, c[1]+8+24*q)
            else:
                z = ramp(i, c[2]+10, 14) if k == 2 else 1.
                if z < 1:
                    f.text(x+295, 630, "힘이 세다", 68, soft)
                    f.line(x+140, 632, x+140+310*z, 632, red, 9)
                else:
                    said(f, x+295, 630, "아주 빠르다", 68, blue, i, c[2]+26)
        if k >= 3:
            f.text(x+40, 716, "약점", 40, soft, "l")
            said(f, x+295, 780, ("느리다", "짧게 닿는다")[q], 64, red, i, c[3]+6+14*q)
        if k == 4:
            lock(f, x+530, 572, .5, "#3f7d6c", 1-ramp(i, c[4]+8+8*q, 12))
    word = ("무기 둘", "뛰어난 점", "겹치면 바꾼다", "약점도 함께", "한마디는 지킨다")[k]
    person(f, 1600, 850, 1.6, ("ready", "point", "think", "point", "cheer")[k], -1, G)
    said(f, 1600, 300, word, 64, (WHITE, G, Y, R, G)[k], i, c[k]+6)
    return f.im


# ---- 15 · let it shine -----------------------------------------------------------------------------------------

def s15(grab, i, n):
    c, k, v = cue("15", i)
    m, t, run = at("15", i)
    if k <= 1:
        f = Frame("그대로 빛나게", tagged(ZANGBY, run))
        shot(f, grab(m, t), WIDE, CLEAN)
        if k == 0:
            chip(f, 960, 230, "느린 거인을 왜 고치지 않을까?", 64, Y, "c", ramp(i, 6, 12))
        elif t >= SLAM:
            chip(f, 960, 230, "느린 걸음  →  빛나는 한 방", 68, G, "c", ramp(i, c[1]+92, 10))
        return f.im
    if k == 2:
        f = Frame("그대로 빛나게", tagged(SPLATBY, run))
        shot(f, grab("dynamo", t), (86, 230, 936, 708))
        shot(f, grab("fire", min(11.2, t+1.3)), (984, 230, 1834, 708))
        said(f, 511, 780, "느리지만 크게", 68, G, i, c[2]+6)
        said(f, 1409, 780, "짧지만 바로", 68, BLUE, i, c[2]+18)
        return f.im
    f = Frame("그대로 빛나게", DRAWN)
    ridge(f, i, 1., y=420, h=170)
    ground(f, 850)
    for q, who in enumerate(("giant", "ninja", "archer")):
        x = 460+500*q
        u = ramp(i, c[3]+6+12*q, 14)
        z = ((i+20*q) % 70)/70
        faded(f, u, lambda: hero(f, who, x, 850, .95, z if i > c[3]+50 else 0.))
    said(f, 1500, 230, "내 것 찾기", 80, Y, i, c[3]+20)
    return f.im


SCENES = {f"{q:02}": globals()[f"s{q:02}"] for q in range(1, 16)}
FOE, CLOSE, HER, PREY = (760, 600), 10.32, (900, 700), (960, 420)


def render(scene, progress, grab):
    n = length(scene)
    return SCENES[scene](grab, min(n-1, max(0, round(progress*n))), n)
