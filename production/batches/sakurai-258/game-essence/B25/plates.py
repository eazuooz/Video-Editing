"""GE25 · One way to win is about finding out, many ways are about choosing; decide the fun first, then find the balance.

Every recording plays at its own speed; where the picture stands still the heading says so. The one-eyed boss, the five
sub-weapons, the wall of weapons and the check list are our own drawings and copy no game's screen. In scene 08 the old
captions of our own Unity capture are cut away and only the two pairs of people are shown.
"""
import json
from math import cos, pi, sin
from pathlib import Path

from PIL import Image

from kit import (BG, BLUE, CREAM, DEEP, G, GRID, HAIR, M, POSES, PURPLE, R, WHITE, Y, Frame, between, blade, bow, bulb,
                 burst, chip, clamp, clock, cross, dashed, drop, eased, foe, frame_box, gait, glow, joints, mix, panel,
                 person, pic, puff, ramp, ring, shield, smooth, snowflake, splash, tick, tint, traced)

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
WOUND = (1020, 370, 1270, 590)                          # kraid: the wound on the belly
KNIFE, SHIELD = 43.8, 41.4                              # dead cells: the text of the knife, and of the shield, comes up
SHIELDBOX, KNIFEBOX = (488, 236, 1102, 650), (860, 176, 1476, 644)
EARLY, SAME = 4.37, 21.78                               # our capture: the right one is reached; both are reached
PAIRL, PAIRR = (290, 388, 890, 700), (1080, 388, 1680, 700)
BOXL, BOXR = (86, 200, 946, 647), (974, 200, 1834, 647)
COOKED = 18.2                                           # zelda: the card of the dish comes up
DISH, COAT = (540, 330, 1386, 660), (536, 330, 1396, 650)

REFERENCE_SECONDS = {s["id"]: drafted(s["cues"])[0] for s in PAIRS}
CUE_FRAMES = {}
DRAFT = {s["id"]: drafted(s["cues"])[1] for s in PAIRS}

KRAIDBY = "메트로이드 드레드   ·   LongplayArchive   ·   Nintendo"
DEADBY = "데드 셀   ·   Marrevca   ·   Motion Twin"
ZELDABY = "브레스 오브 더 와일드   ·   Archive 64   ·   Nintendo"
OURS = "얌얌코딩 유니티 시연"
DRAWN = "우리가 그린 그림"
FAINT = "#7f958c"
NIGHT = "#0c1714"
ROAD = "#4a5d55"
STEEL, PLATE = "#8fa1ac", "#5d6f7b"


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
    if s == "01":
        return [("kraid", 0, c[3], 1.6, 10.4), ("kraid", c[3], c[4], 35.2, 40.5)]
    if s == "06":                                      # the shield is read in cue 2, the knife in cue 3
        return [("dead", 0, c[2], 35.9, 40.), ("dead", c[2], c[3], SHIELD, 43.5), ("dead", c[3], c[4], KNIFE, 44.2)]
    if s == "08":                                      # the right one is reached as cue 3 begins; both in cue 5
        return [lead("range", c[3]+6, 1., EARLY, c[4], 4.7), ("range", c[4], n, max(16.1, SAME-(c[5]+30-c[4])/60), 22.2)]
    if s == "12":
        return [lead("botw", c[2]+24, 0., 2.3, c[3], 4.7), ("botw", c[3], c[4], 7.2, 11.8),
                ("cook", c[4], c[6], COOKED-(c[5]+12-c[4])/60, 20.7)]
    if s == "15":
        half = (c[1]+c[2])//2
        return [("kraid", c[1], half, 40.6, 45.), ("dead", half, c[2], 42.6, 44.2)]
    return []


def at(s, i, k=None):
    """(media, source second, still running) of one span; before and after it the nearest frame stands still."""
    table = spans(s)
    if k is None:
        k = max([0]+[j for j, r in enumerate(table) if r[1] <= i])
    m, a, b, x, end = table[k]
    b = min(b, a+max(1, round((end-x)*60)))
    return m, x+(max(a, min(b-1, i))-a)/60, a <= i < b and end > x


SOUND = {"kraid": "kraid", "botw": "botw", "cook": "cook"}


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


@smooth(-250, -390, 250, 24)
def warden(f, x, y, k=1., lid=0., dizzy=0., turn=0., c=STEEL):
    """An armoured boss with one big eye. (x, y) is between its feet; lid opens the eye."""
    d = f.d
    for s in (-1, 1):
        d.rounded_rectangle((x+k*(s*88-46), y-60*k, x+k*(s*88+46), y+6*k), radius=round(18*k), fill="#43535d")
    d.pieslice((x-200*k, y-380*k, x+200*k, y+20*k), 180, 360, fill=c)
    d.rectangle((x-200*k, y-182*k, x+200*k, y-44*k), fill=c)
    for a in (-1, 1):
        d.polygon([(x+a*146*k, y-306*k), (x+a*236*k, y-376*k), (x+a*188*k, y-232*k)], fill=CREAM)
        d.line((x+a*112*k, y-344*k, x+a*112*k, y-48*k), fill=PLATE, width=max(2, round(7*k)))
    d.line((x-198*k, y-104*k, x+198*k, y-104*k), fill=PLATE, width=max(2, round(7*k)))
    for a in (-160, -56, 56, 160):
        d.ellipse((x+(a-8)*k, y-86*k, x+(a+8)*k, y-70*k), fill=PLATE)
    ex, ey, w, h = x, y-212*k, 96*k, 66*k*clamp(lid)
    d.ellipse((ex-w-12*k, ey-78*k, ex+w+12*k, ey+78*k), fill="#33424b")
    if h > 5*k:
        d.ellipse((ex-w, ey-h, ex+w, ey+h), fill=WHITE if dizzy < .5 else "#ffd9d2")
        if dizzy < .5:
            r = min(40*k, h)
            d.ellipse((ex-34*k-r+34*k, ey-r, ex+r, ey+r), fill=R)
            r *= .45
            d.ellipse((ex-r, ey-r, ex+r, ey+r), fill=BG)
        else:
            pts = [(ex+q*1.5*k*cos(q*.5+turn), ey+q*1.1*k*sin(q*.5+turn)) for q in range(2, 32)]
            d.line(pts, fill=R, width=max(2, round(7*k)), joint="curve")
    else:
        d.line((ex-w, ey, ex+w, ey), fill=BG, width=max(3, round(9*k)))


