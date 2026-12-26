"""GE23 · Work we already understand, paid back by an easier next job, turns into play.

Every recording plays at its own speed; where the picture stands still the heading says so. Marks follow positions and
seconds read from the recordings. The cars, walls, rooms, cookies, tiles and roads are our own drawings: the dirt goes away
only where the water has passed, frame by frame, and the two walls in scene 12 differ only in the width of the jet.
No picture of the four games we have no recording of is shown; the heading says the drawing is ours.
"""
import json
from functools import lru_cache
from math import cos, pi, sin
from pathlib import Path
from random import Random

from PIL import Image, ImageDraw, ImageFilter

from kit import (BG, BLUE, CREAM, DEEP, G, GRID, HAIR, M, POSES, PURPLE, R, SKIN, WHITE, Y, Frame, between, bow, bricks,
                 burst, cave, chip, clamp, clock, coin, cross, dashed, dial, eased, factory, flag, frame_box, gait, glow, hand,
                 house, joints, mix, moon, panel, person, pic, pickaxe, pointer, portal, puff, ramp, ring, shade, signboard, smooth,
                 splash, tick, tint, traced, tree)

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
LEFT, RIGHT = (86, 196, 946, 680), (974, 196, 1834, 680)   # two pictures side by side
FOUR = 6.30                                             # slime rancher: the first slot turns from 3 to 4
OUT = ((13.79, 3), (14.05, 2), (14.31, 1), (14.57, 0))  # and counts down as they are let out
SLOT = (735, 868, 830, 1012)                            # the first slot
PEN = (560, 500, 1130, 660)                             # the four of them inside the pen at 16.3
MONEY, COST, PLORT = (1700, 100, 1836, 156), (1190, 572, 1380, 624), (1190, 524, 1380, 574)   # the equipment screen
NOPE = (850, 850, 1376, 926)
BITE, PULLED, HELD = 7.10, 9.60, 11.0                   # animal crossing: it bites; it leaves the water; it is held
FLOAT = ((0, (812, 612)), (1, (836, 606)), (2, (842, 594)), (3, (858, 582)), (4, (868, 566)), (5, (872, 552)), (6, (886, 546)),
         (7, (880, 548)))                               # the float while the shadow circles it
TIMER = (1560, 930, 1900, 1040)                        # overcooked: the time left
FIRE = 68.9

REFERENCE_SECONDS = {s["id"]: drafted(s["cues"])[0] for s in PAIRS}
CUE_FRAMES = {}
DRAFT = {s["id"]: drafted(s["cues"])[1] for s in PAIRS}

RANCHBY = "슬라임 랜처 2   ·   Marie Moonflower   ·   Monomi Park"
FISHBY = "모여봐요 동물의 숲   ·   LongplayArchive   ·   Nintendo"
COOKBY = "오버쿡드! 2   ·   공식 영상   ·   Team17"
DRAWN = "우리가 그린 그림"
FAINT = "#7f958c"
NIGHT = "#0c1714"
PAINT, ROOF, WALLC = "#4f8fd0", "#c46b52", "#d8cfae"
MUD = "#5d4a38"
WATER = "#a9dcf5"
STEEL = "#93a5a1"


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
    if s == "01":                                      # the slot turns to 4 before cue 1; they are let out one second into it
        return [lead("bounce", c[1]-36, 3.6, FOUR, c[1], 6.9), lead("bounce", c[1]+68, 12.7, 13.79, c[3], 17.9)]
    if s == "03":                                      # three different kitchens
        return [("cook", 0, c[1], 1.84, 3.6), ("cook", c[1], c[2], 22.18, 23.14), ("cook", c[2], n, 67.45, 68.96)]
    if s == "09":                                      # it bites inside cue 2 and comes out inside cue 3
        return [lead("fish", c[2]+80, .1, BITE, n, HELD)]
    if s == "11":
        return [("pink", 0, c[5], 25.1, 26.4), ("bounce", c[5], n, 18.6, 22.6)]
    if s == "17":                                      # one scene again for every line of the answer
        return [lead("fish", c[2], 5.8, HELD, c[2], HELD), lead("bounce", c[3], 3.9, 6.9, c[3], 6.9)]
    return []


def at(s, i, k=None):
    """(media, source second, still running) of one span; before and after it the nearest frame stands still."""
    table = spans(s)
    if k is None:
        k = max([0]+[j for j, r in enumerate(table) if r[1] <= i])
    m, a, b, x, end = table[k]
    b = min(b, a+max(1, round((end-x)*60)))
    return m, x+(max(a, min(b-1, i))-a)/60, a <= i < b and end > x


SOUND = {"fish": "fishAudio"}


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


def layer(w, h, draw):
    """A transparent picture drawn at three times its size."""
    im = Image.new("RGBA", (w*3, h*3), (0, 0, 0, 0))
    draw(ImageDraw.Draw(im), 3)
    return im.resize((w, h), Image.Resampling.BOX)


def car_lines(d, s, wheels=True):
    p = lambda *q: [v*s for v in q]
    d.rounded_rectangle(p(20, 118, 740, 262), radius=54*s, fill=PAINT)
    d.polygon([(v*s, w*s) for v, w in ((168, 124), (258, 22), (500, 22), (612, 124))], fill=PAINT)
    d.polygon([(v*s, w*s) for v, w in ((206, 118), (270, 42), (366, 42), (366, 118))], fill="#bfe3ee")
    d.polygon([(v*s, w*s) for v, w in ((384, 118), (384, 42), (490, 42), (566, 118))], fill="#bfe3ee")
    d.line(p(375, 126, 375, 244), fill="#34659a", width=5*s)
    for a in (300, 470):
        d.rounded_rectangle(p(a, 146, a+44, 158), radius=6*s, fill="#d9e7ef")
    d.rounded_rectangle(p(700, 146, 742, 186), radius=12*s, fill=Y)
    d.rounded_rectangle(p(18, 146, 46, 186), radius=8*s, fill="#d9715f")
    d.rounded_rectangle(p(14, 224, 746, 250), radius=12*s, fill="#c5d2d6")
    for a in (178, 578):
        d.ellipse(p(a-74, 186, a+74, 334), fill="#14231f")
        if wheels:
            tyre(d, a*s, 262*s, s)


def tyre(d, x, y, s, worn=False):
    d.ellipse((x-62*s, y-62*s, x+62*s, y+62*s), fill="#2b3334" if not worn else "#5a463a")
    d.ellipse((x-38*s, y-38*s, x+38*s, y+38*s), fill="#cfd8da" if not worn else "#98694a")
    d.ellipse((x-12*s, y-12*s, x+12*s, y+12*s), fill="#5b686b" if not worn else "#5a3b28")


