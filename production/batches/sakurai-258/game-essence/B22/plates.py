"""GE22 · Every action in an action game gives something and costs something.

Every recording plays at its own speed; where the picture stands still the heading says so. Marks follow positions and
seconds read from the recordings. The two people with different speeds are our own Unity demonstration with its own words
cut away. The scales, the beast, the jumps, the two lanes, the rock seen from above, the two doors, the guard and the notebook
are our own drawings; their sizes belong to the drawing only.
"""
import json
from math import cos, pi, sin
from pathlib import Path

from PIL import Image

from kit import (BG, BLUE, CREAM, DEEP, G, GRID, HAIR, M, POSES, PURPLE, R, SKIN, WHITE, Y, Frame, between, bow, bricks,
                 burst, chest, chip, clamp, cross, dashed, eased, foe, frame_box, gait, gauge, glow, hammer, heart, joints,
                 lantern, mix, panel, person, pic, puff, ramp, ring, shade, smooth, soldier, tick, tint, traced, trooper)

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
LEFT, RIGHT = (86, 196, 946, 680), (974, 196, 1834, 680)   # two recordings side by side
HUNT = (480, 270, 1920, 1080)                           # monster hunter without the name of the character
BAR = (170, 76, 700, 124)                               # its health and stamina bars, below that name
STRUCK, TAIL = 6.66, 32.72                              # the hammer lands on the head; the tail covers the picture
LEG, HUNTER, TAILSIDE = (1171, 520), (1100, 731), (560, 640)   # at 32.46
TEETH, NEAR = (1190, 565, 1460, 925), 16.4              # the teeth beside the hunter
CLAW, ROLLED = (1085, 645, 1360, 905), 18.7             # the claw where the hunter stood a moment ago
NES, NBOX = (384, 0, 1536, 1080), (86, 156, 864, 885)   # the game without the black sides
STAIR, STAIRFOOT, STAIREDGE = 48.65, (960, 648), 1014   # super mario: feet at the last step and its edge
WALK, WALKFOOT, WALKEDGE = 148.45, (924, 936), 1025     # and before the mushroom platform
STRIP, LBOX = (100, 280, 1820, 830), (86, 196, 1834, 755)   # the Unity capture without its own words
MOVE, OFF, HALT = 2.02, 3.70, 8.55                      # both start; the left is at the edge; the right stops
QUIVER = (1540, 930, 1840, 1040)                        # horizon: the number of arrows
ARROWS = ((12.6, 6), (13.05, 5), (14.0, 4), (15.1, 4), (16.7, 3), (18.36, 2))
EMPTY, NOAMMO = 23.4, (895, 452, 1028, 508)             # no ammo
WHEEL = (1180, 230, 1710, 700)                          # the weapon wheel
SHOTAT, THROWN, POUNCE, AGAIN = 37.55, 37.90, 38.42, 39.5   # shoots; in the air; the machine arrives; aims again
LOW, HIGH = 25.6, 30.9                                  # only the head shows; the body shows
CAVE, DBOX = (0, 0, 1920, 920), (230, 168, 1690, 868)   # metroid without the line of help text
ENERGY = (55, 112, 155, 168)                            # the number of energy
FLASH, MISS, HURT, BACK, BLAST = 5.24, 11.95, 19.95, 26.15, 26.45

REFERENCE_SECONDS = {s["id"]: drafted(s["cues"])[0] for s in PAIRS}
CUE_FRAMES = {}
DRAFT = {s["id"]: drafted(s["cues"])[1] for s in PAIRS}

HUNTBY = "몬스터 헌터 월드   ·   MidTier Gamer   ·   CAPCOM"
NESBY = "슈퍼 마리오브라더스   ·   Gameplay Project   ·   Nintendo"
BOWBY = "호라이즌 제로 던   ·   R.J.A.B. 96   ·   Sony"
CAVEBY = "메트로이드 드레드   ·   LongplayArchive   ·   Nintendo"
OURS = "우리가 만든 Unity 시연"
DRAWN = "우리가 그린 그림"
FAINT = "#7f958c"
NIGHT = "#0c1714"
PAPER = "#f1e9d2"
INKY = "#33261a"
SOIL = "#5d4a38"
GRASS = "#4f8f5f"
HIDE = "#76606e"
GAIN, COST = G, R                                       # what an action gives; what it costs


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
    if s == "01":                                      # the good hit in cue 0; the tail lands as cue 2 begins
        second = lead("hunt", c[2]+14, 30.95, TAIL, n, 34.65)
        return [("hunt", 0, second[1], 5.0, 8.3), second]
    if s == "03":                                      # the leap from the stairs in cue 1; the other ground in cue 2
        return [lead("nes", c[1]+70, 43.9, 48.68, c[2], 50.2), lead("nes", c[2]+112, 146.6, WALK+.03, n, 150.3)]
    if s == "05":                                      # both start with cue 1; the left stands at the edge until cue 3
        return [lead("ledge", c[1]+6, .6, MOVE, c[3]+2, OFF), ("ledge", c[3]+2, n, OFF, 9.4)]
    if s == "07":                                      # close by the end of cue 1; the slam in cue 3; the digging in cue 4
        return [lead("hunt", c[2]-10, 10.9, NEAR, c[3]-46, NEAR), lead("hunt", c[3]+44, NEAR, 17.9, c[4]-8, ROLLED),
                ("hunt", c[4]-8, n, ROLLED, 20.5)]
    if s == "09":
        return [("bow", 0, c[1], 33., 37.), ("bow", c[1], c[3], 12.6, 18.55), ("bow", c[3], n, 18.55, 22.4)]
    if s == "11":                                      # the last arrow early in cue 1
        return [lead("bow", c[1]+20, 21.6, 22.95, n, 29.35)]
    if s == "12":                                      # the shot and the throw in cue 1; the machine in cue 2
        return [("bow", 0, c[1], 1.6, 4.1), lead("bow", c[1]+40, 37.1, SHOTAT, c[2]-5, THROWN),
                ("bow", c[2]-5, n, THROWN, 40.1)]
    if s == "13":                                      # signal, miss, hurt, answer
        return [lead("dread", c[1]+60, 2., FLASH, c[2], FLASH), lead("dread", c[2]+48, 11.2, MISS, c[3], 12.3),
                lead("dread", c[3]+58, 18.9, 19.85, c[4], 20.25), lead("dread", c[4]+56, 25.4, 26.1, c[5]+8, 26.32),
                ("dread", c[5]+8, n, 26.32, 27.)]
    if s == "15":                                      # low in the grass; up to aim; the shot in cue 4
        return [("bow", 0, c[3]-34, 24.2, LOW+.02), lead("bow", c[3]+50, 29.25, 30.6, c[4]-5, 31.), ("bow", c[4]-5, n, 31., 32.)]
    if s == "19":                                      # one scene again for every line of the answer
        return [("hunt", 0, c[2], 31., 34.65), ("nes", c[2], c[3], 47.75, 50.2), ("bow", c[3], c[4], 16.5, 19.6),
                ("hunt", c[4], c[5], 17.4, 19.6)]
    return []


def at(s, i, k=None):
    """(media, source second, still running) of one span; before and after it the nearest frame stands still."""
    table = spans(s)
    if k is None:
        k = max([0]+[j for j, r in enumerate(table) if r[1] <= i])
    m, a, b, x, end = table[k]
    b = min(b, a+max(1, round((end-x)*60)))
    return m, x+(max(a, min(b-1, i))-a)/60, a <= i < b and end > x


SOUND = {"nes": "nes", "bow": "bowAudio"}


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

tumbler = smooth(-330, -330, 330, 330)(person.__wrapped__)   # the same person with room to turn over


def when(c, k, u):
    """The frame at the part u of cue k."""
    return c[k]+round(u*(c[k+1]-c[k]))


def mark(f, box, word, color, u=1., above=True):
    """A labelled outline around something in a recording."""
    if u <= 0:
        return
    frame_box(f, box, color, 6, 10)
    chip(f, (box[0]+box[2])/2, box[1]-32 if above else box[3]+32, word, 32, color, "c", u, .82)


def aside(f, y, s, size=40, color=WHITE):
    f.text(N2, y, s, size, color)


@smooth(-330, -330, 330, 40)
def scales(f, x, y, k=1., tilt=0., gain=G, cost=R, loads=(1., 1.)):
    """Old scales: the left pan holds what an action gives, the right pan what it costs. tilt > 0 drops the right pan."""
    d = f.d
    w = lambda n: max(2, round(n*k))
    iron = "#c9b27c"
    d.polygon([(x-86*k, y), (x+86*k, y), (x+52*k, y-26*k), (x-52*k, y-26*k)], fill="#8e7243")
    d.line((x, y-20*k, x, y-262*k), fill=iron, width=w(14))
    d.ellipse((x-17*k, y-287*k, x+17*k, y-253*k), fill=Y)
    a, b = 210*cos(tilt), 210*sin(tilt)
    d.line((x-a*k, y+(-270-b)*k, x+a*k, y+(-270+b)*k), fill=iron, width=w(13))
    for s, color, load in ((-1, gain, loads[0]), (1, cost, loads[1])):
        px, top = x+s*a*k, y+(-270+s*b)*k
        for q in (-1, 1):
            d.line((px, top, px+q*84*k, top+138*k), fill=M, width=w(4))
        if load > 0:
            r = 46*load
            d.rounded_rectangle((px-r*k, top+(138-2*r)*k, px+r*k, top+138*k), radius=w(10), fill=color)
        d.pieslice((px-96*k, top+96*k, px+96*k, top+180*k), 0, 180, fill=iron)


@smooth(-300, -170, 300, 20)
def grass(f, x, y, k=1., sway=0., c=GRASS):
    """A patch of tall grass standing on y."""
    for q in range(27):
        a = -270+q*21
        h = 96+34*sin(q*2.3)+18*sin(q*5.1)
        b = a+sway*10+14*sin(q*1.7)
        f.d.polygon([(x+(a-13)*k, y), (x+b*k, y-h*k), (x+(a+13)*k, y)], fill=c if q % 2 else tint(c, BG, .28))


