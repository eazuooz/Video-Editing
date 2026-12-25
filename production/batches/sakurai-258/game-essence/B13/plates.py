"""GE13 · Why a growing game needs ups and downs like a mountain path.

Every recording plays at its own speed unless the picture says otherwise. Marks follow positions read from the recordings in
1920x1080 pixels (the N64 recording in 1440x1080). The fights with segments, the stairs, the mountain, the difficulty curve and
the heights drawn over Link's forty seconds are our own drawings, not measurements.
"""
import json
from functools import lru_cache
from math import ceil, cos, floor, hypot, pi, sin
from pathlib import Path

from PIL import Image, ImageDraw

from kit import (BG, BLUE, CREAM, DEEP, G, GRID, HAIR, M, PURPLE, R, SKIN, WHITE, Y, Big, Frame, backpack, between, blade, bow, bubble,
                 bulb, burst, chest, chip, clamp, clock, coin, cross, dimmed, drop, eased, flag, foe, frame_box, gait, glow, joints, mix,
                 panel, person, pic, pop, puff, ramp, ring, shade, side, smooth, tick, tint, traced, tree)

PAIRS = json.loads(Path(__file__).with_name("subtitle-pairs.json").read_text("utf-8"))["scenes"]


def drafted(cues):
    """Length and cue starts guessed from the number of letters. Only used until a recording sets the clock."""
    w = [len(q["ko"].replace(" ", "").replace("\n", ""))*.1538+.3 for q in cues]
    total = sum(w)+.4
    return total, tuple(sum(w[:k])/total for k in range(len(w)))


REFERENCE_SECONDS = {s["id"]: drafted(s["cues"])[0] for s in PAIRS}
REFERENCE_SECONDS["18"] = max(11., REFERENCE_SECONDS["18"])
CUE_FRAMES = {}
DRAFT = {s["id"]: drafted(s["cues"])[1] for s in PAIRS}
HILL = "젤다의 전설 브레스 오브 더 와일드   ·   Archive 64   ·   Nintendo"
SIREN = "하데스 II   ·   Jamaiplays   ·   Supergiant Games"
CELLS = "데드 셀   ·   Marrevca   ·   Motion Twin"
OCARINA = "젤다의 전설 시간의 오카리나   ·   LongplayArchive   ·   Nintendo"
KNIGHT = "엘든 링   ·   Royalty Free Game Clips   ·   FromSoftware"
DRAWN = "우리가 그린 그림"
LIVE = "실제 플레이   ·   1배속"
STILL = "실제 플레이   ·   정지 화면"

# ---- measured in the recordings ----------------------------------------------------------------------
LOW, CHEST = 1.9, 4.72                                 # the ring is at its lowest, the chest comes into view
# centre of the green stamina ring
RING = ((1.8, 817, 321), (1.9, 803, 313), (2., 826, 378), (2.1, 854, 426), (2.2, 878, 458), (2.3, 888, 470), (2.4, 892, 491), (2.5, 891, 497),
        (2.6, 889, 492), (2.7, 889, 480), (2.8, 887, 478), (3., 884, 480), (3.2, 882, 481), (3.3, 882, 479), (3.4, 883, 485),
        (3.5, 882, 487), (3.6, 881, 485), (3.7, 881, 478), (3.8, 881, 477), (3.9, 874, 458), (4., 880, 449), (4.1, 877, 451),
        (4.2, 878, 434), (4.3, 877, 355), (4.4, 882, 353), (4.5, 885, 373), (4.6, 887, 377), (4.7, 900, 348))
SMASH, PAUSED = 40.3, 40.45                            # the door breaks, the clock shows [Pause]
GEMS = (134.87, 135.72)                                # the counter changes to 13, to 14
STRIKES = (1580.6, 1584.3, 1585., 1585.6, 1586.4, 1587.)   # our six hits
BLOWS = (1580.65, 1588.35)                             # the knight's two hits
BACKSTAB = 1791.9


def track(table, t):
    if not table[0][0] <= t <= table[-1][0]:
        return None
    for a, b in zip(table, table[1:]):
        if t <= b[0]:
            u = (t-a[0])/(b[0]-a[0])
            return tuple(mix(p, q, u) for p, q in zip(a[1:], b[1:]))
    return tuple(table[-1][1:])


# ---- time ----------------------------------------------------------------------------------------------

def length(s):
    return round(REFERENCE_SECONDS[s]*60)


def starts(s):
    """First frame of every cue, and the end of the scene."""
    n, loc = length(s), CUE_FRAMES.get(s, ())
    given = [loc[k] if len(loc) > k else round(u*n) for k, u in enumerate(DRAFT[s])]
    return [0]+given[1:]+[n]


def part(c, k, u):
    """A frame inside cue k (from 0), at the fraction u of its length."""
    return c[k]+round(u*(c[k+1]-c[k]))


def spans(s):
    """Footage: (media, first frame, end frame, source second at the first frame, last usable second[, speed])."""
    c = starts(s)
    if s == "01":
        go = max(c[1]+30, c[4]+8-round((5.02-LOW)*60))
        return [("hill", 0, min(round(LOW*60), go), 0., LOW), ("hill", go, c[7], LOW, 12.6)]
    if s == "06":
        a = max(12., 14.25-(c[1]-c[0])/60)
        return [("hill", c[1]-round((14.25-a)*60), c[2], a, 16.9), ("hill", c[2], c[3], 20.6, 24.3),
                ("hill", c[3], c[4], max(26.05, 28.9-(c[4]-c[3])/60), 30.1), ("hill", c[4], c[5], max(33.85, 36.9-(c[5]-c[4])/60), 37.05),
                ("hill", c[5], c[6], 37.05, 40.45)]
    if s == "09":
        return [("siren", 0, c[1], 16., 19.7), ("siren", c[3], c[5], 30.65, 35.6)]
    if s == "11":
        a = max(38.65, SMASH-(part(c, 2, .55)-c[2])/60)
        return [("cells", 0, c[2], max(5.65, 13.5-c[2]/60), 13.55), ("cells", c[2], c[4], a, 42.9),
                ("cells", c[5], c[5]+42, 42.9, 43.6), ("cells", c[5]+42+66, c[6], 43.6, 44.98)]
    if s == "12":
        a = part(c, 2, .36)                            # "thirteen" is said about here
        first = max(132.45, GEMS[0]-(a-c[1])/60)
        return [("kokiri", c[1], c[3], first, 137.3), ("kokiri", c[3], c[4], 137.3, 140.9), ("kokiri", c[4], n12(c), 144.2, 150.9)]
    if s == "14":
        return [("knight", 0, c[1], max(1549.1, 1553.6-c[1]/60), 1556.4), ("knight", c[1], c[2], 1574.6, 1579.9),
                ("knight", c[2], c[3], 1587.3-min(3.5, (c[3]-c[2])/60), 1587.3), ("knight", c[3], c[4], 1587.3, 1590.9),
                ("knight", c[5], c[6], 1791.05, 1795.2)]
    if s == "18":
        return [("hill", 0, c[2], max(29.65, 36.8-c[2]/60), 36.85), ("siren", c[2], c[3], 31.15, 36.1), ("cells", c[3], c[4], 40.7, 44.98),
                ("knight", c[4], c[5], 1790.6, 1795.2), ("hill", c[5], c[7], 3.7, 12.6)]
    return []


def n12(c):
    return c[6]


def at(s, i, k=None):
    """(media, source second, still running) of one span; before and after it the nearest frame stands still."""
    table = spans(s)
    if k is None:
        k = max([0]+[j for j, r in enumerate(table) if r[1] <= i])
    m, a, b, x, end, *speed = table[k]
    speed = speed[0] if speed else 1.
    b = min(b, a+max(1, round((end-x)*60/speed)))
    return m, x+(max(a, min(b-1, i))-a)/60*speed, a <= i < b


def when(s, second, k=0):
    """The frame of the scene at which span k shows this source second."""
    _, a, _, x, *_ = spans(s)[k]
    return a+round((second-x)*60)


def audio_windows(s):
    """The recordings' own sound, at the same second as the picture. Very short cuts stay silent."""
    n, out = length(s), []
    for m, a, b, x, end, *speed in spans(s):
        b = min(b, a+round((end-x)*60))
        if m in ("hill", "kokiri") and (not speed or speed[0] == 1.) and b-a >= 108:
            out.append((m, a/n, b/n, x, x+(b-a)/60))
    return out


def fade(i, start, frames=10, end=None):
    """Opacity of something that appears at start and leaves before end."""
    u = ramp(i, start, frames)
    return u if end is None else min(u, 1-ramp(i, end-frames, frames))


def beat(i, start, period=46):
    return max(0., sin(2*pi*((i-start) % period)/period))**2


# ---- pieces for recordings -----------------------------------------------------------------------------------

def full(src, by, sub="", crop=None, u=1., spot=(1908, 25, "r")):
    """A recording that fills the picture without a title band. crop zooms in as u grows."""
    f = Frame("", "")
    if crop is not None and u > 0:
        box = tuple(mix(a, b, eased(u)) for a, b in zip((0, 0, *src.size), crop))
        src = src.resize((1920, 1080), Image.Resampling.BICUBIC, box)
    f.im.paste(src if src.size == (1920, 1080) else src.resize((1920, 1080), Image.Resampling.BILINEAR), (0, 0))
    chip(f, *spot[:2], by+("   ·   "+sub if sub else ""), 25, WHITE, spot[2], 1., .62)
    return f


def cell(f, img, crop, box, edge=GRID, u=1.):
    """A part of a recording in a frame."""
    if u <= 0:
        return
    x, y, a, b = (round(q) for q in box)
    keep = f.im.crop((x-4, y-4, a+4, b+4))
    pic(f, img, x, y, a-x, b-y, crop)
    frame_box(f, (x, y, a, b), edge, 6, 4)
    if u < 1:
        f.im.paste(Image.blend(keep, f.im.crop((x-4, y-4, a+4, b+4)), u), (x-4, y-4))


def inset(f, img, crop, cx, y, w, edge=Y, u=1.):
    """A small part of the recording, enlarged; its height follows from its width."""
    h = w*(crop[3]-crop[1])/(crop[2]-crop[0])
    cell(f, img, crop, (cx-w/2, y, cx+w/2, y+h), edge, u)
    return y+h


def veil(f, u, color=BG):
    """Darken what is already there."""
    if u > 0:
        f.im.paste(Image.blend(f.im, Image.new("RGB", f.im.size, color), clamp(u)), (0, 0))


def lens(f, img, x, y, reach, cx, cy, r, edge=Y, u=1.):
    """A round magnifier at (cx, cy) that shows what is around (x, y) in the recording."""
    if u <= .02:
        return
    r = max(6, round(r*u))
    part_ = img.crop((round(x-reach), round(y-reach), round(x+reach), round(y+reach))).resize((2*r, 2*r), Image.Resampling.BICUBIC)
    mask = Image.new("L", (6*r, 6*r), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, 6*r-1, 6*r-1), fill=255)
    f.im.paste(part_, (round(cx-r), round(cy-r)), mask.resize((2*r, 2*r), Image.Resampling.LANCZOS))
    ring(f, cx, cy, r+4, edge, 1., 8)


def band(f, title, tag=DRAWN):
    """The title and the caption area again, over a landscape that reaches both."""
    f.d.rectangle((0, 0, 1920, 148), fill=BG)
    f.d.rectangle((0, 890, 1920, 1080), fill=BG)
    f.text(86, 80, title, 55, Y, "l")
    f.text(1834, 83, tag, 32, M, "r")
    f.d.line((86, 145, 1834, 145), fill=GRID, width=3)