def wall_lines(d, s, w=760, h=420):
    d.rectangle((0, 0, w*s, h*s), fill=WALLC)
    for r in range(h//42+1):
        d.line((0, r*42*s, w*s, r*42*s), fill="#b7ab85", width=4*s)
        for q in range(w//84+2):
            a = (q*84-(42 if r % 2 else 0))*s
            d.line((a, r*42*s, a, (r+1)*42*s), fill="#b7ab85", width=4*s)


def bench_lines(d, s):
    """A park: a bench, a slide and grass."""
    d.rectangle((0, 292*s, 760*s, 334*s), fill="#5aa06d")
    for y in (196, 226, 150, 120):
        d.rounded_rectangle((70*s, y*s, 330*s, (y+22)*s), radius=8*s, fill="#d49a5e")
    for a in (96, 288):
        d.rectangle((a*s, 116*s, (a+16)*s, 300*s), fill="#7d8b8d")
    d.polygon([(v*s, w*s) for v, w in ((470, 70), (520, 70), (724, 272), (724, 296), (676, 296))], fill="#e0675a")
    d.rectangle((452*s, 70*s, 468*s, 300*s), fill="#5c93c8")
    d.rectangle((512*s, 70*s, 528*s, 300*s), fill="#5c93c8")
    for y in (110, 150, 190, 230, 270):
        d.rectangle((452*s, y*s, 528*s, (y+9)*s), fill="#5c93c8")


def home_lines(d, s):
    d.rectangle((130*s, 142*s, 630*s, 334*s), fill="#e9ddb8")
    d.polygon([(82*s, 150*s), (380*s, 8*s), (678*s, 150*s)], fill=ROOF)
    d.rounded_rectangle((334*s, 206*s, 426*s, 334*s), radius=10*s, fill="#8e6340")
    d.ellipse((404*s, 264*s, 416*s, 276*s), fill=Y)
    for a in (178, 486):
        d.rectangle((a*s, 188*s, (a+96)*s, 268*s), fill="#8fcbdf", outline="#8e6340", width=7*s)
        d.line(((a+48)*s, 190*s, (a+48)*s, 266*s), fill="#8e6340", width=5*s)


KINDS = {"car": (760, 334, car_lines), "wall": (760, 420, wall_lines), "park": (760, 334, bench_lines), "home": (760, 334, home_lines)}


@lru_cache(None)
def pictures(kind):
    """The clean picture and the same picture under dirt."""
    w, h, draw = KINDS[kind]
    clean = layer(w, h, draw)
    rng = Random(7)
    spots = Image.new("L", (w, h), 176)
    d = ImageDraw.Draw(spots)
    for _ in range(90):
        x, y, r = rng.randrange(w), rng.randrange(h), rng.randrange(10, 62)
        d.ellipse((x-r, y-r*.7, x+r, y+r*.7), fill=rng.randrange(146, 236))
    spots = spots.filter(ImageFilter.GaussianBlur(7))
    dirty = Image.composite(Image.new("RGB", (w, h), MUD), clean.convert("RGB"), spots).convert("RGBA")
    dirty.putalpha(clean.getchannel("A"))
    return clean, dirty


def path(w, h, band):
    """The way of the jet: to and fro, one band lower each time."""
    rows = -(-h//band)
    pts = []
    for r in range(int(rows)):
        y = min(h-band/2, band*(r+.5))
        pts += [(0, y), (w, y)] if r % 2 == 0 else [(w, y), (0, y)]
    return pts


def along(pts, dist):
    """The part of a path walked after dist, and the whole length."""
    out, total = [pts[0]], 0.
    done = False
    for (a, b), (p, q) in zip(pts, pts[1:]):
        n = ((p-a)**2+(q-b)**2)**.5
        if not done and total+n >= dist:
            u = (dist-total)/max(1e-6, n)
            out.append((mix(a, p, u), mix(b, q, u)))
            done = True
        elif not done:
            out.append((p, q))
        total += n
    return out, total


def washed(f, kind, x, y, k, band, dist):
    """The picture at (x, y) where water has passed for dist; returns the point of the jet, the whole way, the part cleaned."""
    clean, dirty = pictures(kind)
    w, h = clean.size
    pts, total = along(path(w, h, band), max(0., dist))
    mask = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(mask)
    if dist > 0:
        d.line(pts, fill=255, width=round(band)+2)
        for a, b in pts:
            d.rectangle((a-band/2, b-band/2-1, a+band/2, b+band/2+1), fill=255)
    if dist >= total:
        mask.paste(255, (0, 0, w, h))
    im = Image.composite(clean, dirty, mask)
    if k != 1:
        im = im.resize((round(w*k), round(h*k)), Image.Resampling.LANCZOS)
    f.im.paste(im, (round(x), round(y)), im)
    a, b = pts[-1]
    return (x+a*k, y+b*k), total, min(1., dist/total)


def jet(f, a, b, width, i):
    """Water from the nozzle a to the point b."""
    dx, dy = b[0]-a[0], b[1]-a[1]
    n = max(1., (dx*dx+dy*dy)**.5)
    px, py = -dy/n, dx/n
    shape = [(a[0]+px*4, a[1]+py*4), (b[0]+px*width/2, b[1]+py*width/2), (b[0]-px*width/2, b[1]-py*width/2), (a[0]-px*4, a[1]-py*4)]
    r = width*.62
    x0, y0 = int(min(a[0], b[0]-r))-6, int(min(a[1], b[1]-r))-6
    x1, y1 = int(max(a[0], b[0]+r))+6, int(max(a[1], b[1]+r))+6
    veil = Image.new("L", (x1-x0, y1-y0), 0)
    d = ImageDraw.Draw(veil)
    d.polygon([(p-x0, q-y0) for p, q in shape], fill=150)
    d.ellipse((b[0]-r-x0, b[1]-r-y0, b[0]+r-x0, b[1]+r-y0), fill=110)
    rng = Random(i//2)
    for _ in range(16):
        t = rng.random()*2*pi
        s = r*(.6+.5*rng.random())
        p, q = b[0]+s*cos(t)-x0, b[1]+s*sin(t)-y0
        d.ellipse((p-4, q-4, p+4, q+4), fill=235)
    f.im.paste(Image.new("RGB", veil.size, WATER), (x0, y0), veil.filter(ImageFilter.GaussianBlur(1.4)))


@smooth(-150, -64, 150, 74)
def sprayer(f, x, y, k=1., size=0., c=Y, face=1):
    """The tool that shoots water; size 0 is the first one, 1 the better one. (x, y) is the grip, the nozzle is ahead."""
    d = f.d
    q = lambda a, b: (x+face*a*k, y+b*k)
    box = lambda a, b, p, r, **kw: d.rounded_rectangle((min(q(a, b)[0], q(p, r)[0]), y+b*k, max(q(a, b)[0], q(p, r)[0]), y+r*k), **kw)
    r = max(1, round(6*k))
    box(-16, -4, 12, 46, radius=r, fill="#3c4a4c")
    box(-34, -24, 40, 6, radius=r, fill=c)
    n = mix(12, 24, size)
    box(38, -9-n/2, mix(92, 118, size), -9+n/2, radius=r, fill=STEEL)
    a = mix(92, 118, size)
    d.polygon([q(a-4, -9-n/2), q(a+16, -9-n*.95), q(a+16, -9+n*.95), q(a-4, -9+n/2)], fill="#dbe5e4")
    if size > .4:
        box(-46, -46, 16, -24, radius=r, fill=G)


def washer(f, x, y, k, target, i, band=40, size=0., tone=G, on_=True, face=1):
    """Our person with the tool; the arm stays level and the jet bends to the target."""
    person(f, x, y, k, "point", face, tone)
    a, b = joints(x, y, k, "point", face)["hand"]
    tip = (a+face*mix(98, 124, size)*k*.8, b-7*k)
    if on_:
        jet(f, tip, target, band, i)
    sprayer(f, a, b, k*.8, size, Y, face)


@smooth(-1.1, -1.1, 1.1, 1.1)
def cookie(f, x, y, r, bite=0.):
    d = f.d
    d.ellipse((x-r, y-r, x+r, y+r), fill="#b87b3e")
    d.ellipse((x-r*.93, y-r*.95, x+r*.93, y+r*.88), fill="#d79a55")
    for a, b, s in ((-.45, -.4, .13), (.2, -.55, .11), (.52, -.1, .14), (-.1, -.05, .13), (-.55, .2, .11), (.1, .45, .14), (.48, .48, .1), (-.3, .62, .1)):
        d.ellipse((x+(a-s)*r, y+(b-s)*r, x+(a+s)*r, y+(b+s)*r), fill="#5b3420")


@smooth(-190, -310, 190, 24)
def granny(f, x, y, k=1., pose="ready", face=1):
    """A grandmother: white bun, glasses, apron."""
    person.__wrapped__(f, x, y, k, pose, face, "#b88fc9", None, "#e9ecea")
    a, b = joints(x, y, k, pose, face)["head"]
    d = f.d
    d.ellipse((a-face*30*k-15*k, b-44*k, a-face*30*k+15*k, b-14*k), fill="#e9ecea")
    w = max(1, round(3*k))
    d.ellipse((a+face*13*k-9*k, b-12*k, a+face*13*k+9*k, b+6*k), outline="#2a1d16", width=w)
    d.line((a+face*4*k, b-3*k, a-face*16*k, b-5*k), fill="#2a1d16", width=w)


@smooth(-120, -150, 120, 10)
def farm(f, x, y, k=1.):
    d = f.d
    d.rectangle((x-112*k, y-16*k, x+112*k, y), fill="#7a5a3a")
    for q in range(7):
        a = x+(-100+q*18)*k
        d.line((a, y-14*k, a, y-50*k), fill="#7fc07c", width=max(2, round(6*k)))
        cookie.__wrapped__(f, a, y-54*k, 11*k)
    d.rectangle((x+36*k, y-84*k, x+104*k, y-14*k), fill="#c7523f")
    d.polygon([(x+26*k, y-80*k), (x+70*k, y-126*k), (x+114*k, y-80*k)], fill="#8b3a30")
    d.rectangle((x+56*k, y-52*k, x+84*k, y-14*k), fill=CREAM)


def tiles(f, x, y, cols, rows, s, done, glowing=True, i=0):
    """Dirty floor tiles cleaned one after another; the next one is lit."""
    for q in range(cols*rows):
        r, a = divmod(q, cols)
        box = (x+a*s+3, y+r*s+3, x+(a+1)*s-3, y+(r+1)*s-3)
        if q < done:
            f.d.rounded_rectangle(box, radius=8, fill="#bfe0d6")
            f.line(box[0]+s*.2, box[1]+s*.32, box[0]+s*.36, box[1]+s*.16, WHITE, 5)
        else:
            f.d.rounded_rectangle(box, radius=8, fill=tint(MUD, "#7b6248", (q*37 % 10)/10))
            f.d.ellipse((box[0]+s*.2, box[1]+s*.3, box[0]+s*.55, box[1]+s*.6), fill=tint(MUD, BG, .25))
        if glowing and q == int(done):
            frame_box(f, box, Y, 6+round(2*sin(i/8)), 8)


def messy(f, box, u):
    """A room that is put in order as u goes from 0 to 1."""
    x0, y0, x1, y1 = box
    w, h = x1-x0, y1-y0
    p = lambda a, b: (x0+a*w, y0+b*h)
    f.d.rectangle(box, fill=tint("#8d8064", "#e6d9b4", ramp(u, 0., .3) if u < .3 else 1.))
    f.d.rectangle((x0, y0+.78*h, x1, y1), fill=tint("#5d4a38", "#a9794f", u))
    part = lambda a: eased(clamp((u-a)/.22))
    f.d.rectangle((*p(.62, .14), *p(.9, .46)), fill="#8fcbdf", outline="#8e6340", width=7)
    f.line(*p(.76, .14), *p(.76, .46), "#8e6340", 5)
    v = part(.3)                                                          # a picture that hangs crooked
    a, b = p(.2, .27)
    t = (1-v)*.42
    q = [(-70, -46), (70, -46), (70, 46), (-70, 46)]
    f.d.polygon([(a+m*cos(t)-n*sin(t), b+m*sin(t)+n*cos(t)) for m, n in q], fill="#4f8fd0", outline="#8e6340")
    f.d.polygon([(a+m*.6*cos(t)-n*.5*sin(t), b+m*.6*sin(t)+n*.5*cos(t)) for m, n in q], fill="#f8d682")
    f.d.rounded_rectangle((*p(.36, .6), *p(.72, .84)), radius=22, fill="#4c8a78")          # a sofa
    f.d.rounded_rectangle((*p(.32, .68), *p(.4, .88)), radius=16, fill="#3d7365")
    f.d.rounded_rectangle((*p(.68, .68), *p(.76, .88)), radius=16, fill="#3d7365")
    f.d.rectangle((*p(.05, .5), *p(.25, .53)), fill="#8e6340")                              # a shelf and its books
    for m, (c, lay) in enumerate(((R, (.1, .92)), (Y, (.27, .9)), (G, (.52, .94)), (PURPLE, (.84, .9)))):
        v = part(.36+.12*m)
        a, b = p(mix(lay[0], .075+.045*m, v), mix(lay[1], .43, v))
        r = (1-v)*(1.3 if m % 2 else -1.25)
        q = [(-14, -38), (14, -38), (14, 38), (-14, 38)]
        f.d.polygon([(a+m_*cos(r)-n_*sin(r), b+m_*sin(r)+n_*cos(r)) for m_, n_ in q], fill=c)
    if u < .3:
        for m, n in ((.45, .5), (.12, .12), (.8, .62)):
            for r in (18, 34, 50):
                f.d.arc((*[v-r for v in p(m, n)], *[v+r for v in p(m, n)]), 20, 150, fill="#6d6048", width=4)
    frame_box(f, box, GRID, 5, 8)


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


def icon(f, q, x, y, k=1., i=0):
    """The four kinds of work: repairing, growing, tidying, washing."""
    if q == 0:
        f.d.ellipse((x-62*k, y-62*k, x+62*k, y+62*k), fill="#2b3334")
        f.d.ellipse((x-38*k, y-38*k, x+38*k, y+38*k), fill="#cfd8da")
        for a in range(5):
            t = a*2*pi/5+i/50
            f.d.ellipse((x+22*k*cos(t)-6*k, y+22*k*sin(t)-6*k, x+22*k*cos(t)+6*k, y+22*k*sin(t)+6*k), fill="#5b686b")
    elif q == 1:
        cookie(f, x, y, 62*k)
    elif q == 2:
        house(f, x, y+66*k, .82*k)
    else:
        sprayer(f, x-26*k, y+6*k, .9*k, 0.)
        for a in range(3):
            f.d.ellipse((x+(70+10*a)*k-7*k, y+(-22+20*a)*k-7*k, x+(70+10*a)*k+7*k, y+(-22+20*a)*k+7*k), fill=WATER)


def cycle(f, i, x, y, rx, ry, shown=(1., 1., 1., 1.), arrows=1., lit=None, size=1.):
    """Work, money, tool, easier work, and back to work."""
    spots = [(x, y-ry), (x+rx, y), (x, y+ry), (x-rx, y)]
    names = ("일", "돈", "도구", "쉬워진 일")
    tones = (WHITE, Y, G, BLUE)
    r = 104*size
    for q in range(4):
        u = clamp(arrows*4-q)
        if u > 0:
            a0 = -pi/2+q*pi/2
            gap = .36
            pts = [(x+rx*cos(a0+gap+(pi/2-2*gap)*t/18), y+ry*sin(a0+gap+(pi/2-2*gap)*t/18)) for t in range(19)]
            traced(f, pts, u, Y, 10, True)
    for q, (a, b) in enumerate(spots):
        if shown[q] <= 0:
            continue
        keep = f.im.copy() if shown[q] < 1 else None
        hot = lit == q
        f.d.ellipse((a-r, b-r, a+r, b+r), fill=tint(DEEP, tones[q], .22 if hot else 0.), outline=tones[q], width=8 if hot else 5)
        if q == 0:
            person(f, a-16*size, b+32*size, .42*size, "point", 1, G)
            h = joints(a-16*size, b+32*size, .42*size, "point")["hand"]
            sprayer(f, h[0], h[1], .36*size, 0.)
        elif q == 1:
            for e in range(3):
                coin(f, a-28*size+28*size*e, b-22*size-(12*size if e == 1 else 0), 30*size, .5*sin(i/30+e) if hot else 0)
        elif q == 2:
            sprayer(f, a-26*size, b-22*size, .74*size, 1.)
        else:
            f.d.rectangle((a-54*size, b-62*size, a+54*size, b+16*size), fill=MUD)
            f.d.rectangle((a-54*size, b-62*size, a+54*size*(1 if hot else .3), b-10*size), fill=WALLC)
        f.text(a, b+58*size, names[q], 34, tones[q])
        if keep is not None:
            blended(f, keep, shown[q])


# ---- 01 · ranch work ------------------------------------------------------------------------------------------

def put_off(f, i, u):
    """A person turned away from a messy room, washing a car on a screen."""
    messy(f, (86, 196, 700, 690), 0.)
    f.text(393, 738, "우리 집", 44, M)
    f.d.rounded_rectangle((1090, 196, 1834, 660), radius=22, fill="#26332f")
    f.d.rectangle((1112, 218, 1812, 638), fill="#17342c")
    p, total, _ = washed(f, "car", 1168, 290, .78, 56, i*13 % 5200)
    f.d.rectangle((1420, 660, 1504, 706), fill="#26332f")
    f.d.rounded_rectangle((1330, 700, 1594, 720), radius=8, fill="#26332f")
    f.text(1462, 768, "게임 속", 44, Y)
    person(f, 896, 860, 1.72, "point", 1, G)
    a, b = joints(896, 860, 1.72, "point")["hand"]
    f.d.rounded_rectangle((a-34, b-22, a+34, b+22), radius=16, fill="#cfd8da")
    f.d.ellipse((a-22, b-10, a-6, b+6), fill="#3c4a4c")
    f.d.ellipse((a+8, b-8, a+20, b+4), fill=R)


def s01(grab, i, n):
    c, k, v = cue("01", i)
    if k <= 2:
        m, t, run = at("01", i)
        f = Frame("일인데 놀이", tagged(RANCHBY, run))
        src = grab(m, t)
        shot(f, src, B2)
        have = (4 if t >= FOUR else 3) if t < 10 else next((v_ for s_, v_ in reversed(OUT) if t >= s_), 4)
        aside(f, 220, "통에 담긴 슬라임", 38, M)
        aside(f, 330, str(have), 130, Y if t < 10 else WHITE)
        pic(f, src, 1545, 430, 126, 191, SLOT)
        frame_box(f, (1545, 430, 1671, 621), Y, 5, 8)
        frame_box(f, area(SLOT, B2), Y, 5, 8)
        if k == 0:
            said(f, N2, 710, "빨아들인다", 56, G, i, c[0]+12)
        elif k == 1:
            said(f, N2, 710, "내려놓는다", 56, G, i, c[1]+40)
        else:
            said(f, N2, 710, "목장 일", 62, Y, i, c[2]+6)
        return f.im
    f = Frame("일인데 놀이", DRAWN)
    if k <= 4:
        put_off(f, i, v)
        if k == 4:
            said(f, 1462, 838, "왜 밤새 할까?", 60, Y, i, c[4]+20)
        else:
            said(f, 393, 806, "나중에…", 44, WHITE, i, c[3]+20)
    else:
        for q, (name, more, tone) in enumerate((("일 자체가", "즐겁다", G), ("일한 만큼", "불어난다", Y))):
            x = 500+920*q
            u = ramp(i, c[5]+6 if q == 0 else when(c, 5, .5), 14)
            if u <= 0:
                continue
            keep = f.im.copy()
            panel(f, (x-400, 190, x+400, 650), DEEP, tone, 5, 26)
            if q == 0:
                p, *_ = washed(f, "car", x-130, 270, .62, 60, (i-c[5])*16)
                washer(f, x-268, 560, .86, p, i, 34)
            else:
                for e in range(5):
                    if i > c[5]+60+e*12:
                        for z in range(e+1):
                            coin(f, x-280+e*140, 500-z*46, 40)
            f.text(x, 610, f"{name} {more}", 48, tone)
            blended(f, keep, u)
        for q, s in enumerate(("아는 일", "이익", "푹 빠짐", "끝")):
            u = ramp(i, c[6]+8+q*14, 12)
            if u > 0:
                keep = f.im.copy()
                panel(f, (106+436*q, 700, 506+436*q, 850), DEEP, GRID, 4, 18)
                f.text(306+436*q, 776, s, 50, WHITE)
                blended(f, keep, u)
    return f.im


# ---- 02 · what the scales leave out ---------------------------------------------------------------------------

def s02(grab, i, n):
    c, k, v = cue("02", i)
    f = Frame("저울에 담기지 않는 재미", DRAWN)
    if k <= 2:
        cost = ramp(i, when(c, 1, .4), 14)
        tilt = -.24*(1-cost)+.1*sin(i/38)*cost if i > c[1] else -.24
        away = eased(ramp(i, c[2]+8, 24))
        x = mix(960, 560, away)
        scales(f, x, 850, mix(1.95, 1.5, away), tilt, G, R, (ramp(i, c[0]+8, 14), cost))
        if k < 2:
            said(f, 380, 230, "얻는 것", 66, G, i, c[1]+4)
            said(f, 1540, 230, "내놓는 것", 66, R, i, when(c, 1, .4))
            if k == 0:
                said(f, 960, 230, "위험과 보상", 76, Y, i, c[0]+30)
        else:
            u = ramp(i, c[2]+30, 16)
            keep = f.im.copy()
            dashed(f, (1130, 300, 1770, 800), Y, 6, 30)
            f.text(1450, 480, "?", 190, Y)
            f.text(1450, 660, "저울 밖의 재미", 54, WHITE)
            blended(f, keep, u)
    else:
        lost = 1-.92*eased(ramp(i, c[3]+4, 40))
        scales(f, 420, 780, 1.24, -.24*(1-lost), G, R, (1., lost))
        f.text(420, 230, "내놓는 것이 거의 없다", 48, R)
        f.d.rounded_rectangle((900, 190, 1834, 800), radius=26, fill=NIGHT, outline=GRID, width=5)
        p, *_ = washed(f, "home", 1190, 330, .8, 42, (i-c[3])*17)
        washer(f, 1010, 760, 1.15, p, i, 30)
        said(f, 1366, 850, "그런데도 손을 뗄 수 없다", 52, Y, i, c[4]+6)
        said(f, 420, 850, "잃을 것도 없는데", 46, WHITE, i, c[3]+20)
    return f.im


# ---- 03 · pushed and not pushed -------------------------------------------------------------------------------

def s03(grab, i, n):
    c, k, v = cue("03", i)
    m, t, run = at("03", i)
    if k <= 3:
        f = Frame("쫓기는 일", tagged(COOKBY, run))
        src = grab(m, t)
        shot(f, src, B2)
        aside(f, 210, "서로 다른 부엌", 34, M)
        if k == 0:
            said(f, N2, 420, "함께", 60, WHITE, i, c[0]+10)
            said(f, N2, 500, "요리한다", 60, WHITE, i, c[0]+10)
        elif k == 1:
            frame_box(f, area(TIMER, B2), Y, 6, 8)
            pic(f, src, 1433, 360, 350, 113, TIMER)
            frame_box(f, (1433, 360, 1783, 473), Y, 5, 8)
            aside(f, 540, "남은 시간", 54, Y)
        elif k == 2:
            said(f, N2, 460, "불!", 130, R, i, c[2]+8)
        else:
            said(f, N2, 360, "시간", 60, Y, i, c[2])
            said(f, N2, 450, "불", 60, R, i, c[2])
            said(f, N2, 540, "부딪힘", 60, WHITE, i, c[3]+20)
            said(f, N2, 680, "= 재미", 64, G, i, when(c, 3, .5))
        return f.im
    f = Frame("쫓기는 일과 쫓기지 않는 일", "왼쪽 정지 화면   ·   오른쪽 우리 그림")
    shot(f, grab(m, t), LEFT)
    f.d.rectangle(RIGHT, fill=NIGHT)
    p, *_ = washed(f, "car", 1240, 380, .72, 46, (i-c[4])*13)
    washer(f, 1090, 660, 1.18, p, i, 34)
    frame_box(f, RIGHT, G, 6, 8)
    clock(f, 1740, 282, 52, 0.)
    cross(f, 1740, 282, 44, R, 10)
    f.text(516, 736, "시계와 불이 쫓는다", 50, R)
    f.text(1404, 736, "쫓는 것이 없다", 50, G)
    said(f, 960, 836, "그런데도 멈추지 않는다", 62, Y, i, c[5]+6)
    return f.im


# ---- 04 · repairing -------------------------------------------------------------------------------------------

@smooth(-70, -70, 70, 70)
def wheel(f, x, y, k=1., worn=False, turn=0.):
    tyre(f.d, x, y, k, worn)
    for a in range(5):
        t = a*2*pi/5+turn
        f.d.ellipse((x+24*k*cos(t)-5*k, y+24*k*sin(t)-5*k, x+24*k*cos(t)+5*k, y+24*k*sin(t)+5*k), fill="#5b686b" if not worn else "#5a3b28")


@lru_cache(None)
def bare_car():
    return layer(760, 334, lambda d, s: car_lines(d, s, False))


def s04(grab, i, n):
    c, k, v = cue("04", i)
    f = Frame("고치는 일", DRAWN)
    down = eased(ramp(i, c[4]+4, 40))
    lift = mix(330, 498, down)
    x = 210
    f.line(86, 826, 1834, 826, GRID, 6)
    f.d.rectangle((x+330, lift+262, x+430, 826), fill="#55686a")                            # the lift
    f.d.rounded_rectangle((x+120, lift+254, x+640, lift+276), radius=8, fill=Y)
    car = bare_car()
    f.im.paste(car, (x, round(lift)), car)
    hub = (x+578, lift+262)
    wheel(f, x+178, lift+262, 1., False, i/14*down)
    seat = (1090, 640)                                                                      # on the bench
    f.d.rounded_rectangle((960, 704, 1330, 730), radius=8, fill="#a7774c")
    for a in (990, 1284):
        f.d.rectangle((a, 730, a+18, 826), fill="#7a5636")
    off = eased(ramp(i, c[1]+4, 34))
    drop = eased(ramp(i, c[2]+4, 24))
    q = (mix(mix(hub[0], seat[0], off), 1250, drop), mix(mix(hub[1], seat[1], off), 764, drop)-70*sin(pi*off))
    new = eased(ramp(i, when(c, 2, .3), 34))
    wheel(f, *q, 1., True)
    if new > 0:
        wheel(f, mix(1190, hub[0], new), mix(560, hub[1], new)-60*sin(pi*new), 1., False, i/14*down)
    pose = "point" if k in (0, 2) else "think" if k == 1 else "cheer" if k == 4 else "stand"
    person(f, 1420, 826, 1.5, pose, -1, G)
    if k == 1:
        a = when(c, 1, .5)
        ring(f, *seat, 92, Y, ramp(i, a, 16), 7)
        chip(f, seat[0], 494, "닳았나?", 44, Y, "c", ramp(i, a, 12))
    if k == 2:
        chip(f, 1120, 494, "새것", 44, G, "c", ramp(i, when(c, 2, .3), 12))
    for q_, (word, a) in enumerate((("점수를 깎는다", .15), ("시간이 다 된다", .4), ("처음부터 다시", .62))):
        u = ramp(i, when(c, 3, a), 12)
        if u > 0 and k == 3:
            keep = f.im.copy()
            y = 250+92*q_
            f.text(1660, y, word, 42, M)
            f.line(1500, y, 1820, y, R, 6)
            blended(f, keep, u)
    if k == 4:
        said(f, 1640, 300, "고치는 일", 60, Y, i, c[4]+8)
        said(f, 1640, 380, "자체가 즐겁다", 54, G, i, when(c, 4, .4))
    if k == 0:
        said(f, 1660, 300, "카 메카닉", 50, WHITE, i, c[0]+8)
        said(f, 1660, 366, "시뮬레이터", 50, WHITE, i, c[0]+8)
    return f.im


# ---- 05 · growing ---------------------------------------------------------------------------------------------

def s05(grab, i, n):
    c, k, v = cue("05", i)
    f = Frame("불어나는 일", DRAWN)
    beat = (i % 26)/26
    push = max(0., sin(beat*pi*2)) if k <= 1 else 0.
    cookie(f, 330, 420, 188-8*push)
    if k <= 1:
        pointer(f, 392, 500+16*(1-push), 1.5, push)
        for q in range(3):
            u = (beat+q/3) % 1
            cookie(f, 330+(-120+120*q)*(.7+u), 210-26*u, 24*(1-u*.4))
    f.text(330, 716, "쿠키", 54, WHITE)
    helpers = ((c[1]+16, "할머니"), (c[2]+6, "농장"), (when(c, 2, .36), "광산"), (when(c, 2, .66), "공장"), (c[3]+14, "차원문"))
    for q, (a, name) in enumerate(helpers):
        u = ramp(i, a, 14)
        if u <= 0:
            continue
        x = 710+250*q
        keep = f.im.copy()
        y = 580
        if q == 0:
            granny(f, x-14, y, 1.06, "ready", 1)
            cookie(f, x+78, y-118, 34)
        elif q == 1:
            farm(f, x, y, 1.08)
        elif q == 2:
            cave(f, x, y, .92)
            pickaxe(f, x+62, y-30, 1., .5*sin(i/8))
        elif q == 3:
            factory(f, x, y, .92, BLUE)
        else:
            portal(f, x, y-134, .64, eased(ramp(i, a+8, 30)), "?", PURPLE)
        if q < 4 or i > a+30:
            for e in range(2):
                w = ((i+e*30+q*17) % 60)/60
                cookie(f, x+(-20+40*e), y-272-60*w, 15*(1-.5*w))
        f.text(x, 628, name, 44, Y if q == 4 else WHITE)
        blended(f, keep, u)
    f.line(620, 860, 1834, 860, GRID, 5)
    grown = clamp((i-c[1])/max(1, c[5]-c[1]))
    pts = [(620+1200*t/60, 852-170*(2.718**(3.6*t/60)-1)/(2.718**3.6-1)) for t in range(61)]
    traced(f, pts, grown, G, 9, True)
    f.text(330, 836, "버는 양", 48, G)
    if k == 4:
        said(f, 960, 740, "갈수록 가파르게", 48, G, i, c[4]+10)
    if k == 5:
        said(f, 960, 740, "할머니에서 차원문까지", 48, Y, i, c[5]+6)
    return f.im


# ---- 06 · cleaning --------------------------------------------------------------------------------------------

def s06(grab, i, n):
    c, k, v = cue("06", i)
    f = Frame("치우는 일", DRAWN)
    if k == 0:
        messy(f, (330, 190, 1590, 800), clamp((i-20)/max(1, c[1]-50)))
        chip(f, 960, 850, "하우스 플리퍼   ·   치우고 고친다", 46, Y, "c", ramp(i, 6, 12))
        return f.im
    if k == 2:
        for q, (kind, name) in enumerate((("car", "자동차"), ("home", "집"), ("park", "공원"))):
            u = ramp(i, c[2]+q*18, 10)
            if u > 0:
                keep = f.im.copy()
                x = 96+592*q
                panel(f, (x, 250, x+544, 640), NIGHT, GRID, 4, 18)
                washed(f, kind, x+30, 330, .64, 70, (i-c[2]-q*14)*34)
                f.text(x+272, 700, name, 54, WHITE)
                blended(f, keep, u)
        return f.im
    # one car: the last stain goes away when cue 4 says so
    f.line(86, 838, 1834, 838, GRID, 6)
    k_ = 1.36
    total = along(path(760, 334, 48), 0)[1]
    last = when(c, 4, .55)
    share = mix(.0, .30, clamp((i-c[1])/(c[2]-c[1]))) if k == 1 else mix(.30, .93, clamp((i-c[3])/(c[4]-c[3]))) if k == 3 else mix(.93, 1.01, clamp((i-c[4])/(last-c[4])))
    p, _, done = washed(f, "car", 700, 382, k_, 48, total*share)
    washer(f, 330, 838, 1.72, p, i, 62, 0., G, done < 1)
    if k == 1:
        said(f, 960, 240, "파워워시 시뮬레이터   ·   물로 씻는다", 50, Y, i, c[1]+6)
    if k == 3:
        said(f, 960, 240, "지나간 자리만 깨끗하다", 60, WATER, i, c[3]+10)
    if k == 4:
        if done >= 1:
            for q in range(6):
                u = ramp(i, last+4+q*5, 10)
                burst(f, 790+170*q, 440+(80 if q % 2 else 0)-30*(q == 3), .5*u, WHITE, i/30)
        said(f, 960, 240, "마지막 얼룩까지!", 66, Y, i, last)
    return f.im


# ---- 07 · four things in common -------------------------------------------------------------------------------

FOURS = (("현실에 있는 일", G), ("할수록 이익", Y), ("푹 빠진다", BLUE), ("시간이 아깝다", R))


def emblem(f, q, x, y, k, i):
    if q == 0:
        icon(f, 0, x-60*k, y, .8*k, i)
        icon(f, 3, x+50*k, y, .8*k, i)
    elif q == 1:
        for e in range(3):
            for z in range(e+1):
                coin(f, x-80*k+80*k*e, y+48*k-z*42*k, 34*k)
    elif q == 2:
        person(f, x, y+86*k, .72*k, "duck", 1, G)
        ring(f, x, y+10*k, (96+6*sin(i/16))*k, BLUE, 1., 6)
    else:
        clock(f, x, y, 72*k, (i % 240)/240)


def s07(grab, i, n):
    c, k, v = cue("07", i)
    f = Frame("네 가지 닮은 점", DRAWN)
    for q in range(4):
        icon(f, q, 420+360*q, 250, .92, i)
    marks = (c[1]+6, when(c, 1, .5), c[2]+6, when(c, 2, .5))
    for q, (name, tone) in enumerate(FOURS):
        x = 306+436*q
        u = ramp(i, marks[q], 14)
        panel(f, (x-200, 380, x+200, 760), DEEP, tone if u > .5 else GRID, 6 if u > .5 else 4, 22)
        if u <= 0:
            f.text(x, 570, str(q+1), 110, FAINT)
            continue
        keep = f.im.copy()
        f.d.rounded_rectangle((x-190, 390, x+190, 750), radius=18, fill=tint(DEEP, tone, .1))
        emblem(f, q, x, 530, 1., i)
        f.text(x, 700, name, 46, tone)
        blended(f, keep, u)
    if k == 3:
        u = ramp(i, c[3]+6, 24)
        traced(f, [(106, 800), (942, 800)], 1., Y, 9)
        f.text(524, 846, "원인", 46, Y)
        traced(f, [(980, 800), (1080, 800)], ramp(i, when(c, 3, .4), 14), Y, 10, True)
        w = ramp(i, when(c, 3, .5), 14)
        traced(f, [(1110, 800), (1814, 800)], w, WHITE, 9)
        said(f, 1462, 846, "따라오는 것", 46, WHITE, i, when(c, 3, .55))
    return f.im


# ---- 08 · the finished picture comes first --------------------------------------------------------------------

def cloud(f, box, dots):
    f.d.rounded_rectangle(box, radius=70, fill="#1d3a40", outline=WHITE, width=6)
    for x, y, r in dots:
        f.d.ellipse((x-r, y-r, x+r, y+r), fill="#1d3a40", outline=WHITE, width=5)


@smooth(-200, -260, 200, 10)
def gadget(f, x, y, k=1., turn=0.):
    """A machine nobody has seen before."""
    d = f.d
    p = lambda a, b: (x+a*k, y+b*k)
    d.rounded_rectangle((*p(-130, -150), *p(90, 0)), radius=max(1, round(30*k)), fill="#6d5a86")
    d.polygon([p(90, -110), p(178, -196), p(190, -150), p(90, -50)], fill="#8b76a8")
    d.ellipse((*p(-104, -230), *p(-10, -136)), fill="#c9b27c")
    for a in range(6):
        t = a*pi/3+turn
        d.line([p(-57, -183), p(-57+58*cos(t), -183+58*sin(t))], fill="#8e7243", width=max(2, round(12*k)))
    for q, c in enumerate((R, Y, G)):
        d.ellipse((*p(-96+62*q, -92), *p(-60+62*q, -56)), fill=c)
    d.rectangle((*p(-104, -34), *p(60, -18)), fill="#4b3d5e")


def s08(grab, i, n):
    c, k, v = cue("08", i)
    f = Frame("이미 아는 일", DRAWN)
    f.line(86, 838, 1834, 838, GRID, 6)
    strange = k == 2
    if strange:
        gadget(f, 1300, 838, 1.5, i/20)
        person(f, 480, 838, 1.6, "think", 1, G)
        cloud(f, (590, 190, 1010, 450), ((585, 470, 16), (555, 505, 10)))
        f.text(800, 318, "?", 190, Y)
        said(f, 1450, 300, "무엇이 끝일까?", 60, WHITE, i, when(c, 2, .45))
        return f.im
    go = c[4]+30
    share = max(0, i-go)*24
    p, *_ = washed(f, "car", 930, 480, 1.07, 60, share)
    if k >= 4:
        washer(f, 480, 838, 1.6, p, i, 60, 0., G, i > go)
    else:
        person(f, 480, 838, 1.6, "stand" if k == 0 else "think", 1, G)
    u = ramp(i, when(c, 1, .45), 16) if k <= 1 else 1.
    if u > 0:
        keep = f.im.copy()
        cloud(f, (560, 176, 1060, 440), ((565, 465, 16), (540, 505, 10)))
        shown = 1. if k != 3 else clamp(ramp(i, c[3]+20, 60))
        clean, _ = pictures("car")
        small = clean.resize((418, 184), Image.Resampling.LANCZOS)
        if k == 3 and shown < 1:                                            # the mind fills in the rest
            w = round(418*(.35+.65*shown))
            f.im.paste(small.crop((0, 0, w, 184)), (601, 216), small.crop((0, 0, w, 184)))
            dashed(f, (601+w, 226, 1019, 392), M, 4, 18)
        else:
            f.im.paste(small, (601, 216), small)
        blended(f, keep, u)
    if k == 0:
        said(f, 1450, 300, "1", 120, G, i, 6)
        said(f, 1450, 410, "현실에 있는 일", 58, G, i, 14)
    elif k == 1:
        said(f, 1450, 300, "아직 더러운데", 54, WHITE, i, c[1]+6)
        said(f, 1450, 380, "깨끗한 모습이 보인다", 50, G, i, when(c, 1, .5))
    elif k == 3:
        said(f, 1450, 330, "빈 곳을 채운다", 58, G, i, when(c, 3, .4))
    else:
        said(f, 1450, 300, "끝난 모습이 먼저", 54, G, i, c[4]+4)
        said(f, 1450, 380, "그래서 할 일도 보인다", 50, Y, i, when(c, 4, .5))
    return f.im


# ---- 09 · one look at the rod ---------------------------------------------------------------------------------

def follow(keys, t):
    for (a, p), (b, q) in zip(keys, keys[1:]):
        if t <= b:
            u = clamp((t-a)/(b-a))
            return mix(p[0], q[0], u), mix(p[1], q[1], u)
    return keys[-1][1]


def s09(grab, i, n):
    c, k, v = cue("09", i)
    m, t, run = at("09", i)
    f = Frame("낚싯대를 보면", tagged(FISHBY, run))
    src = grab(m, t)
    if k <= 3:
        shot(f, src, B2)
        if k == 1:
            ring(f, *on(follow(FLOAT, t), B2), 112, Y, ramp(i, c[1]+4, 14), 7)
        if k == 0:
            said(f, N2, 470, "낚시", 84, WHITE, i, c[0]+10)
        elif k == 1:
            said(f, N2, 420, "물고기 그림자가", 48, WHITE, i, c[1]+4)
            said(f, N2, 496, "다가온다", 60, Y, i, c[1]+10)
        elif k == 2:
            said(f, N2, 420, "물면", 56, WHITE, i, c[2]+4)
            said(f, N2, 500, "당긴다", 76, Y, i, when(c, 2, .25))
            said(f, N2, 640, "아무도 안 가르쳤는데", 40, M, i, when(c, 2, .55))
        else:
            said(f, N2, 470, "올라왔다!", 72, G, i, c[3]+56)
        return f.im
    u = eased(ramp(i, c[4], 18))
    box = tuple(round(mix(a, b, u)) for a, b in zip(B2, TOP))
    shot(f, src, box)
    if u >= 1:
        f.text(496, 672, "실제로 잡은 물고기", 44, G)
        person(f, 1160, 850, 1.36, "point", 1, G)
        a, b = joints(1160, 850, 1.36, "point")["hand"]
        f.line(a-16, b+14, a+150, b-120, "#c08a55", 9)
        f.line(a+150, b-120, a+176, 850, WHITE, 3)
        f.d.ellipse((a+120, 838, a+430, 872), fill="#2b6fb0")
        w = ramp(i, c[4]+26, 14)
        if w > 0:
            keep = f.im.copy()
            cloud(f, (1210, 176, 1690, 436), ((1210, 462, 15), (1190, 500, 10)))
            pic(f, src, 1330, 200, 240, 212, (860, 385, 1080, 579))
            frame_box(f, (1330, 200, 1570, 412), G, 4, 8)
            blended(f, keep, w)
        said(f, 1600, 640, "이미 떠올린 모습", 46, Y, i, c[4]+30)
        said(f, 496, 770, "기대한 그대로", 60, Y, i, when(c, 4, .55))
    return f.im


# ---- 10 · the circle ------------------------------------------------------------------------------------------

def s10(grab, i, n):
    c, k, v = cue("10", i)
    f = Frame("이익의 고리", DRAWN)
    marks = (c[1]+2, when(c, 1, .5), when(c, 2, .3), when(c, 3, .4))
    shown = tuple(ramp(i, a, 14) for a in marks)
    arrows = sum(ramp(i, a, 20) for a in (marks[1]-10, marks[2]-14, marks[3]-14, c[4]+10))/4
    lit = None
    if k >= 4:
        lit = int((i-c[4])/28) % 4
    elif k > 0:
        lit = max([-1]+[q for q in range(4) if i >= marks[q]])
        lit = None if lit < 0 else lit
    cycle(f, i, 960, 520, 520, 250, shown, arrows, lit, 1.12)
    if k == 0:
        said(f, 960, 470, "2", 150, Y, i, 4)
        said(f, 960, 610, "할수록 이익", 64, Y, i, 14)
    elif k <= 3:
        word = ("일하면 돈이 된다", "돈은 도구가 된다", "도구는 일을 덜어 준다")[k-1]
        said(f, 960, 520, word, 48, WHITE, i, c[k]+8)
    elif k == 4:
        said(f, 960, 520, "다시 일하고 싶다", 56, Y, i, c[4]+10)
    else:
        named(f, i, c[5], n-6, "Core Loop", "코어 루프", "게임에서 되풀이되는 중심 고리", Y, 960, 520)
    return f.im


# ---- 11 · what is missing is the next job ---------------------------------------------------------------------

def s11(grab, i, n):
    c, k, v = cue("11", i)
    m, t, run = at("11", i)
    f = Frame("모자란 만큼이 할 일", tagged(RANCHBY, run))
    src = grab(m, t)
    if k <= 3:
        shot(f, src, B2)
        for a, box, tone, word, y in ((when(c, 1, .05), COST, Y, "값", 250), (when(c, 1, .5), MONEY, WHITE, "가진 돈", 430), (c[2]+8, PLORT, R, "재료", 610)):
            u = ramp(i, a, 12)
            if u <= 0:
                continue
            keep = f.im.copy()
            frame_box(f, area(box, B2, grow=4), tone, 5, 8)
            w = 300
            h = round(w*(box[3]-box[1])/(box[2]-box[0]))
            f.text(N2, y-46, word, 38, tone)
            pic(f, src, N2-w//2, y-16, w, min(h, 110), box)
            frame_box(f, (N2-w//2, y-16, N2+w//2, y-16+min(h, 110)), tone, 4, 6)
            blended(f, keep, u)
        if k == 0:
            said(f, N2, 420, "새 장비를", 54, WHITE, i, c[0]+30)
            said(f, N2, 496, "사고 싶다", 60, Y, i, c[0]+36)
        if k == 3:
            frame_box(f, area(NOPE, B2, grow=6), R, 7, 8)
            said(f, N2, 790, "아직 못 산다", 58, R, i, c[3]+4)
    elif k == 4:
        shot(f, src, TOP)
        f.text(COL, 220, "모자란 것", 46, R)
        f.text(COL-170, 330, "돈", 48, WHITE)
        f.text(COL+150, 330, "200", 66, Y)
        f.text(COL-170, 430, "재료", 48, WHITE)
        f.text(COL+150, 430, "10개", 66, Y)
        traced(f, [(COL, 490), (COL, 590)], ramp(i, when(c, 4, .35), 16), G, 12, True)
        said(f, COL, 660, "다음 할 일", 76, G, i, when(c, 4, .45))
        said(f, COL, 750, "슬라임을 더 모은다", 48, WHITE, i, when(c, 4, .65))
        f.text(496, 672, "450 가운데 250이 있다", 42, M)
    else:
        shot(f, src, B2)
        said(f, N2, 420, "다시", 60, WHITE, i, c[5]+4)
        said(f, N2, 500, "목장으로", 72, G, i, c[5]+8)
    return f.im


# ---- 12 · only the jet is wider -------------------------------------------------------------------------------

def s12(grab, i, n):
    c, k, v = cue("12", i)
    if k <= 3:
        f = Frame("같은 벽, 다른 도구", DRAWN)
        speed = along(path(760, 420, 84), 0)[1]/max(1, when(c, 3, .35)-c[1])   # the wide jet is done inside cue 3
        dist = max(0, i-c[1])*speed
        for q, (x, band, size, name) in enumerate(((100, 42, 0., "처음 도구"), (1000, 84, 1., "새 도구"))):
            p, total, done = washed(f, "wall", x, 190, .97, band, dist)
            a = max(x+30, min(x+660, p[0]-60))
            nozzle = (a, 742)
            if i > c[1] and done < 1:
                jet(f, (nozzle[0]+16, 700), p, band*.97, i)
            sprayer(f, *nozzle, .9, size)
            f.text(x+368, 840, name, 48, WHITE if q == 0 else G)
            chip(f, x+590, 770, f"{round(100*done)}% 깨끗", 42, G if done >= 1 else WHITE)
            if done >= 1:
                tick(f, x+368, 390, 70, G, 20)
            if k == 2:
                keep = f.im.copy()
                f.line(x+740, 192, x+740, 190+band*.97, R, 12)
                f.line(x+722, 192, x+752, 192, R, 6)
                f.line(x+722, 190+band*.97, x+752, 190+band*.97, R, 6)
                chip(f, x+700, 192+band*.485, "한 번에 이만큼", 40, Y, "r", 1., .86)
                blended(f, keep, ramp(i, c[2]+8, 12))
        return f.im
    if k <= 5:
        f = Frame("폭이 그대로라면", DRAWN)
        dist = (i-c[4])*22
        for q, (x, name, price, tone) in enumerate(((100, "처음 도구", "0", WHITE), (1000, "비싼 도구", "450", R))):
            p, _, done = washed(f, "wall", x, 190, .97, 42, dist)
            a = max(x+30, min(x+660, p[0]-60))
            jet(f, (a+16, 700), p, 41, i)
            sprayer(f, a, 742, .9, 0., Y if q == 0 else R)
            f.text(x+240, 840, name, 48, tone)
            coin(f, x+470, 840, 30)
            f.text(x+570, 840, price, 52, Y)
        if k == 5:
            keep = f.im.copy()
            shade(f, (430, 330, 1490, 520), .84)
            f.text(960, 390, "돈은 썼는데 달라진 것이 없다", 56, R)
            f.text(960, 466, "숫자만 남는다", 50, WHITE)
            blended(f, keep, ramp(i, c[5]+4, 12))
        return f.im
    f = Frame("이 고리부터", DRAWN)
    cycle(f, i, 960, 500, 470, 230, (1., 1., 1., 1.), 1., int((i-c[6])/26) % 4, 1.04)
    said(f, 960, 470, "맨 먼저", 56, WHITE, i, c[6]+20)
    said(f, 960, 548, "정할 것", 70, Y, i, when(c, 6, .4))
    return f.im


# ---- 13 · sinking in ------------------------------------------------------------------------------------------

def window(f, box, u):
    """The sky outside: day at 0, night at 1."""
    x0, y0, x1, y1 = box
    f.d.rectangle(box, fill=tint("#8fcbdf", "#10203a", u))
    if u < .6:
        glow(f, mix(x0+60, x1-60, u/.6), mix(y0+70, y1-30, (u/.6)**2), 34, Y, 1-u)
    else:
        moon(f, x1-90, y0+80, 34)
        for a, b in ((.15, .3), (.4, .18), (.3, .6), (.55, .5)):
            f.dot(x0+a*(x1-x0), y0+b*(y1-y0), WHITE, 4)
    f.line((x0+x1)/2, y0, (x0+x1)/2, y1, "#8e6340", 7)
    frame_box(f, box, "#8e6340", 9, 4)


def s13(grab, i, n):
    c, k, v = cue("13", i)
    f = Frame("푹 빠지는 까닭", DRAWN)
    done = min(44.4, 45*max(0, i-c[1])/max(1, n-c[1]))
    if k <= 1:
        f.text(960, 220, "3   푹 빠진다", 60, BLUE)
        for q, (x, name, tone, a) in enumerate(((430, "아는 일", G, when(c, 0, .45)), (1490, "이익의 고리", Y, when(c, 0, .55)))):
            u = ramp(i, a, 14)
            keep = f.im.copy()
            panel(f, (x-250, 320, x+250, 560), DEEP, tone, 6, 24)
            f.text(x, 408, name, 58, tone)
            f.text(x, 492, ("바로 시작한다", "할수록 쉬워진다")[q], 44, WHITE)
            blended(f, keep, u)
            traced(f, [(x+(270 if q == 0 else -270), 470), (960+(-130 if q == 0 else 130), 620)], ramp(i, a+14, 16), tone, 10, True)
        person(f, 960, 856, 1.1, "duck", 1, G)
        return f.im
    window(f, (110, 200, 560, 520), clamp((i-c[2])/max(1, c[4]-c[2])))
    tiles(f, 720, 200, 9, 5, 116, done, True, i)
    q = int(done)
    r, a = divmod(q, 9)
    person(f, 330, 850, 1.24, "point", 1, G)
    h = joints(330, 850, 1.24, "point")["hand"]
    target = (720+a*116+58, 200+r*116+58)
    jet(f, (h[0]+90, h[1]-8), target, 54, i)
    sprayer(f, *h, 1., 0.)
    if k == 2:
        said(f, 1242, 836, "어느새 밤", 62, BLUE, i, c[2]+20)
    elif k == 3:
        said(f, 1242, 836, "단순한 일이 좋은지도 모른다", 52, WHITE, i, c[3]+10)
    else:
        said(f, 1242, 836, "눈앞의 한 칸만", 62, Y, i, c[4]+4)
    return f.im


# ---- 14 · the far end and the next step -----------------------------------------------------------------------

def mist(f, box, u=.8):
    x0, y0, x1, y1 = box
    w, h = x1-x0, y1-y0
    veil = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(veil)
    for a, b, r in ((.32, .52, .2), (.52, .42, .26), (.7, .55, .2), (.5, .6, .24)):
        d.ellipse(((a-r)*w, (b-r)*h, (a+r)*w, (b+r)*h), fill=round(235*u))
    f.im.paste(Image.new("RGB", (w, h), "#8fa39c"), (x0, y0), veil.filter(ImageFilter.GaussianBlur(26)))


def s14(grab, i, n):
    c, k, v = cue("14", i)
    f = Frame("먼 끝과 다음 한 칸", DRAWN)
    if k == 0:
        f.d.polygon([(560, 850), (1360, 850), (1010, 330), (940, 330)], fill="#3a4c45")
        for q in range(6):
            u = (q/6+i/420) % 1
            y = 330+520*u*u
            w = 4+22*u*u
            f.d.rectangle((975-w/4, y, 975+w/4, min(850, y+10+50*u*u)), fill=Y)
        mist(f, (500, 150, 1420, 560), .95)
        person(f, 960, 850, 1.02, gait(i/46, 26, 3), 1, G)
        said(f, 960, 250, "끝?", 84, WHITE, i, 16)
        return f.im
    for q, y in enumerate((430, 790)):
        on_ = q == 0 or i >= c[2]
        if not on_:
            continue
        f.line(110, y, 1810, y, "#4a5d55", 16)
        start = c[1] if q == 0 else c[2]
        walked = 150+min(1., (i-start)/360)*(250 if q == 0 else 560)
        person(f, walked, y-6, .86, gait(i/36, 28, 4), 1, G)
        if q == 0:
            f.line(110, y, walked, y, M, 16)
            fade = ramp(i, c[3]+4, 30)
            flag(f, 1640, y-6, 1.1, R)
            keep = f.im.copy()
            f.text(1440, y-110, "아득한 끝", 46, R)
            blended(f, keep, 1-fade)
            said(f, 560, y+58, "걸어온 길이 짧아 보인다", 44, M, i, when(c, 1, .5))
            if fade > 0:
                mist(f, (1290, y-270, 1919, y+70), fade)
        else:
            f.line(110, y, walked, y, G, 16)
            step = 150
            for e in range(1, 6):
                x = 150+step*e
                if x <= walked:
                    f.dot(x, y, G, 16)
                    tick(f, x, y-44, 18, G, 7)
                elif x-step <= walked:
                    flag(f, x, y-6, .8, Y, i/10)
                    f.text(x+130, y-104, "다음", 44, Y)
            said(f, 1500, y+56, "또 한 칸", 50, Y, i, c[2]+14)
    if k == 3:
        said(f, 760, 260, "먼 끝은 안개 속에", 54, WHITE, i, c[3]+10)
    return f.im


# ---- 15 · nowhere to stop -------------------------------------------------------------------------------------

def s15(grab, i, n):
    c, k, v = cue("15", i)
    f = Frame("시간이 아까운 기분", DRAWN)
    if k <= 2:
        turn = clamp((i-6)/max(1, c[1]+20-6))*.83
        clock(f, 400, 440, 200, turn)
        tiles(f, 1130, 210, 6, 4, 112, (min(i, c[1])//9) % 24, k == 0, i)
        pose = "point" if k == 0 else "think" if k == 1 else "stand"
        person(f, 880, 850, 1.5, pose, 1 if k == 0 else -1, G)
        if k == 0:
            h = joints(880, 850, 1.5, "point")["hand"]
            sprayer(f, *h, 1.1, 0.)
            said(f, 1466, 730, "끝없이 이어지는 칸", 48, R, i, 20)
            said(f, 400, 730, "4   멈출 자리가 없다", 48, WHITE, i, 10)
        elif k == 1:
            said(f, 400, 730, "벌써 이렇게?", 60, Y, i, c[1]+20)
        else:
            said(f, 400, 730, "재미있었는데", 54, G, i, c[2]+4)
            said(f, 400, 810, "허전하다", 60, R, i, when(c, 2, .5))
        return f.im
    f.text(150, 250, "마디가 없는 시간", 46, M, "l")
    f.line(150, 340, 1780, 340, R, 26)
    x = 150+1630*clamp((i-c[3])/max(1, n-c[3]-40))
    f.dot(x, 340, WHITE, 20)
    f.text(150, 480, "일마다 마디가 있는 시간", 46, G, "l")
    ends = [560, 970, 1380, 1780]
    a = 150
    for q, b in enumerate(ends):
        f.line(a+6, 640, b-12, 640, tint(G, BG, .45) if x < b else G, 26)
        a = b
    for q, b in enumerate(ends):
        if x >= b-10:
            tick(f, b, 640, 30, WHITE, 10)
            if q < 3:
                signboard(f, b, 860, .8)
                f.text(b, 757, "여기까지", 32, "#33261a")
        else:
            f.line(b, 610, b, 670, WHITE, 8)
    f.dot(min(x, 1780), 640, WHITE, 20)
    if k == 4:
        said(f, 1590, 560, "뿌듯하게 쉰다", 54, Y, i, c[4]+4)
        person(f, 1590, 872, .62, "cheer", 1, G)
    return f.im


# ---- 16 · three things in balance -----------------------------------------------------------------------------

@smooth(-200, -290, 200, 24)
def worker(f, x, y, k=1., kind=0, face=1):
    """A mechanic with a cap and a spanner, or a rancher with a straw hat and a fork."""
    pose = "ready" if kind == 0 else "point"
    person.__wrapped__(f, x, y, k, pose, face, "#4f8fd0" if kind == 0 else "#c98a4b")
    j = joints(x, y, k, pose, face)
    a, b = j["head"]
    d = f.d
    p, q = j["hand"]
    w = lambda n: max(2, round(n*k))
    if kind == 0:
        d.pieslice((a-34*k, b-40*k, a+34*k, b+22*k), 180, 360, fill="#2f6fae")
        d.rounded_rectangle((min(a, a+face*52*k), b-15*k, max(a, a+face*52*k), b-6*k), radius=w(4), fill="#2f6fae")
        d.line((p, q, p+face*46*k, q-58*k), fill=STEEL, width=w(13))
        d.arc((p+face*52*k-22*k, q-88*k, p+face*52*k+22*k, q-44*k), -20, 250, fill=STEEL, width=w(12))
    else:
        d.ellipse((a-62*k, b-24*k, a+62*k, b-6*k), fill="#e3bd63")
        d.pieslice((a-34*k, b-50*k, a+34*k, b+14*k), 180, 360, fill="#e3bd63")
        d.line((p, q+96*k, p, q-90*k), fill="#a7774c", width=w(9))
        for s in (-18, 0, 18):
            d.line((p+s*k, q-88*k, p+s*k, q-134*k), fill=STEEL, width=w(6))
        d.line((p-20*k, q-88*k, p+20*k, q-88*k), fill=STEEL, width=w(7))


def s16(grab, i, n):
    c, k, v = cue("16", i)
    f = Frame("세 가지의 균형", DRAWN)
    if k == 4:
        f.line(86, 800, 1834, 800, GRID, 6)
        for q, (x, name, tone) in enumerate(((560, "정비사", BLUE), (1360, "목장 주인", Y))):
            u = ramp(i, c[4]+4+q*22, 14)
            if u > 0:
                keep = f.im.copy()
                worker(f, x, 800, 1.9, q, 1)
                f.text(x, 850, name, 50, tone)
                blended(f, keep, u)
        said(f, 960, 230, "되어 보는 즐거움은 덤", 60, WHITE, i, when(c, 4, .5))
        return f.im
    heavy = {1: 1, 2: 2, 3: 0}.get(k)
    u = eased(ramp(i, c[k]+4, 24)) if heavy is not None else 0.
    names = (("일하기", WHITE), ("벌기", Y), ("강해지기", G))
    load = [1.+(.45*u if q == heavy else -.2*u if heavy is not None else 0.) for q in range(3)]
    xs = (460, 960, 1460)
    tilt = {None: 0., 0: -1., 1: 0., 2: 1.}[heavy]*u
    f.line(960, 160, 960, 250, M, 7)
    a, b = (xs[0], 270-52*tilt), (xs[2], 270+52*tilt)
    a, b = (xs[0], 270+52*(-tilt)), (xs[2], 270+52*tilt)
    f.line(*a, *b, "#c9b27c", 14)
    f.dot(960, 270, Y, 16)
    for q, (name, tone) in enumerate(names):
        top = mix(a[1], b[1], q/2)
        y = top+150+(90*u if q == heavy and heavy == 1 else 0)
        f.line(xs[q], top, xs[q], y-96*load[q], M, 5)
        r = 96*load[q]
        f.d.ellipse((xs[q]-r, y-r, xs[q]+r, y+r), fill=DEEP, outline=tone, width=7)
        if q == 0:
            tiles(f, xs[q]-48*load[q], y-48*load[q], 2, 2, 48*load[q], (i//20) % 4, True, i)
        elif q == 1:
            coin(f, xs[q], y, 58*load[q])
        else:
            sprayer(f, xs[q]-32*load[q], y+4, .8*load[q], 1.)
        said(f, xs[q], y+r+44, name, 48, tone, i, 6+q*24 if k == 0 else 0)
    if k == 0:
        said(f, 960, 800, "고르게", 76, G, i, when(c, 0, .6))
        return f.im
    line = {1: ("일할 까닭이 없다", "stand"), 2: ("할 일이 없다", "think"), 3: ("정말 일이 됐다", "duck")}[k]
    person(f, 600, 876, 1.02, line[1], 1, G)
    said(f, 1060, 800, line[0], 66, R, i, when(c, k, .45))
    return f.im


# ---- 17 · when work becomes play ------------------------------------------------------------------------------

def s17(grab, i, n):
    c, k, v = cue("17", i)
    if k <= 2:
        m, t, run = at("17", i)
        f = Frame("일은 언제 놀이가 되나", tagged(FISHBY if m == "fish" else RANCHBY, run))
        shot(f, grab(m, t), B2)
        if k == 0:
            said(f, N2, 420, "게임 속 일", 58, WHITE, i, 6)
            said(f, N2, 510, "왜 밤새?", 74, Y, i, 20)
        elif k == 1:
            said(f, N2, 380, "아는 일", 60, G, i, c[1]+4)
            said(f, N2, 480, "끝난 모습이", 54, WHITE, i, when(c, 1, .4))
            said(f, N2, 552, "먼저 보인다", 54, WHITE, i, when(c, 1, .4))
        else:
            said(f, N2, 380, "이익", 60, Y, i, c[2]+4)
            said(f, N2, 480, "다음 일이", 54, WHITE, i, when(c, 2, .4))
            said(f, N2, 552, "쉬워진다", 54, WHITE, i, when(c, 2, .4))
        return f.im
    f = Frame("일은 언제 놀이가 되나", DRAWN)
    cycle(f, i, 960, 482, 520, 212, (1., 1., 1., 1.), 1., int((i-c[3])/22) % 4, 1.)
    if k == 3:
        said(f, 960, 445, "아는 일", 58, G, i, c[3])
        said(f, 960, 523, "+  이익", 58, Y, i, c[3]+8)
    else:
        said(f, 960, 482, "일 = 놀이", 88, Y, i, c[4]+4)
    f.text(960, 862, "끝난 모습이 보이고   ·   다음이 쉬워진다", 46, WHITE)
    return f.im


SCENES = {f"{q:02}": globals()[f"s{q:02}"] for q in range(1, 18)}


def render(scene, progress, grab):
    n = length(scene)
    return SCENES[scene](grab, min(n-1, max(0, round(progress*n))), n)