@smooth(-330, -270, 360, 20)
def beast(f, x, y, k=1., step=0., tail=0.):
    """A big horned animal seen from the side, looking left. tail 0 rests behind it, 1 has swung forward along the ground."""
    d = f.d
    p = lambda a, b: (x+a*k, y+b*k)
    w = lambda n: max(2, round(n*k))
    dark = tint(HIDE, BG, .35)
    u = clamp(tail)
    pts = [(110, -120), (mix(210, 120, u), mix(-128, -40, u)), (mix(290, 20, u), mix(-90, -22, u)), (mix(340, -150, u), mix(-34, -26, u))]
    for (a, b), t in zip(zip(pts, pts[1:]), (52, 38, 26)):
        d.line([p(*a), p(*b)], fill=dark, width=w(t))
        d.ellipse((*p(b[0]-t/2, b[1]-t/2), *p(b[0]+t/2, b[1]+t/2)), fill=dark)
    a, b = p(*pts[-1])
    d.polygon([(a-34*k, b), (a, b-26*k), (a+22*k, b), (a, b+18*k)], fill=CREAM)
    for q, c in ((60, dark), (-62, dark), (96, HIDE), (-26, HIDE)):
        s = 12*sin(step+q)
        d.line([p(q, -96), p(q+s, -10)], fill=c, width=w(42))
        d.ellipse((*p(q+s-32, -24), *p(q+s+26, 4)), fill=c)
    d.ellipse((*p(-130, -206), *p(150, -62)), fill=HIDE)
    for q in range(5):
        a = -76+44*q
        d.polygon([p(a-18, -186-10*sin(q)), p(a+4, -236), p(a+24, -188)], fill=dark)
    d.line([p(-100, -150), p(-172, -150)], fill=HIDE, width=w(74))
    d.ellipse((*p(-238, -192), *p(-136, -104)), fill=HIDE)
    for s in (0, 26):
        d.polygon([p(-188+s, -180), p(-262+s, -226), p(-166+s, -196)], fill=CREAM)
    d.polygon([p(-236, -128), p(-196, -106), p(-150, -112), p(-216, -136)], fill="#3b2c33")
    for q in range(3):
        d.polygon([p(-228+22*q, -130), p(-220+22*q, -114), p(-212+22*q, -128)], fill=WHITE)
    d.ellipse((*p(-206, -170), *p(-190, -154)), fill=Y)


@smooth(-150, -230, 150, 20)
def bowman(f, x, y, k=1., face=1, tone=G, drawn=1.):
    """Our person drawing a bow."""
    person.__wrapped__(f, x, y, k, "point", face, tone, None, HAIR)
    a, b = joints(x, y, k, "point", face)["hand"]
    w = max(2, round(8*k))
    f.d.arc((a-46*k-(face < 0)*0, b-74*k, a+46*k, b+74*k), -80 if face > 0 else 100, 80 if face > 0 else 260, fill="#c08a55", width=w)
    s = -face*26*k*drawn
    f.d.line([(a+face*8*k, b-72*k), (a+s, b), (a+face*8*k, b+72*k)], fill=CREAM, width=max(2, round(3*k)))
    f.d.line([(a+s, b), (a+face*62*k, b)], fill=Y, width=max(2, round(6*k)))


ACTIONS = ("뛰기", "달리기", "때리기", "쏘기", "피하기", "받아치기", "숨기")


def action(f, q, x, y, k, i, tone=G):
    """One of the seven actions as a small picture standing on y."""
    if q == 0:
        traced(f, bow((x-70*k, y-6*k), (x+84*k, y-6*k), 110*k), 1., Y, 5, True)
        person(f, x, y-64*k, k*.86, gait(.24, 46, 6), 1, tone)
    elif q == 1:
        person(f, x, y, k, gait(i/26, 48, 13), 1, tone)
        for s in range(3):
            f.d.line((x-(118-8*s)*k, y-(70+48*s)*k, x-(66-8*s)*k, y-(70+48*s)*k), fill=M, width=4)
    elif q == 2:
        person(f, x, y, k, "strike", 1, tone)
        a, b = joints(x, y, k, "strike")["hand"]
        hammer(f, a+6*k, b, k*.92, 1.15)
    elif q == 3:
        bowman(f, x-10*k, y, k, 1, tone)
    elif q == 4:
        tumbler(f, x-6*k, y-4*k, k, "duck", 1, tone, None, HAIR, 38)
        traced(f, bow((x-100*k, y-150*k), (x+100*k, y-60*k), 70*k), 1., M, 5, True)
    elif q == 5:
        person(f, x-14*k, y, k, "ready", 1, tone)
        a, b = joints(x-14*k, y, k, "ready")["hand"]
        burst(f, a+22*k, b-4*k, k*.55, WHITE, i/12)
    else:
        person(f, x, y, k, "duck", 1, tone)
        grass(f, x, y+4, k*.42, sin(i/30))


def row(f, i, start, step, y=850, k=.62, names=True):
    """The seven actions side by side; one more every step frames."""
    for q, s in enumerate(ACTIONS):
        if i < start+q*step:
            continue
        x = 210+250*q
        keep = f.im.copy() if i < start+q*step+10 else None
        action(f, q, x, y-52, k, i)
        f.text(x, y-10, s, 38, WHITE)
        if keep is not None:
            blended(f, keep, ramp(i, start+q*step, 10))


def ground(f, a, b, y, foot=885):
    """A platform with grass on top."""
    f.d.rectangle((a, y, b, foot), fill=SOIL)
    f.d.rectangle((a, y, b, y+16), fill=GRASS)


def hatch(f, box, color=R, step=30):
    """Slanted lines over a place where nothing holds."""
    a, b, x, y = (round(v) for v in box)
    big = max(1, y-b)
    for q in range(a-big, x, step):
        p, r = max(a, q), min(x, q+big)
        if r > p:
            f.d.line((p, y-(p-q), r, y-(r-q)), fill=color, width=4)


def rifle(f, x, y, k, long, c=M):
    """A short or a long gun, pointing right; (x, y) is the grip."""
    d = f.d
    reach = 300 if long else 130
    d.polygon([(x-120*k, y-26*k), (x-20*k, y-34*k), (x-20*k, y+8*k), (x-112*k, y+38*k)], fill="#8a6746")
    d.rounded_rectangle((x-30*k, y-40*k, x+110*k, y+8*k), radius=round(8*k), fill="#5f726b")
    d.rectangle((x+100*k, y-28*k, x+(110+reach)*k, y-14*k), fill=c)
    d.polygon([(x-6*k, y+6*k), (x+24*k, y+6*k), (x+10*k, y+58*k), (x-20*k, y+58*k)], fill="#8a6746")
    d.rectangle((x+46*k, y+6*k, x+82*k, y+(46 if long else 76)*k), fill="#43534d")
    if long:
        d.rounded_rectangle((x+4*k, y-68*k, x+96*k, y-48*k), radius=round(8*k), fill=c)


def shell(f, x, y, k=1., c=Y):
    f.d.rounded_rectangle((x-9*k, y-18*k, x+9*k, y+26*k), radius=round(4*k), fill=c)
    f.d.polygon([(x-9*k, y-16*k), (x, y-40*k), (x+9*k, y-16*k)], fill="#c98f4e")


def sight(f, a, b, color, u=1.):
    """A dashed line of sight up to the part u."""
    for q in range(24):
        if q/24 >= u:
            break
        p, r = q/24, (q+.55)/24
        f.line(mix(a[0], b[0], p), mix(a[1], b[1], p), mix(a[0], b[0], r), mix(a[1], b[1], r), color, 6)


def guard(f, x, y, k, i, face=-1, walking=True, lit=1.):
    """A guard with a lantern."""
    glow(f, x+face*78*k, y-84*k, 190*k, Y, .5*lit)
    pose = gait(i/52, 24, 3) if walking else "stand"
    person(f, x, y, k, pose[:4]+(46, 74)+pose[6:] if walking else (6, 2, -6, -2, 46, 74, -8, 4, 0), face, "#a45d53")
    a, b = joints(x, y, k, (6, 2, -6, -2, 46, 74, -8, 4, 0), face)["hand"]
    lantern(f, a, b+72*k, k*.5, lit)


# ---- 01 · one more hit ----------------------------------------------------------------------------------------

def health(f, src, y, word, color=WHITE):
    """The bars of the hunter, enlarged beside the picture."""
    f.text(1400, y-34, word, 32, color, "l")
    pic(f, src, 1400, y, 420, 38, BAR)
    frame_box(f, (1398, y-2, 1822, y+40), GRID, 3, 4)