def dizzies(f, x, y, k, i):
    for q in range(3):
        t = i/16+q*2*pi/3
        f.dot(x+120*k*cos(t), y+22*k*sin(t), Y, max(5, round(13*k)))


def fighter(f, x, y, k, pose, swing=0., face=1, tone=G, weapon="blade"):
    """Our player with a sword, or a bow."""
    person(f, x, y, k, pose, face, tone)
    a, b = joints(x, y, k, pose, face)["hand"]
    if weapon == "blade":
        t = face*mix(.35, 1.9, swing)
        blade(f, a+face*2*k+58*k*sin(t), b-58*k*cos(t), .56*k, t)
    elif weapon == "bow":
        f.d.arc((a-34*k, b-66*k, a+34*k, b+66*k), -90 if face > 0 else 90, 90 if face > 0 else 270, fill="#c08b56", width=max(3, round(9*k)))
        f.line(a, b-64*k, a-face*18*k*swing, b, CREAM, max(2, round(3*k)))
        f.line(a-face*18*k*swing, b, a, b+64*k, CREAM, max(2, round(3*k)))


def arrow(f, x, y, k=1., t=0.):
    a, b = cos(t), sin(t)
    f.line(x-70*k*a, y-70*k*b, x, y, CREAM, max(3, round(7*k)))
    f.d.polygon([(x+26*k*a, y+26*k*b), (x-12*k*b, y+12*k*a), (x+12*k*b, y-12*k*a)], fill=Y)


def ground(f, y=830, x0=86, x1=1834):
    f.line(x0, y+4, x1, y+4, GRID, 6)


def icon(f, kind, x, y, k=1.):
    """A sub-weapon or a weapon as a sign."""
    d = f.d
    if kind == "knife":
        blade(f, x, y+8*k, .62*k, .7)
    elif kind == "axe":
        d.line((x-36*k, y+60*k, x+28*k, y-54*k), fill="#a7774c", width=max(3, round(13*k)))
        d.polygon([(x+q*k, y+e*k) for q, e in ((4, -58), (30, -74), (50, -92), (68, -66), (74, -38), (68, -10), (44, -18), (24, -24))], fill=STEEL)
        d.line([(x+q*k, y+e*k) for q, e in ((50, -92), (68, -66), (74, -38), (68, -10))], fill=WHITE, width=max(2, round(6*k)), joint="curve")
    elif kind == "water":
        d.rounded_rectangle((x-14*k, y-66*k, x+14*k, y-26*k), radius=round(5*k), fill="#d9c7a0")
        d.ellipse((x-46*k, y-34*k, x+46*k, y+58*k), fill="#dff1ff")
        d.pieslice((x-38*k, y-26*k, x+38*k, y+50*k), -10, 190, fill=BLUE)
    elif kind == "cross":
        d.rounded_rectangle((x-13*k, y-66*k, x+13*k, y+66*k), radius=round(6*k), fill=Y)
        d.rounded_rectangle((x-46*k, y-36*k, x+46*k, y-10*k), radius=round(6*k), fill=Y)
    elif kind == "watch":
        d.rectangle((x-9*k, y-70*k, x+9*k, y-48*k), fill=STEEL)
        clock(f, x, y, 50*k, .3, WHITE)
    elif kind == "sword":
        blade(f, x, y, .6*k, 0.)
    elif kind == "shield":
        shield(f, x, y, .56*k, BLUE)
    elif kind == "bow":
        d.arc((x-40*k, y-62*k, x+40*k, y+62*k), -90, 90, fill="#c08b56", width=max(3, round(10*k)))
        f.line(x, y-60*k, x, y+60*k, CREAM, max(2, round(4*k)))
        arrow(f, x+40*k, y, .9*k)
    elif kind == "spear":
        d.line((x-44*k, y+58*k, x+34*k, y-42*k), fill="#a7774c", width=max(3, round(10*k)))
        d.polygon([(x+54*k, y-68*k), (x+18*k, y-46*k), (x+42*k, y-26*k)], fill=STEEL)
    elif kind == "staff":
        d.line((x-22*k, y+62*k, x+10*k, y-40*k), fill="#a7774c", width=max(3, round(11*k)))
        glow(f, x+14*k, y-50*k, 34*k, PURPLE, 1.)
        d.ellipse((x-6*k, y-70*k, x+34*k, y-30*k), fill=PURPLE)
    elif kind == "run":
        person(f, x, y+66*k, .5*k, gait(.2, 46, 8), 1, G)
    elif kind == "eye":
        d.ellipse((x-62*k, y-40*k, x+62*k, y+40*k), fill=WHITE)
        d.ellipse((x-27*k, y-27*k, x+27*k, y+27*k), fill=R)
        d.ellipse((x-12*k, y-12*k, x+12*k, y+12*k), fill=BG)
    elif kind == "stun":
        pts = [(x+q*1.6*k*cos(q*.5), y+q*1.6*k*sin(q*.5)) for q in range(2, 32)]
        d.line(pts, fill=Y, width=max(3, round(9*k)), joint="curve")


STEPS = (("eye", "눈"), ("stun", "멈춤"), ("sword", "베기"))


def tile(f, x, y, kind, word, tone, u=1., w=220, h=170, size=44):
    """A card with a sign and a word."""
    if u <= 0:
        return
    keep = f.im.copy() if u < 1 else None
    panel(f, (x-w/2, y-h/2, x+w/2, y+h/2), DEEP, tone, 5, 18)
    icon(f, kind, x, y-.2*h, .6*h/170)
    f.text(x, y+h/2-round(size*.86), word, size, WHITE)
    if keep is not None:
        blended(f, keep, u)


def dial(f, y, u, tone=Y, x0=460, x1=1460):
    """The slider between deciding and leaving open."""
    f.line(x0, y, x1, y, GRID, 18)
    f.dot(mix(x0, x1, u), y, tone, 34)
    f.text(x0-46, y, "정한다", 50, G, "r")
    f.text(x1+46, y, "맡긴다", 50, BLUE, "l")


# ---- 01 · hit it here ------------------------------------------------------------------------------------------