def through(points, step=6):
    """A soft curve that touches every point."""
    out, n = [], len(points)
    for j in range(n-1):
        a, b = points[j], points[j+1]
        p, q = points[max(0, j-1)], points[min(n-1, j+2)]
        m0, m1 = ((b[1]-p[1])/(b[0]-p[0]), (q[1]-a[1])/(q[0]-a[0]))
        if (b[1]-a[1])*(a[1]-p[1]) <= 0:                   # flat on a peak or in a dip
            m0 = 0.
        if (q[1]-b[1])*(b[1]-a[1]) <= 0:
            m1 = 0.
        w = b[0]-a[0]
        for z in range(max(1, int(w/step))):
            s = z/max(1, int(w/step))
            out.append((a[0]+w*s, (1+2*s)*(1-s)**2*a[1]+s*(1-s)**2*w*m0+s*s*(3-2*s)*b[1]+s*s*(s-1)*w*m1))
    return out+[points[-1]]


def drawn(f, pts, color, width):
    """A curve in one stroke, without a dot at every point."""
    big = Big(f, min(p[0] for p in pts)-width, min(p[1] for p in pts)-width, max(p[0] for p in pts)+width, max(p[1] for p in pts)+width)
    if big.empty:
        return
    big.d.line([big.at(*p) for p in pts], fill=color, width=round(width*big.ss), joint="curve")
    for p in (pts[0], pts[-1]):
        x, y = big.at(*p)
        big.d.ellipse((x-width*big.ss/2, y-width*big.ss/2, x+width*big.ss/2, y+width*big.ss/2), fill=color)
    big.back(f)


def poly(f, pts, fill):
    """A filled polygon with smooth edges, clipped to the picture area above the captions."""
    big = Big(f, min(p[0] for p in pts), max(150, min(p[1] for p in pts)), max(p[0] for p in pts), min(890, max(p[1] for p in pts)))
    if not big.empty:
        big.d.polygon([big.at(*p) for p in pts], fill=fill)
        big.back(f)


# ---- the walker ------------------------------------------------------------------------------------------------

ORANGE, BARK = "#e58a4e", "#8e6340"


@smooth(-300, -440, 330, 40)
def fighter(f, x, y, k=1., pose="ready", face=1, tone=G, hold="sword", tilt=0.):
    """person() with room for a raised sword or for a body that lies down."""
    person.__wrapped__(f, x, y, k, pose, face, tone, hold, HAIR, tilt)


@smooth(-250, -430, 330, 40)
def hiker(f, x, y, k=1., pose="stand", face=1, tone=G, tilt=0., pack=True, hold=None):
    """A person with a full bag on the back. (x, y) is the ground between the feet."""
    j = joints(x, y, k, pose, face, tilt)
    if pack:
        (hx, hy), (cx, cy) = j["hip"], j["chest"]
        ux, uy = (cx-hx)/72/k, (cy-hy)/72/k             # along the back, upwards, per unit
        px, py = face*uy, -face*ux                       # straight away from the back
        put = lambda out, up: (hx+(px*out+ux*up)*k, hy+(py*out+uy*up)*k)
        d = f.d
        d.polygon([put(8, -4), put(62, -2), put(70, 14), put(68, 74), put(56, 92), put(8, 92)], fill=BARK)
        d.polygon([put(8, 78), put(66, 78), put(58, 100), put(8, 100)], fill="#6b4a30")
        d.polygon([put(26, 8), put(64, 8), put(63, 44), put(26, 44)], fill="#a7774c")
        d.line((*put(14, 106), *put(64, 106)), fill=ORANGE, width=max(3, round(17*k)))       # a rolled mat on top
    person(f, x, y, k, pose, face, tone, hold, tilt=tilt)


CLIMB = ((66, -4, -22, -34, 128, 150, 96, 140, 26), (-14, -30, 60, 0, 96, 140, 130, 152, 26))   # two holds on a steep rock
SIT = (92, 4, 84, -2, 40, 70, 30, 66, -6)
WIND = (24, -12, -20, -34, 150, 172, 18, 74, -6)
HIT = (38, 6, -32, -42, 72, 60, -40, -10, 16)
YAWN = (8, 2, -8, -2, 150, 40, -12, 6, -10)
SCRATCH = (6, 2, -6, -2, 8, 18, -40, -150, 0)


def climbing(q, lean=None):
    """Hand over hand; q is in turns."""
    u = .5-.5*cos(2*pi*q)
    return between(CLIMB[0], CLIMB[1], u)


def sweat(f, x, y, i, n=3, k=1.):
    """Drops that fly off a hard-working head."""
    for z in range(n):
        q = ((i+20*z) % 60)/60
        drop(f, x+(24+46*q)*k, y+(-30+70*q*q+14*z)*k, 9*k*(1-.35*q))