def s01(grab, i, n):
    c, k, v = cue("01", i)
    if k <= 4:
        m, t, run = at("01", i)
        f = Frame("한 대만 더 때리려다", tagged(HUNTBY, run))
        src = grab(m, t)
        shot(f, src, B2, HUNT)
        first = t < 10
        aside(f, 200, "같은 사냥" if first else "같은 사냥, 조금 뒤", 34, M)
        if first and 6.62 <= t < 7.5:
            ring(f, *on((1155, 960), B2, HUNT), 120, G, 1., 8)
            chip(f, *on((1155, 760), B2, HUNT), "명중", 40, G, "c", 1., .8)
        if not first:
            health(f, grab("hunt", 32.5), 700, "맞기 전", M)
            if t >= TAIL+.06:
                health(f, src, 800, "맞은 뒤", R)
        if k == 0:
            said(f, N2, 420, "힘을 모은", 48, WHITE, i, c[0]+10)
            said(f, N2, 492, "망치", 80, G, i, c[0]+16)
        elif k == 1:
            said(f, N2, 420, "한 대 더?", 72, Y, i, c[1]+20)
        elif k == 2:
            said(f, N2, 420, "꼬리가", 48, WHITE, i, c[2]+16)
            said(f, N2, 492, "먼저!", 80, R, i, c[2]+20)
        elif k == 3:
            said(f, N2, 400, "몬스터 헌터", 60, WHITE, i, c[3])
            said(f, N2, 476, "월드", 60, WHITE, i, c[3])
        else:
            said(f, N2, 340, "한 대만 더", 60, WHITE, i, c[4])
            said(f, N2, 416, "때리려다", 60, WHITE, i, c[4])
            said(f, N2, 540, "왜 맞을까?", 72, Y, i, when(c, 4, .45))
        return f.im
    f = Frame("한 대만 더 때리려다", tagged(HUNTBY, False))
    src = grab("hunt", 32.46)
    small = ramp(i, c[6], 16)
    if small < 1:
        shot(f, src, B2, HUNT)
        me = on((1120, 760), B2, HUNT)
        u = ramp(i, c[5]+8, 20)
        ring(f, *me, 92, Y, u, 7)
        w = ramp(i, when(c, 5, .2), 22)
        traced(f, [(me[0]+30, me[1]-96), on(LEG, B2, HUNT)], w, GAIN, 12, True)
        w2 = ramp(i, when(c, 5, .55), 22)
        traced(f, [on(TAILSIDE, B2, HUNT), (me[0]-110, me[1]-10)], w2, COST, 12, True)
        chip(f, on(LEG, B2, HUNT)[0]+210, on(LEG, B2, HUNT)[1]-122, "내가 때린다", 38, GAIN, "c", w, .84)
        chip(f, on(TAILSIDE, B2, HUNT)[0]+70, on(TAILSIDE, B2, HUNT)[1]+130, "꼬리에 맞는다", 38, COST, "c", w2, .84)
        said(f, N2, 330, "때리기", 54, GAIN, i, c[5]+8)
        said(f, N2, 400, "좋은 자리", 54, GAIN, i, c[5]+8)
        said(f, N2, 484, "=", 60, WHITE, i, when(c, 5, .5))
        said(f, N2, 568, "맞기", 54, COST, i, when(c, 5, .5))
        said(f, N2, 638, "좋은 자리", 54, COST, i, when(c, 5, .5))
    if small > 0:
        keep = f.im.copy()
        f.d.rectangle((0, 150, 1920, 900), fill=BG)
        box = (560, 166, 1360, 616)
        shot(f, src, box, HUNT)
        f.text(330, 330, "얻는 것", 54, GAIN)
        f.text(330, 410, "옆에", 40, M)
        f.text(1590, 330, "내놓는 것", 54, COST)
        f.text(1590, 410, "다른 동작도?", 40, M)
        row(f, i, c[6]+16, 13)
        blended(f, keep, small)
    return f.im


# ---- 02 · two pans --------------------------------------------------------------------------------------------

def button(f, x, y, r, down=0.):
    """A round button of a game pad."""
    f.d.ellipse((x-r, y-r+26, x+r, y+r+26), fill="#274a41")
    f.d.ellipse((x-r, y-r+20*down, x+r, y+r+20*down), fill=DEEP, outline=G, width=9)


def s02(grab, i, n):
    c, k, v = cue("02", i)
    f = Frame("얻는 것과 내놓는 것", DRAWN)
    if k <= 1:
        tilt = .16*sin(i/38)
        scales(f, 960, 850, 1.95, tilt, GAIN, COST, (ramp(i, c[0]+6, 14), ramp(i, when(c, 0, .5), 14)))
        said(f, 380, 230, "얻는 것", 66, GAIN, i, c[0]+6)
        said(f, 1540, 230, "내놓는 것", 66, COST, i, when(c, 0, .5))
        if k == 1:
            named(f, i, c[1], c[2], "Risk and Reward", "위험과 보상", "얻는 것과 내놓는 것의 짝", Y, 960, 856)
    elif k == 2:
        f.line(120, 790, 1800, 790, GRID, 5)
        f.d.rounded_rectangle((330, 300, 730, 790), radius=30, fill="#4a3a45", outline=R, width=8)
        f.line(530, 310, 530, 786, BG, 6)
        foe(f, 530, 500, 1.25, R, i/14)
        f.text(530, 720, "보스의 문", 46, CREAM)
        chest(f, 1350, 622, 1.9, ramp(i, when(c, 2, .3), 24))
        f.text(1350, 250, "보물 상자", 52, Y)
        said(f, 960, 850, "큰 것에만 있을까?", 50, WHITE, i, when(c, 2, .5))
    elif k == 3:
        down = max(0., sin(clamp((i-c[3]-14)/26)*pi))
        button(f, 960, 520, 300, down)
        scales(f, 960, 690+20*down, 1.18, .13*sin(i/30))
        said(f, 330, 500, "버튼", 70, WHITE, i, c[3]+6)
        said(f, 330, 590, "한 번에도", 60, Y, i, c[3]+12)
        said(f, 1590, 500, "얻는 것", 54, GAIN, i, when(c, 3, .4))
        said(f, 1590, 590, "내놓는 것", 54, COST, i, when(c, 3, .5))
    elif k <= 5:
        both = k == 5
        a, b = (86, 210, 936, 740), (984, 210, 1834, 740)
        # the gun game seen through the eyes of the player
        f.d.rectangle(a, fill="#1b2b30")
        f.d.polygon([(86, 740), (386, 480), (636, 480), (936, 740)], fill="#33464a")
        bricks(f, (560, 400, 700, 560))
        out = .5-.5*cos(i/22)
        foe(f, 535-34*out, 500, .6, R, i/12)
        lean = 26*sin(i/24)
        f.d.polygon([(620+lean, 740), (720+lean, 740), (590+lean, 590), (556+lean, 606)], fill="#7f958c")
        ring(f, 505, 498, 34, WHITE, 1., 4)
        frame_box(f, a, G if both else GRID, 7 if both else 5, 8)
        # the jumping game seen from the side
        f.d.rectangle(b, fill="#26405a")
        f.d.rectangle((984, 660, 1310, 740), fill=SOIL)
        f.d.rectangle((1500, 660, 1834, 740), fill=SOIL)
        f.d.rectangle((984, 660, 1310, 674), fill=GRASS)
        f.d.rectangle((1500, 660, 1834, 674), fill=GRASS)
        w = ((i-c[4]) % 96)/96
        x = 1090+560*w
        hop = clamp((x-1280)/260)
        person(f, x, 660-4*130*hop*(1-hop), .62, gait(i/28, 44, 8), 1, G)
        frame_box(f, b, G if both else GRID, 7 if both else 5, 8)
        said(f, 511, 792, "내 눈으로 보는 총 게임", 46, WHITE, i, c[4]+4)
        said(f, 1409, 792, "옆에서 보는 점프 게임", 46, WHITE, i, when(c, 4, .5))
        said(f, 960, 858, "뛰고, 피하고, 때리는 일은 같다", 48, Y, i, c[5]+10)
    else:
        f.text(960, 230, "장르가 아니라 동작을 하나씩", 60, Y)
        for q in range(7):
            u = ramp(i, c[6]+10+q*11, 12)
            if u > 0:
                x = 210+250*q
                keep = f.im.copy()
                panel(f, (x-116, 340, x+116, 780), DEEP, G, 4, 18)
                action(f, q, x, 640, .92, i)
                f.text(x, 720, ACTIONS[q], 44, WHITE)
                blended(f, keep, u)
        said(f, 960, 846, "동작마다 두 가지를 묻는다   ·   무엇을 얻나?   무엇을 내놓나?", 42, M, i, c[6]+96)
    return f.im


# ---- 03 · the last step ---------------------------------------------------------------------------------------

def brink(f, i, u, src, box, crop, foot, edge, far, danger, up=0):
    """One frame just before a jump, with the way left on the ground and the hole beyond."""
    shot(f, src, box, crop)
    p, e, z = on(foot, box, crop), on((edge, foot[1]), box, crop), on((far, foot[1]), box, crop)
    if danger > 0:
        keep = f.im.copy()
        hatch(f, (e[0]+4, e[1], z[0]-4, box[3]-4))
        blended(f, keep, danger)
    traced(f, bow((p[0], p[1]-20), (z[0]+40, z[1]-20-up), 105), u, G, 9, True)
    f.line(p[0], p[1]+16, e[0], e[1]+16, Y, 9)
    f.line(p[0], p[1]+2, p[0], p[1]+30, Y, 6)
    f.line(e[0], e[1]+2, e[0], e[1]+30, Y, 6)


def s03(grab, i, n):
    c, k, v = cue("03", i)
    if k <= 2:
        m, t, run = at("03", i)
        f = Frame("뛰기   ·   끝까지 가서 뛴다", tagged(NESBY, run))
        shot(f, grab(m, t), NBOX, NES)
        if k == 0:
            said(f, 1350, 340, "첫째 동작", 40, M, i, c[0])
            said(f, 1350, 430, "뛰기", 100, G, i, c[0]+4)
            said(f, 1350, 590, "슈퍼 마리오브라더스", 54, WHITE, i, when(c, 0, .5))
        elif k == 1:
            said(f, 1350, 340, "계단 꼭대기에서", 54, WHITE, i, c[1]+4)
            said(f, 1350, 430, "구덩이를 넘는다", 66, G, i, when(c, 1, .45))
        else:
            said(f, 1350, 340, "다른 땅에서도", 54, WHITE, i, c[2]+4)
            said(f, 1350, 430, "끝 가까이 걸어가서", 62, Y, i, when(c, 2, .3))
            said(f, 1350, 520, "뛴다", 76, G, i, when(c, 2, .7))
        return f.im
    f = Frame("뛰기   ·   끝까지 가서 뛴다", tagged(NESBY, False))
    u = ramp(i, c[3]+16, 30)
    d = ramp(i, c[4]+14, 16)
    brink(f, i, u, grab("nes", STAIR), LEFT, (560, 400, 1424, 886), STAIRFOOT, STAIREDGE, 1160, d)
    brink(f, i, u, grab("nes", WALK), RIGHT, (524, 594, 1388, 1080), WALKFOOT, WALKEDGE, 1172, d, 72)
    f.text(516, 722, "계단 꼭대기에서 뛰기 직전", 36, M)
    f.text(1404, 722, "땅끝 앞에서 뛰기 직전", 36, M)
    said(f, 516, 806, "끝에 가까울수록 더 먼 곳", 52, G, i, c[3]+16)
    said(f, 1404, 806, "조금만 더 가면 땅이 없다", 52, R, i, c[4]+14)
    return f.im