def s01(grab, i, n):
    c, k, v = cue("01", i)
    if k <= 3:
        m, t, run = at("01", i)
        f = Frame("약점이 보인다", tagged(KRAIDBY, run))
        src = grab(m, t)
        shot(f, src, B2)
        u = ramp(i, 14, 14)
        a, b, x, y = area(WOUND, B2)
        ring(f, (a+x)/2, (b+y)/2, 92, Y, u, 7)
        if u >= 1:
            pic(f, src, N2-190, 230, 380, 334, WOUND)
            frame_box(f, (N2-190, 230, N2+190, 564), Y, 5, 8)
        if k <= 1:
            said(f, N2, 640, "보랏빛 상처", 52, PURPLE, i, 20)
            said(f, N2, 720, "맞으면 번쩍", 56, WHITE, i, c[1]+4)
        elif k == 2:
            said(f, N2, 670, "“여기야!”", 72, Y, i, c[2]+4)
        else:
            said(f, N2, 640, "보스", 46, M, i, c[3]+4)
            said(f, N2, 720, "크레이드", 72, R, i, c[3]+8)
        return f.im
    f = Frame("하나일까, 여럿일까", DRAWN)
    y = 800
    for q in range(2):
        a = 86+930*q
        tone = (G, BLUE)[q]
        f.d.rounded_rectangle((a, 190, a+818, 860), radius=22, fill=NIGHT, outline=tone, width=6)
        warden(f, a+610, y, .82, 1. if q == 0 else .8)
        person(f, a+130, y, 1.05, "stand", 1, tone)
        z = ramp(i, c[4]+10, 34)
        if q == 0:
            traced(f, [(a+200, y-150), (a+470, y-172)], z, G, 12, True)
        else:
            for w, e in ((-190, -330), (-40, -190), (90, -50)):
                traced(f, bow((a+200, y-150), (a+440, y+e+10), w*.3), z, BLUE, 11, True)
        if k >= 6:
            said(f, a+300, 256, ("알아내는 재미", "고르는 재미")[q], 60, tone, i, when(c, 6, (0., .3)[q])+4)
        else:
            f.text(a+300, 256, ("방법이 하나", "방법이 여럿")[q], 56, tone)
    if k == 5:
        chip(f, 960, 370, "어떤 재미를 줄까?", 60, Y, "c", ramp(i, c[5]+6, 14), .92, Y)
    return f.im


# ---- 02 · the one way -------------------------------------------------------------------------------------------

def s02(grab, i, n):
    c, k, v = cue("02", i)
    f = Frame("정해진 공략", DRAWN)
    y, bx = 760, 1290
    ground(f, y)
    lid, dizzy = .0, 0.
    if k == 0:
        lid = eased(ramp(i, 20, 18))*(1-ramp(i, c[1]-14, 12))
    if k == 2:
        lid = eased(ramp(i, c[2]+6, 16))
        dizzy = 1. if i >= when(c, 2, .55) else 0.
    if k >= 3:
        lid, dizzy = 1., 1.
    warden(f, bx, y, 1.35, lid, dizzy, i/12)
    if dizzy:
        dizzies(f, bx, y-560, 1.3, i)
    if k == 0:
        fighter(f, 520, y, 1.3, "ready")
        said(f, 520, 300, "외눈 보스", 72, WHITE, i, 24)
    elif k == 1:
        z = ((i-c[1]) % 56)/56
        go = sin(pi*min(1., z*1.3))
        fighter(f, mix(640, 890, go), y, 1.3, "strike" if .2 < z < .55 else "ready" if z < .2 else "back", clamp(z*3))
        if .3 < z < .55:
            burst(f, 1010, y-250, 1., M, i/20)
        said(f, 520, 300, "팅!", 96, R, i, c[1]+18)
    elif k == 2:
        hit = when(c, 2, .55)
        z = clamp((i-(hit-16))/16)
        fighter(f, 520, y, 1.3, "point", 1. if i < hit-16 else 0., weapon="bow")
        a, b = joints(520, y, 1.3, "point")["hand"]
        if z < 1:
            arrow(f, mix(a+20, bx-60, z), mix(b, y-286, z)-60*sin(pi*z), 1.3, -.1)
        else:
            burst(f, bx, y-286, 1.3*(1-ramp(i, hit+10, 14))+.01, Y, i/20)
            said(f, 520, 300, "멈췄다!", 84, Y, i, hit+4)
    else:
        z = eased(ramp(i, c[3]+4, 26)) if k == 3 else 1.
        s = clamp((i-(c[3]+30))/12) if k == 3 else 1.
        fighter(f, mix(520, 930, z), y, 1.3, "strike" if z > .8 else gait(i/24, 46, 8), s)
        if k == 3 and 0 < s:
            burst(f, 1100, y-260, 1.3, Y, i/18)
            said(f, 520, 300, "지금!", 90, G, i, c[3]+30)
        if k == 4:
            said(f, 520, 262, "필수 전략", 84, Y, i, c[4]+6)
            said(f, 520, 346, "Mandatory Strategy", 46, M, i, c[4]+12)
    for q, (kind, word) in enumerate(STEPS):
        lit = (k >= 2 and q == 0) or (dizzy and q == 1) or (k >= 3 and q == 2)
        x = 250+q*290
        if k >= 2:
            u = ramp(i, (c[2]+6, when(c, 2, .55), c[3]+20)[q], 12)
            if u > 0:
                f.text(x, 846, f"{q+1}  {word}", 54, Y if lit else M)
                if q:
                    f.arrow(x-186, 846, x-112, 846, Y, 7)
    return f.im


# ---- 03 · finding out ------------------------------------------------------------------------------------------