def segments(f, x, y, n, left, w, h=34, c=R, gap=5, back=GRID, rows=1):
    """A bar of n blocks of which the first `left` are still full. With rows the blocks wrap."""
    per = ceil(n/rows)
    for j in range(n):
        a, b = x+(j % per)*w, y+(j//per)*(h+gap)
        f.d.rounded_rectangle((a, b, a+w-gap, b+h), radius=6, fill=c if j < left else back)


@smooth(-66, -156, 66, -60)
def crown(f, x, y, k=1.):
    f.d.polygon([(x+a*k, y+b*k) for a, b in ((-46, -70), (-54, -124), (-24, -98), (0, -136), (24, -98), (54, -124), (46, -70))], fill=Y)
    for a in (-54, 0, 54):
        f.d.ellipse((x+(a-7)*k, y+(-133 if a else -145)*k, x+(a+7)*k, y+(-119 if a else -131)*k), fill=WHITE)


@smooth(-20, -30, 20, 30)
def gem(f, x, y, k=1., c="#6fdc6a"):
    """A green jewel, our own shape."""
    p = [(0, -28), (15, -14), (15, 14), (0, 28), (-15, 14), (-15, -14)]
    f.d.polygon([(x+a*k, y+b*k) for a, b in p], fill=c)
    f.d.polygon([(x+a*k, y+b*k) for a, b in ((0, -28), (15, -14), (15, 14), (0, 28))], fill=tint(c, "#0b2a14", .32))
    f.d.polygon([(x+a*k, y+b*k) for a, b in ((-6, -12), (6, -12), (6, 12), (-6, 12))], fill=tint(c, WHITE, .5))


@smooth(-120, -150, 120, 10)
def bench(f, x, y, k=1., sign=True):
    """A plain bench, with a sign that says it is for resting."""
    d = f.d
    for a in (-56, 56):
        d.rectangle((x+(a-7)*k, y-44*k, x+(a+7)*k, y), fill="#6b4f39")
    d.rounded_rectangle((x-82*k, y-56*k, x+82*k, y-40*k), radius=max(1, round(6*k)), fill="#a7774c")
    d.rounded_rectangle((x-82*k, y-96*k, x+82*k, y-80*k), radius=max(1, round(6*k)), fill="#a7774c")
    for a in (-60, 60):
        d.rectangle((x+(a-5)*k, y-96*k, x+(a+5)*k, y-50*k), fill="#6b4f39")


# ---- one mountain for the whole lesson ------------------------------------------------------------------------------

SKY = ("#1a3c48", "#4d7674")


@lru_cache(maxsize=4)
def sky(top=SKY[0], low=SKY[1]):
    """An even sky from y 150 to 890."""
    ramp_ = Image.linear_gradient("L").resize((1920, 740))
    im = Image.new("RGB", (1920, 740), top)
    im.paste(Image.new("RGB", (1920, 740), low), (0, 0), ramp_)
    return im


def heights(points, x):
    """The height of a polyline at x."""
    if x <= points[0][0]:
        return points[0][1]
    for (a, b), (p, q) in zip(points, points[1:]):
        if x <= p:
            return mix(b, q, (x-a)/(p-a)) if p > a else q
    return points[-1][1]


def rounded(points, step=8):
    """The same path with softened corners, as many small steps."""
    x0, x1 = points[0][0], points[-1][0]
    out = []
    for n in range(int((x1-x0)/step)+1):
        x = x0+n*step
        out.append((x, sum(heights(points, x+d) for d in (-24, -12, 0, 12, 24))/5))
    return out


def slope(points, x, d=16):
    return (heights(points, x+d)-heights(points, x-d))/(2*d)


def far_range(f, dx, base, amp, period, color, seed=0., snow=False):
    """A distant mountain range that repeats; dx moves it sideways."""
    pts, x = [(-20, 890)], -20
    peaks = (.2, .9, .45, 1., .3, .72)
    n0 = floor((dx-20)/period)-1
    knots = []
    for n in range(n0, n0+ceil(1960/period)+4):
        knots.append((n*period-dx, base-amp*peaks[(n+round(seed)) % 6]))
        knots.append(((n+.52)*period-dx, base-amp*.12*(1+peaks[(n+2) % 6])))
    poly(f, [(knots[0][0], 890)]+knots+[(knots[-1][0], 890)], color)
    if snow:
        for j in range(0, len(knots)-2, 2):
            (a, b), (p, q) = knots[j], knots[j+1]
            if j and amp*peaks[(n0+j//2+round(seed)) % 6] > .7*amp:
                (l, m) = knots[j-1]
                cap = lambda u, v: (mix(a, v[0], u), mix(b, v[1], u))
                poly(f, [(a, b), cap(.3, (p, q)), cap(.17, (p, q)), (a+4, b+.24*(q-b)), cap(.15, (l, m)), cap(.27, (l, m))], CREAM)


def land(f, pts, cam=0., lift=0., color="#2c4a40", edge="#79a88c", width=9):
    """The ground under a path given in world coordinates."""
    seen = [(x-cam, y+lift) for x, y in pts if -60 <= x-cam <= 1980]
    if len(seen) < 2:
        return
    poly(f, [(seen[0][0], 889)]+seen+[(seen[-1][0], 889)], color)
    drawn(f, seen, edge, width)


# ---- the heights of the forty seconds ----------------------------------------------------------------------------------

ROUTE = ((0., .1), (1., .16), (4.2, .6), (4.8, .66), (14.2, .66), (15.8, .28), (16.5, .28), (19.6, .36), (21., .48), (23.3, .66),
         (27.6, .66), (29.2, .3), (30.2, .3), (32., .48), (33.4, .42), (34., .42), (36.8, .94), (40.4, .94))


def route(t):
    return heights(ROUTE, t)


@lru_cache(maxsize=8)
def route_points(x0, x1, y0, y1, n=200):
    """The drawn heights as a smooth line in a box; y0 is the bottom."""
    soft = lambda t: sum(route(t+d) for d in (-.36, -.18, 0., .18, .36))/5
    return tuple((mix(x0, x1, j/n), mix(y0, y1, soft(40.4*j/n))) for j in range(n+1))


# ---- 01 · up the slope, and there is a chest ------------------------------------------------------------------------------

def s01(grab, i, n):
    c = starts("01")
    if i < c[6]:
        m, t, on = at("01", i)
        img = grab(m, t)
        f = full(img, HILL, LIVE if on else STILL)
        p = track(RING, t)
        u = fade(i, c[1]-12, 14, c[4]-6)
        if p and u > 0:
            cx, cy, r = 400, 440, 176
            d = hypot(p[0]-cx, p[1]-cy)
            f.d.line((cx+(p[0]-cx)*r/d, cy+(p[1]-cy)*r/d, p[0]-(p[0]-cx)*34/d, p[1]-(p[1]-cy)*34/d), fill=Y, width=5)
            ring(f, p[0], p[1], 36, Y, 1., 6)
            lens(f, img, p[0], p[1], 42, cx, cy, r, Y, u)
            chip(f, cx, 690, "남은 기운" if i < c[2] else "절반도 안 남음" if t < 2.55 else "다시 차오른다", 56,
                 WHITE if i < c[2] else R if t < 2.55 else G, "c", u, .82)
            chip(f, cx, 774, "스태미나 · Stamina", 38, M, "c", u, .82)
        q = when("01", CHEST, 1)
        if i >= q:
            box = track(((4.7, 1040, 335), (5.4, 1202, 405), (6., 1064, 510), (6.6, 1010, 560), (12.6, 1010, 560)), t)
            v = fade(i, max(q+4, c[4]), 10, c[5]+20)
            if v > 0:
                chip(f, box[0]+(150 if t < 7 else 230), box[1]-78, "상자!", 64, Y, "l", v, .82)
        chip(f, 400, 440, "보람", 100, Y, "c", fade(i, c[5]+14, 14, c[6]), .82, Y)
        return f.im
    f = Frame("힘들게 올라갔는데", "정지 화면 + 그림")
    left, ask = c[6], c[7]
    img = grab("hill", 8.4)
    cell(f, img, (420, 200, 1500, 808), (60, 190, 960, 697), Y, 1.)
    chip(f, 510, 770, "올라가니 상자가 있다", 54, Y, "c", 1., 0.)
    # the other game: the level goes up and nothing else changes
    x0, y0, x1, y1 = 1000, 190, 1860, 697
    panel(f, (x0, y0, x1, y1), "#101b17", GRID, 6, 12)
    lv = 1+min(23, max(0, (i-left)//7))
    f.text(1430, 268, f"레벨 {lv}", 84, G)
    ground = 640
    f.d.line((x0+40, ground, x1-40, ground), fill="#3a5149", width=6)
    person(f, 1290, ground, .9, between("stand", "think", ramp(i, ask, 14)), 1, G)
    foe(f, 1580, ground-68, .8, R, i*.06)
    f.text(1430, 350, "아까랑 똑같네…", 50, M)
    chip(f, 1430, 770, "레벨만 오른다", 54, M, "c", ramp(i, left+20, 12), 0.)
    if i >= ask:
        chip(f, 960, 440, "왜?", 108, Y, "c", ramp(i, ask+6, 12), .94, Y)
    f.text(1860, 852, HILL, 26, M, "r")
    return f.im


# ---- 02 · twice the attack, twice the health ----------------------------------------------------------------------------------

GROUND = 786


def striking(i, hits, idle="ready"):
    """The pose of the fighter: a swing that lands on every frame in hits."""
    for t in hits:
        if t-16 <= i < t-4:
            return between("ready", WIND, (i-t+16)/9)
        if t-4 <= i < t+6:
            return between(WIND, HIT, (i-t+5)/5)
        if t+6 <= i < t+20:
            return between(HIT, "ready", (i-t-6)/13)
    return idle


def arena(f):
    f.d.rectangle((60, GROUND, 1860, GROUND+10), fill="#3a5149")
    for x in range(100, 1840, 124):
        f.d.line((x, GROUND+26, x+46, GROUND+26), fill="#22352f", width=5)


def tally(f, x, y, count, whole, c=Y, size=64, gap=92):
    """Numbered marks for the hits that have landed."""
    for j in range(whole):
        a = x+(j-(whole-1)/2)*gap
        on = j < count
        f.d.ellipse((a-36, y-36, a+36, y+36), fill=c if on else None, outline=c if on else GRID, width=5)
        f.text(a, y, str(j+1), round(size*.72), BG if on else "#7f958c")


def enemy(f, x, k, c, left, whole, w, i, hits, name, falls=None, boss=False):
    """The imp with its bar of health. falls is the frame at which it drops."""
    push = max([0.]+[14*(1-(i-t)/10) for t in hits if t <= i < t+10])
    y = GROUND-84*k
    if falls is not None and i >= falls:
        q = clamp((i-falls)/18)
        if q < 1:
            foe(f, x+40*q, y+30*q, k*(1-.86*q), c)
        for z in range(4):
            v = clamp((i-falls-3*z)/26)
            if 0 < v < 1:
                puff(f, x+(-70+50*z), y-40-90*v, .9*(1-v)+.2, M)
    else:
        foe(f, x+push, y, k, c, i*.07)
        if boss:
            crown(f, x+push, y+6*k, k)
    if whole:
        a = x-whole*w/2
        segments(f, a, 270, whole, left, w, 40, R)
        f.text(a-26, 290, name, 40, M, "r")


def landed(f, x, i, hits, y=GROUND-146):
    for t in hits:
        if t <= i < t+10:
            burst(f, x-92, y, 1.05*(1-.05*(i-t)), Y, .2)


def s02(grab, i, n):
    c = starts("02")
    f = Frame("네 번 때리면 이긴다", DRAWN)
    arena(f)
    w = 74
    if i < c[1]:
        hits = [part(c, 0, u) for u in (.22, .4, .58, .76)]
    elif c[4] <= i or i >= c[3]:
        hits = [part(c, 4, u)+6 for u in (.02, .27, .52, .77)]
    else:
        hits = []
    count = sum(t <= i for t in hits)
    power = 1 if i < c[1]+40 else 2
    first = i < c[2]
    late = i >= c[3]
    # the enemy of the round
    if i < c[1]+30:
        enemy(f, 1230, 1.5, R, 4-count, 4, w, i, hits, "체력", hits[-1]+8 if hits else c[1]-20)
    elif late:
        slide = 760*(1-ramp(i, c[3]-4, 26))
        enemy(f, 1230+slide, 1.5, "#d96a86", 8-2*count, 8 if i < c[5] else 0, w, i, hits, "체력", hits[-1]+8 if hits else None)
        chip(f, 1230, 370, "체력 두 배", 52, "#ff9fb4", "c", fade(i, c[3]+26, 12, c[4]+6), 0.)
    # the fighter
    jump = 0.
    if c[1] <= i < c[2]:
        pose = between("ready", "cheer", min(ramp(i, c[1]+18, 10), 1-ramp(i, c[2]-24, 12)))
        jump = 40*abs(sin(pi*clamp((i-c[1]-18)/34)))
    elif c[2] <= i < c[3]:
        pose = "ready"
    elif i >= c[5]:
        pose = between("ready", SCRATCH, ramp(i, c[5]+4, 14))
    else:
        pose = striking(i, hits)
    x = 850
    if c[1]+18 <= i < c[2]:
        glow(f, x, GROUND-190, 300, Y, .55*(1-ramp(i, c[2]-30, 26)))
    fighter(f, x, GROUND-jump, 1.5, pose, 1, G, "sword" if i < c[5] else None)
    if i >= c[5]:
        blade(f, 700, GROUND-104, .92, 2.9)
    landed(f, 1230, i, hits)
    # attack, in the same blocks as the health
    segments(f, 300, 270, 2, power, w, 40, Y, back=DEEP if power == 1 else GRID)
    f.text(274, 290, "공격력", 40, M, "r")
    if i >= c[1]+40:
        chip(f, 374, 370, "두 배!", 56, Y, "c", fade(i, c[1]+40, 10, c[3]), 0.)
    if c[1]+6 <= i < c[2]:
        chip(f, 1210, 520, "레벨 업!", 92, Y, "c", fade(i, c[1]+14, 10, c[2]), 0.)
    if c[2] <= i < c[3]:
        bubble(f, (980, 310, 1540, 436), (930, 462), ["두 번이면 끝!"], 62, WHITE, G)
    if hits and i < c[5]:
        tally(f, 960, 212, count, 4)
    if i >= c[5]:
        u = ramp(i, c[5]+4, 12)
        chip(f, 1330, 420, "전에도 네 번", 60, M, "c", u, 0.)
        chip(f, 1330, 520, "지금도 네 번", 76, Y, "c", ramp(i, c[5]+22, 12), 0.)
        f.text(x+6, 336, "?", 96, Y)
    return f.im


# ---- 03 · straight or bent, still side by side -------------------------------------------------------------------------------------

def growth(u, q):
    """Height from 0 to 1 at the time q for a line that is bent by u."""
    return mix(q, .1*q+.9*q**3.2, u)


def s03(grab, i, n):
    c = starts("03")
    f = Frame("세기를 선으로 그리면", DRAWN)
    x0, x1, y0, y1 = 250, 1330, 730, 250
    f.d.line((x0, y0, x0, 200), fill=M, width=6)
    f.d.line((x0, y0, x1+60, y0), fill=M, width=6)
    f.text(x0-26, 226, "세기", 44, M, "r")
    f.text(x1+80, y0, "시간", 44, M, "l")
    bend = ramp(i, c[2]+10, 46)
    grow = ramp(i, 8, 50)
    me = [(mix(x0, x1, q/60), mix(y0, y1, growth(bend, q/60))-52) for q in range(61)]
    it = [(a, b+34) for a, b in me]
    last = max(2, round(60*grow)+1)
    drawn(f, it[:last], R, 11)
    drawn(f, me[:last], G, 11)
    # both walk up the same way
    walk = clamp((i-c[1])/max(1, c[2]-c[1]-10))
    if i >= c[1]:
        q = .12+.78*eased(walk) if i < c[2] else .9
        if i >= c[4]:
            q = .9-.5*(1-ramp(i, c[4], 40))
        b = mix(x0, x1, q)
        moving = c[1] <= i < c[2]-10 or c[4] <= i < c[4]+40
        foe(f, b+46, heights(it, b+46)-36, .42, R, i*.2 if moving else 0)
        person(f, b-34, heights(me, b-34)-4, .56, gait(i/34., 24, 8) if moving else "stand", 1, G)
        if i >= c[4]:
            chip(f, b-250, heights(me, b-34)-120, "늘 나란히", 60, Y, "c", ramp(i, c[4]+30, 14), .9, Y)
    if i >= c[1] and i < c[4]:
        chip(f, x0+60, 300, "나", 52, G, "l", ramp(i, c[1], 10), 0.)
        chip(f, x0+130, 300, "적", 52, R, "l", ramp(i, c[1]+10, 10), 0.)
    # what the player does at four moments
    if i >= c[3]:
        for j in range(4):
            u = ramp(i, c[3]+10+13*j, 12)
            a = mix(x0, x1, .2+.25*j)
            if u > 0:
                f.d.line((a, y0-10, a, y0+12), fill=Y, width=6)
                chip(f, a, y0+50, "네 번", 46, Y, "c", u, 0.)
    # the right column
    if i < c[2]:
        chip(f, 1640, 440, "곧은 선", 62, WHITE, "c", ramp(i, 40, 12), 0.)
    elif i < c[4]:
        chip(f, 1640, 440, "휜 선", 62, WHITE, "c", ramp(i, c[2]+30, 12), 0.)
        chip(f, 1640, 540, "그래도 네 번", 56, Y, "c", ramp(i, c[3]+60, 12), 0.)
    else:
        u = ramp(i, c[5], 12)
        k = clamp((i-c[5])/70)
        f.text(1640, 300, "숫자", 48, M)
        f.text(1640, 378, f"{round(10*100**k):,}", 78, WHITE if u > 0 else GRID)
        f.text(1640, 520, "하는 일", 48, M)
        chip(f, 1640, 600, "네 번 때리기", 60, Y, "c", ramp(i, c[5]+30, 12), 0.)
    return f.im


# ---- 04 · the stairs that never change -------------------------------------------------------------------------------------------------

TREAD, RISER, STEP = 132, 58, 33


def s04(grab, i, n):
    c = starts("04")
    f = Frame("", "")
    f.im.paste(sky("#20343c", "#48605f"), (0, 150))
    k, u = divmod(i, STEP)
    u = eased(clamp((u/STEP)*1.25))
    s = k+u                                                # steps climbed so far
    # the scenery repeats every six steps
    for x in range(-1, 5):
        a = x*560-(s*42) % 560
        poly(f, [(a, 890), (a+210, 390), (a+300, 480), (a+420, 890)], "#33504f")
        poly(f, [(a+210, 390), (a+252, 432), (a+214, 446), (a+184, 452)], "#b9c9c4")
    hx, hy = 800, 640
    top = lambda j: (hx-52+(j-s)*TREAD, hy-(j-s)*RISER)    # left end of tread j
    first, last = floor(s-9), ceil(s+9)
    for j in range(first, last+1):
        x, y = top(j)
        if (j % 6) == 4:
            tree(f, x+66, y+4, .92, "#3c6a5a")
        if (j % 12) == 1:
            bench(f, x+72, y+2, .74)
    big = [(-60, 889)]
    for j in range(first, last+1):
        x, y = top(j)
        big += [(x, y), (x+TREAD, y)]
    poly(f, big+[(1980, 889)], "#5d6d66")
    for j in range(first, last+1):
        x, y = top(j)
        f.d.line((x, min(889, y), x+TREAD, min(889, y)), fill="#9db3a8", width=8)
        f.d.line((x, min(889, y), x, min(889, y+RISER)), fill="#41504a", width=6)
        if i >= c[5]-10 and 0 < x < 1800 and y < 800:
            chip(f, x+TREAD/2, y+34, f"Lv.{j+3}", 32, Y, "c", ramp(i, c[5]-10+4*max(0, j-first-4), 12), 0.)
    lift = 20*sin(pi*u)
    pose = between((70, -2, -10, -20, 26, 60, -20, 20, 16), (12, 2, -14, -22, -16, 14, 24, 50, 10), u) if i < c[4] else \
        between((70, -2, -10, -20, 18, 10, 14, 4, 34), (12, 2, -14, -22, 14, 6, 10, 0, 30), u)
    hiker(f, hx, hy-lift, 1.12, pose, 1, G)
    j = joints(hx, hy-lift, 1.12, pose, 1)
    if i >= c[3]:
        sweat(f, j["head"][0], j["head"][1], i, 3, 1.)
    if i >= c[4] and i < c[5]:
        bubble(f, (520, 206, 820, 318), (838, 366), ["다리야…"], 60, WHITE, M)
    band(f, "계단으로 된 산")
    chip(f, 90, 220, f"{231+k}번째 계단", 62, WHITE, "l", ramp(i, c[1]-4, 12), .72)
    chip(f, 90, 312, "나무, 의자, 나무, 의자…", 48, M, "l", fade(i, c[2]+20, 12, c[4]), .72)
    return f.im


# ---- 05 · a real mountain path -------------------------------------------------------------------------------------------------------------

WORLD = ((-400, 760), (330, 756), (420, 690), (520, 676), (640, 520), (720, 505), (860, 330), (960, 318), (1300, 322), (1560, 312), (1900, 330),
         (2200, 338), (2540, 330), (2590, 372), (2620, 470), (2680, 640), (2700, 1200), (2760, 1500))


@lru_cache(maxsize=1)
def world():
    return tuple(rounded(WORLD))


def walked(c, i):
    """Where the walker is in the world."""
    legs = ((0, 250), (c[1], 330), (c[2], 930), (c[3], 1500), (part(c, 3, .75), 2120), (c[5], 2400), (c[6], 2470))
    for (a, x), (b, y) in zip(legs, legs[1:]):
        if i <= b:
            return mix(x, y, (i-a)/max(1, b-a))
    return legs[-1][1]


SEA = 580


def s05(grab, i, n):
    c = starts("05")
    f = Frame("", "")
    x = walked(c, i)
    cam = clamp((x-640)/2400)*2400
    pts = world()
    y = heights(pts, x)
    lift = mix(760, 704, clamp((x-330)/530))-y             # the walker stays at the same height of the picture
    f.im.paste(sky(), (0, 150))
    # the open side of the mountain: sun, sea and a higher peak
    glow(f, 1130-.05*cam, 350, 330, "#ffe0a0", .9)
    f.d.ellipse((1078-.05*cam, 298, 1182-.05*cam, 402), fill="#fff0c8")
    far_range(f, .12*cam, SEA+6, 120, 520, "#3f6a6c", 1, True)
    f.d.rectangle((0, SEA, 1920, 889), fill="#2f6f7d")
    for z in range(22):
        a = (z*263+i*.7) % 2100-90
        b = SEA+18+(z*47) % 270
        f.d.line((a, b, a+70+(z*31) % 60, b), fill="#7fc0c4", width=4)
    px = 1560+.5*(1780-cam)                                # the next, higher peak across the bay
    poly(f, [(px-520, 664), (px-400, 612), (px-290, 560), (px-90, 356), (px, 282), (px+80, 376), (px+240, 560), (px+480, 664)], "#3a5f5a")
    poly(f, [(px-90, 356), (px, 282), (px+80, 376), (px+40, 390), (px+8, 362), (px-34, 396)], CREAM)
    flag(f, px, 288, .5, R, i*.12)
    # the rock wall beside the path; it ends at the corner
    e = 1960-cam
    if e > -140:
        side_ = [(e+(0, -70, -26, -104, -40, -84)[z % 6], 400-108*z+lift) for z in range(11)]
        poly(f, [(-10, side_[-1][1]), *reversed(side_), (e+10, 889), (-10, 889)], "#24383a")
        poly(f, side_+[(a-58, b-14) for a, b in reversed(side_)], "#3a5352")
        for z in range(26):
            a = (z*233+60) % 1860-cam+40
            b = 250-(z*137) % 760+lift
            if a < e-190 and 90 < b < 700:
                poly(f, [(a, b), (a+66, b+16), (a+52, b+64), (a-12, b+44)], "#2c4445")
    land(f, pts, cam, lift)
    for q, h in ((1180, .5), (1420, .62)):
        tree(f, q-cam, heights(pts, q)+lift+4, h, "#4f8a6c")
    # the walker
    g, sx = slope(pts, x), x-cam
    steep = clamp((-g-.35)/.5) if x < 950 else 0.
    pace = i/40.
    if i < c[1]:
        pose = "stand"
    elif i < c[4]:
        pose = between(gait(pace, 26, 10), climbing(pace), steep) if x < 950 else gait(pace, 28, 5)
    else:
        pose = between(gait(pace*.6, 16, 2), "point", ramp(i, c[4]+10, 16))
    hiker(f, sx, y+lift+(2 if steep < .3 else 12*steep), .98, pose, 1, G)
    if c[1]+20 <= i < c[2]+10:
        h = joints(sx, y+lift, .98, pose, 1)["head"]
        sweat(f, h[0], h[1], i, 3, 1.)
    for s, t0, t1, col in (("가파르다", c[1]+8, c[2]+6, R), ("평평하다", c[2]+10, c[3]+10, G), ("탁 트인다", part(c, 3, .5), c[4]+4, Y),
                           ("더 높은 봉우리", c[4]+14, c[5]+10, WHITE), ("다음엔 뭐가 있을까?", c[5]+14, n+40, Y)):
        chip(f, 90, 220, s, 64, col, "l", fade(i, t0, 12, t1), .6)
    band(f, "진짜 산길")
    return f.im


# ---- 06 · Link's forty seconds -------------------------------------------------------------------------------------------------------------------

STRIP = (470, 74, 1450, 214)


def strip(f, t, u=1., box=STRIP, dot_=True):
    """The drawn heights of the walk, with a dot at the source second t."""
    x0, y0, x1, y1 = box
    shade(f, (x0-24, y0-22, x1+24, y1+20), .74*u)
    if u < .5:
        return
    pts = route_points(x0, x1, y1, y0)
    drawn(f, list(pts), "#7f958c", 7)
    done = [p for p in pts if p[0] <= mix(x0, x1, t/40.4)]
    if len(done) > 1:
        drawn(f, done, Y, 9)
    if dot_:
        a, b = mix(x0, x1, t/40.4), heights(pts, mix(x0, x1, t/40.4))
        f.d.ellipse((a-15, b-15, a+15, b+15), fill=WHITE, outline=BG, width=4)


STOPS = ((1.6, "오르막"), (7.9, "상자"), (15.2, "뛰어내리기"), (22.6, "눈 비탈"), (28.5, "또 내려가기"), (35.6, "벽"), (38.6, "꼭대기"))


def s06(grab, i, n):
    c = starts("06")
    if i < c[6]:
        m, t, on = at("06", i)
        f = full(grab(m, t), HILL, LIVE if on else STILL, spot=(1908, 1050, "r"))
        strip(f, t, ramp(i, 6, 14))
        for s, a, b, col in (("뛰어내린다", c[1]+4, c[2], BLUE), ("다시 오른다", c[2]+6, c[3], R), ("걷는다", c[3]+4, part(c, 3, .55), G),
                             ("또 뛰어내린다", part(c, 3, .6), c[4], BLUE), ("매달려 오른다", c[4]+8, c[5], R), ("꼭대기!", c[5]+8, c[6], Y)):
            chip(f, 90, 340, s, 64, col, "l", fade(i, a, 10, b), .8)
        chip(f, 960, 262, "우리가 그린 높낮이. 잰 값이 아니에요", 34, WHITE, "c", fade(i, 20, 12, c[2]), .74)
        return f.im
    f = Frame("링크가 걸은 40초", "정지 화면 + 우리가 그린 높낮이")
    x0, x1, y0, y1 = 110, 1810, 800, 560
    pts = route_points(x0, x1, y0, y1)
    v = clamp((i-c[6]+4)/80)
    drawn(f, list(pts), "#52675f", 8)
    done = [p for p in pts if p[0] <= mix(x0, x1, v)]
    if len(done) > 1:
        drawn(f, done, Y, 12)
    for j, (t, s) in enumerate(STOPS):
        u = ramp(i, c[6]-4+round(80*t/40.4), 12)
        a = 60+j*260
        cx = a+120
        if u > 0:
            cell(f, grab("hill", t), (360, 100, 1560, 775), (a, 190, a+240, 325), Y if u > .5 else GRID, u)
            chip(f, cx, 372, s, 38, WHITE, "c", u, 0.)
            q = mix(x0, x1, t/40.4)
            f.d.line((cx, 408, q, heights(pts, q)-20), fill="#52675f", width=3)
            f.d.ellipse((q-11, heights(pts, q)-11, q+11, heights(pts, q)+11), fill=WHITE)
    f.text(110, 850, "0초", 38, M, "l")
    f.text(1810, 850, "40초", 38, M, "r")
    return f.im


# ---- 07 · the difficulty curve -------------------------------------------------------------------------------------------------------------------------

@lru_cache(maxsize=1)
def curve():
    """A path with three peaks and flats between them."""
    pts = ((0., .08), (.1, .1), (.22, .56), (.27, .56), (.33, .26), (.45, .28), (.58, .8), (.63, .8), (.69, .42), (.8, .44), (.95, 1.), (1., 1.))
    return tuple((q/150, sum(heights(pts, q/150+d) for d in (-.02, -.01, 0., .01, .02))/5) for q in range(151))


def zigzag(x0, x1, y0, y1, n=5):
    return [(mix(x0, x1, j/(2*n)), y1 if j % 2 else y0) for j in range(2*n+1)]


def s07(grab, i, n):
    c = starts("07")
    f = Frame("오르내리는 어려움", DRAWN)
    x0, x1, y0, y1 = 210, 1800, 740, 300
    if i < c[4] or i >= c[5]:
        u = eased(clamp((i-6)/70))
        a = route_points(x0, x1, y0, y1)
        b = [(mix(x0, x1, p), mix(y0, y1, q)) for p, q in curve()]
        pts = [(mix(x0, x1, j/150), mix(heights(a, mix(x0, x1, j/150)), b[j][1], u)) for j in range(151)]
        poly(f, [(x0, y0+60)]+pts+[(x1, y0+60)], "#16241f")
        f.d.line((x0, y0+60, x0, 220), fill=M, width=6)
        f.d.line((x0, y0+60, x1+40, y0+60), fill=M, width=6)
        f.text(x0-20, 250, "어려움", 42, M, "r")
        f.text(x1+40, y0+104, "시간", 42, M, "r")
        if i >= c[5]:
            drawn(f, pts, "#7f958c", 12)
            drawn(f, [p for p in pts if x0+.1*(x1-x0) <= p[0] <= x0+.3*(x1-x0)], R, 16)
            a_, b_ = x0+.245*(x1-x0), heights(pts, x0+.245*(x1-x0))
            f.d.ellipse((a_-62, b_-172, a_+62, b_-48), outline=Y, width=8)
            f.text(a_, b_-110, "?", 90, Y)
            chip(f, 1130, 214, "고비에는 뭘 두지?", 62, Y, "c", ramp(i, c[5]+6, 12), .9)
            return f.im
        drawn(f, pts, Y, 12)
        if i >= c[1]:
            v = ramp(i, c[1]+2, 12)*(1-ramp(i, c[2]-8, 10))
            if v > 0:
                chip(f, 840, 236, "난이도 곡선", 92, Y, "c", v, .9, Y)
                chip(f, 840, 356, "Difficulty Curve", 52, WHITE, "c", v, .9)
        if i >= c[2]:
            for j, (p, s, col, t0) in enumerate(((.16, "고비", R, c[2]+4), (.53, "고비", R, c[2]+18), (.89, "고비", R, c[2]+32),
                                                 (.39, "평지", G, c[3]+4), (.745, "평지", G, c[3]+18))):
                v = ramp(i, t0, 12)
                q0, q1 = {"고비": (p-.05, p+.045), "평지": (p-.06, p+.05)}[s]
                seg = [z for z in pts if mix(x0, x1, q0) <= z[0] <= mix(x0, x1, q1)]
                if v > 0:
                    drawn(f, seg, col, 18)
                    a_ = mix(x0, x1, p)
                    chip(f, a_-(118 if s == "고비" else 0), heights(pts, a_)-(44 if s == "고비" else -66), s, 58, col, "c", v, 0.)
        # someone walks along it
        q = clamp((i-20)/max(1, c[4]-20))
        a_ = mix(x0+30, x1-60, q)
        b_ = heights(pts, a_)
        g = slope(pts, a_)
        hiker(f, a_, b_-4, .56, between(gait(i/30., 28, 6), climbing(i/34.), clamp((-g-.3)/.6)), 1, G)
        return f.im
    # only one of the two
    t = c[4]
    half = part(c, 4, .5)
    for j, (x, s, col, t0) in enumerate(((60, "고비만 이어지면", R, t), (990, "평지만 이어지면", BLUE, half))):
        u = ramp(i, t0-6, 14)
        panel(f, (x, 190, x+870, 840), DEEP if u > .5 else "#101b17", col if u > .5 else GRID, 6)
        if u < .1:
            continue
        f.text(x+435, 256, s, 54, col)
        if j == 0:
            z = zigzag(x+60, x+810, 540, 330, 4)
            drawn(f, z, col, 14)
            p = SIT
            hiker(f, x+440, 800, .92, p, 1, G)
            h = joints(x+440, 800, .92, p, 1)["head"]
            sweat(f, h[0], h[1], i, 3, .9)
            chip(f, x+650, 716, "지친다", 56, WHITE, "c", ramp(i, t0+16, 12), 0.)
        else:
            drawn(f, [(x+60, 440), (x+810, 440)], col, 14)
            fighter(f, x+400, 790, 1.1, "stand", 1, G, None, -88)
            for z in range(3):
                q = ((i+24*z) % 72)/72
                f.text(x+190-30*q+20*sin(q*6), 700-170*q, "z", round(34+34*q), tint(BLUE, DEEP, q))
            chip(f, x+650, 716, "졸리다", 56, WHITE, "c", ramp(i, t0+16, 12), 0.)
    return f.im


# ---- 08 · a boss with ten times the health -----------------------------------------------------------------------------------------------------------------

def s08(grab, i, n):
    c = starts("08")
    f = Frame("체력만 열 배인 보스", DRAWN)
    arena(f)
    x, bx = 776, 1210
    grown = ramp(i, c[1]+16, 30)
    size = mix(1.3, 2.35, ramp(i, 4, 26)) if i < c[1] else 2.35
    # hits: slow at first, then in a steady row
    beat_ = 38
    t0 = c[2]+10
    count = 0 if i < t0 else min(40, 1+(i-t0)//beat_) if i < c[3] else 0
    k0 = 1+(c[3]-1-t0)//beat_ if c[3] > t0 else 1
    if i >= c[3]:                                          # the numbers run on faster than the swings: time is being skipped
        count = min(37, k0+round((37-k0)*clamp((i-c[3])/max(1, c[4]-c[3]-10))))
    if i >= c[4]:
        count = 37
    if i >= c[5]:
        count = 37+sum(i >= c[5]+20+36*z for z in range(3))
    hits = [t0+beat_*z for z in range(60) if t0+beat_*z < c[3]-10]+[c[3]+44+62*z for z in range(20) if c[3]+44+62*z < c[4]-8] + \
           [c[5]+20+36*z for z in range(3)]
    over = c[5]+20+72+8
    # the bar: one row of four, then ten rows
    rows = 1 if grown < .05 else max(1, round(10*grown))
    w, h = 74, 25
    left = rows*4-count
    ax, ay = 1500, 214
    for r in range(rows):
        for q in range(4):
            j = r*4+q
            f.d.rounded_rectangle((ax+q*w, ay+r*(h+8), ax+q*w+w-6, ay+r*(h+8)+h), radius=5, fill=R if j < left else GRID)
    f.text(ax+2*w-3, ay-34, "체력", 40, M)
    if i >= c[1]+30:
        chip(f, ax+2*w-3, ay+10*(h+8)+36, "10배", 60, R, "c", ramp(i, c[1]+30, 12), 0.)
    foe_y = GROUND-84*size
    push = max([0.]+[10*(1-(i-t)/10) for t in hits if t <= i < t+10])
    if i < over:
        foe(f, bx+push, foe_y, size, R, i*.05)
        crown(f, bx+push, foe_y+8*size, size*min(1.04, pop(i, 8, 16)))
    else:
        for z in range(6):
            v = clamp((i-over-3*z)/34)
            if v < 1:
                puff(f, bx-160+64*z, GROUND-110-(z % 3)*70-90*v, 1.6*(1-v)+.2, M)
    if i < c[1]:
        chip(f, bx, GROUND-84*size-190 if size > 1.6 else 400, "보스", 72, Y, "c", ramp(i, 14, 12), 0.)
    # the fighter
    yawn = i >= c[4] and i < c[5]
    if yawn:
        pose, hold = between("stand", YAWN, min(ramp(i, c[4]+4, 16), 1-ramp(i, c[5]-14, 12))), None
    else:
        pose, hold = striking(i, hits), "sword"
        if c[3] <= i < c[4]:
            for t in hits:
                if t-42 <= i < t-16:
                    pose = between("ready", "duck", 1-abs((i-t+29)/13))
    fighter(f, x, GROUND, 1.42, pose, 1, G, hold)
    if yawn:
        f.d.line((x+70, GROUND-10, x+230, GROUND-10), fill=CREAM, width=14)
        f.d.line((x+48, GROUND-10, x+86, GROUND-10), fill="#8e7243", width=16)
        bubble(f, (x-80, 214, x+210, 330), (x+20, 410), ["하암…"], 72, WHITE, BLUE)
    if not yawn:
        landed(f, bx-70, i, hits, GROUND-134)
    # the count and the clock
    if i >= c[2]:
        u = ramp(i, c[2], 12)
        if i < c[3]:
            chip(f, 330, 270, "4번", 72, M, "c", u, 0.)
            traced(f, [(420, 270), (510, 270)], ramp(i, part(c, 2, .4), 12), Y, 9, True)
            chip(f, 640, 270, "40번", 92, Y, "c", ramp(i, part(c, 2, .5), 12), 0.)
        else:
            f.text(300, 250, "때린 횟수", 46, M)
            f.text(300, 350, str(count), 120, Y)
            clock(f, 560, 310, 82, ((i-c[3])/70) % 1 if i < c[4] else .8, "#5c8f80")
    if i >= c[5]:
        chip(f, 420, 470, "새로 생각할 것", 48, M, "c", ramp(i, c[5]+16, 12), 0.)
        chip(f, 420, 560, "없음", 84, R, "c", ramp(i, c[5]+34, 12), 0.)
    return f.im


# ---- 09 · three enemies on one stage ---------------------------------------------------------------------------------------------------------------------------

STAGE = (40, 0, 1860, 1024)                            # the recording without the chat line at its bottom
SX, SY = 1920/1820, 1080/1024


def stage(f_or_none, img):
    return img.resize((1920, 1080), Image.Resampling.BILINEAR, STAGE)


def on_stage(x, y):
    return (x-STAGE[0])*SX, (y-STAGE[1])*SY


# name, outline (recording pixels), label position on the picture
THREE = (("북 치는 적", (566, 150, 742, 402), (320, 262), ORANGE), ("조개에 탄 적", (748, 140, 950, 402), (1230, 200), "#c9d6ff"),
         ("기타 치는 적", (1430, 356, 1562, 528), (1530, 330), "#d8f07a"))


def pointed(f, j, u, label=True, wide_=1.):
    name, (a, b, p, q), (lx, ly), col = THREE[j]
    (a, b), (p, q) = on_stage(a, b), on_stage(p, q)
    cx, cy, rx, ry = (a+p)/2, (b+q)/2, (p-a)/2*wide_, (q-b)/2*wide_
    pts = [(cx+rx*cos(2*pi*z/60-pi/2), cy+ry*sin(2*pi*z/60-pi/2)) for z in range(61)]
    if u > .02:
        drawn(f, pts[:max(2, round(61*u))], col, 8)
    if label:
        chip(f, lx, ly, name, 56, col, "c", clamp(u*1.6-.6), .84)


def s09(grab, i, n):
    c = starts("09")
    k = 0 if i < c[1] else 1
    m, t, on = at("09", i, k)
    img = stage(None, grab(m, t))
    f = full(img, SIREN, LIVE if on else STILL, spot=(1908, 1050, "r"))
    if k == 0:
        return f.im
    if i < c[3]:
        chip(f, 960, 700, "셋이 한꺼번에", 66, WHITE, "c", fade(i, c[1]+8, 12, c[2]+4), .8)
        spots = (c[2]+2, part(c, 2, .34), part(c, 2, .68))
        for j in range(3):
            pointed(f, j, ramp(i, spots[j], 20))
        return f.im
    if i < c[5]:
        chip(f, 90, 330, "빨간 원", 66, R, "l", fade(i, c[3]+26, 12, c[4]), .82)
        chip(f, 90, 330, "터진다!", 72, "#ff9fd0", "l", fade(i, c[4]+2, 8, c[5]), .82)
        return f.im
    # who first?
    veil(f, .72*ramp(i, c[5]-2, 12))
    still = grab("siren", 30.65)
    crops = ((556, 140, 752, 420), (740, 122, 960, 436), (1406, 330, 1590, 592))
    for j, (name, _, _, col) in enumerate(THREE):
        u = ramp(i, c[5]+4+8*j, 12)
        x = 340+620*j
        if u > 0:
            a, b, p, q = crops[j]
            hgt = 460
            wid = round(hgt*(p-a)/(q-b))
            cell(f, still, crops[j], (x-wid/2, 220, x+wid/2, 220+hgt), col, u)
            chip(f, x, 740, name, 56, col, "c", u, .82)
    look = ((i-c[5]-34)//16) % 3 if i >= c[5]+34 else -1
    if look >= 0:
        x = 340+620*look
        chip(f, x, 150, "?", 92, Y, "c", 1., .9, Y)
    return f.im


# ---- 10 · a plan -------------------------------------------------------------------------------------------------------------------------------------------------------

@smooth(-190, -330, 190, 60)
def drummer(f, x, y, k=1., q=0., down=0.):
    """Our own drummer: long purple hair, a big drum with a star, two cymbals. q lifts one hand after the other."""
    d = f.d
    if down < 1:
        for s in (-1, 1):
            a = x+s*128*k
            d.line((a, y, a, y-196*k), fill="#7f8f88", width=max(2, round(7*k)))
            d.ellipse((a-52*k, y-206*k, a+52*k, y-188*k), fill="#d9b25a")
    a = max(0., sin(2*pi*q))
    b = max(0., -sin(2*pi*q))
    pose = (8, 2, -8, -2, 60+70*a, 110+50*a, 60+70*b, 110+50*b, 6)
    person(f, x-10*k+60*down*k, y-18*k*down, k*.98, pose if down < .3 else "fall", 1, ORANGE, None, "#7d5bb0", -84*down)
    if down < 1 or True:
        drop_ = 16*k*down
        d.ellipse((x-74*k, y-140*k+drop_, x+74*k, y+8*k+drop_*0), fill="#e8dcc0", outline="#a3492f", width=max(3, round(13*k)))
        star = [(x+(52 if n % 2 == 0 else 22)*k*sin(pi*n/5), y-66*k-(52 if n % 2 == 0 else 22)*k*cos(pi*n/5)) for n in range(10)]
        d.polygon(star, fill=ORANGE)


CIRCLES = ((760, 660, 0), (1080, 590, 0), (980, 780, 1), (1320, 690, 1), (640, 800, 1), (1420, 820, 0), (1180, 770, 0), (840, 570, 1))
PULSE = 45                                                # frames between two bangs, as in the recording


def floor_ring(f, x, y, u, bang):
    rx, ry = 150, 58
    if bang > 0:
        big = Big(f, x-rx, y-ry, x+rx, min(889, y+ry))
        a, b = big.at(x, y)
        big.d.ellipse((a-rx*big.ss, b-ry*big.ss, a+rx*big.ss, b+ry*big.ss), fill=tint("#ff5fa8", "#1b2c33", 1-bang))
        big.back(f)
    if u > 0:
        pts = [(x+rx*cos(2*pi*z/48), y+ry*sin(2*pi*z/48)) for z in range(49)]
        drawn(f, pts[:max(2, round(49*u))], R, 8)


def s10(grab, i, n):
    c = starts("10")
    if i < c[1]:
        img = grab("siren", 30.65)
        u = ramp(i, 6, 40)
        a, b = on_stage(566, 150)
        src = stage(None, img)
        box = (300, 90, 1180, 585)
        f = full(src, SIREN, STILL, box, u, (1908, 1050, "r"))
        s = lambda p, q: ((p-mix(0, box[0], eased(u)))*1920/mix(1920, box[2]-box[0], eased(u)), (q-mix(0, box[1], eased(u)))*1080/mix(1080, box[3]-box[1], eased(u)))
        (x0, y0), (x1, y1) = s(*on_stage(566, 150)), s(*on_stage(742, 402))
        cx, cy, rx, ry = (x0+x1)/2, (y0+y1)/2, (x1-x0)/2, (y1-y0)/2
        v = ramp(i, 40, 24)
        if v > 0:
            drawn(f, [(cx+rx*cos(2*pi*z/60-pi/2), cy+ry*sin(2*pi*z/60-pi/2)) for z in range(max(2, round(61*v)))], ORANGE, 9)
            chip(f, max(330, x0-40), cy+20, "첫째는 이쪽!", 64, ORANGE, "r" if x0 > 520 else "c", v, .84)
        return f.im
    f = Frame("작전을 짜는 싸움", DRAWN)
    if i < c[3]:
        f.d.rectangle((60, 470, 1860, 880), fill="#1b2c33")
        for z in range(6):
            f.d.line((60, 520+z*64, 1860, 520+z*64), fill="#22363e", width=3)
        out = ramp(i, c[2]+16, 22)
        q = (i-c[1])/(2*PULSE)
        live = i < c[2]+16
        step = (i-c[1]) % PULSE
        turn = ((i-c[1])//PULSE) % 2
        gone = 1-ramp(i, c[2]+20, 20)
        for x, y, w in CIRCLES:
            if live or gone > 0:
                mine = w == turn
                u = clamp(step/16) if mine else 0.
                bang = clamp(1-step/14) if not mine and i > c[1]+PULSE else 0.
                if live or gone > .4:
                    floor_ring(f, x, y, u*(1 if live else gone), bang)
        # waves from the drum
        if live:
            for z in range(3):
                r = 120+((i*4+z*70) % 210)
                ring(f, 330, 560, r, tint(ORANGE, BG, clamp((r-120)/210)), .25, 5)
        drummer(f, 330, 690, 1.2, q if live else 0., out)
        # the player jumps from gap to gap, then stands free
        spots = ((1560, 640), (900, 720), (1220, 520+130), (720, 730))
        k = ((i-c[1])//PULSE) % 4
        a, b = spots[k], spots[(k+1) % 4]
        v = eased(clamp((step-6)/22))
        if live:
            px, py = mix(a[0], b[0], v), mix(a[1], b[1], v)
            hop = 60*sin(pi*v)
            person(f, px, py-hop, .92, gait(i/22., 44, 12) if 0 < v < 1 else "ready", 1 if b[0] > a[0] else -1, G)
        else:
            person(f, 1120, 700, 1.1, between("ready", "cheer", ramp(i, c[2]+34, 14)), -1, G, None)
        if i < c[2]:
            chip(f, 330, 230, "둥! 둥!", 66, ORANGE, "c", ramp(i, c[1]+4, 10), 0.)
            chip(f, 1200, 230, "빨간 원", 62, R, "c", ramp(i, c[1]+14, 12), 0.)
        else:
            chip(f, 1200, 230, "원이 멈췄다", 66, G, "c", ramp(i, c[2]+40, 12), 0.)
        return f.im
    if i < c[5]:
        # the plan on paper
        f.d.rounded_rectangle((170, 200, 980, 850), radius=22, fill="#f3efdf")
        f.text(575, 266, "내 작전", 60, "#1d3a32")
        f.d.line((230, 318, 920, 318), fill="#9aa79f", width=4)
        for j, (s, col) in enumerate((("북부터", "#b5562a"), ("그다음 기타", "#6f7d1c"), ("마지막에 조개", "#4a5c9c"))):
            u = clamp((i-c[3]-8-26*j)/18)
            y = 412+140*j
            f.d.ellipse((240, y-40, 320, y+40), outline=col if u > 0 else "#c3c9bb", width=7)
            f.text(280, y, str(j+1), 48, col if u > 0 else "#c3c9bb")
            if u > 0:
                f.text(350, y, s[:max(1, round(len(s)*u))], 62, "#1f2d28", "l")
        lit = ramp(i, c[4]+6, 16)
        person(f, 1330, 836, 1.6, between("think", "point", lit), -1, G)
        glow(f, 1330, 300, 190, Y, .8*lit)
        bulb(f, 1330, 316, .9, lit)
        chip(f, 1650, 470, "힘든 싸움", 56, M, "c", ramp(i, c[4], 12), 0.)
        traced(f, [(1650, 520), (1650, 590)], ramp(i, c[4]+12, 12), Y, 9, True)
        chip(f, 1650, 660, "풀어 볼 문제", 62, Y, "c", ramp(i, c[4]+20, 12), 0.)
        return f.im
    t = c[5]
    u = eased(clamp((i-t-4)/30))
    glow(f, 960, 540, 380, "#cfe6ff", .7*u)
    shell(f, 960, 640, 2.3, u)
    chip(f, 960, 256, "진주 · Pearl", 80, WHITE, "c", ramp(i, t+22, 12), 0.)
    chip(f, 1560, 560, "이길 때마다", 50, M, "c", ramp(i, t+34, 12), 0.)
    chip(f, 1560, 640, "하나", 76, Y, "c", ramp(i, t+42, 12), 0.)
    return f.im


@smooth(-130, -150, 130, 70)
def shell(f, x, y, k=1., u=1.):
    """An open shell with a pearl, our own drawing. u opens the lid."""
    d = f.d
    fan = lambda s, h: [(x, y+s*18*k)]+[(x+112*k*cos(pi*q/12), y-s*h*k*sin(pi*q/12)) for q in range(13)]
    h = mix(14, 124, u)
    d.polygon(fan(1, h), fill="#b9c6e8")
    for q in range(1, 12):
        a = pi*q/12
        d.line((x, y+10*k, x+108*k*cos(a), y-(h-4)*k*sin(a)), fill="#8b9ac2", width=max(2, round(4*k)))
    if u > .3:
        r = 30*k*clamp((u-.3)/.5)
        d.ellipse((x-r, y-16*k-r, x+r, y-16*k+r), fill="#f7f4ff")
        d.ellipse((x-.55*r, y-16*k-.6*r, x-.1*r, y-16*k-.15*r), fill=WHITE)
    d.polygon(fan(-1, 46), fill="#cdd8f2")
    for q in range(1, 12):
        a = pi*q/12
        d.line((x, y-6*k, x+108*k*cos(a), y+42*k*sin(a)), fill="#8b9ac2", width=max(2, round(4*k)))


# ---- 11 · a quiet room ---------------------------------------------------------------------------------------------------------------------------------------------------

TIMER = (1712, 726, 1894, 834)


def s11(grab, i, n):
    c = starts("11")
    if i < c[6]:
        m, t, on = at("11", i)
        img = grab(m, t)
        f = full(img, CELLS, LIVE if on else STILL)
        chip(f, 90, 150, "적, 또 적", 62, R, "l", fade(i, c[1]+4, 12, c[2]), .82)
        chip(f, 90, 150, "쾅!", 76, Y, "l", fade(i, when("11", SMASH, 1), 6, c[3]+4), .82)
        chip(f, 90, 150, "적 0", 76, G, "l", fade(i, c[3]+8, 12, c[5]), .82)
        u = fade(i, c[4]+2, 12, c[5]+4)
        if u > 0:
            frame_box(f, TIMER, Y, 7, 10)
            y = inset(f, grab("cells", 42.9), (1735, 736, 1890, 828), 1500, 330, 470, Y, u)
            f.d.line((1650, y+6, TIMER[0]+40, TIMER[1]-4), fill=Y, width=5)
            chip(f, 1500, 270, "시계가 멈췄다", 56, Y, "c", u, .84)
        return f.im
    f = Frame("시끄러운 곳과 조용한 곳", "정지 화면 + 그림")
    t = c[6]
    for x, sec, crop, s, col, t0 in ((60, 9.2, (300, 0, 1620, 742), "늘 싸우던 감옥", R, t), (990, 43.05, (300, 20, 1720, 819), "갑자기 조용한 가게", G, part(c, 6, .5))):
        u = ramp(i, t0-4, 12)
        img = grab("cells", sec)
        cell(f, img if u > .5 else dimmed(img, .3+.7*u), crop, (x, 186, x+870, 675), col if u > .5 else GRID, 1.)
        chip(f, x+435, 742, s, 54, col if u > .5 else M, "c", 1., 0.)
        # how loud it feels, drawn, not measured
        for z in range(29):
            a = x+32+z*28
            h = (14+44*abs(sin(i*.21+z*1.7))*abs(sin(z*.9+i*.07))) if col == R else 5
            if u > .4:
                f.d.rounded_rectangle((a-8, 816-h/2, a+8, 816+h/2), radius=5, fill=col)
    f.text(1860, 866, CELLS, 26, M, "r")
    return f.im


# ---- 12 · it adds up while we walk -------------------------------------------------------------------------------------------------------------------------------------------------

def s12(grab, i, n):
    c = starts("12")
    if i < c[1]:
        m, t, on = "kokiri", spans("12")[0][3], False
    else:
        m, t, on = at("12", i)
    img = grab(m, t)
    f = Frame("", "")
    f.im.paste(img, (0, 0))
    f.d.rectangle((1440, 0, 1920, 1080), fill=BG)
    f.d.line((1440, 0, 1440, 1080), fill=GRID, width=4)
    f.text(1680, 60, "시간의 오카리나", 44, Y)
    f.text(1680, 116, LIVE if on else STILL, 30, M)
    chip(f, 1426, 1050, OCARINA, 25, WHITE, "r", 1., .62)
    if i < c[1]:
        chip(f, 720, 470, "모으는 맛", 104, Y, "c", ramp(i, 16, 14), .82)
    count = 12 if t < GEMS[0] else 13 if t < GEMS[1] else 14
    sword = i >= c[4] and t >= 148.6
    f.text(1680, 214, "지금 가진 것", 46, WHITE)
    # the counter, enlarged
    panel(f, (1484, 262, 1876, 470), DEEP, Y if c[2] <= i < c[4] else GRID)
    gem(f, 1574, 366, 2.2)
    last = 0 if count == 12 else GEMS[count-13]
    q = pop(round((t-last)*60), 0, 12) if count > 12 else 1.
    f.text(1740, 366, str(count), round(120*max(.6, min(1.12, q))), WHITE)
    # the second box
    panel(f, (1484, 500, 1876, 760), DEEP, Y if sword else GRID)
    if sword:
        u = pop(i, when("12", 148.6, 2), 16)
        glow(f, 1680, 630, 150, Y, .5*min(1., u))
        blade(f, 1680, 622, .86*min(1.05, u), .7)
    else:
        f.text(1680, 630, "빈칸", 52, "#7f958c" if i < c[4] else WHITE)
    if c[2] <= i < c[4]:
        ring(f, 168, 962, 92, Y, ramp(i, c[2]-4, 16), 8)
    if c[3] <= i < c[4]:
        chip(f, 1680, 830, "이 게임의 돈, 루피", 40, Y, "c", ramp(i, c[3]+4, 12), 0.)
    if i >= c[5]:
        chip(f, 1680, 830, "싸운 횟수 0", 50, G, "c", ramp(i, c[5]+4, 12), 0.)
    return f.im


# ---- 13 · flats and peaks belong together ------------------------------------------------------------------------------------------------------------------------------------------------

PATH13 = ((-20, 770), (120, 770), (520, 768), (610, 700), (800, 470), (880, 440), (1010, 440), (1090, 500), (1190, 640), (1290, 668), (1520, 666),
          (1640, 560), (1780, 330), (1940, 290))


@lru_cache(maxsize=1)
def path13():
    return tuple(rounded(PATH13, 6))


def s13(grab, i, n):
    c = starts("13")
    f = Frame("모으고, 쓰고, 받고", DRAWN)
    f.im.paste(sky("#152b33", "#2f4c4e"), (0, 150))
    far_range(f, 120, 640, 170, 460, "#2f5654", 0, True)
    pts = path13()
    land(f, pts, 0., 0., "#2c4a40", "#79a88c", 10)
    # where the walker is
    legs = ((0, 70), (c[1]-20, 420), (part(c, 1, .9), 730), (c[2], 760), (c[3]-10, 790), (part(c, 3, .5), 900), (c[4], 960), (part(c, 4, .7), 1330),
            (c[5], 1420), (n, 1690))
    x = legs[-1][1]
    for (a, p), (b, q) in zip(legs, legs[1:]):
        if i <= b:
            x = mix(p, q, clamp((i-a)/max(1, b-a)))
            break
    y = heights(pts, x)
    g = slope(pts, x)
    # things to pick up
    got = [x > 190, x > 270, x > 360]
    for k, gx in enumerate((190, 270)):
        if not got[k]:
            gem(f, gx+20, heights(pts, gx+20)-40-6*sin(i*.1+k), 1.05)
    if not got[2]:
        blade(f, 392, 690+5*sin(i*.09), .66, .6)
    # the boss on the first peak
    beaten = part(c, 3, .12)
    fight = c[2] <= i < beaten
    if i < beaten:
        foe(f, 950, 440-84*.96, .96, R, i*.08)
        crown(f, 950, 440-84*.96+8, .96)
    else:
        q = clamp((i-beaten)/22)
        for z in range(4):
            if q < 1:
                puff(f, 900+36*z, 360-80*q, 1.-.6*q, M)
        u = ramp(i, beaten+10, 14)
        if u > 0:
            chest(f, 962, 400, .56*u, clamp((i-beaten-22)/14))
    moving = abs(heights([(a, p) for a, p in legs], i)-heights([(a, p) for a, p in legs], i-1)) > .5
    if fight:
        hits = [c[2]+22, c[2]+58, c[2]+94]
        pose = striking(i, hits)
        for t in hits:
            if t <= i < t+9:
                burst(f, 880, 366, .7, Y, .2)
    else:
        pose = between(gait(i/30., 28, 6), climbing(i/34.), clamp((-g-.35)/.6)) if moving else "stand"
    hiker(f, x, y+(6 if g < -.4 else 0), .82, pose, 1, G, hold="sword" if fight else None)
    # the labels follow the story
    u = ramp(i, 10, 12)
    chip(f, 250, 470, "모은다", 60, G, "c", u, .7)
    if i >= c[1]:
        v = ramp(i, c[1]+4, 34)
        traced(f, bow((350, 440), (800, 290), 60), v, Y, 9, True)
        chip(f, 1200, 232, "쓴다", 60, R, "c", ramp(i, c[1]+24, 12), .7)
    if c[2] <= i < c[3]:
        chip(f, 470, 612, "새 작전!", 60, Y, "c", ramp(i, c[2]+4, 10), .84, Y)
    if i >= c[3]:
        chip(f, 1200, 324, "받는다", 60, Y, "c", ramp(i, c[3]+30, 12), .7)
    if i >= c[4]:
        v = ramp(i, c[4]+4, 40)
        traced(f, bow((1310, 330), (1560, 300), 50), v, Y, 9, True)
        chip(f, 1600, 214, "또 쓴다", 60, R, "c", ramp(i, c[4]+34, 12), .7)
        flag(f, 1850, heights(pts, 1850)+2, .62, R, i*.12)
    if i >= c[5]:
        chip(f, 760, 836, "그래서 자꾸 걷고 싶다", 58, WHITE, "c", ramp(i, c[5]+8, 14), .7)
    return f.im


# ---- 14 · the golden knight ---------------------------------------------------------------------------------------------------------------------------------------------------------------

BAR = (440, 836, 1490, 892)                               # the knight's name, its bar and the damage
MINE = (146, 36, 346, 66)                                 # our own health bar
RUNES = (1662, 962, 1912, 1056)


def s14(grab, i, n):
    c = starts("14")
    if c[4] <= i < c[5]:
        f = full(dimmed(grab("knight", 1587.28), .34), KNIGHT, STILL)
        u = ramp(i, c[4]+2, 12)
        chip(f, 960, 200, "이 기사를 쓰러뜨리려면", 56, WHITE, "c", u, 0.)
        k = clamp((i-c[4]-14)/70)
        boxes(f, 960, 292, 79, 6, k)
        chip(f, 960, 806, "우리가 때린 6번   →   모두 79번쯤", 56, Y, "c", ramp(i, c[4]+70, 12), 0.)
        return f.im
    m, t, on = at("14", i)
    img = grab(m, t)
    f = full(img, KNIGHT, LIVE if on else STILL)
    if i < c[1]:
        return f.im
    if i < c[2]:
        u = fade(i, c[1]+10, 14, c[2])
        chip(f, 90, 250, "황금빛 기사", 70, Y, "l", u, .8)
        return f.im
    if i < c[3]:
        count = sum(q <= t+.02 for q in STRIKES)
        shade(f, (660, 70, 1260, 166), .74)
        tally(f, 960, 118, count, 6, Y, 64, 96)
        u = ramp(i, c[2]+4, 12)
        y = inset(f, img, BAR, 960, 200, 1500, R, u)
        v = ramp(i, part(c, 2, .62), 14)
        if v > 0:
            s = 1500/(BAR[2]-BAR[0])
            a, b = 210+(1386-BAR[0])*s, 210+(1462-BAR[0])*s
            frame_box(f, (a-4, 200+(858-836)*s, b+8, 200+(886-836)*s), Y, 6, 8)
            chip(f, (a+b)/2+6, y+52, "줄어든 만큼", 50, Y, "c", v, .84)
        return f.im
    if i < c[4]:
        y = inset(f, img, MINE, 560, 210, 820, G if t < BLOWS[1] else R, 1.)
        chip(f, 560, y+58, "내 체력", 54, WHITE, "c", 1., .84)
        chip(f, 1300, 250, "한 번", 66, R, "c", 1., .84)
        chip(f, 1300, 360, "두 번!", 84, R, "c", ramp(i, when("14", BLOWS[1], 3), 8), .84)
        return f.im
    chip(f, 90, 250, "다른 길", 70, G, "l", ramp(i, c[5]+4, 12), .8)
    if t >= 1794.95:
        q = when("14", 1794.95, 4)
        u = ramp(i, q, 12)
        y = inset(f, img, RUNES, 1480, 560, 560, Y, u)
        chip(f, 1480, 500, "강해지는 데 쓰는 룬", 48, Y, "c", u, .84)
    return f.im


def boxes(f, cx, y, whole, lit, k=1., done=Y, rest="#7a3a34", per=20, w=74, h=92, over=None):
    """One box for every hit that is needed; the first `lit` have been made."""
    rows = ceil(80/per)
    shown = round(whole*k)
    for j in range(80 if over else whole):
        a = cx-per*w/2+(j % per)*w
        b = y+(j//per)*(h+12)
        if j < shown:
            f.d.rounded_rectangle((a+4, b, a+w-4, b+h), radius=10, fill=done if j < lit else rest)
        else:
            f.d.rounded_rectangle((a+4, b, a+w-4, b+h), radius=10, outline=GRID, width=4)


# ---- 15 · when the enemy keeps pace -----------------------------------------------------------------------------------------------------------------------------------------------------------------

def s15(grab, i, n):
    c = starts("15")
    if i < c[5]:
        f = Frame("79번을 때려야 하는 기사", "정지 화면 + 우리가 셈한 횟수")
        again = i >= c[3]
        cell(f, grab("knight", 1576.2), (600, 60, 1240, 740), (70, 190, 590, 742), Y if not again else R, 1.)
        f.text(70, 772, KNIGHT, 24, M, "l")
        up = ramp(i, c[0]+30, 14)
        chip(f, 330, 846, "체력", 44, M, "r", 1., 0.)
        segments(f, 350, 828, 2, 1 if i < c[3]+40 else 2, 74, 36, R, back=DEEP if i < c[3]+40 else GRID)
        f.text(820, 226, "공격력", 44, M, "r")
        segments(f, 846, 208, 2, 1 if i < 40 else 2, 74, 36, Y, back=DEEP if i < 40 else GRID)
        chip(f, 1040, 226, "두 배!", 52, Y, "l", fade(i, 40, 10, c[2]), 0.)
        if i < c[1]:
            left = 79
        elif i < c[3]+40:
            left = round(mix(79, 40, eased(clamp((i-c[1]-8)/54))))
        else:
            left = round(mix(40, 79, eased(clamp((i-c[3]-44)/60))))
        counted(f, 660, 300, left)
        col = Y if left < 60 else R
        f.text(1740, 226, f"{left}번", 84, col)
        if c[2] <= i < c[3]:
            chip(f, 1250, 748, "세진 보람이 있다!", 62, G, "c", ramp(i, c[2]+4, 12), .9)
        if i >= c[3] and i < c[4]:
            chip(f, 1250, 748, "기사도 따라서 두 배", 58, R, "c", ramp(i, c[3]+20, 12), .9)
        if i >= c[4]:
            chip(f, 1250, 748, "도로 79번", 72, R, "c", ramp(i, c[4], 10), .9)
        f.text(1250, 846, "화면에서 읽은 피해와 공략 사이트의 체력으로 셈했어요", 32, M)
        return f.im
    f = Frame("늘 옆에 붙어 오는 적", DRAWN)
    f.im.paste(sky("#152b33", "#2f4c4e"), (0, 150))
    far_range(f, 40+.4*(i-c[5]), 700, 230, 480, "#294a49", 0)
    pts = [(-60, 872), (1980, 470)]
    land(f, [(x, heights(pts, x)) for x in range(-60, 1981, 20)], 0., 0., "#2c4a40", "#79a88c", 10)
    q = (i-c[5])/max(1, n-c[5])
    x = mix(520, 1240, eased(q))
    fast = i >= c[7]
    if fast:                                               # we run ahead, it runs along
        x = mix(heights([(0, 520), (1, 1240)], eased((c[7]-c[5])/max(1, n-c[5]))), 1420, eased(clamp((i-c[7])/(.8*(n-c[7])))))
    y = heights(pts, x)
    hiker(f, x, y-2, 1.12, gait(i/(18. if fast else 30.), 44 if fast else 28, 14 if fast else 8), 1, G)
    ex = x-250
    foe(f, ex, heights(pts, ex)-84*1.02, 1.02, R, i*(.34 if fast else .2))
    lv = 10+round(20*q)
    f.text(x+4, y-330*1.02, f"Lv.{lv}", 48, G)
    f.text(ex, heights(pts, ex)-226, f"Lv.{lv}", 48, R)
    if c[6] <= i:
        u = ramp(i, c[6]+2, 12)
        if i < c[7]:
            chip(f, 400, 246, "레벨 스케일링", 92, Y, "c", u, .9, Y)
            chip(f, 400, 348, "Level Scaling", 54, WHITE, "c", u, .9)
        else:
            chip(f, 560, 246, "앞질러 가도", 62, WHITE, "c", ramp(i, c[7]+4, 12), .86)
            chip(f, 560, 340, "바로 뒤에 있다", 70, R, "c", ramp(i, part(c, 7, .3), 12), .86)
    else:
        chip(f, 560, 246, "내가 오르면 적도 오른다", 58, WHITE, "c", ramp(i, c[5]+6, 12), .86)
    return f.im


def counted(f, x, y, left, per=16, w=74, h=62):
    """Eighty places, of which `left` are still to be hit."""
    for j in range(79):
        a, b = x+(j % per)*w, y+(j//per)*(h+10)
        on = j < left
        f.d.rounded_rectangle((a, b, a+w-8, b+h), radius=9, fill="#c9584a" if on else None, outline=None if on else GRID, width=4)


# ---- 16 · several answers ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------

def s16(grab, i, n):
    c = starts("16")
    if i >= c[4]:
        f = Frame("어느 답을 고르든", DRAWN)
        u = ramp(i, c[4]+8, 14)
        ask = i >= c[5]
        person(f, 420, 830, 1.9, between("stand", "think", ramp(i, c[4], 16)), 1, G)
        if not ask:
            chip(f, 1200, 470, "물어볼 것은 하나", 84, WHITE, "c", u, 0.)
        else:
            panel(f, (700, 290, 1840, 630), DEEP, Y, 6)
            f.text(1270, 390, "새 작전을 짜 볼", 104, Y)
            f.text(1270, 530, "틈이 남아 있나요?", 104, Y)
        return f.im
    f = Frame("적을 어떻게 세지게 할까", DRAWN)
    cards = ((330, "그대로 둔다", G, c[1]), (960, "조금만 따라온다", Y, c[2]), (1590, "무기도 함께", BLUE, c[3]))
    for j, (x, s, col, t0) in enumerate(cards):
        u = pop(i, 10+14*j, 16)
        if u <= .05:
            continue
        hot = t0 <= i < (cards[j+1][3] if j < 2 else c[4])
        w, h = 580*min(1.02, u), 640*min(1.02, u)
        panel(f, (x-w/2, 520-h/2, x+w/2, 520+h/2), DEEP if hot or i < c[1] else "#121f1a", col if hot else GRID, 8 if hot else 5, 26)
        if u < .9:
            continue
        f.text(x, 262, s, 56, col if hot or i < c[1] else "#7f958c")
        t = i-t0
        ground = 760
        f.d.line((x-250, ground, x+250, ground), fill="#3a5149", width=6)
        if j == 0:
            hit = 46
            pose = striking(t, [hit]) if t > 0 else "ready"
            fighter(f, x-90, ground, 1.1, pose, 1, G)
            if t < hit+2:
                foe(f, x+150, ground-62, .74, R, i*.08)
            elif t < hit+30:
                q = (t-hit)/28
                foe(f, x+150+70*q, ground-62-170*sin(pi*q*.8), .74*(1-.9*q), R)
            if hit <= t < hit+9:
                burst(f, x+98, ground-92, .8, Y, .2)
            chip(f, x, 366, "한 방!", 76, Y, "c", ramp(t, hit, 8), 0.)
        elif j == 1:
            q = eased(clamp(t/110)) if t > 0 else 0.
            pts = [(x-190+z*7, 690-z/60*250) for z in range(61)]
            low = [(x-190+z*7, 720-z/60*110) for z in range(61)]
            last = max(2, round(60*max(q, .06))+1)
            drawn(f, pts, "#35524a", 8)
            drawn(f, low, "#4d3a38", 8)
            if t <= 0:
                continue
            drawn(f, pts[:last], G, 10)
            drawn(f, low[:last], R, 10)
            a, b = pts[last-1], low[last-1]
            if q > .6:
                f.d.line((a[0]+32, a[1], a[0]+32, b[1]), fill=Y, width=6)
                chip(f, x-90, 366, "벌어지는 틈", 52, Y, "c", ramp(t, 80, 14), 0.)
            foe(f, b[0]-34, b[1]-30, .36, R, i*.2)
            person(f, a[0]-6, a[1]-4, .5, gait(i/30., 28, 8) if 0 < q < 1 else "stand", 1, G)
        else:
            up = ramp(t, 40, 20) if t > 0 else 0.
            foe(f, x-130, ground-84*mix(.72, 1.05, up), mix(.72, 1.05, up), tint(R, "#b03a5a", up), i*.06)
            blade(f, x+130, ground-140, mix(.66, 1.12, up), .35, tint(CREAM, "#9fe8ff", up))
            if up > 0:
                glow(f, x+130, ground-150, 130, BLUE, .4*up)
                blade(f, x+130, ground-140, mix(.66, 1.12, up), .35, tint(CREAM, "#9fe8ff", up))
            for z, (a, col2) in enumerate(((x-130, R), (x+130, BLUE))):
                if up > .3:
                    traced(f, [(a+(-120 if z == 0 else 100), 560), (a+(-120 if z == 0 else 100), 480)], up, col2, 9, True)
            chip(f, x, 366, "적도 무기도 좋아진다", 44, WHITE, "c", ramp(t, 54, 12), 0.)
    return f.im


# ---- 17 · draw your own game -----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------

FLAT12 = (.2, .3, .4, .5, .52, .5, .53, .6, .68, .76, .84, .92)
WAVY12 = (.16, .3, .56, .84, .36, .3, .62, .94, .44, .34, .72, 1.)


def s17(grab, i, n):
    c = starts("17")
    f = Frame("내 게임의 산길", DRAWN)
    x0, x1, y0, y1 = 250, 1780, 790, 330
    f.d.rounded_rectangle((110, 178, 1850, 884), radius=20, fill="#f3efdf")
    for z in range(13):
        a = mix(x0, x1, z/12)
        f.d.line((a, 240, a, y0), fill="#d9dccb", width=3)
    for z in range(6):
        b = mix(y0, 260, z/5)
        f.d.line((x0, b, x1, b), fill="#d9dccb", width=3)
    ink_, soft = "#1f2d28", "#6b7a70"
    f.d.line((x0, 226, x0, y0), fill=soft, width=6)
    f.d.line((x0, y0, x1+20, y0), fill=soft, width=6)
    f.text(x0-16, 246, "힘듦", 42, soft, "r")
    f.text(x0-16, y0-20, "편함", 42, soft, "r")
    lift = eased(clamp((i-c[3]-10)/40))                    # the peaks rise
    dip = eased(clamp((i-c[4]-10)/40))                     # the flats sink
    start = c[1]+4
    shown = min(12, max(0, 1+(i-start)//max(5, (c[2]-start-20)//12))) if i >= start else 0
    pts = []
    for z in range(12):
        a, b = FLAT12[z], WAVY12[z]
        v = mix(a, b, lift if b > a else dip)
        pts.append((mix(x0, x1, (z+.5)/12), mix(y0, y1, v)))
    if shown >= 2:
        if i >= c[5]:
            soft_pts = through([(x0+4, pts[0][1]+16)]+pts+[(x1, pts[-1][1]-8)])
            u = ramp(i, c[5]+4, 34)
            drawn(f, soft_pts[:max(2, round(len(soft_pts)*u))], "#1d7a66", 14)
        else:
            drawn(f, pts[:shown], "#8d998f", 7)
    # three dots in one straight line
    if i >= c[2]:
        u = ramp(i, c[2]+10, 20)*(1-ramp(i, c[3], 16))
        if u > .02:
            for p, q in ((0, 3), (7, 11)):
                a, b = pts[p], pts[q]
                drawn(f, [a, (mix(a[0], b[0], max(.02, u)), mix(a[1], b[1], max(.02, u)))], "#d2553f", 16)
            f.text(560, 470, "계단!", 66, "#b5402f")
            f.text(1300, 340, "여기도 계단!", 66, "#b5402f")
    for z in range(shown):
        a, b = pts[z]
        f.d.ellipse((a-15, b-15, a+15, b+15), fill="#1d3a32")
        f.text(a, y0+44, f"{z+1}", 38, soft)
    if shown == 12:
        f.text(x1+24, y0+44, "분", 38, soft, "l")
    if i >= c[3]:
        for z in (3, 7, 11):
            u = pop(i, c[3]+30+7*(z//4), 14)
            if u > .1:
                a, b = pts[z]
                f.d.ellipse((a-40*u, b-108-40*u, a+40*u, b-108+40*u), fill="#1d3a32")
                f.text(a, b-108, "?", round(56*min(1.05, u)), Y)
    if i >= c[4]:
        for q, z in enumerate((5, 9)):
            u = pop(i, c[4]+30+10*q, 14)
            if u > .1:
                a, b = pts[z]
                if q == 0:
                    chest(f, a, b-62, .4*min(1.05, u), .7)
                else:
                    bench(f, a-34, b-24, .62*min(1.05, u))
    if i < c[1]:
        chip(f, 1000, 500, "1분마다 점 하나", 78, ink_, "c", ramp(i, 24, 14), 0.)
    if i >= c[5]:
        u = eased(clamp((i-c[5]-20)/max(1, n-c[5]-30)))
        a = mix(pts[0][0], pts[-1][0], u)
        b = heights(soft_pts, a)
        hiker(f, a, b-8, .6, gait(i/24., 30, 8), 1, "#1d7a66")
    return f.im


# ---- 18 · answer ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------

def s18(grab, i, n):
    c = starts("18")
    k = 0 if i < c[2] else 1 if i < c[3] else 2 if i < c[4] else 3 if i < c[5] else 4
    m, t, on = at("18", i, k)
    img = grab(m, t)
    if m == "siren":
        img = stage(None, img)
    by = {"hill": HILL, "siren": SIREN, "cells": CELLS, "knight": KNIGHT}[m]
    f = side(img, "또 오르고 싶은 길", [], by, LIVE if on else STILL)
    if i < c[2]:
        # two lines side by side
        a = [(1470+z*6, 640-z*4.6) for z in range(66)]
        u = ramp(i, 10, 60)
        last = max(2, round(66*u))
        drawn(f, [(x, y+26) for x, y in a[:last]], R, 9)
        drawn(f, a[:last], G, 9)
        chip(f, 1664, 262, "적도 나란히", 50, R, "c", ramp(i, c[1]+4, 12), 0.)
        chip(f, 1664, 736, "그래서 그대로", 48, WHITE, "c", ramp(i, c[1]+30, 12), 0.)
        return f.im
    for j, (s, sub, col, t0) in enumerate((("고비", "작전이 필요한 싸움", R, c[2]), ("평지", "쉬면서 모으기", G, c[3]), ("앞서간 사람", "쉬워지는 기쁨", Y, c[4]))):
        u = ramp(i, t0+2, 12)
        y = 270+150*j
        if u > 0:
            chip(f, 1664, y, s, 54, col, "c", u, 0.)
            chip(f, 1664, y+66, sub, 42, WHITE, "c", u, 0.)
        else:
            f.d.line((1604, y+30, 1724, y+30), fill=GRID, width=5)
    if i >= c[5]:
        chip(f, 1664, 730, "올라간 곳에 상자!", 46, Y, "c", ramp(i, max(c[5]+20, when("18", CHEST, 4)), 12), 0.)
    return f.im


SCENES = {f"{n:02}": fn for n, fn in enumerate((s01, s02, s03, s04, s05, s06, s07, s08, s09, s10, s11, s12, s13, s14, s15,
                                                s16, s17, s18), 1)}


def render(scene, progress, grab):
    n = length(scene)
    return SCENES[scene](grab, max(0, min(n-1, round(progress*n))), n)