# ---- 04 · the same jump from four places ----------------------------------------------------------------------

HOP, FLOOR, CLIFF, ACROSS = 520, 640, 900, 1240          # length of the jump; ground; both edges of the hole


def leap(f, x0, u, color, body=True, i=0):
    """The same jump from x0; past the end of the arc a body without ground falls on."""
    path = bow((x0, FLOOR), (x0+HOP, FLOOR), 190)
    if CLIFF < x0+HOP < ACROSS:
        path += [(x0+HOP+30, FLOOR+90), (x0+HOP+52, FLOOR+230)]
    traced(f, [(a, b-8) for a, b in path], u, color, 7, u >= 1)
    if body and u < 1:
        q = u*(len(path)-1)
        a, b = path[int(q)], path[min(len(path)-1, int(q)+1)]
        w = q-int(q)
        person(f, mix(a[0], b[0], w), mix(a[1], b[1], w), .72, gait(.24, 46, 6) if u < .9 else "fall", 1, G)


def s04(grab, i, n):
    c, k, v = cue("04", i)
    f = Frame("같은 점프, 다른 자리", DRAWN)
    late = k == 4
    tries = ((440, R, "구덩이로", False), (742, Y, "겨우", True), (890, G, "넉넉하게", True))
    band = k >= 5
    ground(f, 86, CLIFF, FLOOR)
    ground(f, ACROSS, 1834, FLOOR)
    f.text(1160, 858, "구덩이", 40, M)
    if k == 0:
        x = 300
        u = clamp((i-c[0]-20)/90)
        leap(f, x, u, WHITE, True, i)
        if u >= 1 or u <= 0:
            person(f, x+HOP*(u >= 1), FLOOR, .72, "stand", 1, G)
        said(f, 960, 236, "점프의 모양은 늘 똑같다고 하자", 56, WHITE, i, c[0]+6)
    else:
        for q, (x, color, word, good) in enumerate(tries):
            if k < q+1 or band:
                continue
            u = clamp((i-c[q+1]-14)/62) if k == q+1 else 1.
            leap(f, x, u, color if k == q+1 else tint(color, BG, .55), k == q+1, i)
            f.d.polygon([(x-15, FLOOR+42), (x+15, FLOOR+42), (x, FLOOR+20)], fill=color)
            if u >= 1:
                a = x+HOP+(52 if not good else 0)
                (tick if good else cross)(f, a, (FLOOR-70 if good else 840), 26, color)
                if good and k == q+1:
                    person(f, a, FLOOR, .72, "ready" if q == 1 else "cheer", 1, G)
        words = {1: ("일찍 뛰면   →   구덩이로", R), 2: ("조금 늦게   →   겨우 걸친다", Y), 3: ("맨 끝에서   →   넉넉하게 건넌다", G),
                 4: ("너무 늦으면   →   뛰기도 전에 떨어진다", R)}
        if k in words:
            said(f, 960, 236, words[k][0], 58, words[k][1], i, c[k]+10)
        if late:
            u = clamp((i-c[4]-10)/80)
            x = mix(620, 930, min(1., u/.62))
            drop = max(0., (u-.62)/.38)
            tumbler(f, x+60*drop, FLOOR+230*drop**2, .72, gait(i/26, 44, 9) if drop <= 0 else "fall", 1, G, None, HAIR, 30*drop)
            if u > .6:
                chip(f, 800, 440, "버튼이 늦었다", 38, R, "c", ramp(i, c[4]+60, 10), .84)
    if band:
        u = ramp(i, c[5]+6, 14)
        for a, b, color in ((86, 720, R), (720, 822, Y), (822, CLIFF, G)):
            f.d.rectangle((a, FLOOR, mix(a, b, u), FLOOR+26), fill=color)
        hatch(f, (CLIFF+4, FLOOR, ACROSS-4, 832))
        person(f, 862, FLOOR, .9, "ready", 1, G)
        w = ramp(i, c[5]+22, 14)
        if w > 0:
            traced(f, [(700, 330), (850, 372)], w, G, 9, True)
            traced(f, [(1220, 330), (1000, 600)], ramp(i, when(c, 5, .5), 14), R, 9, True)
        said(f, 520, 300, "가장 좋은 자리", 56, G, i, c[5]+16)
        said(f, 1400, 300, "가장 나쁜 자리", 56, R, i, when(c, 5, .5))
        if k == 6:
            said(f, 960, 212, "한 걸음 차이라서 조마조마하다", 56, Y, i, c[6]+8)
    return f.im


# ---- 05 · the fast one and the slow one -----------------------------------------------------------------------

def strip(f, src):
    """Our Unity capture without the words that were burned into it."""
    shot(f, src, LBOX, STRIP)
    for q in ((230, 640, 570, 730), (1190, 640, 1510, 730)):
        a, b, x, y = area(q, LBOX, STRIP)
        f.d.rectangle((a, b, x, y), fill=src.getpixel((620, 760)))


def s05(grab, i, n):
    c, k, v = cue("05", i)
    m, t, run = at("05", i)
    f = Frame("달리기   ·   빠름을 얻고, 멈춤을 내놓는다", f"{OURS}   ·   {'1배속' if run and t > .6 else '정지 화면'}")
    src = grab(m, t)
    strip(f, src)
    fast, slow = on((400, 686), LBOX, STRIP), on((1350, 686), LBOX, STRIP)
    if k >= 1:
        said(f, *fast, "빠르게", 54, G, i, c[1]+4)
        said(f, *slow, "느리게", 54, Y, i, when(c, 1, .5))
    if k == 2:
        a, b = on((1392, 566), LBOX, STRIP), on((1512, 566), LBOX, STRIP)
        u = ramp(i, c[2]+8, 12)
        ring(f, *on((718, 530), LBOX, STRIP), 46, G, u, 8)
        chip(f, on((718, 0), LBOX, STRIP)[0]+190, 330, "먼저 도착", 40, G, "c", u, .84)
        w = ramp(i, when(c, 2, .4), 14)
        if w > 0:
            f.line(a[0], a[1], mix(a[0], b[0], w), b[1], Y, 9)
            chip(f, b[0]+130, 420, "아직 남은 길", 38, Y, "c", w, .84)
    if k == 0:
        said(f, 960, 826, "둘째 동작   ·   달리기", 56, WHITE, i, c[0]+4)
    elif k == 3:
        said(f, 960, 826, "빠른 쪽은 멈추지 못했다", 54, R, i, when(c, 3, .4))
    elif k == 4:
        said(f, 960, 826, "느린 쪽은 끝에서 멈췄다", 54, Y, i, c[4]+8)
    elif k == 5:
        said(f, 560, 826, "얻는 것   먼저 간다", 54, GAIN, i, c[5]+4)
        said(f, 1380, 826, "내놓는 것   멈출 여유", 54, COST, i, when(c, 5, .4))
    return f.im


# ---- 06 · what speed takes ------------------------------------------------------------------------------------

def s06(grab, i, n):
    c, k, v = cue("06", i)
    f = Frame("빠름의 값", DRAWN)
    if k <= 2:
        out = ramp(i, c[1]+round(.35*(c[2]-c[1])), 16)
        go = clamp((i-c[0])/max(1, c[2]+8-c[0]))
        for q, (y, word, a, b, tone) in enumerate(((480, "걷는 사람", 330, 610, Y), (840, "달리는 사람", 330, 900, G))):
            f.line(86, y, 1834, y, GRID, 6)
            bricks(f, (1130, y-250, 1220, y))
            f.text(100, y-268, word, 40, tone, "l")
            x = mix(a, b, go)
            foe(f, mix(1180, 1010, out), y-62, .74, R, i/9) if out > 0 else None
            if out < 1:
                bricks(f, (1130, y-250, 1220, y))
            hit = q == 1 and k == 2
            pose = gait(i/(46 if q == 0 else 24), 26 if q == 0 else 50, 3 if q == 0 else 14)
            if k == 2:
                pose = between(pose, "stand" if q == 0 else "back", ramp(i, c[2]+(26 if q == 0 else 6), 14))
            person(f, x-(60*ramp(i, c[2]+8, 14) if hit else 0), y, .82, pose, 1, tone)
            if hit and i > c[2]+6:
                burst(f, 946, y-110, .9*pop_(i, c[2]+6), Y, i/14)
            if k == 0:
                u = ramp(i, when(c, 0, .35), 20)
                f.text(1320, y-170, "적을 보고 멈출 시간", 38, M, "l") if u > 0 else None
                gauge(f, 1320, y-120, 460, 34, u*(.9 if q == 0 else .3), tone)
            if k == 2:
                said(f, 1520, y-120, "멈췄다" if q == 0 else "부딪혔다", 60, G if q == 0 else R, i, c[2]+(30 if q == 0 else round(.5*(c[3]-c[2]))))
        if k == 1:
            said(f, 1520, 300, "벽 뒤에서", 48, WHITE, i, c[1]+4)
            said(f, 1520, 370, "적이 나온다!", 56, R, i, when(c, 1, .35))
        return f.im
    y = 800
    f.line(86, y, 1834, y, GRID, 6)
    spent = clamp((i-c[3]-10)/max(1, .85*(c[4]-c[3])))
    left = 1-.94*spent if k == 3 else .06*(1-ramp(i, c[4], 20))
    chase = k == 4
    x = 960 if not chase else 960+90*ramp(i, c[4], 60)
    pose = gait(i/24, 50, 14) if not chase else between(gait(i/40, 34, 16), "ready", ramp(i, when(c, 4, .5), 24))
    for q in range(12):                                            # marks on the road show the speed
        a = 86+((q*160-(i-c[3])*(9 if not chase else 0)) % 1748)
        f.line(a, y+26, min(1834, a+60), y+26, GRID, 6)
    person(f, x, y, 1.25, pose, 1, G)
    f.text(x-330, 330, "기력", 48, Y if left > .2 else R)
    gauge(f, x-250, 306, 520, 48, left, Y if left > .3 else R)
    if chase:
        w = clamp((i-c[4])/max(1, c[5]-c[4]))
        bx, r = mix(60, 640, w), 150
        f.d.ellipse((bx-r, y-2*r, bx+r, y), fill="#7a6f66", outline="#594f48", width=8)
        for q in range(4):
            a = i/13+q*pi/2
            f.d.line((bx+40*cos(a), y-r+40*sin(a), bx+120*cos(a+.3), y-r+120*sin(a+.3)), fill="#594f48", width=9)
        said(f, 1500, 470, "도망쳐야 할 때", 54, WHITE, i, c[4]+6)
        said(f, 1500, 552, "기력이 없다", 66, R, i, when(c, 4, .5))
    else:
        said(f, 1500, 470, "달리는 동안", 54, WHITE, i, c[3]+6)
        said(f, 1500, 552, "기력이 준다", 66, Y, i, when(c, 3, .35))
    return f.im