def s03(grab, i, n):
    c, k, v = cue("03", i)
    f = Frame("알아내는 재미", DRAWN)
    y, bx = 830, 1400
    if k <= 2:
        ground(f, y)
        lid = .5-.5*cos(i/22) if k else 0.
        warden(f, bx, y, 1.35, lid if k else max(0., .5-.5*cos(i/30)))
        if k == 0:
            z = ((i % 50)/50)
            go = sin(pi*min(1., z*1.3))
            fighter(f, mix(620, 980, go), y, 1.35, "strike" if .2 < z < .5 else "back" if z >= .5 else "ready", clamp(z*3))
            if .3 < z < .5:
                burst(f, 1110, y-250, 1., M, i/20)
            for q in range(min(5, 1+i//50)):
                cross(f, 330+110*q, 300, 34, R, 13)
        else:
            on_ = i >= when(c, 1, .5)
            fighter(f, 640, y, 1.35, "cheer" if k == 2 and v > .3 else "stand", .1)
            a, b = joints(640, y, 1.35, "stand")["head"]
            dashed(f, (bx-170, y-392, bx+170, y-180), Y, 6, 30)
            if on_:
                glow(f, a, b-190, 130, Y, ramp(i, when(c, 1, .5), 12))
                bulb(f, a, b-170, 1.2, 1.)
                said(f, 300, 330, "아하!", 100, Y, i, when(c, 1, .5)+4)
            else:
                f.text(a, b-160, "?", 120, M)
            if k == 2:
                for q, (kind, word) in enumerate(STEPS):
                    said(f, 300, 470+76*q, f"{q+1}  {word}", 60, WHITE, i, c[2]+6+16*q)
        return f.im
    warden(f, 1420, y, 1.35, .8)
    ground(f, y)
    person(f, 230, y, 1.35, "point", 1, PURPLE)
    f.text(250, 380, "만든 사람", 46, PURPLE)
    for q, (kind, word) in enumerate(STEPS):
        z = eased(ramp(i, c[3]+10+q*26, 30))
        if z > 0:
            tile(f, mix(330, 570+q*205, z), mix(600, 470-q*30, z), kind, word, Y, min(1., z*2), 184, 168, 42)
    if k == 3:
        said(f, 800, 250, "보스 = 튜토리얼", 76, Y, i, when(c, 3, .4))
    else:
        for q, word in enumerate(("언제", "무엇을", "어떻게")):
            said(f, 570+q*205, 640-q*30, word, 46, G, i, c[4]+6+q*20)
        said(f, 800, 250, "공들여 놓은 깨달음", 72, G, i, c[4]+6)
    return f.im


# ---- 04 · the same answer again --------------------------------------------------------------------------------

def s04(grab, i, n):
    c, k, v = cue("04", i)
    f = Frame("두 번째부터는", DRAWN)
    rows = 1 if k == 0 else 1+(i >= c[1]+4)+(i >= when(c, 1, .5))
    for r in range(3):
        y = 262+r*206
        shown = r < rows
        f.text(126, y, f"{r+1}번째", 54, (Y, M, M)[r] if shown else GRID, "l")
        for q, (kind, word) in enumerate(STEPS):
            x = 470+q*280
            u = 1. if r == 0 else ramp(i, (c[1]+4, when(c, 1, .5))[r-1]+q*16, 8) if k >= 1 else 0.
            tile(f, x, y, kind, word, Y if r == 0 else M, u)
            if q and u >= 1:
                f.arrow(x-164, y, x-122, y, Y if r == 0 else M, 6)
    x = 1560
    if k == 0:
        person(f, x, 830, 1.6, "cheer" if v < .5 else "stand", -1, G)
    elif k == 1:
        person(f, x, 830, 1.6, "stand", -1, G)
    elif k == 2:
        person(f, x, 830, 1.6, "think", -1, G)
        for r in (1, 2):
            tick(f, 1210, 262+r*206, 34, R, 14, ramp(i, c[2]+6+r*12, 12))
        said(f, x, 300, "또?", 110, R, i, c[2]+8)
    else:
        z = ((i-c[3]) % 60)/60
        person(f, x+30, 830, 1.6, "strike" if z < .4 else "back", -1, G)
        a, b = joints(x+30, 830, 1.6, "strike", -1)["hand"]
        icon(f, "axe", a-20, b-30, 1.1)
        if z < .4:
            burst(f, a-120, b-20, .8, M, i/20)
        said(f, x, 300, "안 통한다", 76, R, i, c[3]+10)
    return f.im


# ---- 05 · what to bring ---------------------------------------------------------------------------------------

FIVE = (("knife", "던지는 칼"), ("axe", "도끼"), ("water", "성수"), ("cross", "십자가"), ("watch", "시계"))


def s05(grab, i, n):
    c, k, v = cue("05", i)
    f = Frame("무엇을 들고 갈까", DRAWN)
    marks = (c[2]+4, when(c, 2, .35), when(c, 2, .6), c[3]+4, when(c, 3, .5))
    y = mix(430, 376, eased(ramp(i, c[4], 20))) if k >= 4 else 430
    if k == 0:
        for q, (word, tone) in enumerate((("정해 둔다", G), ("풀어 준다", BLUE))):
            f.text(500+920*q, 262, word, 72, tone)
        warden(f, 500, 800, .95, .8)
        person(f, 1420, 830, 1.25, "think", 1, BLUE)
        for q, (kind, word) in enumerate(FIVE):
            t = -pi/2+(q-2)*.62
            icon(f, kind, 1420+330*cos(t), 640+230*sin(t), 1.)
        dashed(f, (120, 200, 880, 850), GRID, 4, 28)
        frame_box(f, (1000, 200, 1834, 850), BLUE, 6, 20)
        return f.im
    f.text(960, 212, "악마성 드라큘라 (1986)   ·   보조 무기", 50, M)
    held = None
    if k >= 4:
        held = int((i-c[4])/70) % 5 if k == 4 else 3
    for q, (kind, word) in enumerate(FIVE):
        x = 260+350*q
        u = ramp(i, marks[q], 12)
        panel(f, (x-155, y-120, x+155, y+140), NIGHT, Y if q == held else GRID, 7 if q == held else 4, 20)
        if u <= 0:
            f.text(x, y, "?", 100, GRID)
            continue
        dx = 0
        if q == 0 and k == 2:
            dx = 30*sin((i-marks[0])/9)
        if q == 3 and k == 3:
            dx = 60*sin((i-marks[3])/16)
        icon(f, kind, x+dx, y-20, 1.15)
        f.text(x, y+100, word, 44, WHITE)
        if q == 2 and k == 2:
            burst(f, x+70, y+40, .4, R, i/14)
        if q == 4 and k == 3:
            ring(f, x, y-20, 60+60*((i % 50)/50), BLUE, 1., 5)
    if k >= 4:
        base = 830
        person(f, 960, base, 1.12, "point", 1, BLUE)
        a, b = joints(960, base, 1.12, "point")["hand"]
        icon(f, FIVE[held][0], a+70, b-20, 1.15)
        frame_box(f, (a, b-110, a+140, b+80), Y, 6, 14)
        if k == 4:
            said(f, 480, 680, "한 번에 하나", 76, Y, i, c[4]+6)
        else:
            said(f, 480, 640, "들고 간 것이", 60, WHITE, i, c[5]+4)
            said(f, 480, 730, "내 전략", 88, Y, i, c[5]+14)
    elif k == 1:
        said(f, 960, 710, "다섯 가지", 84, Y, i, when(c, 1, .5))
    return f.im


# ---- 06 · a shield or a knife ---------------------------------------------------------------------------------

def s06(grab, i, n):
    c, k, v = cue("06", i)
    if k <= 3:
        m, t, run = at("06", i)
        f = Frame("방패냐 칼이냐", tagged(DEADBY, run))
        src = grab(m, t)
        shot(f, src, B2)
        if k == 0:
            said(f, N2, 470, "무엇을", 56, WHITE, i, 10)
            said(f, N2, 550, "고를까?", 72, Y, i, 16)
        elif k == 1:
            icon(f, "shield", N2-100, 480, 1.6)
            icon(f, "knife", N2+100, 480, 1.6)
            said(f, N2-100, 630, "방패", 50, G, i, c[1]+4)
            said(f, N2+100, 630, "칼", 50, R, i, when(c, 1, .4))
        else:
            q = 0 if t < 43.6 else 1
            tone = (G, R)[q]
            box = (SHIELDBOX, KNIFEBOX)[q]
            frame_box(f, area(box, B2, grow=3), tone, 5, 6)
            icon(f, ("shield", "knife")[q], N2, 316, 1.6)
            f.text(N2, 500, ("방패", "던지는 칼")[q], 64, tone)
            lines = (("가까운 공격을", "받아치면", "보호막"), ("가장 가까운", "적에게", "알아서 간다"))[q]
            for e, s in enumerate(lines):
                f.text(N2, 600+70*e, s, 48 if e < 2 else 58, WHITE if e < 2 else Y)
        return f.im
    f = Frame("내 솜씨와 적을 함께 본다", DRAWN)
    y = 800
    for q in range(2):
        a = 86+930*q
        tone = (G, R)[q]
        lit = k == 6 or k == 4+q
        f.d.rounded_rectangle((a, 190, a+818, 860), radius=22, fill=NIGHT, outline=tone if lit else GRID, width=7 if lit else 4)
        f.text(a+409, 250, ("가까이서 받아친다", "떨어져서 던진다")[q], 58, tone if lit else FAINT)
        f.line(a+30, y+4, a+788, y+4, ROAD, 10)
        z = (i % 70)/70
        if q == 0:
            foe(f, a+560-70*sin(pi*clamp(z*2)), y-100, 1.4, PURPLE, i/7)
            person(f, a+250, y, 1.5, "ready", 1, G)
            h = joints(a+250, y, 1.5, "ready")["hand"]
            shield(f, h[0]+34, h[1]-10, .72, BLUE)
            if .2 < z < .6:
                ring(f, a+270, y-190, 215, BLUE, 1., 8)
        else:
            foe(f, a+680, y-84, 1.15, PURPLE, i/7)
            person(f, a+150, y, 1.5, "strike" if z < .3 else "ready", 1, G)
            if .15 < z < .8:
                w = (z-.15)/.65
                blade(f, a+260+340*w, y-190+40*w, .5, pi/2+.1)
    if k == 6:
        chip(f, 960, 420, "솜씨 + 적 = 선택", 60, Y, "c", ramp(i, c[6]+6, 14), .95, Y)
    return f.im


# ---- 07 · one weapon for everything ----------------------------------------------------------------------------

TEN = ("sword", "axe", "bow", "spear", "knife", "shield", "water", "cross", "staff", "watch")


def s07(grab, i, n):
    c, k, v = cue("07", i)
    f = Frame("만능 무기", DRAWN)
    dust = eased(ramp(i, c[3]+4, 60)) if k == 3 else 1. if k == 4 else 0.
    for q, kind in enumerate(TEN):
        x, y = 200+170*(q % 5), 300+230*(q//5)
        star = q == 0 and k >= 1
        panel(f, (x-76, y-100, x+76, y+100), NIGHT, Y if star else GRID, 7 if star else 4, 16)
        if star:
            glow(f, x, y, 90, Y, .5+.3*sin(i/12))
        icon(f, kind, x, y, .92)
        if q and dust > 0:
            shade_box = (x-72, y-96, x+72, y+96)
            keep = f.im.crop(shade_box)
            f.im.paste(Image.blend(keep, Image.new("RGB", keep.size, "#4b524e"), .62*dust), shade_box[:2])
            for e in range(5):
                f.dot(x-50+25*e, y+70-14*((e*7+q) % 3), M if dust > .5 else GRID, 7)
    y = 830
    f.line(1010, y+4, 1834, y+4, GRID, 6)
    if k == 0:
        person(f, 1420, y, 1.7, "think", -1, G)
        said(f, 1420, 280, "열 배?", 100, Y, i, when(c, 0, .5))
    else:
        turn = (i-c[1])//64
        z = ((i-c[1]) % 64)/64
        kind = turn % 3
        fighter(f, 1200, y, 1.5, "strike" if .35 < z < .7 else "ready", clamp((z-.35)*6))
        if z < .5:
            foe(f, mix(1760, 1560, z*2), y-80*(1, .8, 1.25)[kind]*1.1, 1.1*(1, .8, 1.25)[kind], (PURPLE, R, BLUE)[kind], i/6)
        elif z < .8:
            burst(f, 1560, y-120, 1.2, Y, i/20)
        if k in (1, 2):
            said(f, 1420, 280, ("하나로 다 이긴다", "누가 와도 그것만")[k-1], 64, Y, i, c[k]+6)
        elif k == 3:
            said(f, 1420, 280, "아홉은 그대로", 64, M, i, c[3]+6)
        else:
            said(f, 1420, 256, "지배 전략", 88, Y, i, c[4]+4)
            said(f, 1420, 342, "Dominant Strategy", 48, M, i, c[4]+10)
    return f.im


# ---- 08 · all the same ----------------------------------------------------------------------------------------

def s08(grab, i, n):
    c, k, v = cue("08", i)
    m, t, run = at("08", i)
    f = Frame("똑같이 맞추면", f"{OURS}   ·   {'1배속' if run else '정지 화면'}")
    src = grab(m, t)
    for q, (box, crop) in enumerate(((BOXL, PAIRL), (BOXR, PAIRR))):
        pic(f, src, box[0], box[1], box[2]-box[0], box[3]-box[1], crop)
        frame_box(f, box, (G, Y)[q], 6, 10)
    same = k >= 4
    for q, x in enumerate((516, 1404)):
        tone = (G, Y)[q]
        long = q and not same
        slow = q and not same
        if k >= 1:
            f.text(x-330, 704, "닿는 거리", 40, M, "l")
            f.d.rounded_rectangle((x-110, 690, x-110+(380 if long else 190), 718), radius=12, fill=tone)
        if k >= 2:
            f.text(x-330, 766, "기다리는 시간", 40, M, "l")
            f.d.rounded_rectangle((x-60, 752, x-60+(390 if slow else 176), 780), radius=12, fill=R)
    if k == 0:
        said(f, 960, 770, "모두 똑같이?", 76, Y, i, 12)
    elif k == 3:
        chip(f, 1620, 246, "먼저 파고들었다", 50, R, "c", ramp(i, c[3]+6, 10), .86)
    elif k == 4:
        said(f, 960, 846, "이제 둘이 같다", 60, WHITE, i, c[4]+6)
    elif k >= 5:
        if t >= SAME:
            for x in (760, 1648):
                chip(f, x, 246, "같은 순간", 50, R, "c", 1., .86)
        said(f, 960, 846, "골라도 달라지는 것이 없다" if k == 6 else "결과도 같다", 60, Y, i, c[k]+30 if k == 5 else c[k]+6)
    return f.im


# ---- 09 · winning without looking ------------------------------------------------------------------------------

def s09(grab, i, n):
    c, k, v = cue("09", i)
    f = Frame("아무렇게나 이긴다면", DRAWN)
    y, bx = 830, 1390
    ground(f, y)
    lid = max(0., sin(i/34))
    warden(f, bx+(8*sin(i*1.3) if i % 40 < 12 else 0), y, 1.35, lid)
    look = -1 if k >= 1 else 1
    z = (i % 40)/40
    if k <= 1 or k == 3:
        fighter(f, 960, y, 1.35, "strike" if z < .4 else "ready", clamp(z*4), 1)
        if z < .35:
            burst(f, 1130, y-250, 1.1, Y, i/18)
    if k == 0:
        said(f, 440, 330, "아무 때나", 72, WHITE, i, 10)
        said(f, 440, 430, "이긴다", 92, Y, i, 30)
    elif k == 1:
        dashed(f, (bx-170, y-392, bx+170, y-180), M, 5, 30)
        said(f, 440, 520, "안 봐도 된다", 60, R, i, c[1]+8)
        said(f, 440, 380, "눈을 떴나?", 72, M, i, c[1]+4)
        cross(f, 440, 380, 70*ramp(i, when(c, 1, .5), 14)+.01, R, 14)
    elif k == 2:
        slack = eased(ramp(i, when(c, 2, .35), 50))
        person(f, 520, y, 1.35, "back" if slack < .6 else "stand", -1 if slack < .6 else 1, G)
        a, b = joints(520, y, 1.35, "ready", 1)["hand"]
        traced(f, bow((a, b), (bx-270, y-190), -200*slack), 1., Y if slack < .5 else M, 11)
        said(f, 480, 330, "밀고 당기기" if slack < .5 else "느슨하다", 76, Y if slack < .5 else M, i, c[2]+4)
    else:
        said(f, 440, 330, "시원하다", 76, G, i, c[3]+4)
        said(f, 440, 430, "그런데 싱겁다", 68, R, i, when(c, 3, .5))
    return f.im


# ---- 10 · side by side ----------------------------------------------------------------------------------------

def s10(grab, i, n):
    c, k, v = cue("10", i)
    f = Frame("나란히 놓기", DRAWN)
    f.text(830, 226, "커지는 재미", 50, M)
    f.text(1470, 226, "조심할 것", 50, M)
    for q in range(2):
        y = 410+q*270
        tone = (G, BLUE)[q]
        lit = k in (0, 5) or k in ((1, 2), (3, 4))[q]
        panel(f, (86, y-120, 1834, y+120), DEEP if lit else NIGHT, tone if lit else GRID, 7 if lit else 4, 22)
        f.text(320, y, ("방법이 하나", "방법이 여럿")[q], 60, tone)
        u, w = ramp(i, c[1+2*q]+6, 14), ramp(i, c[2+2*q]+6, 14)
        if u > 0:
            keep = f.im.copy()
            bulb(f, 640, y+10, .8, 1.) if q == 0 else shield(f, 640, y, .56, BLUE)
            f.text(900, y, ("알아내기", "고르기")[q], 68, WHITE)
            blended(f, keep, u)
        if w > 0:
            keep = f.im.copy()
            f.text(1470, y, ("숙제 같은 되풀이", "느슨한 싸움")[q], 56, R)
            blended(f, keep, w)
    if k == 5:
        chip(f, 960, 545, "어느 쪽도 틀리지 않다", 56, Y, "c", ramp(i, c[5]+6, 14), .96, Y)
    return f.im


# ---- 11 · one door, then two paths -----------------------------------------------------------------------------

def s11(grab, i, n):
    c, k, v = cue("11", i)
    f = Frame("섞어 쓰기", DRAWN)
    door = (560, 520)
    ends = ((1290, 330), (1290, 710))
    if k == 0:
        for q, (word, tone) in enumerate((("알아내기", G), ("고르기", BLUE))):
            x = mix(400+1120*q, 760+400*q, eased(ramp(i, 16, 50)))
            f.d.ellipse((x-230, 290, x+230, 750), outline=tone, width=12)
            f.text(x+(-80 if q == 0 else 80), 520, word, 60, tone)
        return f.im
    lid = eased(ramp(i, c[1]+4, 16))
    hit = when(c, 1, .5)
    dizzy = 1. if i >= hit else 0.
    if k == 1:
        y = 830
        ground(f, y)
        warden(f, 1330, y, 1.35, lid, dizzy, i/12)
        z = clamp((i-(hit-16))/16)
        fighter(f, 470, y, 1.35, "point", 1. if i < hit-16 else 0., weapon="bow")
        a, b = joints(470, y, 1.35, "point")["hand"]
        if z < 1:
            arrow(f, mix(a+20, 1270, z), mix(b, y-286, z)-60*sin(pi*z), 1.3, -.1)
        else:
            dizzies(f, 1330, y-560, 1.2, i)
            said(f, 520, 290, "여기까지는 하나", 72, G, i, hit+6)
        return f.im
    f.text(300, 250, "모두가 알아낸다", 50, G)
    tile(f, 200, 520, "eye", "눈", G, 1., 210, 190)
    f.arrow(312, 520, 360, 520, G, 9)
    tile(f, 480, 520, "stun", "멈춤", G, 1., 210, 190)
    for q, (kind, word, sub) in enumerate((("sword", "다가가 크게 벤다", "많이 깎지만 위험하다"), ("bow", "멀리서 한 발 더", "적게 깎지만 안전하다"))):
        x, y = ends[q]
        z = ramp(i, c[2]+8+q*14, 26)
        traced(f, [(600, 520), (760, 520), (840, y), (900, y)], z, BLUE, 11, True)
        u = ramp(i, c[3]+4+round(q*.5*(c[4]-c[3])), 14) if k >= 3 else 0.
        panel(f, (930, y-140, 1834, y+140), DEEP if u else NIGHT, BLUE if u else GRID, 6, 22)
        if u > 0:
            keep = f.im.copy()
            icon(f, kind, 1060, y, 1.5)
            f.text(1470, y-36, word, 60, WHITE)
            f.text(1470, y+48, sub, 44, (R, G)[q])
            blended(f, keep, u)
        elif z >= 1:
            f.text(1380, y, "?", 120, BLUE)
    if k == 2:
        said(f, 1380, 520, "여기서부터 고른다", 54, BLUE, i, when(c, 2, .4))
    elif k == 4:
        said(f, 380, 720, "문은 하나", 64, G, i, c[4]+4)
        said(f, 380, 806, "길은 둘", 64, BLUE, i, when(c, 4, .5))
    return f.im


# ---- 12 · without the proper clothes ---------------------------------------------------------------------------

def s12(grab, i, n):
    c, k, v = cue("12", i)
    if k <= 5:
        m, t, run = at("12", i)
        f = Frame("옷도 없이 용케", tagged(ZELDABY, run))
        src = grab(m, t)
        shot(f, src, B2)
        if k == 0:
            said(f, N2, 460, "브레스 오브", 60, WHITE, i, 10); said(f, N2, 540, "더 와일드", 60, WHITE, i, 14)
        elif k == 1:
            snowflake(f, N2, 380, 90, turn=i/60)
            said(f, N2, 560, "눈 덮인 산", 58, BLUE, i, c[1]+4)
        elif k == 2:
            for q, s in enumerate(("“제대로 된", "옷도 없이", "용케 왔구나”")):
                said(f, N2, 420+80*q, s, 54, Y, i, c[2]+6+q*8)
        elif k == 3:
            if .45 < t-7.2 < 4.4:
                frame_box(f, area(COAT, B2, grow=4), Y, 5, 8)
            said(f, N2, 440, "방한복", 80, Y, i, c[3]+20)
            said(f, N2, 540, "추위에 견딘다", 48, WHITE, i, c[3]+28)
        else:
            aside(f, 210, "노인을 만나기 전", 40, FAINT)
            if k == 4:
                said(f, N2, 440, "옷 말고도", 56, WHITE, i, c[4]+6)
                said(f, N2, 530, "길이 있다", 68, G, i, c[4]+14)
            else:
                if t >= COOKED+.15:
                    frame_box(f, area(DISH, B2, grow=4), G, 5, 8)
                said(f, N2, 420, "매운 고추 볶음", 50, R, i, c[5]+4)
                said(f, N2, 540, "5분", 110, G, i, c[5]+18)
                said(f, N2, 650, "추위에 견딘다", 48, WHITE, i, c[5]+18)
        return f.im
    f = Frame("추위는 하나, 길은 여럿", DRAWN)
    f.d.rounded_rectangle((830, 200, 1090, 850), radius=30, fill="#24465c", outline=BLUE, width=8)
    for q in range(3):
        snowflake(f, 960, 310+190*q, 62, turn=i/70+q)
    for q, (word, tone) in enumerate((("방한복", Y), ("매운 음식", R))):
        y = 480 if q == 0 else 810
        z = eased(ramp(i, c[6]+8+q*16, 50))
        x = mix(430, 1560, z)
        f.line(86, y+4, 1834, y+4, tint(ROAD, tone, .4), 9)
        if 780 < x < 1140:
            glow(f, x, y-110, 150, tone, .8)
        person(f, x, y, 1.02, gait(i/26, 40, 6) if z < 1 else "cheer", 1, tone if q == 0 else G)
        f.text(200, y-230, word, 50, tone)
    return f.im


# ---- 13 · a place of our own -----------------------------------------------------------------------------------

def piece(f, x, y, s, kind, c):
    """A puzzle piece with a round or a square knob at the left."""
    f.d.rounded_rectangle((x-s, y-s, x+s, y+s), radius=16, fill=c)
    if kind == "round":
        f.d.ellipse((x-s-78, y-46, x-s+14, y+46), fill=c)
    else:
        f.d.rectangle((x-s-70, y-40, x-s+6, y+40), fill=c)


def s13(grab, i, n):
    c, k, v = cue("13", i)
    f = Frame("우리 게임의 자리", DRAWN)
    if k == 3:
        u = .5+.42*cos((i-c[3])/20)*(1-eased(clamp((i-c[3])/max(1, n-c[3]-24)))) + .08
        person(f, 960, 830, 1.35, "point" if v < .7 else "cheer", 1, G)
        dial(f, 330, u)
        said(f, 960, 230, "우리 게임에서는 어디쯤?", 60, Y, i, c[3]+4)
        return f.im
    y = 540
    f.d.rounded_rectangle((250, 290, 820, 790), radius=24, fill=DEEP, outline=G, width=7)
    f.text(535, 240, "우리 게임", 54, G)
    cut = eased(ramp(i, when(c, 2, .35), 30)) if k == 2 else 0.
    f.d.rectangle((742, y-40, 828, y+40), fill=BG)
    f.line(742, y-40, 742, y+40, G, 6)
    f.line(742, y-40, 820, y-40, G, 6)
    f.line(742, y+40, 820, y+40, G, 6)
    f.text(1450, 240, "잘된 게임", 54, BLUE)
    if k == 0:
        x = 1450
        said(f, 960, 850, "그대로 가져올까?", 60, Y, i, when(c, 0, .4))
    elif k == 1:
        z = ((i-c[1]) % 80)/80
        x = mix(1450, 1052, eased(ramp(i, c[1]+4, 40)))+(26*sin(i*.7) if i > c[1]+44 and z < .6 else 0)
        if i > c[1]+44:
            cross(f, 930, y-170, 50, R, 16)
            said(f, 960, 850, "모양이 어긋난다", 60, R, i, c[1]+46)
    else:
        x = mix(1052, 990, eased(ramp(i, when(c, 2, .7), 20)))
        said(f, 960, 850, "까닭을 배워 우리 것으로", 60, G, i, c[2]+4)
        if cut >= 1:
            tick(f, 535, y, 80, G, 22, ramp(i, when(c, 2, .8), 12))
    piece(f, x, y, 170, "square" if cut > .5 else "round", tint(BLUE, G, cut))
    f.text(x, y, "공략", 72, BG)
    return f.im


# ---- 14 · four steps ------------------------------------------------------------------------------------------

FOUR = (("eye", "알아챈다"), ("bow", "맞힌다"), ("run", "다가간다"), ("sword", "끝낸다"))


def s14(grab, i, n):
    c, k, v = cue("14", i)
    f = Frame("네 걸음 점검표", DRAWN)
    want = {0: None, 1: (0, 1, 0, 1), 2: (0, 0, 0, 0), 3: (1, 1, 1, 1), 4: (0, 0, 1, 1)}[k]
    was = {1: (0, 0, 0, 0), 2: (0, 1, 0, 1), 3: (0, 0, 0, 0), 4: (1, 1, 1, 1)}.get(k)
    for q, (kind, word) in enumerate(FOUR):
        x = 300+440*q
        u = ramp(i, 10+q*22, 12) if k == 0 else 1.
        tile(f, x, 330, kind, word, Y, u, 330, 250, 56)
        if q and u >= 1:
            f.arrow(x-262, 330, x-184, 330, Y, 8)
        if want:
            z = mix(was[q], want[q], eased(ramp(i, c[k]+6+q*10, 14)))
            tone = tint(G, BLUE, z)
            f.d.rounded_rectangle((x-110, 540, x+110, 640), radius=50, fill=tint(DEEP, tone, .5), outline=tone, width=6)
            a = mix(x-60, x+60, z)
            f.d.ellipse((a-38, 552, a+38, 628), fill=WHITE)
            f.text(x, 690, "맡긴다" if z > .5 else "정한다", 50, tone)
    if k == 2:
        said(f, 960, 810, "외운 순서만 남는다", 64, R, i, when(c, 2, .4))
    elif k == 3:
        said(f, 960, 810, "싱거워진다", 64, R, i, when(c, 3, .4))
    elif k == 4:
        said(f, 960, 800, "고른 것마다 다른 결과", 68, Y, i, when(c, 4, .4))
        for q in (2, 3):
            x = 300+440*q
            frame_box(f, (x-180, 190, x+180, 730), BLUE, 6, 22)
    elif k == 1:
        said(f, 960, 810, "걸음마다 하나씩", 60, WHITE, i, c[1]+8)
    return f.im


# ---- 15 · which fun -------------------------------------------------------------------------------------------

def s15(grab, i, n):
    c, k, v = cue("15", i)
    if k == 1:
        m, t, run = at("15", i)
        first = m == "kraid"
        f = Frame("어떤 재미를 줄까", tagged(KRAIDBY if first else DEADBY, run))
        shot(f, grab(m, t), B2)
        half = (c[1]+c[2])//2
        said(f, N2, 420, "하나면" if first else "여럿이면", 54, WHITE, i, c[1]+2 if first else half+2)
        said(f, N2, 510, "알아내는" if first else "고르는", 68, G if first else BLUE, i, c[1]+6 if first else half+6)
        said(f, N2, 594, "재미", 68, G if first else BLUE, i, c[1]+6 if first else half+6)
        return f.im
    f = Frame("보스를 이기는 방법은?" if k == 0 else "어떤 재미를 줄까", DRAWN)
    y = 830
    ground(f, y)
    if k == 0:
        warden(f, 1330, y, 1.35, .5+.5*sin(i/20))
        person(f, 560, y, 1.5, "think", 1, G)
        said(f, 560, 280, "하나여야 할까?", 76, Y, i, 14)
        return f.im
    if k == 2:
        person(f, 960, y, 1.5, "think" if v < .6 else "point", 1, G)
        for q, (word, tone) in enumerate((("알아내는 재미", G), ("고르는 재미", BLUE))):
            x = 430+1060*q
            panel(f, (x-300, 300, x+300, 620), DEEP, tone, 7, 26)
            f.text(x, 380, word, 62, tone)
            icon(f, ("eye", "shield")[q], x, 510, 1.5)
        said(f, 960, 232, "먼저 정한다", 68, Y, i, c[2]+4)
        return f.im
    z = eased(clamp((i-c[3])/max(1, n-c[3]-40)))
    u = .5+.45*cos((i-c[3])/18)*(1-z)+.06*z
    dial(f, 360, u)
    person(f, 960, y, 1.35, "cheer" if z >= 1 else "point", 1, G)
    said(f, 960, 236, "우리 게임에 맞는 균형", 72, Y, i, c[3]+4)
    if z >= 1:
        ring(f, mix(460, 1460, u), 360, 60, Y, 1., 7)
    return f.im


SCENES = {f"{q:02}": globals()[f"s{q:02}"] for q in range(1, 16)}


def render(scene, progress, grab):
    n = length(scene)
    return SCENES[scene](grab, min(n-1, max(0, round(progress*n))), n)