def pop_(i, start, frames=12):
    return ramp(i, start, frames)


# ---- 07 · close to the beast ----------------------------------------------------------------------------------

def s07(grab, i, n):
    c, k, v = cue("07", i)
    m, t, run = at("07", i)
    f = Frame("때리기   ·   들어가야 닿는다", tagged(HUNTBY, run))
    src = grab(m, t)
    shot(f, src, B2, HUNT)
    if k == 0:
        said(f, N2, 330, "셋째 동작", 38, M, i, c[0])
        said(f, N2, 420, "때리기", 86, G, i, c[0]+4)
        said(f, N2, 560, "망치는", 48, WHITE, i, when(c, 0, .5))
        said(f, N2, 628, "짧게 닿는다", 54, Y, i, when(c, 0, .5))
    elif k == 1:
        said(f, N2, 420, "코앞까지", 66, Y, i, c[1]+20)
        said(f, N2, 506, "들어간다", 66, Y, i, c[1]+20)
    elif k == 2 or (k == 3 and t <= NEAR+.02):
        if t <= NEAR+.02:
            mark(f, area(TEETH, B2, HUNT), "이빨", R, 1. if k == 3 else ramp(i, c[2]+12, 10))
        u = 1. if k == 3 else ramp(i, when(c, 2, .3), 12)
        if u > 0:
            keep = f.im.copy()
            claw = grab("hunt", ROLLED)
            box = (1400, 560, 1816, 794)
            pic(f, claw, 1400, 560, 416, 234, (980, 640, 1460, 910))
            frame_box(f, box, R, 6, 6)
            f.text(N2, 836, "발톱   ·   조금 뒤 화면", 32, R)
            blended(f, keep, u)
        f.text(N2, 300, "내가 닿는 자리", 46, GAIN)
        f.text(N2, 376, "=", 50, WHITE)
        f.text(N2, 450, "적도 닿는 자리", 46, COST)
    elif k == 3:
        said(f, N2, 380, "한 번 치고", 60, G, i, c[3]+44)
        said(f, N2, 470, "바로 구른다", 66, Y, i, when(c, 3, .6))
        if t >= ROLLED-.02:
            mark(f, area(CLAW, B2, HUNT), "발톱", R)
    elif k == 4:
        said(f, N2, 380, "괴물이 덮칠 때", 52, WHITE, i, c[4]+4)
        said(f, N2, 470, "그 자리에 없다", 58, G, i, when(c, 4, .45))
    if k == 5:
        said(f, N2, 330, "맞지 않았다", 62, G, i, c[5]+4)
        health(f, grab("hunt", 15.), 520, "들어가기 전", M)
        health(f, grab("hunt", 20.4), 650, "빠져나온 뒤", G)
    return f.im


# ---- 08 · one more, or not ------------------------------------------------------------------------------------

def s08(grab, i, n):
    c, k, v = cue("08", i)
    f = Frame("몇 대까지 칠까?", DRAWN)
    gy, bx = 540, 1330
    near = ramp(i, c[2]+4, 40)
    back = ramp(i, c[1]+4, 30)*(1-near)
    x = 760-330*back+260*near
    hurt = k == 5
    # what the tail reaches, and what the hammer reaches
    f.d.rectangle((bx-520, gy+8, bx+330, gy+26), fill=COST)
    f.d.rectangle((x-150, gy+34, x+230, gy+52), fill=GAIN)
    f.line(86, gy, 1834, gy, GRID, 6)
    said(f, bx+110, gy+84, "꼬리가 닿는 거리", 38, COST, i, when(c, 0, .5))
    said(f, x+40, gy+84, "망치가 닿는 거리", 38, GAIN, i, c[0]+6)
    swing = 0.
    if k >= 4:
        swing = ramp(i, when(c, 4, .3), 50) if k == 4 else 1-ramp(i, when(c, 5, .6), 30) if k == 5 else 0.
    beast(f, bx, gy, 1.15, i/20, swing)
    beat = clamp((i-c[3])/max(1, .8*(c[4]-c[3]))) if k == 3 else 1. if k > 3 else 0.
    wind = (i % 40)/40
    pose = "stand" if k < 2 else between("ready", "strike", sin(pi*wind)) if k in (2, 3, 4) else "back" if hurt else "think"
    px = x-90*ramp(i, c[5]+4, 14) if k == 5 else x-90 if k == 6 else x
    person(f, px, gy, .95, pose, 1, G)
    if k < 6:
        a, b = joints(px, gy, .95, pose)["hand"]
        hammer(f, a, b, .85, 1.05 if k in (2, 3, 4) else .35)
    if hurt:
        burst(f, x+20, gy-110, 1.05*ramp(i, c[5]+2, 8), R, i/16)
    if k == 1:
        said(f, 960, 212, "멀리 있으면 안전하다. 대신 때리지 못한다", 50, WHITE, i, c[1]+8)
    elif k == 2:
        said(f, 960, 212, "두 거리가 겹치는 곳에서만 때릴 수 있다", 50, Y, i, c[2]+8)
    if k < 3:
        return f.im
    # time runs to the right: my hits above, the beast below
    a0, w = 420, 230
    f.text(110, 706, "나", 42, GAIN, "l")
    f.text(110, 806, "괴물", 42, COST, "l")
    for y in (706, 806):
        f.line(300, y, 1780, y, GRID, 5)
    hits = 3 if k >= 4 else 1+int(beat*2.99)
    clash = k >= 5
    for q in range(hits):
        bad = q == 2 and clash
        box = (a0+w*q+6, 676, a0+w*(q+1)-6, 736)
        f.d.rounded_rectangle(box, radius=10, fill=COST if bad else GAIN)
        f.text((box[0]+box[2])/2, 706, f"{q+1}대", 38, BG)
    if k >= 4:
        u = ramp(i, when(c, 4, .2), 40) if k == 4 else 1.
        f.d.rounded_rectangle((a0+2*w+30, 776, mix(a0+2*w+60, a0+4*w, u), 836), radius=10, fill=COST)
        if u > .6:
            f.text(a0+3*w+118, 806, "꼬리 공격", 38, BG)
    if clash:
        frame_box(f, (a0+2*w, 662, a0+3*w, 850), WHITE, 6, 10)
    if k == 3:
        said(f, 960, 212, "더 치려면 더 머물러야 한다", 54, WHITE, i, c[3]+8)
    elif k == 5:
        said(f, 960, 212, "욕심낸 한 대가 맞는 한 대로", 56, R, i, c[5]+8)
    elif k == 6:
        said(f, 960, 212, "언제 그만 칠까?   이 고민이 재미", 56, Y, i, c[6]+8)
        u = ramp(i, c[6]+14, 14)
        traced(f, [(a0+2*w, 640), (a0+2*w, 668)], u, Y, 10, True)
        f.line(a0+2*w, 668, a0+2*w, 744, Y, 8)
    return f.im


# ---- 09 · from far away ---------------------------------------------------------------------------------------

def arrows(f, left, full, y=600, lit=Y):
    """A row of arrows; the spent ones are only outlines."""
    for q in range(full):
        x = N2-(full-1)*32+64*q
        c = lit if q < left else GRID
        f.line(x, y-60, x, y+60, c, 8)
        f.d.polygon([(x-15, y-52), (x+15, y-52), (x, y-90)], fill=c)
        for s in (-1, 1):
            f.line(x, y+38, x+s*15, y+62, c, 6)


def quiver(f, src, y, word, color=WHITE):
    """The number of arrows on the game's own screen, enlarged."""
    pic(f, src, 1458, y, 300, 104, QUIVER)
    frame_box(f, (1456, y-2, 1760, y+106), color, 4, 6)
    f.text(N2, y+142, word, 32, color)


def s09(grab, i, n):
    c, k, v = cue("09", i)
    m, t, run = at("09", i)
    f = Frame("쏘기   ·   안전과 화살", tagged(BOWBY, run))
    src = grab(m, t)
    shot(f, src, B2)
    if k == 0:
        said(f, N2, 330, "넷째 동작", 38, M, i, c[0])
        said(f, N2, 420, "쏘기", 90, G, i, c[0]+4)
        said(f, N2, 560, "호라이즌", 54, WHITE, i, when(c, 0, .55))
        said(f, N2, 632, "제로 던", 54, WHITE, i, when(c, 0, .55))
        return f.im
    left = [q for s, q in ARROWS if t >= s-.001][-1]
    if k == 1:
        said(f, N2, 260, "나만 때린다", 60, GAIN, i, c[1]+20)
    elif k == 2:
        said(f, N2, 260, "화살이 준다", 60, COST, i, c[2]+4)
    else:
        said(f, N2, 220, "달려온다!" if k == 3 else "거리는", 58, COST, i, c[k]+4)
        if k == 4:
            said(f, N2, 294, "오래 안 간다", 52, COST, i, c[4]+14)
    arrows(f, left, 6, 500)
    f.text(N2, 640, f"남은 화살   {left}", 46, Y)
    quiver(f, src, 710, "게임 화면의 화살 수", M)
    return f.im


# ---- 10 · where to stand --------------------------------------------------------------------------------------

STONE = [(-150, -60), (-96, -128), (10, -146), (112, -110), (160, -20), (128, 84), (30, 128), (-88, 112), (-156, 40)]


def s10(grab, i, n):
    c, k, v = cue("10", i)
    f = Frame("어디에 서서 쏠까?", f"{DRAWN}   ·   위에서 본 모습" if k <= 4 else DRAWN)
    if k <= 4:
        f.d.rectangle((86, 176, 1834, 885), fill="#16241f")
        enemy, rock = (1560, 520), (900, 520)
        hide, lean = (640, 520), (720, 330)
        side_ = (1500, 240)
        way = [hide, (700, 300), (900, 236), (1200, 214), side_]
        if k == 0:
            me, ang = (440, 560), 0.
        elif k == 1:
            me, ang = (mix(440, hide[0], ramp(i, c[0+1], 26)), mix(560, 520, ramp(i, c[1], 26))), 0.
        elif k == 2:
            u = ramp(i, c[2], 26)
            me, ang = (mix(hide[0], lean[0], u), mix(hide[1], lean[1], u)), .22
        elif k == 3:
            me, ang = side_, 1.36
        else:
            u = clamp((i-c[4])/max(1, c[5]-c[4]))*(len(way)-1)*.86
            q = min(len(way)-2, int(u))
            me = tuple(mix(way[q][j], way[q+1][j], u-q) for j in (0, 1))
            ang = -.1
        facing = pi+(.2 if k == 2 else 0.)
        if k == 4:
            a = (enemy[0]-40, enemy[1])
            keep = f.im.copy()
            f.d.polygon([a, (620, 190), (1130, 180), (1450, 200)], fill="#5c2f2c")
            blended(f, keep, .7)
        f.d.polygon([(rock[0]+a, rock[1]+b) for a, b in STONE], fill="#6f7a78", outline="#4d5755")
        f.d.polygon([(rock[0]+.6*a-14, rock[1]+.6*b-16) for a, b in STONE], fill="#87928f")
        if k == 1:
            u = ramp(i, c[1]+20, 24)
            sight(f, (enemy[0]-70, enemy[1]), (rock[0]+166, rock[1]), R, u)
            w = ramp(i, when(c, 1, .55), 20)
            sight(f, (hide[0]+76, hide[1]), (rock[0]-160, rock[1]), G, w)
            if u >= 1:
                cross(f, rock[0]+196, rock[1], 24, R)
            if w >= 1:
                cross(f, rock[0]-186, rock[1], 24, G)
        elif k == 2 and i > c[2]+22:
            u = ramp(i, c[2]+22, 20)
            sight(f, (lean[0]+76, lean[1]+4), (enemy[0]-70, enemy[1]-26), G, u)
            sight(f, (enemy[0]-70, enemy[1]+2), (lean[0]+70, lean[1]+34), R, u)
        elif k == 3:
            traced(f, way, 1., M, 5)
            sight(f, (side_[0]+16, side_[1]+76), (enemy[0]-10, enemy[1]-66), G, ramp(i, c[3]+14, 20))
            sight(f, (enemy[0]-70, enemy[1]), (rock[0]+166, rock[1]), R, 1.)
        elif k == 4:
            traced(f, way, 1., M, 5)
        soldier(f, *me, 1.15, ang, G)
        soldier(f, *enemy, 1.15, facing, R)
        f.text(me[0], me[1]+104 if k != 3 else me[1]-60+8, "나", 42, G) if k != 3 else f.text(me[0]-104, me[1], "나", 42, G)
        f.text(enemy[0], enemy[1]+104, "적", 42, R)
        line = {0: ("어디에 설까?", WHITE), 1: ("바위 뒤   ·   안전하다, 그런데 나도 못 쏜다", Y), 2: ("몸을 내밀면   ·   서로 쏠 수 있다", Y),
                3: ("옆으로 돌아가면   ·   나만 쏜다", G), 4: ("돌아가는 동안   ·   훤히 드러난다", R)}[k]
        said(f, 960, 832, line[0], 52, line[1], i, c[k]+8)
        return f.im
    for q, (y, word, reach, shots) in enumerate(((330, "가까이 닿는 총", .36, 12), (640, "멀리 닿는 총", 1., 3))):
        u = ramp(i, c[5]+6+20*q, 14)
        if u <= 0:
            continue
        keep = f.im.copy()
        rifle(f, 310, y, .85, q == 1)
        f.text(330, y+124, word, 42, WHITE)
        a = 960
        f.text(a-40, y-46, "닿는 거리", 36, GAIN, "r")
        gauge(f, a, y-64, 760, 36, reach*ramp(i, c[5]+16+20*q, 24), GAIN)
        f.text(a-40, y+50, "총알", 36, COST, "r")
        for s in range(shots):
            shell(f, a+20+58*s, y+52, 1.05, Y)
        blended(f, keep, u)
    f.line(120, 492, 1800, 492, GRID, 4)
    if k == 6:
        u = ramp(i, c[6]+4, 12)
        frame_box(f, (750, 540, 1750, 740), Y, 7, 16) if u > 0 else None
        said(f, 960, 838, "좋은 것에는 값을 붙인다", 58, Y, i, c[6]+6)
    else:
        said(f, 960, 838, "멀리 닿는 대신 총알이 적다", 50, WHITE, i, when(c, 5, .5))
    return f.im


# ---- 11 · nothing left to shoot -------------------------------------------------------------------------------

def s11(grab, i, n):
    c, k, v = cue("11", i)
    m, t, run = at("11", i)
    f = Frame("화살이 떨어지면", tagged(BOWBY, run))
    src = grab(m, t)
    small = ramp(i, c[4], 16)
    if small < 1:
        shot(f, src, B2)
        if 23.08 <= t < 25.05:
            frame_box(f, area(NOAMMO, B2, grow=8), R, 6, 8)
            chip(f, *on((960, 560), B2), "화살 없음", 40, R, "c", 1., .84)
        if 26.7 <= t < 29.05:
            frame_box(f, area(WHEEL, B2), G, 6, 14)
        if k <= 1 and t < 22.95:
            said(f, N2, 330, "남은 화살", 48, WHITE, i, c[0]+10)
            f.text(N2, 440, "1", 130, Y)
        elif t < 28.:
            f.text(N2, 330, "남은 화살", 48, WHITE)
            f.text(N2, 440, "0", 130, R)
            if k == 2:
                said(f, N2, 580, "풀숲으로", 52, Y, i, when(c, 2, .5))
        else:
            f.text(N2, 330, "새로 만든 화살", 46, WHITE)
            f.text(N2, 440, "+10" if t < 28.9 else "+20", 120, G)
    if small > 0:
        keep = f.im.copy()
        f.d.rectangle((0, 150, 1920, 900), fill=BG)
        for q, (s, word, tone) in enumerate(((22., "한 발 남음", Y), (EMPTY, "없음", R), (29.3, "다시 채움", G))):
            a = 86+600*q
            shot(f, grab("bow", s), (a, 176, a+548, 484))
            pic(f, grab("bow", s), a+124, 506, 300, 104, QUIVER)
            frame_box(f, (a+122, 504, a+426, 612), tone, 4, 6)
            f.text(a+274, 650, word, 44, tone)
        u = ramp(i, c[4]+20, 40)
        f.line(960, 712, mix(960, 1560, u), 712, COST, 12)
        for x in (960, 1560):
            f.line(x, 692, x, 732, COST, 8)
        said(f, 1260, 764, "채우는 시간", 48, COST, i, c[4]+30)
        said(f, 960, 846, "멀리서 때리는 힘   ·   빈손이 되는 시간", 48, WHITE, i, when(c, 4, .5))
        blended(f, keep, small)
    return f.im


# ---- 12 · the price of not being hit --------------------------------------------------------------------------

def s12(grab, i, n):
    c, k, v = cue("12", i)
    if k <= 2:
        m, t, run = at("12", i)
        f = Frame("피하기   ·   안 맞는 대신", tagged(BOWBY, run))
        shot(f, grab(m, t), B2)
        if k == 0:
            said(f, N2, 330, "다섯째 동작", 38, M, i, c[0])
            said(f, N2, 420, "피하기", 86, G, i, c[0]+4)
        elif k == 1:
            said(f, N2, 380, "쏘자마자", 58, WHITE, i, c[1]+20)
            said(f, N2, 470, "몸을 던진다", 62, G, i, when(c, 1, .5))
        else:
            said(f, N2, 380, "짐승은", 52, WHITE, i, c[2]+14)
            said(f, N2, 460, "빈자리를", 62, G, i, c[2]+20)
            said(f, N2, 540, "덮쳤다", 62, G, i, c[2]+20)
        return f.im
    f = Frame("피하기   ·   안 맞는 대신", tagged(BOWBY, False))
    for q, (s, word, tone) in enumerate(((SHOTAT, "쏜 순간", Y), (THROWN, "구르는 동안", R), (AGAIN, "다시 겨눈 순간", Y))):
        a = 86+600*q
        box = (a, 190, a+548, 498)
        shot(f, grab("bow", s), box)
        lit = q == 1 and k in (3, 4)
        if lit:
            frame_box(f, box, R, 8, 8)
        f.text(a+274, 546, word, 44, tone if lit or q != 1 else M)
    a, b, y = 360, 1560, 640
    f.line(200, y, 1720, y, GRID, 6)
    for x in (a, b):
        f.d.ellipse((x-17, y-17, x+17, y+17), fill=Y)
    u = ramp(i, when(c, 3, .4), 40)
    if u > 0:
        f.d.rounded_rectangle((a+24, y-15, max(a+54, mix(a+24, b-24, u)), y+15), radius=14, fill=COST)
    if k <= 4:
        said(f, 960, 712, "겨눌 수도, 쏠 수도 없는 시간", 52, COST, i, when(c, 3, .6))
        said(f, 960, 824, "맞지는 않았다", 52, GAIN, i, c[3]+4)
    else:
        f.text(960, 712, "겨눌 수도, 쏠 수도 없는 시간", 52, COST)
        said(f, 560, 824, "얻는 것   안 맞는다", 52, GAIN, i, c[5]+4)
        said(f, 1380, 824, "내놓는 것   이 시간", 52, COST, i, when(c, 5, .4))
    return f.im


# ---- 13 · hitting back ----------------------------------------------------------------------------------------

def s13(grab, i, n):
    c, k, v = cue("13", i)
    m, t, run = at("13", i)
    f = Frame("받아치기   ·   짧은 때", tagged(CAVEBY, run))
    src = grab(m, t)
    shot(f, src, DBOX, CAVE)
    to = lambda p: on(p, DBOX, CAVE)
    low = 822
    if t < 8:
        if 5.1 <= t <= 5.3:
            ring(f, *to((955, 568)), 104, Y, ramp(i, c[1]+58, 12) if k else 1., 8)
            chip(f, to((955, 0))[0], to((0, 360))[1], "신호", 42, Y, "c", ramp(i, c[1]+58, 12), .84)
        if k == 0:
            chip(f, 960, low, "여섯째 동작   ·   받아치기", 48, G, "c", ramp(i, c[0]+4, 12), .84)
        else:
            chip(f, 960, low, "번쩍이면 받아칠 때", 48, Y, "c", ramp(i, when(c, 1, .5), 12), .84)
    elif t < 15:
        if t >= MISS-.02:
            a, b = to((1360, 640)), to((1530, 640))
            f.line(a[0], a[1]+66, b[0], b[1]+66, R, 8)
            chip(f, (a[0]+b[0])/2, a[1]+116, "아직 멀다", 34, R, "c", 1., .84)
        chip(f, 700, low, "서두르면 헛친다", 48, R, "c", ramp(i, c[2]+6, 12), .84)
    elif t < 22:
        chip(f, 960, low, "때를 놓치면 맞는다", 48, R, "c", ramp(i, c[3]+6, 12), .84)
        if t >= 19.84:
            pic(f, src, 262, 560, 250, 140, ENERGY)
            frame_box(f, (260, 558, 514, 702), R, 6, 8)
            chip(f, 387, 744, "에너지 99 → 79", 34, R, "c", 1., .84)
    else:
        if k <= 4:
            chip(f, 960, low, "딱 맞추면 튕겨 낸다", 48, G, "c", ramp(i, c[4]+30, 12), .84)
        else:
            chip(f, 960, low, "그 틈에 한 발!", 52, G, "c", ramp(i, c[5]+6, 10), .84)
    return f.im


# ---- 14 · a wide door and a narrow one ------------------------------------------------------------------------

def gate(f, i, y, a, b, tone, u, dot, prize, opened, missed=False):
    """A lane of time with a door between a and b, a dot at dot and a prize at the end."""
    if u <= 0:
        return
    keep = f.im.copy()
    f.line(330, y, 1500, y, GRID, 8)
    f.d.rectangle((a, y-62, b, y+62), fill=tint(BG, tone, .3))
    for x in (a, b):
        f.d.rounded_rectangle((x-13, y-96, x+13, y+66), radius=8, fill=tone)
    chest(f, 1650, y+30-20*prize, prize, opened, Y)
    if dot is not None:
        f.d.ellipse((dot-25, y-25, dot+25, y+25), fill=R if missed else WHITE)
        if missed:
            cross(f, dot, y-84, 24, R)
    blended(f, keep, u)


def s14(grab, i, n):
    c, k, v = cue("14", i)
    f = Frame("피하기와 받아치기", f"{DRAWN}   ·   길이는 비교용")
    y1, y2 = 340, 668
    dim = lambda on_: 1. if on_ else .42
    a = b = None
    miss = False
    if k == 1:
        a = mix(330, 1080, clamp((i-c[1])/max(1, c[2]-c[1])))
    elif k == 2:
        a = mix(1080, 1500, clamp((i-c[2])/40))
    if k == 3:
        b = mix(330, 900, clamp((i-c[3])/max(1, c[4]-c[3])))
    elif k == 4:
        half = when(c, 4, .42)
        miss = i < half
        b = mix(900, 940, ramp(i, c[4], 8)) if miss else mix(980, 1500, clamp((i-half)/36))
    top, low = k <= 2 or k == 5, k in (0, 3, 4, 5)
    gate(f, i, y1, 760, 1180, Y, ramp(i, c[0], 14)*dim(top), a, .55, ramp(i, c[2]+34, 14) if k == 2 else float(k > 2))
    gate(f, i, y2, 956, 1010, G, ramp(i, when(c, 0, .5), 14)*dim(low), b, 1.05,
         ramp(i, when(c, 4, .42)+32, 14) if k == 4 else float(k > 4), miss)
    f.text(200, y1, "피하기", 54, Y)
    said(f, 200, y2, "받아치기", 54, G, i, when(c, 0, .5))
    said(f, 970, y1+104, "누를 수 있는 시간", 36, Y, i, c[0]+4)
    said(f, 983, y2+104, "누를 수 있는 시간", 36, G, i, when(c, 0, .5)+4)
    if k == 0:
        said(f, 960, 844, "시간   →", 44, M, i, c[0]+20)
    elif k == 1:
        said(f, 960, 844, "넉넉한 편이다", 54, Y, i, c[1]+10)
    elif k == 2:
        said(f, 1590, y1-120, "안 맞았다, 그뿐", 42, Y, i, c[2]+34)
        said(f, 960, 844, "대신 얻는 것이 작다", 54, Y, i, c[2]+10)
    elif k == 3:
        said(f, 960, 844, "아주 짧다", 54, G, i, c[3]+10)
    elif k == 4:
        said(f, 960, 844, "놓치면 맞는다" if miss else "맞추면 큰 틈을 얻는다", 54, R if miss else G, i, c[4]+4 if miss else when(c, 4, .42)+6)
    else:
        said(f, 960, 844, "좁은 문 뒤의 큰 상", 60, G, i, c[5]+6)
    return f.im


# ---- 15 · hiding ----------------------------------------------------------------------------------------------

LOWBODY, HIGHBODY = (800, 610, 1160, 730), (180, 380, 800, 1070)


def s15(grab, i, n):
    c, k, v = cue("15", i)
    m, t, run = at("15", i)
    f = Frame("숨기   ·   안 보이는 대신", tagged(BOWBY, run))
    src = grab(m, t)
    if k <= 1:
        shot(f, src, B2)
        said(f, N2, 330, "일곱째 동작", 38, M, i, c[0])
        said(f, N2, 420, "숨기", 90, G, i, c[0]+4)
        if k == 1:
            mark(f, area(LOWBODY, B2), "머리만 보인다", G, ramp(i, when(c, 1, .3), 12), False)
            said(f, N2, 580, "눈에", 52, WHITE, i, when(c, 1, .4))
            said(f, N2, 650, "덜 띈다", 60, G, i, when(c, 1, .4))
    elif k == 2:
        box = (86, 176, 966, 671)
        shot(f, src, box)
        f.text(1400, 240, "숨어만 있으면", 60, WHITE)
        said(f, 1060, 370, "들킬 위험", 42, COST, i, c[2]+6, "l")
        gauge(f, 1330, 350, 440, 40, .16*ramp(i, c[2]+6, 20), COST)
        said(f, 1060, 480, "때릴 기회", 42, GAIN, i, when(c, 2, .4), "l")
        gauge(f, 1330, 460, 440, 40, 0., GAIN)
        said(f, 1800, 480, "0", 48, GAIN, i, when(c, 2, .4))
        said(f, 960, 790, "안전하지만 이길 수도 없다", 58, Y, i, when(c, 2, .5))
    else:
        both = ramp(i, when(c, 4, .5), 14) if k == 4 else 0.
        if both < 1:
            shot(f, src, B2)
            if k == 3 and t >= 30.55:
                mark(f, area((180, 380, 800, 1060), B2), "허리 위까지 드러난다", R)
            said(f, N2, 380, "겨누려면" if k == 3 else "쏘는 순간", 58, WHITE, i, c[k]+4)
            said(f, N2, 470, "일어선다" if k == 3 else "들키기 쉽다", 62, COST, i, when(c, k, .35))
        if both > 0:
            keep = f.im.copy()
            f.d.rectangle((0, 150, 1920, 900), fill=BG)
            for q, (s, box, body, tone, word) in enumerate(((LOW, LEFT, LOWBODY, G, "숨을 때"), (HIGH, RIGHT, HIGHBODY, R, "쏠 때"))):
                shot(f, grab("bow", s), box)
                frame_box(f, area(body, box), tone, 6, 8)
                f.text((box[0]+box[2])/2, 740, word, 56, tone)
            f.text(960, 838, "때릴 기회가 오는 순간, 들킬 위험도 온다", 50, Y)
            blended(f, keep, both)
    return f.im


# ---- 16 · waiting ---------------------------------------------------------------------------------------------

def s16(grab, i, n):
    c, k, v = cue("16", i)
    f = Frame("기다릴수록 둘 다 커진다", f"{DRAWN}   ·   막대는 비교용")
    y = 800
    f.d.rectangle((86, 400, 1834, y), fill=NIGHT)
    f.d.rectangle((86, y, 1834, 885), fill="#22362c")
    moon_ = (1660, 470)
    f.d.ellipse((moon_[0]-34, moon_[1]-34, moon_[0]+34, moon_[1]+34), fill="#dfe6d8")
    stops = (1690, 1500, 1220, 940, 940)
    x = mix(stops[k], stops[k+1], ramp(i, c[k]+6, max(20, c[k+1]-c[k]-24))) if k < 3 else 940
    walk = k < 3 and c[k]+6 < i < c[k+1]-18
    guard(f, x, y, 1.05, i, -1, walk)
    person(f, 560, y, 1.05, "duck", 1, G)
    grass(f, 490, y+6, 1.42, sin(i/34))
    near = clamp((1690-x)/750)
    beat = .5+.5*sin(i/5) if k == 3 else 0.
    for q, (word, tone, yy) in enumerate((("맞힐 기회", GAIN, 222), ("들킬 위험", COST, 312))):
        f.text(420, yy, word, 50, tone, "r")
        gauge(f, 460, yy-26, 1120, 52, .1+.86*near, tone)
        lit = (k == 1 and q == 0) or (k == 2 and q == 1) or k == 3
        if lit:
            frame_box(f, (448, yy-38, 1592, yy+38), WHITE, 5, 34)
    if k == 3:
        heart(f, 560, 520, 26+7*beat, R)
        said(f, 1180, 470, "가만히 있는데도 떨린다", 54, Y, i, c[3]+8)
    elif k == 0:
        said(f, 1000, 470, "가까이 올 때까지 기다린다", 50, WHITE, i, c[0]+10)
    return f.im


# ---- 17 · two columns -----------------------------------------------------------------------------------------

TABLE = (("뛰기", "멀리 닿는다", "떨어질 수 있다"), ("달리기", "먼저 간다", "멈추기 어렵다"), ("때리기", "때린다", "맞는 자리다"),
         ("쏘기", "멀리서 때린다", "화살이 준다"), ("피하기", "안 맞는다", "그동안 못 때린다"), ("받아치기", "큰 틈을 얻는다", "놓치면 맞는다"),
         ("숨기", "덜 들킨다", "못 때린다"), ("내 동작", "", ""))
INKGAIN, INKCOST = "#1d6b58", "#b23a2c"


def s17(grab, i, n):
    c, k, v = cue("17", i)
    f = Frame("두 칸에 적어 보기", DRAWN)
    f.d.rounded_rectangle((150, 164, 1770, 888), radius=14, fill=PAPER)
    f.d.rectangle((150, 176, 176, 876), fill="#c9b48a")
    for x in (560, 1160):
        f.line(x, 176, x, 876, "#cbbd98", 4)
    f.text(860, 208, "얻는 것", 46, INKGAIN)
    f.text(1460, 208, "내놓는 것", 46, INKCOST)
    begin = [when(c, 1, .05), when(c, 1, .5), when(c, 2, .05), when(c, 2, .5), when(c, 3, .05), when(c, 3, .45), when(c, 3, .75), when(c, 4, .1)]
    for q, (name, gain, cost) in enumerate(TABLE):
        y = 284+79*q
        f.line(176, y-39, 1770, y-39, "#cbbd98", 3)
        now = i >= begin[q] and (q == 7 or i < (begin[q+1] if q < 6 else c[4]))
        if now and q < 7:
            f.d.rectangle((180, y-36, 1768, y+37), fill="#f8e6a8")
            for x in (560, 1160):
                f.line(x, y-36, x, y+37, "#cbbd98", 4)
        if q < 7:
            said(f, 368, y, name, 46, INKY, i, c[0]+6+7*q)
            said(f, 860, y, gain, 42, INKGAIN, i, begin[q])
            said(f, 1460, y, cost, 42, INKCOST, i, begin[q]+10)
        elif now:
            said(f, 368, y, name, 46, "#7a4a9a", i, begin[q])
            if k == 4:
                dashed(f, (580, y-30, 1140, y+30), INKGAIN)
                dashed(f, (1180, y-30, 1750, y+30), INKCOST)
            else:
                said(f, 860, y, "얻는 것만 있다?", 42, INKGAIN, i, c[5])
                dashed(f, (1180, y-30, 1750, y+30), INKCOST, 6)
                said(f, 1460, y, "여기가 손볼 자리", 42, INKCOST, i, when(c, 5, .45))
    return f.im


# ---- 18 · another price ---------------------------------------------------------------------------------------

def s18(grab, i, n):
    c, k, v = cue("18", i)
    f = Frame("값을 바꿔 보기", "우리가 지어낸 규칙   ·   그림")
    if k == 0:
        for q, (a, word) in enumerate(((86, "남의 게임"), (994, "내 게임"))):
            u = 1. if q == 0 else ramp(i, when(c, 0, .3), 14)
            if u <= 0:
                continue
            keep = f.im.copy()
            f.d.rectangle((a, 210, a+840, 700), fill=NIGHT)
            f.d.rectangle((a, 630, a+840, 700), fill="#22362c")
            person(f, a+250, 632, .85, "duck", 1, G)
            grass(f, a+290, 636, .95, sin(i/34))
            guard(f, a+620, 632, .85, i, -1, False)
            frame_box(f, (a, 210, a+840, 700), GRID, 6, 10)
            f.text(a+420, 752, word, 48, WHITE)
            blended(f, keep, u)
        said(f, 960, 846, "그대로 옮기면 어디서 본 게임", 56, Y, i, when(c, 0, .55))
        return f.im
    y, held = 780, k >= 2
    f.d.rectangle((86, 200, 1180, y), fill=NIGHT)
    f.d.rectangle((86, y, 1180, 850), fill="#22362c")
    span = max(1, when(c, 3, .4)-c[2])
    breath = 1-clamp((i-c[2]-10)/span) if k in (2, 3) else 1. if k == 1 else .35+.3*sin(i/20)
    loud = k == 3 and i >= when(c, 3, .4)
    person(f, 420, y, 1.1, "duck", 1, G)
    grass(f, 420, y+6, 1.1, sin(i/34))
    guard(f, 930, y, 1.1, i, -1 if loud or k < 2 or k >= 4 else 1, False)
    if held:
        f.text(150, 262, "숨", 52, BLUE, "l")
        gauge(f, 220, 238, 560, 48, breath, BLUE if breath > .25 else R)
    if loud:
        for q in range(3):
            r = 60+((i-when(c, 3, .4))*4+q*90) % 280
            f.d.arc((440-r, 640-r, 440+r, 640+r), -58, 38, fill=tint(R, NIGHT, r/360), width=8)
        chip(f, 930, 400, "들켰다!", 44, R, "c", ramp(i, when(c, 3, .55), 10), .84)
    # the two columns of this one action
    f.text(1510, 236, "숨기", 64, WHITE)
    panel(f, (1230, 296, 1790, 456), DEEP, GAIN, 5, 18)
    f.text(1510, 336, "얻는 것", 34, M)
    f.text(1510, 404, "덜 들킨다", 52, GAIN)
    new = ramp(i, c[2]+4, 14) if k == 2 else float(k > 2)
    panel(f, (1230, 490, 1790, 650), DEEP, Y if k == 1 or new > 0 else COST, 7 if k == 1 else 5, 18)
    f.text(1510, 530, "내놓는 것", 34, M)
    if k == 1:
        f.text(1510, 598, "못 때린다   →   ?", 50, COST)
    else:
        f.text(1510, 598, "숨이 찬다" if new > .5 else "못 때린다", 52, Y if new > .5 else COST)
    if k == 4:
        said(f, 1510, 724, "기다림", 50, M, i, c[4]+4)
        said(f, 1510, 800, "→   버티기", 60, Y, i, when(c, 4, .5))
    elif k == 5:
        said(f, 1510, 724, "값 하나를 바꾸면", 46, WHITE, i, c[5]+4)
        said(f, 1510, 800, "새로운 동작", 60, Y, i, when(c, 5, .45))
    return f.im


# ---- 19 · the answer ------------------------------------------------------------------------------------------

LINES = (("때리기", "때릴 수 있는 자리", "맞을 수 있는 자리"), ("뛰기", "멀리 간다", "떨어질 수 있다"), ("쏘기", "안전하다", "화살이 준다"))


def s19(grab, i, n):
    c, k, v = cue("19", i)
    if k == 5:
        f = Frame("한 대만 더, 왜 맞을까?", DRAWN)
        scales(f, 960, 850, 1.75, .17*sin(i/34))
        f.text(250, 470, "얻는 것", 64, GAIN)
        f.text(1680, 470, "내놓는 것", 64, COST)
        f.text(960, 226, "이 저울질이 액션 게임의 재미", 68, Y)
        return f.im
    m, t, run = at("19", i)
    by = {"hunt": HUNTBY, "nes": NESBY, "bow": BOWBY}[m]
    f = Frame("한 대만 더, 왜 맞을까?", tagged(by, run))
    crop = {"hunt": HUNT, "nes": (384, 432, 1536, 1080), "bow": None}[m]
    shot(f, grab(m, t), TOP, crop)
    f.text(COL, 214, "처음 질문", 34, M)
    f.text(COL, 290, "한 대만 더 때리려다", 50, WHITE)
    f.text(COL, 364, "왜 맞을까?", 58, Y)
    if k == 4:
        said(f, COL, 486, "더 칠까?   물러날까?", 54, G, i, c[4]+4)
        said(f, COL, 566, "스스로 고른다", 60, G, i, when(c, 4, .5))
    else:
        said(f, COL, 486, "얻는 것 옆에", 50, WHITE, i, c[1]+4)
        said(f, COL, 560, "내놓는 것이 있어서", 54, Y, i, when(c, 1, .4))
    for q, (name, gain, cost) in enumerate(LINES):
        x = 86+590*q
        u = ramp(i, c[q+1]+4, 12)
        panel(f, (x, 656, x+568, 872), tint(DEEP, Y, .12*(k == q+1)), Y if k == q+1 else GRID, 5, 20)
        f.text(x+284, 698, name, 40, WHITE if u > 0 else FAINT)
        said(f, x+284, 766, gain, 42, GAIN, i, c[q+1]+4)
        said(f, x+284, 832, cost, 42, COST, i, when(c, q+1, .45))
    return f.im


SCENES = {f"{q:02}": globals()[f"s{q:02}"] for q in range(1, 20)}


def render(scene, progress, grab):
    n = length(scene)
    return SCENES[scene](grab, min(n-1, max(0, round(progress*n))), n)
